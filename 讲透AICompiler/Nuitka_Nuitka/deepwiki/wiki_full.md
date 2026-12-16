# Page: Nuitka Overview

# Nuitka Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/settings.json](.vscode/settings.json)
- [Changelog.rst](Changelog.rst)
- [Developer_Manual.rst](Developer_Manual.rst)
- [README.rst](README.rst)
- [debian/changelog](debian/changelog)
- [debian/nuitka.manpages](debian/nuitka.manpages)
- [doc/nuitka-run.1](doc/nuitka-run.1)
- [doc/nuitka.1](doc/nuitka.1)
- [nuitka/OptionParsing.py](nuitka/OptionParsing.py)
- [nuitka/Options.py](nuitka/Options.py)
- [nuitka/PythonVersions.py](nuitka/PythonVersions.py)
- [nuitka/Version.py](nuitka/Version.py)
- [nuitka/tools/release/Documentation.py](nuitka/tools/release/Documentation.py)
- [nuitka/tools/testing/run_nuitka_tests/__main__.py](nuitka/tools/testing/run_nuitka_tests/__main__.py)
- [setup.py](setup.py)

</details>



Nuitka is **the** Python compiler. It translates Python source code into optimized C/C++ programs that execute with the same behavior as CPython while achieving significantly better performance. Currently at version 4.0, Nuitka is a mature, production-ready tool that supports Python 2.6 through 3.13.

This overview introduces Nuitka's design philosophy, core capabilities, and high-level architecture. It serves as a starting point for understanding how Nuitka works and provides a roadmap to more detailed documentation sections.

## Design Philosophy and Goals

Nuitka's development is guided by clear architectural principles:

**Compatibility First**: Nuitka aims for absolute compatibility with CPython behavior. It compiles every construct that Python has, executing in an "extremely compatible manner" with uncompiled code. The project maintains a full compatibility mode that even emulates CPython bugs where necessary.

**Optimization Through Compilation**: Rather than just-in-time compilation, Nuitka performs ahead-of-time optimization. All optimization focuses on "avoiding overhead where it's unnecessary" rather than removing compatibility. The compilation process includes constant propagation, type inference, and dead code elimination.

**Seamless Integration**: Nuitka acts as either a replacement for or extension to the Python interpreter. You can freely use all Python library modules and extension modules. Compiled and uncompiled code can coexist and interact naturally.

**Multiple Deployment Modes**: Nuitka supports various output formats from the same source code—accelerated mode (requires Python installation), extension modules, standalone distributions, and single-file executables.

Sources: [README.rst:24-42](), [Developer_Manual.rst:18-62](), [nuitka/Version.py:22-24]()

## What is Nuitka

Nuitka is a Python-to-C compiler written in Python itself. It translates Python modules into C level programs that use `libpython` and Nuitka's own static C files to execute with identical semantics to CPython.

**Current Status** (Version 4.0rc2):
- **Python Version Support**: Full support for Python 2.6, 2.7, and Python 3.4-3.13
- **Platform Support**: Linux, FreeBSD, NetBSD, macOS, and Windows (32/64-bit/ARM)
- **Architecture Support**: x86, x86_64 (amd64), ARM, and others
- **License**: Apache License 2.0

**Key Technical Capabilities:**
- **Complete Language Support**: Handles every Python construct including generators, coroutines, async/await, and complex exception handling
- **Multi-Pass Optimization**: Iterative optimization until no improvements remain
- **Intelligent Dependency Resolution**: Automatic detection and inclusion of dependencies
- **Extensive Plugin System**: Automated handling of 300+ popular packages through YAML configuration
- **Cross-Platform Build System**: Uses SCons with automatic C compiler detection and management

Sources: [README.rst:24-42](), [nuitka/Version.py:22-24](), [nuitka/PythonVersions.py:20-36](), [README.rst:169-189]()


## How Nuitka Differs from CPython

Understanding Nuitka requires understanding how it relates to CPython (the standard Python implementation):

**CPython**: Interprets Python bytecode at runtime using a virtual machine. The interpreter executes `.pyc` bytecode files generated from Python source.

**Nuitka**: Compiles Python source to C code at build time, which is then compiled to native machine code. At runtime, the native code executes directly using `libpython` for Python object semantics.

**Key Differences:**

| Aspect | CPython | Nuitka |
|--------|---------|--------|
| **Execution Model** | Bytecode interpretation | Native code execution |
| **Startup Time** | Fast (no compilation) | Slower compilation, faster execution |
| **Performance** | Baseline Python speed | 2-4x faster for many workloads |
| **Distribution** | Requires Python installation | Can create standalone binaries |
| **Optimization** | Limited (peephole optimization) | Extensive (constant folding, type inference, etc.) |
| **Compatibility** | 100% by definition | 99.9%+ through extensive testing |
| **Deployment** | Source or bytecode files | Native executables or extension modules |

**What Nuitka Preserves:**
- Complete Python semantics including introspection capabilities
- Ability to import both compiled and uncompiled modules
- Use of the same `libpython` for all Python object operations
- Frame objects, tracebacks, and debugging interfaces
- All language features including generators, coroutines, and metaclasses

**What Nuitka Changes:**
- Execution speed (typically faster)
- Distribution format (standalone binaries possible)
- Build workflow (ahead-of-time compilation required)
- Sometimes memory usage (can be lower or higher depending on optimizations)

Sources: [README.rst:24-42](), [Developer_Manual.rst:18-62]()

## High-Level Architecture

Nuitka's architecture consists of several major subsystems that work together to transform Python source code into optimized executables. The `nuitka.MainControl` module orchestrates this entire process.

### System Architecture Diagram

```mermaid
flowchart TB
    subgraph "User Interface Layer"
        CLI["nuitka.Options<br/>nuitka.OptionParsing<br/>Command-line Interface"]
        ConfigFiles["Configuration Files<br/>*.nuitka-package.config.yml"]
    end
    
    subgraph "Compilation Pipeline"
        MainControl["nuitka.MainControl<br/>Main Orchestrator"]
        Building["nuitka.tree.Building<br/>buildParseTree()<br/>AST to Node Tree"]
        Nodes["Node System<br/>nuitka.nodes.NodeBases<br/>Expression/Statement Nodes"]
        Optimization["nuitka.optimization<br/>makeOptimizationPass()<br/>Multi-pass Optimization"]
        Finalization["nuitka.finalization<br/>prepareCodeGeneration()"]
        CodeGen["nuitka.code_generation<br/>ModuleCodes.generateModuleCode()"]
    end
    
    subgraph "Plugin System"
        PluginLoader["nuitka.plugins.Plugins<br/>loadPlugins(), getActivePlugins()"]
        PluginBase["nuitka.plugins.PluginBase<br/>Base Plugin Class"]
        YAMLPlugins["Standard YAML Plugins<br/>ImplicitImports, AntiBloat<br/>DataFileCollector, DllFiles"]
    end
    
    subgraph "Import & Module System"
        Importing["nuitka.importing.Importing<br/>locateModule(), considerFilename()"]
        Recursion["nuitka.importing.Recursion<br/>decideRecursion()"]
        ModuleRegistry["nuitka.importing.ModuleRegistry<br/>addUsedModule()"]
    end
    
    subgraph "Build System"
        Scons["nuitka.build.SconsInterface<br/>runScons()"]
        SconsBackend["Backend.scons<br/>C/C++ Compilation"]
        Caching["SconsCaching<br/>ccache/clcache Integration"]
    end
    
    subgraph "Standalone & Deployment"
        Standalone["nuitka.freezer.Standalone<br/>copyDllsUsed()"]
        DLLDeps["DllDependencies*.py<br/>Platform-specific Scanning"]
        Onefile["nuitka.freezer.Onefile<br/>packDistFolderToOnefile()"]
        PostProc["nuitka.freezer.PostProcessing<br/>Signing, Resources"]
    end
    
    CLI --> MainControl
    ConfigFiles --> PluginLoader
    
    MainControl --> Building
    Building --> Nodes
    Nodes --> Importing
    Importing --> Recursion
    Recursion --> ModuleRegistry
    
    PluginLoader --> PluginBase
    PluginBase --> YAMLPlugins
    YAMLPlugins --> Importing
    
    Nodes --> Optimization
    Optimization --> Finalization
    Finalization --> CodeGen
    
    CodeGen --> Scons
    Scons --> SconsBackend
    Scons --> Caching
    
    SconsBackend --> Standalone
    Standalone --> DLLDeps
    Standalone --> PostProc
    PostProc --> Onefile
```

**Key Architectural Components:**

1. **nuitka.MainControl**: Top-level orchestration module that coordinates all compilation phases
2. **nuitka.tree.Building**: Parses Python source and builds Nuitka's internal node tree representation
3. **nuitka.optimization**: Multi-pass optimization engine with trace collection for variable tracking
4. **nuitka.code_generation**: Generates C/C++ code from optimized node tree
5. **nuitka.build.SconsInterface**: Interfaces with SCons build system for C compilation
6. **nuitka.plugins**: Extensible plugin architecture for handling third-party packages
7. **nuitka.freezer**: Standalone and onefile distribution creation

Sources: [Developer_Manual.rst:75-89](), [nuitka/Options.py:1-114](), [nuitka/OptionParsing.py:1-75]()

## Compilation Pipeline Overview

Nuitka's compilation follows a multi-stage pipeline. Each stage is detailed in the [Core Compilation Pipeline](#2) section, but here's the high-level flow:

### Stage 1: AST Building and Node Tree Construction

**Module**: `nuitka.tree.Building`  
**Key Function**: `buildParseTree()`

Python source is parsed into Python's AST, then transformed into Nuitka's richer node tree representation. This tree includes semantic information beyond Python's AST, such as variable closure information and control flow details.

### Stage 2: Import Resolution and Recursion

**Modules**: `nuitka.importing.Importing`, `nuitka.importing.Recursion`  
**Key Functions**: `locateModule()`, `decideRecursion()`

Nuitka analyzes import statements to determine which modules need compilation. The plugin system influences this through `considerImplicitImports()` hooks. The `nuitka.importing.ModuleRegistry` tracks all included modules.

### Stage 3: Variable Closure and Type Analysis

**Module**: `nuitka.tree.VariableClosure`  
**Key Function**: `completeVariableClosures()`

Resolves variable scoping, closure variables, and prepares for optimization by analyzing variable usage patterns throughout the node tree.

### Stage 4: Multi-Pass Optimization

**Module**: `nuitka.optimization`  
**Key Function**: `makeOptimizationPass()`

Iteratively optimizes the node tree through multiple passes until no changes occur. Each node implements `computeExpression()` and `computeStatement()` methods that return optimized versions. Uses trace collection to track variable states and constraints.

**Optimization Techniques:**
- Constant propagation and folding
- Built-in call specialization  
- Dead code elimination
- Conditional branch pruning
- Type-specific operation optimization

### Stage 5: Code Generation

**Module**: `nuitka.code_generation`  
**Key Classes**: `ModuleCodes`, `FunctionCodes`, various template-based generators

Generates C/C++ code from the optimized node tree. Creates multiple C files including:
- Module code (`modulecode_*.c`)
- Constants definitions (`__constants.c`)
- Helper functions (`__helpers.c`)

### Stage 6: C Compilation via SCons

**Module**: `nuitka.build.SconsInterface`  
**Key Function**: `runScons()`

Uses SCons to compile generated C code with the appropriate C compiler (gcc, clang, MSVC). Integrates caching via ccache/clcache for faster rebuilds.

### Stage 7: Standalone Packaging (Optional)

**Modules**: `nuitka.freezer.Standalone`, `nuitka.freezer.Onefile`

For standalone/onefile modes, collects all dependencies (DLLs, data files) and creates self-contained distributions. Platform-specific dependency scanners handle Windows, macOS, and Linux requirements.

Sources: [Developer_Manual.rst:75-89]()

## Plugin Architecture Overview

Nuitka's plugin system provides automated handling of third-party packages and frameworks through a combination of YAML configuration and Python plugin implementations:

```mermaid
flowchart TB
    subgraph "Configuration Layer"
        YAMLConfig["standard.nuitka-package.config.yml<br/>Package Rules Database"]
        Schema["nuitka-package-config-schema.json<br/>Configuration Schema"]
    end
    
    subgraph "Plugin Framework"
        PluginManager["nuitka.plugins.Plugins<br/>Plugin Orchestration"]
        PluginBase["nuitka.plugins.PluginBase<br/>Base Plugin Class"]
        YAMLPluginBase["YamlPluginBase<br/>YAML Configuration Parser"]
    end
    
    subgraph "Standard Implementations"
        ImplicitImports["ImplicitImports Plugin<br/>Hidden Dependencies"]
        AntiBloat["AntiBloat Plugin<br/>Code Size Reduction"] 
        DataFiles["DataFiles Plugin<br/>Resource Inclusion"]
        DLLFiles["DLLFiles Plugin<br/>Binary Dependencies"]
        FrameworkPlugins["Qt/PySide, TensorFlow, NumPy<br/>Framework-Specific Plugins"]
    end
    
    subgraph "Integration Points"
        CompilerCore["Nuitka Compiler Core"]
        AssetCollection["IncludedEntryPoints<br/>Asset Management"]
    end
    
    YAMLConfig --> YAMLPluginBase
    Schema -.-> YAMLConfig
    YAMLPluginBase --> ImplicitImports
    YAMLPluginBase --> AntiBloat
    YAMLPluginBase --> DataFiles
    YAMLPluginBase --> DLLFiles
    
    PluginManager --> PluginBase
    PluginBase --> ImplicitImports
    PluginBase --> AntiBloat
    PluginBase --> DataFiles
    PluginBase --> DLLFiles
    PluginBase --> FrameworkPlugins
    
    ImplicitImports --> AssetCollection
    DataFiles --> AssetCollection
    DLLFiles --> AssetCollection
    FrameworkPlugins --> AssetCollection
    
    AssetCollection --> CompilerCore
    PluginManager --> CompilerCore
```

The plugin system operates through several hook points that allow plugins to inject dependencies, modify compilation behavior, and include additional resources in the final distribution.

Sources: [setup.py:183](), diagram analysis from provided architecture diagrams

## Python Version Support

Nuitka maintains comprehensive compatibility across Python versions through the `nuitka.PythonVersions` module:

| Python Version | Support Status | Notes |
|---------------|----------------|--------|
| 2.6, 2.7 | Fully Supported | Legacy support maintained |
| 3.4 - 3.13 | Fully Supported | Current development focus |
| 3.14+ | Not Yet Supported | Under development |

**Version-Specific Handling:**
- **Feature Detection**: Runtime detection of Python language features
- **Compatibility Modes**: Adjustments for version-specific behavior
- **Build Requirements**: Different C compiler and dependency requirements per version

The `getSupportedPythonVersions()` function provides the authoritative list of supported versions, while specialized functions handle version-specific compilation requirements.

Sources: [nuitka/PythonVersions.py:20-48](), [setup.py:404-412]()

## Compilation Modes and Use Cases

Nuitka supports several compilation modes, each suited for different deployment scenarios:

### Accelerated Mode (Default)

**Command**: `python -m nuitka program.py`  
**Output**: Compiled executable that requires Python installation

Creates an accelerated executable that still depends on your Python installation. Faster than interpreted Python but not self-contained.

### Module Mode

**Command**: `python -m nuitka --mode=module some_module.py`  
**Output**: Extension module (`.so`, `.pyd`)

Compiles a single Python module into an importable extension module. The resulting binary can be imported by regular Python code.

### Package Mode

**Command**: `python -m nuitka --mode=package some_package`  
**Output**: Package as extension module

Compiles an entire Python package into a single extension module, preserving the package structure.

### Standalone Mode

**Command**: `python -m nuitka --mode=standalone program.py`  
**Output**: Distribution folder with executable and dependencies

Creates a self-contained application folder with all dependencies (Python runtime, DLLs, data files). Can be copied to other machines without Python installation.

### Onefile Mode

**Command**: `python -m nuitka --mode=onefile program.py`  
**Output**: Single executable file

Packages standalone distribution into a single executable that self-extracts at runtime. Uses `nuitka.freezer.Onefile` with bootstrap code in `OnefileBootstrap.c`.

### App Bundle Mode (macOS)

**Command**: `python -m nuitka --mode=app program.py`  
**Output**: macOS `.app` bundle or onefile on other platforms

On macOS, creates a proper application bundle. On other platforms, behaves like onefile mode.

Sources: [nuitka/OptionParsing.py:95-123](), [README.rst:360-590]()

## Deployment Modes

Nuitka supports multiple deployment strategies depending on distribution requirements:

**Extension Module Mode** (`--mode=module`): Compiles individual Python modules into loadable extensions while maintaining import compatibility.

**Standalone Mode** (`--mode=standalone`): Creates self-contained applications with all dependencies included, managed by `nuitka.freezer.Standalone`.

**Onefile Mode** (`--onefile`): Produces single executable files that unpack at runtime, handled by `nuitka.freezer.Onefile` with bootstrap code in C.

Each mode handles dependency resolution, asset collection, and runtime requirements differently to optimize for the target deployment scenario.

Sources: [README.rst:485-590](), [setup.py:414-417]()

---

# Page: Installation and Command-Line Interface

# Installation and Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/testing.yml](.github/workflows/testing.yml)
- [.gitignore](.gitignore)
- [.vscode/settings.json](.vscode/settings.json)
- [Changelog.rst](Changelog.rst)
- [Developer_Manual.rst](Developer_Manual.rst)
- [MANIFEST.in](MANIFEST.in)
- [README.rst](README.rst)
- [debian/changelog](debian/changelog)
- [debian/control](debian/control)
- [debian/nuitka.manpages](debian/nuitka.manpages)
- [debian/rules](debian/rules)
- [doc/nuitka-run.1](doc/nuitka-run.1)
- [doc/nuitka.1](doc/nuitka.1)
- [misc/make-upload.py](misc/make-upload.py)
- [nuitka/OptionParsing.py](nuitka/OptionParsing.py)
- [nuitka/Options.py](nuitka/Options.py)
- [nuitka/PythonVersions.py](nuitka/PythonVersions.py)
- [nuitka/Version.py](nuitka/Version.py)
- [nuitka/tools/release/Documentation.py](nuitka/tools/release/Documentation.py)
- [nuitka/tools/testing/run_nuitka_tests/__main__.py](nuitka/tools/testing/run_nuitka_tests/__main__.py)
- [rpm/nuitka.spec](rpm/nuitka.spec)
- [setup.py](setup.py)

</details>



This page explains how to install Nuitka and documents its command-line interface system. Nuitka provides a comprehensive CLI for controlling compilation behavior, from basic compilation modes to advanced configuration options. The command-line interface is implemented through the `Options` and `OptionParsing` modules and serves as the primary entry point into Nuitka's compilation pipeline.

## Installation Requirements

Before installing Nuitka, ensure that your system meets the following requirements:

### Python Compatibility

Nuitka supports the following Python versions:

| Python Version | Status |
|----------------|--------|
| Python 2.6, 2.7 | Supported |
| Python 3.4 - 3.13 | Supported |
| Other versions | Not supported |

Note that for Python 3.4 specifically, you also need Python 2 or Python 3.5+ installed as a compile-time dependency for Scons.

Sources: [nuitka/PythonVersions.py:20-36](), [README.rst:100-132]()

### C Compiler Requirements

Nuitka requires a C compiler with C11 support (or C++03 as an alternative):

| Platform | Recommended Compiler |
|----------|---------------------|
| Windows | MinGW64 C11 (gcc 11.2+) - automatically downloaded if needed |
| Windows | Visual Studio 2022 or higher (English language pack recommended) |
| Other platforms | gcc 5.1+ or g++ 4.4+ |
| macOS | clang |
| FreeBSD | clang |

Sources: [README.rst:58-80]()

### Operating System Support

Nuitka works on these operating systems:

- Linux
- FreeBSD
- NetBSD
- macOS
- Windows (32-bit/64-bit/ARM)

Sources: [README.rst:168-177]()

## Installation Methods

### Via pip (Recommended)

The simplest way to install Nuitka is using pip:

```bash
python -m pip install nuitka
```

Verify the installation:

```bash
python -m nuitka --version
```

Sources: [README.rst:290-293]()

### From Source

You can also install from source:

1. Clone or download the Nuitka repository
2. Navigate to the Nuitka directory
3. Run `python setup.py install`

Sources: [README.rst:242-243](), [setup.py]()

### Pre-built Packages

For most systems, pre-built packages are available on the [download page](https://nuitka.net/doc/download.html).

Sources: [README.rst:239-241]()

## Command-Line Interface Architecture

### CLI Entry Points and Option Processing

Nuitka's command-line interface is built around a two-stage processing pipeline. The first stage uses `optparse` to parse command-line arguments in [nuitka/OptionParsing.py](). The second stage validates and applies these options in [nuitka/Options.py]().

**CLI Entry Points and Global State Initialization**

```mermaid
flowchart TD
    user["User Command"]
    
    subgraph "Entry Points"
        bin_nuitka["bin/nuitka script"]
        bin_nuitka_run["bin/nuitka-run script"]
        python_module["python -m nuitka"]
    end
    
    subgraph "OptionParsing.py Functions"
        parse_opts["parseOptions()"]
        is_nuitka_run_detect["is_nuitka_run detection<br/>from sys.argv[0]"]
        parser_create["makeOptionsParser()"]
        special_cmds["runSpecialCommandsFromOptions()"]
    end
    
    subgraph "Options.py Global Variables"
        options_var["options = None"]
        positional_args_var["positional_args = None"]
        extra_args_var["extra_args = []"]
        is_nuitka_run_var["is_nuitka_run = None"]
    end
    
    subgraph "Options.py Functions"
        parse_args["parseArgs()"]
        check_path_spec["checkPathSpec()"]
        get_user_options["getUserOptions()"]
    end
    
    subgraph "State Management"
        states_module["nuitka.States module"]
        states_is_debug["states.is_debug"]
        states_is_verbose["states.is_verbose"]
    end

    user --> bin_nuitka
    user --> bin_nuitka_run
    user --> python_module
    
    bin_nuitka --> is_nuitka_run_detect
    bin_nuitka_run --> is_nuitka_run_detect
    python_module --> is_nuitka_run_detect
    
    is_nuitka_run_detect --> parser_create
    parser_create --> parse_opts
    
    parse_opts --> parse_args
    parse_args --> options_var
    parse_args --> positional_args_var
    parse_args --> extra_args_var
    parse_args --> is_nuitka_run_var
    
    parse_args --> check_path_spec
    parse_args --> special_cmds
    parse_args --> states_is_debug
    parse_args --> states_is_verbose
    
    options_var --> get_user_options
```

**Key Global Variables in Options.py:**

| Variable | Type | Purpose | Initialized In |
|----------|------|---------|----------------|
| `options` | `optparse.Values` | Main options object | `parseArgs()` |
| `positional_args` | `list` | Non-option arguments | `parseArgs()` |
| `extra_args` | `list` | Arguments after `--` | `parseArgs()` |
| `is_nuitka_run` | `bool` | True if invoked as nuitka-run | `parseArgs()` |

Sources: [nuitka/Options.py:105-108](), [nuitka/OptionParsing.py:38-51](), [nuitka/Options.py:467-478]()
</old_str>

<new_str>
## Command-Line Interface Architecture

### CLI Entry Points and Option Processing

Nuitka's command-line interface is built around a two-stage processing pipeline. The first stage uses `optparse` to parse command-line arguments in [nuitka/OptionParsing.py](). The second stage validates and applies these options in [nuitka/Options.py]().

**CLI Entry Points and Global State Initialization**

```mermaid
flowchart TD
    user["User Command"]
    
    subgraph "Entry Points"
        bin_nuitka["bin/nuitka script"]
        bin_nuitka_run["bin/nuitka-run script"]
        python_module["python -m nuitka"]
    end
    
    subgraph "OptionParsing.py Functions"
        parse_opts["parseOptions()"]
        is_nuitka_run_detect["is_nuitka_run detection<br/>from sys.argv[0]"]
        parser_create["makeOptionsParser()"]
        special_cmds["runSpecialCommandsFromOptions()"]
    end
    
    subgraph "Options.py Global Variables"
        options_var["options = None"]
        positional_args_var["positional_args = None"]
        extra_args_var["extra_args = []"]
        is_nuitka_run_var["is_nuitka_run = None"]
    end
    
    subgraph "Options.py Functions"
        parse_args["parseArgs()"]
        check_path_spec["checkPathSpec()"]
        get_user_options["getUserOptions()"]
    end
    
    subgraph "State Management"
        states_module["nuitka.States module"]
        states_is_debug["states.is_debug"]
        states_is_verbose["states.is_verbose"]
    end

    user --> bin_nuitka
    user --> bin_nuitka_run
    user --> python_module
    
    bin_nuitka --> is_nuitka_run_detect
    bin_nuitka_run --> is_nuitka_run_detect
    python_module --> is_nuitka_run_detect
    
    is_nuitka_run_detect --> parser_create
    parser_create --> parse_opts
    
    parse_opts --> parse_args
    parse_args --> options_var
    parse_args --> positional_args_var
    parse_args --> extra_args_var
    parse_args --> is_nuitka_run_var
    
    parse_args --> check_path_spec
    parse_args --> special_cmds
    parse_args --> states_is_debug
    parse_args --> states_is_verbose
    
    options_var --> get_user_options
```

**Key Global Variables in Options.py:**

| Variable | Type | Purpose | Initialized In |
|----------|------|---------|----------------|
| `options` | `optparse.Values` | Main options object | `parseArgs()` |
| `positional_args` | `list` | Non-option arguments | `parseArgs()` |
| `extra_args` | `list` | Arguments after `--` | `parseArgs()` |
| `is_nuitka_run` | `bool` | True if invoked as nuitka-run | `parseArgs()` |

Sources: [nuitka/Options.py:105-108](), [nuitka/OptionParsing.py:38-51](), [nuitka/Options.py:467-478]()

### Option Parser Setup and Groups

The option parser is created by `makeOptionsParser()` in [nuitka/OptionParsing.py:74](). Options are organized into logical groups using `parser.add_option_group()`:

**Option Group Structure and Validation Flow**

```mermaid
flowchart TD
    subgraph "Parser Creation OptionParsing.py"
        make_parser["makeOptionsParser()"]
        base_parser["parser = OptionParser()"]
        
        include_group["include_group =<br/>parser.add_option_group()"]
        follow_group["follow_group =<br/>parser.add_option_group()"]
        onefile_group["onefile_group =<br/>parser.add_option_group()"]
        data_group["data_group =<br/>parser.add_option_group()"]
        dll_group["dll_group =<br/>parser.add_option_group()"]
        metadata_group["metadata_group =<br/>parser.add_option_group()"]
        warnings_group["warnings_group =<br/>parser.add_option_group()"]
        execute_group["execute_group =<br/>parser.add_option_group()"]
        compilation_group["compilation_group =<br/>parser.add_option_group()"]
    end
    
    subgraph "Validation in Options.py"
        parse_args_func["parseArgs()"]
        check_onefile_spec["_checkOnefileTargetSpec()"]
        check_data_dir["_checkDataDirOptionValue()"]
        check_filename_only["_checkFilenameOnlyArgument()"]
        warn_onefile_opt["_warnOnefileOnlyOption()"]
        warn_module_opt["_warningModuleModeOnlyOption()"]
    end
    
    subgraph "Option-specific Accessors"
        get_onefile_spec["getOutputFilename()"]
        get_include_pkgs["getShallFollowModules()"]
        get_python_flags["getPythonFlags()"]
        get_compilation_mode["getCompilationMode()"]
    end

    make_parser --> base_parser
    base_parser --> include_group
    base_parser --> follow_group
    base_parser --> onefile_group
    base_parser --> data_group
    base_parser --> dll_group
    base_parser --> metadata_group
    base_parser --> warnings_group
    base_parser --> execute_group
    base_parser --> compilation_group
    
    include_group --> parse_args_func
    follow_group --> parse_args_func
    onefile_group --> parse_args_func
    data_group --> parse_args_func
    
    parse_args_func --> check_onefile_spec
    parse_args_func --> check_data_dir
    parse_args_func --> check_filename_only
    parse_args_func --> warn_onefile_opt
    parse_args_func --> warn_module_opt
    
    parse_args_func --> get_onefile_spec
    parse_args_func --> get_include_pkgs
    parse_args_func --> get_python_flags
    parse_args_func --> get_compilation_mode
```

**Major Option Groups:**

| Group Variable | Purpose | Key Options | Created At |
|----------------|---------|-------------|------------|
| `include_group` | Control module/package inclusion | `--include-package`, `--include-module` | [nuitka/OptionParsing.py:214]() |
| `follow_group` | Control import following | `--follow-imports`, `--nofollow-import-to` | [nuitka/OptionParsing.py:303]() |
| `onefile_group` | Onefile-specific options | `--onefile-tempdir-spec`, `--onefile-cache-mode` | [nuitka/OptionParsing.py:360]() |
| `data_group` | Data file inclusion | `--include-data-files`, `--include-package-data` | [nuitka/OptionParsing.py:441]() |
| `warnings_group` | Warning controls | `--warn-implicit-exceptions`, `--assume-yes-for-downloads` | [nuitka/OptionParsing.py:615]() |
| `compilation_group` | Compilation behavior | `--full-compat`, `--python-flag` | [nuitka/OptionParsing.py:701]() |

Sources: [nuitka/OptionParsing.py:74](), [nuitka/OptionParsing.py:214-300](), [nuitka/OptionParsing.py:360-439](), [nuitka/Options.py:272-293]()

## Command-Line Usage Patterns

### Entry Point Detection

Nuitka automatically detects how it's being invoked and adjusts behavior accordingly:

```bash
# Primary recommended method
python -m nuitka [options] your_script.py

# Direct executable (if installed)
nuitka [options] your_script.py

# Compile-and-run mode (sets is_nuitka_run=True)
nuitka-run [options] your_script.py
```

The `is_nuitka_run` flag is determined in `OptionParsing.py` based on the binary name and affects default behavior for the `--run` option.

Sources: [nuitka/OptionParsing.py:40-51](), [nuitka/OptionParsing.py:660-666]()

### Option Processing Flow with State Management

The option processing flow involves parsing, validation, and state initialization. The `parseArgs()` function in [nuitka/Options.py:467]() is the central coordinator:

```mermaid
sequenceDiagram
    participant CLI as "Command Line"
    participant OptionParsing as "OptionParsing.parseOptions()"
    participant Options as "Options.parseArgs()"
    participant States as "nuitka.States"
    participant Tracing as "nuitka.Tracing"
    participant Special as "runSpecialCommandsFromOptions()"

    CLI->>OptionParsing: sys.argv
    OptionParsing->>OptionParsing: Detect is_nuitka_run from binary name
    OptionParsing->>OptionParsing: Create parser with makeOptionsParser()
    OptionParsing->>OptionParsing: Parse options with parser.parse_args()
    OptionParsing->>Options: Return (is_nuitka_run, options, positional_args, extra_args)
    
    Options->>Options: Set global variables
    Note over Options: options, positional_args,<br/>extra_args, is_nuitka_run
    
    Options->>States: states.is_debug = _isDebug()
    Options->>States: states.is_verbose = options.verbose
    Options->>States: states.is_full_compat = _isFullCompat()
    
    Options->>Tracing: setQuiet() if options.quiet
    Options->>Tracing: enableProgressBar() if needed
    Options->>Tracing: Configure optimization_logger
    
    Options->>Options: Validate compilation mode
    Options->>Options: checkPathSpec() for path options
    Options->>Options: _checkOnefileTargetSpec() if onefile
    Options->>Options: _warnOnefileOnlyOption() checks
    
    Options->>Special: runSpecialCommandsFromOptions(options)
    Special->>Special: Check for --version, --clean-caches, etc.
    
    Note over Options: Global state initialized and validated<br/>Ready for MainControl
```

**State Initialization Functions:**

| Function | Module | Purpose | Called From |
|----------|--------|---------|-------------|
| `_isDebug()` | Options.py | Determine debug mode | `parseArgs()` |
| `_isFullCompat()` | Options.py | Check full compatibility mode | `parseArgs()` |
| `setQuiet()` | Tracing.py | Disable non-essential output | `parseArgs()` |
| `enableProgressBar()` | Progress.py | Enable progress display | `parseArgs()` |
| `checkPathSpec()` | Options.py | Validate path specifications | `parseArgs()` |

Sources: [nuitka/Options.py:467-555](), [nuitka/OptionParsing.py:24-28](), [nuitka/States.py](), [nuitka/Tracing.py:67]()

## Compilation Modes

Nuitka offers several compilation modes for different use cases:

```mermaid
flowchart LR
    source["Python Source"]

    subgraph "Compilation Modes"
        direction TB
        accelerated["Accelerated Mode
        (Default)"]
        standalone["Standalone Mode
        (--standalone)"]
        onefile["Onefile Mode
        (--onefile)"]
        module["Module Mode
        (--module)"]
        package["Package Mode"]
        app["App Mode
        (--mode=app)"]
    end

    source --> accelerated
    source --> standalone
    source --> onefile
    source --> module
    source --> package
    source --> app

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef mode fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class source,accelerated,standalone,onefile,module,package,app mode;
```

You specify the mode using command-line arguments:

| Mode | Command | Description |
|------|---------|-------------|
| Accelerated | `python -m nuitka your_script.py` | Default mode - creates an executable dependent on Python installation |
| Standalone | `python -m nuitka --standalone your_script.py` | Creates a folder with an executable and all dependencies |
| Onefile | `python -m nuitka --onefile your_script.py` | Creates a single executable file for distribution |
| Module | `python -m nuitka --module your_module.py` | Compiles a Python module to an extension module |
| Package | `python -m nuitka --module some_package` | Compiles a whole package and its sub-modules |
| App | `python -m nuitka --mode=app your_script.py` | Creates app bundle on macOS, onefile on other platforms |

You can also use the newer `--mode` option:

```bash
python -m nuitka --mode=standalone your_script.py
```

Sources: [nuitka/OptionParsing.py:96-113](), [nuitka/Options.py:539-568](), [README.rst:358-451]()

## Basic Use Cases

### Simple Program Compilation

To compile a Python script into an executable:

```bash
python -m nuitka your_script.py
```

This produces `your_script.exe` on Windows or `your_script.bin` on other platforms.

Sources: [README.rst:329-347]()

### Creating a Standalone Application

To create a standalone application that doesn't require a Python installation:

```bash
python -m nuitka --standalone your_script.py
```

This creates a `your_script.dist` directory containing the executable and all necessary files.

Sources: [README.rst:347-356](), [README.rst:489-507]()

### Creating a Single Executable File

To create a single file that's easy to distribute:

```bash
python -m nuitka --onefile your_script.py
```

This creates a single executable that contains all dependencies.

Sources: [README.rst:355-358](), [nuitka/OptionParsing.py:137-146]()

### Compiling a Python Module

To compile a single Python module:

```bash
python -m nuitka --module your_module.py
```

This creates a `your_module.so` (or similar extension depending on platform) that can be imported like a regular Python module.

Sources: [README.rst:416-435](), [nuitka/OptionParsing.py:86-93]()

## Option Categories and Processing

### Core Option Groups

Nuitka organizes command-line options into logical groups, each handled by specific parser sections:

| Group | Key Options | Handler |
|-------|-------------|---------|
| Basic | `--version`, `--mode`, `--run` | Basic parser setup |
| Include Control | `--include-package`, `--include-module` | `include_group` |
| Follow Control | `--follow-imports`, `--nofollow-import-to` | `follow_group` |
| Onefile Options | `--onefile-tempdir-spec`, `--onefile-cache-mode` | `onefile_group` |
| Data Files | `--include-data-files`, `--include-package-data` | `data_group` |
| Compilation | `--full-compat`, `--python-flag` | `compilation_group` |
| Warnings | `--warn-implicit-exceptions`, `--assume-yes-for-downloads` | `warnings_group` |

Sources: [nuitka/OptionParsing.py:214-292](), [nuitka/OptionParsing.py:351-429](), [nuitka/OptionParsing.py:605-653]()

### Path Specification Validation

Nuitka includes comprehensive path validation through `checkPathSpec()` in [nuitka/Options.py:134](). This function is critical for validating path-based options:

**Runtime Variables and Validation Rules**

The `checkPathSpec()` function validates path specifications that can contain runtime variables:

| Variable | Description | Allowed Position | Example |
|----------|-------------|------------------|---------|
| `{TEMP}` | System temp directory | Start only | `{TEMP}/myapp` |
| `{CACHE_DIR}` | User cache directory | Start only | `{CACHE_DIR}/data` |
| `{HOME}` | User home directory | Start only | `{HOME}/.myapp` |
| `{PROGRAM}` | Full program path | Start only | `{PROGRAM}_backup` |
| `{PROGRAM_DIR}` | Program directory | Start only | `{PROGRAM_DIR}/data` |
| `{PROGRAM_BASE}` | Program basename | Anywhere | `log_{PROGRAM_BASE}.txt` |
| `{COMPANY}` | Company name | Anywhere | Requires `--company-name` |
| `{PRODUCT}` | Product name | Anywhere | Requires `--product-name` |
| `{VERSION}` | Version tuple | Anywhere | Requires version option |
| `{PID}` | Process ID | Anywhere | Dynamic value |
| `{TIME}` | Timestamp | Anywhere | Dynamic value |
| `{NONE}` | Disable feature | Alone only | Must be entire value |
| `{NULL}` | Set to null | Alone only | Must be entire value |

**Path Validation Checks:**

```mermaid
flowchart TD
    input["Path Spec Input"]
    
    subgraph "checkPathSpec Function"
        convert["_convertOldStylePathSpecQuotes()"]
        normalize["getNormalizedPath()"]
        check_newline["Check for newlines"]
        check_special["Check {NONE}/{NULL} usage"]
        check_deps["Check required dependencies<br/>{COMPANY}, {PRODUCT}, {VERSION}"]
        check_braces["Check matching braces"]
        check_nesting["Check for nesting"]
        check_vars["Validate variable names<br/>against run_time_variable_names"]
        check_position["Check absolute path positions"]
        check_legal["isLegalPath() validation"]
    end
    
    output["Validated Path Spec"]

    input --> convert
    convert --> normalize
    normalize --> check_newline
    check_newline --> check_special
    check_special --> check_deps
    check_deps --> check_braces
    check_braces --> check_nesting
    check_nesting --> check_vars
    check_vars --> check_position
    check_position --> check_legal
    check_legal --> output
```

**Usage Examples:**

```bash
# Valid: Temporary location with dynamic values
--onefile-tempdir-spec='{TEMP}/onefile_{PID}_{TIME}'

# Valid: Static cache location with company/product
--onefile-tempdir-spec='{CACHE_DIR}/{COMPANY}/{PRODUCT}/{VERSION}'

# Valid: Program-relative path
--include-data-files=/path/to/files/*.txt={PROGRAM_DIR}/data/

# Invalid: Nested variables not allowed
--onefile-tempdir-spec='{TEMP}/{CACHE_DIR}/bad'  # Error!

# Invalid: Absolute path variables must be at start
--onefile-tempdir-spec='prefix_{TEMP}/bad'  # Error!
```

The `run_time_variable_names` list is defined in [nuitka/OptionParsing.py:26]() and contains all valid runtime variable names.

Sources: [nuitka/Options.py:134-269](), [nuitka/OptionParsing.py:26-27](), [nuitka/Options.py:272-312]()

### Python Flags Processing

The `--python-flag` option accepts multiple Python runtime flags:

| Flag | Alias | Effect |
|------|--------|--------|
| `-S` | `no_site` | Don't import site module |
| `-O` | `no_asserts` | Remove assert statements |
| `-u` | `unbuffered` | Unbuffered output |
| `static_hashes` | | Disable hash randomization |
| `no_warnings` | | Suppress runtime warnings |
| `no_docstrings` | | Remove docstrings |
| `isolated` | | Isolated mode |
| `-P` | `safe_path` | Safe path mode |

Sources: [nuitka/OptionParsing.py:144-159]()

## Verification Example

Let's look at a simple verification example:

1. Create a Python file called `hello.py`:

```python
def talk(message):
    return "Talk " + message

def main():
    print(talk("Hello World"))

if __name__ == "__main__":
    main()
```

2. Test it with Python:

```bash
python hello.py
```

3. Compile it with Nuitka:

```bash
python -m nuitka hello.py
```

4. Run the compiled executable:

```bash
./hello.exe  # or ./hello.bin on non-Windows platforms
```

Sources: [README.rst:297-346]()

## Version Information

To check your Nuitka version and display system information:

```bash
python -m nuitka --version
```

This shows the Nuitka version, Python version, operating system, and compiler details.

Sources: [nuitka/Version.py:26-33](), [nuitka/Options.py:302-350]()

---

# Page: Core Compilation Pipeline

# Core Compilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nuitka/MainControl.py](nuitka/MainControl.py)
- [nuitka/build/Backend.scons](nuitka/build/Backend.scons)
- [nuitka/build/CCompilerVersion.scons](nuitka/build/CCompilerVersion.scons)
- [nuitka/build/Offsets.scons](nuitka/build/Offsets.scons)
- [nuitka/build/Onefile.scons](nuitka/build/Onefile.scons)
- [nuitka/build/SconsCompilerSettings.py](nuitka/build/SconsCompilerSettings.py)
- [nuitka/build/SconsInterface.py](nuitka/build/SconsInterface.py)
- [nuitka/build/SconsPythonBuild.py](nuitka/build/SconsPythonBuild.py)
- [nuitka/build/SconsUtils.py](nuitka/build/SconsUtils.py)
- [nuitka/freezer/Onefile.py](nuitka/freezer/Onefile.py)
- [nuitka/nodes/BuiltinTypeNodes.py](nuitka/nodes/BuiltinTypeNodes.py)
- [nuitka/optimizations/OptimizeBuiltinCalls.py](nuitka/optimizations/OptimizeBuiltinCalls.py)
- [nuitka/tools/general/generate_header/GenerateHeader.py](nuitka/tools/general/generate_header/GenerateHeader.py)
- [nuitka/tree/Building.py](nuitka/tree/Building.py)
- [nuitka/tree/ComplexCallHelperFunctions.py](nuitka/tree/ComplexCallHelperFunctions.py)
- [nuitka/tree/ReformulationAssignmentStatements.py](nuitka/tree/ReformulationAssignmentStatements.py)
- [nuitka/tree/ReformulationBooleanExpressions.py](nuitka/tree/ReformulationBooleanExpressions.py)
- [nuitka/tree/ReformulationCallExpressions.py](nuitka/tree/ReformulationCallExpressions.py)
- [nuitka/tree/ReformulationClasses.py](nuitka/tree/ReformulationClasses.py)
- [nuitka/tree/ReformulationClasses3.py](nuitka/tree/ReformulationClasses3.py)
- [nuitka/tree/ReformulationComparisonExpressions.py](nuitka/tree/ReformulationComparisonExpressions.py)
- [nuitka/tree/ReformulationContractionExpressions.py](nuitka/tree/ReformulationContractionExpressions.py)
- [nuitka/tree/ReformulationDictionaryCreation.py](nuitka/tree/ReformulationDictionaryCreation.py)
- [nuitka/tree/ReformulationExecStatements.py](nuitka/tree/ReformulationExecStatements.py)
- [nuitka/tree/ReformulationFunctionStatements.py](nuitka/tree/ReformulationFunctionStatements.py)
- [nuitka/tree/ReformulationLambdaExpressions.py](nuitka/tree/ReformulationLambdaExpressions.py)
- [nuitka/tree/ReformulationSequenceCreation.py](nuitka/tree/ReformulationSequenceCreation.py)
- [nuitka/tree/ReformulationTryExceptStatements.py](nuitka/tree/ReformulationTryExceptStatements.py)
- [nuitka/tree/ReformulationTryFinallyStatements.py](nuitka/tree/ReformulationTryFinallyStatements.py)
- [nuitka/tree/ReformulationWithStatements.py](nuitka/tree/ReformulationWithStatements.py)
- [nuitka/tree/VariableClosure.py](nuitka/tree/VariableClosure.py)

</details>



This document describes Nuitka's end-to-end compilation process from Python source code to native binary. It covers the orchestration logic in `MainControl.py` and the major transformation phases: AST building, node tree construction, optimization, C code generation, and binary compilation.

For details on specific pipeline stages, see:
- AST building and node representation: [AST Building and Node Representation](#2.1)
- Optimization algorithms and reformulation: [Code Optimization and Reformulation](#2.2)
- C compilation and linking: [Build System and SCons Integration](#2.3)

---

## Pipeline Overview

Nuitka compiles Python programs through a multi-stage pipeline where each stage transforms the representation of the program. The main control flow is orchestrated by `MainControl.py`, which coordinates all compilation phases.

```mermaid
flowchart TD
    Start["Python Source Files"] --> Parse["Parse to Python AST<br/>(ast module)"]
    Parse --> Build["Build Nuitka Node Tree<br/>Building.buildMainModuleTree()"]
    Build --> Closure["Variable Closure Resolution<br/>VariableClosure.completeVariableClosures()"]
    Closure --> OptLoop["Optimization Loop<br/>Optimization.optimizeModules()"]
    
    OptLoop --> OptPass["Optimization Pass<br/>TraceCollections"]
    OptPass --> Changes{"Changes Made?"}
    Changes -->|Yes| OptLoop
    Changes -->|No| Finalize["Finalization<br/>Finalization.prepareCodeGeneration()"]
    
    Finalize --> CodeGen["C Code Generation<br/>CodeGeneration.generateModuleCode()"]
    CodeGen --> CFiles["C Source Files<br/>(__helpers.c, __constants.c, module_*.c)"]
    CFiles --> Scons["SCons Compilation<br/>Backend.scons"]
    Scons --> Binary["Native Binary<br/>(.exe/.so/.pyd)"]
```

**Sources:** [nuitka/MainControl.py:1-1228](), [nuitka/tree/Building.py:1-1473](), [nuitka/optimizations/Optimization.py]()

---

## Main Control Flow

The `MainControl.py` module orchestrates the entire compilation process through several key functions that execute sequentially.

### Entry Point and Initialization

The `_main()` function serves as the primary entry point after command-line parsing. It initializes the compilation environment and coordinates all phases.

```mermaid
flowchart LR
    Entry["_main()"] --> Init["Initialize<br/>(options, plugins, PGO)"]
    Init --> Create["_createMainModule()"]
    Create --> Compile["compileTree()"]
    Compile --> Post["Post-Processing<br/>(standalone, onefile)"]
```

**Key Functions:**

| Function | Location | Purpose |
|----------|----------|---------|
| `_main()` | [nuitka/MainControl.py:1045-1228]() | Main orchestration entry point |
| `setupImportingFromOptions()` | [nuitka/MainControl.py:1091]() | Configure import system |
| `setupValueTraceFromOptions()` | [nuitka/MainControl.py:1094]() | Initialize optimization traces |
| `onCompilationStartChecks()` | [nuitka/MainControl.py:1097]() | Plugin pre-compilation hooks |

**Sources:** [nuitka/MainControl.py:1045-1228]()

---

## Phase 1: Module Tree Construction

The `_createMainModule()` function builds the initial node tree from Python source code. This phase involves parsing, tree building, and initial module discovery.

```mermaid
flowchart TD
    Start["_createMainModule()"] --> Hook["onBeforeCodeParsing()<br/>(plugin hook)"]
    Hook --> Parse["buildMainModuleTree()<br/>(source_code)"]
    
    Parse --> AST["Python AST<br/>(ast.parse)"]
    AST --> NodeTree["Nuitka Node Tree<br/>(node objects)"]
    
    NodeTree --> Scan["Scan Entry Points<br/>(packages, modules)"]
    Scan --> Plugin["onModuleInitialSet()<br/>(plugin hook)"]
    Plugin --> Opt["optimizeModules()"]
```

**Key Operations:**

1. **Parse Source Code:** Convert Python source to AST using the `ast` module
2. **Build Node Tree:** Transform AST into Nuitka's internal node representation
3. **Scan Modules:** Process `--include-package` and `--follow-imports` directives
4. **Plugin Initialization:** Allow plugins to add implicit dependencies

**Main Functions:**

| Function | Location | Purpose |
|----------|----------|---------|
| `_createMainModule()` | [nuitka/MainControl.py:203-355]() | Orchestrates module tree construction |
| `buildMainModuleTree()` | [nuitka/tree/Building.py:998-1154]() | Builds main module from source |
| `scanIncludedPackage()` | [nuitka/MainControl.py:291-294]() | Includes entire packages |
| `onModuleInitialSet()` | [nuitka/MainControl.py:323]() | Plugin hook for initial module set |

**Sources:** [nuitka/MainControl.py:203-355](), [nuitka/tree/Building.py:998-1154]()

---

## Phase 2: Optimization

The optimization phase repeatedly refines the node tree until no further improvements can be made. This is a multi-pass process coordinated by `optimizeModules()`.

### Optimization Loop Structure

```mermaid
flowchart TD
    Start["optimizeModules()"] --> Pass["Optimization Pass N"]
    Pass --> Module["For each module:<br/>module.computeModule()"]
    
    Module --> Trace["TraceCollection<br/>(variable tracking)"]
    Trace --> Node["For each node:<br/>node.computeExpression()"]
    
    Node --> Transform["Apply transformations<br/>(constant folding, etc.)"]
    Transform --> Record["Record changes"]
    
    Record --> Check{"Changes in<br/>this pass?"}
    Check -->|Yes| Pass
    Check -->|No 2x| Done["Optimization Complete"]
    
    Done --> Finalize["prepareCodeGeneration()"]
```

**Optimization Mechanisms:**

| Mechanism | Implementation | Purpose |
|-----------|----------------|---------|
| Constant Propagation | `computeExpressionOperation*` | Evaluate constant expressions at compile time |
| Dead Code Elimination | `computeStatementDel*` | Remove unreachable code |
| Type Specialization | Shape analysis | Generate specialized code paths |
| Trace Collection | `TraceCollections.py` | Track variable states and constraints |

**Key Files:**

- [nuitka/optimizations/Optimization.py]() - Main optimization loop
- [nuitka/optimizations/TraceCollections.py]() - Variable state tracking
- [nuitka/nodes/*/]() - Node-specific `computeExpression()` methods

**Sources:** [nuitka/optimizations/Optimization.py](), [nuitka/MainControl.py:329]()

---

## Phase 3: Code Generation

After optimization, the `makeSourceDirectory()` function generates C source files from the optimized node tree.

### Code Generation Process

```mermaid
flowchart TD
    Start["makeSourceDirectory()"] --> Prepare["Finalization.prepareCodeGeneration()"]
    Prepare --> Pick["pickSourceFilenames()<br/>(assign C filenames)"]
    
    Pick --> Progress["Setup Progress Bar"]
    Progress --> Loop["For each compiled module"]
    
    Loop --> Gen["generateModuleCode()<br/>(module, data_filename)"]
    Gen --> Write["writeSourceCode()<br/>(c_filename, source_code)"]
    Write --> Loop
    
    Loop --> Helpers["generateHelpersCode()<br/>(__helpers.c/h)"]
    Helpers --> Constants["Generate Constants<br/>(__constants.c/h)"]
    Constants --> Loader["Generate Loader<br/>(__loader.c)"]
```

**Generated C Files:**

| File Pattern | Purpose | Generated By |
|--------------|---------|--------------|
| `module.*.c` | Module-specific code | `generateModuleCode()` [nuitka/MainControl.py:527-534]() |
| `__helpers.c` | Runtime helper functions | `generateHelpersCode()` [nuitka/MainControl.py:543-551]() |
| `__constants.c` | Constant data blob | `generateHelpersCode()` [nuitka/MainControl.py:554-561]() |
| `__loader.c` | Module loading code | `LoaderCodes.getMetaPathLoaderBodyCode()` [nuitka/MainControl.py:976-980]() |

**Key Functions:**

| Function | Location | Purpose |
|----------|----------|---------|
| `makeSourceDirectory()` | [nuitka/MainControl.py:452-562]() | Orchestrates C code generation |
| `pickSourceFilenames()` | [nuitka/MainControl.py:369-449]() | Assigns unique C filenames to modules |
| `generateModuleCode()` | [nuitka/code_generation/CodeGeneration.py]() | Generates C code for a module |
| `generateHelpersCode()` | [nuitka/code_generation/CodeGeneration.py]() | Generates helper and constant code |

**Sources:** [nuitka/MainControl.py:452-562](), [nuitka/code_generation/CodeGeneration.py]()

---

## Phase 4: Binary Compilation

The `runSconsBackend()` function invokes SCons to compile the generated C code into a native binary.

### SCons Backend Architecture

```mermaid
flowchart TD
    Start["runSconsBackend()"] --> Options["getCommonSconsOptions()<br/>(prepare build settings)"]
    Options --> Config["Configure scons_options:<br/>- source_dir<br/>- result_exe<br/>- Python flags<br/>- compiler settings"]
    
    Config --> PGO{"PGO Mode?"}
    PGO -->|python| PGOPython["Generate & Run PGO Binary<br/>_runPythonPgoBinary()"]
    PGO -->|c| PGOGen["Generate Phase:<br/>scons with pgo_mode=generate<br/>_runCPgoBinary()"]
    PGO -->|no| Build
    
    PGOPython --> Build
    PGOGen --> PGOUse["Use Phase:<br/>scons with pgo_mode=use"]
    PGOUse --> Build
    
    Build["runScons()<br/>(scons_options, env_values)"] --> Scons["Backend.scons<br/>(compiler setup)"]
    Scons --> Compile["C Compiler<br/>(gcc/clang/MSVC)"]
    Compile --> Link["Linker<br/>(link against Python)"]
    Link --> Result["Binary Output<br/>(result_exe)"]
```

**SCons Configuration:**

| Option | Purpose | Set In |
|--------|---------|--------|
| `source_dir` | Directory with generated C files | [nuitka/MainControl.py:683-685]() |
| `result_exe` | Output binary path | [nuitka/MainControl.py:701-703]() |
| `debug_mode` | Enable debug symbols | [nuitka/MainControl.py:687]() |
| `lto_mode` | Link-time optimization | [nuitka/build/SconsCompilerSettings.py:133-282]() |
| `pgo_mode` | Profile-guided optimization | [nuitka/MainControl.py:809-847]() |

**Key Functions:**

| Function | Location | Purpose |
|----------|----------|---------|
| `runSconsBackend()` | [nuitka/MainControl.py:677-863]() | Orchestrates SCons compilation |
| `getCommonSconsOptions()` | [nuitka/build/SconsInterface.py:512-689]() | Prepares build configuration |
| `runScons()` | [nuitka/build/SconsInterface.py:377-458]() | Executes SCons build |

**Sources:** [nuitka/MainControl.py:677-863](), [nuitka/build/SconsInterface.py:377-458](), [nuitka/build/Backend.scons:1-910]()

---

## Main Compilation Function

The `compileTree()` function ties together code generation and binary compilation.

```mermaid
flowchart TD
    Start["compileTree()"] --> Memory1["reportMemoryUsage()<br/>('before_c_code_generation')"]
    Memory1 --> Generate["makeSourceDirectory()<br/>(generate C files)"]
    
    Generate --> Memory2["reportMemoryUsage()<br/>('before_running_scons')"]
    Memory2 --> Stats["printInstanceCounterStats()<br/>(if isShowMemory())"]
    
    Stats --> Report["Reports.doMissingOptimizationReport()"]
    Report --> DataComp["runDataComposer()<br/>(optimize constants)"]
    
    DataComp --> Extra["writeExtraCodeFiles()<br/>(plugin hook)"]
    Extra --> Scons["runSconsBackend()"]
    
    Scons --> Success{"Compilation<br/>Success?"}
    Success -->|Yes| Return["Return (result, options)"]
    Success -->|No| Error["Compilation Failed"]
```

**Sources:** [nuitka/MainControl.py:945-1019]()

---

## Data Flow Through Pipeline

The following diagram shows how the program representation transforms through each compilation stage:

```mermaid
flowchart LR
    subgraph Input
        Source["Python Source Code<br/>.py files"]
    end
    
    subgraph "Stage 1: Parsing"
        AST["Python AST<br/>ast.Module"]
    end
    
    subgraph "Stage 2: Building"
        Nodes["Nuitka Node Tree<br/>CompiledPythonModule<br/>ExpressionFunctionBody<br/>StatementAssignment<br/>etc."]
    end
    
    subgraph "Stage 3: Optimization"
        OptNodes["Optimized Nodes<br/>(constants folded,<br/>dead code removed)"]
    end
    
    subgraph "Stage 4: Generation"
        CCode["C Source Code<br/>module.*.c<br/>__helpers.c<br/>__constants.c"]
    end
    
    subgraph "Stage 5: Compilation"
        Binary["Native Binary<br/>.exe / .so / .pyd"]
    end
    
    Source --> AST
    AST --> Nodes
    Nodes --> OptNodes
    OptNodes --> CCode
    CCode --> Binary
```

**Sources:** [nuitka/MainControl.py:1-1228]()

---

## Module Registry

Throughout compilation, the `ModuleRegistry` tracks all discovered modules and their compilation status.

**Key Registry Functions:**

| Function | Purpose |
|----------|---------|
| `addRootModule()` | Register a root module for compilation |
| `getDoneModules()` | Get all modules that have been processed |
| `getCompiledModules()` | Get only compiled Python modules |
| `getUncompiledTechnicalModules()` | Get frozen bytecode modules |
| `hasDoneModule()` | Check if a module has been processed |

**Usage in Pipeline:**

1. **Module Discovery:** Modules are added as they're discovered during tree building
2. **Optimization:** `optimizeModules()` iterates over all registered modules
3. **Code Generation:** `makeSourceDirectory()` generates C code for compiled modules
4. **Reporting:** Various stages query the registry for statistics

**Sources:** [nuitka/ModuleRegistry.py](), [nuitka/MainControl.py:347-364](), [nuitka/MainControl.py:474-502]()

---

## Output Directory Management

The `OutputDirectories` module manages all paths used during compilation.

```mermaid
flowchart TD
    Main["OutputDirectories"] --> Source["getSourceDirectoryPath()<br/>(C source files)"]
    Main --> Result["getResultFullpath()<br/>(binary output)"]
    Main --> Standalone["Standalone Paths<br/>(distribution folder)"]
    
    Source --> Normal["Normal:<br/>{output-dir}/<br>module.build/"]
    Source --> Onefile["Onefile:<br/>{output-dir}/<br>module.onefile-build/"]
    
    Result --> Binary["Binary Path:<br/>{output-dir}/<br>module.exe"]
    Result --> OnefileBin["Onefile Binary:<br/>{output-dir}/<br>module.onefile.exe"]
    
    Standalone --> Dist["Dist Folder:<br/>{output-dir}/<br>module.dist/"]
```

**Key Functions:**

| Function | Purpose |
|----------|---------|
| `getSourceDirectoryPath()` | Get build directory for C files |
| `getResultFullpath()` | Get output binary path |
| `initStandaloneDirectory()` | Create standalone distribution folder |
| `setMainModule()` | Register the main module for path computation |

**Sources:** [nuitka/OutputDirectories.py](), [nuitka/MainControl.py:258-265]()

---

## Error Handling

The compilation pipeline includes error handling at multiple levels:

**Syntax Errors:**
- Caught during AST parsing in `buildMainModuleTree()`
- Handled by `handleSyntaxError()` with enhanced error messages
- Source: [nuitka/MainControl.py:1021-1043](), [nuitka/MainControl.py:1104-1108]()

**Compilation Failures:**
- SCons compilation errors reported via `readSconsErrorReport()`
- Memory issues tracked with `reportMemoryUsage()`
- Source: [nuitka/MainControl.py:1117-1123]()

**Plugin Errors:**
- Plugin hooks can abort compilation via `sysexit()`
- Validation performed in `onCompilationStartChecks()`
- Source: [nuitka/MainControl.py:1097]()

**Sources:** [nuitka/MainControl.py:1021-1043](), [nuitka/MainControl.py:1104-1123]()

---

## Performance Profiling

The pipeline includes built-in profiling capabilities:

**Compile-Time Profiling:**
```python
with withProfiling(
    name="code-generation",
    logger=code_generation_logger,
    enabled=isCompileTimeProfile()
):
    makeSourceDirectory()
```

**Memory Tracking:**
- `reportMemoryUsage()` at key pipeline stages
- `printInstanceCounterStats()` for node allocation tracking
- Progress bars with `setupProgressBar()` / `reportProgressBar()`

**Sources:** [nuitka/MainControl.py:953-968](), [nuitka/MainControl.py:990-1000]()

---

## Summary

The Nuitka compilation pipeline follows a clear sequential flow:

1. **Parse & Build** (`_createMainModule`): Python source → AST → Node Tree
2. **Optimize** (`optimizeModules`): Multi-pass optimization until fixpoint
3. **Generate** (`makeSourceDirectory`): Node Tree → C Source Files
4. **Compile** (`runSconsBackend`): C Files → Native Binary

Each phase is orchestrated by `MainControl.py`, with specialized modules handling the details of each transformation. The pipeline is designed to be extensible through plugins and supports multiple output modes (module, standalone, onefile).

**Sources:** [nuitka/MainControl.py:1-1228](), [nuitka/tree/Building.py:1-1473](), [nuitka/optimizations/Optimization.py](), [nuitka/code_generation/CodeGeneration.py](), [nuitka/build/SconsInterface.py:1-689]()

---

# Page: AST Building and Node Representation

# AST Building and Node Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nuitka/BytecodeCaching.py](nuitka/BytecodeCaching.py)
- [nuitka/ModuleRegistry.py](nuitka/ModuleRegistry.py)
- [nuitka/Variables.py](nuitka/Variables.py)
- [nuitka/nodes/BuiltinTypeNodes.py](nuitka/nodes/BuiltinTypeNodes.py)
- [nuitka/nodes/FunctionNodes.py](nuitka/nodes/FunctionNodes.py)
- [nuitka/nodes/ModuleNodes.py](nuitka/nodes/ModuleNodes.py)
- [nuitka/nodes/NodeBases.py](nuitka/nodes/NodeBases.py)
- [nuitka/nodes/OutlineNodes.py](nuitka/nodes/OutlineNodes.py)
- [nuitka/nodes/VariableAssignNodes.py](nuitka/nodes/VariableAssignNodes.py)
- [nuitka/nodes/VariableDelNodes.py](nuitka/nodes/VariableDelNodes.py)
- [nuitka/optimizations/Optimization.py](nuitka/optimizations/Optimization.py)
- [nuitka/optimizations/OptimizeBuiltinCalls.py](nuitka/optimizations/OptimizeBuiltinCalls.py)
- [nuitka/optimizations/TraceCollections.py](nuitka/optimizations/TraceCollections.py)
- [nuitka/optimizations/ValueTraces.py](nuitka/optimizations/ValueTraces.py)
- [nuitka/reports/Reports.py](nuitka/reports/Reports.py)
- [nuitka/tree/Building.py](nuitka/tree/Building.py)
- [nuitka/tree/ComplexCallHelperFunctions.py](nuitka/tree/ComplexCallHelperFunctions.py)
- [nuitka/tree/ReformulationAssignmentStatements.py](nuitka/tree/ReformulationAssignmentStatements.py)
- [nuitka/tree/ReformulationBooleanExpressions.py](nuitka/tree/ReformulationBooleanExpressions.py)
- [nuitka/tree/ReformulationCallExpressions.py](nuitka/tree/ReformulationCallExpressions.py)
- [nuitka/tree/ReformulationClasses.py](nuitka/tree/ReformulationClasses.py)
- [nuitka/tree/ReformulationClasses3.py](nuitka/tree/ReformulationClasses3.py)
- [nuitka/tree/ReformulationComparisonExpressions.py](nuitka/tree/ReformulationComparisonExpressions.py)
- [nuitka/tree/ReformulationContractionExpressions.py](nuitka/tree/ReformulationContractionExpressions.py)
- [nuitka/tree/ReformulationDictionaryCreation.py](nuitka/tree/ReformulationDictionaryCreation.py)
- [nuitka/tree/ReformulationExecStatements.py](nuitka/tree/ReformulationExecStatements.py)
- [nuitka/tree/ReformulationFunctionStatements.py](nuitka/tree/ReformulationFunctionStatements.py)
- [nuitka/tree/ReformulationLambdaExpressions.py](nuitka/tree/ReformulationLambdaExpressions.py)
- [nuitka/tree/ReformulationSequenceCreation.py](nuitka/tree/ReformulationSequenceCreation.py)
- [nuitka/tree/ReformulationTryExceptStatements.py](nuitka/tree/ReformulationTryExceptStatements.py)
- [nuitka/tree/ReformulationTryFinallyStatements.py](nuitka/tree/ReformulationTryFinallyStatements.py)
- [nuitka/tree/ReformulationWithStatements.py](nuitka/tree/ReformulationWithStatements.py)
- [nuitka/tree/VariableClosure.py](nuitka/tree/VariableClosure.py)

</details>



This page explains how Nuitka transforms Python source code into its internal node tree representation. The process begins with parsing Python source into an Abstract Syntax Tree (AST) using Python's built-in `ast` module, then converts this AST into Nuitka's custom node structure. This includes comprehensive variable management and closure handling systems that track variable scope and lifetime.

For information about code optimization and reformulation, see [Code Optimization and Reformulation](#2.2).

## AST Building Process

The AST building process starts with Python's AST and transforms it into Nuitka's node tree. This transformation is primarily implemented in `nuitka/tree/Building.py`.

### AST to Nuitka Tree Transformation

```mermaid
flowchart TD
    PythonCode["Python Source Code"] --> parseSourceCodeToAst["parseSourceCodeToAst()"]
    parseSourceCodeToAst --> PythonAST["Python AST (ast module)"]
    PythonAST --> buildParseTree["buildParseTree()"]
    
    subgraph TreeBuilding["Tree Building (Building.py)"]
        buildParseTree --> buildNode["buildNode()"]
        buildNode --> setBuildingDispatchers["setBuildingDispatchers()"]
        
        setBuildingDispatchers --> SpecificBuilders["Specific Node Builders"]
        
        subgraph SpecificBuilders["Node Builder Functions"]
            buildVariableReferenceNode["buildVariableReferenceNode()"]
            buildAssignNode["buildAssignNode()"] 
            buildConditionNode["buildConditionNode()"]
            buildFunctionNode["buildFunctionNode()"]
            buildClassNode["buildClassNode()"]
        end
    end
    
    buildParseTree --> NuitkaTree["Nuitka Node Tree"]
    NuitkaTree --> completeVariableClosures["completeVariableClosures()"]
    completeVariableClosures --> FinalTree["Final Node Tree with Variable Closures"]
```

Sources: [nuitka/tree/Building.py:4-36](), [nuitka/tree/Building.py:204-219](), [nuitka/tree/Building.py:711-781]()

The central function `buildParseTree` takes Python's AST and transforms it into Nuitka's node structure. The process follows these steps:

1. Extract docstring and future imports from the module body
2. Process the AST tree using builder functions that correspond to AST node types  
3. Create a hierarchy of Nuitka nodes representing the code
4. Establish parent-child relationships between nodes
5. Complete variable closure analysis

Nuitka uses a dispatcher system implemented in `setBuildingDispatchers` to map AST node types to the appropriate builder functions:

| AST Node Type | Builder Function | Nuitka Node Created |
|---------------|------------------|-------------------|
| `Name` | `buildVariableReferenceNode` | `ExpressionVariableNameRef` |
| `Assign` | `buildAssignNode` | `StatementAssignmentVariableName` |
| `If` | `buildConditionNode` | `StatementConditional` |
| `FunctionDef` | `buildFunctionNode` | `ExpressionFunctionBody` |
| `ClassDef` | `buildClassNode` | `ExpressionClassBody` |

Sources: [nuitka/tree/Building.py:711-781]()

### Module-Level Node Creation

The `buildParseTree` function creates module-level infrastructure by injecting standard Python module attributes and imports. For main modules, it adds the `site` module import, and for all modules it creates assignments for `__doc__`, `__file__`, `__cached__`, and `__spec__` attributes.

```mermaid
flowchart TD
    buildParseTree["buildParseTree()"] --> extractDocFromBody["extractDocFromBody()"]
    extractDocFromBody --> buildStatementsNode["buildStatementsNode()"]
    
    buildStatementsNode --> InjectImports["Inject Standard Imports"]
    InjectImports --> InjectDoc["Inject __doc__ Assignment"]
    InjectDoc --> InjectFile["Inject __file__ Assignment"] 
    InjectFile --> InjectSpec["Inject __spec__ Assignment"]
    InjectSpec --> InjectCached["Inject __cached__ Assignment"]
    
    InjectCached --> makeModuleFrame["makeModuleFrame()"]
    makeModuleFrame --> ModuleNode["Final Module Node"]
    
    subgraph ModuleTypes["Module Node Types"]
        PythonMainModule["PythonMainModule"]
        CompiledPythonModule["CompiledPythonModule"]
        CompiledPythonPackage["CompiledPythonPackage"]
    end
    
    ModuleNode --> ModuleTypes
```

Sources: [nuitka/tree/Building.py:784-950](), [nuitka/nodes/ModuleNodes.py:217-274]()

The process handles different module types through specialized node classes:

- `PythonMainModule`: For the main entry point module
- `CompiledPythonModule`: For regular Python modules
- `CompiledPythonPackage`: For Python packages with `__init__.py`
- `CompiledPythonNamespacePackage`: For namespace packages

Sources: [nuitka/nodes/ModuleNodes.py:860-987]()

## Node Structure and Hierarchy

Nuitka represents Python code as a tree of node objects. The core base classes for all nodes are defined in `nuitka/nodes/NodeBases.py`.

### Core Node Base Classes

```mermaid
classDiagram
    NodeBase <|-- StatementBase
    NodeBase <|-- ExpressionBase
    
    StatementBase <|-- StatementsSequence
    StatementBase <|-- StatementAssignmentVariableName
    StatementBase <|-- StatementReturn
    StatementBase <|-- StatementConditional
    StatementBase <|-- StatementTry
    
    ExpressionBase <|-- ExpressionConstantRef
    ExpressionBase <|-- ExpressionVariableNameRef
    ExpressionBase <|-- ExpressionCall
    ExpressionBase <|-- ExpressionFunctionBodyBase
    
    ExpressionFunctionBodyBase <|-- ExpressionFunctionBody
    ExpressionFunctionBodyBase <|-- ExpressionGeneratorObjectBody
    ExpressionFunctionBodyBase <|-- ExpressionCoroutineObjectBody
    ExpressionFunctionBodyBase <|-- ExpressionAsyncgenObjectBody
    
    class NodeBase {
        +source_ref: SourceCodeReference
        +parent: NodeBase
        +finalize()
        +getVisitableNodes()
        +makeClone()
        +getParent()
        +getParentModule()
    }
    
    class StatementBase {
        +getStatementNiceName()
        +computeStatementSubExpressions()
    }
    
    class ExpressionBase {
        +getTypeShape()
        +isCompileTimeConstant()
        +getTruthValue()
        +computeExpressionRaw()
    }
```

Sources: [nuitka/nodes/NodeBases.py:35-96](), [nuitka/nodes/ExpressionBases.py:41-74](), [nuitka/nodes/StatementNodes.py:709-718]()

### Node Mixins and Code Generation

Nuitka uses several mixin classes to provide common functionality across different node types:

| Mixin Class | Purpose | Key Methods |
|-------------|---------|-------------|
| `ClosureGiverNodeMixin` | Provides variables to child scopes | `getProvidedVariable()`, `allocateTempVariable()` |
| `ClosureTakerMixin` | Takes variables from parent scopes | `getClosureVariable()`, `addClosureVariable()` |
| `CodeNodeMixin` | Code name generation for C output | `getCodeName()`, `getChildUID()` |
| `SideEffectsFromChildrenMixin` | Side effects from child nodes | `mayHaveSideEffects()`, `extractSideEffects()` |

Sources: [nuitka/nodes/NodeBases.py:498-707]()

### Module Node Hierarchy

```mermaid
classDiagram
    PythonModuleBase <|-- CompiledPythonModule
    PythonModuleBase <|-- UncompiledPythonModule
    PythonModuleBase <|-- PythonExtensionModule
    
    CompiledPythonModule <|-- CompiledPythonPackage
    CompiledPythonModule <|-- PythonMainModule
    CompiledPythonPackage <|-- CompiledPythonNamespacePackage
    
    class PythonModuleBase {
        +module_name: ModuleName
        +reason: str
        +getFullName()
        +getCompileTimeFilename()
        +attemptRecursion()
    }
    
    class CompiledPythonModule {
        +variables: dict
        +functions: tuple
        +active_functions: OrderedSet
        +locals_scope: LocalsDictHandle
        +getUsedFunctions()
        +addFunction()
        +computeModule()
    }
    
    class PythonMainModule {
        +main_added: bool
        +isMainModule()
        +getOutputFilename()
    }
```

Sources: [nuitka/nodes/ModuleNodes.py:44-215](), [nuitka/nodes/ModuleNodes.py:217-713](), [nuitka/nodes/ModuleNodes.py:860-987]()

Module nodes represent the top-level compilation units and maintain:

- **Variable registry**: All module-level variables
- **Function registry**: All functions defined in the module  
- **Active function tracking**: Functions that are actually used
- **Locals scope**: Module's variable namespace management
- **Source metadata**: Original filename, compilation mode, future imports

Sources: [nuitka/nodes/ModuleNodes.py:217-304]()

## Variable System and Management

Variables in Nuitka link the storage and use of Python variables across different scopes. The variable system is implemented in `nuitka/Variables.py` and provides comprehensive tracking of variable lifetime, usage patterns, and scope relationships.

### Variable Type Hierarchy

```mermaid
classDiagram
    Variable <|-- LocalVariable
    Variable <|-- ModuleVariable
    Variable <|-- TempVariable
    Variable <|-- LocalsDictVariable
    
    LocalVariable <|-- ParameterVariable
    
    class Variable {
        +variable_name: str
        +owner: NodeBase
        +version_number: int
        +traces: set
        +users: set
        +writers: set
        +getName()
        +getOwner()
        +allocateTargetNumber()
        +addTrace()
        +updateUsageState()
    }
    
    class LocalVariable {
        +isLocalVariable(): True
        +initVariable()
        +onControlFlowEscape()
        +getVariableType(): "object"
    }
    
    class ParameterVariable {
        +isParameterVariable(): True  
        +initVariable()
        +getDescription(): "parameter variable"
    }
    
    class ModuleVariable {
        +isModuleVariable(): True
        +initVariable()
        +hasDefiniteWrites()
        +getModule()
    }
    
    class TempVariable {
        +variable_type: str
        +isTempVariable(): True
        +isTempVariableBool()
        +getVariableType()
    }
```

Sources: [nuitka/Variables.py:28-98](), [nuitka/Variables.py:279-412]()

### Variable Creation and Lookup

Variables are created through provider nodes (modules, functions, classes) that implement the `ClosureGiverNodeMixin`. The variable lookup process follows a clear hierarchy:

| Variable Access Method | Purpose | When Used |
|----------------------|---------|-----------|
| `getVariableForAssignment()` | Get or create variable for assignment | `x = value` |
| `getVariableForReference()` | Get variable for reading | `print(x)` |
| `getVariableForClosure()` | Get variable from outer scope | Inner function accessing outer variable |
| `createProvidedVariable()` | Create new local variable | First assignment in scope |

Sources: [nuitka/nodes/NodeBases.py:563-576](), [nuitka/nodes/FunctionNodes.py:251-310]()

### Variable Reference Nodes

Variable references in the node tree are represented by specialized expression nodes:

```mermaid
classDiagram
    ExpressionVariableRefBase <|-- ExpressionVariableRef
    ExpressionVariableRefBase <|-- ExpressionTempVariableRef
    ExpressionVariableRefBase <|-- ExpressionVariableNameRef
    
    class ExpressionVariableRefBase {
        +variable: Variable
        +variable_trace: ValueTrace
        +getVariableName()
        +getVariable()
        +getVariableTrace()
        +onContentEscapes()
    }
    
    class ExpressionVariableNameRef {
        +provider: NodeBase
        +variable_name: str
        +computeExpressionRaw()
    }
    
    class ExpressionTempVariableRef {
        +computeExpressionRaw()
        +mayRaiseException(): False
    }
```

Sources: [nuitka/nodes/VariableRefNodes.py:44-74](), [nuitka/nodes/VariableRefNodes.py:375-412]()

## Closure System and Variable Scoping

The closure system handles variables that cross scope boundaries, enabling inner functions to access variables from outer scopes. This is implemented through a two-phase process in `nuitka/tree/VariableClosure.py`.

### Closure Implementation Architecture

```mermaid
flowchart TD
    VariableClosureLookupVisitorPhase1["VariableClosureLookupVisitorPhase1"] --> HandleNonLocal["_handleNonLocal()"]
    VariableClosureLookupVisitorPhase1 --> HandleQualnameSetup["_handleQualnameSetup()"]
    VariableClosureLookupVisitorPhase1 --> ProcessAssignments["Process variable assignments"]
    
    ProcessAssignments --> VariableClosureLookupVisitorPhase2["VariableClosureLookupVisitorPhase2"]
    VariableClosureLookupVisitorPhase2 --> ResolveReferences["Resolve variable references"]
    ResolveReferences --> CreateClosures["Create closure variables"]
    
    CreateClosures --> completeVariableClosures["completeVariableClosures()"]
    completeVariableClosures --> FinalTree["Tree with completed closures"]
    
    subgraph ClosureTypes["Closure Variable Types"]
        LocalClosure["Local variables as closures"]
        ParameterClosure["Parameter variables as closures"]
        ModuleClosure["Module variables as closures"]
    end
    
    CreateClosures --> ClosureTypes
```

Sources: [nuitka/tree/VariableClosure.py:52-130](), [nuitka/tree/VariableClosure.py:350-520]()

### Phase 1: Early Closure and Assignments

Phase 1 (`VariableClosureLookupVisitorPhase1`) handles immediate variable assignments and early closure references, particularly important for class scopes where `variable = variable` requires the first reference to be a closure.

Key functions:
- `_handleNonLocal()`: Processes `nonlocal` declarations, taking closure variables for non-local names
- `_handleQualnameSetup()`: Sets up qualified name references for classes and functions
- Assignment processing: Creates local variables for assignments

Sources: [nuitka/tree/VariableClosure.py:64-130]()

### Phase 2: Variable Reference Resolution

Phase 2 (`VariableClosureLookupVisitorPhase2`) resolves all variable references and creates the final closure relationships:

```mermaid
flowchart TD
    VariableReference["Variable Reference Found"] --> CheckProvider["Check if provider has variable"]
    CheckProvider -->|Has Local| UseLocal["Use local variable"]
    CheckProvider -->|No Local| TakeClosure["takeVariableForClosure()"]
    
    TakeClosure --> CheckProviderChain["Walk up provider chain"]
    CheckProviderChain --> FindVariable["Find variable in outer scope"]
    FindVariable --> CreateClosureVar["Create closure variable"]
    CreateClosureVar --> RegisterClosure["Register in locals_scope"]
    
    subgraph SpecialCases["Special Cases"]
        LocalsDict["Use locals() dict for unoptimized functions"]
        MaybeLocalVar["MaybeLocalVariableUsage for Python 2 unoptimized"]
    end
    
    FindVariable --> SpecialCases
```

Sources: [nuitka/tree/VariableClosure.py:350-430]()

### Closure Mixins and Variable Providers

The closure system is implemented through two key mixins that work together:

| Mixin | Purpose | Key Methods | Used By |
|-------|---------|-------------|---------|
| `ClosureGiverNodeMixin` | Provides variables to child scopes | `getProvidedVariable()`, `createProvidedVariable()`, `allocateTempVariable()` | Modules, functions, classes |
| `ClosureTakerMixin` | Takes variables from parent scopes | `getClosureVariable()`, `addClosureVariable()`, `getTakenVariable()` | Functions, generators, coroutines |

Sources: [nuitka/nodes/NodeBases.py:548-707]()

### Variable Scope and Lifetime Management

Variables track their usage patterns and scope relationships through several mechanisms:

```python
# Example: Variable usage tracking
class Variable:
    def addVariableUser(self, user):
        # Track which scopes use this variable
        if user is not self.owner:
            self.shared_users = True
            _variables_in_shared_scopes.add(self)
    
    def updateUsageState(self):
        # Update writers and users sets from traces
        for trace in self.traces:
            owner = trace.owner
            users.add(owner)
            if trace.isAssignTrace():
                writers.add(owner)
```

Sources: [nuitka/Variables.py:128-191]()

This tracking enables:
- **Shared scope detection**: Variables used across multiple scopes
- **Writer tracking**: Which scopes modify the variable
- **Usage analysis**: Whether variables have accesses outside their defining scope
- **Optimization opportunities**: Variables that can be optimized or eliminated

Sources: [nuitka/Variables.py:193-217]()

## Function and Class Node Representation

Functions and classes are represented by specialized node types that handle their unique scoping and execution requirements.

### Function Body Nodes

```mermaid
classDiagram
    ExpressionFunctionBodyBase <|-- ExpressionFunctionBody
    ExpressionFunctionBodyBase <|-- ExpressionGeneratorObjectBody  
    ExpressionFunctionBodyBase <|-- ExpressionCoroutineObjectBody
    ExpressionFunctionBodyBase <|-- ExpressionAsyncgenObjectBody
    
    ExpressionFunctionBody <|-- ExpressionFunctionEntryPointBase
    
    class ExpressionFunctionBodyBase {
        +provider: NodeBase
        +name: str
        +flags: set
        +non_local_declarations: list
        +qualname_provider: NodeBase
        +getLocalsScope()
        +getFunctionName()
        +getFunctionQualname()
    }
    
    class ExpressionFunctionBody {
        +parameters: ParameterSpec
        +doc: str
        +needs_creation: bool
        +needs_direct: bool
        +unoptimized_locals: bool
        +getParameters()
        +needsCreation()
    }
    
    class ExpressionGeneratorObjectBody {
        +isExpressionGeneratorObjectBody(): True
        +getUserLocalVariables()
    }
```

Sources: [nuitka/nodes/FunctionNodes.py:70-130](), [nuitka/nodes/FunctionNodes.py:550-686]()

Function nodes maintain comprehensive information about their execution context:

- **Parameters**: Argument specifications and default values
- **Local variables**: Function-local variable registry
- **Closure variables**: Variables taken from outer scopes
- **Flags**: Function attributes like `has_exec`, `has_super`, etc.
- **Code object**: Metadata for runtime function creation

Sources: [nuitka/nodes/FunctionNodes.py:422-455]()

### Class Body Representation

Classes are transformed into function-like bodies that execute to create the class dictionary:

```python
# Original Python class
class MyClass:
    x = 1
    def method(self):
        pass

# Represented as function body that:
# 1. Executes class body statements
# 2. Creates class dictionary
# 3. Calls metaclass with dictionary
```

Class bodies use locals dictionaries for variable storage since class variable assignments become dictionary entries rather than local variables.

Sources: [nuitka/tree/VariableClosure.py:132-202]()

## Statement and Expression Node Types

The node tree represents different Python constructs through specialized node types that understand their semantics and optimization opportunities.

### Key Statement Node Types

| Python Construct | Nuitka Node Type | Key Methods |
|------------------|------------------|-------------|
| Assignment | `StatementAssignmentVariableName` | `getVariableName()`, `computeStatement()` |
| Return | `StatementReturn` | `getExpression()`, `isStatementAborting()` |
| Conditional | `StatementConditional` | `getCondition()`, `getBranches()` |
| Loop | `StatementLoop` | `getLoopBody()`, `computeLoop()` |
| Try/Except | `StatementTry` | `getExceptHandler()`, `mayRaiseException()` |

Sources: [nuitka/nodes/StatementNodes.py](), [nuitka/nodes/ConditionalNodes.py:243-398]()

### Key Expression Node Types  

| Python Construct | Nuitka Node Type | Key Properties |
|------------------|------------------|----------------|
| Variable reference | `ExpressionVariableNameRef` | Variable tracking, closure support |
| Constants | `ExpressionConstantRef` | Compile-time values, type shapes |
| Function calls | `ExpressionCall` | Argument handling, built-in optimization |
| Built-in functions | `ExpressionBuiltinLen`, etc. | Specialized implementations |
| Containers | `ExpressionMakeTuple`, etc. | Length tracking, iteration support |

Sources: [nuitka/nodes/VariableRefNodes.py:375-412](), [nuitka/nodes/ConstantRefNodes.py:269-330]()

## Conclusion

The AST building and optimization phase is a crucial step in Nuitka's compilation process. It transforms Python source code into an optimized internal representation that can be efficiently translated to C code. 

The process involves:
1. Building a Nuitka node tree from Python's AST
2. Setting up variable and closure relationships
3. Applying multiple optimization passes guided by trace collection
4. Generating a highly optimized tree ready for C code generation

This comprehensive approach allows Nuitka to produce efficient compiled code that preserves the semantics of the original Python program.

Sources: [nuitka/tree/Building.py](), [nuitka/optimizations/Optimization.py](), [nuitka/optimizations/TraceCollections.py](), [nuitka/nodes/NodeBases.py](), [nuitka/Variables.py]()

---

# Page: Code Optimization and Reformulation

# Code Optimization and Reformulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nuitka/BytecodeCaching.py](nuitka/BytecodeCaching.py)
- [nuitka/Constants.py](nuitka/Constants.py)
- [nuitka/ModuleRegistry.py](nuitka/ModuleRegistry.py)
- [nuitka/Variables.py](nuitka/Variables.py)
- [nuitka/nodes/BuiltinIteratorNodes.py](nuitka/nodes/BuiltinIteratorNodes.py)
- [nuitka/nodes/BuiltinRefNodes.py](nuitka/nodes/BuiltinRefNodes.py)
- [nuitka/nodes/ConditionalNodes.py](nuitka/nodes/ConditionalNodes.py)
- [nuitka/nodes/ConstantRefNodes.py](nuitka/nodes/ConstantRefNodes.py)
- [nuitka/nodes/ContainerMakingNodes.py](nuitka/nodes/ContainerMakingNodes.py)
- [nuitka/nodes/ExceptionNodes.py](nuitka/nodes/ExceptionNodes.py)
- [nuitka/nodes/ExecEvalNodes.py](nuitka/nodes/ExecEvalNodes.py)
- [nuitka/nodes/ExpressionBases.py](nuitka/nodes/ExpressionBases.py)
- [nuitka/nodes/FunctionNodes.py](nuitka/nodes/FunctionNodes.py)
- [nuitka/nodes/GlobalsLocalsNodes.py](nuitka/nodes/GlobalsLocalsNodes.py)
- [nuitka/nodes/LoopNodes.py](nuitka/nodes/LoopNodes.py)
- [nuitka/nodes/ModuleNodes.py](nuitka/nodes/ModuleNodes.py)
- [nuitka/nodes/NodeBases.py](nuitka/nodes/NodeBases.py)
- [nuitka/nodes/NodeMakingHelpers.py](nuitka/nodes/NodeMakingHelpers.py)
- [nuitka/nodes/OutlineNodes.py](nuitka/nodes/OutlineNodes.py)
- [nuitka/nodes/StatementNodes.py](nuitka/nodes/StatementNodes.py)
- [nuitka/nodes/TryNodes.py](nuitka/nodes/TryNodes.py)
- [nuitka/nodes/VariableAssignNodes.py](nuitka/nodes/VariableAssignNodes.py)
- [nuitka/nodes/VariableDelNodes.py](nuitka/nodes/VariableDelNodes.py)
- [nuitka/nodes/VariableRefNodes.py](nuitka/nodes/VariableRefNodes.py)
- [nuitka/optimizations/Optimization.py](nuitka/optimizations/Optimization.py)
- [nuitka/optimizations/TraceCollections.py](nuitka/optimizations/TraceCollections.py)
- [nuitka/optimizations/ValueTraces.py](nuitka/optimizations/ValueTraces.py)
- [nuitka/reports/Reports.py](nuitka/reports/Reports.py)

</details>



This page describes Nuitka's multi-pass optimization system, which iteratively refines the abstract syntax tree (AST) through trace collection and node computation. The optimization process continues until no further improvements can be made, ensuring maximum code quality. For information about how the AST is initially built from Python source, see [AST Building and Node Representation](#2.1). For details on code generation after optimization completes, see [Build System and SCons Integration](#2.3).

## Overview and Scope

Nuitka's optimization system operates on the internal node tree representation after initial AST building. The core mechanism involves:

- **Multi-pass optimization loop**: Repeatedly optimizing modules until convergence
- **Trace collections**: Tracking variable states and control flow through SSA-form traces
- **Node computation protocol**: `computeExpression()` and `computeStatement()` methods that allow nodes to transform themselves
- **Change signaling**: Notifications when optimizations occur, driving additional passes

The system is orchestrated by `makeOptimizationPass()` [nuitka/optimizations/Optimization.py:273-348]() which processes all modules, while individual module optimization is handled by `optimizeCompiledPythonModule()` [nuitka/optimizations/Optimization.py:59-147]().

## Multi-Pass Optimization Loop

### Pass Structure

```mermaid
graph TD
    Start["makeOptimizationPass()"] --> Init["Initialize pass_count<br/>setupProgressBar()"]
    Init --> ModLoop{"nextModule()"}
    
    ModLoop -->|"Module available"| OptMod["optimizeModule(module)"]
    ModLoop -->|"None + stdlib phase"| StdLib["considerUsedModules()<br/>stdlib_phase_done = True"]
    ModLoop -->|"None + complete"| Cleanup["Clean up unused functions"]
    
    OptMod --> IsCompiled{"module.isCompiled<br/>PythonModule()"}
    IsCompiled -->|"Yes"| CompOpt["optimizeCompiledPythonModule()"]
    IsCompiled -->|"No"| UncompOpt["optimizeUncompiledPythonModule()"]
    
    CompOpt --> MicroLoop["Micro-pass loop"]
    MicroLoop --> ComputeMod["module.computeModule()"]
    ComputeMod --> TagCheck{"tag_set empty?"}
    TagCheck -->|"No"| MicroLoop
    TagCheck -->|"Yes (2x in debug)"| Done["Mark module done"]
    
    UncompOpt --> Done
    Done --> ModLoop
    
    Cleanup --> UnusedFunc["Remove trace collections<br/>from unused functions"]
    UnusedFunc --> Finished{"All passes<br/>converged?"}
    
    Finished -->|"No"| Start
    Finished -->|"Yes"| End["Optimization complete"]
    
    StdLib --> ModLoop
```

**Diagram: Multi-pass optimization control flow**

The optimization system operates in passes, where each pass processes all modules. Key variables:

| Variable | Type | Purpose |
|----------|------|---------|
| `pass_count` | `int` | Global counter incremented per pass [nuitka/optimizations/Optimization.py:192]() |
| `tag_set` | `TagSet` | Tracks change types within a module [nuitka/optimizations/Optimization.py:37]() |
| `unchanged_count` | `int` | Counts micro-passes without changes [nuitka/optimizations/Optimization.py:78]() |
| `micro_pass` | `int` | Counts iterations within module optimization [nuitka/optimizations/Optimization.py:81]() |

Sources: [nuitka/optimizations/Optimization.py:273-348](), [nuitka/optimizations/Optimization.py:59-147]()

### Module Optimization Loop

Within each pass, modules undergo micro-passes until no changes occur:

```python
while True:
    tag_set.clear()
    with withChangeIndicationsTo(signalChange):
        scopes_were_incomplete = module.computeModule()
    
    if not tag_set:
        unchanged_count += 1
        if unchanged_count == 1 and pass_count == 1 and states.is_debug:
            continue  # Extra verification pass
        break
```

The `computeModule()` method [nuitka/nodes/ModuleNodes.py:563-647]() computes the module body and all its used functions. Changes are signaled via `signalChange()` [nuitka/optimizations/Optimization.py:40-56](), which updates the `tag_set` with change types like `"var_usage"`, `"new_expression"`, or `"new_raise"`.

Sources: [nuitka/optimizations/Optimization.py:83-147](), [nuitka/nodes/ModuleNodes.py:563-647]()

## Trace Collection System

### TraceCollection Hierarchy

```mermaid
graph TB
    Base["TraceCollectionBase<br/>variable_actives: dict<br/>variable_traces: defaultdict"]
    
    Base --> StartPoint["CollectionStartPointMixin<br/>variable_versions: dict<br/>break_collections: list<br/>return_collections: list"]
    
    StartPoint --> Module["TraceCollectionModule<br/>owner: CompiledPythonModule<br/>very_trusted_module_variables"]
    
    StartPoint --> Function["TraceCollectionFunction<br/>owner: ExpressionFunctionBody<br/>parent: TraceCollection"]
    
    StartPoint --> PureFunc["TraceCollectionPureFunction<br/>owner: ExpressionFunctionPureBody<br/>Optimizes until convergence"]
    
    Base --> Branch["TraceCollectionBranch<br/>name: str<br/>parent: TraceCollection<br/>For conditional/loop branches"]
    
    Base --> Snapshot["TraceCollectionSnapshot<br/>Records variable state<br/>at control flow exit"]
    
    style Module fill:#f9f9f9
    style Function fill:#f9f9f9
    style PureFunc fill:#f9f9f9
    style Branch fill:#f9f9f9
```

**Diagram: Trace collection class hierarchy**

Trace collections maintain the state of variables during abstract execution:

| Collection Type | Owner | Purpose |
|----------------|-------|---------|
| `TraceCollectionModule` | `CompiledPythonModule` | Module-level variable tracking |
| `TraceCollectionFunction` | `ExpressionFunctionBody` | Function-level variable tracking |
| `TraceCollectionPureFunction` | `ExpressionFunctionPureBody` | Pure function optimization (single pass) |
| `TraceCollectionBranch` | Parent collection | Branch-specific state (if/else, loops) |
| `TraceCollectionSnapshot` | Parent collection | Captures state at control flow exits |

Sources: [nuitka/optimizations/TraceCollections.py:264-435](), [nuitka/optimizations/TraceCollections.py:99-262]()

### Variable Trace States

The system tracks variables through SSA (Single State Assignment) form using version numbers:

```mermaid
graph LR
    Uninitialized["ValueTraceStartUninitialized<br/>First version<br/>mustNotHaveValue() = True"]
    
    Init["ValueTraceStartInit<br/>Parameter variables<br/>mustHaveValue() = True"]
    
    Assign["ValueTraceAssign<br/>Assignment occurred<br/>getAssignNode()"]
    
    Escaped["ValueTraceEscaped<br/>Closure/control flow escape<br/>Prevents propagation"]
    
    Unknown["ValueTraceUnknown<br/>Module variable reference<br/>No definite value"]
    
    Deleted["ValueTraceDeleted<br/>del statement<br/>mustNotHaveValue() = True"]
    
    Merge["ValueTraceMerge<br/>Multiple control paths<br/>previous: tuple"]
    
    LoopInc["ValueTraceLoopIncomplete<br/>Aggregation during loop<br/>Not fully known"]
    
    LoopComp["ValueTraceLoopComplete<br/>All loop types known<br/>shapes: frozenset"]
    
    Uninitialized -->|"Assignment"| Assign
    Init -->|"Assignment"| Assign
    Assign -->|"Control flow"| Escaped
    Assign -->|"Module access"| Unknown
    Assign -->|"del"| Deleted
    Assign -->|"Branch merge"| Merge
    Merge -->|"Loop start"| LoopInc
    LoopInc -->|"Convergence"| LoopComp
    
    style Assign fill:#f9f9f9
    style Merge fill:#f9f9f9
    style LoopComp fill:#f9f9f9
```

**Diagram: Variable trace state transitions**

Each trace type implements the `ValueTraceBase` interface [nuitka/optimizations/ValueTraces.py:52-291]():

- `isAssignTrace()`: Returns `True` for assignment traces
- `mustHaveValue()`: Returns `True` if variable definitely has a value
- `mustNotHaveValue()`: Returns `True` if variable definitely lacks a value
- `getReplacementNode()`: Returns node to replace variable reference (for propagation)
- `getTypeShape()`: Returns type information for the value

Version numbering follows a specific scheme [nuitka/optimizations/TraceCollections.py:349-391]():
- Assignment traces: `version % 3 == 0`
- Escaped traces: `version % 3 == 1`
- Unknown traces: `version % 3 == 2`

Sources: [nuitka/optimizations/ValueTraces.py:52-291](), [nuitka/optimizations/TraceCollections.py:315-391]()

## Node Computation Protocol

### Core Methods

All expression and statement nodes implement computation methods that allow self-transformation:

```mermaid
graph TB
    ExprBase["ExpressionBase"]
    StmtBase["StatementBase"]
    
    ExprBase --> CompExprRaw["computeExpressionRaw()<br/>trace_collection<br/>→ (node, tags, message)"]
    
    CompExprRaw --> Variants["Specialized variants:"]
    Variants --> CompAttr["computeExpressionAttribute()<br/>lookup_node, attribute_name"]
    Variants --> CompCall["computeExpressionCall()<br/>call_node, call_args, call_kw"]
    Variants --> CompSubs["computeExpressionSubscript()<br/>lookup_node, subscript"]
    Variants --> CompIter["computeExpressionIter1()<br/>iter_node"]
    Variants --> CompLen["computeExpressionLen()<br/>len_node"]
    
    StmtBase --> CompStmt["computeStatement()<br/>trace_collection<br/>→ (node, tags, message)"]
    
    CompStmt --> SubExpr["computeStatementSubExpressions()<br/>Default: visit children first"]
    
    style CompExprRaw fill:#f9f9f9
    style CompStmt fill:#f9f9f9
```

**Diagram: Node computation method hierarchy**

The return tuple from computation methods has this structure:

| Element | Type | Meaning |
|---------|------|---------|
| `node` | `NodeBase` | Replacement node (or `self` if unchanged) |
| `tags` | `str` or `None` | Change category: `"new_expression"`, `"new_raise"`, etc. |
| `message` | `str` or `lambda` | Description of the change (lazy evaluation via lambda) |

Sources: [nuitka/nodes/ExpressionBases.py:169-188](), [nuitka/nodes/NodeBases.py:754-783]()

### Expression Computation Flow

```mermaid
sequenceDiagram
    participant TC as TraceCollection
    participant Node as ExpressionNode
    participant Parent as Parent Node
    
    TC->>Node: onExpression(expression)
    Node->>Node: computeExpressionRaw(trace_collection)
    
    alt Node transforms
        Node->>Node: Analyze current state
        Node->>TC: Query variable traces
        TC-->>Node: Current trace info
        Node->>Node: Create replacement node
        Node-->>TC: (new_node, tags, message)
        TC->>TC: signalChange(tags, source_ref, message)
        TC->>Parent: replaceChild(old, new)
    else Node unchanged
        Node-->>TC: (self, None, None)
    end
    
    TC-->>TC: Return optimized node
```

**Diagram: Expression optimization sequence**

Example from `ExpressionConditional.computeExpressionRaw()` [nuitka/nodes/ConditionalNodes.py:92-174]():

1. Evaluate condition with `trace_collection.onExpression(condition)`
2. Check if condition raises: if so, replace entire conditional with exception
3. Compute truth value: `_computeConditionTruthValue(trace_collection)`
4. If truth value known:
   - `True`: Replace with yes branch wrapped in condition side effects
   - `False`: Replace with no branch wrapped in condition side effects
5. If truth value unknown: Create branch collections and merge them

Sources: [nuitka/optimizations/TraceCollections.py:579-597](), [nuitka/nodes/ConditionalNodes.py:92-174]()

### Statement Computation Flow

Statement computation follows a two-phase pattern [nuitka/nodes/NodeBases.py:754-783]():

```python
def computeStatementSubExpressions(self, trace_collection):
    expressions = self.getVisitableNodes()
    
    for count, expression in enumerate(expressions):
        expression = trace_collection.onExpression(expression)
        
        if expression.willRaiseAnyException():
            # Wrap early-raising expression
            wrapped_expression = makeStatementOnlyNodesFromExpressions(
                expressions[:count + 1]
            )
            return (wrapped_expression, "new_raise", message)
    
    return self, None, None
```

Then the specific statement's `computeStatement()` is called, which may perform additional transformations.

Sources: [nuitka/nodes/NodeBases.py:754-783](), [nuitka/nodes/StatementNodes.py:130-176]()

## Variable Tracking and Propagation

### Trace Collection Operations

```mermaid
graph TD
    VarRef["Variable Reference<br/>ExpressionVariableRef"]
    
    VarRef --> GetTrace["getVariableCurrentTrace(variable)<br/>→ ValueTrace"]
    
    GetTrace --> CheckRepl{"trace.getReplacementNode()<br/>available?"}
    
    CheckRepl -->|"Yes"| Propagate["Apply propagation<br/>_applyReplacement()"]
    CheckRepl -->|"No"| UseRef["Keep reference"]
    
    Propagate --> Signal["signalChange('new_expression')<br/>Replacement message"]
    Signal --> Compute["replacement.computeExpressionRaw()"]
    
    VarAssign["Variable Assignment<br/>StatementAssignmentVariable"]
    VarAssign --> Alloc["variable.allocateTargetNumber()<br/>version += 3"]
    Alloc --> CreateTrace["onVariableSet(variable, version)<br/>→ ValueTraceAssign"]
    CreateTrace --> Mark["markCurrentVariableTrace()"]
    
    style GetTrace fill:#f9f9f9
    style CreateTrace fill:#f9f9f9
    style Propagate fill:#f9f9f9
```

**Diagram: Variable trace operations during optimization**

Key trace collection methods:

| Method | Purpose | Location |
|--------|---------|----------|
| `getVariableCurrentTrace()` | Get active trace for variable | [nuitka/optimizations/TraceCollections.py:315-322]() |
| `onVariableSet()` | Record assignment | [nuitka/optimizations/TraceCollections.py:460-472]() |
| `onVariableDel()` | Record deletion | [nuitka/optimizations/TraceCollections.py:539-558]() |
| `markActiveVariableAsEscaped()` | Mark as escaped | [nuitka/optimizations/TraceCollections.py:349-361]() |
| `markActiveVariableAsUnknown()` | Mark as unknown | [nuitka/optimizations/TraceCollections.py:377-391]() |
| `markActiveVariableAsLoopMerge()` | Create loop merge trace | [nuitka/optimizations/TraceCollections.py:393-413]() |

Sources: [nuitka/optimizations/TraceCollections.py:315-558]()

### Value Propagation Example

Consider this code optimization in `ExpressionVariableRef.computeExpressionRaw()` [nuitka/nodes/VariableRefNodes.py:419-467]():

```python
variable = self.variable
self.variable_trace = trace_collection.getVariableCurrentTrace(variable)

replacement = self.variable_trace.getReplacementNode(self)
if replacement is not None:
    return self._applyReplacement(trace_collection, replacement)
```

The trace determines if propagation is possible:
- `ValueTraceAssignUnescapable`: Always propagates if assigned value is constant
- `ValueTraceAssignVeryTrusted`: Propagates trusted imports (e.g., `sys.path`)
- `ValueTraceAssignUnescapablePropagated`: Already has replacement stored
- Other traces: No propagation

Sources: [nuitka/nodes/VariableRefNodes.py:419-467](), [nuitka/optimizations/ValueTraces.py:370-461]()

### Branch Merging

Control flow branches merge their traces using `mergeBranches()` [nuitka/optimizations/TraceCollections.py:1121-1261]():

```mermaid
graph TD
    Start["mergeBranches(branch1, branch2)"]
    
    Start --> Gather["Collect all variables<br/>from both branches"]
    
    Gather --> VarLoop{"For each variable"}
    
    VarLoop --> CheckBoth{"Variable in<br/>both branches?"}
    
    CheckBoth -->|"Yes"| CompareTrace{"Same trace?"}
    CheckBoth -->|"No"| PropOne["Propagate from<br/>present branch"]
    
    CompareTrace -->|"Yes"| UseSame["Use existing trace"]
    CompareTrace -->|"No"| CreateMerge["Create ValueTraceMerge<br/>traces=(trace1, trace2)"]
    
    CreateMerge --> Alloc["allocateTargetNumber()"]
    Alloc --> Store["Store merge trace"]
    
    PropOne --> VarLoop
    UseSame --> VarLoop
    Store --> VarLoop
    
    VarLoop -->|"Done"| Inc["Increment merge_counts"]
    Inc --> End["Return merged collection"]
    
    style CreateMerge fill:#f9f9f9
    style Alloc fill:#f9f9f9
```

**Diagram: Branch merging algorithm**

The merge process:
1. Identifies variables present in either or both branches
2. For variables in both branches with different traces, creates `ValueTraceMerge`
3. For variables in one branch only, propagates that branch's trace
4. Updates `merge_counts` statistics for performance monitoring

Sources: [nuitka/optimizations/TraceCollections.py:1121-1261]()

## Loop Optimization

### Loop Variable Evolution

Loops require special handling because variable types can change across iterations:

```mermaid
stateDiagram-v2
    [*] --> LoopStart: Enter loop
    
    LoopStart --> FirstIteration: Incomplete shapes
    FirstIteration --> CheckChanged: Compute loop body
    
    CheckChanged --> SecondIteration: Shapes changed
    CheckChanged --> Complete: Shapes stable (2x)
    
    SecondIteration --> CheckChanged
    
    Complete --> [*]: ValueTraceLoopComplete
    
    note right of FirstIteration
        ValueTraceLoopIncomplete
        Accumulates type shapes
        from loop body execution
    end note
    
    note right of Complete
        ValueTraceLoopComplete
        All possible shapes known
        Can optimize based on types
    end note
```

**Diagram: Loop variable type convergence**

The loop optimization process [nuitka/nodes/LoopNodes.py:97-267]():

1. **First iteration**: Creates `ValueTraceLoopIncomplete` with initial shapes
2. **Subsequent iterations**: Accumulates additional shapes seen during execution
3. **Convergence**: After shapes stabilize for 2 iterations, creates `ValueTraceLoopComplete`
4. **Incomplete limit**: After 20 iterations without convergence, forces completion

Key fields in `StatementLoop` [nuitka/nodes/LoopNodes.py:29-267]():

| Field | Type | Purpose |
|-------|------|---------|
| `loop_variables` | `set` | Variables used inside loop |
| `loop_start` | `dict` | Variable traces at loop entry |
| `loop_resume` | `dict` | Shapes when loop resumes (continue) |
| `loop_previous_resume` | `dict` | Previous iteration's resume shapes |
| `incomplete_count` | `int` | Counts iterations before forced completion |

Sources: [nuitka/nodes/LoopNodes.py:29-267](), [nuitka/optimizations/TraceCollections.py:393-413]()

### Loop Body Computation

```python
def computeStatement(self, trace_collection):
    while True:
        # Detect loop variables
        old_loop_variables = self.loop_variables
        self.loop_variables = trace_collection.loop_variables.copy()
        
        # Compute loop body
        result = self.subnode_loop_body.computeStatementsSequence(
            trace_collection=loop_collection
        )
        
        # Check for convergence
        if self.loop_resume == self.loop_previous_resume:
            convergence_count += 1
            if convergence_count >= 2:
                break  # Converged
        
        self.incomplete_count += 1
        if self.incomplete_count > 20:
            break  # Force completion
```

Sources: [nuitka/nodes/LoopNodes.py:97-267]()

## Change Signaling and Tags

### Tag System

```mermaid
graph LR
    Signal["signalChange(tags, source_ref, message)"]
    
    Signal --> TagSet["TagSet.onSignal(tags)"]
    TagSet --> Add["Add tag to set"]
    
    Add --> Log{"states.is_verbose?"}
    Log -->|"Yes"| Logger["optimization_logger.info()"]
    Log -->|"No"| Skip
    
    Logger --> End
    Skip --> End["Tag recorded"]
    
    style TagSet fill:#f9f9f9
```

**Diagram: Change signaling flow**

Common optimization tags:

| Tag | Meaning | Example |
|-----|---------|---------|
| `"new_expression"` | Expression replaced | Constant folding, inlining |
| `"new_statements"` | Statement replaced | Branch elimination |
| `"new_raise"` | Will raise exception | Division by zero detected |
| `"new_constant"` | Became constant | Bool conversion |
| `"var_usage"` | Variable usage changed | Closure eliminated |
| `"new_builtin"` | Builtin call optimized | `len(list)` computed |

The tag set is checked after each micro-pass [nuitka/optimizations/Optimization.py:103-138]():
```python
if not tag_set:
    unchanged_count += 1
    if unchanged_count == 1 and pass_count == 1 and states.is_debug:
        continue  # Extra verification pass in debug mode
    break  # No more changes, exit micro-loop
```

Sources: [nuitka/optimizations/Optimization.py:40-56](), [nuitka/optimizations/Tags.py:1-50]()

## Practical Optimization Examples

### Constant Folding

Binary operations on constants are evaluated at compile time [nuitka/nodes/OperatorNodes.py]:

```python
# Source code
x = 5 + 3

# After optimization
x = 8
```

Process:
1. `ExpressionOperationBinaryAdd` computes with both operands constant
2. Calls simulator function: `operator.add(5, 3)`
3. Returns `ExpressionConstantIntRef(constant=8)`
4. Signals `"new_constant"` tag

### Branch Elimination

```python
# Source code
if True:
    x = 1
else:
    x = 2

# After optimization
x = 1
```

Process [nuitka/nodes/ConditionalNodes.py:218-319]():
1. `StatementConditional.computeStatement()` evaluates condition
2. Condition is `ExpressionConstantTrueRef`
3. `truth_value = True` detected
4. Yes branch kept, no branch discarded
5. Returns yes branch statements with `"new_statements"` tag

### Dead Code Elimination

```python
# Source code
def f():
    raise ValueError("error")
    return 42  # Unreachable

# After optimization
def f():
    raise ValueError("error")
```

Process:
1. `StatementsSequence.computeStatementsSequence()` evaluates each statement
2. First statement `willRaiseAnyException()` returns `True`
3. Subsequent statements trimmed from sequence
4. Signals `"new_statements"` tag

Sources: [nuitka/nodes/StatementNodes.py:130-176]()

### Variable Propagation

```python
# Source code
x = 5
y = x + 1

# After optimization
x = 5
y = 6
```

Process:
1. Assignment `x = 5` creates `ValueTraceAssign` with `ExpressionConstantIntRef(5)`
2. Reference `x` in `x + 1` calls `getReplacementNode()` → returns constant `5`
3. Binary add computes: `5 + 1` → `6`
4. Assignment becomes `y = 6`

Sources: [nuitka/nodes/VariableRefNodes.py:419-467](), [nuitka/optimizations/ValueTraces.py:370-461]()

## Implementation Notes

### Module Finalization

After optimization converges, `markEntryPointAsComplete()` [nuitka/nodes/ModuleNodes.py:620-647]() finalizes each entry point:

1. Marks locals scope as complete: `locals_scope.markAsComplete()`
2. Propagates locals dict if appropriate: `locals_scope.onPropagationComplete()`
3. Optimizes unused temporary variables: `optimizeUnusedTempVariables()`
4. For functions: Optimizes closure variables and parameter releases

### Performance Considerations

The optimization system tracks timing information [nuitka/ModuleRegistry.py:240-269]():

```python
ModuleRegistry.addModuleOptimizationTimeInformation(
    module_name=module_name,
    pass_number=pass_count,
    time_used=module_timer.getDelta(),
    perf_counters=module_timer.getPerfCounters(),
    micro_passes=micro_passes,
    merge_counts=fetchMergeCounts()
)
```

This data is included in compilation reports [nuitka/reports/Reports.py:117-131]() for performance analysis.

Sources: [nuitka/nodes/ModuleNodes.py:620-647](), [nuitka/ModuleRegistry.py:240-269]()

### Memory Management

Trace collections are explicitly deleted after optimization [nuitka/optimizations/Optimization.py:332-344]():

```python
for unused_function in current_module.getUnusedFunctions():
    removeVariablesFromCollection(unused_function.trace_collection)
    unused_function.trace_collection = None
    unused_function.finalize()
```

This prevents memory leaks from unused function objects retaining large trace collections.

Sources: [nuitka/optimizations/Optimization.py:332-344](), [nuitka/Variables.py:514-520]()

---

# Page: Build System and SCons Integration

# Build System and SCons Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nuitka/MainControl.py](nuitka/MainControl.py)
- [nuitka/build/Backend.scons](nuitka/build/Backend.scons)
- [nuitka/build/CCompilerVersion.scons](nuitka/build/CCompilerVersion.scons)
- [nuitka/build/Offsets.scons](nuitka/build/Offsets.scons)
- [nuitka/build/Onefile.scons](nuitka/build/Onefile.scons)
- [nuitka/build/SconsCaching.py](nuitka/build/SconsCaching.py)
- [nuitka/build/SconsCompilerSettings.py](nuitka/build/SconsCompilerSettings.py)
- [nuitka/build/SconsHacks.py](nuitka/build/SconsHacks.py)
- [nuitka/build/SconsInterface.py](nuitka/build/SconsInterface.py)
- [nuitka/build/SconsProgress.py](nuitka/build/SconsProgress.py)
- [nuitka/build/SconsPythonBuild.py](nuitka/build/SconsPythonBuild.py)
- [nuitka/build/SconsSpawn.py](nuitka/build/SconsSpawn.py)
- [nuitka/build/SconsUtils.py](nuitka/build/SconsUtils.py)
- [nuitka/freezer/DependsExe.py](nuitka/freezer/DependsExe.py)
- [nuitka/freezer/DllDependenciesCommon.py](nuitka/freezer/DllDependenciesCommon.py)
- [nuitka/freezer/DllDependenciesMacOS.py](nuitka/freezer/DllDependenciesMacOS.py)
- [nuitka/freezer/DllDependenciesPosix.py](nuitka/freezer/DllDependenciesPosix.py)
- [nuitka/freezer/DllDependenciesWin32.py](nuitka/freezer/DllDependenciesWin32.py)
- [nuitka/freezer/Onefile.py](nuitka/freezer/Onefile.py)
- [nuitka/tools/general/dll_report/__main__.py](nuitka/tools/general/dll_report/__main__.py)
- [nuitka/tools/general/generate_header/GenerateHeader.py](nuitka/tools/general/generate_header/GenerateHeader.py)
- [nuitka/utils/AppDirs.py](nuitka/utils/AppDirs.py)
- [nuitka/utils/Download.py](nuitka/utils/Download.py)

</details>



## Purpose and Scope

This page documents how Nuitka uses SCons to compile the generated C/C++ code into executable binaries or extension modules. It covers compiler detection, configuration, build caching (ccache/clcache), and the architecture of the various SCons build files. For information about the C code generation that precedes this step, see [Code Optimization and Reformulation](#2.2). For standalone packaging concerns that follow compilation, see [Standalone Mode](#5.1).

## Overview of SCons Integration

Nuitka generates C code from optimized Python code, then uses SCons as a build system to compile that C code with a C compiler. The build system is responsible for:

- Detecting and configuring C compilers (MSVC, GCC, Clang, MinGW64)
- Managing compilation flags based on optimization level (LTO, PGO)
- Integrating build caching tools (ccache/clcache)
- Handling platform-specific compilation requirements
- Tracking compilation progress
- Building multiple types of outputs (executables, modules, onefile bootstrap)

The primary interface is through `runScons()` in [nuitka/build/SconsInterface.py:377-457](), which is called from [nuitka/MainControl.py:677-862]().

**Sources:** [nuitka/build/SconsInterface.py:1-677](), [nuitka/MainControl.py:677-1018]()

## SCons File Architecture

Nuitka uses multiple SCons files for different build scenarios:

| SCons File | Purpose | Primary Use Case |
|------------|---------|------------------|
| `Backend.scons` | Main compilation | Compiles generated C code into final binary |
| `Onefile.scons` | Onefile bootstrap | Builds unpacking/launching bootstrap binary |
| `CCompilerVersion.scons` | Compiler reporting | Outputs compiler version information |
| `Offsets.scons` | Structure offsets | Generates Python structure offset data (Python 3.13+) |

Each SCons file is a complete build script that:
1. Creates a SCons `Environment` with detected compilers
2. Configures compiler flags and settings
3. Discovers source files to compile
4. Defines build targets
5. Executes the build

**Sources:** [nuitka/build/Backend.scons:1-900](), [nuitka/build/Onefile.scons:1-500](), [nuitka/build/CCompilerVersion.scons:1-200](), [nuitka/build/Offsets.scons:1-400]()

### Backend.scons Structure

```mermaid
flowchart TD
    Start["Backend.scons Entry"] --> SetArgs["setArguments(ARGUMENTS)"]
    SetArgs --> InitScons["initScons()"]
    InitScons --> ParseArgs["Parse Arguments<br/>source_dir, result_exe, etc."]
    
    ParseArgs --> CreateEnv["createEnvironment()<br/>mingw_mode, msvc_version, target_arch"]
    CreateEnv --> DetectCC["Detect Compiler<br/>env['CC'], env['CCVERSION']"]
    
    DetectCC --> CheckWin["checkWindowsCompilerFound()<br/>Download winlibs if needed"]
    CheckWin --> SetupCC["setupCCompiler()<br/>LTO, PGO, optimization flags"]
    
    SetupCC --> ApplyPython["applyPythonBuildSettings()<br/>Python headers, libraries"]
    ApplyPython --> SetupScons["setupScons()<br/>BUILD_DIR, sconsign"]
    
    SetupScons --> DiscoverSrc["discoverSourceFiles()<br/>Scan source_dir, static_src"]
    DiscoverSrc --> AddConst["addConstantBlobFile()<br/>Resource mode for constants"]
    
    AddConst --> CreateTarget["Create Build Target<br/>env.Program() or env.SharedLibrary()"]
    CreateTarget --> EnableCache["Enable ccache/clcache"]
    EnableCache --> WriteReport["writeSconsReport()"]
    WriteReport --> Build["env.Default(target)<br/>Execute Build"]
    
    style CreateEnv fill:#f9f9f9
    style SetupCC fill:#f9f9f9
    style DiscoverSrc fill:#f9f9f9
    style CreateTarget fill:#f9f9f9
```

**Sources:** [nuitka/build/Backend.scons:103-900]()

## Compilation Flow from MainControl to SCons

The compilation process flows from Nuitka's main control logic through several layers before reaching SCons execution:

```mermaid
flowchart TD
    subgraph "MainControl.py"
        CompileTree["compileTree()"] --> MakeSource["makeSourceDirectory()<br/>Generate C files"]
        MakeSource --> RunDataComp["runDataComposer()<br/>Create constants.bin"]
        RunDataComp --> RunSconsBack["runSconsBackend()"]
    end
    
    subgraph "runSconsBackend()"
        GetOptions["getCommonSconsOptions()"] --> SetSconsOpts["Set scons_options dict<br/>source_dir, result_exe, etc."]
        SetSconsOpts --> SetEnvVals["Set env_values dict<br/>Build definitions"]
        SetEnvVals --> CheckPGO{"PGO Mode?"}
        CheckPGO -->|python| RunPython["Build + run for Python PGO"]
        CheckPGO -->|c generate| RunCGen["Build + run for C PGO"]
        CheckPGO -->|c use or no| RunNormal["runScons()"]
        RunPython --> RunNormal
        RunCGen --> SetPGOUse["scons_options['pgo_mode'] = 'use'"]
        SetPGOUse --> RunNormal
    end
    
    subgraph "SconsInterface.runScons()"
        SetupEnv["_setupSconsEnvironment()<br/>Set NUITKA_* env vars"]
        SetupEnv --> BuildCmd["_buildSconsCommand()<br/>Construct scons command line"]
        BuildCmd --> CreateDebug["_createSconsDebugScript()<br/>For debugging"]
        CreateDebug --> SubProc["subprocess.call(scons_command)"]
        SubProc --> CheckResult{"result == 0?"}
        CheckResult -->|Yes| CheckCache["checkCachingSuccess()"]
        CheckResult -->|No| ReturnFalse["return False"]
        CheckCache --> ReturnTrue["return True"]
    end
    
    subgraph "Backend.scons Execution"
        SconsStart["Backend.scons starts"] --> InitEnv["Initialize Environment"]
        InitEnv --> Compile["Compile source files"]
        Compile --> Link["Link binary"]
        Link --> SconsEnd["Backend.scons completes"]
    end
    
    RunSconsBack --> GetOptions
    RunNormal --> SetupEnv
    SubProc --> SconsStart
    SconsEnd --> CheckResult
    
    style CompileTree fill:#e1f5ff
    style RunSconsBack fill:#ffe1e1
    style RunNormal fill:#e1ffe1
    style SubProc fill:#f5e1ff
```

**Sources:** [nuitka/MainControl.py:945-1018](), [nuitka/MainControl.py:677-862](), [nuitka/build/SconsInterface.py:377-457](), [nuitka/build/SconsInterface.py:252-300]()

### Option Passing Mechanism

Options flow from command-line flags to SCons through a dictionary system:

```mermaid
graph LR
    subgraph "Python Side"
        CmdLine["Command Line<br/>--lto=yes, --jobs=4, etc."] --> Options["Options.py<br/>Parsed options"]
        Options --> GetCommon["getCommonSconsOptions()"]
        GetCommon --> SconsDict["scons_options dict"]
        GetCommon --> EnvDict["env_values dict"]
    end
    
    subgraph "Build Command"
        SconsDict --> BuildCmd["_buildSconsCommand()<br/>key=value pairs"]
        EnvDict --> WithEnv["withEnvironmentVarsOverridden()"]
    end
    
    subgraph "SCons Side"
        BuildCmd --> Arguments["ARGUMENTS in Backend.scons"]
        WithEnv --> OsEnv["os.environ in Backend.scons"]
        Arguments --> SetArgs["setArguments(ARGUMENTS)"]
        SetArgs --> GetArg["getArgumentRequired()<br/>getArgumentBool()<br/>getArgumentInt()"]
        GetArg --> UsedInScons["Used in scons logic"]
    end
    
    style GetCommon fill:#f9f9f9
    style BuildCmd fill:#f9f9f9
    style SetArgs fill:#f9f9f9
```

Key options passed to SCons include:

| Option | Type | Purpose |
|--------|------|---------|
| `source_dir` | Path | Directory containing generated C files |
| `result_exe` | Path | Target output binary path |
| `nuitka_src` | Path | Nuitka installation directory |
| `debug_mode` | Bool | Enable debug symbols |
| `lto_mode` | String | Link-time optimization mode |
| `pgo_mode` | String | Profile-guided optimization mode |
| `target_arch` | String | Target architecture |
| `python_version` | String | Python version being compiled for |
| `module_mode` | Bool | Creating extension module vs executable |
| `standalone_mode` | Bool | Standalone distribution mode |

**Sources:** [nuitka/build/SconsInterface.py:512-676](), [nuitka/build/SconsUtils.py:83-135](), [nuitka/build/Backend.scons:103-280]()

## Compiler Detection and Configuration

### Compiler Detection Process

```mermaid
flowchart TD
    Start["createEnvironment()"] --> PrepEnv["_prepareEnvironment()<br/>Check CC/CXX env vars"]
    PrepEnv --> CreateScons["SCons Environment()"]
    
    CreateScons --> CheckCC["Check env['CC']"]
    CheckCC --> Win32Check{Windows?}
    
    Win32Check -->|Yes| CheckMSVC["checkWindowsCompilerFound()"]
    Win32Check -->|No| DetectVer["Detect compiler version"]
    
    CheckMSVC --> HasCompiler{Compiler found?}
    HasCompiler -->|No, no MSVC| DownloadGCC["getCachedDownloadedMinGW64()<br/>Download winlibs gcc/clang"]
    HasCompiler -->|Yes| CheckArch["decideArchMismatch()<br/>Check target_arch matches"]
    DownloadGCC --> RecreateEnv["Recreate environment<br/>with MinGW"]
    
    CheckArch --> ArchOK{Arch matches?}
    ArchOK -->|No| DownloadGCC
    ArchOK -->|Yes| CheckSDK["_detectWindowsSDK()<br/>Check for Windows SDK"]
    
    CheckSDK --> SDKOk{SDK OK?}
    SDKOk -->|No| DownloadGCC
    SDKOk -->|Yes| DetectVer
    
    RecreateEnv --> DetectVer
    DetectVer --> SetMode["Set compiler mode:<br/>gcc_mode, clang_mode,<br/>msvc_mode, mingw_mode"]
    SetMode --> Return["Return env"]
    
    style CheckMSVC fill:#f9f9f9
    style DownloadGCC fill:#f9f9f9
    style DetectVer fill:#f9f9f9
```

The compiler detection logic in [nuitka/build/SconsCompilerSettings.py:287-454]() handles multiple scenarios:

1. **Explicit environment variable**: If `CC` is set, use that compiler
2. **MSVC detection**: On Windows, detect Visual Studio compiler
3. **Architecture mismatch**: Reject compilers with wrong architecture
4. **Windows SDK check**: Verify Windows SDK is installed for MSVC
5. **Fallback download**: Download winlibs MinGW64 if no suitable compiler found

**Sources:** [nuitka/build/SconsCompilerSettings.py:287-454](), [nuitka/build/SconsUtils.py:213-405](), [nuitka/utils/Download.py:132-258]()

### Compiler Settings and Optimizations

The `setupCCompiler()` function in [nuitka/build/SconsCompilerSettings.py:752-1300]() configures compiler flags:

```mermaid
graph TD
    Setup["setupCCompiler()"] --> DetectC11["_enableC11Settings()<br/>Decide C11 vs C++ mode"]
    Setup --> EnableLTO["_enableLtoSettings()<br/>Link-time optimization"]
    Setup --> EnablePGO["_enablePgoSettings()<br/>Profile-guided optimization"]
    Setup --> Platform["Platform-specific settings"]
    
    DetectC11 --> C11Check{C11 mode?}
    C11Check -->|Yes, gcc| AddC11Flag["CFLAGS += ['-std=c11']"]
    C11Check -->|Yes, msvc| AddMSVCC11["CFLAGS += ['/std:c11']"]
    C11Check -->|No| AddNonC11["CPPDEFINES += ['_NUITKA_NON_C11_MODE']"]
    
    EnableLTO --> LTOCheck{LTO enabled?}
    LTOCheck -->|Yes, gcc| AddGccLTO["CCFLAGS += ['-flto=%d' % job_count]"]
    LTOCheck -->|Yes, msvc| AddMsvcLTO["CCFLAGS += ['/GL']<br/>LINKFLAGS += ['/LTCG']"]
    
    EnablePGO --> PGOGen{PGO mode?}
    PGOGen -->|generate, gcc| AddGccPGOGen["CCFLAGS += ['-fprofile-generate']"]
    PGOGen -->|generate, msvc| AddMsvcPGOGen["LINKFLAGS += ['/GENPROFILE']"]
    PGOGen -->|use, gcc| AddGccPGOUse["CCFLAGS += ['-fprofile-use']"]
    PGOGen -->|use, msvc| AddMsvcPGOUse["LINKFLAGS += ['/USEPROFILE']"]
    
    Platform --> WinSettings["_enableWin32TargetSettings()"]
    Platform --> MacSettings["_enableMacOSTargetSettings()"]
    Platform --> AIXSettings["_enableAIXTargetSettings()"]
    
    style DetectC11 fill:#f9f9f9
    style EnableLTO fill:#f9f9f9
    style EnablePGO fill:#f9f9f9
```

**C11 Mode Decision** ([nuitka/build/SconsCompilerSettings.py:84-131]()):
- Forced by `force-c11-mode` or `force-cpp-mode` experimental flags
- Enabled for ClangCL
- Enabled for MSVC 14.3+ with Windows SDK >= 10.0.19041.0
- Enabled for Clang
- Enabled for GCC 5+
- Otherwise falls back to C++ mode

**LTO Mode Decision** ([nuitka/build/SconsCompilerSettings.py:133-282]()):
- Default is `auto`, which resolves based on compiler and Python flavor
- Known good: MSVC 14+, Nuitka-Python, Fedora Python, Arch Python, macOS Clang
- Known bad: CondaCC, Zig on macOS, old MinGW64 Clang
- Disabled for large compilations (>250 modules) unless explicitly requested

**Sources:** [nuitka/build/SconsCompilerSettings.py:752-1300](), [nuitka/build/SconsCompilerSettings.py:84-282]()

## Build Caching System

Nuitka integrates with compilation caching tools to speed up repeated compilations:

```mermaid
graph TB
    subgraph "ccache (Unix/Linux/macOS)"
        EnableCcache["enableCcache()"]
        EnableCcache --> FindCcache["Find ccache binary"]
        FindCcache --> FoundCcache{Found?}
        FoundCcache -->|No, macOS| DownloadCcache["getCachedDownload()<br/>Download ccache 4.2.1"]
        FoundCcache -->|Yes| SetCcacheEnv["Set CCACHE_* env vars"]
        DownloadCcache --> SetCcacheEnv
        SetCcacheEnv --> InjectCcache["_injectCcache()<br/>Prepend ccache to CC"]
        InjectCcache --> Result1["env['CC'] = 'ccache /path/to/gcc'"]
    end
    
    subgraph "clcache (Windows/MSVC)"
        EnableClcache["enableClcache()"]
        EnableClcache --> ImportClcache["Import inline copy of clcache"]
        ImportClcache --> SetClcacheEnv["Set CLCACHE_* env vars"]
        SetClcacheEnv --> Result2["env['CC'] = '<clcache>'"]
    end
    
    subgraph "Cache Directories"
        CacheDir["getCacheDir('ccache')<br/>or getCacheDir('clcache')"]
        CacheDir --> AppDirs["_getCacheDir()<br/>from appdirs or NUITKA_CACHE_DIR"]
        AppDirs --> CachePath["~/.cache/Nuitka/ccache/<br/>or ~/.cache/Nuitka/clcache/"]
    end
    
    subgraph "Spawn Monitoring"
        SconsSpawn["enableSpawnMonitoring()"]
        SconsSpawn --> CustomSpawn["Custom spawn function"]
        CustomSpawn --> RunClcache{CC == '<clcache>'?}
        RunClcache -->|Yes| ClcacheInline["runClCache()<br/>Call clcache Python API"]
        RunClcache -->|No| NormalSpawn["_runProcessMonitored()<br/>executeProcess()"]
    end
    
    Result1 --> SconsSpawn
    Result2 --> SconsSpawn
    
    style EnableCcache fill:#f9f9f9
    style EnableClcache fill:#f9f9f9
    style CacheDir fill:#f9f9f9
    style SconsSpawn fill:#f9f9f9
```

### ccache Configuration

The `enableCcache()` function in [nuitka/build/SconsCaching.py:143-224]() configures ccache:

1. **Detection paths**: 
   - `NUITKA_CCACHE_BINARY` environment variable
   - PATH search with `getExecutablePath("ccache")`
   - Guessed paths on macOS: Homebrew, `/usr/local/opt/ccache`, `/opt/homebrew/bin/ccache`
   - Download from https://nuitka.net/ccache/v4.2.1/ on macOS Intel 10.14+

2. **Environment variables set**:
   - `CCACHE_LOGFILE`: Points to `{source_dir}/ccache-{pid}.txt`
   - `CCACHE_DIR`: Points to cache directory (default: `~/.cache/Nuitka/ccache`)
   - `CCACHE_SLOPPINESS`: `include_file_ctime,include_file_mtime`

3. **Injection**: Prepends ccache to compiler command: `env["CC"] = "ccache /path/to/gcc"`

### clcache Integration

The `enableClcache()` function in [nuitka/build/SconsCaching.py:226-274]() uses an inline copy of clcache:

1. **Import inline copy**: [nuitka/build/SconsCaching.py:232-233]()
2. **Set special marker**: `env["CC"] = "<clcache>"` 
3. **Environment variables**:
   - `CLCACHE_CL`: Path to actual cl.exe
   - `CLCACHE_DIR`: Cache directory
   - `CLCACHE_STATS`: Statistics file path
   - `CLCACHE_NODIRECT`: `"1"` (use hash-based mode)
   - `CLCACHE_HIDE_OUTPUTS`: `"1"` (suppress output)

4. **Spawn interception**: When spawning `<clcache>`, calls `runClCache()` from [nuitka/build/SconsCaching.py:452-499]() directly in-process

### Cache Statistics

After compilation, cache statistics are reported:

- **ccache**: Parses log file in [nuitka/build/SconsCaching.py:293-374]() to show hits/misses
- **clcache**: Uses clcache API to report statistics in [nuitka/build/SconsCaching.py:376-450]()

**Sources:** [nuitka/build/SconsCaching.py:143-499](), [nuitka/build/Backend.scons:879-893](), [nuitka/build/SconsSpawn.py:136-230]()

## Spawn Monitoring and Progress Tracking

### Process Spawning

Nuitka replaces SCons' default spawn mechanism with a monitored version:

```mermaid
flowchart TD
    Enable["enableSpawnMonitoring()"] --> Replace["Replace SCons spawn functions"]
    Replace --> Windows{Windows?}
    Windows -->|Yes| WinSpawn["spawnWindowsCommand()"]
    Windows -->|No| UnixSpawn["spawnUnixCommand()"]
    
    WinSpawn --> CheckCmd{Command type?}
    CheckCmd -->|"del"| DirectDel["os.unlink() directly"]
    CheckCmd -->|"<clcache>"| CallClcache["runClCache()"]
    CheckCmd -->|other| RunMonitored["_runProcessMonitored()"]
    
    UnixSpawn --> RunMonitored
    
    RunMonitored --> Thread["SubprocessThread.start()"]
    Thread --> Execute["executeProcess() with rusage"]
    Thread --> Join["thread.join(360)"]
    Join --> Alive{Still alive?}
    Alive -->|Yes| ReportSlow["reportSlowCompilation()"]
    Alive -->|No| UpdateProg["updateSconsProgressBar()"]
    ReportSlow --> WaitMore["thread.join() (wait more)"]
    WaitMore --> UpdateProg
    
    UpdateProg --> CheckResult{Exit code?}
    CheckResult -->|0| CheckOutput["Check for unexpected output"]
    CheckResult -->|!= 0| ReportError["Report error"]
    
    CheckOutput --> Filter{Need filtering?}
    Filter -->|link.exe| FilterLink["_filterMsvcLinkOutput()"]
    Filter -->|cl.exe| FilterCl["Filter cl.exe noise"]
    Filter -->|No| Return["Return exit code"]
    FilterLink --> Return
    FilterCl --> Return
    
    style RunMonitored fill:#f9f9f9
    style Thread fill:#f9f9f9
    style UpdateProg fill:#f9f9f9
```

The spawn monitoring in [nuitka/build/SconsSpawn.py:1-540]() provides:

1. **Long compilation warnings**: If a compilation takes >6 minutes, reports slow compilation
2. **Progress bar updates**: Updates progress after each compilation unit
3. **Output filtering**: Removes noise from MSVC compiler output
4. **Error detection**: Detects corrupt object files and suggests cache cleanup
5. **Resource tracking**: Collects rusage data for performance analysis

### Progress Bar

The progress bar in [nuitka/build/SconsProgress.py:1-70]() tracks two stages:

1. **Compilation stage**: Shows "C Source Generation" → "Backend C compilation"
2. **Linking stage**: Shows linking progress

Progress is updated by `updateSconsProgressBar()` called from spawn functions.

**Sources:** [nuitka/build/SconsSpawn.py:1-540](), [nuitka/build/SconsProgress.py:1-70]()

## Constants Blob Resource Modes

Nuitka stores program constants in a binary blob file `__constants.bin`. The `decideConstantsBlobResourceMode()` function in [nuitka/build/SconsCompilerSettings.py:457-513]() selects how this blob is embedded:

```mermaid
graph TD
    Decide["decideConstantsBlobResourceMode()"] --> EnvVar{NUITKA_RESOURCE_MODE<br/>env var set?}
    EnvVar -->|Yes| UseEnv["Use env var value"]
    EnvVar -->|No| Platform{Platform?}
    
    Platform -->|Windows| CheckClangCL{ClangCL MSVC 14.3+?}
    CheckClangCL -->|Yes| C23Embed["c23_embed"]
    CheckClangCL -->|No| WinRes["win_resource"]
    
    Platform -->|MSYS2 Posix| LinkerMode["linker"]
    Platform -->|macOS| MacSection["mac_section"]
    Platform -->|Zig| C23Embed
    Platform -->|AIX| CodeMode["code"]
    
    Platform -->|Linux/BSD| CheckCompiler{Compiler?}
    CheckCompiler -->|Clang 19+| C23Embed
    CheckCompiler -->|GCC 15+| C23Embed
    CheckCompiler -->|GCC + LTO| CheckMode{Module mode?}
    CheckMode -->|Yes| CodeMode
    CheckMode -->|No| LinkerMode
    CheckCompiler -->|Other| Incbin["incbin"]
    
    UseEnv --> Apply["Apply mode"]
    WinRes --> Apply
    MacSection --> Apply
    LinkerMode --> Apply
    C23Embed --> Apply
    CodeMode --> Apply
    Incbin --> Apply
```

### Resource Mode Implementations

| Mode | Implementation | Platforms |
|------|---------------|-----------|
| `win_resource` | Windows resource attached with resource compiler | Windows (default) |
| `mac_section` | Binary section via `-sectcreate __DATA` | macOS (default) |
| `incbin` | GCC/Clang `.incbin` directive | Linux, BSD (default) |
| `linker` | Link binary blob with `-b binary` linker flag | MSYS2, some GCC+LTO |
| `code` | Generate C array with hex bytes | AIX, workaround for bugs |
| `c23_embed` | C23 `#embed` directive | Newer compilers (Clang 19+, GCC 15+) |

The `addConstantBlobFile()` function in [nuitka/build/SconsCompilerSettings.py:516-658]() implements each mode, generating appropriate preprocessor defines and linker flags.

**Sources:** [nuitka/build/SconsCompilerSettings.py:457-658](), [nuitka/build/Backend.scons:679-684]()

## Environment and Build Definitions

### Environment Variables

SCons receives environment variables through `env_values` dictionary:

```mermaid
graph LR
    subgraph "Environment Variable Flow"
        MainCtrl["MainControl.py<br/>getBuildDefinitions()"] --> EnvVals["env_values dict"]
        EnvVals --> Catalog["_NUITKA_BUILD_DEFINITIONS_CATALOG"]
        EnvVals --> WithEnv["withEnvironmentVarsOverridden()"]
        WithEnv --> SconsProcess["SCons subprocess"]
        SconsProcess --> Access["os.environ in Backend.scons"]
        Access --> BuildDef["createBuildDefinitionsFile()"]
        BuildDef --> Header["build_definitions.h"]
    end
    
    style EnvVals fill:#f9f9f9
    style BuildDef fill:#f9f9f9
```

Key environment variables:

- `NUITKA_PACKAGE_DIR`: Path to Nuitka package for imports
- `NUITKA_PYTHON_EXE_PATH`: Path to Python being compiled for
- `NUITKA_QUIET`: Suppress scons output
- `NUITKA_ONEFILE_CHILD_GRACE_TIME_INT`: Onefile timeout value
- `_NUITKA_BUILD_DEFINITIONS_CATALOG`: Comma-separated list of build definition keys
- Plugin-contributed variables from `getBuildDefinitions()`

### Build Definitions Header

The `createBuildDefinitionsFile()` in [nuitka/build/Backend.scons:773-843]() generates `build_definitions.h`:

```c
// Example generated content:
#define NUITKA_MAIN_MODULE_NAME "myapp"
#define NUITKA_MAIN_IS_PACKAGE_BOOL 0
#define SYSFLAG_NO_SITE 0
#define SYSFLAG_VERBOSE 0
#define _NUITKA_NO_ASSERTS 0
```

This header is included by the generated C code to access configuration values at compile time.

**Sources:** [nuitka/build/Backend.scons:773-843](), [nuitka/build/SconsInterface.py:377-457](), [nuitka/build/SconsUtils.py:137-158]()

## Onefile Bootstrap Build

The onefile mode requires a separate bootstrap binary built with `Onefile.scons`:

```mermaid
flowchart TD
    Pack["packDistFolderToOnefileBootstrap()"] --> CleanDir["cleanSconsDirectory()<br/>Clean source_dir"]
    CleanDir --> CheckPlatform{Platform?}
    
    CheckPlatform -->|macOS| Compress1["runOnefileCompressor()<br/>Create __payload.bin"]
    CheckPlatform -->|Other| SkipCompress["Skip compression"]
    
    Compress1 --> RunScons["_runOnefileScons()"]
    SkipCompress --> RunScons
    
    RunScons --> BuildOnefile["Build with Onefile.scons:<br/>- OnefileBootstrap.c<br/>- OnefileSplashScreen.cpp (optional)<br/>- zstd inline copy"]
    
    BuildOnefile --> PostProcess["executePostProcessingResources()"]
    PostProcess --> CheckPlatform2{Platform?}
    
    CheckPlatform2 -->|macOS| Sign["addMacOSCodeSignature()"]
    CheckPlatform2 -->|Windows| Compress2["runOnefileCompressor()<br/>Create __payload.bin"]
    CheckPlatform2 -->|Linux| Compress2
    
    Sign --> Done["Onefile binary complete"]
    
    Compress2 --> AttachPayload{Platform?}
    AttachPayload -->|Windows| WinAttach["addResourceToFile()<br/>RT_RCDATA resource"]
    AttachPayload -->|Linux| LinuxAttach["Append to binary file"]
    
    WinAttach --> Done
    LinuxAttach --> Done
    
    style RunScons fill:#f9f9f9
    style BuildOnefile fill:#f9f9f9
    style Compress1 fill:#f9f9f9
    style Compress2 fill:#f9f9f9
```

The bootstrap binary unpacks the payload at runtime. On macOS, the payload is embedded as a section during linking. On Windows/Linux, it's attached after compilation.

**Sources:** [nuitka/freezer/Onefile.py:205-286](), [nuitka/freezer/Onefile.py:78-110](), [nuitka/build/Onefile.scons:1-500]()

## Debugging SCons Issues

Nuitka provides several debugging mechanisms:

### Debug Script Generation

For each SCons invocation, a debug script is created in [nuitka/build/SconsInterface.py:303-366]():

- **Python script**: `{source_dir}/scons-debug.py` - Contains full environment and command
- **Shell script**: `{source_dir}/scons-debug.sh` or `.bat` - Wrapper to execute the Python script

These scripts allow re-running the exact SCons command independently.

### SCons Report

After each build, a report is written by `writeSconsReport()` in [nuitka/build/SconsUtils.py:495-537](). The report contains:

- All SCons environment variables
- Compiler paths and versions
- Build flags used
- Target information

The report is read by `readSconsReport()` and individual values accessed with `getSconsReportValue()`.

### Unexpected Output Tracking

The spawn monitoring system in [nuitka/build/SconsSpawn.py:195-206]() captures unexpected compiler output and writes it to a report via `reportSconsUnexpectedOutput()` in [nuitka/build/SconsUtils.py:539-560]().

**Sources:** [nuitka/build/SconsInterface.py:303-366](), [nuitka/build/SconsUtils.py:495-605](), [nuitka/build/SconsSpawn.py:195-206]()

## Platform-Specific Build Considerations

### Windows

- **Compiler choice**: MSVC preferred, automatic MinGW64 download as fallback
- **Stack size**: Set to 8MB (x64) or 4MB (x86) via `/STACK` or `-Wl,--stack`
- **Import libraries**: Created in build directory via `/IMPLIB`
- **Constants**: Embedded as Windows resource (`RT_RCDATA`)
- **Path handling**: Uses `getWindowsShortPathName()` to avoid Unicode issues with SCons
- **Depends.exe**: Used for DLL dependency analysis

### macOS

- **Compiler**: Clang required
- **Target flags**: `--target={arch}-apple-macos{version}`
- **Constants**: Embedded as Mach-O section via `-sectcreate`
- **RPATH**: Fixed with `install_name_tool` after build
- **Code signing**: Applied automatically for onefile mode
- **Framework linking**: `-framework CoreFoundation` for app bundles

### Linux/BSD

- **Compiler**: GCC or Clang
- **Constants**: Uses `.incbin` directive by default
- **RPATH**: Set with `-Wl,-rpath` and `-Wl,--disable-new-dtags`
- **DLL detection**: Uses `ldd` for dependency scanning
- **Static Python**: Requires `-rdynamic` for symbol export

**Sources:** [nuitka/build/SconsCompilerSettings.py:661-708](), [nuitka/build/Backend.scons:416-677](), [nuitka/freezer/DllDependenciesWin32.py:1-300](), [nuitka/freezer/DllDependenciesMacOS.py:1-400](), [nuitka/freezer/DllDependenciesPosix.py:1-200]()

---

# Page: Plugin Architecture

# Plugin Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [misc/nuitka-package-config-schema.json](misc/nuitka-package-config-schema.json)
- [nuitka/plugins/PluginBase.py](nuitka/plugins/PluginBase.py)
- [nuitka/plugins/Plugins.py](nuitka/plugins/Plugins.py)
- [nuitka/plugins/standard/AntiBloatPlugin.py](nuitka/plugins/standard/AntiBloatPlugin.py)
- [nuitka/plugins/standard/DllFilesPlugin.py](nuitka/plugins/standard/DllFilesPlugin.py)
- [nuitka/plugins/standard/EventletPlugin.py](nuitka/plugins/standard/EventletPlugin.py)
- [nuitka/plugins/standard/GeventPlugin.py](nuitka/plugins/standard/GeventPlugin.py)
- [nuitka/plugins/standard/ImplicitImports.py](nuitka/plugins/standard/ImplicitImports.py)
- [nuitka/plugins/standard/MultiprocessingPlugin.py](nuitka/plugins/standard/MultiprocessingPlugin.py)
- [nuitka/plugins/standard/NumpyPlugin.py](nuitka/plugins/standard/NumpyPlugin.py)
- [nuitka/plugins/standard/OptionsNannyPlugin.py](nuitka/plugins/standard/OptionsNannyPlugin.py)
- [nuitka/plugins/standard/PySidePyQtPlugin.py](nuitka/plugins/standard/PySidePyQtPlugin.py)
- [nuitka/plugins/standard/TensorflowPlugin.py](nuitka/plugins/standard/TensorflowPlugin.py)
- [nuitka/plugins/standard/TkinterPlugin.py](nuitka/plugins/standard/TkinterPlugin.py)
- [nuitka/plugins/standard/TorchPlugin.py](nuitka/plugins/standard/TorchPlugin.py)
- [nuitka/plugins/standard/standard.nuitka-package.config.yml](nuitka/plugins/standard/standard.nuitka-package.config.yml)
- [tests/standalone/TkInterUsing.py](tests/standalone/TkInterUsing.py)

</details>



The plugin architecture is Nuitka's extensibility system that allows modification of compilation behavior at multiple stages. Plugins can add implicit imports, modify source code, include data files and DLLs, and influence compilation decisions. Most package-specific adaptations are driven by YAML configuration in `standard.nuitka-package.config.yml`, which standard plugins interpret through a flexible expression evaluation system.

For information about how plugins integrate with the import system, see [Import System and Module Resolution](#4). For details on standalone packaging that plugins configure, see [Standalone Mode](#5.1).

## Plugin System Overview

Nuitka's plugin system consists of three layers: **plugin management** (loading and activation), **plugin base classes** (defining hooks and utilities), and **YAML-driven configuration** (declarative package behavior). The system supports both standard plugins (shipped with Nuitka) and user plugins (custom Python scripts).

### Plugin Loading and Activation

**Plugin Discovery and Loading**

```mermaid
flowchart TD
    Start["loadPlugins()"] --> LoadStd["loadStandardPluginClasses()"]
    LoadStd --> ScanPkg["Scan nuitka.plugins.standard"]
    ScanPkg --> ScanComm["Scan nuitka.plugins.commercial"]
    
    ScanPkg --> IterMod["iter_modules() for .py files"]
    IterMod --> LoadMod["Load each plugin module"]
    LoadMod --> FindClasses["Find NuitkaPluginBase subclasses"]
    
    FindClasses --> CheckDetector{"Has detector_for?"}
    CheckDetector -->|Yes| PairDetector["Pair detector with plugin"]
    CheckDetector -->|No| StandalonePlugin["Standalone plugin"]
    
    PairDetector --> Register["_addPluginClass()"]
    StandalonePlugin --> Register
    
    Register --> Store["plugin_name2plugin_classes[name]"]
    
    Start --> LoadUser["Load user plugins from paths"]
    LoadUser --> ImportUser["importFileAsModule()"]
    ImportUser --> Register
    
    Store --> Activate["Activate enabled plugins"]
    Activate --> CheckAlways{"isAlwaysEnabled()?"}
    CheckAlways -->|Yes| CreateInst["_addActivePlugin()"]
    CheckAlways -->|No| CheckEnabled{"In --enable-plugin?"}
    CheckEnabled -->|Yes| CreateInst
    
    CreateInst --> InitPlugin["plugin_class(**plugin_args)"]
    InitPlugin --> StoreActive["active_plugins[plugin_name]"]
    StoreActive --> UpdateTags["control_tags.update()"]
```

**Sources:** [nuitka/plugins/Plugins.py:307-420](), [nuitka/plugins/Plugins.py:114-159]()

The plugin loading process scans the `nuitka.plugins.standard` package and any commercial plugins, importing each module and identifying `NuitkaPluginBase` subclasses. Plugins can have optional **detector classes** that warn users when a plugin may be needed but isn't enabled.

Key data structures:
- `plugin_name2plugin_classes` - Maps plugin names to (plugin_class, detector_class) tuples
- `active_plugins` - OrderedDict of activated plugin instances
- `control_tags` - Dict of boolean tags used in YAML condition evaluation

**Plugin Activation Flow**

| Activation Method | When Used | Example |
|------------------|-----------|---------|
| `isAlwaysEnabled()` returns True | Core functionality plugins | `implicit-imports`, `anti-bloat`, `dll-files` |
| `--enable-plugin=<name>` | Optional standard plugins | `tk-inter`, `pyside6` |
| `--user-plugin=<path>` | Custom user plugins | `/path/to/my_plugin.py` |

**Sources:** [nuitka/plugins/Plugins.py:114-159](), [nuitka/plugins/PluginBase.py:481-495]()

### Plugin Base Classes

**NuitkaPluginBase Class Hierarchy**

```mermaid
classDiagram
    class NuitkaPluginBase {
        +str plugin_name
        +str plugin_desc
        +str plugin_category
        +isAlwaysEnabled() bool
        +isRelevant() bool
        +getImplicitImports(module) iterator
        +onModuleSourceCode(module_name, source_code) str
        +createPreModuleLoadCode(module) tuple
        +createPostModuleLoadCode(module) tuple
        +onModuleEncounter(using_module, module_name) bool
        +considerDataFiles(module) iterator
        +considerExtraDlls(module) iterator
        +onModuleCompleteSet(module_set)
        +locateModule(module_name) str
        +queryRuntimeInformationMultiple(info_name, values) namedtuple
    }
    
    class NuitkaYamlPluginBase {
        +YamlConfig config
        +evaluateCondition(full_name, condition) bool
        +evaluateExpression(module_name, expression) object
        +getPackageVersion(package_name) tuple
    }
    
    class ImplicitImports["NuitkaPluginImplicitImports"]
    class AntiBloat["NuitkaPluginAntiBloat"]
    class DllFiles["NuitkaPluginDllFiles"]
    class DataFiles["NuitkaPluginDataFileCollector"]
    class OptionsNanny["NuitkaPluginOptionsNanny"]
    
    class PySidePyQt["NuitkaPluginQtBindingsPluginBase"]
    class TkInter["NuitkaPluginTkinter"]
    class Multiprocessing["NuitkaPluginMultiprocessingWorkarounds"]
    
    NuitkaPluginBase <|-- NuitkaYamlPluginBase
    NuitkaYamlPluginBase <|-- ImplicitImports
    NuitkaYamlPluginBase <|-- AntiBloat
    NuitkaYamlPluginBase <|-- DllFiles
    NuitkaYamlPluginBase <|-- DataFiles
    NuitkaYamlPluginBase <|-- OptionsNanny
    
    NuitkaPluginBase <|-- PySidePyQt
    NuitkaPluginBase <|-- TkInter
    NuitkaPluginBase <|-- Multiprocessing
```

**Sources:** [nuitka/plugins/PluginBase.py:445-470](), [nuitka/plugins/YamlPluginBase.py:1-50]()

`NuitkaPluginBase` provides the foundational interface with utility methods like `locateModule()` for finding module files and `queryRuntimeInformationMultiple()` for executing Python code in a subprocess to extract runtime information. `NuitkaYamlPluginBase` extends this with YAML configuration processing capabilities.

**Sources:** [nuitka/plugins/PluginBase.py:445-1500]()

## Plugin Hooks and Lifecycle

Plugins intercept compilation at specific phases through hook methods. The following diagram shows when each hook is called during compilation:

**Plugin Hook Lifecycle**

```mermaid
flowchart TD
    Start["Compilation Start"] --> CompStart["onCompilationStartChecks()"]
    CompStart --> ModInit["onModuleInitialSet()"]
    
    ModInit --> DiscoverLoop["Module Discovery Loop"]
    
    DiscoverLoop --> Encounter["onModuleEncounter(module_name)"]
    Encounter --> Decision{"Allow recursion?"}
    Decision -->|No| SkipMod["Skip module"]
    Decision -->|Yes| UsageLook["onModuleUsageLookAhead()"]
    
    UsageLook --> Recursion["onModuleRecursion()"]
    Recursion --> Discovered["onModuleDiscovered(module)"]
    
    Discovered --> PreLoad["createPreModuleLoadCode()"]
    PreLoad --> SourceMod["onModuleSourceCode()"]
    SourceMod --> Parse["Parse & Build AST"]
    
    Parse --> PostLoad["createPostModuleLoadCode()"]
    PostLoad --> FakeDep["createFakeModuleDependency()"]
    
    FakeDep --> ImplicitImp["getImplicitImports()"]
    ImplicitImp --> ExtraScan["getPackageExtraScanPaths()"]
    
    ExtraScan --> MoreMods{"More modules?"}
    MoreMods -->|Yes| DiscoverLoop
    MoreMods -->|No| Complete["onModuleCompleteSet()"]
    
    Complete --> Standalone{"Standalone mode?"}
    Standalone -->|Yes| DataFiles["considerDataFiles()"]
    DataFiles --> ExtraDlls["considerExtraDlls()"]
    ExtraDlls --> Copied["onCopiedDLLs()"]
    Copied --> DistFinish["onStandaloneDistributionFinished()"]
    
    Standalone -->|No| End["Compilation End"]
    DistFinish --> End
```

**Sources:** [nuitka/plugins/Plugins.py:640-1200](), [nuitka/plugins/PluginBase.py:558-788]()

### Key Plugin Hooks

**Module Discovery and Control Hooks**

| Hook Method | Purpose | Return Value | Example Use |
|-------------|---------|--------------|-------------|
| `onModuleEncounter()` | Decide if module should be included | `True`/`False`/`None` | Force inclusion of multiprocessing modules |
| `onModuleUsageLookAhead()` | React to potential module usage | None | Setup hard imports for lazy loaders |
| `onModuleRecursion()` | React to confirmed module recursion | None | Track GUI toolkit usage |
| `decideCompilation()` | Override compilation mode | `"bytecode"`/`"compiled"`/`None` | Keep `dns` modules as bytecode for monkey patching |

**Sources:** [nuitka/plugins/PluginBase.py:712-767](), [nuitka/plugins/standard/MultiprocessingPlugin.py:165-176]()

**Source Code Modification Hooks**

```python
# Hook signature from PluginBase.py:569-585
def onModuleSourceCode(self, module_name, source_filename, source_code):
    """Inspect or modify source code before parsing.
    
    Args:
        module_name: ModuleName object
        source_filename: Path to source file
        source_code: Original source code string
        
    Returns:
        Modified source code string
    """
```

The `onModuleSourceCode()` hook is used by `AntiBloatPlugin` to remove unwanted imports, and by `ImplicitImports` to detect and handle lazy loader patterns like `lazy_loader.attach()`.

**Sources:** [nuitka/plugins/PluginBase.py:569-585](), [nuitka/plugins/standard/AntiBloatPlugin.py:668-850](), [nuitka/plugins/standard/ImplicitImports.py:375-556]()

**Code Injection Hooks**

```mermaid
graph LR
    Module["Module Import"] --> CheckPre{"createPreModuleLoadCode()?"}
    CheckPre -->|Has code| PreTrigger["Create pre-load trigger module"]
    CheckPre -->|None| Import["Import Module"]
    PreTrigger --> Import
    
    Import --> CheckPost{"createPostModuleLoadCode()?"}
    CheckPost -->|Has code| PostTrigger["Create post-load trigger module"]
    CheckPost -->|None| Complete["Complete"]
    PostTrigger --> Complete
```

**Sources:** [nuitka/plugins/PluginBase.py:611-679](), [nuitka/plugins/Plugins.py:905-1026]()

Pre-load and post-load code is stored in special trigger modules with naming patterns:
- Pre-load: `{module_name}-preLoad`
- Post-load: `{module_name}-postLoad`

Example from `TkinterPlugin`:
```python
# Set environment variables before tkinter imports
code = r"""
import os
os.environ["TCL_LIBRARY"] = os.path.join(__nuitka_binary_dir, "tcl")
os.environ["TK_LIBRARY"] = os.path.join(__nuitka_binary_dir, "tk")
"""
```

**Sources:** [nuitka/plugins/standard/TkinterPlugin.py:100-124]()

## YAML Configuration System

The heart of Nuitka's package support is the YAML configuration in `standard.nuitka-package.config.yml`, which contains over 300,000 lines of package-specific configurations. This file drives behavior for hundreds of packages through conditional expressions.

**YAML Configuration Structure**

```mermaid
graph TD
    YamlRoot["standard.nuitka-package.config.yml"] --> Entries["List of module entries"]
    
    Entries --> ModName["module-name: 'package.module'"]
    
    ModName --> ImplicitImp["implicit-imports:"]
    ModName --> AntiBloat["anti-bloat:"]
    ModName --> DataFiles["data-files:"]
    ModName --> Dlls["dlls:"]
    ModName --> Options["options:"]
    ModName --> ImportHacks["import-hacks:"]
    
    ImplicitImp --> Depends["depends: [module_list]"]
    ImplicitImp --> PreCode["pre-import-code: [code]"]
    ImplicitImp --> PostCode["post-import-code: [code]"]
    ImplicitImp --> When1["when: condition"]
    
    AntiBloat --> Replacements["replacements: {old: new}"]
    AntiBloat --> ChangeFunc["change_function: {func: mode}"]
    AntiBloat --> NoFollow["no-auto-follow: {mod: reason}"]
    AntiBloat --> When2["when: condition"]
    
    DataFiles --> Dirs["dirs: [dir_list]"]
    DataFiles --> Patterns["patterns: [*.ext]"]
    DataFiles --> Metadata["include-metadata: [pkg]"]
    DataFiles --> When3["when: condition"]
    
    Dlls --> FromFiles["from_filenames: {prefixes, suffixes}"]
    Dlls --> ByCode["by_code: {setup_code, filename_code}"]
    Dlls --> When4["when: condition"]
```

**Sources:** [nuitka/plugins/standard/standard.nuitka-package.config.yml:1-50](), [misc/nuitka-package-config-schema.json:1-450]()

**Configuration Sections**

| Section | Purpose | Handled By Plugin |
|---------|---------|------------------|
| `implicit-imports` | Declare hidden dependencies | `ImplicitImports` |
| `anti-bloat` | Remove unwanted code/imports | `AntiBloat` |
| `data-files` | Include package resources | `DataFileCollector` |
| `dlls` | Include native libraries | `DllFiles` |
| `options` | Validate compilation options | `OptionsNanny` |
| `import-hacks` | Custom import behavior | `ImplicitImports` |

**Sources:** [misc/nuitka-package-config-schema.json:1-450]()

### Conditional Expressions

The `when:` field allows conditional application of configuration using Python expressions evaluated in a special context:

**Evaluation Context**

```mermaid
graph TD
    Context["Evaluation Context"] --> Platform["Platform: win32, linux, macos, android"]
    Context --> Mode["Mode: standalone, onefile, module_mode"]
    Context --> Versions["Version checks: python312_or_higher"]
    Context --> Functions["Functions: version(), has_module()"]
    Context --> ControlTags["Control Tags: use_pytest, use_ipython"]
    
    Functions --> VersionFunc["version('package') returns tuple"]
    Functions --> HasModule["has_module('module') returns bool"]
    Functions --> IsPlugin["plugin('name') returns bool"]
    Functions --> GetDist["get_dist_name('pkg') returns str"]
    
    ControlTags --> FromPlugins["Set by plugin options"]
    ControlTags --> FromAntiB["Set by AntiBloat modes"]
    
    Example1["when: 'win32 and standalone'"]
    Example2["when: 'version(\"numpy\") >= (1,20)'"]
    Example3["when: 'not use_pytest'"]
```

**Sources:** [nuitka/plugins/PluginBase.py:149-250](), [nuitka/plugins/YamlPluginBase.py:140-250]()

Example YAML entries showing conditional expressions:

```yaml
- module-name: 'cv2'
  implicit-imports:
    - depends:
        - '["cv2.%s" % m for m in get_variable("cv2_extra_sub_modules")]'
      when: 'not is_conda_package("cv2") and not version(get_dist_name("cv2")) < (4,6)'

- module-name: 'certifi.core'
  anti-bloat:
    - description: 'avoid using importlib.resources without need'
      replacements_plain:
        'from importlib.resources import path as get_path': 'raise ImportError'
      when: 'version("certifi") < (2025,)'
```

**Sources:** [nuitka/plugins/standard/standard.nuitka-package.config.yml:963-1012](), [nuitka/plugins/standard/standard.nuitka-package.config.yml:740-748]()

### Expression Evaluation Implementation

```python
# From YamlPluginBase.py
def evaluateCondition(self, full_name, condition):
    """Evaluate a YAML condition expression."""
    context = _makeEvaluationContext(
        logger=self,
        full_name=full_name,
        config_name="when condition"
    )
    
    try:
        # Safe evaluation in restricted context
        result = eval(condition, context)
        return bool(result)
    except Exception:
        self.sysexit("Error evaluating condition: %s" % condition)
```

**Sources:** [nuitka/plugins/YamlPluginBase.py:200-250]()

The evaluation context includes:
- Platform booleans: `win32`, `linux`, `macos`, `android`
- Mode booleans: `standalone`, `onefile`, `module_mode`
- Python version checks: `python39_or_higher`, `before_python312`
- Package query functions: `version()`, `has_module()`, `is_conda_package()`
- Control tags from plugins: `use_pytest`, `use_setuptools`, etc.

**Sources:** [nuitka/plugins/PluginBase.py:149-250]()

## Standard Plugins

Nuitka includes several always-enabled core plugins and optional package-support plugins:

**Standard Plugin Architecture**

```mermaid
graph TD
    Core["Core Plugins (Always Enabled)"] --> ImplicitImp["implicit-imports<br/>NuitkaPluginImplicitImports"]
    Core --> AntiBloat["anti-bloat<br/>NuitkaPluginAntiBloat"]
    Core --> DataFiles["data-files<br/>NuitkaPluginDataFileCollector"]
    Core --> DllFiles["dll-files<br/>NuitkaPluginDllFiles"]
    Core --> OptionsNanny["options-nanny<br/>NuitkaPluginOptionsNanny"]
    Core --> Multiproc["multiprocessing<br/>NuitkaPluginMultiprocessingWorkarounds"]
    
    Optional["Optional Package Plugins"] --> Qt["Qt Bindings<br/>pyside2, pyside6, pyqt5, pyqt6"]
    Optional --> TkInter["tk-inter<br/>NuitkaPluginTkinter"]
    Optional --> Gevent["gevent<br/>NuitkaPluginGevent"]
    Optional --> Eventlet["eventlet<br/>NuitkaPluginEventlet"]
    
    Deprecated["Deprecated Plugins"] --> Numpy["numpy<br/>(YAML-driven now)"]
    Deprecated --> Tensorflow["tensorflow<br/>(YAML-driven now)"]
    Deprecated --> Torch["torch<br/>(YAML-driven now)"]
    
    ImplicitImp --> YamlBase["YamlPluginBase"]
    AntiBloat --> YamlBase
    DataFiles --> YamlBase
    DllFiles --> YamlBase
    OptionsNanny --> YamlBase
    
    Qt --> PluginBase["NuitkaPluginBase"]
    TkInter --> PluginBase
    Multiproc --> PluginBase
    Gevent --> PluginBase
    Eventlet --> PluginBase
```

**Sources:** [nuitka/plugins/standard/]()

### Core YAML-Driven Plugins

**ImplicitImports Plugin**

Handles implicit dependencies declared in YAML `implicit-imports` sections. Resolves module patterns, evaluates dynamic expressions, and creates pre/post-load trigger modules.

Key features:
- Pattern resolution: `numpy.*` → all numpy submodules
- Dynamic imports: `["cv2.%s" % m for m in submodules]`
- Lazy loader detection: `lazy_loader.attach()`, `pydantic.__getattr__`
- Relative imports: `.submodule` resolved relative to package

**Sources:** [nuitka/plugins/standard/ImplicitImports.py:1-800]()

**AntiBloat Plugin**

Removes bloat by modifying source code to eliminate unwanted imports. Processes YAML `anti-bloat` sections with powerful code manipulation capabilities.

Capabilities:
- Plain text replacements: `'import pytest': ''`
- Regex replacements: Pattern-based code removal
- Function/class disabling: Make functions/classes un-callable/un-usable
- Auto-follow control: Prevent automatic recursion into modules
- Mode overrides: Allow specific packages when globally blocked

Configuration example:
```yaml
- module-name: 'matplotlib'
  anti-bloat:
    - description: 'remove pytest reference'
      no-auto-follow:
        'pytest': 'ignore'
      when: 'not use_pytest'
```

**Sources:** [nuitka/plugins/standard/AntiBloatPlugin.py:1-1100]()

Control tag system:
```python
# When user specifies --noinclude-pytest-mode=error
self.handled_modules["pytest"] = "error", "pytest"
# Sets control tag for YAML conditions
self.control_tags["use_pytest"] = False
```

**Sources:** [nuitka/plugins/standard/AntiBloatPlugin.py:43-260]()

**DllFiles Plugin**

Includes native libraries specified in YAML `dlls` sections using three methods:

| Method | YAML Key | Use Case |
|--------|----------|----------|
| By source paths | `from_sources` | Explicit DLL paths |
| By filename patterns | `from_filenames` | Match DLLs by prefix/suffix |
| By code execution | `by_code` | Dynamic DLL discovery |

Example configurations:
```yaml
# Pattern matching
- module-name: 'torch'
  dlls:
    - from_filenames:
        prefixes: ['libtorch_', 'torch_']
        relative_path: 'lib'

# Dynamic code execution  
- module-name: 'ansicon'
  dlls:
    - by_code:
        setup_code: 'import ansicon'
        filename_code: 'ansicon._get_dll_path()'
      when: 'win32'
```

**Sources:** [nuitka/plugins/standard/DllFilesPlugin.py:1-400](), [nuitka/plugins/standard/standard.nuitka-package.config.yml:129-135]()

### Package-Specific Plugins

**Qt Bindings Plugins**

The Qt plugin family (`pyside2`, `pyside6`, `pyqt5`, `pyqt6`) shares common base class `NuitkaPluginQtBindingsPluginBase` with platform-specific handling:

```mermaid
graph TD
    QtBase["NuitkaPluginQtBindingsPluginBase"] --> PySide2["PySide2Plugin"]
    QtBase --> PySide6["PySide6Plugin"]
    QtBase --> PyQt5["PyQt5Plugin"]
    QtBase --> PyQt6["PyQt6Plugin"]
    
    QtBase --> QueryInfo["_getQtInformation()<br/>Runtime query for paths"]
    QtBase --> PluginSel["Qt Plugin Selection<br/>imageformats, platforms, etc."]
    QtBase --> WebEngine["QtWebEngine Support<br/>Resources, translations"]
    QtBase --> QmlSupport["QML Directory Handling"]
    
    QueryInfo --> LibPaths["library_paths<br/>plugin directories"]
    QueryInfo --> TransPath["translations_path"]
    QueryInfo --> DataPath["data_path"]
    
    PluginSel --> Sensible["Sensible defaults:<br/>imageformats, iconengines,<br/>platforms, styles"]
    PluginSel --> UserChoice["User --include-qt-plugins"]
```

**Sources:** [nuitka/plugins/standard/PySidePyQtPlugin.py:36-500]()

Qt plugin selection logic:
```python
# Get sensible default plugins
self.qt_plugins = OrderedSet([
    'imageformats', 'iconengines', 'platforms',
    'platformthemes', 'styles', 'tls'
])

# Add user-requested plugins
self.qt_plugins.update(self.include_qt_plugins)

# Remove excluded plugins
for exclude in self.noinclude_qt_plugins:
    self.qt_plugins.discard(exclude)
```

**Sources:** [nuitka/plugins/standard/PySidePyQtPlugin.py:76-116]()

**TkInter Plugin**

Handles Tcl/Tk library inclusion for `tkinter` support. Detects Tcl/Tk installation paths across platforms and injects environment variables before import:

```python
def createPreModuleLoadCode(self, module):
    if _isTkInterModule(module):
        code = r"""
import os
os.environ["TCL_LIBRARY"] = os.path.join(__nuitka_binary_dir, "tcl")
os.environ["TK_LIBRARY"] = os.path.join(__nuitka_binary_dir, "tk")
"""
        return code, "Set TCL environment for tkinter"
```

Platform-specific path detection:
- Windows: `sys.prefix/tcl/tcl8.6`
- Linux: `/usr/share/tcl8.6`, `/usr/lib/tcl8.6`
- macOS: Framework paths or Homebrew paths

**Sources:** [nuitka/plugins/standard/TkinterPlugin.py:100-260]()

**Multiprocessing Plugin**

Always enabled to fix multiprocessing in compiled code. Key workarounds:

1. **sys.executable patching**: Points to compiled binary instead of python.exe
2. **ForkingPickler registration**: Handles compiled methods
3. **__parents_main__ module**: Fake main module for spawn context

```python
# Injected before multiprocessing import
code = """
import sys, os
sys.executable = __nuitka_binary_exe  # or argv[0] in accelerated mode
sys._base_executable = sys.executable
"""
```

Fake module for spawn support:
```python
# __parents_main__ contains program source + freeze_support wrapper
source_code = read_main_module() + """
def __nuitka_freeze_support():
    import multiprocessing.spawn
    multiprocessing.spawn._fixup_main_from_path = lambda mod_name : None
    multiprocessing.spawn.spawn_main(*args, **kwds)
__nuitka_freeze_support()
"""
```

**Sources:** [nuitka/plugins/standard/MultiprocessingPlugin.py:26-164]()

## Custom Plugin Development

User plugins extend `NuitkaPluginBase` and are activated via `--user-plugin=/path/to/plugin.py`. The plugin file must define at least one `NuitkaPluginBase` subclass.

**Minimal Plugin Template**

```python
from nuitka.plugins.PluginBase import NuitkaPluginBase

class MyCustomPlugin(NuitkaPluginBase):
    plugin_name = "my-custom-plugin"  # Must be unique
    plugin_desc = "Custom plugin description"
    
    def getImplicitImports(self, module):
        """Add implicit imports for specific modules."""
        full_name = module.getFullName()
        
        if full_name == "mypackage":
            yield "mypackage.hidden_dependency"
    
    def onModuleSourceCode(self, module_name, source_filename, source_code):
        """Modify source code before compilation."""
        if module_name.asString() == "mypackage.module":
            # Replace problematic code
            source_code = source_code.replace(
                "import debug_tool",
                "# import debug_tool"
            )
        return source_code
    
    def considerDataFiles(self, module):
        """Include data files for module."""
        if module.getFullName() == "mypackage":
            yield self.makeIncludedDataFile(
                source_path="/path/to/config.json",
                dest_path="mypackage/config.json",
                reason="Required config file"
            )
```

**Sources:** [nuitka/plugins/PluginBase.py:445-470]()

### Common Plugin Patterns

**Pattern 1: Package Detection and Warning**

Create a detector to warn when plugin should be enabled:

```python
class MyPluginDetector(NuitkaPluginBase):
    detector_for = MyPlugin  # Point to actual plugin class
    
    def onModuleDiscovered(self, module):
        if module.getFullName() == "mypackage":
            self.warnUnusedPlugin("MyPackage usage detected")
```

**Sources:** [nuitka/plugins/Plugins.py:352-395]()

**Pattern 2: Runtime Information Queries**

Execute code at compile time to extract runtime info:

```python
def _getPackageInfo(self):
    info = self.queryRuntimeInformationMultiple(
        info_name="mypackage_info",
        setup_codes="import mypackage",
        values=(
            ("version", "mypackage.__version__"),
            ("data_dir", "mypackage.get_data_dir()"),
        )
    )
    return info.version, info.data_dir
```

**Sources:** [nuitka/plugins/PluginBase.py:1200-1350]()

**Pattern 3: Conditional Compilation Override**

Control how specific modules are compiled:

```python
def decideCompilation(self, module_name):
    # Keep certain modules as bytecode for monkey patching
    if module_name.hasNamespace("mypackage.patchable"):
        return "bytecode"
    # Force compilation of others
    elif module_name == "mypackage.core":
        return "compiled"
    # None means use default decision
    return None
```

**Sources:** [nuitka/plugins/standard/EventletPlugin.py:39-42]()

**Pattern 4: Pre/Post Load Code Injection**

```python
def createPreModuleLoadCode(self, module):
    if module.getFullName() == "mypackage":
        code = """
import os
os.environ['MYPACKAGE_MODE'] = 'compiled'
"""
        return code, "Set package environment"

def createPostModuleLoadCode(self, module):
    if module.getFullName() == "mypackage":
        code = """
import mypackage
mypackage.enable_compiled_mode()
"""
        return code, "Configure package for compiled execution"
```

**Sources:** [nuitka/plugins/PluginBase.py:611-679]()

### Plugin Utilities

**Module Location and Inspection**

```python
# Locate module file
module_filename = self.locateModule(ModuleName("package.module"))

# Check if module exists
if self.hasModule("optional_dependency"):
    yield "optional_dependency"

# Get package version
version_tuple = self.getPackageVersion("numpy")  # (1, 24, 3)

# Iterate package contents
for submodule in self.iterateModuleNames("package"):
    yield submodule
```

**Sources:** [nuitka/plugins/PluginBase.py:363-405]()

**Data File Inclusion**

```python
# Include single file
yield self.makeIncludedDataFile(
    source_path="/path/to/file.dat",
    dest_path="package/file.dat",
    reason="Package data"
)

# Include directory
yield self.makeIncludedDataDirectory(
    source_path="/path/to/data/",
    dest_path="package/data/",
    reason="Package resources",
    ignore_dirs=("tests", "__pycache__"),
    ignore_filenames=("*.pyc",)
)

# Include package metadata
yield self.makeIncludedPackageDataFiles(
    package_name="mypackage",
    dest_path="mypackage-metadata",
    reason="Package metadata for importlib.metadata"
)
```

**Sources:** [nuitka/plugins/PluginBase.py:1440-1680]()

**DLL/Executable Inclusion**

```python
# Include DLL
yield self.makeDllEntryPoint(
    source_path="/path/to/library.so",
    dest_path="package/library.so",
    module_name=full_name,
    reason="Native library dependency"
)

# Include executable
yield self.makeExeEntryPoint(
    source_path="/path/to/helper.exe",
    dest_path="package/helper.exe",
    module_name=full_name,
    reason="Helper executable"
)
```

**Sources:** [nuitka/plugins/PluginBase.py:1680-1750]()

## Plugin Coordination and Data Sharing

Plugins coordinate through several mechanisms:

**Control Tags System**

```mermaid
graph LR
    PluginInit["Plugin Initialization"] --> SetTags["getEvaluationConditionControlTags()"]
    SetTags --> GlobalTags["control_tags dict"]
    
    GlobalTags --> YamlEval["YAML Condition Evaluation"]
    GlobalTags --> OtherPlugins["Other Plugin Decisions"]
    
    Example1["AntiBloat: use_pytest = False"] --> GlobalTags
    Example2["Qt Plugin: use_pyside6 = True"] --> GlobalTags
    Example3["Custom: use_myfeature = True"] --> GlobalTags
```

**Sources:** [nuitka/plugins/PluginBase.py:122-159](), [nuitka/plugins/Plugins.py:145-158]()

Example: Qt plugin disables other GUI toolkit tags:
```python
if is_gui_toolkit_plugin:
    for binding_name in getGUIBindingNames():
        is_matching = binding_name.lower() == plugin_class.binding_name.lower()
        tag_name = "use_%s" % binding_name.lower()
        
        # Set True only for matching binding
        if is_matching:
            control_tags[tag_name] = True
        elif tag_name not in control_tags:
            control_tags[tag_name] = False
```

**Sources:** [nuitka/plugins/Plugins.py:144-156]()

**Module Registry Integration**

Plugins interact with the central module registry to track dependencies:

```python
# From Plugins.py considerImplicitImports
def _reportImplicitImports(plugin, module, implicit_imports):
    for full_name, module_filename in implicit_imports:
        imported_module = recurseTo(
            module_name=full_name,
            module_filename=module_filename,
            source_ref=module.getSourceReference(),
            reason="implicit import"
        )
        
        addUsedModule(
            module=imported_module,
            using_module=module,
            usage_tag="plugin:" + plugin.plugin_name,
            reason=decision_reason,
            source_ref=module.source_ref
        )
```

**Sources:** [nuitka/plugins/Plugins.py:500-545]()

**Trigger Module Management**

Pre-load and post-load code creates special modules tracked in global dictionaries:

```python
# From Plugins.py
pre_modules = {}  # module_name -> trigger_module
pre_modules_reasons = {}  # module_name -> [reasons]
post_modules = {}
post_modules_reasons = {}
fake_modules = {}  # module_name -> [(fake_module, plugin, reason)]
```

When a module with triggers is used, the trigger modules are automatically added as dependencies:

```python
# From Plugins.py considerImplicitImports
if full_name in pre_modules:
    addUsedModule(
        pre_modules[full_name],
        using_module=module,
        usage_tag="plugins",
        reason=" ".join(pre_modules_reasons[full_name])
    )
```

**Sources:** [nuitka/plugins/Plugins.py:77-83](), [nuitka/plugins/Plugins.py:598-627]()

---

**Primary Sources:**
- [nuitka/plugins/PluginBase.py:1-1800]()
- [nuitka/plugins/Plugins.py:1-1600]()
- [nuitka/plugins/YamlPluginBase.py:1-500]()
- [nuitka/plugins/standard/standard.nuitka-package.config.yml:1-300000]()
- [nuitka/plugins/standard/ImplicitImports.py:1-800]()
- [nuitka/plugins/standard/AntiBloatPlugin.py:1-1100]()
- [nuitka/plugins/standard/DllFilesPlugin.py:1-400]()
- [nuitka/plugins/standard/PySidePyQtPlugin.py:1-800]()
- [nuitka/plugins/standard/TkinterPlugin.py:1-370]()
- [nuitka/plugins/standard/MultiprocessingPlugin.py:1-200]()
- [misc/nuitka-package-config-schema.json:1-450]()

---

# Page: Standard Plugins

# Standard Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [misc/nuitka-package-config-schema.json](misc/nuitka-package-config-schema.json)
- [nuitka/plugins/PluginBase.py](nuitka/plugins/PluginBase.py)
- [nuitka/plugins/Plugins.py](nuitka/plugins/Plugins.py)
- [nuitka/plugins/standard/AntiBloatPlugin.py](nuitka/plugins/standard/AntiBloatPlugin.py)
- [nuitka/plugins/standard/DllFilesPlugin.py](nuitka/plugins/standard/DllFilesPlugin.py)
- [nuitka/plugins/standard/EventletPlugin.py](nuitka/plugins/standard/EventletPlugin.py)
- [nuitka/plugins/standard/GeventPlugin.py](nuitka/plugins/standard/GeventPlugin.py)
- [nuitka/plugins/standard/ImplicitImports.py](nuitka/plugins/standard/ImplicitImports.py)
- [nuitka/plugins/standard/MultiprocessingPlugin.py](nuitka/plugins/standard/MultiprocessingPlugin.py)
- [nuitka/plugins/standard/NumpyPlugin.py](nuitka/plugins/standard/NumpyPlugin.py)
- [nuitka/plugins/standard/OptionsNannyPlugin.py](nuitka/plugins/standard/OptionsNannyPlugin.py)
- [nuitka/plugins/standard/PySidePyQtPlugin.py](nuitka/plugins/standard/PySidePyQtPlugin.py)
- [nuitka/plugins/standard/TensorflowPlugin.py](nuitka/plugins/standard/TensorflowPlugin.py)
- [nuitka/plugins/standard/TkinterPlugin.py](nuitka/plugins/standard/TkinterPlugin.py)
- [nuitka/plugins/standard/TorchPlugin.py](nuitka/plugins/standard/TorchPlugin.py)
- [nuitka/plugins/standard/standard.nuitka-package.config.yml](nuitka/plugins/standard/standard.nuitka-package.config.yml)
- [tests/standalone/TkInterUsing.py](tests/standalone/TkInterUsing.py)

</details>



This document covers Nuitka's standard plugin system, which provides built-in support for third-party packages and frameworks through a YAML-driven configuration approach. Standard plugins handle package-specific requirements like implicit imports, DLL dependencies, data files, and code transformations automatically during compilation.

For information about creating custom user plugins, see [Creating Custom Plugins](#3.2). For details about the broader plugin architecture, see [Plugin Architecture](#3).

## Plugin Architecture Overview

Nuitka's standard plugins are built on a hierarchical class system with YAML configuration driving most functionality:

```mermaid
graph TD
    NuitkaPluginBase["NuitkaPluginBase<br/>(PluginBase.py)"]
    YamlPluginBase["NuitkaYamlPluginBase<br/>(YamlPluginBase.py)"]
    
    ImplicitImports["NuitkaPluginImplicitImports<br/>(ImplicitImports.py)"]
    AntiBloat["NuitkaPluginAntiBloat<br/>(AntiBloatPlugin.py)"] 
    DllFiles["NuitkaPluginDllFiles<br/>(DllFilesPlugin.py)"]
    DataFiles["NuitkaPluginDataFiles<br/>(DataFilesPlugin.py)"]
    OptionsNanny["NuitkaPluginOptionsNanny<br/>(OptionsNannyPlugin.py)"]
    
    Multiprocessing["NuitkaPluginMultiprocessingWorkarounds<br/>(MultiprocessingPlugin.py)"]
    Tkinter["NuitkaPluginTkinter<br/>(TkinterPlugin.py)"]
    QtBase["NuitkaPluginQtBindingsPluginBase<br/>(PySidePyQtPlugin.py)"]
    
    YamlConfig["standard.nuitka-package.config.yml<br/>(15,000+ entries)"]
    
    NuitkaPluginBase --> YamlPluginBase
    NuitkaPluginBase --> Multiprocessing
    NuitkaPluginBase --> Tkinter
    NuitkaPluginBase --> QtBase
    
    YamlPluginBase --> ImplicitImports
    YamlPluginBase --> AntiBloat  
    YamlPluginBase --> DllFiles
    YamlPluginBase --> DataFiles
    YamlPluginBase --> OptionsNanny
    
    YamlConfig -.-> ImplicitImports
    YamlConfig -.-> AntiBloat
    YamlConfig -.-> DllFiles
    YamlConfig -.-> DataFiles
    YamlConfig -.-> OptionsNanny
```

**Sources:** [nuitka/plugins/PluginBase.py:435-500](), [nuitka/plugins/YamlPluginBase.py](), [nuitka/plugins/standard/]()

The plugin manager coordinates all active plugins and provides centralized access:

```mermaid
graph LR
    PluginManager["active_plugins<br/>(Plugins.py)"]
    
    CorePlugins["Core Plugins<br/>(Always Enabled)"]
    UserPlugins["User Plugins<br/>(--enable-plugin)"]
    Detectors["Plugin Detectors<br/>(Detection Only)"]
    
    PluginManager --> CorePlugins
    PluginManager --> UserPlugins
    PluginManager --> Detectors
    
    CorePlugins --> ImplicitImportsPlugin["implicit-imports"]
    CorePlugins --> AntiBloatPlugin["anti-bloat"] 
    CorePlugins --> DllFilesPlugin["dll-files"]
    CorePlugins --> DataFilesPlugin["data-files"]
    CorePlugins --> MultiprocessingPlugin["multiprocessing"]
```

**Sources:** [nuitka/plugins/Plugins.py:53-57](), [nuitka/plugins/Plugins.py:143-151]()

## Core Standard Plugins

### ImplicitImports Plugin

The `ImplicitImports` plugin automatically discovers and includes hidden dependencies that cannot be detected through static analysis:

```mermaid
graph TD
    ImplicitImports["NuitkaPluginImplicitImports"]
    
    YamlConfig["YAML Config<br/>implicit-imports section"]
    HardcodedRules["Hardcoded Rules<br/>(Crypto, pynput, etc.)"]
    LazyLoaders["Lazy Loader Support<br/>(scipy, pydantic, etc.)"]
    
    ModulePatterns["Module Pattern Resolution<br/>_resolveModulePattern()"]
    
    ImplicitImports --> YamlConfig
    ImplicitImports --> HardcodedRules  
    ImplicitImports --> LazyLoaders
    ImplicitImports --> ModulePatterns
    
    YamlConfig --> ConfigEntries["Per-module 'depends' lists"]
    HardcodedRules --> CryptoRules["Crypto.* mappings"]
    LazyLoaders --> ScipySupport["scipy.submodules"]
```

Key functionality includes:
- **YAML-driven dependencies**: Module entries specify `depends` lists for implicit imports
- **Pattern resolution**: Supports wildcards like `package.*` for dynamic discovery
- **Lazy loader detection**: Automatically handles `lazy_loader`, `scipy`, `pydantic` lazy loading
- **Hardcoded fallbacks**: Built-in rules for complex packages like Crypto libraries

**Sources:** [nuitka/plugins/standard/ImplicitImports.py:23-318](), [nuitka/plugins/standard/standard.nuitka-package.config.yml:7-11]()

### AntiBloat Plugin

The `AntiBloat` plugin removes unnecessary code and dependencies to reduce binary size and compile time:

| Mode | Behavior | Use Case |
|------|----------|-----------|
| `error` | Fatal error on import | Block unwanted packages completely |  
| `warning` | Warning message only | Alert about potential bloat |
| `nofollow` | Prevent automatic following | Selective inclusion control |
| `allow` | Normal inclusion | Explicitly permit packages |
| `bytecode` | Include as bytecode only | Reduce compile time |

The plugin handles several categories of bloat:
- **Development tools**: `pytest`, `setuptools`, `Cython`
- **Documentation**: `pydoc`, `docutils` 
- **Interactive environments**: `IPython`, `jupyter`
- **Heavy frameworks**: `dask`, `numba`

**Sources:** [nuitka/plugins/standard/AntiBloatPlugin.py:27-256](), [nuitka/plugins/standard/standard.nuitka-package.config.yml:12-22]()

### DllFiles Plugin

The `DllFiles` plugin manages shared library inclusion for standalone mode:

```mermaid
graph TD
    DllConfig["DLL Configuration"]
    
    FromSources["from_sources<br/>Explicit paths"]
    FromFilenames["from_filenames<br/>Pattern matching"]
    ByCode["by_code<br/>Runtime detection"]
    
    DllConfig --> FromSources
    DllConfig --> FromFilenames  
    DllConfig --> ByCode
    
    FromSources --> SourcePaths["source_paths + dest_names"]
    FromFilenames --> Patterns["prefixes + suffixes + relative_path"]
    ByCode --> RuntimeQuery["setup_code + filename_code"]
```

**Sources:** [nuitka/plugins/standard/DllFilesPlugin.py:31-275](), [nuitka/plugins/standard/standard.nuitka-package.config.yml:45-49]()

## YAML Configuration System

The standard plugins are primarily driven by a comprehensive YAML configuration file containing over 15,000 entries:

```mermaid
graph LR
    YamlFile["standard.nuitka-package.config.yml<br/>15,000+ module entries"]
    
    Sections["Configuration Sections"]
    
    ImplicitImportsSection["implicit-imports<br/>depends: [modules]"]
    AntiBloatSection["anti-bloat<br/>replacements, removals"]  
    DataFilesSection["data-files<br/>dirs, patterns"]
    DllsSection["dlls<br/>from_filenames, by_code"]
    OptionsSection["options<br/>checks, support_info"]
    
    YamlFile --> Sections
    Sections --> ImplicitImportsSection
    Sections --> AntiBloatSection
    Sections --> DataFilesSection  
    Sections --> DllsSection
    Sections --> OptionsSection
```

Example YAML configuration structure:
```yaml
- module-name: 'numpy'
  implicit-imports:
    - depends:
        - 'numpy.core'
        - 'numpy.linalg'
  data-files:
    - patterns:
        - '*.dll'
  anti-bloat:
    - description: 'remove testing framework'
      no-auto-follow:
        'numpy.testing': 'ignore'
```

**Sources:** [nuitka/plugins/standard/standard.nuitka-package.config.yml:1-50](), [misc/nuitka-package-config-schema.json:1-100]()

## Plugin Categories and Examples

### GUI Framework Plugins

Specialized plugins handle major GUI toolkits:

| Plugin | Binding | Key Features |
|--------|---------|--------------|
| `tk-inter` | tkinter/Tkinter | TCL/TK library inclusion, environment setup |
| `pyside2` | PySide2 | Qt plugin system, QML support, WebEngine |
| `pyside6` | PySide6 | Modern Qt bindings, macOS frameworks |
| `pyqt5` | PyQt5 | Legacy Qt support, resource management |
| `pyqt6` | PyQt6 | Contemporary PyQt, plugin selection |

**Sources:** [nuitka/plugins/standard/TkinterPlugin.py:35-90](), [nuitka/plugins/standard/PySidePyQtPlugin.py:36-80]()

### Package Support Plugins

Core functionality plugins that are always enabled:

- **`multiprocessing`**: Fixes process spawning and pickling in standalone mode
- **`gevent`**: Disables problematic greenlet tree tracking  
- **`eventlet`**: Handles DNS module dependencies and hub imports

**Sources:** [nuitka/plugins/standard/MultiprocessingPlugin.py:26-50](), [nuitka/plugins/standard/GeventPlugin.py:11-35](), [nuitka/plugins/standard/EventletPlugin.py:10-42]()

## Entry Point Management

Standard plugins use the entry point system to include binaries and shared libraries:

```mermaid
graph TD
    EntryPoints["IncludedEntryPoint System"]
    
    Types["Entry Point Types"]
    
    ExtensionModule["Extension Module<br/>makeExtensionModuleEntryPoint()"]
    DllEntry["DLL Entry<br/>makeDllEntryPoint()"] 
    ExeEntry["Executable Entry<br/>makeExeEntryPoint()"]
    MainBinary["Main Executable<br/>makeMainExecutableEntryPoint()"]
    
    EntryPoints --> Types
    Types --> ExtensionModule
    Types --> DllEntry
    Types --> ExeEntry  
    Types --> MainBinary
    
    Validation["Entry Point Validation"]
    
    FileExists["File existence checks"]
    PathNormalization["Path normalization"] 
    ConflictDetection["Duplicate detection"]
    
    EntryPoints --> Validation
    Validation --> FileExists
    Validation --> PathNormalization
    Validation --> ConflictDetection
```

Entry points are created by plugins and validated before inclusion:
- **Source validation**: Files must exist and be accessible
- **Path normalization**: All paths converted to normalized form  
- **Conflict resolution**: Duplicate destinations handled with warnings
- **Platform filtering**: OS and architecture conditions applied

**Sources:** [nuitka/freezer/IncludedEntryPoints.py:30-175](), [nuitka/freezer/IncludedEntryPoints.py:221-280]()

## Plugin Evaluation Context

Standard plugins operate within a rich evaluation context for conditional behavior:

| Context Variable | Purpose | Example Usage |
|-----------------|---------|---------------|
| `standalone` | Standalone mode detection | `when: 'standalone'` |
| `win32`, `macos`, `linux` | Platform detection | `when: 'win32 and arch_x86'` |
| `version()` | Package version checking | `when: 'version("numpy") >= (1,20)'` |
| `python310_or_higher` | Python version checks | `when: 'python39_or_higher'` |
| `use_pytest` | Feature availability | `when: 'not use_pytest'` |

This context system enables sophisticated conditional plugin behavior based on the compilation environment.

**Sources:** [nuitka/plugins/PluginBase.py:134-244](), [nuitka/plugins/YamlPluginBase.py:evaluation_context]()

---

# Page: Creating Custom Plugins

# Creating Custom Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [misc/nuitka-package-config-schema.json](misc/nuitka-package-config-schema.json)
- [nuitka/plugins/PluginBase.py](nuitka/plugins/PluginBase.py)
- [nuitka/plugins/Plugins.py](nuitka/plugins/Plugins.py)
- [nuitka/plugins/standard/AntiBloatPlugin.py](nuitka/plugins/standard/AntiBloatPlugin.py)
- [nuitka/plugins/standard/DllFilesPlugin.py](nuitka/plugins/standard/DllFilesPlugin.py)
- [nuitka/plugins/standard/EventletPlugin.py](nuitka/plugins/standard/EventletPlugin.py)
- [nuitka/plugins/standard/GeventPlugin.py](nuitka/plugins/standard/GeventPlugin.py)
- [nuitka/plugins/standard/ImplicitImports.py](nuitka/plugins/standard/ImplicitImports.py)
- [nuitka/plugins/standard/MultiprocessingPlugin.py](nuitka/plugins/standard/MultiprocessingPlugin.py)
- [nuitka/plugins/standard/NumpyPlugin.py](nuitka/plugins/standard/NumpyPlugin.py)
- [nuitka/plugins/standard/OptionsNannyPlugin.py](nuitka/plugins/standard/OptionsNannyPlugin.py)
- [nuitka/plugins/standard/PySidePyQtPlugin.py](nuitka/plugins/standard/PySidePyQtPlugin.py)
- [nuitka/plugins/standard/TensorflowPlugin.py](nuitka/plugins/standard/TensorflowPlugin.py)
- [nuitka/plugins/standard/TkinterPlugin.py](nuitka/plugins/standard/TkinterPlugin.py)
- [nuitka/plugins/standard/TorchPlugin.py](nuitka/plugins/standard/TorchPlugin.py)
- [nuitka/plugins/standard/standard.nuitka-package.config.yml](nuitka/plugins/standard/standard.nuitka-package.config.yml)
- [tests/standalone/TkInterUsing.py](tests/standalone/TkInterUsing.py)

</details>



This document covers how to create custom Nuitka plugins to extend compilation behavior for specific packages or use cases. It explains the plugin architecture, base classes, lifecycle hooks, and provides practical examples for developing both Python-based and YAML-configured plugins.

For information about using existing standard plugins, see [Standard Plugins](#3.1). For the overall plugin architecture, see [Plugin Architecture](#3).

## Plugin Architecture Overview

Nuitka's plugin system provides a flexible framework for customizing compilation behavior. Plugins can modify source code, add implicit imports, include data files and DLLs, and control various aspects of the compilation process.

### Core Plugin Components

```mermaid
graph TB
    subgraph "Plugin Development"
        CustomPlugin["Custom Plugin Class"]
        PluginBase["NuitkaPluginBase"]
        YamlBase["NuitkaYamlPluginBase"]
    end
    
    subgraph "Plugin Discovery"
        PluginManager["Plugin Manager<br/>_addPluginClass()"]
        LoaderSystem["Plugin Loader<br/>loadStandardPluginClasses()"]
    end
    
    subgraph "Registration & Activation"
        ActivePlugins["active_plugins dict"]
        PluginOptions["plugin_options dict"]
        ControlTags["control_tags dict"]
    end
    
    subgraph "Execution Hooks"
        ImplicitImports["getImplicitImports()"]
        SourceCode["onModuleSourceCode()"]
        PreLoad["createPreModuleLoadCode()"]
        PostLoad["createPostModuleLoadCode()"]
        DataFiles["considerDataFiles()"]
        ExtraDlls["considerExtraDlls()"]
    end
    
    CustomPlugin --> PluginBase
    CustomPlugin --> YamlBase
    
    LoaderSystem --> PluginManager
    PluginManager --> ActivePlugins
    ActivePlugins --> PluginOptions
    PluginOptions --> ControlTags
    
    ActivePlugins --> ImplicitImports
    ActivePlugins --> SourceCode
    ActivePlugins --> PreLoad
    ActivePlugins --> PostLoad
    ActivePlugins --> DataFiles
    ActivePlugins --> ExtraDlls
```

Sources: [nuitka/plugins/PluginBase.py:435-459](), [nuitka/plugins/Plugins.py:52-57](), [nuitka/plugins/Plugins.py:274-287]()

## Plugin Base Classes

### NuitkaPluginBase

The `NuitkaPluginBase` class is the foundation for all Nuitka plugins. It provides the interface and default implementations for plugin hooks.

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `getImplicitImports()` | Specify additional modules to import | Iterator of module names |
| `onModuleSourceCode()` | Modify source code before compilation | Modified source code string |
| `createPreModuleLoadCode()` | Code to execute before module import | Tuple of (code, description) |
| `createPostModuleLoadCode()` | Code to execute after module import | Tuple of (code, description) |
| `considerDataFiles()` | Include data files in distribution | Iterator of `IncludedDataFile` objects |
| `considerExtraDlls()` | Include DLLs in distribution | Iterator of `IncludedEntryPoint` objects |

Essential plugin attributes:
- `plugin_name`: Unique identifier for the plugin
- `plugin_desc`: Human-readable description
- `plugin_category`: Categories like "package-support" or "core"

Sources: [nuitka/plugins/PluginBase.py:435-500](), [nuitka/plugins/PluginBase.py:532-777]()

### NuitkaYamlPluginBase

The `NuitkaYamlPluginBase` extends `NuitkaPluginBase` to work with YAML configuration files. This is used by core plugins like `ImplicitImports` and `AntiBloat`.

Key capabilities:
- `evaluateCondition()`: Evaluate conditional expressions from YAML
- `evaluateExpression()`: Execute Python expressions in controlled context
- `config.get()`: Access YAML configuration sections

Sources: [nuitka/plugins/YamlPluginBase.py](), [nuitka/plugins/standard/ImplicitImports.py:23-31]()

## Plugin Lifecycle and Hook Methods

```mermaid
sequenceDiagram
    participant Core as "Nuitka Core"
    participant PM as "Plugin Manager"
    participant Plugin as "Custom Plugin"
    participant Module as "Module"
    
    Core->>PM: loadPlugins()
    PM->>Plugin: __init__()
    PM->>Plugin: isRelevant()
    
    Core->>PM: onCompilationStartChecks()
    PM->>Plugin: onCompilationStartChecks()
    
    Core->>PM: considerImplicitImports()
    PM->>Plugin: getImplicitImports(module)
    Plugin-->>PM: module names
    
    Core->>PM: onModuleSourceCode()
    PM->>Plugin: onModuleSourceCode(module_name, source_code)
    Plugin-->>PM: modified source_code
    
    Core->>PM: onModuleDiscovered()
    PM->>Plugin: createPreModuleLoadCode(module)
    Plugin-->>PM: (code, description)
    PM->>Plugin: createPostModuleLoadCode(module)
    Plugin-->>PM: (code, description)
    
    Core->>PM: considerDataFiles()
    PM->>Plugin: considerDataFiles(module)
    Plugin-->>PM: IncludedDataFile objects
    
    Core->>PM: considerExtraDlls()
    PM->>Plugin: considerExtraDlls(module)
    Plugin-->>PM: IncludedEntryPoint objects
```

Sources: [nuitka/plugins/Plugins.py:554-600](), [nuitka/plugins/PluginBase.py:671-686]()

## Basic Python Plugin Example

Here's a minimal plugin that adds implicit imports for a hypothetical package:

```python
from nuitka.plugins.PluginBase import NuitkaPluginBase

class NuitkaPluginMyPackage(NuitkaPluginBase):
    plugin_name = "my-package"
    plugin_desc = "Support for MyPackage library"
    plugin_category = "package-support"
    
    def getImplicitImports(self, module):
        """Add implicit imports for MyPackage modules."""
        full_name = module.getFullName()
        
        if full_name == "mypackage":
            # Main package needs these submodules
            yield "mypackage.core"
            yield "mypackage.utils"
        elif full_name == "mypackage.core":
            # Core module needs these dependencies
            yield "mypackage.backends.default"
    
    def onModuleSourceCode(self, module_name, source_filename, source_code):
        """Modify source code if needed."""
        if module_name == "mypackage.config":
            # Replace debug mode detection
            source_code = source_code.replace(
                "DEBUG = os.getenv('DEBUG')",
                "DEBUG = False"
            )
        return source_code
    
    def createPreModuleLoadCode(self, module):
        """Set up environment before module loads."""
        if module.getFullName() == "mypackage":
            return (
                """
import os
os.environ['MYPACKAGE_STANDALONE'] = '1'
""",
                "Configure MyPackage for standalone mode"
            )
```

This example demonstrates:
- Plugin identification with `plugin_name`
- Adding implicit imports based on module names
- Source code modification
- Pre-import environment setup

Sources: [nuitka/plugins/standard/TkinterPlugin.py:35-89](), [nuitka/plugins/standard/MultiprocessingPlugin.py:52-71]()

## YAML-Based Configuration

For complex configuration-driven plugins, extend `NuitkaYamlPluginBase` and use the central YAML configuration file:

```python
from nuitka.plugins.YamlPluginBase import NuitkaYamlPluginBase

class NuitkaPluginMyYamlPlugin(NuitkaYamlPluginBase):
    plugin_name = "my-yaml-plugin"
    plugin_desc = "YAML-configured plugin example"
    plugin_category = "package-support"
    
    def getImplicitImports(self, module):
        full_name = module.getFullName()
        
        # Get configuration for this module from YAML
        for entry in self.config.get(full_name, section="implicit-imports"):
            if self.evaluateCondition(
                full_name=full_name, 
                condition=entry.get("when", "True")
            ):
                for dependency in entry.get("depends", ()):
                    yield dependency
```

The corresponding YAML configuration would be added to [nuitka/plugins/standard/standard.nuitka-package.config.yml]():

```yaml
- module-name: 'mypackage.core'
  implicit-imports:
    - depends:
        - 'mypackage.backends.sqlite'
        - 'mypackage.backends.memory'
      when: 'standalone'
```

Sources: [nuitka/plugins/YamlPluginBase.py](), [nuitka/plugins/standard/standard.nuitka-package.config.yml:7-53]()

## Plugin Registration and Discovery

### Automatic Discovery

Plugins placed in the `nuitka/plugins/standard/` directory are automatically discovered by the plugin loader:

```python
# Plugin discovery process
def _loadPluginClassesFromPackage(scan_package):
    for item in iter_modules(scan_path):
        plugin_module = module_loader.load_module(item.name)
        plugin_classes = set(
            obj for obj in plugin_module.__dict__.values()
            if isObjectAUserPluginBaseClass(obj)
        )
        for plugin_class in plugin_classes:
            _addPluginClass(plugin_class=plugin_class, detector=None)
```

### Manual Registration

For user plugins, specify the Python file path directly:

```bash
nuitka --user-plugin=/path/to/my_plugin.py main.py
```

Sources: [nuitka/plugins/Plugins.py:288-377](), [nuitka/plugins/Plugins.py:380-399]()

## Advanced Plugin Features

### Command Line Options

Plugins can add their own command-line options:

```python
@classmethod
def addPluginCommandLineOptions(cls, group):
    group.add_option(
        "--my-plugin-option",
        action="store",
        dest="my_option",
        default="default_value",
        help="Custom option for my plugin"
    )

def __init__(self, my_option):
    self.my_option = my_option
```

### Data Files and DLL Inclusion

```python
def considerDataFiles(self, module):
    if module.getFullName() == "mypackage":
        # Include configuration files
        yield self.makeIncludedDataFile(
            source_path="/path/to/config.json",
            dest_path="mypackage/config.json",
            reason="Package configuration"
        )

def considerExtraDlls(self, module):
    if module.getFullName() == "mypackage.native":
        # Include native library
        yield self.makeDllEntryPoint(
            source_path="/path/to/mylib.dll",
            dest_path="mypackage/mylib.dll",
            module_name=module.getFullName(),
            package_name=module.getFullName(),
            reason="Native library for MyPackage"
        )
```

Sources: [nuitka/plugins/PluginBase.py:792-890](), [nuitka/plugins/standard/TkinterPlugin.py:261-343]()

### Conditional Logic

Use evaluation context for platform and mode detection:

```python
def getImplicitImports(self, module):
    full_name = module.getFullName()
    
    if full_name == "mypackage.platform":
        if self.evaluateCondition("win32"):
            yield "mypackage.platform.windows"
        elif self.evaluateCondition("linux"):
            yield "mypackage.platform.linux"
        elif self.evaluateCondition("macos"):
            yield "mypackage.platform.darwin"
```

Available conditions include: `win32`, `linux`, `macos`, `standalone`, `onefile`, version checks, and more.

Sources: [nuitka/plugins/PluginBase.py:143-244](), [nuitka/plugins/standard/ImplicitImports.py:142-149]()

## Plugin Testing and Debugging

### Testing Plugin Functionality

Create test cases that exercise your plugin:

```python
# Test with your plugin enabled
# nuitka-project: --enable-plugin=my-package

import mypackage
print("MyPackage loaded successfully")
```

### Debug Output

Use plugin logging methods:

```python
def getImplicitImports(self, module):
    full_name = module.getFullName()
    
    self.info(f"Processing module: {full_name}")
    
    if self.some_condition():
        self.warning("Special condition detected")
        yield "additional.module"
```

Sources: [tests/standalone/TkInterUsing.py:10-11](), [nuitka/plugins/PluginBase.py:1030-1088]()

## Best Practices

1. **Use descriptive plugin names**: Choose names that clearly identify the package or functionality
2. **Implement `isRelevant()`**: Return `False` if your plugin doesn't apply to the current compilation
3. **Handle missing modules gracefully**: Check if modules exist before adding them as implicit imports
4. **Use YAML for complex configuration**: For plugins with many rules, use the YAML configuration system
5. **Document your plugin**: Add clear descriptions and document any command-line options
6. **Test thoroughly**: Test your plugin with different compilation modes (standalone, onefile, etc.)

Sources: [nuitka/plugins/PluginBase.py:487-500](), [nuitka/plugins/standard/AntiBloatPlugin.py:38-39]()

---

# Page: Import System and Module Resolution

# Import System and Module Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nuitka/BytecodeCaching.py](nuitka/BytecodeCaching.py)
- [nuitka/HardImportRegistry.py](nuitka/HardImportRegistry.py)
- [nuitka/ModuleRegistry.py](nuitka/ModuleRegistry.py)
- [nuitka/Variables.py](nuitka/Variables.py)
- [nuitka/build/include/nuitka/helper/import_hard.h](nuitka/build/include/nuitka/helper/import_hard.h)
- [nuitka/build/static_src/HelpersImportHard.c](nuitka/build/static_src/HelpersImportHard.c)
- [nuitka/importing/Importing.py](nuitka/importing/Importing.py)
- [nuitka/importing/Recursion.py](nuitka/importing/Recursion.py)
- [nuitka/nodes/FunctionNodes.py](nuitka/nodes/FunctionNodes.py)
- [nuitka/nodes/ImportHardNodes.py](nuitka/nodes/ImportHardNodes.py)
- [nuitka/nodes/ImportNodes.py](nuitka/nodes/ImportNodes.py)
- [nuitka/nodes/ModuleNodes.py](nuitka/nodes/ModuleNodes.py)
- [nuitka/nodes/NodeBases.py](nuitka/nodes/NodeBases.py)
- [nuitka/nodes/OutlineNodes.py](nuitka/nodes/OutlineNodes.py)
- [nuitka/nodes/PackageMetadataNodes.py](nuitka/nodes/PackageMetadataNodes.py)
- [nuitka/nodes/PackageResourceNodes.py](nuitka/nodes/PackageResourceNodes.py)
- [nuitka/nodes/VariableAssignNodes.py](nuitka/nodes/VariableAssignNodes.py)
- [nuitka/nodes/VariableDelNodes.py](nuitka/nodes/VariableDelNodes.py)
- [nuitka/optimizations/Optimization.py](nuitka/optimizations/Optimization.py)
- [nuitka/optimizations/TraceCollections.py](nuitka/optimizations/TraceCollections.py)
- [nuitka/optimizations/ValueTraces.py](nuitka/optimizations/ValueTraces.py)
- [nuitka/plugins/standard/PkgResourcesPlugin.py](nuitka/plugins/standard/PkgResourcesPlugin.py)
- [nuitka/reports/Reports.py](nuitka/reports/Reports.py)
- [nuitka/tree/Operations.py](nuitka/tree/Operations.py)

</details>



This document covers Nuitka's import system and how it resolves, locates, and processes Python modules during compilation. This includes the module discovery process, import node representations, recursion decisions, and optimization strategies for different types of imports.

For information about the plugin system that extends import handling, see [Plugin Architecture](#3). For details about how modules are built into the final executable, see [Deployment and Packaging](#5).

## Overview

Nuitka's import system serves as a critical bridge between Python's dynamic import semantics and the static analysis requirements of compilation. The system must resolve imports at compile time, decide which modules to include, and optimize the import process while maintaining Python's import behavior.

The import system consists of several interconnected components:
- **Module location**: Finding modules and packages on the filesystem
- **Import analysis**: Converting Python import statements into specialized nodes
- **Recursion decisions**: Determining which modules should be compiled and included
- **Import optimization**: Using hard imports and compile-time resolution where possible
- **Plugin integration**: Allowing plugins to influence import behavior

Sources: [nuitka/nodes/ImportNodes.py:1-100](), [nuitka/importing/Importing.py:1-50]()

## Import System Architecture

```mermaid
flowchart TD
    subgraph "Python Source"
        PyImport["import module<br/>from package import name<br/>__import__()"]
    end
    
    subgraph "AST Processing"
        TreeBuild["Tree Building<br/>Building.py"]
        ImportNodes["Import Node Creation<br/>ImportNodes.py"]
    end
    
    subgraph "Module Resolution"
        Importing["Module Location<br/>Importing.py<br/>locateModule()"]
        ImportResolving["Import Resolution<br/>ImportResolving.py<br/>resolveModuleName()"]
    end
    
    subgraph "Decision Making"
        Recursion["Recursion Decisions<br/>Recursion.py<br/>decideRecursion()"]
        Plugins["Plugin System<br/>Plugins.py<br/>onModuleEncounter()"]
    end
    
    subgraph "Import Types"
        HardImport["Hard Import Nodes<br/>ImportHardNodes.py<br/>ExpressionImportModuleHard"]
        BuiltinImport["Builtin Imports<br/>ExpressionImportModuleBuiltin"]
        FixedImport["Fixed Imports<br/>ExpressionImportModuleFixed"]
        DynamicImport["Dynamic Imports<br/>ExpressionBuiltinImport"]
    end
    
    subgraph "Caching & Storage"
        ImportCache["Import Cache<br/>ImportCache.py<br/>addImportedModule()"]
        ModuleRegistry["Module Registry<br/>ModuleRegistry.py"]
    end
    
    PyImport --> TreeBuild
    TreeBuild --> ImportNodes
    ImportNodes --> Importing
    ImportNodes --> ImportResolving
    Importing --> Recursion
    Recursion --> Plugins
    
    ImportNodes --> HardImport
    ImportNodes --> BuiltinImport
    ImportNodes --> FixedImport
    ImportNodes --> DynamicImport
    
    Recursion --> ImportCache
    ImportCache --> ModuleRegistry
    
    Plugins --> Recursion
```

Sources: [nuitka/nodes/ImportNodes.py:1-100](), [nuitka/importing/Importing.py:1-50](), [nuitka/importing/Recursion.py:1-50]()

## Module Location and Resolution

The module location system handles the complex task of finding Python modules and packages on the filesystem, following Python's import semantics while providing the information needed for compile-time decisions.

### Core Location Functions

The primary entry point for module location is `locateModule()` in [nuitka/importing/Importing.py:978-990](). This function coordinates with several helper functions:

| Function | Purpose | Key Features |
|----------|---------|--------------|
| `findModule()` | Main search logic | Handles relative/absolute imports, respects Python path |
| `_findModuleInPath()` | Path-based search | Searches sys.path and additional directories |
| `getPackageSearchPath()` | Package resolution | Builds search paths for nested packages |
| `isPackageDir()` | Package detection | Determines if directory is a Python package |

### Module Search Process

```mermaid
flowchart TD
    StartSearch["Module Search Request<br/>locateModule()"]
    
    subgraph "Path Resolution"
        NormalizeName["Normalize Module Name<br/>normalizePackageName()"]
        BuildSearchPath["Build Search Path<br/>getPackageSearchPath()"]
        UnpackEggs["Unpack Eggs/Zips<br/>_unpackPathElement()"]
    end
    
    subgraph "Module Discovery"
        ScanPath["Scan Search Paths<br/>_findModuleInPath2()"]
        CheckBuiltin["Check Built-in Modules<br/>isBuiltinModuleName()"]
        FindCandidates["Find Candidates<br/>_findModuleInPath3()"]
    end
    
    subgraph "Candidate Selection"
        PrioritySort["Sort by Priority<br/>priority_map"]
        CaseCheck["Case Sensitivity Check<br/>case_sensitive"]
        ArchCheck["Architecture Check<br/>hasUniversalOrMatchingMacOSArchitecture()"]
    end
    
    subgraph "Result Types"
        BuiltinResult["Built-in Module<br/>finding='built-in'"]
        AbsoluteResult["Absolute Import<br/>finding='absolute'"]
        RelativeResult["Relative Import<br/>finding='relative'"]
        NotFoundResult["Not Found<br/>finding='not-found'"]
    end
    
    StartSearch --> NormalizeName
    NormalizeName --> BuildSearchPath
    BuildSearchPath --> UnpackEggs
    UnpackEggs --> ScanPath
    ScanPath --> CheckBuiltin
    CheckBuiltin --> FindCandidates
    FindCandidates --> PrioritySort
    PrioritySort --> CaseCheck
    CaseCheck --> ArchCheck
    
    ArchCheck --> BuiltinResult
    ArchCheck --> AbsoluteResult
    ArchCheck --> RelativeResult
    ArchCheck --> NotFoundResult
```

Sources: [nuitka/importing/Importing.py:378-504](), [nuitka/importing/Importing.py:660-767]()

### Module Usage Tracking

The system tracks module usage attempts through `ModuleUsageAttempt` structures created by `makeModuleUsageAttempt()`. These capture:

- Module name and location
- Import level and context
- Reason for the import
- Source reference information

Sources: [nuitka/importing/Importing.py:125-156]()

## Import Node Types

Nuitka represents different types of imports using specialized node classes, each optimized for specific import patterns and providing different levels of compile-time information.

### Import Node Hierarchy

```mermaid
classDiagram
    class ExpressionBase {
        +computeExpression()
        +mayRaiseException()
        +mayHaveSideEffects()
    }
    
    class ExpressionImportModuleFixed {
        +module_name: ModuleName
        +value_name: ModuleName
        +finding: str
        +module_usages: tuple
        +_attemptFollow()
    }
    
    class ExpressionImportModuleBuiltin {
        +module_name: ModuleName  
        +builtin_module: object
        +getTypeShape()
        +mayRaiseExceptionImportName()
    }
    
    class ExpressionImportModuleHard {
        +using_module_name: ModuleName
        +module: object
        +allowed: bool
        +guaranteed: bool
        +computeExpressionImportName()
    }
    
    class ExpressionBuiltinImport {
        +follow_attempted: bool
        +finding: str
        +used_modules: list
        +_attemptFollow()
        +_getLevelValue()
    }
    
    class ExpressionImportlibImportModuleCall {
        +_resolveImportLibArgs()
        +computeExpression()
    }
    
    ExpressionBase <|-- ExpressionImportModuleFixed
    ExpressionBase <|-- ExpressionImportModuleBuiltin
    ExpressionBase <|-- ExpressionImportModuleHard
    ExpressionBase <|-- ExpressionBuiltinImport
    ExpressionBase <|-- ExpressionImportlibImportModuleCall
```

Sources: [nuitka/nodes/ImportNodes.py:129-280](), [nuitka/nodes/ImportNodes.py:357-444](), [nuitka/nodes/ImportNodes.py:848-1006]()

### Import Node Characteristics

| Node Type | Use Case | Compile-time Knowledge | Runtime Behavior |
|-----------|----------|----------------------|------------------|
| `ExpressionImportModuleFixed` | Resolved imports with known modules | Full module location info | May still raise ImportError |
| `ExpressionImportModuleBuiltin` | Built-in modules (sys, os, etc.) | Complete module object | Highly optimized, rarely fails |
| `ExpressionImportModuleHard` | Trusted stdlib/known modules | Partial/complete module info | Optimized attribute access |
| `ExpressionBuiltinImport` | Dynamic `__import__()` calls | Limited, depends on arguments | Full Python import semantics |
| `ExpressionImportlibImportModuleCall` | `importlib.import_module()` calls | Argument-dependent | Can be optimized if args are constant |

### Hard Import System

Hard imports represent modules that Nuitka has special knowledge about, allowing for aggressive optimization:

```mermaid
flowchart LR
    subgraph "Hard Import Registry"
        HardModules["hard_modules_stdlib<br/>hard_modules_trust<br/>HardImportRegistry.py"]
        TrustLevels["Trust Levels<br/>trust_constant<br/>trust_importable<br/>trust_may_exist"]
    end
    
    subgraph "Hard Import Nodes"
        HardModuleNode["ExpressionImportModuleHard<br/>guaranteed imports"]
        HardNameNode["ExpressionImportModuleNameHardExists<br/>attribute access"]
        MaybeExistsNode["ExpressionImportModuleNameHardMaybeExists<br/>uncertain attributes"]
    end
    
    subgraph "C-Level Implementation"
        CHardImports["HelpersImportHard.c<br/>IMPORT_HARD_SYS()<br/>IMPORT_HARD_OS()"]
        CHeaders["import_hard.h<br/>Function declarations"]
    end
    
    HardModules --> HardModuleNode
    TrustLevels --> HardNameNode
    TrustLevels --> MaybeExistsNode
    
    HardModuleNode --> CHardImports
    CHardImports --> CHeaders
```

Sources: [nuitka/nodes/ImportHardNodes.py:16-78](), [nuitka/build/static_src/HelpersImportHard.c:10-26](), [nuitka/HardImportRegistry.py]()

## Recursion and Decision Making

The recursion system determines which modules should be compiled and included in the final executable, balancing completeness with size and compilation time.

### Decision Process

The `decideRecursion()` function in [nuitka/importing/Recursion.py:101-149]() implements a multi-stage decision process:

```mermaid
flowchart TD
    StartDecision["Module Discovery<br/>decideRecursion()"]
    
    subgraph "Early Filters"
        CheckMain["Main Module Check<br/>module_name == '__main__'"]
        CheckExtension["Extension Module Check<br/>module_kind == 'extension'"]
        CheckBuiltin["Built-in Check<br/>module_kind == 'built-in'"]
    end
    
    subgraph "Policy Checks"
        CheckEarlyImports["Early Imports<br/>detectEarlyImports()"]
        CheckStdlib["Stdlib Auto-inclusion<br/>detectStdlibAutoInclusionModules()"]
        CheckUserPatterns["User Patterns<br/>getShallFollowInNoCase()<br/>getShallFollowModules()"]
    end
    
    subgraph "Plugin System"
        PluginDecision["Plugin Decision<br/>Plugins.onModuleEncounter()"]
        ConflictCheck["Plugin vs User Conflict<br/>deciding_plugins check"]
    end
    
    subgraph "Final Policies"
        PackageMode["Package Mode Check<br/>shallMakePackage()"]
        ExtraRecursion["Extra Recursion<br/>Lives in user directory"]
        PGODecision["PGO Decision<br/>decideInclusionFromPGO()"]
        StdlibFollow["Stdlib Follow Policy<br/>shallFollowStandardLibrary()"]
    end
    
    StartDecision --> CheckMain
    CheckMain --> CheckExtension
    CheckExtension --> CheckBuiltin
    CheckBuiltin --> CheckEarlyImports
    CheckEarlyImports --> CheckStdlib
    CheckStdlib --> CheckUserPatterns
    CheckUserPatterns --> PluginDecision
    PluginDecision --> ConflictCheck
    ConflictCheck --> PackageMode
    PackageMode --> ExtraRecursion
    ExtraRecursion --> PGODecision
    PGODecision --> StdlibFollow
```

Sources: [nuitka/importing/Recursion.py:152-291]()

### Recursion Results

The decision process returns a tuple `(decision, reason)` where decision can be:
- `True`: Include the module
- `False`: Explicitly exclude the module  
- `None`: No specific decision (default behavior applies)

### Module Usage Consideration

Once modules are included, `considerUsedModules()` processes their dependencies:

1. **Dependency Analysis**: Examines `module.getUsedModules()` to find imports
2. **Recursive Decisions**: Applies recursion logic to each dependency
3. **Plugin Integration**: Calls `Plugins.considerImplicitImports()` for additional dependencies
4. **Error Handling**: Manages forbidden imports and missing modules

Sources: [nuitka/importing/Recursion.py:506-578]()

## Plugin Integration

The import system extensively integrates with Nuitka's plugin architecture to handle special cases, third-party packages, and optimization opportunities.

### Plugin Hook Points

| Hook | Purpose | Implementation |
|------|---------|----------------|
| `onModuleUsageLookAhead()` | Early module discovery notification | Called during recursion decisions |
| `onModuleEncounter()` | Module inclusion decision | Can override default recursion logic |
| `onModuleDiscovered()` | Module registration notification | Called when modules are added to cache |
| `considerImplicitImports()` | Add hidden dependencies | Called after explicit imports are processed |

### Package-Specific Handling

The system includes specialized handling for common Python packages:

```mermaid
flowchart TD
    subgraph "Standard Plugins"
        PkgResources["PkgResourcesPlugin<br/>pkg_resources support<br/>Entry point detection"]
        ImplicitImports["ImplicitImports Plugin<br/>Hidden dependencies<br/>YAML configuration"]
        AntiBloat["AntiBloat Plugin<br/>Code size reduction<br/>Module exclusion"]
    end
    
    subgraph "Metadata Systems"
        PkgResourcesNodes["PackageMetadataNodes.py<br/>ExpressionPkgResourcesRequireCall<br/>ExpressionPkgResourcesGetDistributionCall"]
        ImportlibMetadata["ImportlibMetadata Support<br/>ExpressionImportlibMetadataVersionCall<br/>ExpressionImportlibMetadataDistributionCall"]
    end
    
    subgraph "Resource Access"
        PackageResources["PackageResourceNodes.py<br/>ExpressionPkgutilGetDataCall<br/>ExpressionImportlibResourcesReadBinaryCall"]
    end
    
    PkgResources --> PkgResourcesNodes
    ImplicitImports --> PackageResources
    PkgResourcesNodes --> ImportlibMetadata
```

Sources: [nuitka/plugins/standard/PkgResourcesPlugin.py:19-143](), [nuitka/nodes/PackageMetadataNodes.py:60-123](), [nuitka/nodes/PackageResourceNodes.py:31-84]()

## Import Caching

Nuitka maintains an import cache to avoid rebuilding module trees and to handle cases where modules may be temporarily unused but later reactivated.

### Cache Structure

The `ImportCache` module maintains two primary data structures:

```python
imported_modules = {}      # Key: (filename, full_name) -> Module
imported_by_name = {}      # Key: full_name -> Module
```

### Cache Operations

| Function | Purpose | Usage |
|----------|---------|-------|
| `addImportedModule()` | Add module to cache | Called when new modules are built |
| `getImportedModuleByName()` | Retrieve by name | Used for name-based lookups |
| `getImportedModuleByNameAndPath()` | Retrieve by name and path | Used for path-specific lookups |
| `replaceImportedModule()` | Replace cached module | Used during optimization passes |

The cache automatically handles package directory normalization and ensures consistency between the two data structures.

Sources: [nuitka/importing/ImportCache.py:23-80]()

## Import Flow Summary

The complete import processing flow integrates all these components:

```mermaid
sequenceDiagram
    participant PS as "Python Source"
    participant TB as "Tree Building"
    participant IN as "Import Nodes"
    participant ML as "Module Location"
    participant RD as "Recursion Decision"
    participant PL as "Plugins"
    participant IC as "Import Cache"
    participant MR as "Module Registry"
    
    PS->>TB: import statement
    TB->>IN: Create import node
    IN->>ML: locateModule()
    ML->>RD: Module found, decide recursion
    RD->>PL: onModuleEncounter()
    PL->>RD: Plugin decision
    RD->>IN: Recursion decision
    IN->>IC: Cache module usage
    IC->>MR: Register for compilation
    
    Note over PL,MR: Process continues recursively<br/>for all discovered modules
```

This system ensures that Nuitka can handle the full complexity of Python's import system while providing the static analysis and optimization opportunities needed for effective compilation.

Sources: [nuitka/nodes/ImportNodes.py:1021-1100](), [nuitka/importing/Recursion.py:58-91](), [nuitka/importing/ImportCache.py:23-41]()

---

# Page: Deployment and Packaging

# Deployment and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nuitka/MainControl.py](nuitka/MainControl.py)
- [nuitka/OutputDirectories.py](nuitka/OutputDirectories.py)
- [nuitka/PostProcessing.py](nuitka/PostProcessing.py)
- [nuitka/PythonFlavors.py](nuitka/PythonFlavors.py)
- [nuitka/build/Backend.scons](nuitka/build/Backend.scons)
- [nuitka/build/CCompilerVersion.scons](nuitka/build/CCompilerVersion.scons)
- [nuitka/build/Offsets.scons](nuitka/build/Offsets.scons)
- [nuitka/build/Onefile.scons](nuitka/build/Onefile.scons)
- [nuitka/build/SconsCompilerSettings.py](nuitka/build/SconsCompilerSettings.py)
- [nuitka/build/SconsInterface.py](nuitka/build/SconsInterface.py)
- [nuitka/build/SconsPythonBuild.py](nuitka/build/SconsPythonBuild.py)
- [nuitka/build/SconsUtils.py](nuitka/build/SconsUtils.py)
- [nuitka/freezer/IncludedDataFiles.py](nuitka/freezer/IncludedDataFiles.py)
- [nuitka/freezer/IncludedEntryPoints.py](nuitka/freezer/IncludedEntryPoints.py)
- [nuitka/freezer/Onefile.py](nuitka/freezer/Onefile.py)
- [nuitka/freezer/Standalone.py](nuitka/freezer/Standalone.py)
- [nuitka/tools/general/generate_header/GenerateHeader.py](nuitka/tools/general/generate_header/GenerateHeader.py)
- [nuitka/tools/scanning/DisplayPackageDLLs.py](nuitka/tools/scanning/DisplayPackageDLLs.py)
- [nuitka/tools/scanning/DisplayPackageData.py](nuitka/tools/scanning/DisplayPackageData.py)
- [nuitka/tree/ReformulationMultidist.py](nuitka/tree/ReformulationMultidist.py)
- [nuitka/utils/Execution.py](nuitka/utils/Execution.py)
- [nuitka/utils/FileOperations.py](nuitka/utils/FileOperations.py)
- [nuitka/utils/Images.py](nuitka/utils/Images.py)
- [nuitka/utils/MacOSApp.py](nuitka/utils/MacOSApp.py)
- [nuitka/utils/SharedLibraries.py](nuitka/utils/SharedLibraries.py)
- [nuitka/utils/Signing.py](nuitka/utils/Signing.py)
- [nuitka/utils/StaticLibraries.py](nuitka/utils/StaticLibraries.py)
- [nuitka/utils/Utils.py](nuitka/utils/Utils.py)
- [nuitka/utils/WindowsResources.py](nuitka/utils/WindowsResources.py)

</details>



This section covers Nuitka's deployment and packaging systems that transform compiled Python applications into distributable formats. The material focuses on the two primary deployment modes: standalone applications that bundle all dependencies, and onefile executables that package everything into a single binary. For information about the core compilation pipeline that precedes deployment, see [Core Compilation Pipeline](#2). For details about the runtime implementation that executes the packaged applications, see [Runtime Implementation](#6).

## Deployment Architecture Overview

Nuitka's deployment system operates through a multi-stage process that detects dependencies, copies required files, and packages the final distribution:

```mermaid
flowchart TB
    subgraph "Input Sources"
        MainExe["Main Executable<br/>getResultFullpath()"]
        SourceDir["Source Directory<br/>getSourceDirectoryPath()"]
        DataFiles["Data Files<br/>IncludedDataFiles"]
    end
    
    subgraph "Dependency Detection"
        DLLDetect["DLL Detection<br/>detectUsedDLLs()"]
        BinaryAnalysis["Binary Analysis<br/>_detectBinaryDLLs()"]
        PlatformTools["Platform Tools<br/>ldd, depends.exe, otool"]
    end
    
    subgraph "File Processing"
        DLLCopy["DLL Copying<br/>copyDllsUsed()"]
        DataCopy["Data File Copy<br/>addIncludedDataFile()"]
        PermFix["Permission Fixing<br/>addFileExecutablePermission()"]
    end
    
    subgraph "Distribution Creation"
        StandaloneDir["Standalone Directory<br/>getStandaloneDirectoryPath()"]
        OnefileBootstrap["Onefile Bootstrap<br/>OnefileBootstrap.c"]
        AppBundle["macOS App Bundle<br/>shallCreateAppBundle()"]
    end
    
    subgraph "Post-Processing"
        ResourceAdd["Resource Addition<br/>executePostProcessingResources()"]
        CodeSign["Code Signing<br/>signDistributionMacOS()"]
        ScriptGen["Script Generation<br/>createScriptFileForExecution()"]
    end
    
    MainExe --> DLLDetect
    SourceDir --> DataCopy
    DataFiles --> DataCopy
    
    DLLDetect --> BinaryAnalysis
    BinaryAnalysis --> PlatformTools
    BinaryAnalysis --> DLLCopy
    
    DLLCopy --> StandaloneDir
    DataCopy --> StandaloneDir
    DataCopy --> OnefileBootstrap
    
    StandaloneDir --> ResourceAdd
    OnefileBootstrap --> ResourceAdd
    StandaloneDir --> AppBundle
    
    ResourceAdd --> CodeSign
    ResourceAdd --> ScriptGen
    
    PermFix --> StandaloneDir
    PermFix --> OnefileBootstrap
```

Sources: [nuitka/freezer/Standalone.py:182-510](), [nuitka/OutputDirectories.py:93-123](), [nuitka/PostProcessing.py:313-377]()

## Core Components

### Output Directory Management

The `OutputDirectories` module manages the various paths and directories used during packaging:

| Function | Purpose | Output Location |
|----------|---------|-----------------|
| `getSourceDirectoryPath()` | Build directory for compilation artifacts | `{output}.build/` or `{output}.onefile-build/` |
| `getStandaloneDirectoryPath()` | Standalone distribution folder | `{output}.dist/` or `{output}.app/Contents/MacOS/` |
| `getResultFullpath()` | Final executable path | Platform-specific with appropriate extensions |

The system automatically handles platform-specific naming conventions and creates appropriate directory structures for different deployment modes.

Sources: [nuitka/OutputDirectories.py:61-82](), [nuitka/OutputDirectories.py:93-123](), [nuitka/OutputDirectories.py:144-183]()

### Dependency Detection System

Nuitka's dependency detection operates through platform-specific analysis tools to identify required shared libraries:

```mermaid
flowchart LR
    subgraph "Binary Analysis Entry Point"
        DetectDLLs["_detectBinaryDLLs()"]
    end
    
    subgraph "Platform Detection"
        PlatformCheck{"Platform Check"}
    end
    
    subgraph "Linux/POSIX Tools"
        LDD["ldd command"]
        PosixParser["detectBinaryPathDLLsPosix()"]
    end
    
    subgraph "Windows Tools"
        DependsExe["depends.exe"]
        Win32Parser["detectBinaryPathDLLsWin32()"]
    end
    
    subgraph "macOS Tools"
        OTool["otool command"]
        MacOSParser["detectBinaryPathDLLsMacOS()"]
    end
    
    subgraph "Dependency Filtering"
        PluginFilter["Plugins.removeDllDependencies()"]
        PythonPathFilter["_reduceToPythonPath()"]
        EntryPointGen["makeDllEntryPoint()"]
    end
    
    DetectDLLs --> PlatformCheck
    PlatformCheck -->|"Linux/BSD/AIX"| LDD
    PlatformCheck -->|"Windows"| DependsExe  
    PlatformCheck -->|"macOS"| OTool
    
    LDD --> PosixParser
    DependsExe --> Win32Parser
    OTool --> MacOSParser
    
    PosixParser --> PluginFilter
    Win32Parser --> PluginFilter
    MacOSParser --> PluginFilter
    
    PluginFilter --> PythonPathFilter
    PythonPathFilter --> EntryPointGen
```

The system uses different tools based on the target platform: `ldd` for Linux/POSIX systems, `depends.exe` for Windows, and `otool` for macOS. Each tool's output is parsed to extract dependency information.

Sources: [nuitka/freezer/Standalone.py:124-180](), [nuitka/freezer/DllDependenciesPosix.py](), [nuitka/freezer/DllDependenciesWin32.py](), [nuitka/freezer/DllDependenciesMacOS.py]()

### File Inclusion and Packaging

The data file inclusion system manages non-executable resources that need to be bundled with the application:

```mermaid
flowchart TB
    subgraph "Data Sources"
        UserFiles["User Data Files<br/>getShallIncludeDataFiles()"]
        PackageData["Package Data<br/>getShallIncludePackageData()"]
        PluginFiles["Plugin Data<br/>Plugins.considerDataFiles()"]
    end
    
    subgraph "Processing Pipeline"
        IncludedDataFile["IncludedDataFile<br/>makeIncludedDataFile()"]
        TagSystem["Tag System<br/>getDataFileTags()"]
        FilterSystem["Filter System<br/>getShallNotIncludeDataFilePatterns()"]
    end
    
    subgraph "Output Processing"
        CopyDecision{"needsCopy()"}
        EmbedDecision{"embed-* tags"}
        ExternalDecision{"external tag"}
    end
    
    subgraph "Final Destinations"
        DistCopy["Distribution Copy"]
        EmbeddedData["Embedded in Binary"]
        ExternalFiles["External Files"]
    end
    
    UserFiles --> IncludedDataFile
    PackageData --> IncludedDataFile  
    PluginFiles --> IncludedDataFile
    
    IncludedDataFile --> TagSystem
    TagSystem --> FilterSystem
    FilterSystem --> CopyDecision
    
    CopyDecision -->|"copy tag"| DistCopy
    CopyDecision --> EmbedDecision
    CopyDecision --> ExternalDecision
    
    EmbedDecision -->|"embed-*"| EmbeddedData
    ExternalDecision -->|"external"| ExternalFiles
```

The `IncludedDataFile` class represents each file with metadata including source path, destination path, reason for inclusion, and processing tags that control how the file is handled.

Sources: [nuitka/freezer/IncludedDataFiles.py:90-155](), [nuitka/freezer/IncludedDataFiles.py:305-348](), [nuitka/freezer/IncludedDataFiles.py:517-526]()

## Platform-Specific Deployment Features

### Windows Resource Management

Windows binaries require special handling for resources like icons, manifests, and version information:

```mermaid
flowchart LR
    subgraph "Resource Types"
        Icons["Icons<br/>RT_ICON, RT_GROUP_ICON"]
        Manifests["Manifests<br/>RT_MANIFEST"]
        VersionInfo["Version Info<br/>RT_VERSION"]
        CustomData["Custom Data<br/>RT_RCDATA"]
    end
    
    subgraph "Processing Functions"  
        IconProc["_addWindowsIconFromIcons()"]
        ManifestProc["executePostProcessingResources()"]
        VersionProc["addVersionInfoResource()"]
        ResourceAPI["addResourceToFile()"]
    end
    
    subgraph "Win32 APIs"
        BeginUpdate["BeginUpdateResource()"]
        UpdateResource["UpdateResource()"] 
        EndUpdate["EndUpdateResource()"]
    end
    
    Icons --> IconProc
    Manifests --> ManifestProc
    VersionInfo --> VersionProc
    CustomData --> ResourceAPI
    
    IconProc --> BeginUpdate
    ManifestProc --> BeginUpdate
    VersionProc --> BeginUpdate
    ResourceAPI --> BeginUpdate
    
    BeginUpdate --> UpdateResource
    UpdateResource --> EndUpdate
```

The system handles UAC manifests, version information, and icon resources through direct Win32 API calls rather than external tools.

Sources: [nuitka/PostProcessing.py:103-213](), [nuitka/utils/WindowsResources.py:252-266](), [nuitka/utils/WindowsResources.py:314-372]()

### macOS App Bundle Creation

For macOS deployments, Nuitka can create proper application bundles with the required directory structure and metadata:

| Component | Location | Purpose |
|-----------|----------|---------|
| Executable | `Contents/MacOS/` | Main application binary |
| Info.plist | `Contents/` | Bundle metadata and configuration |
| Resources | `Contents/Resources/` | Application resources and assets |
| Frameworks | `Contents/Frameworks/` | Bundled frameworks and libraries |

The system automatically handles code signing requirements and manages library dependencies through `install_name_tool` modifications.

Sources: [nuitka/OutputDirectories.py:119-121](), [nuitka/freezer/Standalone.py:243-315](), [nuitka/utils/SharedLibraries.py:562-607]()

### Shared Library Management

Cross-platform shared library handling involves platform-specific tools and techniques:

```mermaid
flowchart TB
    subgraph "Library Operations"
        RPATHGet["getSharedLibraryRPATHs()"]
        RPATHSet["setSharedLibraryRPATH()"] 
        LibCopy["copyDllFile()"]
        ArchThin["makeMacOSThinBinary()"]
    end
    
    subgraph "Platform Tools"
        PatchElf["patchelf<br/>(Linux)"]
        InstallNameTool["install_name_tool<br/>(macOS)"] 
        WindowsDLL["Win32 APIs<br/>(Windows)"]
    end
    
    subgraph "Library Analysis"
        ElfAnalysis["readelf -d<br/>(Linux)"]
        OtoolAnalysis["otool -l<br/>(macOS)"]
        DumpAnalysis["dump -H<br/>(AIX)"]
    end
    
    RPATHGet --> ElfAnalysis
    RPATHGet --> OtoolAnalysis  
    RPATHGet --> DumpAnalysis
    
    RPATHSet --> PatchElf
    RPATHSet --> InstallNameTool
    
    LibCopy --> ArchThin
    LibCopy --> RPATHSet
    
    ArchThin --> InstallNameTool
```

The system ensures that shared libraries can find their dependencies at runtime by setting appropriate RPATH values and library search paths.

Sources: [nuitka/utils/SharedLibraries.py:434-447](), [nuitka/utils/SharedLibraries.py:540-560](), [nuitka/utils/SharedLibraries.py:783-844]()

## Deployment Mode Selection

The packaging system supports multiple deployment strategies based on user requirements:

| Mode | Description | Use Case | Key Functions |
|------|-------------|----------|---------------|
| **Standalone** | Directory with all dependencies | Development, debugging | `getStandaloneDirectoryPath()` |
| **Onefile** | Single executable file | Distribution, portability | `getResultFullpath(onefile=True)` |
| **Module** | Importable extension module | Library integration | `shallMakeModule()` |
| **Accelerated** | Enhanced Python execution | Performance optimization | `isAcceleratedMode()` |

Each mode involves different post-processing steps and file organization strategies to meet specific deployment requirements.

Sources: [nuitka/Options.py](), [nuitka/OutputDirectories.py:125-183](), [nuitka/PostProcessing.py:457-570]()

---

# Page: Standalone Mode

# Standalone Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nuitka/OutputDirectories.py](nuitka/OutputDirectories.py)
- [nuitka/PostProcessing.py](nuitka/PostProcessing.py)
- [nuitka/PythonFlavors.py](nuitka/PythonFlavors.py)
- [nuitka/freezer/IncludedDataFiles.py](nuitka/freezer/IncludedDataFiles.py)
- [nuitka/freezer/IncludedEntryPoints.py](nuitka/freezer/IncludedEntryPoints.py)
- [nuitka/freezer/Standalone.py](nuitka/freezer/Standalone.py)
- [nuitka/tools/scanning/DisplayPackageDLLs.py](nuitka/tools/scanning/DisplayPackageDLLs.py)
- [nuitka/tools/scanning/DisplayPackageData.py](nuitka/tools/scanning/DisplayPackageData.py)
- [nuitka/tree/ReformulationMultidist.py](nuitka/tree/ReformulationMultidist.py)
- [nuitka/utils/Execution.py](nuitka/utils/Execution.py)
- [nuitka/utils/FileOperations.py](nuitka/utils/FileOperations.py)
- [nuitka/utils/Images.py](nuitka/utils/Images.py)
- [nuitka/utils/MacOSApp.py](nuitka/utils/MacOSApp.py)
- [nuitka/utils/SharedLibraries.py](nuitka/utils/SharedLibraries.py)
- [nuitka/utils/Signing.py](nuitka/utils/Signing.py)
- [nuitka/utils/StaticLibraries.py](nuitka/utils/StaticLibraries.py)
- [nuitka/utils/Utils.py](nuitka/utils/Utils.py)
- [nuitka/utils/WindowsResources.py](nuitka/utils/WindowsResources.py)

</details>



Standalone Mode creates self-contained Python applications that include all necessary dependencies, runtime libraries, and data files in a distributable directory structure. Unlike regular compilation which produces executables that depend on the host system's Python installation, standalone mode packages everything needed to run the application independently.

For single-file executable creation, see [Onefile Mode](#5.2). For general deployment concepts, see [Deployment and Packaging](#5).

## Architecture Overview

Standalone mode operates through a multi-phase process that analyzes dependencies, copies required files, and configures the runtime environment for independent execution.

### Standalone Distribution Workflow

```mermaid
flowchart TD
    subgraph "Compilation Phase"
        A["Main Executable"] --> B["Extension Modules"]
        B --> C["Python Bytecode Modules"]
    end
    
    subgraph "Dependency Analysis"
        D["checkFreezingModuleSet()"] --> E["detectUsedDLLs()"]
        E --> F["_detectBinaryDLLs()"]
        F --> G["Platform-specific Detection"]
        G --> H["DLL Resolution"]
    end
    
    subgraph "Distribution Assembly"
        I["copyDllsUsed()"] --> J["Data Files Copy"]
        J --> K["Library Path Setup"]
        K --> L["Code Signing (macOS)"]
    end
    
    subgraph "Output Structure"
        M["dist/ Directory"]
        M --> N["Main Executable"]
        M --> O["Dependencies/"]
        M --> P["Data Files/"]
        M --> Q["Python Runtime/"]
    end
    
    A --> D
    H --> I
    L --> M
```

Sources: [nuitka/freezer/Standalone.py:75-122](), [nuitka/freezer/Standalone.py:182-241](), [nuitka/freezer/Standalone.py:495-510]()

## DLL Dependency Detection

The core of standalone mode is comprehensive dependency analysis that identifies all shared libraries required by the application across different platforms.

### Dependency Detection Architecture

```mermaid
flowchart LR
    subgraph "Detection Entry Point"
        A["detectUsedDLLs()"]
    end
    
    subgraph "Platform Dispatch"
        B["_detectBinaryDLLs()"]
        B --> C["Linux/BSD: detectBinaryPathDLLsPosix()"]
        B --> D["Windows: detectBinaryPathDLLsWin32()"] 
        B --> E["macOS: detectBinaryPathDLLsMacOS()"]
    end
    
    subgraph "Analysis Tools"
        F["ldd (Linux)"]
        G["depends.exe (Windows)"]
        H["otool (macOS)"]
        I["pefile (Windows ARM64)"]
    end
    
    subgraph "Resolution & Filtering"
        J["_reduceToPythonPath()"]
        K["Plugin Filtering"]
        L["makeDllEntryPoint()"]
    end
    
    A --> B
    C --> F
    D --> G
    D --> I
    E --> H
    
    F --> J
    G --> J
    H --> J
    I --> J
    
    J --> K
    K --> L
```

Sources: [nuitka/freezer/Standalone.py:124-180](), [nuitka/freezer/Standalone.py:365-494](), [nuitka/freezer/DllDependenciesPosix.py:38-123](), [nuitka/freezer/DllDependenciesWin32.py:83-99](), [nuitka/freezer/DllDependenciesMacOS.py:75-143]()

### Key Detection Functions

The `_detectBinaryDLLs()` function serves as the platform-agnostic entry point that dispatches to platform-specific implementations:

- **Linux/POSIX**: Uses `ldd` command to analyze shared library dependencies
- **Windows**: Employs `depends.exe` or `pefile` library for PE file analysis  
- **macOS**: Utilizes `otool` to examine Mach-O binary dependencies

[nuitka/freezer/Standalone.py:124-180]()

The `_detectUsedDLLs()` function orchestrates the detection process for individual entry points, handling module-specific logic and plugin integration:

[nuitka/freezer/Standalone.py:365-494]()

## Distribution Creation

Once dependencies are identified, the system creates the standalone distribution by copying files and configuring the runtime environment.

### File Copying and Path Management

```mermaid
flowchart TD
    subgraph "Entry Point Processing"
        A["standalone_entry_points"] --> B["Main Executable Entry"]
        A --> C["DLL Entries"]
        A --> D["Extension Module Entries"]
    end
    
    subgraph "Copy Operations"
        E["copyDllFile()"] --> F["File Permission Handling"]
        F --> G["macOS: makeMacOSThinBinary()"]
        G --> H["RPATH Configuration"]
        H --> I["Code Signing Preparation"]
    end
    
    subgraph "Path Resolution"
        J["getStandaloneEntryPointForSourceFile()"]
        K["makeDllEntryPoint()"]
        L["addIncludedEntryPoint()"]
    end
    
    B --> E
    C --> E
    D --> E
    
    E --> J
    J --> K
    K --> L
```

Sources: [nuitka/freezer/Standalone.py:182-241](), [nuitka/utils/SharedLibraries.py:783-844](), [nuitka/freezer/IncludedEntryPoints.py]()

The `copyDllsUsed()` function manages the bulk file operations, handling executable permissions, architecture-specific processing, and RPATH configuration for proper runtime linking:

[nuitka/freezer/Standalone.py:182-241]()

## Platform-Specific Handling

Each platform requires specialized handling for dependency resolution, library path configuration, and binary post-processing.

### Platform Differences Summary

| Platform | Dependency Tool | Library Format | Path Configuration | Special Handling |
|----------|----------------|----------------|-------------------|------------------|
| Linux | `ldd` | ELF shared objects | RPATH, LD_LIBRARY_PATH | `patchelf` for RPATH modification |
| Windows | `depends.exe`, `pefile` | PE DLLs | PATH, DLL search order | SxS manifest handling |
| macOS | `otool` | Mach-O dylibs | RPATH, install_name | `install_name_tool`, code signing |

### macOS-Specific Processing

macOS standalone distributions require extensive post-processing for proper library linking and code signing compatibility:

```mermaid
flowchart LR
    subgraph "macOS Processing"
        A["detectBinaryPathDLLsMacOS()"] --> B["parseOtoolListingOutput()"]
        B --> C["_resolveBinaryPathDLLsMacOS()"]
        C --> D["RPATH Resolution"]
        D --> E["fixupBinaryDLLPathsMacOS()"]
        E --> F["callInstallNameTool()"]
        F --> G["signDistributionMacOS()"]
    end
    
    subgraph "App Bundle Handling"
        H["shallCreateAppBundle()"] --> I["Contents/MacOS/ Structure"]
        I --> J["Resource Symlinks"]
        J --> K["addMacOSCodeSignature()"]
    end
    
    G --> H
```

Sources: [nuitka/freezer/DllDependenciesMacOS.py:75-143](), [nuitka/freezer/Standalone.py:243-315](), [nuitka/utils/SharedLibraries.py:562-607]()

The macOS implementation handles `@rpath`, `@loader_path`, and absolute path resolution, along with creating proper App Bundle structures when requested.

## Plugin Integration

Standalone mode integrates extensively with Nuitka's plugin system to handle package-specific requirements and custom dependency rules.

### Plugin Interaction Points

```mermaid
flowchart TD
    subgraph "Plugin Hooks"
        A["onCopiedDLLs()"] --> B["Plugins.removeDllDependencies()"]
        B --> C["Plugins.decideAllowOutsideDependencies()"]
    end
    
    subgraph "Decision Logic"
        D["allow_outside_dependencies"] --> E["_reduceToPythonPath()"]
        E --> F["System Path Filtering"]
        F --> G["Plugin-based Removal"]
    end
    
    subgraph "Package-Specific Handling"
        H["package_name.hasOneOfNamespaces()"] --> I["Special Case Logic"]
        I --> J["openvino, av packages"]
        J --> K["Same-folder DLL placement"]
    end
    
    C --> D
    G --> H
```

Sources: [nuitka/freezer/Standalone.py:235-238](), [nuitka/freezer/Standalone.py:379-382](), [nuitka/freezer/Standalone.py:441-444](), [nuitka/freezer/Standalone.py:453-471]()

## System Validation and Error Handling

The standalone system includes validation mechanisms to detect problematic configurations and provide meaningful error messages.

### Module Set Validation

The `checkFreezingModuleSet()` function identifies potentially problematic modules, particularly those from distribution-specific package managers that may not be portable:

[nuitka/freezer/Standalone.py:75-122]()

This validation specifically targets Debian-based systems where distribution packages may have dependencies that don't translate well to standalone distributions.

### Dependency Resolution Errors

The system provides detailed error reporting for dependency resolution failures, including caching of removal reasons for debugging purposes:

[nuitka/freezer/Standalone.py:358-363](), [nuitka/freezer/Standalone.py:426-434]()

Sources: [nuitka/freezer/Standalone.py:75-122](), [nuitka/freezer/Standalone.py:358-363](), [nuitka/freezer/Standalone.py:365-494](), [nuitka/freezer/Standalone.py:182-241](), [nuitka/freezer/DllDependenciesPosix.py:38-123](), [nuitka/freezer/DllDependenciesWin32.py:83-99](), [nuitka/freezer/DllDependenciesMacOS.py:75-143](), [nuitka/utils/SharedLibraries.py:783-844]()

---

# Page: Onefile Mode

# Onefile Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nuitka/MainControl.py](nuitka/MainControl.py)
- [nuitka/OutputDirectories.py](nuitka/OutputDirectories.py)
- [nuitka/PostProcessing.py](nuitka/PostProcessing.py)
- [nuitka/PythonFlavors.py](nuitka/PythonFlavors.py)
- [nuitka/build/Backend.scons](nuitka/build/Backend.scons)
- [nuitka/build/CCompilerVersion.scons](nuitka/build/CCompilerVersion.scons)
- [nuitka/build/Offsets.scons](nuitka/build/Offsets.scons)
- [nuitka/build/Onefile.scons](nuitka/build/Onefile.scons)
- [nuitka/build/SconsCompilerSettings.py](nuitka/build/SconsCompilerSettings.py)
- [nuitka/build/SconsInterface.py](nuitka/build/SconsInterface.py)
- [nuitka/build/SconsPythonBuild.py](nuitka/build/SconsPythonBuild.py)
- [nuitka/build/SconsUtils.py](nuitka/build/SconsUtils.py)
- [nuitka/freezer/IncludedDataFiles.py](nuitka/freezer/IncludedDataFiles.py)
- [nuitka/freezer/IncludedEntryPoints.py](nuitka/freezer/IncludedEntryPoints.py)
- [nuitka/freezer/Onefile.py](nuitka/freezer/Onefile.py)
- [nuitka/freezer/Standalone.py](nuitka/freezer/Standalone.py)
- [nuitka/tools/general/generate_header/GenerateHeader.py](nuitka/tools/general/generate_header/GenerateHeader.py)
- [nuitka/tools/scanning/DisplayPackageDLLs.py](nuitka/tools/scanning/DisplayPackageDLLs.py)
- [nuitka/tools/scanning/DisplayPackageData.py](nuitka/tools/scanning/DisplayPackageData.py)
- [nuitka/tree/ReformulationMultidist.py](nuitka/tree/ReformulationMultidist.py)
- [nuitka/utils/Execution.py](nuitka/utils/Execution.py)
- [nuitka/utils/FileOperations.py](nuitka/utils/FileOperations.py)
- [nuitka/utils/Images.py](nuitka/utils/Images.py)
- [nuitka/utils/MacOSApp.py](nuitka/utils/MacOSApp.py)
- [nuitka/utils/SharedLibraries.py](nuitka/utils/SharedLibraries.py)
- [nuitka/utils/Signing.py](nuitka/utils/Signing.py)
- [nuitka/utils/StaticLibraries.py](nuitka/utils/StaticLibraries.py)
- [nuitka/utils/Utils.py](nuitka/utils/Utils.py)
- [nuitka/utils/WindowsResources.py](nuitka/utils/WindowsResources.py)

</details>



Onefile Mode creates single-file executables that contain the compiled Python program and all its dependencies embedded within a single binary. This mode builds upon standalone mode functionality (see [Standalone Mode](#5.1)) by adding a bootstrap layer that extracts and executes the application at runtime.

The onefile executable consists of a native bootstrap program that unpacks an embedded payload to a temporary directory, launches the main application, and handles cleanup. This provides maximum portability while maintaining the performance benefits of Nuitka's compiled code.

## Architecture Overview

Onefile executables use a two-stage execution model where a bootstrap program manages the lifecycle of the actual compiled application.

### Onefile Execution Architecture

```mermaid
flowchart TD
    User["User Execution"]
    Bootstrap[OnefileBootstrap.c<br/>"Bootstrap Program"]
    Payload["Embedded Payload<br/>Compressed Archive"]
    TempDir["Temporary Directory<br/>{TEMP}/onefile_{PID}_{TIME}"]
    MainExe["Main Executable<br/>Compiled Python Program"]
    ChildProcess["Child Process<br/>Application Runtime"]
    
    User --> Bootstrap
    Bootstrap --> Payload
    Payload --> TempDir
    TempDir --> MainExe
    Bootstrap --> ChildProcess
    MainExe --> ChildProcess
    
    Bootstrap -.->|"Cleanup on Exit"| TempDir
    Bootstrap -.->|"Signal Handling"| ChildProcess
```

Sources: [nuitka/build/static_src/OnefileBootstrap.c:3-11](), [nuitka/build/static_src/OnefileBootstrap.c:477-481]()

### Bootstrap Components

```mermaid
flowchart LR
    subgraph "Bootstrap Core"
        PayloadInit[initPayloadData<br/>Payload Access]
        FileExtract[writeContainedFile<br/>File Extraction] 
        ProcessMgmt[cleanupChildProcess<br/>Process Management]
    end
    
    subgraph "Platform Support"
        WindowsImpl["Windows Implementation<br/>Resource Loading"]
        UnixImpl["Unix Implementation<br/>ELF Section Reading"]
        MacOSImpl["macOS Implementation<br/>Mach-O Section Reading"]
    end
    
    subgraph "Optional Features"
        Compression["ZSTD Compression<br/>initZSTD"]
        SplashScreen["Splash Screen<br/>initSplashScreen"]
        AutoUpdate["Auto Updates<br/>checkAutoUpdates"]
        Caching["File Caching<br/>CRC32 Validation"]
    end
    
    PayloadInit --> FileExtract
    FileExtract --> ProcessMgmt
    
    PayloadInit --> WindowsImpl
    PayloadInit --> UnixImpl  
    PayloadInit --> MacOSImpl
    
    FileExtract --> Compression
    PayloadInit --> SplashScreen
    PayloadInit --> AutoUpdate
    FileExtract --> Caching
```

Sources: [nuitka/build/static_src/OnefileBootstrap.c:184-252](), [nuitka/build/static_src/OnefileBootstrap.c:254-281](), [nuitka/build/static_src/OnefileBootstrap.c:720-770]()

## Bootstrap Process

The bootstrap process follows a well-defined sequence of initialization, extraction, execution, and cleanup phases.

### Execution Flow

```mermaid
flowchart TD
    Start[("main() Entry")]
    ProcessRole["Check Process Role<br/>NUITKA_ONEFILE_PARENT"]
    InitPayload["initPayloadData()<br/>Map Payload Data"]
    CheckHeader["Verify Header<br/>'KA' + Compression Flag"]
    InitCompression["initZSTD()<br/>Initialize Decompression"]
    ExtractLoop["Extract Files Loop<br/>readPayloadFilename()"]
    CreateDirs["createContainingDirectory()<br/>Ensure Directory Structure"]
    WriteFile["writeContainedFile()<br/>Extract to Temp Path"]
    LaunchChild["Launch Child Process<br/>Main Application"]
    WaitChild["Wait for Child Exit<br/>Signal Handling"]
    Cleanup["cleanupChildProcess()<br/>Remove Temp Files"]
    Exit[("Exit")]
    
    Start --> ProcessRole
    ProcessRole --> InitPayload
    InitPayload --> CheckHeader
    CheckHeader --> InitCompression
    InitCompression --> ExtractLoop
    ExtractLoop --> CreateDirs
    CreateDirs --> WriteFile
    WriteFile --> ExtractLoop
    ExtractLoop -->|"No More Files"| LaunchChild
    LaunchChild --> WaitChild
    WaitChild --> Cleanup
    Cleanup --> Exit
    
    ProcessRole -->|"Child Process"| LaunchChild
```

Sources: [nuitka/build/static_src/OnefileBootstrap.c:1004-1006](), [nuitka/build/static_src/OnefileBootstrap.c:1099-1100](), [nuitka/build/static_src/OnefileBootstrap.c:1163-1290]()

### File Extraction Process

The bootstrap extracts files from the payload using a stream-based approach that supports compression and caching.

```mermaid
flowchart LR
    subgraph "Payload Reading"
        PayloadCurrent["payload_current<br/>Read Position"]
        ReadFilename["readPayloadFilename()<br/>File Path"]
        ReadSize["readPayloadSizeValue()<br/>File Size"]
        ReadFlags["readPayloadFileFlagsValue()<br/>Unix Permissions"]
    end
    
    subgraph "Extraction Logic"
        CheckCache["Check CRC32 Cache<br/>getFileCRC32()"]
        CreateTarget["createFileForWritingChecked()<br/>Target File Handle"]
        WriteChunks["writeContainedFile()<br/>Stream Data to Disk"]
        SetPermissions["Set File Permissions<br/>fchmod() on Unix"]
    end
    
    subgraph "Compression Support"
        ZSTDInput["ZSTD_inBuffer<br/>Compressed Input"]
        ZSTDOutput["ZSTD_outBuffer<br/>Decompressed Output"] 
        Decompress["ZSTD_decompressStream()<br/>Streaming Decompression"]
    end
    
    PayloadCurrent --> ReadFilename
    ReadFilename --> ReadSize
    ReadSize --> ReadFlags
    
    ReadSize --> CheckCache
    CheckCache -->|"Cache Miss"| CreateTarget
    CheckCache -->|"Cache Hit"| PayloadCurrent
    CreateTarget --> WriteChunks
    WriteChunks --> SetPermissions
    
    WriteChunks --> ZSTDInput
    ZSTDInput --> Decompress
    Decompress --> ZSTDOutput
```

Sources: [nuitka/build/static_src/OnefileBootstrap.c:283-346](), [nuitka/build/static_src/OnefileBootstrap.c:408-474](), [nuitka/build/static_src/OnefileBootstrap.c:1217-1232]()

## Payload Format and Storage

The onefile payload uses a platform-specific storage mechanism with a standardized internal format.

### Platform-Specific Payload Storage

| Platform | Storage Method | Access Function | Key Details |
|----------|----------------|-----------------|-------------|
| Windows | PE Resource | `FindResource(RT_RCDATA, 27)` | Stored as resource ID 27 |
| macOS | Mach-O Section | `getsectiondata("payload", "payload")` | Custom section in binary |
| Linux/Unix | ELF Append | Memory mapping + size trailer | Appended to executable |

Sources: [nuitka/build/static_src/OnefileBootstrap.c:196-209](), [nuitka/build/static_src/OnefileBootstrap.c:184-194](), [nuitka/build/static_src/OnefileBootstrap.c:221-251]()

### Payload Structure

```mermaid
flowchart TD
    subgraph "Payload Header"
        Magic["Magic Bytes<br/>'KA' + Compression Flag"]
        CompFlag["Compression Flag<br/>'X' = None, 'Y' = ZSTD"]
    end
    
    subgraph "File Entries (Repeated)"
        Filename["Filename<br/>Null-terminated String"]
        FileFlags["File Flags<br/>Unix Permissions (Unix only)"]
        FileSize["File Size<br/>8-byte Integer"]
        FileChecksum["CRC32 Checksum<br/>4-byte Integer (Cached mode)"]
        FileData["File Data<br/>Raw or Compressed Bytes"]
    end
    
    subgraph "End Marker"
        EmptyFilename["Empty Filename<br/>Null byte = End of Archive"]
    end
    
    Magic --> CompFlag
    CompFlag --> Filename
    Filename --> FileFlags
    FileFlags --> FileSize
    FileSize --> FileChecksum
    FileChecksum --> FileData
    FileData --> Filename
    FileData -->|"Last File"| EmptyFilename
```

Sources: [nuitka/build/static_src/OnefileBootstrap.c:1128-1155](), [nuitka/build/static_src/OnefileBootstrap.c:390-406](), [nuitka/build/static_src/OnefileBootstrap.c:1164-1171]()

## Runtime Management

The bootstrap manages the application lifecycle through process creation, signal handling, and resource cleanup.

### Process Management

```mermaid
flowchart LR
    subgraph "Process Creation"
        ExpandPath["expandTemplatePathFilename()<br/>Resolve {TEMP}/{PID}/{TIME}"]
        LaunchChild["Create Child Process<br/>Windows: CreateProcess<br/>Unix: fork/exec"]
        SetEnvVars["Set Environment Variables<br/>NUITKA_ONEFILE_PARENT"]
    end
    
    subgraph "Signal Handling"
        RegisterHandlers["Register Signal Handlers<br/>ourConsoleCtrlHandler"]
        InterceptSignals["Intercept SIGINT/SIGTERM<br/>Forward to Child"]
        GracefulWait["Grace Period Wait<br/>_NUITKA_ONEFILE_CHILD_GRACE_TIME_INT"]
        ForceTerminate["Force Termination<br/>SIGKILL/TerminateProcess"]
    end
    
    subgraph "Cleanup Process"
        WaitChild["waitpid_timeout()<br/>Wait for Child Exit"]
        RemoveTempDir["removeDirectory()<br/>Delete Temporary Files"]
        ReleaseResources["Release System Resources<br/>File Handles, Memory Maps"]
    end
    
    ExpandPath --> LaunchChild
    LaunchChild --> SetEnvVars
    
    RegisterHandlers --> InterceptSignals
    InterceptSignals --> GracefulWait
    GracefulWait --> ForceTerminate
    
    WaitChild --> RemoveTempDir
    RemoveTempDir --> ReleaseResources
```

Sources: [nuitka/build/static_src/OnefileBootstrap.c:1086-1087](), [nuitka/build/static_src/OnefileBootstrap.c:1112-1120](), [nuitka/build/static_src/OnefileBootstrap.c:721-770]()

### Template Path Resolution

The bootstrap uses template paths to create unique temporary directories for each execution instance.

| Template Variable | Description | Example Value |
|------------------|-------------|---------------|
| `{TEMP}` | System temp directory | `/tmp` or `C:\Users\user\AppData\Local\Temp` |
| `{PID}` | Process ID or parent PID | `1234` |
| `{TIME}` | System timestamp | `132845123456789` |
| `{PROGRAM}` | Original executable path | `/usr/bin/myapp` |
| `{HOME}` | User home directory | `/home/user` or `C:\Users\user` |

Sources: [nuitka/build/static_src/HelpersFilesystemPaths.c:900-988](), [nuitka/build/static_src/OnefileBootstrap.c:1086-1087]()

## Configuration and Build-Time Options

Onefile behavior is controlled through compile-time definitions generated during the build process.

### Key Configuration Macros

| Macro | Purpose | Values |
|-------|---------|---------|
| `_NUITKA_ONEFILE_COMPRESSION_BOOL` | Enable ZSTD compression | 0 or 1 |
| `_NUITKA_ONEFILE_TEMP_BOOL` | Use temporary directory | 0 (cache) or 1 (temp) |
| `_NUITKA_ONEFILE_TEMP_SPEC` | Temp directory template | `"{TEMP}/onefile_{PID}_{TIME}"` |
| `_NUITKA_ONEFILE_CHILD_GRACE_TIME_INT` | Child termination timeout | Milliseconds (default: 5000) |
| `_NUITKA_ONEFILE_SPLASH_SCREEN` | Enable splash screen | Defined or undefined |

Sources: [nuitka/build/static_src/OnefileBootstrap.c:64-75](), [nuitka/build/static_src/OnefileBootstrap.c:77-96]()

### Optional Features

#### File Caching
When `_NUITKA_ONEFILE_TEMP_BOOL` is 0, files are cached based on CRC32 checksums to avoid re-extraction on subsequent runs.

```mermaid
flowchart LR
    FileEntry["File Entry in Payload"]
    ReadChecksum["readPayloadChecksumValue()<br/>Expected CRC32"]
    CalcChecksum["getFileCRC32()<br/>Existing File CRC32"]
    Compare["Compare Checksums"]
    CacheHit["Cache Hit<br/>Skip Extraction"]
    CacheMiss["Cache Miss<br/>Extract File"]
    
    FileEntry --> ReadChecksum
    FileEntry --> CalcChecksum
    ReadChecksum --> Compare
    CalcChecksum --> Compare
    Compare -->|"Match"| CacheHit
    Compare -->|"Mismatch"| CacheMiss
```

Sources: [nuitka/build/static_src/OnefileBootstrap.c:1217-1232](), [nuitka/build/static_src/HelpersFilesystemPaths.c:648-664]()

#### Compression Support
ZSTD compression reduces executable size at the cost of extraction time.

Sources: [nuitka/build/static_src/OnefileBootstrap.c:77-96](), [nuitka/build/static_src/OnefileBootstrap.c:254-281]()

#### Splash Screen
Windows-only feature that displays an image during extraction.

Sources: [nuitka/build/static_src/OnefileSplashScreen.cpp:199-239](), [nuitka/build/static_src/OnefileBootstrap.c:1092-1096]()

## Platform Differences

### Windows Implementation
- Uses PE resources for payload storage
- Implements console window management (`_NUITKA_ATTACH_CONSOLE_WINDOW`, `_NUITKA_HIDE_CONSOLE_WINDOW`)
- Advanced command-line argument escaping for child process
- Shell file operations for directory removal

Sources: [nuitka/build/static_src/OnefileBootstrap.c:196-209](), [nuitka/build/static_src/OnefileBootstrap.c:583-602]()

### Unix/Linux Implementation
- Memory-mapped file access to payload
- POSIX signal handling and process management
- Symbolic link support in payload
- File permission preservation

Sources: [nuitka/build/static_src/OnefileBootstrap.c:221-251](), [nuitka/build/static_src/OnefileBootstrap.c:1195-1210]()

### macOS Implementation
- Mach-O section-based payload storage
- Similar to Unix but with macOS-specific binary parsing

Sources: [nuitka/build/static_src/OnefileBootstrap.c:184-194]()

---

# Page: Post-Processing and Code Signing

# Post-Processing and Code Signing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nuitka/OutputDirectories.py](nuitka/OutputDirectories.py)
- [nuitka/PostProcessing.py](nuitka/PostProcessing.py)
- [nuitka/PythonFlavors.py](nuitka/PythonFlavors.py)
- [nuitka/freezer/IncludedDataFiles.py](nuitka/freezer/IncludedDataFiles.py)
- [nuitka/freezer/IncludedEntryPoints.py](nuitka/freezer/IncludedEntryPoints.py)
- [nuitka/freezer/Standalone.py](nuitka/freezer/Standalone.py)
- [nuitka/tools/scanning/DisplayPackageDLLs.py](nuitka/tools/scanning/DisplayPackageDLLs.py)
- [nuitka/tools/scanning/DisplayPackageData.py](nuitka/tools/scanning/DisplayPackageData.py)
- [nuitka/tree/ReformulationMultidist.py](nuitka/tree/ReformulationMultidist.py)
- [nuitka/utils/Execution.py](nuitka/utils/Execution.py)
- [nuitka/utils/FileOperations.py](nuitka/utils/FileOperations.py)
- [nuitka/utils/Images.py](nuitka/utils/Images.py)
- [nuitka/utils/MacOSApp.py](nuitka/utils/MacOSApp.py)
- [nuitka/utils/SharedLibraries.py](nuitka/utils/SharedLibraries.py)
- [nuitka/utils/Signing.py](nuitka/utils/Signing.py)
- [nuitka/utils/StaticLibraries.py](nuitka/utils/StaticLibraries.py)
- [nuitka/utils/Utils.py](nuitka/utils/Utils.py)
- [nuitka/utils/WindowsResources.py](nuitka/utils/WindowsResources.py)

</details>



## Purpose and Scope

This document covers the post-processing phase of Nuitka compilation, which occurs after the C compilation and linking stages are complete. Post-processing includes platform-specific tasks such as embedding resources, adjusting library paths, setting file permissions, and code signing. These steps ensure the final binary is properly configured for distribution and execution on the target platform.

For information about the build and compilation phases that precede post-processing, see [Build System and SCons Integration](#2.3). For details on packaging modes that utilize post-processing, see [Standalone Mode](#5.1) and [Onefile Mode](#5.2).

## Post-Processing Pipeline Overview

The post-processing pipeline executes different tasks based on the compilation mode (module, standalone, or onefile) and target platform. The main entry point is `executePostProcessing()` in [nuitka/PostProcessing.py:457-571]().

```mermaid
flowchart TD
    CompilationComplete["Compilation Complete<br/>(Binary Created)"]
    PostProcessing["executePostProcessing()<br/>PostProcessing.py"]
    
    CheckMode{"Check<br/>Compilation Mode"}
    
    WindowsResources["Windows Resource<br/>Processing"]
    MacOSAdjustments["macOS Library Path<br/>Adjustments"]
    PermissionFixes["Permission Fixes"]
    AndroidCleanup["Android Header<br/>Cleanup"]
    ScriptGeneration["Execution Script<br/>Generation"]
    AppBundleCreation["App Bundle<br/>Creation"]
    
    CheckPlatform{"Platform?"}
    
    WindowsManifest["Add/Modify Manifest<br/>executePostProcessingResources()"]
    WindowsIcons["Embed Icon Resources<br/>_addWindowsIconFromIcons()"]
    WindowsVersion["Add Version Info<br/>addVersionInfoResource()"]
    WindowsBlob["Attach Constant Blob<br/>addResourceToFile()"]
    
    MacOSRPATH["Set libpython RPATH<br/>callInstallNameTool()"]
    MacOSSign["Code Signing<br/>addMacOSCodeSignature()"]
    MacOSPlist["Create Info.plist<br/>createPlistInfoFile()"]
    
    FinalBinary["Final Distributable<br/>Binary"]
    
    CompilationComplete --> PostProcessing
    PostProcessing --> CheckMode
    
    CheckMode -->|Windows| WindowsResources
    CheckMode -->|macOS| MacOSAdjustments
    CheckMode -->|All Platforms| PermissionFixes
    
    WindowsResources --> WindowsManifest
    WindowsManifest --> WindowsIcons
    WindowsIcons --> WindowsVersion
    WindowsVersion --> WindowsBlob
    WindowsBlob --> CheckPlatform
    
    MacOSAdjustments --> MacOSRPATH
    MacOSRPATH --> CheckPlatform
    
    CheckPlatform -->|Android Linux| AndroidCleanup
    CheckPlatform -->|macOS Bundle| AppBundleCreation
    CheckPlatform --> PermissionFixes
    
    AppBundleCreation --> MacOSPlist
    MacOSPlist --> MacOSSign
    MacOSSign --> PermissionFixes
    
    PermissionFixes --> ScriptGeneration
    ScriptGeneration --> FinalBinary
```

**Sources:** [nuitka/PostProcessing.py:457-571](), [nuitka/freezer/Standalone.py:184-242](), [nuitka/freezer/Onefile.py:191-274]()

## Core Post-Processing Functions

The main coordination functions handle platform detection and dispatch to specialized handlers:

| Function | File | Purpose |
|----------|------|---------|
| `executePostProcessing()` | [PostProcessing.py:457]() | Main entry point for post-processing |
| `executePostProcessingResources()` | [PostProcessing.py:313]() | Windows resource embedding |
| `addMacOSCodeSignature()` | [Signing.py:93]() | macOS code signing |
| `createPlistInfoFile()` | [MacOSApp.py:49]() | macOS Info.plist creation |
| `callInstallNameTool()` | [SharedLibraries.py:562]() | macOS library path adjustment |
| `setSharedLibraryRPATH()` | [SharedLibraries.py:540]() | RPATH configuration |

**Sources:** [nuitka/PostProcessing.py:1-571](), [nuitka/utils/Signing.py:1-180](), [nuitka/utils/MacOSApp.py:1-181]()

## Windows Resource Post-Processing

### Resource Embedding Pipeline

Windows executables require embedding various resources including icons, version information, manifests, and data blobs. The system uses Windows API functions through `ctypes` to manipulate PE resources.

```mermaid
flowchart LR
    ResultBinary["result_filename"]
    
    OpenHandle["_openFileWindowsResources()<br/>BeginUpdateResourceW()"]
    
    AddManifest["Manifest<br/>RT_MANIFEST (24)"]
    AddIcons["Icons<br/>RT_ICON (3)<br/>RT_GROUP_ICON (14)"]
    AddVersion["Version Info<br/>RT_VERSION (16)"]
    AddBlob["Constant Blob<br/>RT_RCDATA (10)"]
    
    UpdateResource["_updateWindowsResource()<br/>UpdateResourceA()"]
    
    CloseHandle["_closeFileWindowsResources()<br/>EndUpdateResourceA()"]
    
    FinalBinary["Updated Binary"]
    
    ResultBinary --> OpenHandle
    OpenHandle --> AddManifest
    AddManifest --> AddIcons
    AddIcons --> AddVersion
    AddVersion --> AddBlob
    
    AddManifest -.-> UpdateResource
    AddIcons -.-> UpdateResource
    AddVersion -.-> UpdateResource
    AddBlob -.-> UpdateResource
    
    UpdateResource --> CloseHandle
    CloseHandle --> FinalBinary
```

**Sources:** [nuitka/utils/WindowsResources.py:149-210](), [nuitka/PostProcessing.py:313-377]()

### Windows Resource Type Constants

The following resource type constants are defined in [WindowsResources.py:26-35]():

| Constant | Value | Purpose |
|----------|-------|---------|
| `RT_MANIFEST` | 24 | Application manifest (UAC, dependencies) |
| `RT_VERSION` | 16 | Version information structure |
| `RT_RCDATA` | 10 | Raw data (constant blob, splash screen) |
| `RT_GROUP_ICON` | 14 | Icon group descriptor |
| `RT_ICON` | 3 | Individual icon images |

### Icon Resource Handling

Icon embedding supports multiple icon sizes and formats through a two-stage process:

```mermaid
flowchart TD
    IconSpec["Icon Specification<br/>--windows-icon-from-ico"]
    
    CheckFormat{"File Format?"}
    ConvertICO["convertImageToIconFormat()<br/>Images.py"]
    LoadICO["Load .ico File"]
    
    ParseHeader["Parse IconDirectoryHeader<br/>readFromFile()"]
    ParseEntries["Parse IconDirectoryEntry<br/>for each icon size"]
    
    CreateGroup["Create RT_GROUP_ICON<br/>IconGroupDirectoryEntry"]
    ExtractImages["Extract Raw Image Data"]
    
    AddGroupResource["addResourceToFile()<br/>RT_GROUP_ICON, res_name=icon_group"]
    AddImageResources["addResourceToFile()<br/>RT_ICON, res_name=image_id"]
    
    IconSpec --> CheckFormat
    CheckFormat -->|Not .ico| ConvertICO
    CheckFormat -->|.ico| LoadICO
    ConvertICO --> LoadICO
    
    LoadICO --> ParseHeader
    ParseHeader --> ParseEntries
    ParseEntries --> CreateGroup
    ParseEntries --> ExtractImages
    
    CreateGroup --> AddGroupResource
    ExtractImages --> AddImageResources
```

**Sources:** [nuitka/PostProcessing.py:103-212](), [nuitka/utils/WindowsResources.py:1-923]()

Key data structures for icon handling [PostProcessing.py:57-92]():

- **`IconDirectoryHeader`**: Contains icon count and type
- **`IconDirectoryEntry`**: Describes individual icon properties (width, height, bit depth)
- **`IconGroupDirectoryEntry`**: Maps to Windows resource format with resource ID

### Version Information Resource

Version information is structured data embedded using `addVersionInfoResource()`:

```mermaid
graph TD
    VersionOptions["Version Options<br/>--product-version<br/>--file-version<br/>--company-name"]
    
    CreateStructure["Build VsFixedFileInfo<br/>VsFixedFileInfoStructure"]
    StringInfo["Build StringFileInfo<br/>StringTable entries"]
    VarInfo["Build VarFileInfo<br/>Translation info"]
    
    Serialize["convertStructureToBytes()"]
    EmbedResource["addResourceToFile()<br/>RT_VERSION"]
    
    VersionOptions --> CreateStructure
    VersionOptions --> StringInfo
    CreateStructure --> Serialize
    StringInfo --> Serialize
    VarInfo --> Serialize
    Serialize --> EmbedResource
```

**Sources:** [nuitka/utils/WindowsResources.py:401-578](), [nuitka/PostProcessing.py:329-342]()

### Manifest Handling

Application manifests control UAC elevation, DLL dependencies, and compatibility settings:

```mermaid
flowchart LR
    GetManifest["getDefaultWindowsExecutableManifest()<br/>or from CPython"]
    
    CheckUAC{"UAC Options?"}
    AddAdminUAC["manifest.addUacAdmin()"]
    AddUIAccess["manifest.addUacUiAccess()"]
    
    EmbedManifest["manifest.addResourceToFile()"]
    
    GetManifest --> CheckUAC
    CheckUAC -->|--windows-uac-admin| AddAdminUAC
    CheckUAC -->|--windows-uac-uiaccess| AddUIAccess
    AddAdminUAC --> EmbedManifest
    AddUIAccess --> EmbedManifest
    CheckUAC -->|No flags| EmbedManifest
```

**Sources:** [nuitka/PostProcessing.py:318-327](), [nuitka/utils/WindowsResources.py:579-923]()

For Python 2 executables, the manifest is copied from the CPython binary to ensure correct MSVC runtime loading [PostProcessing.py:468-474]().

## macOS-Specific Post-Processing

### Code Signing Infrastructure

macOS requires code signing for distribution and notarization. The signing process uses Apple's `codesign` and `security` tools:

```mermaid
flowchart TD
    SigningTrigger["Code Signing Required"]
    
    CheckIdentity{"Signing Identity"}
    AutoDetect["detectMacIdentity()<br/>security find-identity"]
    UseProvided["Use --macos-sign-identity"]
    
    CheckCertFile{"Certificate File?"}
    UnlockKeychain["security unlock-keychain<br/>with password"]
    
    CreateEntitlements["createEntitlementsInfoFile()<br/>for protected resources"]
    
    BuildCommand["Build codesign command:<br/>--force --deep<br/>--preserve-metadata"]
    
    AddIdentity["Add -s identity"]
    AddEntitlements["Add --entitlements"]
    AddRuntime["Add --options=runtime<br/>for notarization"]
    AddBundleID["Add -i bundle_id"]
    
    ExecuteCodesign["executeToolChecked()<br/>/usr/bin/codesign"]
    
    SignedBinary["Code Signed Binary"]
    
    SigningTrigger --> CheckIdentity
    CheckIdentity -->|auto| AutoDetect
    CheckIdentity -->|specified| UseProvided
    
    AutoDetect --> CheckCertFile
    UseProvided --> CheckCertFile
    
    CheckCertFile -->|Yes| UnlockKeychain
    CheckCertFile -->|No| CreateEntitlements
    UnlockKeychain --> CreateEntitlements
    
    CreateEntitlements --> BuildCommand
    BuildCommand --> AddIdentity
    AddIdentity --> AddEntitlements
    AddEntitlements --> AddRuntime
    AddRuntime --> AddBundleID
    AddBundleID --> ExecuteCodesign
    ExecuteCodesign --> SignedBinary
```

**Sources:** [nuitka/utils/Signing.py:93-167](), [nuitka/freezer/Standalone.py:306-316]()

### Signing Identity Detection

The `detectMacIdentity()` function automatically discovers available signing certificates [Signing.py:55-90]():

1. Executes `security find-identity` to list certificates
2. Verifies exactly one valid identity exists
3. Extracts the hash and name for logging
4. Returns the identity hash for `codesign`

### macOS Library Path Adjustments

Compiled binaries on macOS require proper library paths set using `install_name_tool`:

```mermaid
flowchart TD
    Binary["Compiled Binary<br/>result_filename"]
    
    DetectDeps["parseOtoolListingOutput()<br/>getOtoolDependencyOutput()"]
    FindLibPython["Search for libpython<br/>in dependencies"]
    
    CheckPath{"Library<br/>Path Exists?"}
    
    UsePrefix["Use sys.prefix/lib<br/>as fallback"]
    UseDetected["Use detected path"]
    
    CallTool["callInstallNameTool():<br/>-change old_path new_path<br/>-add_rpath lib_path"]
    
    UpdatedBinary["Binary with<br/>Correct Paths"]
    
    Binary --> DetectDeps
    DetectDeps --> FindLibPython
    FindLibPython --> CheckPath
    
    CheckPath -->|No| UsePrefix
    CheckPath -->|Yes| UseDetected
    
    UsePrefix --> CallTool
    UseDetected --> CallTool
    CallTool --> UpdatedBinary
```

**Sources:** [nuitka/PostProcessing.py:495-535](), [nuitka/utils/SharedLibraries.py:562-607]()

The `callInstallNameTool()` function [SharedLibraries.py:562-607]() accepts:
- **mapping**: List of (old_path, new_path) tuples to change
- **id_path**: Library identification path
- **rpath**: Runtime search path to add

### macOS App Bundle Creation

For standalone distributions, Nuitka creates proper `.app` bundles with `Info.plist` files:

```mermaid
graph TD
    CreateBundle["Create .app Bundle<br/>Contents/MacOS/"]
    
    BuildPlistData["Build OrderedDict:<br/>CFBundleDisplayName<br/>CFBundleExecutable<br/>CFBundleIdentifier<br/>CFBundleVersion"]
    
    CheckIcon{"Icon<br/>Specified?"}
    ConvertIcon["convertImageToIconFormat()<br/>to .icns"]
    CopyIcon["Copy to<br/>Contents/Resources/"]
    AddIconKey["CFBundleIconFile"]
    
    CheckMode{"Bundle<br/>Mode?"}
    SetBackgroundOnly["LSBackgroundOnly = True"]
    SetUIElement["LSUIElement = True"]
    SetHighRes["NSHighResolutionCapable = True"]
    
    AddProtectedAccess["Add NSxxxUsageDescription<br/>for protected resources"]
    
    WritePlist["_writePlist()<br/>plistlib.dumps()"]
    
    CreateBundle --> BuildPlistData
    BuildPlistData --> CheckIcon
    
    CheckIcon -->|Yes| ConvertIcon
    CheckIcon -->|No| CheckMode
    ConvertIcon --> CopyIcon
    CopyIcon --> AddIconKey
    AddIconKey --> CheckMode
    
    CheckMode -->|Background App| SetBackgroundOnly
    CheckMode -->|UI Element| SetUIElement
    CheckMode -->|Normal| SetHighRes
    
    SetBackgroundOnly --> AddProtectedAccess
    SetUIElement --> AddProtectedAccess
    SetHighRes --> AddProtectedAccess
    
    AddProtectedAccess --> WritePlist
```

**Sources:** [nuitka/utils/MacOSApp.py:49-181](), [nuitka/PostProcessing.py:537-538]()

Protected resource access requires usage description strings in the plist [MacOSApp.py:134-154]():

- **NSCameraUsageDescription**: Camera access
- **NSMicrophoneUsageDescription**: Microphone access
- **NSCalendarsUsageDescription**: Calendar access
- etc.

## Linux and POSIX Post-Processing

### RPATH Configuration

Linux and BSD systems use `RPATH` to locate shared libraries at runtime. Nuitka sets `RPATH` using `patchelf`:

```mermaid
flowchart TD
    Binary["Compiled Binary/DLL"]
    
    CheckPlatform{"Platform?"}
    
    LinuxSetRPATH["setSharedLibraryRPATH()<br/>patchelf"]
    MacOSSetRPATH["setSharedLibraryRPATH()<br/>install_name_tool"]
    
    CalculateRPATH["Calculate RPATH:<br/>$ORIGIN<br/>$ORIGIN/..<br/>$ORIGIN/../.."]
    
    PreserveOriginal["Preserve Original<br/>RPATH Elements"]
    
    ExecutePatchelf["executeToolChecked():<br/>patchelf --force-rpath<br/>--set-rpath"]
    
    VerifyRPATH["getSharedLibraryRPATHs()<br/>Verify Update"]
    
    Binary --> CheckPlatform
    CheckPlatform -->|Linux/BSD| LinuxSetRPATH
    CheckPlatform -->|macOS| MacOSSetRPATH
    
    LinuxSetRPATH --> CalculateRPATH
    MacOSSetRPATH --> CalculateRPATH
    
    CalculateRPATH --> PreserveOriginal
    PreserveOriginal --> ExecutePatchelf
    ExecutePatchelf --> VerifyRPATH
```

**Sources:** [nuitka/utils/SharedLibraries.py:495-560](), [nuitka/freezer/Standalone.py:204-207]()

For standalone distributions, the RPATH calculation in `copyDllFile()` [SharedLibraries.py:783-844]() creates multiple `$ORIGIN` entries to handle nested directory structures:

```python
# Calculate RPATH for nested paths
count = dest_path.count(os.path.sep)
rpaths = OrderedSet(
    os.path.join("$ORIGIN", *([".."] * c)) 
    for c in range(count, -1, -1)
)
```

### Android-Specific Cleanup

Android requires special header cleanup using `termux-elf-cleaner` [SharedLibraries.py:931-950]():

```mermaid
flowchart LR
    AndroidBinary["Android Binary"]
    ShrinkRPATH["patchelf --shrink-rpath<br/>Convert DT_RPATH to DT_RUNPATH"]
    CleanHeaders["termux-elf-cleaner --quiet<br/>Remove unsupported headers"]
    CleanedBinary["Android-Compatible Binary"]
    
    AndroidBinary --> ShrinkRPATH
    ShrinkRPATH --> CleanHeaders
    CleanHeaders --> CleanedBinary
```

This is called from `executePostProcessing()` [PostProcessing.py:554-555]() and from the onefile bootstrap process [Onefile.py:231-232]().

**Sources:** [nuitka/utils/SharedLibraries.py:931-950](), [nuitka/PostProcessing.py:554-555]()

## Standalone Distribution Post-Processing

### DLL Path Fixup Process

For standalone mode, all copied DLLs need path adjustments to work from the distribution folder:

```mermaid
flowchart TD
    CopyComplete["All DLLs Copied<br/>to dist folder"]
    
    MacOSFixup["fixupBinaryDLLPathsMacOS()<br/>for each binary"]
    
    SetMainRPATH["setSharedLibraryRPATH()<br/>main binary to $ORIGIN"]
    
    IterateDLLs["For each DLL<br/>in standalone_entry_points"]
    
    CopyDLL["copyDllFile()"]
    
    CheckMacOS{"macOS?"}
    FixupDLL["fixupBinaryDLLPathsMacOS()"]
    
    PluginHook["Plugins.onCopiedDLLs()"]
    
    DistComplete["Distribution Ready"]
    
    CopyComplete --> MacOSFixup
    MacOSFixup --> SetMainRPATH
    SetMainRPATH --> IterateDLLs
    
    IterateDLLs --> CopyDLL
    CopyDLL --> CheckMacOS
    
    CheckMacOS -->|Yes| FixupDLL
    CheckMacOS -->|No| PluginHook
    FixupDLL --> PluginHook
    
    PluginHook --> DistComplete
```

**Sources:** [nuitka/freezer/Standalone.py:184-242]()

### macOS Distribution Signing

For macOS standalone distributions, especially app bundles, signing requires special handling of non-signable directories:

The `signDistributionMacOS()` function [Standalone.py:245-316]() handles:

1. **Directory symlink creation**: Moves directories with `.` in their names (non-signable) to `Contents/Resources/` and creates symlinks
2. **Path translation tracking**: Maintains translation mappings for moved directories
3. **Comprehensive signing**: Signs all binaries, DLLs, and data files with the adjusted paths

```mermaid
flowchart TD
    DistReady["Distribution Ready"]
    
    CheckAppBundle{"App Bundle?"}
    
    ScanDataFiles["Scan Data Files<br/>for non-signable dirs"]
    MoveToResources["Move to Contents/Resources/<br/>Create symlinks in MacOS/"]
    TrackTranslations["Track path translations"]
    
    CollectFiles["Collect all files:<br/>binaries + DLLs + data"]
    TranslatePaths["Apply path translations"]
    
    SignAll["addMacOSCodeSignature()<br/>all translated paths"]
    
    SignedDist["Signed Distribution"]
    
    DistReady --> CheckAppBundle
    CheckAppBundle -->|Yes| ScanDataFiles
    CheckAppBundle -->|No| CollectFiles
    
    ScanDataFiles --> MoveToResources
    MoveToResources --> TrackTranslations
    TrackTranslations --> CollectFiles
    
    CollectFiles --> TranslatePaths
    TranslatePaths --> SignAll
    SignAll --> SignedDist
```

**Sources:** [nuitka/freezer/Standalone.py:245-316]()

## Onefile Mode Post-Processing

Onefile mode requires building a bootstrap binary and attaching the compressed payload. Post-processing occurs in two phases:

### Onefile Bootstrap Post-Processing

```mermaid
flowchart TD
    BootstrapBuilt["Bootstrap Binary Built<br/>via Scons"]
    
    CheckPlatform{"Platform?"}
    
    WindowsResources["executePostProcessingResources()<br/>Add manifest, version info"]
    AndroidCleanup["cleanupHeaderForAndroid()"]
    
    PluginHook["Plugins.onBootstrapBinary()"]
    
    CheckMacOS{"macOS?"}
    MacOSSign["addMacOSCodeSignature()"]
    
    AttachPayload["Attach Payload:<br/>Windows: as RT_RCDATA resource<br/>Other: Append to binary"]
    
    FinalOnefile["Final Onefile Binary"]
    
    BootstrapBuilt --> CheckPlatform
    
    CheckPlatform -->|Windows| WindowsResources
    CheckPlatform -->|Android| AndroidCleanup
    CheckPlatform -->|Other| PluginHook
    
    WindowsResources --> PluginHook
    AndroidCleanup --> PluginHook
    
    PluginHook --> CheckMacOS
    CheckMacOS -->|Yes| MacOSSign
    CheckMacOS -->|No| AttachPayload
    MacOSSign --> AttachPayload
    
    AttachPayload --> FinalOnefile
```

**Sources:** [nuitka/freezer/Onefile.py:191-274](), [nuitka/PostProcessing.py:313-377]()

### Payload Attachment Methods

The payload attachment differs by platform [Onefile.py:240-260]():

| Platform | Method | Implementation |
|----------|--------|----------------|
| macOS | Embedded during build | Payload file read by bootstrap C code |
| Windows | RT_RCDATA resource | `addResourceToFile()` with resource ID 27 |
| Linux/BSD | Appended to binary | Compressor writes directly to bootstrap |

On Windows, the payload is first written to a temporary file, then embedded as a resource [Onefile.py:252-260]():

```python
addResourceToFile(
    target_filename=onefile_output_filename,
    data=getFileContents(onefile_payload_filename, mode="rb"),
    resource_kind=RT_RCDATA,
    lang_id=0,
    res_name=27,
    logger=postprocessing_logger,
)
```

**Sources:** [nuitka/freezer/Onefile.py:240-260]()

## Cross-Platform Permission Management

### File Permission Adjustments

Post-processing includes setting appropriate file permissions:

```mermaid
flowchart LR
    CheckType{"Binary Type?"}
    
    Module["Module (.pyd/.so)"]
    Executable["Executable"]
    ScriptFile["Script File (.sh/.cmd)"]
    
    RemoveExec["removeFileExecutablePermission()"]
    EnsureExec["addFileExecutablePermission()"]
    PlatformExec["Windows: Not needed<br/>POSIX: Add +x"]
    
    Final["Correct Permissions"]
    
    CheckType -->|Module| Module
    CheckType -->|Executable| Executable
    CheckType -->|Script| ScriptFile
    
    Module --> RemoveExec
    Executable --> EnsureExec
    ScriptFile --> PlatformExec
    
    RemoveExec --> Final
    EnsureExec --> Final
    PlatformExec --> Final
```

**Sources:** [nuitka/PostProcessing.py:541-559](), [nuitka/utils/FileOperations.py:966-984]()

Key permission functions:
- **`addFileExecutablePermission()`** [FileOperations.py:976-983](): Sets execute bits (user, group, other)
- **`removeFileExecutablePermission()`** [FileOperations.py:966-974](): Clears execute bits
- Applied to modules [PostProcessing.py:542-543](), executables, and generated scripts [PostProcessing.py:309-310]()

## Execution Script Generation

For non-standalone builds or when debugging, Nuitka can generate wrapper scripts that set up the environment:

```mermaid
flowchart TD
    CheckOption{"shallCreateScriptFile<br/>ForExecution()?"}
    
    DetectPrefix["Detect sys.prefix<br/>and Python DLL path"]
    
    CheckPlatform{"Platform?"}
    
    CreateBatch["Create .cmd script:<br/>set PATH, PYTHONHOME<br/>set NUITKA_PYTHONPATH"]
    
    CreateShell["Create .sh script:<br/>export PYTHONHOME<br/>export PYTHONPATH"]
    
    AddDebugger["Add debugger wrapper<br/>if --debugger specified"]
    
    WriteScript["putTextFileContents()"]
    SetExecutable["addFileExecutablePermission()<br/>on POSIX"]
    
    CheckOption -->|Yes| DetectPrefix
    CheckOption -->|No| Done
    
    DetectPrefix --> CheckPlatform
    CheckPlatform -->|Windows| CreateBatch
    CheckPlatform -->|POSIX| CreateShell
    
    CreateBatch --> AddDebugger
    CreateShell --> AddDebugger
    
    AddDebugger --> WriteScript
    WriteScript --> SetExecutable
    SetExecutable --> Done["Script Created"]
```

**Sources:** [nuitka/PostProcessing.py:215-311]()

The script template for POSIX systems [PostProcessing.py:284-305]() includes:
- Detection of script path using `readlink -f`
- Setting `PYTHONHOME` to original prefix
- Setting `NUITKA_PYTHONPATH` and `PYTHONPATH`
- Optional debugger command wrapper
- Forwarding all arguments with `$@`

## Post-Processing Integration Points

Post-processing integrates with multiple Nuitka subsystems:

| Integration Point | File | Purpose |
|-------------------|------|---------|
| Plugin system | [PostProcessing.py:234-240]() | Allows plugins to customize resources |
| Onefile bootstrap | [Onefile.py:234]() | Post-process onefile bootstrap binary |
| Standalone distribution | [Standalone.py:184-316]() | Sign and adjust standalone output |
| Module compilation | [PostProcessing.py:542-563]() | Create .pyi stub files if requested |
| App bundle creation | [MacOSApp.py:49-181]() | Generate Info.plist and organize bundle |

**Sources:** [nuitka/PostProcessing.py:1-571](), [nuitka/freezer/Onefile.py:191-274](), [nuitka/freezer/Standalone.py:184-316]()

---

# Page: Runtime Implementation

# Runtime Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nuitka/build/include/nuitka/compiled_asyncgen.h](nuitka/build/include/nuitka/compiled_asyncgen.h)
- [nuitka/build/include/nuitka/compiled_cell.h](nuitka/build/include/nuitka/compiled_cell.h)
- [nuitka/build/include/nuitka/compiled_coroutine.h](nuitka/build/include/nuitka/compiled_coroutine.h)
- [nuitka/build/include/nuitka/compiled_frame.h](nuitka/build/include/nuitka/compiled_frame.h)
- [nuitka/build/include/nuitka/compiled_function.h](nuitka/build/include/nuitka/compiled_function.h)
- [nuitka/build/include/nuitka/compiled_generator.h](nuitka/build/include/nuitka/compiled_generator.h)
- [nuitka/build/include/nuitka/exceptions.h](nuitka/build/include/nuitka/exceptions.h)
- [nuitka/build/include/nuitka/helper/raising.h](nuitka/build/include/nuitka/helper/raising.h)
- [nuitka/build/include/nuitka/helpers.h](nuitka/build/include/nuitka/helpers.h)
- [nuitka/build/include/nuitka/importing.h](nuitka/build/include/nuitka/importing.h)
- [nuitka/build/include/nuitka/prelude.h](nuitka/build/include/nuitka/prelude.h)
- [nuitka/build/include/nuitka/threading.h](nuitka/build/include/nuitka/threading.h)
- [nuitka/build/include/nuitka/unfreezing.h](nuitka/build/include/nuitka/unfreezing.h)
- [nuitka/build/static_src/CompiledAsyncgenType.c](nuitka/build/static_src/CompiledAsyncgenType.c)
- [nuitka/build/static_src/CompiledCellType.c](nuitka/build/static_src/CompiledCellType.c)
- [nuitka/build/static_src/CompiledCodeHelpers.c](nuitka/build/static_src/CompiledCodeHelpers.c)
- [nuitka/build/static_src/CompiledCoroutineType.c](nuitka/build/static_src/CompiledCoroutineType.c)
- [nuitka/build/static_src/CompiledFrameType.c](nuitka/build/static_src/CompiledFrameType.c)
- [nuitka/build/static_src/CompiledFunctionType.c](nuitka/build/static_src/CompiledFunctionType.c)
- [nuitka/build/static_src/CompiledGeneratorType.c](nuitka/build/static_src/CompiledGeneratorType.c)
- [nuitka/build/static_src/CompiledGeneratorTypeUncompiledIntegration.c](nuitka/build/static_src/CompiledGeneratorTypeUncompiledIntegration.c)
- [nuitka/build/static_src/CompiledMethodType.c](nuitka/build/static_src/CompiledMethodType.c)
- [nuitka/build/static_src/HelpersBuiltin.c](nuitka/build/static_src/HelpersBuiltin.c)
- [nuitka/build/static_src/HelpersExceptions.c](nuitka/build/static_src/HelpersExceptions.c)
- [nuitka/build/static_src/HelpersImport.c](nuitka/build/static_src/HelpersImport.c)
- [nuitka/build/static_src/HelpersRaising.c](nuitka/build/static_src/HelpersRaising.c)
- [nuitka/build/static_src/InspectPatcher.c](nuitka/build/static_src/InspectPatcher.c)
- [nuitka/build/static_src/MainProgram.c](nuitka/build/static_src/MainProgram.c)
- [nuitka/build/static_src/MetaPathBasedLoader.c](nuitka/build/static_src/MetaPathBasedLoader.c)
- [nuitka/code_generation/LoaderCodes.py](nuitka/code_generation/LoaderCodes.py)
- [nuitka/code_generation/templates/CodeTemplatesModules.py](nuitka/code_generation/templates/CodeTemplatesModules.py)
- [nuitka/plugins/standard/DillPlugin.py](nuitka/plugins/standard/DillPlugin.py)
- [nuitka/plugins/standard/DillPlugin/DillPlugin.c](nuitka/plugins/standard/DillPlugin/DillPlugin.c)
- [nuitka/plugins/standard/DillPlugin/cloudpickle-postLoad.py](nuitka/plugins/standard/DillPlugin/cloudpickle-postLoad.py)
- [nuitka/plugins/standard/DillPlugin/dill-postLoad.py](nuitka/plugins/standard/DillPlugin/dill-postLoad.py)

</details>



Nuitka's C-based runtime system executes compiled Python code while maintaining full Python compatibility. The runtime provides the foundational infrastructure that bridges compiled code with the Python interpreter environment, implementing Python's object model, exception handling, and built-in operations in optimized C code.

## Runtime System Architecture

The runtime system is organized into three main subsystems that work together to execute compiled Python programs:

```mermaid
flowchart TD
    subgraph "Main Program & Bootstrap"
        MainProgram[MainProgram.c]
        PythonInit["Nuitka_Py_Initialize"]
        ArgumentProcessing["setCommandLineParameters"]
        MainExecution["EXECUTE_MAIN_MODULE"]
        ExitHandling["HANDLE_PROGRAM_EXIT"]
    end
    
    subgraph "Compiled Object Model"
        CompiledFunction["Nuitka_FunctionObject"]
        CompiledGenerator["Nuitka_GeneratorObject"] 
        CompiledCoroutine["Nuitka_CoroutineObject"]
        CompiledFrame["Nuitka_FrameObject"]
        CompiledCell["Nuitka_CellObject"]
        CompiledMethod["Nuitka_MethodObject"]
    end
    
    subgraph "Runtime Helpers & Operations"
        CodeHelpers["CompiledCodeHelpers.c"]
        BuiltinOps["BUILTIN_* functions"]
        PrintSystem["PRINT_* functions"]
        ExceptionHelpers["Exception handling"]
        MetaPathLoader["MetaPathBasedLoader"]
    end
    
    MainProgram --> PythonInit
    PythonInit --> ArgumentProcessing
    ArgumentProcessing --> MainExecution
    MainExecution --> ExitHandling
    
    MainExecution --> CompiledFunction
    CompiledFunction --> CompiledFrame
    CompiledFunction --> CompiledCell
    CompiledGenerator --> CompiledFrame
    CompiledCoroutine --> CompiledFrame
    
    CodeHelpers --> BuiltinOps
    CodeHelpers --> PrintSystem
    CodeHelpers --> ExceptionHelpers
    MetaPathLoader --> MainExecution
    
    CompiledFunction -.-> BuiltinOps
    CompiledFunction -.-> ExceptionHelpers
```

Sources: [nuitka/build/static_src/MainProgram.c:1-1200](), [nuitka/build/static_src/CompiledCodeHelpers.c:1-100](), [nuitka/build/static_src/MetaPathBasedLoader.c:1-50](), [nuitka/build/include/nuitka/prelude.h:1-50](), [nuitka/build/include/nuitka/helpers.h:1-100]()


## Exception Handling

Nuitka implements Python's exception handling model in C, allowing for the same try/except/finally semantics as CPython.

```mermaid
flowchart TD
    subgraph "Exception Handling Flow"
        TryBlock["Try Block"]
        Catch["Catch Exception"]
        Finally["Finally Block"]
        Raise["Raise Exception"]
        
        TryBlock -->|"Exception Occurs"| Catch
        TryBlock -->|"No Exception"| Finally
        Catch --> Finally
        Finally -->|"Has Pending Exception"| Raise
    end
    
    subgraph "Exception State Management"
        FetchExc["FETCH_ERROR_OCCURRED"]
        StoreExc["STORE_ERROR_OCCURRED"]
        ClearExc["CLEAR_ERROR_OCCURRED"]
        RestoreExc["RESTORE_ERROR_OCCURRED"]
        
        FetchExc --> StoreExc
        StoreExc --> ClearExc
        ClearExc --> RestoreExc
    end
    
    TryBlock -.-> FetchExc
    Catch -.-> StoreExc
    Raise -.-> RestoreExc
```

Key components:
- **Exception state preservation**: Functions to save/restore the current exception state
- **Exception normalization**: Ensuring exceptions are in the correct format
- **Exception propagation**: Mechanism for propagating exceptions up the call stack
- **Integration with Python's exception API**: Compatibility with Python's exception handling

Sources: [nuitka/build/include/nuitka/exceptions.h](), [nuitka/build/static_src/HelpersExceptions.c](), [nuitka/build/static_src/HelpersRaising.c](), [nuitka/build/include/nuitka/helper/raising.h]()

## Module Loading System

Nuitka implements a custom module loading system compatible with Python's import machinery, using the meta path mechanism (PEP 302).

```mermaid
flowchart TD
    ImportStatement["import statement"] --> SysMetaPath["sys.meta_path"]
    SysMetaPath --> NuitkaLoader["Nuitka_Loader"]
    
    NuitkaLoader -->|"find_module"| FindModule["Find Module Entry"]
    FindModule -->|"Found"| LoadModule["Load Module"]
    FindModule -->|"Not Found"| StandardImport["Standard Python Import"]
    
    LoadModule -->|"Compiled Module"| ExecuteCode["Execute Code"]
    LoadModule -->|"Extension Module"| LoadShared["Load Shared Library"]
    LoadModule -->|"Bytecode"| ExecuteBytecode["Execute Bytecode"]
    
    ExecuteCode --> RegisterModule["Register in sys.modules"]
    LoadShared --> RegisterModule
    ExecuteBytecode --> RegisterModule
```

Key features:
- **Meta path loader**: Implementation of the import hooks interface
- **Lookup tables**: Efficient mapping of module names to implementations
- **Standalone support**: Special handling for standalone application mode
- **Extension module loading**: Dynamic loading of compiled extension modules

Sources: [nuitka/build/static_src/MetaPathBasedLoader.c](), [nuitka/build/include/nuitka/importing.h](), [nuitka/build/static_src/HelpersImport.c](), [nuitka/build/include/nuitka/unfreezing.h]()

## Program Entry and Initialization

The main program entry point for Nuitka-compiled applications handles Python initialization, argument processing, and execution of the main module.

Key responsibilities:
- **Python interpreter initialization**: Setting up the Python environment
- **Command line argument processing**: Handling program arguments
- **Module execution**: Loading and executing the main module
- **Exit handling**: Clean termination and exit code management
- **Special handling**: Support for multiprocessing, Windows services, etc.

Sources: [nuitka/build/static_src/MainProgram.c:1-382]()

## CPython Integration

Nuitka provides seamless integration with CPython by implementing interfaces expected by CPython's C API and patching certain CPython functions to work with Nuitka's object model.

The `InspectPatcher` is a particularly important component that patches CPython's inspection functions to recognize and correctly report information about Nuitka's compiled objects:

```mermaid
flowchart TD
    subgraph "Inspect Module Patching"
        Original["Original CPython Functions"]
        Patched["Patched Versions"]
        
        Original -->|"Replace"| Patched
        
        Patched -->|"getgeneratorstate"| HandleGenerator["Handle Nuitka_GeneratorObject"]
        Patched -->|"getcoroutinestate"| HandleCoroutine["Handle Nuitka_CoroutineObject"]
        Patched -->|"getasyncgenstate"| HandleAsyncgen["Handle Nuitka_AsyncgenObject"]
        Patched -->|"isabstract"| HandleFunction["Handle Nuitka_FunctionObject"]
    end
```

Key integration points:
- **Object type compatibility**: Ensuring Nuitka objects behave like their CPython counterparts
- **Inspection function patching**: Modifying CPython's introspection tools to recognize Nuitka objects
- **C API compatibility**: Implementing the expected interfaces for C extension compatibility

Sources: [nuitka/build/static_src/InspectPatcher.c](), [nuitka/build/include/nuitka/prelude.h]()

## Helpers and Utilities

Nuitka's runtime includes numerous helpers for common operations that are required by compiled code:

| Helper Category | Purpose | Source Files |
|----------------|---------|--------------|
| Builtin Functions | Implementations of Python built-in functions | HelpersBuiltin.c |
| Exception Handling | Utilities for raising and handling exceptions | HelpersExceptions.c, HelpersRaising.c |
| Import Helpers | Utilities for importing modules | HelpersImport.c |
| Object Operations | Utilities for common object operations | Helper subdirectory files |
| Threading Support | Utilities for thread-safe operations | threading.h |

Sources: [nuitka/build/static_src/HelpersBuiltin.c](), [nuitka/build/static_src/HelpersExceptions.c](), [nuitka/build/static_src/HelpersRaising.c](), [nuitka/build/static_src/HelpersImport.c](), [nuitka/build/include/nuitka/threading.h]()

## Performance Considerations

Nuitka's runtime implementation is designed with performance in mind, using several strategies to improve execution speed:

1. **Direct C function calls**: Using function pointers instead of dynamic lookups
2. **Freelists**: Reusing common objects like cells and frames
3. **Custom object implementations**: Optimized versions of Python objects
4. **Reduced indirection**: Direct access to object attributes
5. **Reference counting optimization**: Careful management of reference counts

These optimizations allow Nuitka-compiled code to execute faster than CPython's interpreter while maintaining the same semantics and compatibility.

Sources: [nuitka/build/static_src/CompiledCellType.c:26-28](), [nuitka/build/static_src/CompiledFrameType.c:16-22]()

## Debug Support

For debugging purposes, Nuitka's runtime includes extensive debugging facilities that can be enabled at compile time:

1. **Reference counting debug**: Tracking allocation and deallocation of objects
2. **Frame state debug**: Tracking frame creation and deletion
3. **Generator/coroutine state debug**: Tracking state changes
4. **Exception debug**: Detailed logging of exception handling

These debug features can be enabled via compiler flags and are useful for diagnosing issues in Nuitka itself.

Sources: [nuitka/build/static_src/CompiledGeneratorType.c:20-23](), [nuitka/build/static_src/CompiledFrameType.c:10-14](), [nuitka/build/static_src/CompiledFunctionType.c:20-24]()

---

# Page: Main Program and Bootstrap

# Main Program and Bootstrap

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nuitka/build/include/nuitka/helpers.h](nuitka/build/include/nuitka/helpers.h)
- [nuitka/build/include/nuitka/importing.h](nuitka/build/include/nuitka/importing.h)
- [nuitka/build/include/nuitka/prelude.h](nuitka/build/include/nuitka/prelude.h)
- [nuitka/build/include/nuitka/threading.h](nuitka/build/include/nuitka/threading.h)
- [nuitka/build/include/nuitka/unfreezing.h](nuitka/build/include/nuitka/unfreezing.h)
- [nuitka/build/static_src/CompiledCodeHelpers.c](nuitka/build/static_src/CompiledCodeHelpers.c)
- [nuitka/build/static_src/HelpersBuiltin.c](nuitka/build/static_src/HelpersBuiltin.c)
- [nuitka/build/static_src/HelpersImport.c](nuitka/build/static_src/HelpersImport.c)
- [nuitka/build/static_src/MainProgram.c](nuitka/build/static_src/MainProgram.c)
- [nuitka/build/static_src/MetaPathBasedLoader.c](nuitka/build/static_src/MetaPathBasedLoader.c)
- [nuitka/code_generation/LoaderCodes.py](nuitka/code_generation/LoaderCodes.py)

</details>



This document covers Nuitka's main program entry point and bootstrap process, which initializes the Python runtime environment and executes the compiled program. This includes Python interpreter setup, environment configuration, module loading preparation, and main module execution.

For information about the compiled object model that gets initialized during bootstrap, see [Compiled Object Model](#6.2). For details about runtime helpers and optimizations, see [Runtime Helpers and Optimizations](#6.3).

## Bootstrap Overview

The Nuitka bootstrap process transforms a compiled binary from a C program into a functional Python runtime environment. The main entry point is the standard `main()` function in `MainProgram.c`, which orchestrates multiple initialization phases.

```mermaid
flowchart TD
    Start["main(argc, argv)"] --> ConvertArgs{"Python >= 3.0?"}
    ConvertArgs -->|Yes| ConvertWide["convertCommandLineParameters()<br/>Convert to wchar_t**"]
    ConvertArgs -->|No| DirectUse["Use char** directly"]
    
    ConvertWide --> StoreOrig["Store orig_argc, orig_argv"]
    DirectUse --> StoreOrig
    
    StoreOrig --> ParseArgs["setCommandLineParameters()"]
    ParseArgs --> CheckSpecial["Check Special Modes<br/>is_multiprocessing_fork<br/>is_joblib_popen_loky_*<br/>is_anyio_to_process"]
    CheckSpecial --> EnvSetup["Environment Setup"]
    
    EnvSetup --> StandaloneCheck{"_NUITKA_STANDALONE_MODE?"}
    StandaloneCheck -->|Yes| PrepStandalone["prepareStandaloneEnvironment()<br/>Modify PATH, PYTHONHOME<br/>SetDllDirectoryW()"]
    StandaloneCheck -->|No| SkipStandalone["Skip Standalone Setup"]
    
    PrepStandalone --> FrozenCheck{"_NUITKA_FROZEN > 0?"}
    SkipStandalone --> FrozenCheck
    FrozenCheck -->|Yes| PrepFrozen["prepareFrozenModules()<br/>Merge with PyImport_FrozenModules"]
    FrozenCheck -->|No| InitPython["Nuitka_Py_Initialize()"]
    PrepFrozen --> InitPython
    
    InitPython --> SetupRuntime["Runtime Object Setup<br/>_initCompiledCellType()<br/>_initCompiledFunctionType()<br/>_initCompiledGeneratorType()<br/>_initCompiledMethodType()<br/>_initCompiledFrameType()"]
    SetupRuntime --> RestoreEnv{"Standalone Mode?"}
    RestoreEnv -->|Yes| RestoreStandalone["restoreStandaloneEnvironment()<br/>Restore PySys_SetPath()"]
    RestoreEnv -->|No| SetupHandles["setInputOutputHandles()"]
    RestoreStandalone --> SetupHandles
    
    SetupHandles --> SetupLoader["setupMetaPathBasedLoader()<br/>registerMetaPathBasedLoader()"]
    SetupLoader --> ExecuteMain["EXECUTE_MAIN_MODULE(tstate, NUITKA_MAIN_MODULE_NAME, NUITKA_MAIN_IS_PACKAGE_BOOL)"]
    ExecuteMain --> HandleExit["HANDLE_PROGRAM_EXIT(tstate)"]
    HandleExit --> Exit["Return exit_code"]
```

Sources: [nuitka/build/static_src/MainProgram.c:92-97](), [nuitka/build/static_src/MainProgram.c:1370-1548]()

## Program Entry and Command Line Processing

The `main()` function begins by converting command line arguments to the appropriate encoding (wide characters for Python 3), storing them in global variables `orig_argc` and `orig_argv` for later use by `Py_GetArgcArgv`. The `setCommandLineParameters()` function then inspects these arguments to detect special execution modes used by multiprocessing and parallel processing frameworks.

```mermaid
flowchart TD
    CommandLine["argc, argv"] --> ConvertCheck{"Python >= 3.0 && !_NUITKA_NATIVE_WCHAR_ARGV?"}
    ConvertCheck -->|Yes| Convert["convertCommandLineParameters()<br/>Py_DecodeLocale() or _Py_char2wchar()"]
    ConvertCheck -->|No| Direct["Use argv directly"]
    Convert --> Store["orig_argc = argc<br/>orig_argv = argv_copy"]
    Direct --> Store
    
    Store --> SetParams["setCommandLineParameters(argc, argv)"]
    SetParams --> ScanLoop["Iterate argv[1..argc]"]
    
    ScanLoop --> CheckMP["strcmp(argv[i], '--multiprocessing-fork') == 0"]
    ScanLoop --> CheckRT["strcmp(argv[i], '--multiprocessing-resource-tracker') == 0"]
    ScanLoop --> CheckJoblibC["argv[i] == '-c' &&<br/>contains 'joblib.externals.loky' pattern"]
    ScanLoop --> CheckJoblibM["argv[i] == '-m' &&<br/>argv[i+1] == 'joblib.externals.loky.backend.popen_loky_posix'"]
    ScanLoop --> CheckAnyio["argv[i] == '-m' &&<br/>argv[i+1] == 'anyio.to_process'"]
    
    CheckMP -->|Match| SetFork["is_multiprocessing_fork = true"]
    CheckRT -->|Match| SetRTArg["multiprocessing_resource_tracker_arg = atoi(argv[i+1])"]
    CheckJoblibC -->|Match Win32| SetJoblibWin["is_joblib_popen_loky_win32 = true<br/>Parse loky_joblib_pipe_handle_arg<br/>Parse loky_joblib_parent_pid_arg"]
    CheckJoblibC -->|Match POSIX| SetJoblibRT["loky_resource_tracker_arg = parsed_value"]
    CheckJoblibM -->|Match| SetJoblibPosix["is_joblib_popen_loky_posix = true"]
    CheckAnyio -->|Match| SetAnyio["is_anyio_to_process = true"]
    
    SetFork --> Continue["Continue Bootstrap"]
    SetRTArg --> Continue
    SetJoblibWin --> Continue
    SetJoblibRT --> Continue
    SetJoblibPosix --> Continue
    SetAnyio --> Continue
```

Global variables used for special modes:
- `is_multiprocessing_fork` - Standard multiprocessing fork indicator
- `multiprocessing_resource_tracker_arg` - File descriptor for resource tracker
- `is_joblib_popen_loky_win32` / `is_joblib_popen_loky_posix` - Joblib worker indicators
- `loky_joblib_pipe_handle_arg`, `loky_joblib_parent_pid_arg` - Loky worker parameters
- `loky_resource_tracker_arg` - Loky resource tracker file descriptor
- `is_anyio_to_process` - Anyio process pool worker indicator

Sources: [nuitka/build/static_src/MainProgram.c:92-97](), [nuitka/build/static_src/MainProgram.c:236-262](), [nuitka/build/static_src/MainProgram.c:429-558]()

## Python Interpreter Initialization

The `Nuitka_Py_Initialize()` function sets up the Python interpreter with Nuitka-specific configurations. For Python 3.8+, it uses the new `PyConfig` API; older versions use the simpler `Py_Initialize()`.

```mermaid
flowchart TD
    InitStart["Nuitka_Py_Initialize()"] --> InitAllocators{"Python > 3.5 && !_NUITKA_EXPERIMENTAL_DISABLE_ALLOCATORS?"}
    InitAllocators -->|Yes| SetupAlloc["initNuitkaAllocators()"]
    InitAllocators -->|No| CheckVersion
    SetupAlloc --> CheckVersion{"Python >= 3.8 && !_NUITKA_EXPERIMENTAL_OLD_PY_INITIALIZE?"}
    
    CheckVersion -->|No| OldInit["Py_Initialize()"]
    CheckVersion -->|Yes| NewInit["Modern PyConfig Init"]
    
    NewInit --> RuntimeInit["_PyRuntime_Initialize()"]
    RuntimeInit --> ConfigInit["PyConfig config<br/>_PyConfig_InitCompatConfig(&config)"]
    ConfigInit --> SetArgv["PyConfig_SetArgv(&config, orig_argc, orig_argv)"]
    
    SetArgv --> StandaloneConfig{"_NUITKA_STANDALONE_MODE?"}
    
    StandaloneConfig -->|Yes| SetPaths["binary_directory = getBinaryDirectoryWideChars(true)<br/>PyConfig_SetString(&config.executable, orig_argv[0])<br/>PyConfig_SetString(&config.prefix, binary_directory)<br/>PyConfig_SetString(&config.exec_prefix, binary_directory)<br/>PyConfig_SetString(&config.base_prefix, binary_directory)<br/>PyConfig_SetString(&config.base_exec_prefix, binary_directory)<br/>PyConfig_SetString(&config.home, binary_directory)<br/>PyConfig_SetString(&config.platlibdir, binary_directory)<br/>PyWideStringList_Append(&config.module_search_paths, binary_directory)<br/>config.module_search_paths_set = 1"]
    StandaloneConfig -->|No| DefaultPaths["Use Default Paths"]
    
    SetPaths --> CheckFrozen{"Python >= 3.11?"}
    DefaultPaths --> CheckFrozen
    
    CheckFrozen -->|Yes| DisableFrozen["config.use_frozen_modules = 0"]
    CheckFrozen -->|No| SetSignals["config.install_signal_handlers = 1"]
    DisableFrozen --> SetSignals
    
    SetSignals --> CheckSafePath{"Python >= 3.11 && SYSFLAG_SAFE_PATH == 1?"}
    CheckSafePath -->|Yes| SetSafePath["config.safe_path = 1"]
    CheckSafePath -->|No| InitFromConfig["Py_InitializeFromConfig(&config)"]
    SetSafePath --> InitFromConfig
    
    OldInit --> PostInit["Post-Initialization"]
    InitFromConfig --> PostInit
    
    PostInit --> StandalonePost{"Standalone Mode?"}
    StandalonePost -->|Yes| VerifyPaths["assert(wcscmp(config.exec_prefix, binary_directory) == 0)"]
    StandalonePost -->|No| InitComplete["Python Initialized"]
    VerifyPaths --> InitComplete
```

Configuration details:
- **Memory Allocators**: `initNuitkaAllocators()` sets up custom allocators for Python 3.5+
- **Standalone Paths**: All Python path variables point to `getBinaryDirectoryWideChars(true)`
- **Frozen Modules**: `config.use_frozen_modules = 0` prevents CPython frozen modules from loading
- **Module Search**: `module_search_paths` contains only the binary directory in standalone mode
- **Signal Handlers**: Enabled by default to support Ctrl+C and other signals

Sources: [nuitka/build/static_src/MainProgram.c:1044-1141](), [nuitka/build/static_src/HelpersAllocator.c:34-35]()

## Environment Setup for Standalone Mode

Standalone deployments require environment isolation to prevent the binary from using system Python installations or libraries. The `prepareStandaloneEnvironment()` function modifies environment variables before Python initialization, and `restoreStandaloneEnvironment()` corrects sys.path after initialization.

```mermaid
flowchart TD
    StandaloneCheck{"_NUITKA_STANDALONE_MODE?"} -->|Yes| SaveEnv["old_env_path = getEnvironmentVariable('PATH')<br/>old_env_pythonhome = getEnvironmentVariable('PYTHONHOME')"]
    
    SaveEnv --> IsolatePath["setEnvironmentVariable('PATH', '/')<br/>(Prevent system library loading)"]
    IsolatePath --> SetHome["setEnvironmentVariable('PYTHONHOME', binary_directory)"]
    
    SetHome --> CheckWin{"_WIN32?"}
    CheckWin -->|Yes| SetDLL["SetDllDirectoryW(getBinaryDirectoryWideChars(true))<br/>or SetDllDirectoryW(getDllDirectory())"]
    CheckWin -->|No| SetPyHome["Py_SetPythonHome(binary_directory)"]
    
    SetDLL --> CheckPyVersion{"Python < 3.7?"}
    SetPyHome --> CheckPyVersion
    CheckPyVersion -->|Yes| OldPath["Py_SetPythonHome(binary_directory)<br/>Py_SetPath(binary_directory)"]
    CheckPyVersion -->|No| NewPath["Python 3.7+ handles via PyConfig"]
    
    OldPath --> PrepComplete["prepareStandaloneEnvironment() Complete"]
    NewPath --> PrepComplete
    
    PrepComplete --> PyInit["Python Initializes"]
    PyInit --> RestoreCall["restoreStandaloneEnvironment()"]
    
    RestoreCall --> RestoreCheck{"Python < 3.7?"}
    RestoreCheck -->|Yes| RestorePath["PySys_SetPath(getBinaryDirectoryHostEncoded(true))<br/>Py_SetPath(getBinaryDirectoryWideChars(true))"]
    RestoreCheck -->|No| SkipRestore["Path already set via PyConfig"]
    
    RestorePath --> RestoreComplete["Standalone Environment Ready"]
    SkipRestore --> RestoreComplete
    
    StandaloneCheck -->|No| SkipSetup["Skip Standalone Setup"]
    SkipSetup --> RestoreComplete
```

Key functions and globals:
- **`old_env_path`, `old_env_pythonhome`**: Static globals to preserve original environment
- **`getBinaryDirectoryWideChars(true)`**: Returns the binary's directory as wide chars
- **`getBinaryDirectoryHostEncoded(true)`**: Returns the binary's directory in host encoding
- **`getDllDirectory()`**: DLL mode variant for Windows
- **`SetDllDirectoryW()`**: Windows API to control DLL search paths

Sources: [nuitka/build/static_src/MainProgram.c:144-192](), [nuitka/build/static_src/MainProgram.c:194-222]()

## Runtime Object Type Initialization

Before executing Python code, Nuitka initializes its specialized compiled object types that replace standard Python objects for better performance.

```mermaid
flowchart TD
    TypeInit["Runtime Type Initialization"] --> InitCell["_initCompiledCellType()"]
    InitCell --> InitGen["_initCompiledGeneratorType()"]
    InitGen --> InitFunc["_initCompiledFunctionType()"]
    InitFunc --> InitMethod["_initCompiledMethodType()"]
    InitMethod --> InitFrame["_initCompiledFrameType()"]
    InitFrame --> InitBuiltins["_initBuiltinTypeMethods()"]
    InitBuiltins --> TypesReady["Compiled Types Ready"]
    
    TypesReady --> SetupAllocators{"Python >= 3.5?"}
    SetupAllocators -->|Yes| InitAllocators["initNuitkaAllocators()"]
    SetupAllocators -->|No| SkipAllocators["Skip Allocator Setup"]
    
    InitAllocators --> Complete["Type System Ready"]
    SkipAllocators --> Complete
```

These specialized types provide:
- **Compiled Functions**: Faster function calls with direct C entry points
- **Compiled Generators**: Optimized generator/coroutine objects
- **Compiled Frames**: Lightweight frame objects for debugging
- **Compiled Cells**: Efficient closure variable storage
- **Custom Allocators**: Memory management optimizations for Python 3.5+

Sources: [nuitka/build/static_src/MainProgram.c:226-231](), [nuitka/build/static_src/CompiledCodeHelpers.c:17-31]()

## Input/Output Handle Configuration

The bootstrap process configures standard input/output streams to handle various deployment scenarios including GUI applications and redirected outputs.

```mermaid
flowchart TD
    IOSetup["setInputOutputHandles()"] --> CheckStdin["shallSetOutputHandleToNull('stdin')"]
    IOSetup --> CheckStdout["shallSetOutputHandleToNull('stdout')"]  
    IOSetup --> CheckStderr["shallSetOutputHandleToNull('stderr')"]
    
    CheckStdin -->|True| NullStdin["setStdinHandle(devnull)"]
    CheckStdout -->|True| NullStdout["setStdoutHandle(devnull)"]
    CheckStderr -->|True| NullStderr["setStderrHandle(devnull)"]
    
    CheckStdin -->|False| KeepStdin["Keep Default stdin"]
    CheckStdout -->|False| KeepStdout["Keep Default stdout"]
    CheckStderr -->|False| KeepStderr["Keep Default stderr"]
    
    NullStdin --> CheckForced{"Forced Redirects?"}
    KeepStdin --> CheckForced
    NullStdout --> CheckForced
    KeepStdout --> CheckForced
    NullStderr --> CheckForced
    KeepStderr --> CheckForced
    
    CheckForced -->|NUITKA_FORCED_STDOUT_PATH| RedirectOut["Redirect to File Path"]
    CheckForced -->|NUITKA_FORCED_STDERR_PATH| RedirectErr["Redirect to File Path"]
    CheckForced -->|None| HandleComplete["IO Setup Complete"]
    
    RedirectOut --> HandleComplete
    RedirectErr --> HandleComplete
```

Special handling includes:
- **GUI Applications**: Automatically redirect to null devices when no console
- **Forced Redirections**: Compile-time specified output file paths
- **Template Expansion**: Dynamic path patterns with process info
- **Cross-Platform**: Different null devices (`NUL:` vs `/dev/null`)

Sources: [nuitka/build/static_src/MainProgram.c:883-1040]()

## Module Loading Infrastructure

The meta path based loader system enables Nuitka to load compiled modules, extension modules, and bytecode modules through Python's import system. The `setupMetaPathBasedLoader()` function (defined elsewhere) calls `registerMetaPathBasedLoader()` to establish this system.

### Loader Entry Table Structure

The module loader operates on a table of `Nuitka_MetaPathBasedLoaderEntry` structures:

```c
struct Nuitka_MetaPathBasedLoaderEntry {
    char const *name;                    // Full module name (e.g., "pkg.module")
    module_init_func python_init_func;   // Entry point for compiled modules
    int bytecode_index;                  // Offset in bytecode blob
    int bytecode_size;                   // Size of bytecode
    int flags;                          // NUITKA_COMPILED_MODULE, NUITKA_EXTENSION_MODULE_FLAG, 
                                        // NUITKA_PACKAGE_FLAG, NUITKA_BYTECODE_FLAG, etc.
    #ifdef _NUITKA_FREEZER_HAS_FILE_PATH
    filename_char_t const *file_path;   // Original source location for debugging
    #endif
};
```

### Loader Registration and Discovery

```mermaid
flowchart TD
    Register["registerMetaPathBasedLoader(loader_entries, bytecode_data)"] --> StoreGlobals["loader_entries = entries (global)<br/>bytecode_data = data (global)"]
    StoreGlobals --> CreateType["Nuitka_Loader_Type object<br/>with find_module, load_module methods"]
    CreateType --> AddMeta["Add Nuitka_Loader_Type to sys.meta_path[0]"]
    
    AddMeta --> ImportCall["Python import statement"]
    ImportCall --> FindHook["_nuitka_loader_find_module(fullname, path)"]
    
    FindHook --> FindEntry["findEntry(name)<br/>Iterate loader_entries array<br/>strcmp(name, current->name)"]
    FindEntry --> EntryFound{"Entry found?"}
    
    EntryFound -->|Yes| CheckTranslated{"NUITKA_TRANSLATED_FLAG set?"}
    CheckTranslated -->|Yes| UnTranslate["UN_TRANSLATE(current->name)<br/>current->flags -= NUITKA_TRANSLATED_FLAG"]
    CheckTranslated -->|No| ReturnLoader["Return Nuitka_Loader_Type instance"]
    UnTranslate --> ReturnLoader
    
    EntryFound -->|No| CheckFrozen["hasFrozenModule(name)<br/>Check PyImport_FrozenModules"]
    CheckFrozen -->|Found| ReturnLoader
    CheckFrozen -->|Not Found| CheckContainer["findContainingPackageEntry(name)<br/>(For installed extensions)"]
    
    CheckContainer -->|Found| ScanPath["scanModuleInPackagePath()<br/>Look for .so/.pyd files"]
    CheckContainer -->|Not Found| ReturnNone["Return Py_None<br/>(Deny responsibility)"]
    ScanPath --> ExtFound{"Extension found?"}
    ExtFound -->|Yes| ReturnLoader
    ExtFound -->|No| ReturnNone
    
    ReturnLoader --> LoadCall["load_module() method called"]
    LoadCall --> CheckFlags{"Check entry->flags"}
    
    CheckFlags -->|NUITKA_EXTENSION_MODULE_FLAG| LoadExt["callIntoExtensionModule()<br/>LoadLibraryExW() or dlopen()<br/>GetProcAddress() or dlsym()<br/>Call PyInit_* entry point"]
    CheckFlags -->|NUITKA_BYTECODE_FLAG| LoadBytecode["loadModuleFromCodeObject()<br/>Unmarshal bytecode<br/>PyImport_ExecCodeModuleEx()"]
    CheckFlags -->|NUITKA_COMPILED_MODULE| LoadCompiled["Call entry->python_init_func(tstate, module, entry)"]
    
    LoadExt --> ModLoaded["Module in sys.modules"]
    LoadBytecode --> ModLoaded
    LoadCompiled --> ModLoaded
```

### Frozen Modules Setup

For bootstrapping modules needed during Python initialization (like `encodings`), Nuitka can embed them as frozen modules:

```mermaid
flowchart TD
    FrozenCheck{"_NUITKA_FROZEN > 0?"} -->|Yes| PrepFrozen["prepareFrozenModules()"]
    FrozenCheck -->|No| SkipFrozen["Skip Frozen Setup"]
    
    PrepFrozen --> CountExisting["Count existing PyImport_FrozenModules<br/>pre_existing_count = entries until NULL"]
    CountExisting --> AllocMerged["merged = malloc(sizeof(struct _frozen) * <br/>(_NUITKA_FROZEN + pre_existing_count + 1))"]
    AllocMerged --> CopyExisting["memcpy(merged, PyImport_FrozenModules, <br/>pre_existing_count * sizeof(struct _frozen))"]
    CopyExisting --> CopyNuitka["copyFrozenModulesTo(merged + pre_existing_count)"]
    CopyNuitka --> UpdatePtr["old_frozen = PyImport_FrozenModules<br/>PyImport_FrozenModules = merged"]
    
    UpdatePtr --> FrozenReady["Frozen Modules Available"]
    SkipFrozen --> FrozenReady
```

Key data structures:
- **`loader_entries`**: Global array of `Nuitka_MetaPathBasedLoaderEntry` (NULL-terminated)
- **`Nuitka_Loader_Type`**: Python type object implementing finder/loader protocol
- **`Nuitka_LoaderObject`**: Instance struct containing reference to loader entry
- **`old_frozen`**: Preserved pointer to original CPython frozen modules

Sources: [nuitka/build/include/nuitka/unfreezing.h:21-60](), [nuitka/build/static_src/MetaPathBasedLoader.c:28-34](), [nuitka/build/static_src/MetaPathBasedLoader.c:44-58](), [nuitka/build/static_src/MetaPathBasedLoader.c:239-257](), [nuitka/build/static_src/MetaPathBasedLoader.c:493-557](), [nuitka/build/static_src/MetaPathBasedLoader.c:705-906](), [nuitka/build/static_src/MainProgram.c:99-139]()

## Main Module Execution

The `EXECUTE_MAIN_MODULE()` function loads and executes the main module specified at compile time through `NUITKA_MAIN_MODULE_NAME` and `NUITKA_MAIN_IS_PACKAGE_BOOL` macros. These are generated during build and typically contain `"__main__"` and `false`.

```mermaid
flowchart TD
    ExecStart["EXECUTE_MAIN_MODULE(tstate, module_name, is_package)"] --> LateInit["NUITKA_INIT_PROGRAM_LATE(module_name)<br/>(Plugin hook for late initialization)"]
    
    LateInit --> CheckPackage{"is_package == true?"}
    
    CheckPackage -->|Yes| InitLoop["Parse module_name for dots<br/>strchr(w, '.')"]
    InitLoop --> LoadParent["buffer = substr(module_name, 0, dot_pos)<br/>result = IMPORT_EMBEDDED_MODULE(tstate, buffer)"]
    LoadParent --> CheckParentError{"HAS_ERROR_OCCURRED(tstate)?"}
    CheckParentError -->|Yes| ReturnError["return result (NULL)"]
    CheckParentError -->|No| NextDot{"More dots?"}
    NextDot -->|Yes| LoadParent
    NextDot -->|No| LoadFinal
    
    CheckPackage -->|No| LoadFinal["IMPORT_EMBEDDED_MODULE(tstate, module_name)"]
    LoadFinal --> ModuleLoaded["Main Module Executed<br/>Module in sys.modules"]
    
    ModuleLoaded --> MainFunc["main() continues"]
    MainFunc --> HandleExit["exit_code = HANDLE_PROGRAM_EXIT(tstate)"]
```

### Embedded Module Import Process

The `IMPORT_EMBEDDED_MODULE()` function (defined in `HelpersImport.c`) delegates to the meta path loader:

```mermaid
flowchart TD
    ImportEmbed["IMPORT_EMBEDDED_MODULE(tstate, name)"] --> FindInSys["Check sys.modules[name]"]
    FindInSys --> InSys{"Module cached?"}
    InSys -->|Yes| ReturnCached["Return cached module"]
    InSys -->|No| CallImport["Call __import__(name)"]
    
    CallImport --> MetaPath["sys.meta_path iteration"]
    MetaPath --> NuitkaFinder["Nuitka_Loader_Type.find_module(name)"]
    NuitkaFinder --> FindEntry["findEntry(name) in loader_entries"]
    FindEntry --> Found{"Entry found?"}
    
    Found -->|Yes| LoadModule["Nuitka_Loader_Type.load_module(name)"]
    Found -->|No| OtherFinder["Other meta_path finders"]
    
    LoadModule --> CheckType{"entry->flags & type?"}
    CheckType -->|COMPILED| CallInit["entry->python_init_func(tstate, module, entry)<br/>Execute compiled module code"]
    CheckType -->|BYTECODE| ExecBytecode["loadModuleFromCodeObject()<br/>PyImport_ExecCodeModuleEx()"]
    CheckType -->|EXTENSION| LoadDLL["callIntoExtensionModule()<br/>Load and call entry point"]
    
    CallInit --> PGOEnter["PGO_onModuleEntered(name)"]
    ExecBytecode --> PGOEnter
    LoadDLL --> PGOEnter
    PGOEnter --> ModuleExec["Module code executes"]
    ModuleExec --> PGOExit["PGO_onModuleExit(name, error)"]
    PGOExit --> AddToSys["Add to sys.modules[name]"]
    AddToSys --> ReturnModule["Return module object"]
    
    OtherFinder --> ReturnModule
```

The main module name and package status are determined at compile time:
- **`NUITKA_MAIN_MODULE_NAME`**: C string literal (e.g., `"__main__"` or `"mypackage.mymodule"`)
- **`NUITKA_MAIN_IS_PACKAGE_BOOL`**: `true` or `false` to indicate package vs module
- **`build_definitions.h`**: Generated file containing these macros

Sources: [nuitka/build/static_src/MainProgram.c:376-404](), [nuitka/build/static_src/MainProgram.c:40-46](), [nuitka/build/include/nuitka/importing.h:29-32]()

## Error Handling and Program Exit

The bootstrap includes comprehensive error handling and cleanup for various exit scenarios.

```mermaid
flowchart TD
    ExitHandler["HANDLE_PROGRAM_EXIT()"] --> CheckError{"HAS_ERROR_OCCURRED?"}
    
    CheckError -->|Yes| ErrorPath["Error Exit Path"]
    CheckError -->|No| NormalPath["Normal Exit Path"]
    
    ErrorPath --> CleanTB["Clean Frozen Traceback<br/>Remove importlib._bootstrap traces"]
    CleanTB --> CheckDist{"DistributionNotFound?"}
    
    CheckDist -->|Yes| ReplaceError["Replace with Helpful Message<br/>About --include-distribution-metadata"]
    CheckDist -->|No| PrintError["PyErr_PrintEx(0)"]
    
    ReplaceError --> PrintError
    PrintError --> SetExitCode1["exit_code = 1"]
    
    NormalPath --> SetExitCode0["exit_code = 0"]
    
    SetExitCode1 --> FinalizeProgram["NUITKA_FINALIZE_PROGRAM()"]
    SetExitCode0 --> FinalizeProgram
    FinalizeProgram --> ReturnCode["Return exit_code"]
```

Special error handling includes:
- **Traceback Cleaning**: Removes confusing frozen module traces
- **Distribution Metadata**: Helpful messages for missing metadata errors
- **Debug Information**: Reference counting reports in debug builds
- **Program Finalization**: Hooks for cleanup and resource management

Sources: [nuitka/build/static_src/MainProgram.c:307-372]()

---

# Page: Compiled Object Model

# Compiled Object Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nuitka/build/include/nuitka/compiled_asyncgen.h](nuitka/build/include/nuitka/compiled_asyncgen.h)
- [nuitka/build/include/nuitka/compiled_cell.h](nuitka/build/include/nuitka/compiled_cell.h)
- [nuitka/build/include/nuitka/compiled_coroutine.h](nuitka/build/include/nuitka/compiled_coroutine.h)
- [nuitka/build/include/nuitka/compiled_frame.h](nuitka/build/include/nuitka/compiled_frame.h)
- [nuitka/build/include/nuitka/compiled_function.h](nuitka/build/include/nuitka/compiled_function.h)
- [nuitka/build/include/nuitka/compiled_generator.h](nuitka/build/include/nuitka/compiled_generator.h)
- [nuitka/build/include/nuitka/exceptions.h](nuitka/build/include/nuitka/exceptions.h)
- [nuitka/build/include/nuitka/helper/raising.h](nuitka/build/include/nuitka/helper/raising.h)
- [nuitka/build/static_src/CompiledAsyncgenType.c](nuitka/build/static_src/CompiledAsyncgenType.c)
- [nuitka/build/static_src/CompiledCellType.c](nuitka/build/static_src/CompiledCellType.c)
- [nuitka/build/static_src/CompiledCoroutineType.c](nuitka/build/static_src/CompiledCoroutineType.c)
- [nuitka/build/static_src/CompiledFrameType.c](nuitka/build/static_src/CompiledFrameType.c)
- [nuitka/build/static_src/CompiledFunctionType.c](nuitka/build/static_src/CompiledFunctionType.c)
- [nuitka/build/static_src/CompiledGeneratorType.c](nuitka/build/static_src/CompiledGeneratorType.c)
- [nuitka/build/static_src/CompiledGeneratorTypeUncompiledIntegration.c](nuitka/build/static_src/CompiledGeneratorTypeUncompiledIntegration.c)
- [nuitka/build/static_src/CompiledMethodType.c](nuitka/build/static_src/CompiledMethodType.c)
- [nuitka/build/static_src/HelpersExceptions.c](nuitka/build/static_src/HelpersExceptions.c)
- [nuitka/build/static_src/HelpersRaising.c](nuitka/build/static_src/HelpersRaising.c)
- [nuitka/build/static_src/InspectPatcher.c](nuitka/build/static_src/InspectPatcher.c)
- [nuitka/code_generation/templates/CodeTemplatesModules.py](nuitka/code_generation/templates/CodeTemplatesModules.py)
- [nuitka/plugins/standard/DillPlugin.py](nuitka/plugins/standard/DillPlugin.py)
- [nuitka/plugins/standard/DillPlugin/DillPlugin.c](nuitka/plugins/standard/DillPlugin/DillPlugin.c)
- [nuitka/plugins/standard/DillPlugin/cloudpickle-postLoad.py](nuitka/plugins/standard/DillPlugin/cloudpickle-postLoad.py)
- [nuitka/plugins/standard/DillPlugin/dill-postLoad.py](nuitka/plugins/standard/DillPlugin/dill-postLoad.py)

</details>



## Purpose and Scope

Nuitka's Compiled Object Model provides optimized C-based implementations of Python's core object types including functions, generators, coroutines, async generators, frames, and methods. These compiled objects maintain full compatibility with CPython's object model while providing performance optimizations and enhanced runtime behavior.

This section covers the internal structure, relationships, and implementation details of Nuitka's compiled object types. For information about the runtime helpers and optimizations that work with these objects, see [Runtime Helpers and Optimizations](#6.3). For details about the main program bootstrap and initialization, see [Main Program and Bootstrap](#6.1).

## Object Type Hierarchy

```mermaid
graph TB
    PyObject["PyObject<br/>(CPython Base)"]
    
    subgraph "Nuitka Compiled Objects"
        NuitkaFunc["Nuitka_FunctionObject<br/>Compiled Functions"]
        NuitkaMethod["Nuitka_MethodObject<br/>Compiled Methods"] 
        NuitkaGen["Nuitka_GeneratorObject<br/>Compiled Generators"]
        NuitkaCoro["Nuitka_CoroutineObject<br/>Compiled Coroutines"]
        NuitkaAsyncgen["Nuitka_AsyncgenObject<br/>Compiled Async Generators"]
        NuitkaFrame["Nuitka_FrameObject<br/>Compiled Frames"]
    end
    
    subgraph "Supporting Types"
        CoroWrapper["Nuitka_CoroutineWrapperObject<br/>Coroutine Wrapper"]
        AsyncgenValueWrapper["Nuitka_AsyncgenValueWrapper<br/>AsyncGen Value Wrapper"]
    end
    
    PyObject --> NuitkaFunc
    PyObject --> NuitkaMethod
    PyObject --> NuitkaGen
    PyObject --> NuitkaCoro
    PyObject --> NuitkaAsyncgen
    PyObject --> NuitkaFrame
    
    NuitkaCoro --> CoroWrapper
    NuitkaAsyncgen --> AsyncgenValueWrapper
    NuitkaFunc --> NuitkaMethod
    
    NuitkaGen -.-> NuitkaFrame
    NuitkaCoro -.-> NuitkaFrame
    NuitkaAsyncgen -.-> NuitkaFrame
```

Sources: [nuitka/build/static_src/CompiledFunctionType.c:1-50](), [nuitka/build/static_src/CompiledGeneratorType.c:1-50](), [nuitka/build/static_src/CompiledCoroutineType.c:1-50](), [nuitka/build/static_src/CompiledAsyncgenType.c:1-50](), [nuitka/build/static_src/CompiledFrameType.c:1-50](), [nuitka/build/static_src/CompiledMethodType.c:1-50]()

## Core Object Types

### Compiled Functions

`Nuitka_FunctionObject` serves as the foundation for all callable objects in Nuitka. It extends CPython's function object model with optimizations and additional metadata.

```mermaid
graph TB
    subgraph "Nuitka_FunctionObject Structure"
        PyObjHead["PyObject_VAR_HEAD"]
        
        subgraph "Core Identity"
            Name["m_name<br/>Function name"]
            Qualname["m_qualname<br/>Qualified name (Python 3+)"]
            Module["m_module<br/>Module reference"]
            CodeObj["m_code_object<br/>PyCodeObject"]
        end
        
        subgraph "Runtime Data"
            Code["m_code<br/>Compiled function pointer"]
            Dict["m_dict<br/>Function dictionary"]
            Defaults["m_defaults<br/>Default arguments"]
            Kwdefaults["m_kwdefaults<br/>Keyword defaults (Python 3+)"]
            Annotations["m_annotations<br/>Type annotations (Python 3+)"]
        end
        
        subgraph "Closure Support"
            ClosureGiven["m_closure_given<br/>Number of closure cells"]
            Closure["m_closure[]<br/>Cell objects array"]
        end
        
        subgraph "Optimization"
            Counter["m_counter<br/>Unique identifier"]
            ConstReturn["m_constant_return_value<br/>Constant return optimization"]
        end
    end
    
    PyObjHead --> Name
    Name --> Code
    Code --> ClosureGiven
    Module --> Dict
    Dict --> Counter
```

The function object includes several key optimizations:
- Direct compiled code pointer (`m_code`) avoiding Python bytecode interpretation
- Constant return value optimization for functions that always return the same value
- Efficient closure variable handling through cell objects
- Enhanced attribute access through custom getters/setters

Sources: [nuitka/build/static_src/CompiledFunctionType.c:1-100](), [nuitka/build/static_src/CompiledFunctionType.c:43-53](), [nuitka/build/static_src/CompiledFunctionType.c:285-315]()

### Compiled Generators

`Nuitka_GeneratorObject` provides an optimized implementation of Python generators with enhanced state management and yield-from support.

```mermaid
graph TB
    subgraph "Nuitka_GeneratorObject Structure"
        GenHeader["PyObject_VAR_HEAD"]
        
        subgraph "Generator Identity"
            GenName["m_name<br/>Generator name"]
            GenQualname["m_qualname<br/>Qualified name"]
            GenModule["m_module<br/>Module reference"]
            GenCodeObj["m_code_object<br/>PyCodeObject"]
        end
        
        subgraph "Execution State"
            Status["m_status<br/>status_Unused/Running/Finished"]
            Running["m_running<br/>Recursion protection"]
            YieldIndex["m_yield_return_index<br/>Resume point"]
            YieldFrom["m_yield_from<br/>yield from target"]
        end
        
        subgraph "Exception Handling"
            ExcState["m_exc_state<br/>Exception stack item"]
            ResumeExc["m_resume_exception<br/>Resume exception state"]
            Returned["m_returned<br/>Return value"]
        end
        
        subgraph "Runtime Storage"
            GenCode["m_code<br/>Generator function pointer"]
            Frame["m_frame<br/>Frame object"]
            HeapStorage["m_heap_storage<br/>Local variables"]
            GenClosure["m_closure[]<br/>Closure cells"]
        end
    end
    
    GenHeader --> GenName
    GenName --> Status
    Status --> ExcState
    ExcState --> GenCode
```

Key generator features:
- **State Management**: Tracks unused, running, and finished states
- **Yield-from Support**: Native implementation of `yield from` expressions
- **Exception Preservation**: Maintains exception state across yields
- **Heap Storage**: Efficient storage for local variables between yields

Sources: [nuitka/build/static_src/CompiledGeneratorType.c:86-110](), [nuitka/build/include/nuitka/compiled_generator.h:40-100](), [nuitka/build/static_src/CompiledGeneratorType.c:150-210]()

### Compiled Coroutines

`Nuitka_CoroutineObject` implements Python coroutines (async functions) with full async/await support and integration with the asyncio ecosystem.

```mermaid
graph TB
    subgraph "Nuitka_CoroutineObject Structure"
        CoroHeader["PyObject_VAR_HEAD"]
        
        subgraph "Coroutine Identity"
            CoroName["m_name<br/>Coroutine name"]
            CoroQualname["m_qualname<br/>Qualified name"]
            CoroModule["m_module<br/>Module reference"]
            CoroCodeObj["m_code_object<br/>PyCodeObject"]
        end
        
        subgraph "Async State"
            CoroStatus["m_status<br/>Execution status"]
            CoroRunning["m_running<br/>Currently executing"]
            CoroAwaiting["m_awaiting<br/>Awaiting flag"]
            CoroYieldFrom["m_yield_from<br/>Awaited object"]
        end
        
        subgraph "Frame Management"
            CoroFrame["m_frame<br/>Current frame"]
            ResumeFrame["m_resume_frame<br/>Resume point frame"]
            CoroOrigin["m_origin<br/>Creation origin (Python 3.7+)"]
        end
        
        subgraph "Storage"
            CoroCode["m_code<br/>Coroutine function pointer"]
            CoroHeap["m_heap_storage<br/>Local variables"]
            CoroClosure["m_closure[]<br/>Closure cells"]
            CoroReturned["m_returned<br/>Return value"]
        end
    end
    
    CoroHeader --> CoroName
    CoroName --> CoroStatus
    CoroStatus --> CoroFrame
    CoroFrame --> CoroCode
```

Coroutine-specific features:
- **Async/Await Protocol**: Full implementation of `__await__` method
- **Frame Preservation**: Maintains frame state across await points
- **Origin Tracking**: Debug information for coroutine creation (Python 3.7+)
- **Awaiting State**: Tracks when coroutine is suspended on await

Sources: [nuitka/build/static_src/CompiledCoroutineType.c:20-80](), [nuitka/build/include/nuitka/compiled_coroutine.h:20-80](), [nuitka/build/static_src/CompiledCoroutineType.c:380-450]()

### Compiled Frames

`Nuitka_FrameObject` provides an optimized frame implementation that integrates with Nuitka's variable storage system and maintains CPython compatibility.

Internal frame structure with optimized local variable storage:

```mermaid
graph TB
    subgraph "Nuitka_FrameObject Structure"
        FrameHeader["PyFrameObject m_frame<br/>CPython compatible frame"]
        
        subgraph "Python 3.11+ Extensions"
            Generator["m_generator<br/>Associated generator/coroutine"]
            FrameState["m_frame_state<br/>Frame execution state"]
            InterpreterFrame["m_interpreter_frame<br/>Lightweight frame data"]
            ObSize["m_ob_size<br/>Size backup for compatibility"]
        end
        
        subgraph "Variable Storage"
            TypeDesc["m_type_description<br/>Variable type metadata"]
            LocalsStorage["m_locals_storage[]<br/>Optimized variable storage"]
        end
    end
    
    subgraph "Type Description Encoding"
        ObjType["NUITKA_TYPE_DESCRIPTION_OBJECT<br/>Python object"]
        CellType["NUITKA_TYPE_DESCRIPTION_CELL<br/>Cell object"]
        BoolType["NUITKA_TYPE_DESCRIPTION_BOOL<br/>Boolean value"]
        NullType["NUITKA_TYPE_DESCRIPTION_NULL<br/>Unset variable"]
    end
    
    FrameHeader --> Generator
    Generator --> TypeDesc
    TypeDesc --> LocalsStorage
    
    TypeDesc -.-> ObjType
    TypeDesc -.-> CellType
    TypeDesc -.-> BoolType
    TypeDesc -.-> NullType
```

Frame optimizations include:
- **Optimized Variable Storage**: Type-aware storage reducing memory overhead
- **CPython Compatibility**: Maintains standard frame interface for debugging
- **Generator Integration**: Efficient association with generator objects
- **Type Description System**: Compact encoding of variable types and states

Sources: [nuitka/build/static_src/CompiledFrameType.c:117-140](), [nuitka/build/include/nuitka/compiled_frame.h:117-140](), [nuitka/build/static_src/CompiledFrameType.c:159-245]()

## Object State Management

Generator Status and Lifecycle:

```mermaid
stateDiagram-v2
    [*] --> status_Unused : "Generator Created"
    status_Unused --> status_Running : "First __next__() call"
    status_Running --> status_Running : "yield value"
    status_Running --> status_Finished : "return or exception"
    status_Finished --> [*] : "Generator destroyed"
    
    status_Running --> status_Running : "yield from"
    status_Unused --> status_Finished : "throw() before start"
    
    note right of status_Running : "m_running flag prevents recursion"
    note right of status_Finished : "m_returned holds return value"
```

Exception state preservation across yields ensures proper exception handling:
- **Exception Stack Items**: Store type, value, and traceback across suspension points
- **Resume Exceptions**: Handle exceptions thrown into suspended generators
- **Frame Exception State**: Maintain exception state in frame objects (pre-Python 3.7)

Sources: [nuitka/build/static_src/CompiledGeneratorType.c:86-94](), [nuitka/build/include/nuitka/compiled_generator.h:16-28](), [nuitka/build/static_src/CompiledGeneratorType.c:129-180]()

## Integration with CPython Object Model

Nuitka's compiled objects maintain full compatibility with CPython's object model through:

### Type Registration and Methods

| Object Type | CPython Type | Key Methods |
|-------------|--------------|-------------|
| `Nuitka_FunctionObject` | `PyFunction_Type` | `tp_call`, `tp_descr_get`, `tp_getattro` |
| `Nuitka_GeneratorObject` | `PyGen_Type` | `tp_iternext`, `send`, `throw`, `close` |
| `Nuitka_CoroutineObject` | `PyCoro_Type` | `__await__`, `send`, `throw`, `close` |
| `Nuitka_AsyncgenObject` | `PyAsyncGen_Type` | `__aiter__`, `__anext__`, `asend`, `athrow` |
| `Nuitka_FrameObject` | `PyFrame_Type` | `f_locals`, `f_globals`, `f_trace` |

### Attribute Access Compatibility

```mermaid
graph LR
    subgraph "Function Attributes"
        FuncName["__name__"]
        FuncQualname["__qualname__"]
        FuncDoc["__doc__"]
        FuncDefaults["__defaults__"]
        FuncCode["__code__"]
        FuncGlobals["__globals__"]
        FuncClosure["__closure__"]
    end
    
    subgraph "Generator Attributes"
        GenName["gi_name"]
        GenFrame["gi_frame"]
        GenCode["gi_code"]
        GenYieldfrom["gi_yieldfrom"]
    end
    
    subgraph "Coroutine Attributes"
        CoroName["cr_name"]
        CoroFrame["cr_frame"]
        CoroCode["cr_code"]
        CoroAwait["cr_await"]
        CoroOrigin["cr_origin"]
    end
    
    subgraph "Frame Attributes"
        FLocals["f_locals"]
        FGlobals["f_globals"]
        FCode["f_code"]
        FBack["f_back"]
        FLineno["f_lineno"]
        FTrace["f_trace"]
    end
```

### Protocol Implementation

Each compiled object type implements the appropriate Python protocols:

- **Functions**: Callable protocol with descriptor support for method binding
- **Generators**: Iterator protocol with `send()`, `throw()`, and `close()` methods
- **Coroutines**: Awaitable protocol and coroutine protocol methods
- **Async Generators**: Async iterator protocol with `asend()` and `athrow()`
- **Frames**: Frame protocol with locals access and trace support

Sources: [nuitka/build/static_src/CompiledFunctionType.c:615-661](), [nuitka/build/static_src/CompiledGeneratorType.c:796-844](), [nuitka/build/static_src/CompiledCoroutineType.c:618-678](), [nuitka/build/static_src/CompiledFrameType.c:331-345]()

## Memory Management and Optimization

### Free List Management

Nuitka implements free list optimization for frequently allocated objects to reduce memory allocation overhead:

```c
// Frame object free list
#define MAX_FRAME_FREE_LIST_COUNT 100
static struct Nuitka_FrameObject *free_list_frames = NULL;
static int free_list_frames_count = 0;
```

### Reference Counting Integration

All compiled objects integrate fully with CPython's reference counting system:
- **Garbage Collection**: Support for cyclic garbage collection through `tp_traverse` methods
- **Weak References**: Support for weak reference creation where appropriate
- **Reference Debugging**: Debug counters for tracking object allocation and deallocation

### Closure Variable Optimization

Closure variables are stored efficiently using cell objects:
- **Variable Length**: Objects include variable-length closure arrays
- **Cell Sharing**: Multiple objects can share the same cell for the same variable
- **Lazy Creation**: Cells are created only when needed for closure capture

Sources: [nuitka/build/static_src/CompiledFrameType.c:416-484](), [nuitka/build/static_src/CompiledFunctionType.c:55-77](), [nuitka/build/static_src/CompiledGeneratorType.c:124-149]()

---

# Page: Runtime Helpers and Exception Handling

# Runtime Helpers and Exception Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nuitka/build/include/nuitka/compiled_asyncgen.h](nuitka/build/include/nuitka/compiled_asyncgen.h)
- [nuitka/build/include/nuitka/compiled_cell.h](nuitka/build/include/nuitka/compiled_cell.h)
- [nuitka/build/include/nuitka/compiled_coroutine.h](nuitka/build/include/nuitka/compiled_coroutine.h)
- [nuitka/build/include/nuitka/compiled_frame.h](nuitka/build/include/nuitka/compiled_frame.h)
- [nuitka/build/include/nuitka/compiled_function.h](nuitka/build/include/nuitka/compiled_function.h)
- [nuitka/build/include/nuitka/compiled_generator.h](nuitka/build/include/nuitka/compiled_generator.h)
- [nuitka/build/include/nuitka/exceptions.h](nuitka/build/include/nuitka/exceptions.h)
- [nuitka/build/include/nuitka/helper/raising.h](nuitka/build/include/nuitka/helper/raising.h)
- [nuitka/build/include/nuitka/helpers.h](nuitka/build/include/nuitka/helpers.h)
- [nuitka/build/include/nuitka/importing.h](nuitka/build/include/nuitka/importing.h)
- [nuitka/build/include/nuitka/prelude.h](nuitka/build/include/nuitka/prelude.h)
- [nuitka/build/include/nuitka/threading.h](nuitka/build/include/nuitka/threading.h)
- [nuitka/build/include/nuitka/unfreezing.h](nuitka/build/include/nuitka/unfreezing.h)
- [nuitka/build/static_src/CompiledAsyncgenType.c](nuitka/build/static_src/CompiledAsyncgenType.c)
- [nuitka/build/static_src/CompiledCellType.c](nuitka/build/static_src/CompiledCellType.c)
- [nuitka/build/static_src/CompiledCodeHelpers.c](nuitka/build/static_src/CompiledCodeHelpers.c)
- [nuitka/build/static_src/CompiledCoroutineType.c](nuitka/build/static_src/CompiledCoroutineType.c)
- [nuitka/build/static_src/CompiledFrameType.c](nuitka/build/static_src/CompiledFrameType.c)
- [nuitka/build/static_src/CompiledFunctionType.c](nuitka/build/static_src/CompiledFunctionType.c)
- [nuitka/build/static_src/CompiledGeneratorType.c](nuitka/build/static_src/CompiledGeneratorType.c)
- [nuitka/build/static_src/CompiledGeneratorTypeUncompiledIntegration.c](nuitka/build/static_src/CompiledGeneratorTypeUncompiledIntegration.c)
- [nuitka/build/static_src/CompiledMethodType.c](nuitka/build/static_src/CompiledMethodType.c)
- [nuitka/build/static_src/HelpersBuiltin.c](nuitka/build/static_src/HelpersBuiltin.c)
- [nuitka/build/static_src/HelpersExceptions.c](nuitka/build/static_src/HelpersExceptions.c)
- [nuitka/build/static_src/HelpersImport.c](nuitka/build/static_src/HelpersImport.c)
- [nuitka/build/static_src/HelpersRaising.c](nuitka/build/static_src/HelpersRaising.c)
- [nuitka/build/static_src/InspectPatcher.c](nuitka/build/static_src/InspectPatcher.c)
- [nuitka/build/static_src/MainProgram.c](nuitka/build/static_src/MainProgram.c)
- [nuitka/build/static_src/MetaPathBasedLoader.c](nuitka/build/static_src/MetaPathBasedLoader.c)
- [nuitka/code_generation/LoaderCodes.py](nuitka/code_generation/LoaderCodes.py)
- [nuitka/code_generation/templates/CodeTemplatesModules.py](nuitka/code_generation/templates/CodeTemplatesModules.py)
- [nuitka/plugins/standard/DillPlugin.py](nuitka/plugins/standard/DillPlugin.py)
- [nuitka/plugins/standard/DillPlugin/DillPlugin.c](nuitka/plugins/standard/DillPlugin/DillPlugin.c)
- [nuitka/plugins/standard/DillPlugin/cloudpickle-postLoad.py](nuitka/plugins/standard/DillPlugin/cloudpickle-postLoad.py)
- [nuitka/plugins/standard/DillPlugin/dill-postLoad.py](nuitka/plugins/standard/DillPlugin/dill-postLoad.py)

</details>



This page documents Nuitka's C-based runtime helper functions that support compiled Python code execution. The focus is on exception handling mechanisms, import system helpers, built-in function implementations, and the yield-from machinery used by generators and coroutines. For information about the main program bootstrap and Python interpreter initialization, see [Main Program and Bootstrap](#6.1). For details about compiled object types like functions and generators, see [Compiled Object Model](#6.2).

## Runtime Helper Organization

Nuitka's runtime helpers are organized into specialized C files that provide optimized implementations of Python operations. These helpers are included directly into compiled modules rather than being linked separately, enabling better compiler optimization through inlining.

### Helper File Structure

```mermaid
flowchart TD
    subgraph "Core Entry Point"
        CompiledCodeHelpers["CompiledCodeHelpers.c<br/>Main include file"]
    end
    
    subgraph "Type-Specific Helpers"
        HelpersBuiltin["HelpersBuiltin.c<br/>BUILTIN_RANGE, BUILTIN_LEN<br/>BUILTIN_ALL, BUILTIN_ANY"]
        HelpersBytes["HelpersBytes.c<br/>Byte operations"]
        HelpersStrings["HelpersStrings.c<br/>String operations"]
        HelpersLists["HelpersLists.c<br/>List operations"]
        HelpersTuples["HelpersTuples.c<br/>Tuple operations"]
        HelpersDictionaries["HelpersDictionaries.c<br/>Dictionary operations"]
    end
    
    subgraph "Execution Helpers"
        HelpersImport["HelpersImport.c<br/>IMPORT_MODULE*<br/>IMPORT_NAME_FROM_MODULE"]
        HelpersImportHard["HelpersImportHard.c<br/>IMPORT_HARD_OS<br/>IMPORT_HARD_SYS"]
        HelpersRaising["HelpersRaising.c<br/>FORMAT_TYPE_ERROR1<br/>raiseReplacementRuntimeError"]
        HelpersExceptions["HelpersExceptions.c<br/>Exception state management"]
    end
    
    subgraph "Specialized Operations"
        HelpersClasses["HelpersClasses.c<br/>Class and method operations"]
        HelpersSequences["HelpersSequences.c<br/>Sequence protocol"]
        HelpersMappings["HelpersMappings.c<br/>Mapping protocol"]
        HelpersSlices["HelpersSlices.c<br/>Slice operations"]
    end
    
    CompiledCodeHelpers --> HelpersBuiltin
    CompiledCodeHelpers --> HelpersBytes
    CompiledCodeHelpers --> HelpersStrings
    CompiledCodeHelpers --> HelpersLists
    CompiledCodeHelpers --> HelpersTuples
    CompiledCodeHelpers --> HelpersDictionaries
    
    CompiledCodeHelpers --> HelpersImport
    CompiledCodeHelpers --> HelpersImportHard
    CompiledCodeHelpers --> HelpersRaising
    CompiledCodeHelpers --> HelpersExceptions
    
    CompiledCodeHelpers --> HelpersClasses
    CompiledCodeHelpers --> HelpersSequences
    CompiledCodeHelpers --> HelpersMappings
    CompiledCodeHelpers --> HelpersSlices
```

The `CompiledCodeHelpers.c` file serves as the central include point, pulling in all specialized helper implementations. Each helper file focuses on a specific category of operations, allowing for targeted optimization and maintainability.

Sources: [nuitka/build/static_src/CompiledCodeHelpers.c:1-54]()

### Built-in Function Helpers

Nuitka provides optimized implementations of Python built-in functions that bypass CPython's generic call mechanism.

| Helper Function | Purpose | Optimization |
|----------------|---------|--------------|
| `BUILTIN_RANGE` | Python 2 `range()` | Direct list creation |
| `BUILTIN_XRANGE1/2/3` | `xrange()` / Python 3 `range()` | Inline range object creation |
| `BUILTIN_LEN` | `len()` | Direct `Nuitka_PyObject_Size` call |
| `BUILTIN_ALL` | `all()` | Inline iteration without frame overhead |
| `BUILTIN_ANY` | `any()` | Inline iteration without frame overhead |
| `BUILTIN_ABS` | `abs()` | Direct `tp_as_number->nb_absolute` call |
| `BUILTIN_FORMAT` | `format()` | Fast call with 2 arguments |
| `EVAL_CODE` | `eval()` / `exec` | Direct code execution |

Sources: [nuitka/build/static_src/CompiledCodeHelpers.c:64-664](), [nuitka/build/static_src/HelpersBuiltin.c:1-190]()

## Exception Handling System

Nuitka provides a comprehensive exception handling infrastructure that manages exception state across Python versions while optimizing common error patterns.

### Exception State Management

```mermaid
flowchart TD
    subgraph "Exception State Structure"
        ExceptionState["Nuitka_ExceptionPreservationItem<br/>Pre-3.12: type, value, tb<br/>3.12+: exception_value only"]
    end
    
    subgraph "State Operations"
        FETCH["FETCH_ERROR_OCCURRED(tstate, &state)<br/>Transfer ownership from tstate"]
        RESTORE["RESTORE_ERROR_OCCURRED(tstate, &state)<br/>Publish exception"]
        RELEASE["RELEASE_ERROR_OCCURRED_STATE(&state)<br/>Discard exception"]
        NORMALIZE["NORMALIZE_EXCEPTION(tstate, &state)<br/>Ensure normalized exception"]
    end
    
    subgraph "Error Checking"
        HAS_ERROR["HAS_ERROR_OCCURRED(tstate)<br/>Check if error set"]
        GET_ERROR["GET_ERROR_OCCURRED(tstate)<br/>Get error type"]
        CLEAR_ERROR["CLEAR_ERROR_OCCURRED(tstate)<br/>Clear error state"]
        DROP_ERROR["DROP_ERROR_OCCURRED(tstate)<br/>Clear if unlikely set"]
    end
    
    subgraph "Exception Raising"
        SET_EXCEPTION["SET_CURRENT_EXCEPTION_TYPE0_STR<br/>Raise with string message"]
        FORMAT_TYPE_ERROR["FORMAT_TYPE_ERROR1<br/>Format type error message"]
        raiseReplacement["raiseReplacementRuntimeError<br/>Replace with enhanced message"]
    end
    
    ExceptionState --> FETCH
    ExceptionState --> RESTORE
    ExceptionState --> RELEASE
    ExceptionState --> NORMALIZE
    
    HAS_ERROR --> FETCH
    GET_ERROR --> CLEAR_ERROR
    CLEAR_ERROR --> DROP_ERROR
    
    SET_EXCEPTION --> FORMAT_TYPE_ERROR
    FORMAT_TYPE_ERROR --> raiseReplacement
    raiseReplacement --> RESTORE
```

The exception state system abstracts over Python version differences. Python 3.12+ simplified exception handling to use a single `current_exception` field instead of separate type, value, and traceback fields.

Sources: [nuitka/build/include/nuitka/exceptions.h:14-100](), [nuitka/build/static_src/HelpersExceptions.c:1-100]()

### Exception Raising Helpers

Nuitka provides specialized helpers for raising common exception types with formatted messages:

| Helper Function | Purpose | Usage |
|----------------|---------|-------|
| `SET_CURRENT_EXCEPTION_TYPE0_STR` | Raise exception with string | Type errors, value errors |
| `FORMAT_TYPE_ERROR1` | Format single-argument type error | "expected X, got Y" messages |
| `FORMAT_TYPE_ERROR2` | Format two-argument type error | Binary operation type errors |
| `raiseReplacementRuntimeError` | Replace exception with enhanced message | Distribution metadata errors |
| `RAISE_EXCEPTION_WITH_TYPE` | Raise with specific type and value | Generic exception raising |

The `FORMAT_TYPE_ERROR` family automatically extracts type names and formats user-friendly error messages, avoiding manual string manipulation in generated code.

Sources: [nuitka/build/static_src/HelpersRaising.c:13-200](), [nuitka/build/include/nuitka/helper/raising.h:1-100]()

### Program Exit Exception Handling

The `HANDLE_PROGRAM_EXIT` function in `MainProgram.c` performs special exception handling at program termination:

```mermaid
flowchart TD
    subgraph "Exit Handling Flow"
        CheckError["HAS_ERROR_OCCURRED(tstate)?"]
        RemoveFrozen["Remove frozen importlib<br/>traceback frames"]
        CheckDistribution["Check DistributionNotFound<br/>in non-deployment mode"]
        EnhanceMessage["raiseReplacementRuntimeError<br/>Add --include-distribution-metadata hint"]
        Finalize["NUITKA_FINALIZE_PROGRAM(tstate)"]
        PrintException["PyErr_PrintEx(0)"]
    end
    
    CheckError -->|"Yes"| RemoveFrozen
    CheckError -->|"No"| ExitZero["return 0"]
    RemoveFrozen --> CheckDistribution
    CheckDistribution -->|"DistributionNotFound"| EnhanceMessage
    CheckDistribution -->|"Other"| Finalize
    EnhanceMessage --> Finalize
    Finalize --> PrintException
    PrintException --> ExitOne["return 1"]
```

This function handles the special case where missing distribution metadata causes errors, providing helpful hints about the `--include-distribution-metadata` option.

Sources: [nuitka/build/static_src/MainProgram.c:309-374]()

## Import System Helpers

Nuitka provides optimized import helpers that bypass Python's import machinery for both standard imports and special "hard" imports of frequently-used modules.

### Import Helper Functions

```mermaid
flowchart TD
    subgraph "Standard Import Helpers"
        IMPORT_MODULE["IMPORT_MODULE(tstate, module_name)<br/>Basic module import"]
        IMPORT_MODULE_FIXED["IMPORT_MODULE_FIXED(tstate, name, level)<br/>Relative import with level"]
        IMPORT_NAME["IMPORT_NAME(tstate, module, import_name)<br/>Import name from module"]
        IMPORT_NAME_OR_MODULE["IMPORT_NAME_OR_MODULE(tstate, module, globals, name, level)<br/>Import with fallback"]
    end
    
    subgraph "Hard Import System"
        IMPORT_HARD_OS["IMPORT_HARD_OS()<br/>Cached os module"]
        IMPORT_HARD_SYS["IMPORT_HARD_SYS()<br/>Cached sys module"]
        IMPORT_HARD_TYPES["IMPORT_HARD_TYPES()<br/>Cached types module"]
        IMPORT_HARD_IMPORTLIB["IMPORT_HARD_IMPORTLIB()<br/>Cached importlib"]
    end
    
    subgraph "Embedded Module Loading"
        IMPORT_EMBEDDED_MODULE["IMPORT_EMBEDDED_MODULE(tstate, name)<br/>Load Nuitka-compiled module"]
        MetaPathLoader["MetaPathBasedLoader.c<br/>_nuitka_loader_find_module"]
        LoaderTable["Nuitka_MetaPathBasedLoaderEntry[]<br/>Module lookup table"]
    end
    
    subgraph "Module Registry"
        Nuitka_GetModule["Nuitka_GetModule(tstate, name)<br/>Get from sys.modules"]
        Nuitka_SetModuleString["Nuitka_SetModuleString(name, module)<br/>Register in sys.modules"]
        Nuitka_DelModuleString["Nuitka_DelModuleString(tstate, name)<br/>Remove from sys.modules"]
    end
    
    IMPORT_MODULE --> Nuitka_GetModule
    IMPORT_MODULE_FIXED --> Nuitka_GetModule
    IMPORT_NAME --> IMPORT_MODULE
    IMPORT_NAME_OR_MODULE --> IMPORT_MODULE
    
    IMPORT_HARD_OS --> HardModuleCache["Static cache pointers"]
    IMPORT_HARD_SYS --> HardModuleCache
    IMPORT_HARD_TYPES --> HardModuleCache
    IMPORT_HARD_IMPORTLIB --> HardModuleCache
    
    IMPORT_EMBEDDED_MODULE --> MetaPathLoader
    MetaPathLoader --> LoaderTable
    LoaderTable --> Nuitka_SetModuleString
```

The import helpers distinguish between compiled modules (loaded via `MetaPathBasedLoader`) and standard Python modules (loaded via CPython's import system). Hard imports cache frequently-used standard library modules for repeated fast access.

Sources: [nuitka/build/static_src/HelpersImport.c:1-200](), [nuitka/build/static_src/HelpersImportHard.c:1-100](), [nuitka/build/static_src/MetaPathBasedLoader.c:239-257]()

### Hard Import Optimization

Hard imports provide O(1) access to commonly-used standard library modules by caching them in static variables:

| Hard Import Function | Module | Usage Pattern |
|---------------------|--------|---------------|
| `IMPORT_HARD_OS()` | `os` | File operations, path manipulation |
| `IMPORT_HARD_SYS()` | `sys` | System access, module registry |
| `IMPORT_HARD_TYPES()` | `types` | Type checking, dynamic type creation |
| `IMPORT_HARD_IMPORTLIB()` | `importlib` | Dynamic imports, module inspection |
| `IMPORT_HARD_FUNCTOOLS()` | `functools` | Decorators, partial application |
| `IMPORT_HARD_TYPING()` | `typing` | Type hints (Python 3.5+) |

Each hard import function checks a static cache pointer first. On cache miss, it performs a standard import and stores the result for subsequent calls. This optimization is particularly important for `os` and `sys` which are accessed frequently in compiled code.

Sources: [nuitka/build/static_src/HelpersImportHard.c:1-200]()

## Helper Function Architecture

Nuitka's runtime helpers are organized into several categories based on their functionality and the Python types they operate on.

### Helper Organization

```mermaid
flowchart TD
    subgraph "Core Helper Categories"
        DictHelpers["Dictionary Helpers<br/>HelpersDictionaries.c"]
        ConstHelpers["Constants Helpers<br/>HelpersConstantsBlob.c"]
        CopyHelpers["Deep Copy Helpers<br/>HelpersDeepcopy.c"]
        GeneratedHelpers["Generated Helpers<br/>HelpersDictionariesGenerated.c"]
    end
    
    subgraph "Header Organization"
        DictHeader["dictionaries.h<br/>Dictionary function declarations"]
        ConstHeader["constants_blob.h<br/>Constants loading interface"]
        PreludeHeader["prelude.h<br/>Common includes and macros"]
    end
    
    subgraph "Template System"
        Jinja2Templates["*.c.j2 templates<br/>Template-based generation"]
        CodeGeneration["Code generation<br/>Template instantiation"]
        SpecializedCode["Specialized implementations<br/>Type-specific optimizations"]
    end
    
    DictHelpers --> DictHeader
    ConstHelpers --> ConstHeader
    CopyHelpers --> DictHeader
    GeneratedHelpers --> DictHeader
    
    DictHeader --> PreludeHeader
    ConstHeader --> PreludeHeader
    
    Jinja2Templates --> CodeGeneration
    CodeGeneration --> GeneratedHelpers
    CodeGeneration --> SpecializedCode
```

The helper functions are designed to be included in other C files rather than compiled separately, allowing for better optimization through inlining.

Sources: [nuitka/build/static_src/HelpersDictionaries.c:1-15](), [nuitka/build/include/nuitka/helper/dictionaries.h:1-10](), [nuitka/build/include/nuitka/constants_blob.h:1-20]()

### Performance Optimizations

The runtime helpers implement several key optimizations:

1. **Version-Specific Code Paths**: Different implementations for Python 2.7, 3.x branches, and specific versions like 3.11+
2. **Type Specialization**: Separate fast paths for string keys, integer indices, and other common patterns  
3. **Reference Counting Variants**: Functions with different reference counting semantics (0=borrowed, 1=new reference)
4. **Caching Systems**: Object caches for common constants to reduce memory usage and improve equality testing
5. **Direct Memory Operations**: Use of `memcpy` and pointer arithmetic where safe for maximum performance

The helpers are designed to bypass Python's abstract object API where possible, directly manipulating the internal representations of Python objects for better performance.

Sources: [nuitka/build/static_src/HelpersDictionaries.c:16-54](), [nuitka/build/static_src/HelpersConstantsBlob.c:294-341](), [nuitka/build/static_src/HelpersDeepcopy.c:130-187]()

---

# Page: Development Tools and Testing

# Development Tools and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/check-nuitka-with-codespell](bin/check-nuitka-with-codespell)
- [bin/compare_with_cpython](bin/compare_with_cpython)
- [misc/codespell-ignore.txt](misc/codespell-ignore.txt)
- [nuitka/tools/quality/Git.py](nuitka/tools/quality/Git.py)
- [nuitka/tools/quality/ScanSources.py](nuitka/tools/quality/ScanSources.py)
- [nuitka/tools/quality/codespell/__init__.py](nuitka/tools/quality/codespell/__init__.py)
- [nuitka/tools/quality/codespell/__main__.py](nuitka/tools/quality/codespell/__main__.py)
- [nuitka/tools/quality/pylint/PyLint.py](nuitka/tools/quality/pylint/PyLint.py)
- [nuitka/tools/quality/pylint/__main__.py](nuitka/tools/quality/pylint/__main__.py)
- [nuitka/tools/testing/Common.py](nuitka/tools/testing/Common.py)
- [nuitka/tools/testing/SearchModes.py](nuitka/tools/testing/SearchModes.py)
- [nuitka/tools/testing/compare_with_cpython/__main__.py](nuitka/tools/testing/compare_with_cpython/__main__.py)
- [nuitka/tools/watch/AutoStage.py](nuitka/tools/watch/AutoStage.py)
- [nuitka/tools/watch/GitHub.py](nuitka/tools/watch/GitHub.py)
- [nuitka/tree/TreeHelpers.py](nuitka/tree/TreeHelpers.py)
- [nuitka/utils/CStrings.py](nuitka/utils/CStrings.py)
- [requirements-devel.txt](requirements-devel.txt)
- [requirements.txt](requirements.txt)
- [tests/basics/run_all.py](tests/basics/run_all.py)
- [tests/library/compile_extension_modules.py](tests/library/compile_extension_modules.py)
- [tests/library/compile_python_modules.py](tests/library/compile_python_modules.py)
- [tests/onefile/run_all.py](tests/onefile/run_all.py)
- [tests/optimizations/run_all.py](tests/optimizations/run_all.py)
- [tests/packages/run_all.py](tests/packages/run_all.py)
- [tests/programs/run_all.py](tests/programs/run_all.py)
- [tests/reflected/compile_itself.py](tests/reflected/compile_itself.py)
- [tests/standalone/run_all.py](tests/standalone/run_all.py)
- [tests/syntax/run_all.py](tests/syntax/run_all.py)
- [tests/test-runners/run_all.py](tests/test-runners/run_all.py)

</details>



This page documents Nuitka's development infrastructure, including the testing framework, code quality tools, and CI/CD pipeline. Understanding these systems is essential for contributing to Nuitka development and verifying compilation correctness.

**Related Pages**: For plugin development, see [Plugin Architecture](#3). For the main compilation pipeline, see [Core Compilation Pipeline](#2).

## Testing Framework Architecture

Nuitka's testing framework validates compilation correctness by comparing Nuitka-compiled program output against CPython execution. The framework supports multiple test categories, selective execution modes, and automated verification of standalone packaging.

### Core Testing Infrastructure

The testing infrastructure is centered around `nuitka/tools/testing/Common.py`, which provides shared utilities for all test runners:

**Testing Framework Core Components**

```mermaid
flowchart TB
    subgraph "Common.py Core Functions"
        setup["setup(suite, needs_io_encoding)
        Line 142-186
        Initialize PYTHON env, python_version"]
        
        compareWithCPython["compareWithCPython(dirname, filename, extra_flags)
        Line 458-521
        Main test execution dispatcher"]
        
        createSearchMode["createSearchMode()
        Line 810-914
        Parse CLI options, return SearchMode"]
        
        scanDirectoryForTestCases["scanDirectoryForTestCases(dirname)
        Line 1182-1233
        Find .py files, apply decideFilenameVersionSkip"]
    end
    
    subgraph "Test Runners"
        basics["tests/basics/run_all.py
        Basic functionality tests"]
        standalone["tests/standalone/run_all.py
        Standalone packaging tests"]
        programs["tests/programs/run_all.py
        Multi-module programs"]
        onefile["tests/onefile/run_all.py
        Single-file executables"]
        optimizations["tests/optimizations/run_all.py
        XML-based optimization verification"]
        reflected["tests/reflected/compile_itself.py
        Self-compilation passes"]
    end
    
    subgraph "Output Comparison"
        compareTool["bin/compare_with_cpython
        Subprocess execution"]
        mainModule["nuitka.tools.testing.compare_with_cpython.__main__
        main() function line 181-875"]
        getCPythonResults["getCPythonResults()
        Line 116-178 with caching"]
        compareOutput["compareOutput()
        stdout/stderr/exit_code validation"]
    end
    
    basics --> setup
    standalone --> setup
    programs --> setup
    onefile --> setup
    
    basics --> scanDirectoryForTestCases
    standalone --> scanDirectoryForTestCases
    
    basics --> createSearchMode
    standalone --> createSearchMode
    
    compareWithCPython --> compareTool
    compareTool --> mainModule
    mainModule --> getCPythonResults
    mainModule --> compareOutput
    
    reflected --> setup
    optimizations --> setup
```

Sources: [nuitka/tools/testing/Common.py:142-186](), [nuitka/tools/testing/Common.py:458-521](), [nuitka/tools/testing/Common.py:810-914](), [nuitka/tools/testing/Common.py:1182-1233](), [bin/compare_with_cpython:1-38](), [nuitka/tools/testing/compare_with_cpython/__main__.py:181-875](), [tests/basics/run_all.py:1-125](), [tests/standalone/run_all.py:1-317](), [tests/reflected/compile_itself.py:1-535]()

### Test Categories

Each test category validates a specific aspect of Nuitka compilation:

| Test Suite | Entry Point | Purpose | Extra Flags | Key Validation |
|------------|-------------|---------|-------------|----------------|
| **Basics** | `tests/basics/run_all.py` | Core Python features | `--nofollow-imports`, `--file-reference-choice=original` | Output comparison |
| **Standalone** | `tests/standalone/run_all.py` | Standalone mode packaging | `--mode=standalone` (via project options) | `checkLoadedFileAccesses()` runtime tracing |
| **Programs** | `tests/programs/run_all.py` | Multi-module programs | `--follow-imports`, `two_step_execution` | Module recursion |
| **Packages** | `tests/packages/run_all.py` | Package compilation | `--mode=module`, `two_step_execution` | Package structure |
| **Onefile** | `tests/onefile/run_all.py` | Single-file executables | `--mode=onefile` (via project options) | File access validation |
| **Syntax** | `tests/syntax/run_all.py` | Syntax error handling | `expect_failure`, `syntax_errors` | Error message matching |
| **Optimizations** | `tests/optimizations/run_all.py` | Constant folding | `--xml`, `--generate-c-only` | XML tree analysis with `checkSequence()` |
| **Reflection** | `tests/reflected/compile_itself.py` | Self-compilation | Multi-pass with `diffRecursive()` | Build output consistency |
| **Library Modules** | `tests/library/compile_python_modules.py` | Standard library .py files | `--mode=module`, `--nofollow-imports` | Compilation success |
| **Library Extensions** | `tests/library/compile_extension_modules.py` | Extension modules (.so/.pyd) | `--mode=standalone` | Runtime execution |

### Output Comparison System

The `compare_with_cpython` tool executes test programs with both CPython and Nuitka, then validates that outputs match:

**compare_with_cpython Execution Flow**

```mermaid
flowchart LR
    subgraph "main() in __main__.py"
        parseArgs["Parse arguments
        Line 184-289
        filename, flags, modes"]
        
        setupEnv["Setup environment
        Line 328-334
        PYTHONHASHSEED=0"]
        
        buildCommands["Build commands
        Line 385-610
        cpython_cmd, nuitka_cmd1, nuitka_cmd2"]
    end
    
    subgraph "CPython Execution"
        getCPythonResults["getCPythonResults()
        Line 116-178"]
        
        cpythonCache["CPython cache
        getTestingCPythonOutputsCacheDir()
        MD5 hash-based caching"]
        
        cpythonProcess["createProcess(cpython_cmd)
        Execute with PYTHONPATH"]
    end
    
    subgraph "Nuitka Execution"
        twoStepCheck{{"two_step_execution?"}}
        
        compileStep["nuitka_cmd1
        Compile to binary"]
        
        executeStep["nuitka_cmd2
        Run compiled binary"]
        
        oneStepRun["nuitka --run
        Compile and execute"]
    end
    
    subgraph "Comparison"
        compareOutput["compareOutput()
        Compare stdout/stderr/exit_code"]
        
        displayResults["displayOutput()
        Show any differences"]
    end
    
    parseArgs --> setupEnv
    setupEnv --> buildCommands
    
    buildCommands --> getCPythonResults
    getCPythonResults --> cpythonCache
    cpythonCache --> cpythonProcess
    
    buildCommands --> twoStepCheck
    twoStepCheck -->|Yes| compileStep
    compileStep --> executeStep
    twoStepCheck -->|No| oneStepRun
    
    cpythonProcess --> compareOutput
    executeStep --> compareOutput
    oneStepRun --> compareOutput
    
    compareOutput --> displayResults
```

**Key Functions**:
- `main()` [nuitka/tools/testing/compare_with_cpython/__main__.py:181-875](): Parse flags, build commands, execute comparison
- `getCPythonResults()` [nuitka/tools/testing/compare_with_cpython/__main__.py:116-178](): Run CPython with caching
- `compareOutput()` [nuitka/tools/testing/OutputComparison.py](): Validate output matching
- `getTestingCPythonOutputsCacheDir()` [nuitka/tools/testing/Common.py:1173-1180](): Cache directory for CPython outputs

Sources: [nuitka/tools/testing/compare_with_cpython/__main__.py:181-875](), [nuitka/tools/testing/compare_with_cpython/__main__.py:116-178](), [nuitka/tools/testing/Common.py:1173-1180](), [bin/compare_with_cpython:1-38]()

### Core Testing Functions

**Common.py Key Functions**

```mermaid
flowchart TD
    subgraph "Test Environment Setup"
        setup["setup(suite, needs_io_encoding, silent, go_main)
        Line 142-186"]
        
        goMainDir["goMainDir()
        Line 79-84
        cd to test directory"]
        
        parsePythonVersion["_parsePythonVersionOutput(python_binary)
        Line 99-139
        Extract version, arch, vendor"]
    end
    
    subgraph "Test Discovery"
        scanCases["scanDirectoryForTestCases(dirname, template_context)
        Line 1182-1233
        Yield .py files"]
        
        decideSkip["decideFilenameVersionSkip(filename)
        Line 295-389
        Check Python version requirements"]
        
        scanFolders["scanDirectoryForTestCaseFolders(dirname, allow_none)
        Line 1235-1255
        Yield test directories"]
    end
    
    subgraph "Test Execution"
        compareWithCPython["compareWithCPython(dirname, filename, extra_flags, search_mode)
        Line 458-521
        Subprocess to compare_with_cpython"]
        
        checkSucceeds["checkSucceedsWithCPython(filename)
        Line 539-549
        Verify CPython execution"]
        
        executeReferenceChecked["executeReferenceChecked(prefix, names, tests_skipped)
        Line 923-969
        Memory leak detection"]
    end
    
    subgraph "Utilities"
        getTempDir["getTempDir()
        Line 211-236
        tempfile.mkdtemp() with cleanup"]
        
        getTestingCacheDir["getTestingCacheDir()
        Line 1167-1171
        getCacheDir('tests_state')"]
        
        setupCacheHashSalt["setupCacheHashSalt(test_code_path)
        Line 1257-1297
        Git-based cache invalidation"]
    end
    
    setup --> goMainDir
    setup --> parsePythonVersion
    
    scanCases --> decideSkip
    
    compareWithCPython --> getTempDir
    executeReferenceChecked --> getTempDir
```

**Function Reference**:
- `setup()` [nuitka/tools/testing/Common.py:142-186](): Initialize `PYTHON` env var, detect Python version
- `scanDirectoryForTestCases()` [nuitka/tools/testing/Common.py:1182-1233](): Find `.py` test files, apply version filtering
- `compareWithCPython()` [nuitka/tools/testing/Common.py:458-521](): Execute `bin/compare_with_cpython` subprocess
- `decideFilenameVersionSkip()` [nuitka/tools/testing/Common.py:295-389](): Check version suffixes (e.g., `Test27.py`, `Test_2.py`)
- `checkReferenceCount()` [nuitka/tools/testing/Common.py:726-808](): Detect memory leaks via `sys.gettotalrefcount()`

Sources: [nuitka/tools/testing/Common.py:142-186](), [nuitka/tools/testing/Common.py:458-521](), [nuitka/tools/testing/Common.py:1182-1233](), [nuitka/tools/testing/Common.py:295-389](), [nuitka/tools/testing/Common.py:726-808]()

## Test Search and Execution Modes

The testing framework uses `SearchModes` to control test execution patterns, filtering, and resumption capabilities:

### Search Mode System

The `SearchModes` module controls test execution patterns and filtering:

**SearchModes Class Hierarchy**

```mermaid
flowchart TB
    subgraph "SearchModeBase (Line 21-83)"
        baseConsider["consider(dirname, filename)
        Return True to run test"]
        
        baseFinish["finish()
        Cleanup and validation"]
        
        baseAbortOnFinding["abortOnFinding(dirname, filename)
        Check may_fail list"]
        
        baseMatch["_match(dirname, filename, candidate)
        Line 47-71
        Pattern matching logic"]
    end
    
    subgraph "Concrete Modes"
        immediate["SearchModeImmediate
        Line 85-86
        Run all tests"]
        
        byPattern["SearchModeByPattern(start_at)
        Line 89-109
        Start from pattern, run rest"]
        
        resume["SearchModeResume(tests_path, skip)
        Line 111-165
        Resume from cached position"]
        
        coverage["SearchModeCoverage(start_at)
        Line 167-173
        Add 'coverage' extra flag"]
        
        only["SearchModeOnly(start_at)
        Line 175-193
        Run single test only"]
    end
    
    subgraph "createSearchMode() - Line 810-914"
        parseOptions["OptionParser
        --pattern, --all, --jobs, --debug, --commands"]
        
        determineMode["Determine mode from positional_args[0]
        search/resume/skip/only/coverage"]
        
        returnMode["Return SearchMode instance"]
    end
    
    baseConsider --> baseMatch
    
    immediate -.inherits.-> baseConsider
    byPattern -.inherits.-> baseConsider
    resume -.inherits.-> baseConsider
    coverage -.inherits.-> byPattern
    only -.inherits.-> byPattern
    
    parseOptions --> determineMode
    determineMode --> returnMode
```

Sources: [nuitka/tools/testing/SearchModes.py:21-194](), [nuitka/tools/testing/Common.py:810-914]()

### Search Mode Configuration Table

| Search Mode | Command Line | Implementation | Use Case |
|-------------|-------------|----------------|----------|
| **Immediate** | `search` (default) | `SearchModeImmediate` | Run all tests without filtering |
| **Pattern** | `search pattern` or `--pattern=pattern` | `SearchModeByPattern(start_at)` | Run tests matching pattern |
| **Resume** | `resume` | `SearchModeResume(skip=False)` | Continue from last test position |
| **Skip** | `skip` | `SearchModeResume(skip=True)` | Skip to next test after last position |
| **Only** | `only pattern` | `SearchModeOnly(pattern)` | Run only the specified test |
| **Coverage** | `coverage [pattern]` | `SearchModeCoverage(start_at)` | Run with coverage flags |

Sources: [nuitka/tools/testing/SearchModes.py:21-194](), [nuitka/tools/testing/Common.py:810-914]()

**Usage Examples**:

```bash
# Run all tests (default search mode)
python tests/basics/run_all.py

# Start from specific test and continue
python tests/basics/run_all.py search GeneratorTest

# Run only one specific test
python tests/basics/run_all.py only ImportingTest

# Resume from last test that ran
python tests/basics/run_all.py resume

# Skip to next test after last position
python tests/basics/run_all.py skip

# Run with coverage instrumentation
python tests/basics/run_all.py coverage

# Pattern with --all continues after errors
python tests/standalone/run_all.py --all --pattern=PySide

# Increase parallelism
python tests/basics/run_all.py --jobs=8
```

**SearchModeResume Cache Mechanism**:
- Cache file location: `getCacheDir("tests_state")/<md5(tests_path + sys.version).hexdigest()>` [nuitka/tools/testing/SearchModes.py:116-128]()
- Updated after each test: `putTextFileContents(cache_filename, contents=path)` [nuitka/tools/testing/SearchModes.py:149]()
- Deleted on finish: `os.unlink(cache_filename)` [nuitka/tools/testing/SearchModes.py:162]()

Sources: [nuitka/tools/testing/SearchModes.py:111-165](), [nuitka/tools/testing/Common.py:810-914](), [tests/basics/run_all.py:35-105]()

### Runtime Tracing and File Access Validation

Standalone and onefile tests use system tracing tools to verify compiled executables don't access source files:

**Runtime Tracing Flow in Standalone Tests**

```mermaid
flowchart LR
    subgraph "Standalone Test Runner (run_all.py)"
        compileTest["compareWithCPython()
        Line 233-239
        Compile with --mode=standalone"]
        
        parseReport["parseCompilationReport()
        Get binary_filename"]
        
        checkSupport["doesSupportTakingRuntimeTrace()
        Line 262-264"]
    end
    
    subgraph "Runtime Tracing (RuntimeTracing.py)"
        getRuntimeTrace["getRuntimeTraceOfLoadedFiles(command)
        Execute binary with tracing"]
        
        platformCheck{{"Platform?"}}
        
        linuxTrace["Linux: strace -s4096 -e file
        Parse open/openat calls"]
        
        macOSTrace["macOS: dtruss
        Parse open calls"]
        
        windowsSkip["Windows: Not supported
        Return None"]
    end
    
    subgraph "Validation (Common.py)"
        checkAccesses["checkLoadedFileAccesses(loaded_filenames, current_dir)
        Validate file paths"]
        
        allowedPaths["Allowed:
        /lib*, /usr/lib*, /proc, /sys, /dev"]
        
        forbiddenPaths["Forbidden:
        Source paths, /home, /tmp"]
        
        illegalAccesses["Return illegal_accesses list"]
    end
    
    compileTest --> parseReport
    parseReport --> checkSupport
    checkSupport --> getRuntimeTrace
    
    getRuntimeTrace --> platformCheck
    platformCheck --> linuxTrace
    platformCheck --> macOSTrace
    platformCheck --> windowsSkip
    
    linuxTrace --> checkAccesses
    macOSTrace --> checkAccesses
    
    checkAccesses --> allowedPaths
    checkAccesses --> forbiddenPaths
    allowedPaths --> illegalAccesses
    forbiddenPaths --> illegalAccesses
```

**Key Functions**:
- `getRuntimeTraceOfLoadedFiles()` [nuitka/tools/testing/RuntimeTracing.py](): Execute binary with `strace`/`dtruss`
- `checkLoadedFileAccesses()` [nuitka/tools/testing/Common.py](): Validate no source files accessed
- `displayRuntimeTraces()` [nuitka/tools/testing/Common.py:584-604](): Show trace on error

**Validation in run_all.py**:
```python
# tests/standalone/run_all.py:261-287
loaded_filenames = getRuntimeTraceOfLoadedFiles(
    logger=test_logger, command=[binary_filename]
)
illegal_accesses = checkLoadedFileAccesses(
    loaded_filenames=loaded_filenames, current_dir=os.getcwd()
)
if illegal_accesses:
    displayError(None, filename)
    displayRuntimeTraces(test_logger, binary_filename)
    search_mode.onErrorDetected(1)
```

Sources: [tests/standalone/run_all.py:261-287](), [tests/onefile/run_all.py:166-188](), [nuitka/tools/testing/Common.py:584-604]()

## Code Quality Tools

Nuitka uses automated code quality tools to maintain consistency and catch errors.

### PyLint Static Analysis

The PyLint integration provides Python code linting with Nuitka-specific configurations:

**PyLint Execution Flow**

```mermaid
flowchart TB
    subgraph "pylint.__main__.py (Line 35-170)"
        parseArgs["Parse arguments
        --diff, --unpushed, --verbose"]
        
        determineFiles["Determine files to check
        getModifiedPaths() or default targets"]
        
        scanTargets["scanTargets(files, suffixes)
        Filter .py and .scons files"]
    end
    
    subgraph "PyLint.py (Line 149-330)"
        getOptions["getOptions()
        Line 149-208
        Build PyLint option list"]
        
        checkVersion["checkVersion()
        Line 21-44
        Verify pylint installed"]
        
        executePyLint["executePyLint(filenames, show_todo, verbose, one_by_one)
        Line 304-330"]
        
        cleanupOutput["_cleanupPylintOutput(output)
        Line 214-239
        Filter noise from output"]
    end
    
    subgraph "Disabled Checks"
        disabledGlobal["Global disables:
        I0011, I0012, E1103, W0632
        C0123, C0411, C0413
        inconsistent-return-statements
        import-outside-toplevel"]
        
        disabledVersion["Version-specific:
        bad-whitespace (< 2.17)
        unnecessary-lambda-assignment (>= 2.17)"]
    end
    
    parseArgs --> determineFiles
    determineFiles --> scanTargets
    scanTargets --> checkVersion
    checkVersion --> getOptions
    getOptions --> executePyLint
    executePyLint --> cleanupOutput
    
    getOptions --> disabledGlobal
    getOptions --> disabledVersion
```

**PyLint Configuration**:
- Default options: [nuitka/tools/quality/pylint/PyLint.py:154-188]()
- Max line length: 125
- Max args: 11
- Max nested blocks: 10
- Disabled checks: [nuitka/tools/quality/pylint/PyLint.py:47-147]()

**Usage**:
```bash
# Check all code
python -m nuitka.tools.quality.pylint

# Check modified files
python -m nuitka.tools.quality.pylint --diff

# Check unpushed commits
python -m nuitka.tools.quality.pylint --unpushed

# Check specific files
python -m nuitka.tools.quality.pylint nuitka/MainControl.py

# One-by-one for detailed output
python -m nuitka.tools.quality.pylint --one-by-one bin/nuitka
```

Sources: [nuitka/tools/quality/pylint/__main__.py:35-170](), [nuitka/tools/quality/pylint/PyLint.py:21-347]()

### Codespell Spell Checking

Codespell validates spelling in code comments and documentation:

**Codespell Integration**

```mermaid
flowchart LR
    subgraph "codespell.__main__.py (Line 89-154)"
        parseOptions["Parse options
        --verbose, --write"]
        
        resolvePatterns["resolveShellPatternToFilenames()
        Default: bin, nuitka, rpm, misc, tests/*/run_all.py"]
        
        scanFiles["scanTargets()
        Filter .py, .rst, .txt, .md, .c, .h"]
    end
    
    subgraph "runCodespell() (Line 32-86)"
        getCodespellBinary["getExecutablePath('codespell')
        Check Scripts/ on Windows"]
        
        buildCommand["Build command:
        codespell -f -I codespell-ignore.txt"]
        
        callProcess["callProcess(command)
        Execute codespell"]
        
        applyReplacements["Apply custom replacements
        Line 78-84
        organisational, Developer Manual"]
    end
    
    subgraph "Ignore List"
        ignoreFile["misc/codespell-ignore.txt
        Line 1-12
        asend, compiletime, connexion"]
    end
    
    parseOptions --> resolvePatterns
    resolvePatterns --> scanFiles
    scanFiles --> getCodespellBinary
    getCodespellBinary --> buildCommand
    buildCommand --> ignoreFile
    buildCommand --> callProcess
    callProcess --> applyReplacements
```

**Ignored Words**: [misc/codespell-ignore.txt:1-12]()
- `asend` - async generator method
- `compiletime` - Nuitka terminology
- `connexion` - Package name
- `NotIn` - Operator name
- `thirdparty` - isort category

Sources: [nuitka/tools/quality/codespell/__main__.py:32-154](), [misc/codespell-ignore.txt:1-12]()

### Source File Scanning

The `ScanSources.py` module provides file discovery for quality tools:

**File Discovery Functions**

```mermaid
flowchart TD
    subgraph "ScanSources.py"
        scanTargets["scanTargets(positional_args, suffixes, ignore_list)
        Line 64-72
        Process directories and files"]
        
        addFromDirectory["_addFromDirectory(path, suffixes, ignore_list)
        Line 15-61
        Walk directory tree"]
        
        isPythonFile["isPythonFile(filename, effective_filename)
        Line 75-94
        Check extension or shebang"]
    end
    
    subgraph "Filtering Logic"
        defaultIgnore["Default ignore:
        inline_copy, __pycache__
        .build, .dist, .egg-info
        CPython*, venv_*"]
        
        extensionCheck["Extension check:
        .py, .pyw, .scons"]
        
        shebangCheck["Shebang check:
        #!/usr/bin/env python"]
    end
    
    subgraph "Usage by Tools"
        pylintUsage["PyLint: suffixes=('.py', '.scons')"]
        codespellUsage["Codespell: suffixes=('.py', '.rst', '.txt', '.md', '.c', '.h')"]
        autoformatUsage["Autoformat: suffixes based on file type"]
    end
    
    scanTargets --> addFromDirectory
    addFromDirectory --> defaultIgnore
    addFromDirectory --> isPythonFile
    
    isPythonFile --> extensionCheck
    isPythonFile --> shebangCheck
    
    scanTargets --> pylintUsage
    scanTargets --> codespellUsage
    scanTargets --> autoformatUsage
```

**Key Functions**:
- `scanTargets()` [nuitka/tools/quality/ScanSources.py:64-72](): Iterate positional args, delegate to `_addFromDirectory()`
- `_addFromDirectory()` [nuitka/tools/quality/ScanSources.py:15-61](): Walk directory, filter by suffix and ignore patterns
- `isPythonFile()` [nuitka/tools/quality/ScanSources.py:75-94](): Check `.py` extension or Python shebang

Sources: [nuitka/tools/quality/ScanSources.py:1-111]()

### Git Integration

The `Git.py` module provides Git repository operations for quality tools:

**Git Utility Functions**

```mermaid
flowchart LR
    subgraph "Git.py Core Functions"
        getModifiedPaths["getModifiedPaths()
        Line 82-101
        git diff + git diff --cached"]
        
        getUnPushedPaths["getUnPushedPaths()
        Line 125-143
        git diff @{upstream}"]
        
        getCurrentBranchName["getCurrentBranchName()
        Line 113-122
        git branch --show-current"]
        
        getCheckoutFileChangeDesc["getCheckoutFileChangeDesc(staged)
        Line 64-79
        git diff-index with parsing"]
    end
    
    subgraph "Staged Content Operations"
        getFileHashContent["getFileHashContent(object_hash)
        Line 146-147
        git cat-file -p"]
        
        putFileHashContent["putFileHashContent(filename)
        Line 150-160
        git hash-object -w --stdin"]
        
        updateGitFile["updateGitFile(path, orig_hash, new_hash, staged)
        Line 176-230
        Generate and apply patch"]
    end
    
    subgraph "Usage in Tools"
        pylintDiff["PyLint --diff mode
        Check modified files"]
        
        autoformatStaged["Autoformat staged files
        Pre-commit hook integration"]
    end
    
    getModifiedPaths --> pylintDiff
    getCheckoutFileChangeDesc --> autoformatStaged
    putFileHashContent --> autoformatStaged
    updateGitFile --> autoformatStaged
```

**Usage in PyLint**:
```python
# nuitka/tools/quality/pylint/__main__.py:117-130
if options.diff:
    positional_args = [
        filename
        for filename in getModifiedPaths()
        if isPythonFile(filename)
        if not isIgnoredFile(filename)
    ]
```

Sources: [nuitka/tools/quality/Git.py:1-247](), [nuitka/tools/quality/pylint/__main__.py:117-130]()

## Self-Compilation Testing

The reflection test (`tests/reflected/compile_itself.py`) verifies Nuitka can compile itself through multiple passes:

**Self-Compilation Multi-Pass Verification**

```mermaid
flowchart TD
    subgraph "PASS 1: executePASS1() Line 189-305"
        listPackages["PACKAGE_LIST
        Line 59-83
        nuitka, nuitka/nodes, etc."]
        
        compileModules["For each package:
        nuitka --mode=module --nofollow-imports"]
        
        compileRunner["Compile nuitka-runner.py
        to nuitka.exe/nuitka.bin"]
        
        copyDataFiles["Copy data files:
        Backend.scons, templates_c/,
        standard.nuitka-package.config.yml"]
    end
    
    subgraph "PASS 2: executePASS2() Line 384-411"
        useCompiledNuitka["Use nuitka.exe to recompile
        all sources"]
        
        diffRecursive["diffRecursive(module.build, target_dir)
        Line 95-182
        Compare generated .c files"]
        
        verifyIdentical["Verify build outputs identical"]
    end
    
    subgraph "PASS 3: executePASS3() Line 414-456"
        compileStandalone["Compile full standalone:
        --follow-imports
        --include-package=nuitka.plugins.standard"]
        
        generateReport["Generate compilation-report-pass3.xml
        Line 444"]
    end
    
    subgraph "PASS 4: executePASS4() Line 459-470"
        useStandaloneBinary["Use standalone binary
        getCompilationOutputBinary()"]
        
        recompileAgain["compileAndCompareWith()
        Line 308-381
        Recompile all sources"]
        
        finalVerification["Final diffRecursive() check"]
    end
    
    subgraph "PASS 5: executePASS5() Line 473-506"
        compilePackage["Compile entire nuitka package
        --mode=module nuitka/"]
        
        cleanupExtension["Delete nuitka.so/nuitka.pyd"]
    end
    
    listPackages --> compileModules
    compileModules --> compileRunner
    compileRunner --> copyDataFiles
    
    copyDataFiles --> useCompiledNuitka
    useCompiledNuitka --> diffRecursive
    diffRecursive --> verifyIdentical
    
    verifyIdentical --> compileStandalone
    compileStandalone --> generateReport
    
    generateReport --> useStandaloneBinary
    useStandaloneBinary --> recompileAgain
    recompileAgain --> finalVerification
    
    finalVerification --> compilePackage
    compilePackage --> cleanupExtension
```

**Key Validation Function**:
```python
# tests/reflected/compile_itself.py:95-182
def diffRecursive(dir1, dir2):
    """Compare build outputs recursively, ignoring binary files."""
    # Skip: .o, .os, .obj, .dblite, .bin, .const
    # Compare: .c, .h files line-by-line with difflib.unified_diff()
    return has_differences
```

**Package List** [tests/reflected/compile_itself.py:59-83]():
- `nuitka`, `nuitka/nodes`, `nuitka/specs`, `nuitka/tree`
- `nuitka/importing`, `nuitka/build`, `nuitka/freezer`
- `nuitka/code_generation`, `nuitka/optimizations`
- `nuitka/plugins`, `nuitka/plugins/standard`
- Commercial packages excluded if not available

Sources: [tests/reflected/compile_itself.py:189-516](), [tests/reflected/compile_itself.py:95-182](), [tests/reflected/compile_itself.py:59-83]()

## Library Compilation Testing

Two test suites validate standard library compilation:

### Extension Module Testing

`tests/library/compile_extension_modules.py` compiles all `.so`/`.pyd` extension modules:

**Extension Module Compilation Flow**

```mermaid
flowchart TB
    subgraph "Main Entry Point"
        main["main()
        Line 74-229"]
        
        setupTest["setup(suite='extension_modules')
        createSearchMode()"]
        
        compileLibraryTest["compileLibraryTest(search_mode, stage_dir, decide, action)
        From Common.py"]
    end
    
    subgraph "decide() Filter - Line 82-101"
        findExtensions["Find .so and .pyd files
        Skip libpython*.so"]
        
        ignorePackages["Ignore: matplotlib, black, Cython, msgpack, numba
        Line 67-71"]
        
        deduplicate["Deduplicate by first_part
        Track in done set"]
    end
    
    subgraph "action() Compile - Line 106-226"
        generateImporter["Generate importer.py
        Line 130-161
        # nuitka-project: options
        import module_name"]
        
        detectPlugins["Detect plugins:
        PySide2/6, PyQt5/6, or no-qt"]
        
        compileStandalone["nuitka --standalone --run
        --noinclude-default-mode=error"]
        
        validateRuntime["getRuntimeTraceOfLoadedFiles()
        checkLoadedFileAccesses()
        Verify output == b'OK.'"]
    end
    
    setupTest --> compileLibraryTest
    compileLibraryTest --> findExtensions
    findExtensions --> ignorePackages
    ignorePackages --> deduplicate
    
    deduplicate --> generateImporter
    generateImporter --> detectPlugins
    detectPlugins --> compileStandalone
    compileStandalone --> validateRuntime
```

**Plugin Detection Logic** [tests/library/compile_extension_modules.py:131-142]():
```python
plugin_names = set(["pylint-warnings"])
if module_name.hasNamespace("PySide2"):
    plugin_names.add("pyside2")
elif module_name.hasNamespace("PySide6"):
    plugin_names.add("pyside6")
elif module_name.hasNamespace("PyQt5"):
    plugin_names.add("pyqt5")
elif module_name.hasNamespace("PyQt6"):
    plugin_names.add("pyqt6")
else:
    plugin_names.add("no-qt")
```

Sources: [tests/library/compile_extension_modules.py:74-250](), [tests/library/compile_extension_modules.py:131-142]()

### Python Module Testing

`tests/library/compile_python_modules.py` compiles all `.py` standard library modules:

**Python Module Compilation Flow**

```mermaid
flowchart LR
    subgraph "Main Execution"
        setup["setup(suite='python_modules')
        Line 40"]
        
        compileLibraryTest["compileLibraryTest()
        Stage dir based on Python version/arch"]
    end
    
    subgraph "decide() Filter - Line 69-75"
        filterPython["filename.endswith('.py')
        filename.count('.') == 1"]
        
        ignoreList["Ignore:
        __phello__.foo.py
        idnadata, test_spin.py"]
    end
    
    subgraph "action() Compile - Line 78-122"
        determineTarget["Determine target:
        __init__.py -> package name
        module.py -> module name"]
        
        compileModule["nuitka --mode=module
        --output-dir=stage_dir
        --nofollow-imports"]
        
        handleError["On CalledProcessError:
        checkCompilesNotWithCPython()
        Verify CPython also fails"]
        
        cleanup["os.unlink() .so/.pyd file"]
    end
    
    setup --> compileLibraryTest
    compileLibraryTest --> filterPython
    filterPython --> ignoreList
    
    ignoreList --> determineTarget
    determineTarget --> compileModule
    compileModule --> handleError
    compileModule --> cleanup
```

**Late Syntax Errors** [tests/library/compile_python_modules.py:60-66]():
Some files compile with `compileall` but have runtime syntax errors:
- `_identifier.py`, `bench.py`, `_tweedie_compound_poisson.py`, `session.py`

Sources: [tests/library/compile_python_modules.py:40-153](), [tests/library/compile_python_modules.py:60-66]()

## Development Environment Setup

### Required Dependencies

Development dependencies are specified in `requirements-devel.txt`:

| Category | Packages | Minimum Python | Purpose |
|----------|----------|----------------|---------|
| **Performance** | `ordered-set==4.1.0`, `orderedset==2.0.3` | 3.7 / 2.7-3.6 | Speed up Nuitka compilation |
| **Testing** | `subprocess32==3.5.4` | 2.7 | Timeout features for tests |
| **Linting** | `pylint==3.0.3`, `astroid==3.0.2` | 3.9+ | Static analysis |
| **RST Linting** | `restructuredtext-lint==1.4.0`, `Pygments==2.15.1`, `rstcheck==6.2.0` | 3.9+ | Documentation validation |
| **Formatting** | `black==24.10.0`, `isort==5.13.2`, `toml>=0.10.1` | 3.9+ | Code formatting |
| **YAML Tools** | `yamllint==1.28.0`, `ruamel.yaml==0.17.21` | 3.9+ | YAML validation/formatting |
| **Other Format** | `rstfmt==0.0.14`, `mdformat==0.7.16` with plugins | 3.9+ | Documentation formatting |
| **JSON Schema** | `jsonschema==4.6.0`, `deepdiff==8.6.1` | 3.9+ | Configuration validation |
| **Spell Check** | `codespell` | 3.9+ | Spell checking |
| **Documentation** | `doxypypy==0.8.8.6` | 2.7+ | API doc generation |
| **Templates** | `Jinja2==2.11.3` / `3.1.4` | 2.7 / 3.7+ | Code generation |
| **Progress** | `tqdm==4.64.1` / `4.66.4` | <3.7 / 3.7+ | Progress bars |
| **Packaging** | `virtualenv`, `pytest`, `wheel` | Various | Distribution testing |
| **Compression** | `zstandard>=0.15` | 3.5+ | Onefile mode |
| **Plugin Config** | `pyyaml==5.4.1` / `5.3.1` / `6.0.1` | 2.7 / 3.5 / 3.6+ | Plugin system |

Sources: [requirements-devel.txt:1-74](), [requirements.txt:1-46]()

### Installation

```bash
# Clone repository
git clone https://github.com/Nuitka/Nuitka
cd Nuitka

# Install development dependencies
pip install -r requirements-devel.txt

# Install Nuitka in development mode
pip install -e .

# Run tests
python tests/basics/run_all.py
```

### Running Tests

```bash
# All basic tests
python tests/basics/run_all.py

# Specific test category
python tests/standalone/run_all.py
python tests/programs/run_all.py
python tests/onefile/run_all.py

# With search modes
python tests/basics/run_all.py search GeneratorTest
python tests/basics/run_all.py only ImportingTest.py
python tests/basics/run_all.py resume

# Self-compilation verification
python tests/reflected/compile_itself.py

# Library compilation
python tests/library/compile_python_modules.py
python tests/library/compile_extension_modules.py

# Optimization verification
python tests/optimizations/run_all.py
```

### Running Quality Checks

```bash
# PyLint all code
python -m nuitka.tools.quality.pylint

# PyLint modified files only
python -m nuitka.tools.quality.pylint --diff

# Codespell check
python -m nuitka.tools.quality.codespell

# Codespell fix
python -m nuitka.tools.quality.codespell --write
```

Sources: [tests/basics/run_all.py:35-105](), [tests/standalone/run_all.py:116-296](), [nuitka/tools/quality/pylint/__main__.py:35-170](), [nuitka/tools/quality/codespell/__main__.py:89-154]()

## Release Process and Distribution

Nuitka includes comprehensive tooling for managing releases, package distribution, and quality assurance.

### Release Automation Infrastructure

```mermaid
flowchart TD
    subgraph "Release Management Tools"
        MakeRelease["make-release.py
        Main release orchestrator"]
        CheckRelease["check-release.py  
        Pre-release validation"]
        UploadRelease["upload-release.py
        Distribution to PyPI, repositories"]
    end
    
    subgraph "Quality Gates"
        QualityChecks["Quality checks
        PyLint, RestLint, YamlLint"]
        TestSuites["Full test suite execution
        All test categories"]
        DocumentationBuild["Documentation generation
        Sphinx, manual builds"]
    end
    
    subgraph "Package Building"
        SourceDist["Source distribution
        python setup.py sdist"]
        WheelBuild["Wheel building
        Multiple platforms"]
        DebianPackaging["Debian package
        debian/ directory"]
        RPMPackaging["RPM package  
        rpm/ specifications"]
    end
    
    subgraph "Distribution Targets"
        PyPIUpload["PyPI upload
        twine upload"]
        GitHubRelease["GitHub release
        Tag and assets"]
        RepositoryUpload["Linux repository upload
        apt, yum repositories"]
    end
    
    MakeRelease --> QualityChecks
    QualityChecks --> TestSuites
    TestSuites --> DocumentationBuild
    DocumentationBuild --> SourceDist
    SourceDist --> WheelBuild
    WheelBuild --> DebianPackaging
    DebianPackaging --> RPMPackaging
    
    CheckRelease --> QualityChecks
    UploadRelease --> PyPIUpload
    UploadRelease --> GitHubRelease  
    UploadRelease --> RepositoryUpload
```

### Development Environment Setup

#### Required Development Dependencies

| Category | Packages | Purpose | Used By |
|----------|----------|---------|---------|
| **Code Quality** | `pylint`, `black`, `isort`, `codespell` | Static analysis and formatting | Quality tools, CI |
| **Documentation** | `sphinx`, `mdformat`, `rstfmt` | Documentation generation | Release process |
| **Testing** | `pytest`, `lxml` | Test execution and XML parsing | Test suites |
| **Performance** | `ordered-set`, `tqdm` | Optimization and progress display | Core compilation |
| **Packaging** | `zstandard`, `wheel` | Compression and distribution | Onefile mode, releases |
| **Template Rendering** | `Jinja2` | Code generation templates | C code generation |

Sources: [requirements-devel.txt:1-75](), [requirements.txt:1-47]()

#### Test Execution Commands

```bash
# Run all test suites
python -m nuitka.tools.testing.run_nuitka_tests

# Run specific test categories  
python tests/basics/run_all.py search pattern
python tests/standalone/run_all.py coverage
python tests/programs/run_all.py only specific_test
python tests/reflected/compile_itself.py

# Search mode examples
python tests/basics/run_all.py search --pattern=Generator
python tests/standalone/run_all.py resume  
python tests/optimizations/run_all.py coverage
```

Sources: [tests/basics/run_all.py:35-105](), [tests/standalone/run_all.py:116-296](), [tests/reflected/compile_itself.py:508-516]()

## Optimization Tests

Nuitka includes specific tests to verify that code optimizations are working correctly:

```mermaid
flowchart TD
    subgraph "Optimization Tests"
        OM["Optimization Modules"] --> XML["XML Tree Generation"]
        XML --> CT["Constant Tracking"]
        XML --> VAROPT["Variable Optimization"]
        XML --> SF["Static Function Calls"]
        CT --> VERIFY["Verification"]
    end
    
    OM --> EXP["Expected Optimizations"]
    VERIFY -->|compare with| EXP
```

Sources: [tests/optimizations/run_all.py:1-274]()

## Pylint Warnings Plugin

Nuitka includes a plugin for managing pylint warnings in the codebase:

```mermaid
flowchart LR
    subgraph "PyLint Warnings System"
        PYF["Python Files"] --> PL["PyLint Execution"]
        PL --> PWP["Pylint-Warnings Plugin"]
        PWP --> WR["Warnings Report"]
    end
    
    subgraph "Warning Categories"
        DC["Deprecated Constructs"]
        UF["Undefined Functions"]
        UV["Unused Variables"]
        IS["Import Style Issues"]
    end
    
    PWP --> DC
    PWP --> UF
    PWP --> UV
    PWP --> IS
```

Sources: [nuitka/tools/quality/pylint/PyLint.py:46-206]()

## Testing Performance Tools

The testing framework includes tools to measure performance:

```mermaid
flowchart TD
    subgraph "Performance Testing"
        PT["Performance Tests"]
        TM["Timing Measurements"]
        RT["Runtime Tracing"]
    end
    
    PT -->|executes| TM
    PT -->|uses| RT
    
    TM -->|reports| CE["Compilation Efficiency"]
    RT -->|reports| RM["Runtime Memory Usage"]
    RT -->|reports| RF["Runtime File Access"]
```

Sources: [nuitka/tools/testing/Common.py:575-621](), [nuitka/tools/testing/RuntimeTracing.py]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/compare_with_cpython](bin/compare_with_cpython)
- [nuitka/tools/testing/Common.py](nuitka/tools/testing/Common.py)
- [nuitka/tools/testing/SearchModes.py](nuitka/tools/testing/SearchModes.py)
- [nuitka/tools/testing/compare_with_cpython/__main__.py](nuitka/tools/testing/compare_with_cpython/__main__.py)
- [tests/basics/run_all.py](tests/basics/run_all.py)
- [tests/library/compile_extension_modules.py](tests/library/compile_extension_modules.py)
- [tests/library/compile_python_modules.py](tests/library/compile_python_modules.py)
- [tests/onefile/run_all.py](tests/onefile/run_all.py)
- [tests/optimizations/run_all.py](tests/optimizations/run_all.py)
- [tests/packages/run_all.py](tests/packages/run_all.py)
- [tests/programs/run_all.py](tests/programs/run_all.py)
- [tests/reflected/compile_itself.py](tests/reflected/compile_itself.py)
- [tests/standalone/run_all.py](tests/standalone/run_all.py)
- [tests/syntax/run_all.py](tests/syntax/run_all.py)
- [tests/test-runners/run_all.py](tests/test-runners/run_all.py)

</details>



The Nuitka Testing Framework validates correctness and compatibility of the Nuitka compiler by comparing compiled program behavior against CPython. The framework includes test runners for different compilation modes, utilities for output comparison, and mechanisms for test discovery and execution across Python versions.

## Overview

The testing system consists of:
- **Test runners**: Per-directory `run_all.py` scripts that discover and execute tests
- **Common infrastructure**: [nuitka/tools/testing/Common.py]() provides shared testing utilities
- **Comparison tool**: [bin/compare_with_cpython]() and [nuitka/tools/testing/compare_with_cpython/__main__.py]() compare Nuitka vs CPython execution
- **Search modes**: [nuitka/tools/testing/SearchModes.py]() controls test selection and execution order

Testing Framework Component Architecture

```mermaid
flowchart TD
    TestRunner["tests/*/run_all.py"] --> setup["setup(suite, needs_io_encoding)"]
    TestRunner --> createSearchMode["createSearchMode()"]
    TestRunner --> scanDirectoryForTestCases["scanDirectoryForTestCases(dirname)"]
    
    scanDirectoryForTestCases --> TestFiles["Test .py files"]
    TestFiles --> searchModeConsider["search_mode.consider(dirname, filename)"]
    searchModeConsider --> compareWithCPython["compareWithCPython(dirname, filename, extra_flags)"]
    
    compareWithCPython --> ComparisonTool["bin/compare_with_cpython"]
    ComparisonTool --> getCPythonResults["getCPythonResults(cpython_cmd)"]
    ComparisonTool --> NuitkaCompile["subprocess.Popen(nuitka_cmd)"]
    
    getCPythonResults --> CPythonOutput["stdout, stderr, exit_code"]
    NuitkaCompile --> NuitkaOutput["stdout, stderr, exit_code"]
    
    CPythonOutput --> compareOutput["compareOutput(name, cpython, nuitka)"]
    NuitkaOutput --> compareOutput
    
    setup -.-> getTempDir["getTempDir()"]
    setup -.-> decideFilenameVersionSkip["decideFilenameVersionSkip(filename)"]
```

Sources: [nuitka/tools/testing/Common.py:142-185](), [nuitka/tools/testing/Common.py:458-520](), [nuitka/tools/testing/Common.py:810-913](), [nuitka/tools/testing/compare_with_cpython/__main__.py:181-289]()
</thinking>

## Test Suite Structure

The test suite is organized into directories, each with a `run_all.py` test runner:

| Directory | Purpose | Test Runner |
|-----------|---------|-------------|
| `tests/basics/` | Core language features and basic compilation | [tests/basics/run_all.py]() |
| `tests/syntax/` | Syntax error handling consistency with CPython | [tests/syntax/run_all.py]() |
| `tests/programs/` | Multi-module programs with import recursion | [tests/programs/run_all.py]() |
| `tests/packages/` | Package compilation in module mode | [tests/packages/run_all.py]() |
| `tests/standalone/` | Standalone executable packaging | [tests/standalone/run_all.py]() |
| `tests/onefile/` | Single-file executable generation | [tests/onefile/run_all.py]() |
| `tests/optimizations/` | Static optimization verification via XML output | [tests/optimizations/run_all.py]() |
| `tests/reflected/` | Nuitka self-compilation through multiple passes | [tests/reflected/compile_itself.py]() |
| `tests/library/` | Python stdlib and extension module compilation | [tests/library/compile_python_modules.py](), [tests/library/compile_extension_modules.py]() |

Each test runner follows a similar pattern: call `setup()`, create a search mode, scan for test files, and execute tests using `compareWithCPython()`.

Sources: [tests/basics/run_all.py:35-106](), [tests/syntax/run_all.py:35-64](), [tests/programs/run_all.py:40-177](), [tests/packages/run_all.py:39-76](), [tests/standalone/run_all.py:112-295](), [tests/onefile/run_all.py:62-192](), [tests/optimizations/run_all.py:47-252](), [tests/reflected/compile_itself.py:508-516](), [tests/library/compile_python_modules.py:40-135](), [tests/library/compile_extension_modules.py:74-228]()

## Core Testing Infrastructure

### Common.py Testing Utilities

The [nuitka/tools/testing/Common.py]() module provides the foundation for all test runners:

**Key Functions:**

```mermaid
classDiagram
    class Common {
        +setup(suite, needs_io_encoding, silent, go_main)
        +createSearchMode() SearchModeBase
        +scanDirectoryForTestCases(dirname) iterator
        +compareWithCPython(dirname, filename, extra_flags, search_mode)
        +decideFilenameVersionSkip(filename) bool
        +getTempDir() str
        +getDebugPython() str
        +checkSucceedsWithCPython(filename) bool
    }
    
    class setup {
        +Initializes test environment
        +Sets PYTHON env var
        +Detects Python version/arch/vendor
        +Returns python_version tuple
    }
    
    class scanDirectoryForTestCases {
        +Yields test filenames from directory
        +Filters by .py extension
        +Handles .j2 Jinja2 templates
        +Applies decideFilenameVersionSkip()
    }
    
    class compareWithCPython {
        +Invokes bin/compare_with_cpython
        +Passes extra_flags to comparison tool
        +Handles test variations via OrderedDict
        +Calls search_mode.onErrorDetected() on failure
    }
    
    class decideFilenameVersionSkip {
        +Checks filename suffixes like "27.py", "38.py"
        +Skips tests not compatible with current Python
        +Handles "_2.py" for Python 2 only tests
        +Checks commercial version requirements
    }
```

**Initialization Flow:**

The `setup()` function ([nuitka/tools/testing/Common.py:142-185]()) performs:
1. Calls `goMainDir()` to change to test directory
2. Sets `PYTHON` environment variable if not set
3. Detects Python version using `_parsePythonVersionOutput()` ([nuitka/tools/testing/Common.py:99-139]())
4. Sets `COVERAGE_FILE` environment variable
5. Returns the detected Python version tuple

**Test Discovery:**

`scanDirectoryForTestCases()` ([nuitka/tools/testing/Common.py:1182-1232]()) discovers test files by:
1. Listing files in the given directory
2. Filtering for `.py` files (excluding `.py.j2` duplicates)
3. Excluding build directories (`.build`, `.dist`, `.app`)
4. Applying `decideFilenameVersionSkip()` for version compatibility
5. Processing Jinja2 templates if `template_context` is provided

Sources: [nuitka/tools/testing/Common.py:142-185](), [nuitka/tools/testing/Common.py:1182-1232](), [nuitka/tools/testing/Common.py:295-389](), [nuitka/tools/testing/Common.py:458-520]()

## CPython Comparison Mechanism

### compare_with_cpython Tool

The comparison tool ([bin/compare_with_cpython](), [nuitka/tools/testing/compare_with_cpython/__main__.py]()) executes tests with both CPython and Nuitka, comparing outputs.

**Execution Modes:**

```mermaid
flowchart TD
    ComparisonTool["compare_with_cpython main()"] --> ParseArgs["Parse arguments from sys.argv"]
    
    ParseArgs --> TwoStepCheck{"two_step_execution?"}
    TwoStepCheck --> |"No"| OneStep["nuitka_cmd = nuitka --run filename"]
    TwoStepCheck --> |"Yes"| TwoStep["nuitka_cmd1 = nuitka filename<br/>nuitka_cmd2 = ./filename.bin"]
    
    OneStep --> RunNuitka1["createProcess(nuitka_cmd)"]
    TwoStep --> RunNuitka2["executeProcess(nuitka_cmd1)<br/>createProcess(nuitka_cmd2)"]
    
    ComparisonTool --> RunCPython["getCPythonResults(cpython_cmd, cpython_cached)"]
    RunCPython --> CheckCache{"Cache exists?"}
    CheckCache --> |"Yes"| LoadCache["Load from cache file"]
    CheckCache --> |"No"| ExecuteCPython["_getCPythonResults(cpython_cmd)"]
    ExecuteCPython --> SaveCache["Save to cache if cpython_cached=True"]
    
    LoadCache --> CPythonResults["cpython_time, stdout, stderr, exit_code"]
    SaveCache --> CPythonResults
    
    RunNuitka1 --> NuitkaResults["stdout_nuitka, stderr_nuitka, exit_nuitka"]
    RunNuitka2 --> NuitkaResults
    
    CPythonResults --> Compare["compareOutput() for stdout and stderr"]
    NuitkaResults --> Compare
    Compare --> ExitCodeCheck["Compare exit_cpython vs exit_nuitka"]
    ExitCodeCheck --> Result["sys.exit(0 or error_code)"]
```

**Key Functions:**

- `getCPythonResults()` ([nuitka/tools/testing/compare_with_cpython/__main__.py:116-178]()): Executes CPython with caching
  - Computes MD5 hash of command + file contents + `NUITKA_HASH_SALT`
  - Checks cache in `getTestingCPythonOutputsCacheDir()` 
  - Calls `_getCPythonResults()` if cache miss
  - Stores results in pickle file for reuse

- `_getCPythonResults()` ([nuitka/tools/testing/compare_with_cpython/__main__.py:79-113]()): Actual CPython execution
  - Creates process with `subprocess.Popen()`
  - Retries up to 5 times on permission errors (Windows transient issues)
  - Returns `(cpython_time, stdout, stderr, exit_code)`

- `compareOutput()` (referenced from [nuitka/tools/testing/OutputComparison.py]()): Compares outputs
  - Normalizes line endings and whitespace
  - Handles `ignore_warnings` flag to filter warning messages
  - Handles `syntax_errors` flag for expected syntax errors
  - Returns 0 if outputs match, 1 otherwise

**Compilation Flags:**

The tool supports numerous flags parsed from `sys.argv` ([nuitka/tools/testing/compare_with_cpython/__main__.py:186-289]()):
- Mode flags: `--mode=standalone`, `--mode=onefile`, `--mode=module`, `--mode=package`
- Execution control: `two_step_execution`, `coverage`, `timing`
- Output control: `remove_output`, `silent`, `ignore_stderr`, `ignore_warnings`
- Test expectations: `expect_success`, `expect_failure`, `syntax_errors`
- Nuitka options: Plugin enables/disables, include packages/modules, output directory

Sources: [nuitka/tools/testing/compare_with_cpython/__main__.py:79-178](), [nuitka/tools/testing/compare_with_cpython/__main__.py:181-835](), [bin/compare_with_cpython:1-38]()

## Search Modes

Search modes ([nuitka/tools/testing/SearchModes.py]()) control test selection and execution behavior. Created via `createSearchMode()` ([nuitka/tools/testing/Common.py:810-913]()).

**Search Mode Class Hierarchy:**

```mermaid
classDiagram
    class SearchModeBase {
        +may_fail list
        +consider(dirname, filename) bool
        +finish()
        +abortOnFinding(dirname, filename) bool
        +getExtraFlags(dirname, filename) list
        +mayFailFor(*names)
        +_match(dirname, filename, candidate) bool
        +isCoverage() bool
        +onErrorDetected(message)
    }
    
    SearchModeBase <|-- SearchModeImmediate
    SearchModeBase <|-- SearchModeByPattern
    SearchModeBase <|-- SearchModeResume
    SearchModeByPattern <|-- SearchModeCoverage
    SearchModeByPattern <|-- SearchModeOnly
    
    class SearchModeImmediate {
        <<default>>
        +Executes all tests immediately
        +No filtering
    }
    
    class SearchModeByPattern {
        +active bool
        +start_at str
        +Activates when start_at pattern matches
        +Runs all tests after activation
    }
    
    class SearchModeResume {
        +cache_filename str
        +resume_from str
        +skip bool
        +Resumes from cached test name
        +Uses MD5 hash of test path
    }
    
    class SearchModeCoverage {
        +Returns "coverage" in getExtraFlags()
        +isCoverage() returns True
        +Used with --mode coverage
    }
    
    class SearchModeOnly {
        +done bool
        +Runs single test matching pattern
        +Sets done=True after first match
    }
```

**Command-Line Usage:**

The `createSearchMode()` function parses command-line arguments:

```
# Run all tests
python run_all.py

# Run tests starting from pattern
python run_all.py search pattern_name

# Run only matching test
python run_all.py only test_name

# Resume from cached position
python run_all.py resume

# Skip cached test and continue
python run_all.py skip

# Run in coverage mode
python run_all.py coverage [pattern]

# Additional options
--pattern=name    # Match specific test pattern
--all             # Continue after failures
--jobs=N          # Pass --jobs=N to Nuitka
--debug           # Enable debug checks
--commands        # Show commands being executed
```

**Search Mode Selection Logic:**

The function at [nuitka/tools/testing/Common.py:810-913]() determines the mode:
1. Parses `OptionParser` for flags like `--pattern`, `--all`, `--debug`, `--jobs`
2. Reads positional args for mode: `search`, `resume`, `skip`, `only`, `coverage`
3. Sets `NUITKA_EXTRA_OPTIONS` environment variable with `--debug` and `--jobs` if specified
4. Sets `NUITKA_TRACE_COMMANDS=1` if `--commands` flag present
5. Returns appropriate `SearchMode*` instance

**Cache File Mechanism:**

`SearchModeResume` ([nuitka/tools/testing/SearchModes.py:111-165]()):
- Computes MD5 hash of test path + Python version
- Stores cache file in `getTestingCacheDir()` with hash as filename
- Reads last executed test name from cache
- Activates when current test matches cached name
- Deletes cache file on `finish()` after successful run

Sources: [nuitka/tools/testing/SearchModes.py:21-194](), [nuitka/tools/testing/Common.py:810-913]()

## Version Compatibility Handling

Tests can specify Python version requirements via filename suffixes. The `decideFilenameVersionSkip()` function ([nuitka/tools/testing/Common.py:295-389]()) implements this logic:

**Filename Convention:**

```mermaid
flowchart TD
    Filename["Test filename"] --> CheckSuffix["Check suffix pattern"]
    
    CheckSuffix --> MinVersion["Minimum version: 27.py, 32.py, 33.py,<br/>34.py, 35.py, 36.py, 37.py,<br/>38.py, 39.py, 310.py, 311.py,<br/>312.py, 313.py"]
    CheckSuffix --> MaxVersion["Maximum version: _2.py (Python 2 only),<br/>_37.py (Python ≤3.7),<br/>_311.py (Python ≤3.11)"]
    CheckSuffix --> Commercial["Commercial: 'commercial' in filename"]
    CheckSuffix --> Runner["Runner script: starts with 'run_'"]
    
    MinVersion --> Compare["Compare with _python_version<br/>global variable"]
    MaxVersion --> Compare
    Commercial --> CheckCommercial{"getCommercialVersion() == None?"}
    Runner --> Skip["Always skip"]
    
    CheckCommercial --> |"Yes"| Skip
    CheckCommercial --> |"No"| Compare
    
    Compare --> Result{"Version matches?"}
    Result --> |"Yes"| Include["Include in test run<br/>return True"]
    Result --> |"No"| Skip
    Skip --> Exclude["Exclude from test run<br/>return False"]
```

**Examples:**

| Filename | Meaning | Logic |
|----------|---------|-------|
| `test_feature27.py` | Requires Python ≥2.7 | Skip if `_python_version < (2, 7)` |
| `test_feature38.py` | Requires Python ≥3.8 | Skip if `_python_version < (3, 8)` |
| `test_old_syntax_2.py` | Python 2 only | Skip if `_python_version >= (3,)` |
| `test_walrus_37.py` | Requires Python ≤3.7 | Skip if `_python_version >= (3, 8)` |
| `run_helper.py` | Test runner script | Always skip |
| `CommercialFeatureTest.py` | Commercial version only | Skip if `getCommercialVersion() is None` |

The function is called by `scanDirectoryForTestCases()` ([nuitka/tools/testing/Common.py:1208]()) to filter discovered tests before execution.

Sources: [nuitka/tools/testing/Common.py:295-389](), [nuitka/tools/testing/Common.py:1182-1232]()

## Writing Tests

### Test File Requirements

Tests are standard Python files placed in appropriate test directories. Requirements:

1. **File naming**: Use `.py` extension, optionally with version suffix (e.g., `test_feature38.py`)
2. **Standalone execution**: Test must run with `python test_file.py`
3. **Deterministic output**: Same stdout/stderr on repeated runs
4. **No external dependencies**: Unless specified via `# nuitka-project:` comments or test requirements

**Example Basic Test:**

```python
# tests/basics/MyFeatureTest.py
print("Testing my feature")

def my_function():
    return 42

result = my_function()
assert result == 42
print("Result:", result)
```

### Test Configuration via Comments

Tests can specify Nuitka options using `# nuitka-project:` comments ([nuitka/OptionParsing.py]() handles parsing):

```python
# nuitka-project: --enable-plugin=tk-inter
# nuitka-project: --include-package=my_package
# nuitka-project: --mode=standalone

import tkinter
# ... test code ...
```

### Test Requirements

Specify package requirements in `# nuitka-project-if:` blocks:

```python
# nuitka-project-if: {OS} == "Linux"
# nuitka-project: --linux-icon=icon.png

# Code that only runs on Linux
```

The `checkTestRequirements()` function ([nuitka/tools/testing/Common.py]()) parses these conditionals.

### Test Variations

Tests can define variations using `OrderedDict` passed to `compareWithCPython()`:

```python
# In run_all.py
compareWithCPython(
    dirname=None,
    filename="test.py",
    extra_flags=OrderedDict((
        ("", ["expect_success", "remove_output"]),
        ("variant", ["expect_success", "remove_output", "--python-flag=-m"])
    )),
    search_mode=search_mode
)
```

This runs the test twice: once with default flags, once with the `-m` flag.

Sources: [tests/basics/run_all.py:41-103](), [tests/programs/run_all.py:168-175](), [nuitka/tools/testing/Common.py:416-456]()

## Running Tests

### Running a Complete Test Suite

Navigate to a test directory and run its test runner:

```bash
cd tests/basics
python run_all.py
```

### Search Mode Command-Line Options

```bash
# Run all tests
python run_all.py

# Run specific test
python run_all.py only MyTest.py

# Run tests starting from pattern
python run_all.py search MyTest

# Continue on failures
python run_all.py --all

# Run with coverage
python run_all.py coverage

# Resume from last failed test
python run_all.py resume

# Pass --jobs=8 to Nuitka
python run_all.py --jobs=8

# Enable debug mode
python run_all.py --debug

# Show executed commands
python run_all.py --commands
```

### Environment Variables

- `PYTHON`: Python interpreter to use for tests (default: `sys.executable`)
- `NUITKA_EXTRA_OPTIONS`: Additional flags passed to all Nuitka invocations
- `NUITKA_TEST_SUITE`: Test suite name (set by `setup()`)
- `COVERAGE_FILE`: Coverage output file location
- `PYTHONHASHSEED`: Set to `"0"` for reproducible builds
- `NUITKA_TRACE_COMMANDS`: Set to `"1"` to trace command execution

### Running Individual Tests

Use `compare_with_cpython` directly:

```bash
cd tests/basics
python ../../bin/compare_with_cpython MyTest.py expect_success remove_output
```

This compiles `MyTest.py` with Nuitka, executes both CPython and Nuitka versions, and compares outputs.

Sources: [nuitka/tools/testing/Common.py:810-913](), [bin/compare_with_cpython:1-38](), [tests/basics/run_all.py:35-106]()

## Test Execution Flow

### Typical Test Runner Structure

```mermaid
flowchart TD
    Start["Test runner main()"] --> setup["python_version = setup(suite='basics')"]
    setup --> createSearchMode["search_mode = createSearchMode()"]
    createSearchMode --> scan["for filename in scanDirectoryForTestCases('.')"]
    
    scan --> consider["active = search_mode.consider(None, filename)"]
    consider --> |"False"| scan
    consider --> |"True"| checkReqs["requirements_met, msg = checkTestRequirements(filename)"]
    
    checkReqs --> |"False"| reportSkip["reportSkip(msg, '.', filename)"]
    reportSkip --> scan
    
    checkReqs --> |"True"| buildFlags["extra_flags = ['expect_success', 'remove_output', ...]"]
    buildFlags --> compare["compareWithCPython(None, filename, extra_flags, search_mode)"]
    
    compare --> subprocess["subprocess.call([sys.executable, 'bin/compare_with_cpython', filename, ...])"]
    subprocess --> |"exit_code != 0"| handleError["search_mode.onErrorDetected()"]
    subprocess --> |"exit_code == 0"| scan
    
    handleError --> |"abortOnFinding=True"| Exit["sys.exit(error)"]
    handleError --> |"abortOnFinding=False"| scan
    
    scan --> |"No more files"| finish["search_mode.finish()"]
    finish --> End["Test runner exits"]
```

### compare_with_cpython Execution

```mermaid
sequenceDiagram
    participant TR as Test Runner
    participant CWC as compare_with_cpython
    participant CPython as CPython Process
    participant Nuitka as Nuitka Process
    participant Comp as compareOutput()
    
    TR->>CWC: Execute with arguments
    CWC->>CWC: Parse arguments (two_step, coverage, etc.)
    
    CWC->>CPython: getCPythonResults(cpython_cmd)
    CPython->>CPython: subprocess.Popen(cpython_cmd)
    CPython-->>CWC: stdout_cpython, stderr_cpython, exit_cpython
    
    alt two_step_execution
        CWC->>Nuitka: executeProcess(nuitka_cmd1) - compile
        Nuitka-->>CWC: stdout1, stderr1, exit1
        CWC->>Nuitka: createProcess(nuitka_cmd2) - execute binary
        Nuitka-->>CWC: stdout2, stderr2, exit2
    else one_step_execution
        CWC->>Nuitka: createProcess(nuitka --run filename)
        Nuitka-->>CWC: stdout_nuitka, stderr_nuitka, exit_nuitka
    end
    
    CWC->>Comp: compareOutput("stdout", stdout_cpython, stdout_nuitka)
    Comp-->>CWC: exit_code_stdout
    CWC->>Comp: compareOutput("stderr", stderr_cpython, stderr_nuitka)
    Comp-->>CWC: exit_code_stderr
    CWC->>CWC: Compare exit_cpython vs exit_nuitka
    
    CWC-->>TR: sys.exit(0 or error_code)
```

Sources: [tests/basics/run_all.py:35-106](), [nuitka/tools/testing/Common.py:458-520](), [nuitka/tools/testing/compare_with_cpython/__main__.py:181-835]()

## Implementation Details

### Test Execution Implementation Details

The `compare_with_cpython` tool handles the detailed execution process:

**Two-Step vs One-Step Execution:**
- One-step: `nuitka --run filename.py` (compile and execute in one command)
- Two-step: `nuitka filename.py` then execute the binary separately

**CPython Results Caching:**
The framework caches CPython results using `getCPythonResults()` with MD5 hashing of command + file contents + environment to avoid re-running identical CPython tests.

**Key Execution Functions:**

```mermaid
flowchart TD
    main["main() in compare_with_cpython"] --> ParseArgs["Parse command line arguments"]
    ParseArgs --> BuildCPythonCmd["Build cpython_cmd"]
    ParseArgs --> BuildNuitkaCmd["Build nuitka_cmd"]
    
    BuildCPythonCmd --> getCPythonResults["getCPythonResults(cpython_cmd, cpython_cached)"]
    getCPythonResults --> _getCPythonResults["_getCPythonResults() - actual execution"]
    
    BuildNuitkaCmd --> TwoStepCheck["two_step_execution?"]
    TwoStepCheck --> |"Yes"| CompileThenRun["1. executeProcess(nuitka_cmd1) 2. createProcess(nuitka_cmd2)"]
    TwoStepCheck --> |"No"| RunDirectly["createProcess(nuitka_cmd --run)"]
    
    _getCPythonResults --> CacheResult["Cache result if cpython_cached=True"]
    CompileThenRun --> NuitkaResults["stdout_nuitka, stderr_nuitka, exit_nuitka"]
    RunDirectly --> NuitkaResults
    
    CacheResult --> compareOutputs["makeComparisons() - compareOutput()"]
    NuitkaResults --> compareOutputs
```

Sources: [nuitka/tools/testing/compare_with_cpython/__main__.py:181-835](), [nuitka/tools/testing/compare_with_cpython/__main__.py:79-178](), [nuitka/tools/testing/compare_with_cpython/__main__.py:632-745]()

### Reflection Testing

The reflection test in `compile_itself.py` verifies Nuitka can compile itself through multiple passes:

```mermaid
flowchart TD
    main["main()"] --> executePASS1["executePASS1()"]
    executePASS1 --> executePASS2["executePASS2()"]
    executePASS2 --> executePASS3["executePASS3()"]
    executePASS3 --> executePASS4["executePASS4()"]
    executePASS4 --> executePASS5["executePASS5()"]
    
    executePASS1 --> |"For each in PACKAGE_LIST"| CompileModules["nuitka --mode=module module.py"]
    CompileModules --> SelfCompiledNuitka["nuitka.exe from compiled modules"]
    
    executePASS2 --> |"Uses compiled nuitka.exe"| compileAndCompareWith["compileAndCompareWith(nuitka.exe)"]
    compileAndCompareWith --> diffRecursive["diffRecursive() - compare build outputs"]
    
    executePASS3 --> |"Compile to single exe"| SingleExeNuitka["nuitka --follow-imports nuitka-runner.py"]
    
    executePASS4 --> |"Use single exe"| compileAndCompareWith2["compileAndCompareWith(single_exe_path)"]
    
    executePASS5 --> |"Compile as extension"| ExtensionModule["nuitka --mode=module nuitka/"]
```

**Key Functions:**
- `executePASS1()`: Compiles each module in `PACKAGE_LIST` individually
- `compileAndCompareWith()`: Uses different Nuitka versions to compile same code, compares outputs with `diffRecursive()`
- `diffRecursive()`: Deep comparison of generated build artifacts

Sources: [tests/reflected/compile_itself.py:189-516](), [tests/reflected/compile_itself.py:308-382](), [tests/reflected/compile_itself.py:95-182]()

## Conclusion

The Nuitka Testing Framework provides a comprehensive system for ensuring the correctness of Nuitka's code generation and optimization. By comparing compiled code execution with standard CPython execution, it guarantees compatibility while allowing for performance improvements.

---

# Page: Code Quality and CI/CD

# Code Quality and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/testing.yml](.github/workflows/testing.yml)
- [.gitignore](.gitignore)
- [MANIFEST.in](MANIFEST.in)
- [bin/check-nuitka-with-codespell](bin/check-nuitka-with-codespell)
- [debian/control](debian/control)
- [debian/rules](debian/rules)
- [misc/codespell-ignore.txt](misc/codespell-ignore.txt)
- [misc/make-upload.py](misc/make-upload.py)
- [nuitka/tools/quality/Git.py](nuitka/tools/quality/Git.py)
- [nuitka/tools/quality/ScanSources.py](nuitka/tools/quality/ScanSources.py)
- [nuitka/tools/quality/codespell/__init__.py](nuitka/tools/quality/codespell/__init__.py)
- [nuitka/tools/quality/codespell/__main__.py](nuitka/tools/quality/codespell/__main__.py)
- [nuitka/tools/quality/pylint/PyLint.py](nuitka/tools/quality/pylint/PyLint.py)
- [nuitka/tools/quality/pylint/__main__.py](nuitka/tools/quality/pylint/__main__.py)
- [nuitka/tools/watch/AutoStage.py](nuitka/tools/watch/AutoStage.py)
- [nuitka/tools/watch/GitHub.py](nuitka/tools/watch/GitHub.py)
- [nuitka/tree/TreeHelpers.py](nuitka/tree/TreeHelpers.py)
- [nuitka/utils/CStrings.py](nuitka/utils/CStrings.py)
- [requirements-devel.txt](requirements-devel.txt)
- [requirements.txt](requirements.txt)
- [rpm/nuitka.spec](rpm/nuitka.spec)

</details>



This document details the code quality tools and continuous integration/continuous deployment (CI/CD) pipeline used in Nuitka development. It covers the technical implementation of static analysis tools, auto-formatting systems, and the GitHub Actions workflow that validates code across multiple platforms and Python versions. For information about the testing framework itself, see page 7.1. For details on the release process, see page 7.3.

## Code Quality Tools

Nuitka employs a comprehensive set of code quality tools to maintain high code standards across the codebase. These tools can be run manually by developers and are also integrated into the CI/CD pipeline.

### Static Analysis and Formatting Tools

The following tools are used to enforce coding standards and identify potential issues:

| Tool | Purpose | Entry Point | Key Configuration |
|------|---------|-------------|-------------------|
| PyLint | Python code linting | `nuitka/tools/quality/pylint/__main__.py` | `PyLint.getOptions()` returns custom `--disable` rules, `--max-line-length=125` |
| Black | Python code formatting | `_getPythonBinaryCall('black')` | `black == 24.10.0` in requirements-devel.txt |
| isort | Import sorting | `_cleanupImportSortOrder()` | `isort == 5.13.2`, treats "nuitka" as first-party |
| clang-format | C/C++ formatting | `_getClangFormatPath()` | Version 21 from LLVM, 4-space indent, 120 column limit |
| rstfmt | ReStructuredText | `_cleanupRstFmt()` | `rstfmt == 0.0.14` |
| mdformat | Markdown | `formatMarkdown()` | `mdformat == 0.7.16` with plugins for GFM, frontmatter |
| yamllint | YAML linting | `bin/check-nuitka-with-yamllint` | `yamllint == 1.28.0` |
| codespell | Spell checking | `nuitka/tools/quality/codespell/__main__.py` | Custom ignore list in `misc/codespell-ignore.txt` |
| rstcheck | RST validation | `bin/check-nuitka-with-restlint` | `rstcheck == 6.2.0`, validates RST syntax |

Each tool has specific version requirements defined in [requirements-devel.txt:1-74]() to ensure consistent behavior across development environments.

Sources: [requirements-devel.txt:1-74](), [nuitka/tools/quality/pylint/__main__.py:1-186](), [nuitka/tools/quality/pylint/PyLint.py:149-208]()

### Automatic Formatting System

The auto-formatting system is a key component of Nuitka's quality tools that can format multiple file types according to project standards.

#### Auto-Format Architecture

**Auto-Format Execution Flow**

```mermaid
flowchart TD
    Entry["bin/autoformat-nuitka-source"] --> Main["auto_format.__main__.main()"]
    PreCommit[".githooks/pre-commit"] --> Main
    
    Main --> ParseArgs["OptionParser().parse_args()"]
    ParseArgs --> ScanFiles["scanTargets(positional_args, suffixes)"]
    
    ScanFiles --> FilterFiles["Filter by isPythonFile(), is_c, is_rst, etc."]
    FilterFiles --> Loop["For each filename"]
    
    Loop --> autoFormatFile["autoFormatFile(filename, git_stage, abort=False)"]
    
    autoFormatFile --> shouldSkip{"_shouldNotFormatCode(filename)"}
    shouldSkip -->|"Skip inline_copy, __pycache__, etc."| Return["return"]
    shouldSkip -->|"Continue"| DetectType["Detect file type"]
    
    DetectType --> Python{"isPythonFile(filename)"}
    Python -->|"True"| PyPipeline["_executePythonFormatting()"]
    PyPipeline --> Step1["cleanupWindowsNewlines(filename, filename)"]
    Step1 --> Step2["_cleanupImportSortOrder(filename)"]
    Step2 --> Step3["_cleanupPyLintComments(filename)"]
    Step3 --> Step4["_getPythonBinaryCall('black', filename)"]
    Step4 --> Step5["check_call(black_call)"]
    
    DetectType --> C{"is_c or is_cpp"}
    C -->|"True"| CPipeline["_executeCFormatting()"]
    CPipeline --> C1["cleanupWindowsNewlines(filename, filename)"]
    C1 --> C2["_cleanupClangFormat(filename)"]
    C2 --> C3["_getClangFormatPath() -> clang-format-21"]
    C3 --> C4["check_call([clang_format_path, '-i', filename])"]
    
    DetectType --> Rst{"is_rst"}
    Rst -->|"True"| RstPipeline["_executeRstFormatting()"]
    RstPipeline --> R1["cleanupWindowsNewlines(filename, filename)"]
    R1 --> R2["_cleanupTrailingWhitespace(filename)"]
    R2 --> R3["_cleanupRstFmt(filename)"]
    
    DetectType --> Yaml{"is_package_config_yaml"}
    Yaml -->|"True"| YamlPipeline["_executeYamlFormatting()"]
    YamlPipeline --> Y1["formatYaml(filename, effective_filename)"]
    Y1 --> Y2["checkYamlSchema(filename, effective_filename)"]
    Y2 --> Y3["_cleanupTrailingWhitespace(filename)"]
    
    Step5 --> GitUpdate{"git_stage is not None"}
    C4 --> GitUpdate
    R3 --> GitUpdate
    Y3 --> GitUpdate
    
    GitUpdate -->|"True"| UpdateGit["putFileHashContent(tmp_filename)"]
    UpdateGit --> UpdateIndex["updateGitFile(filename, old_hash, new_hash, staged=False)"]
```

The system is implemented in [nuitka/tools/quality/auto_format/AutoFormat.py:1-894](). Key functions:

- `autoFormatFile()` - Main entry point for formatting a single file
- `_shouldNotFormatCode(filename)` - Checks if file should be skipped (returns True for `inline_copy`, `__pycache__`, temp files)
- `_cleanupImportSortOrder(filename)` - Runs isort with custom configuration
- `_cleanupClangFormat(filename)` - Applies clang-format to C/C++ files
- `_cleanupRstFmt(filename)` - Formats ReStructuredText files
- `formatYaml(filename, effective_filename)` - Formats YAML with schema validation

Sources: [nuitka/tools/quality/auto_format/AutoFormat.py:1-894](), [nuitka/tools/quality/auto_format/__main__.py:1-205](), [nuitka/tools/quality/ScanSources.py:64-73]()

### Git Integration and Pre-commit Hooks

**Git Integration Flow**

```mermaid
flowchart TD
    Install["python misc/install-git-hooks.py"] --> CheckGit{"os.path.exists('.git')"}
    CheckGit -->|"False"| Error["sys.exit('Error, not in git checkout')"]
    CheckGit -->|"True"| CopyHook["shutil.copy('.githooks/pre-commit', '.git/hooks/pre-commit')"]
    CopyHook --> MakeExecutable["os.chmod('.git/hooks/pre-commit', 0o755)"]
    
    Commit["git commit"] --> TriggerHook[".git/hooks/pre-commit"]
    TriggerHook --> RunAutoformat["bin/autoformat-nuitka-source --from-commit"]
    
    RunAutoformat --> GetStaged["getCheckoutFileChangeDesc(staged=True)"]
    GetStaged --> ParseDiff["_parseIndexDiffLine(line)"]
    ParseDiff --> DiffEntry["{'src_hash': ..., 'dst_hash': ..., 'src_path': ...}"]
    
    DiffEntry --> GetContent["getFileHashContent(diff_entry['src_hash'])"]
    GetContent --> Format["autoFormatFile(filename, git_stage, abort)"]
    
    Format --> Modified{"File modified?"}
    Modified -->|"Yes"| CreateTmp["Write formatted content to temp file"]
    CreateTmp --> PutHash["putFileHashContent(tmp_filename)"]
    PutHash --> CreatePatch["check_output(['git', 'diff', old_hash, new_hash])"]
    CreatePatch --> ApplyPatch["executeProcess(['git', 'apply', '--cached', '-'])"]
    
    ApplyPatch --> Success{"exit_code == 0"}
    Success -->|"True"| UpdateIndex["updateFileIndex(diff_entry, new_hash)"]
    Success -->|"False (Windows newlines)"| CleanupNewlines["cleanupWindowsNewlines()"]
    CleanupNewlines --> RetryApply["executeProcess(['git', 'apply', '-'])"]
    
    UpdateIndex --> NextFile{"More files?"}
    RetryApply --> NextFile
    Modified -->|"No"| NextFile
    
    NextFile -->|"Yes"| GetStaged
    NextFile -->|"No"| CommitProceeds["Commit proceeds"]
```

The pre-commit hook executes `./bin/autoformat-nuitka-source --from-commit`, which:

1. Calls `getCheckoutFileChangeDesc(staged=True)` from [nuitka/tools/quality/Git.py:64-79]()
2. For each staged file, retrieves original content with `getFileHashContent()`
3. Formats the file with `autoFormatFile()`
4. Creates a git patch with `git diff` between old and new object hashes
5. Applies the patch to staging area with `git apply --cached`
6. Updates the git index with `updateFileIndex()`

Key functions in `Git.py`:

- `_parseIndexDiffLine(line)` - Parses `git diff-index` output into dict with `src_hash`, `dst_hash`, `src_path`, `dst_path`, `status`
- `getFileHashContent(object_hash)` - Returns file content from git object database
- `putFileHashContent(filename)` - Stores file as git object, returns hash
- `updateFileIndex(diff_entry, new_object_hash)` - Updates git index with new content hash
- `updateGitFile(path, orig_hash, new_hash, staged)` - Applies diff patch to working tree or staging area

Sources: [nuitka/tools/quality/Git.py:26-79](), [nuitka/tools/quality/Git.py:146-231](), [nuitka/tools/quality/auto_format/__main__.py:157-189]()

## CI/CD Pipeline

Nuitka uses GitHub Actions for continuous integration and testing. The pipeline runs on three major operating systems with multiple Python versions to ensure cross-platform compatibility.

### CI/CD Pipeline Overview

**GitHub Actions Workflow: testing.yml**

```mermaid
flowchart TD
    Trigger["on: pull_request (develop)<br/>on: push (main, develop, factory, release/**, hotfix/**)"]
    Trigger --> Jobs["jobs: linux, mac-python3, windows"]
    
    Jobs --> Linux["linux:<br/>runs-on: ubuntu-24.04<br/>strategy.matrix.python_version: ['3.8'-'3.13']"]
    Jobs --> Mac["mac-python3:<br/>runs-on: macos-latest<br/>strategy.matrix.python_version: ['3.9'-'3.13']"]
    Jobs --> Windows["windows:<br/>runs-on: windows-latest<br/>strategy.matrix.python_version: ['3.7'-'3.13']"]
    
    Linux --> LinuxSteps["Steps"]
    Mac --> MacSteps["Steps"]
    Windows --> WindowsSteps["Steps"]
    
    LinuxSteps --> L1["name: 🛎️ Checkout<br/>uses: actions/checkout@v4"]
    L1 --> L2["name: 🐍 Use Python<br/>uses: actions/setup-python@v5"]
    L2 --> L3["name: 🧳 Install Nuitka<br/>apt-get: patchelf gdb ccache libfuse2<br/>pip install -r requirements-devel.txt"]
    L3 --> L4["name: Verbose scons output<br/>--mode=module/accelerated/standalone/onefile<br/>--show-scons --report=*.xml"]
    L4 --> L5["name: Archive compilation reports<br/>uses: actions/upload-artifact@v4"]
    L5 --> L6["name: Run Nuitka test suite<br/>python ./tests/run-tests"]
    
    L6 --> Quality{"if: matrix.python_version == '3.9'"}
    Quality --> Q1["name: PyLint on Nuitka<br/>./bin/check-nuitka-with-pylint"]
    Quality --> Q2["name: RestLint on Nuitka<br/>./bin/check-nuitka-with-restlint"]
    Quality --> Q3["name: YamlLint on Nuitka<br/>./bin/check-nuitka-with-yamllint"]
    Quality --> Q4["name: Codespell on Nuitka<br/>./bin/check-nuitka-with-codespell"]
    Quality --> Q5["name: Auto-format check<br/>wget clang-format-21<br/>./bin/autoformat-nuitka-source --check-only"]
    
    MacSteps --> M1["name: 🛎️ Checkout"]
    M1 --> M2["name: 🐍 Use Python"]
    M2 --> M3["name: Verbose installation output<br/>which python; otool -L $(which python)"]
    M3 --> M4["name: 🧳 Install Nuitka<br/>pip install -r requirements-devel.txt"]
    M4 --> M5["name: Verbose scons output<br/>compile in module/accelerated/standalone/onefile/dll modes"]
    M5 --> M6["name: Archive compilation reports"]
    M6 --> M7["name: Check all modes for debug output<br/>--debug --experimental=debug-report-traceback"]
    M7 --> M8["name: Run Nuitka test suite"]
    
    WindowsSteps --> W1["name: 🛎️ Checkout"]
    W1 --> W2["name: 🐍 Use Python"]
    W2 --> W3["name: ilammy/msvc-dev-cmd@v1<br/>Setup MSVC environment"]
    W3 --> W4["name: 🧳 Install Nuitka"]
    W4 --> W5["name: Verbose scons output<br/>compile with --assume-yes-for-downloads"]
    W5 --> W6["name: Archive compilation reports"]
    W6 --> W7["name: Run Nuitka test suite<br/>--assume-yes-for-downloads"]
```

The workflow defined in [.github/workflows/testing.yml:1-239]() includes:

**Trigger Conditions** (lines 3-13):
- `on.pull_request.branches: [develop]`
- `on.push.branches: [main, develop, factory, release/**, hotfix/**]`

**Job Matrix** (lines 19-29 for Linux, 115-124 for macOS, 187-198 for Windows):
- Linux: Python 3.8-3.13 on ubuntu-24.04
- macOS: Python 3.9-3.13 on macos-latest
- Windows: Python 3.7-3.13 on windows-latest

**Compilation Test Modes** (lines 49-58 for Linux):
1. `--mode=module` - Compile as extension module
2. `--mode=accelerated` - Compile main program accelerated
3. `--mode=standalone` - Standalone distribution
4. `--mode=onefile` - Single executable file

Each mode includes `--show-scons` for verbose output and `--report=compilation-report-*.xml` for artifact generation.

**Quality Checks** (lines 83-113) run only on Linux with Python 3.9:
- PyLint via `executePyLint()` in [nuitka/tools/quality/pylint/PyLint.py:304-330]()
- RestLint for .rst file validation
- YamlLint via `yamllint` binary
- Codespell via `runCodespell()` in [nuitka/tools/quality/codespell/__main__.py:32-86]()
- Auto-format check installs clang-format-21 from LLVM repository

Sources: [.github/workflows/testing.yml:1-239](), [.github/workflows/testing.yml:19-29](), [.github/workflows/testing.yml:49-68](), [.github/workflows/testing.yml:83-113]()

### PyLint Configuration Details

**PyLint Custom Configuration**

PyLint is configured with extensive customizations in [nuitka/tools/quality/pylint/PyLint.py:149-208](). The `getOptions()` function returns a list of command-line options:

**Disabled Checks** (lines 156-162):
```python
--disable=I0011,E1103,W0632,C0123,C0411,C0413,cyclic-import,duplicate-code,
deprecated-module,deprecated-method,deprecated-argument,assignment-from-none,
ungrouped-imports,no-else-return,c-extension-no-member,
inconsistent-return-statements,raise-missing-from,import-outside-toplevel,
useless-object-inheritance,useless-return,assignment-from-no-return,
redundant-u-string-prefix,consider-using-f-string,consider-using-dict-comprehension
```

**Regular Expression Patterns** (lines 167-174):
- `--method-rgx=[a-z_][a-zA-Z0-9_]{2,55}$` - Method names
- `--module-rgx=.*` - Module names (unrestricted)
- `--function-rgx=.*` - Function names (unrestricted)
- `--variable-rgx=.*` - Variable names (unrestricted)
- `--argument-rgx=.*` - Argument names (unrestricted)
- `--dummy-variables-rgx=_.*|trace_collection` - Unused variables
- `--const-rgx=.*` - Constant names (unrestricted)

**Code Metrics** (lines 175-185):
- `--max-line-length=125`
- `--max-module-lines=6000`
- `--max-args=11`
- `--max-parents=16`
- `--max-statements=50`
- `--max-nested-blocks=10`
- `--max-bool-expr=10`

**Execution** is handled by `_executePylint()` in [nuitka/tools/quality/pylint/PyLint.py:242-286]():
```python
command = [os.environ["PYTHON"], "-m", "pylint"] + pylint_options + extra_options + filenames
stdout, stderr, exit_code = executeProcess(command, env={"PYTHONWARNINGS": "ignore"})
stdout = _cleanupPylintOutput(stdout)  # Removes config file messages
```

The function `checkVersion()` (lines 21-44) verifies PyLint installation and extracts version information for version-specific option handling.

Sources: [nuitka/tools/quality/pylint/PyLint.py:21-44](), [nuitka/tools/quality/pylint/PyLint.py:149-208](), [nuitka/tools/quality/pylint/PyLint.py:242-286]()

### Package Build Testing

**RPM Specification**

The RPM spec file [rpm/nuitka.spec:1-273]() defines packaging for Fedora/CentOS/RHEL distributions.

**Build Requirements** (lines 21-63):
- Python 2 and 3 development packages (version-specific)
- `gcc-c++`, `strace`, `patchelf`, `ccache`, `gdb`
- `python-markupsafe` / `python3-markupsafe` for Jinja2 templates
- `scons` for C compilation backend

**Test Phase** (`%check` section, lines 145-205):
```bash
# Lines 188-195 for Python2 or 197-204 for Python3:
python -m nuitka.__main__ --version
python -m nuitka.__main__ --mode=module --show-scons --run tests/basics/EmptyModuleTest.py
python -m nuitka.__main__ --show-scons --run tests/basics/EmptyModuleTest.py
python ./tests/run-tests --skip-reflection-test
```

**Debian Package**

The Debian control file [debian/control:1-69]() defines packaging for Debian/Ubuntu.

**Build Dependencies** (lines 5-33):
- `debhelper (>= 9)`, `lsb-release`, `dh-python`
- Python 2 and 3 packages: `python-all-dev`, `python3-all-dev`, `python-all-dbg`, `python3-all-dbg`
- `scons`, `zlib1g-dev`, `ccache`, `patchelf`, `libzstd-dev`
- `python-jinja2`, `python3-jinja2`, `python-yaml`, `python3-yaml`

**Build Rules** [debian/rules:1-45]():
```makefile
# Lines 12-20: Determine Python version strategy
BUILD_ONLY_PYTHON3 := $(shell [ `lsb_release -r -s` -ge 11 ] && echo true)

# Line 42: Test execution
$(RUN_TEST_PYTHON) ./tests/run-tests --skip-reflection-test $(RUN_TEST_OPTIONS)
```

These specifications ensure Nuitka builds correctly across major Linux distributions and package managers.

Sources: [rpm/nuitka.spec:21-63](), [rpm/nuitka.spec:145-205](), [debian/control:5-33](), [debian/rules:12-45]()

## Development Tools and Workflow

### Running Quality Checks Locally

**Local Quality Tool Execution**

| Tool | Command | Entry Point | Key Options |
|------|---------|-------------|-------------|
| PyLint | `./bin/check-nuitka-with-pylint` | `nuitka/tools/quality/pylint/__main__.py` | `--diff`, `--unpushed`, `--one-by-one`, `--show-todo` |
| RestLint | `./bin/check-nuitka-with-restlint` | Similar to PyLint | Validates .rst files |
| YamlLint | `./bin/check-nuitka-with-yamllint` | Similar to PyLint | Validates .yml files |
| Codespell | `./bin/check-nuitka-with-codespell` | `nuitka/tools/quality/codespell/__main__.py` | `--write` to fix issues, `--verbose` |
| Auto-format | `./bin/autoformat-nuitka-source` | `nuitka/tools/quality/auto_format/__main__.py` | `--check-only`, `--from-commit`, `--abort` |

**PyLint Options** [nuitka/tools/quality/pylint/__main__.py:42-98]():
```python
parser.add_option("--diff", action="store_true")          # Check git modified files
parser.add_option("--unpushed", action="store_true")       # Check unpushed commits
parser.add_option("--show-todo", action="store_true")      # Show TODO comments
parser.add_option("--verbose", action="store_true")        # Verbose output
parser.add_option("--one-by-one", action="store_true")     # Check files individually
```

If no files specified, defaults to: `["bin", "nuitka", "setup.py", "tests/*/run_all.py"]`

Uses `getModifiedPaths()` or `getUnPushedPaths()` from [nuitka/tools/quality/Git.py:82-143]().

**Auto-format Options** [nuitka/tools/quality/auto_format/__main__.py:42-137]():
```python
parser.add_option("--from-commit", action="store_true")   # Format staged files from git
parser.add_option("--from-commit-all", action="store_true") # Format all committed files
parser.add_option("--python", action="store_true")        # Format only Python files
parser.add_option("--c", action="store_true")             # Format only C/C++ files
parser.add_option("--rst", action="store_true")           # Format only RST files
parser.add_option("--markdown", action="store_true")      # Format only Markdown files
parser.add_option("--yaml", action="store_true")          # Format only YAML files
parser.add_option("--check-only", action="store_true")    # Check without modifying
parser.add_option("--abort", action="store_true")         # Abort on first error
```

Typical workflow:
```bash
# Check what would be formatted
./bin/autoformat-nuitka-source --check-only

# Format only modified files
./bin/autoformat-nuitka-source --from-commit

# Run PyLint on uncommitted changes
./bin/check-nuitka-with-pylint --diff

# Check spelling
./bin/check-nuitka-with-codespell --write
```

Sources: [nuitka/tools/quality/pylint/__main__.py:42-169](), [nuitka/tools/quality/auto_format/__main__.py:42-137](), [nuitka/tools/quality/codespell/__main__.py:89-153]()

### Git Integration Functions

**Git.py Function Reference**

The module [nuitka/tools/quality/Git.py:1-247]() provides git integration for quality tools:

**File Change Detection:**

- `_parseIndexDiffLine(line)` [lines 27-61]() - Parses `git diff-index` output line
  ```python
  Returns: {
      'src_mode': str,      # Source file mode (e.g., '100644')
      'dst_mode': str,      # Destination file mode
      'src_hash': str,      # Source git object hash
      'dst_hash': str,      # Destination git object hash
      'status': str,        # 'A' (add), 'M' (modify), etc.
      'score': int,         # Rename score (if applicable)
      'src_path': str,      # Source file path
      'dst_path': str       # Destination file path (for renames)
  }
  ```

- `getCheckoutFileChangeDesc(staged)` [lines 64-79]() - Yields diff entries for changed files
  ```python
  command = ["git", "diff-index", "--diff-filter=AM", "--no-renames"]
  if staged:
      command.append("--cached")
  command.append("HEAD")
  ```

- `getModifiedPaths()` [lines 82-101]() - Returns tuple of modified file paths
  ```python
  # Combines both staged and unstaged changes
  output = check_output(["git", "diff", "--name-only"])
  output += check_output(["git", "diff", "--cached", "--name-only"])
  ```

- `getUnPushedPaths()` [lines 125-143]() - Returns files different from upstream
  ```python
  output = check_output(["git", "diff", "--stat", "--name-only", "@{upstream}"])
  ```

**Git Object Operations:**

- `getFileHashContent(object_hash)` [lines 146-147]() - Retrieves content by hash
  ```python
  return check_output(["git", "cat-file", "-p", object_hash])
  ```

- `putFileHashContent(filename)` [lines 150-160]() - Creates git object, returns hash
  ```python
  with openTextFile(filename, "r") as input_file:
      new_hash = check_output(["git", "hash-object", "-w", "--stdin"], stdin=input_file)
  ```

- `updateFileIndex(diff_entry, new_object_hash)` [lines 163-173]() - Updates git index
  ```python
  check_call([
      "git", "update-index", "--cacheinfo",
      "%s,%s,%s" % (diff_entry["dst_mode"], new_object_hash, diff_entry["src_path"])
  ])
  ```

- `updateGitFile(path, orig_hash, new_hash, staged)` [lines 176-230]() - Applies patch
  ```python
  patch = check_output(["git", "diff", "--no-color", orig_hash, new_hash])
  # Modify patch to reference working tree file
  executeProcess(["git", "apply", "--cached" if not staged else "", "-"], stdin=patch)
  ```

**Source Scanning Functions** [nuitka/tools/quality/ScanSources.py:1-111]():

- `scanTargets(positional_args, suffixes, ignore_list)` [lines 64-72]() - Main scanning entry point
  ```python
  for positional_arg in positional_args:
      if os.path.isdir(positional_arg):
          yield from _addFromDirectory(positional_arg, suffixes, ignore_list)
      else:
          yield positional_arg
  ```

- `_addFromDirectory(path, suffixes, ignore_list)` [lines 15-61]() - Recursive directory walk
  ```python
  _default_ignore_list = ("inline_copy", "tblib", "__pycache__")
  # Skips: .build, .dist, .egg-info, CPython*, venv_*
  # Skips: *_flymake.py, .#*, *.pyc, *.pyo, *.exe, *.bin
  ```

- `isPythonFile(filename, effective_filename)` [lines 75-94]() - Detects Python files
  ```python
  if filename.endswith((".py", ".pyw", ".scons")):
      return True
  shebang = getShebangFromFile(filename)
  if shebang and "python" in shebang:
      return True
  ```

Sources: [nuitka/tools/quality/Git.py:27-61](), [nuitka/tools/quality/Git.py:64-143](), [nuitka/tools/quality/Git.py:146-230](), [nuitka/tools/quality/ScanSources.py:15-94]()

### Supporting Utilities

**CStrings.py** [nuitka/utils/CStrings.py:1-206]() - C string encoding/decoding:

- `encodePythonStringToC(value)` [lines 89-105]() - Encodes bytes to C string literal
  ```python
  # Splits into 16000-byte chunks for MSVC compatibility
  result = _encodePythonStringToC(value[:16000])
  value = value[16000:]
  ```

- `encodePythonUnicodeToC(value)` [lines 63-86]() - Encodes unicode to wide C string
  ```python
  # Returns format: L"\x0041\x0042..." for wide character strings
  ```

- `decodeCStringToPython(value)` [lines 108-136]() - Decodes C string to Python bytes
  ```python
  # Parses octal escapes (\nnn) and backslash sequences
  ```

- `encodePythonIdentifierToC(value)` [lines 182-184]() - Encodes identifiers for C
  ```python
  # On AIX: uses __NN_ instead of $NN$ (AIX doesn't allow $ in identifiers)
  # Otherwise: uses $NN$ or $ for dots
  ```

- `decodePythonIdentifierFromC(value)` [lines 187-189]() - Decodes C identifiers
  ```python
  # Reverses encodePythonIdentifierToC transformations
  ```

These functions are used by code generation and formatting tools to handle string literals and identifiers correctly across platforms.

**Git Utilities** used by quality tools:

- `getRemoteURL(remote_name)` [nuitka/tools/quality/Git.py:104-110]() - Gets remote repository URL
- `getCurrentBranchName()` [lines 113-122]() - Gets current git branch name

Sources: [nuitka/utils/CStrings.py:63-189](), [nuitka/tools/quality/Git.py:104-122]()

## Dependency Management

**Development Dependencies**

The file [requirements-devel.txt:1-74]() defines pinned versions for all development tools:

**Code Quality Tools** (lines 16-40):
```python
pylint == 3.0.3 ; python_version >= '3.9'
astroid == 3.0.2 ; python_version >= '3.9'              # PyLint dependency
black == 24.10.0 ; python_version >= '3.9'
isort == 5.13.2 ; python_version >= '3.9'
yamllint == 1.28.0 ; python_version >= '3.9'
rstfmt == 0.0.14 ; python_version >= '3.9'
codespell ; python_version >= '3.9'                     # Latest version allowed
```

**Documentation Tools** (lines 20-37):
```python
restructuredtext-lint==1.4.0 ; python_version >= '3.9'
Pygments == 2.15.1 ; python_version >= '3.9'           # Syntax highlighting
rstcheck == 6.2.0 ; python_version >= '3.9'            # RST validation
mdformat == 0.7.16 ; python_version >= '3.9'           # Markdown formatting
mdformat-gfm == 0.3.5 ; python_version >= '3.9'        # GitHub Flavored Markdown
mdformat-frontmatter == 2.0.1 ; python_version >= '3.9' # YAML frontmatter
mdformat-footnote == 0.1.1 ; python_version >= '3.9'
```

**Schema Validation** (lines 31-33):
```python
jsonschema == 4.6.0 ; python_version >= '3.9'          # YAML schema validation
ruamel.yaml == 0.17.21 ; python_version >= '3.9'       # YAML parsing/formatting
deepdiff == 8.6.1 ; python_version >= '3.9'            # Deep comparison
```

**Performance Optimization** (lines 8-11):
```python
ordered-set == 4.1.0; python_version >= '3.7'          # Fast set operations
orderedset == 2.0.3 ; python_version < '3.7'           # Backward compatibility
```

**Runtime Requirements** [requirements.txt:1-46]():
```python
appdirs                                                 # Cache directory location
tqdm                                                    # Progress bar display
ordered-set / orderedset                                # Set operations
zstandard >= 0.15; python_version >= '3.5'             # Onefile compression
pyyaml                                                  # Plugin YAML parsing
Jinja2 >= 2.10.2                                        # Code generation templates
```

All quality tools require Python >= 3.9 for consistent behavior. Runtime requirements support Python 2.7+ for backward compatibility.

Sources: [requirements-devel.txt:8-40](), [requirements.txt:8-30]()

## Tool Customization Details

**PyLint Disabled Rules** [nuitka/tools/quality/pylint/PyLint.py:47-147]():

The extensive comment block documents why specific rules are disabled:

- `no-init` (line 49-52) - Nuitka uses override patterns without `__init__` changes
- `I0011, I0012` (lines 54-60) - Meta-warnings about disabling warnings
- `bad-whitespace, bad-continuation` (lines 62-67) - Formatting handled by Black
- `E1120, E1123, E1103` (lines 69-74) - Constructor and member checks too imprecise
- `W0632` (line 76-77) - Tuple unpacking checks unreliable
- `W1504, C0123` (lines 79-83) - `type()` checks valid for exact type checking
- `C0413, C0411` (lines 85-89) - Import order handled by isort
- `R0204` (line 91-92) - Type redefinition common (e.g., str to unicode conversion)
- `R1705` (line 94-95) - Multiple return branches are preferred style
- `inconsistent-return-statements` (lines 97-98) - Explicit returns preferred over variables
- `useless-object-inheritance` (lines 103-106) - Python 2 compatibility
- `raise-missing-from` (line 122-123) - Python 2 backward compatibility
- `import-outside-toplevel` (lines 125-127) - Deliberate for platform-specific imports
- `consider-using-f-string` (lines 129-131) - Python 2 compatibility
- `super-with-arguments` (line 133-134) - Python 2 portability
- `unnecessary-lambda-assignment` (line 139-140) - Used for decider functions
- `arguments-differ` (line 145-146) - Static method override patterns

**Black File Exclusions** [nuitka/tools/quality/auto_format/AutoFormat.py:65-138]():

`_shouldNotFormatCode(filename)` returns True for:

- `inline_copy` directories - Third-party code (line 72)
- `__pycache__` directories - Bytecode (line 75)
- Temporary files: `*_flymake.py`, `.#*` (lines 78-82)
- Benchmark files: `constructs/benchmarks/` (lines 85-95)
- Version-specific test files (lines 98-138)

**clang-format Configuration** [nuitka/tools/quality/auto_format/AutoFormat.py:547-570]():

The `_getClangFormatPath()` function locates `clang-format-21`:

```python
# Preferred: clang-format-21 (LLVM 21)
# Fallback: clang-format from PATH
clang_format_path = getExecutablePath("clang-format-21")
if not clang_format_path:
    clang_format_path = getExecutablePath("clang-format")
```

Applied with: `check_call([clang_format_path, "-i", filename])` using in-place editing.

**Codespell Custom Replacements** [nuitka/tools/quality/codespell/__main__.py:25-29]():

```python
replacements = [
    ("organizational", "organisational"),   # UK spelling
    ("developer manual", "Developer Manual"), # Capitalization
    ("user manual", "User Manual"),
]
```

Ignore list in [misc/codespell-ignore.txt:1-12]():
```
asend                  # Python async method name
compiletime            # Nuitka technical term
connexion              # Package name in changelog
NotIn                  # Operator name
thirdparty             # isort argument name
```

Sources: [nuitka/tools/quality/pylint/PyLint.py:47-147](), [nuitka/tools/quality/auto_format/AutoFormat.py:65-138](), [nuitka/tools/quality/auto_format/AutoFormat.py:547-570](), [nuitka/tools/quality/codespell/__main__.py:25-29](), [misc/codespell-ignore.txt:1-12]()

## Integration with Development Workflow

The code quality and CI/CD systems are integrated into the development workflow as follows:

1. **Local Development**:
   - Git hooks automatically format code on commit
   - Developers can run quality checks manually

2. **Pull Request/Push**:
   - GitHub Actions runs comprehensive tests
   - Code quality checks are performed
   - Reports are generated for review

3. **Merge to Main Branches**:
   - Requires passing all quality checks and tests
   - Maintains code quality standards

This integrated approach ensures that code quality is maintained throughout the development lifecycle.

Sources: [.github/workflows/testing.yml:3-13](), [.githooks/pre-commit:1-47]()

## Conclusion

Nuitka's code quality and CI/CD system provides a robust framework for maintaining high code standards and ensuring cross-platform compatibility. The combination of automated formatting, linting, and comprehensive testing across multiple platforms and Python versions helps catch issues early and maintain consistency throughout the codebase.

Developers are encouraged to:
1. Install git hooks using `misc/install-git-hooks.py`
2. Run quality checks locally before submitting code
3. Review CI results for any pull requests

This system has been instrumental in maintaining Nuitka's code quality as the project has grown in complexity and continues to evolve with the project's needs.

---

# Page: Release Process and Distribution

# Release Process and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/testing.yml](.github/workflows/testing.yml)
- [.gitignore](.gitignore)
- [.vscode/settings.json](.vscode/settings.json)
- [Changelog.rst](Changelog.rst)
- [MANIFEST.in](MANIFEST.in)
- [debian/changelog](debian/changelog)
- [debian/control](debian/control)
- [debian/rules](debian/rules)
- [doc/nuitka-run.1](doc/nuitka-run.1)
- [doc/nuitka.1](doc/nuitka.1)
- [misc/make-upload.py](misc/make-upload.py)
- [nuitka/OptionParsing.py](nuitka/OptionParsing.py)
- [nuitka/Options.py](nuitka/Options.py)
- [nuitka/Version.py](nuitka/Version.py)
- [nuitka/tools/release/Documentation.py](nuitka/tools/release/Documentation.py)
- [rpm/nuitka.spec](rpm/nuitka.spec)

</details>



## Purpose and Scope

This document covers Nuitka's automated release process and distribution infrastructure. It describes how Nuitka releases are created, packaged for different platforms, and distributed through various channels including PyPI, Debian repositories, and the OpenSUSE Build Service.

For information about testing releases before distribution, see [Testing Framework](#7.1). For details about the CI/CD pipeline that validates releases, see [Code Quality and CI/CD](#7.2).

## Release Workflow Overview

Nuitka's release process follows a structured workflow that handles version management, source distribution creation, platform-specific packaging, and multi-channel distribution.

**Release Workflow Process**

```mermaid
flowchart TD
    subgraph "Version Management"
        VersionBump["nuitka/tools/release/bump"]
        BranchCheck["checkBranchName()"]
        ChangelogUpdate["updateDebianChangelog()"]
    end
    
    subgraph "Release Creation"
        MakeRelease["misc/make-release.py"]
        SourceDist["makeNuitkaSourceDistribution()"]
        Documentation["checkReleaseDocumentation()"]
    end
    
    subgraph "Platform Packaging"
        DebianPkg["nuitka/tools/release/debian"]
        OSCUpload["nuitka/tools/release/osc_upload"]
        MentorsUpload["nuitka/tools/release/debian_mentors"]
    end
    
    subgraph "Distribution Channels"
        PyPIUpload["nuitka/tools/release/pypi"]
        WebsiteUpload["misc/make-upload.py"]
        RepoUpdates["Repository Updates"]
    end
    
    VersionBump --> BranchCheck
    BranchCheck --> ChangelogUpdate
    ChangelogUpdate --> MakeRelease
    
    MakeRelease --> Documentation
    MakeRelease --> SourceDist
    SourceDist --> DebianPkg
    SourceDist --> OSCUpload
    SourceDist --> MentorsUpload
    SourceDist --> PyPIUpload
    
    DebianPkg --> WebsiteUpload
    OSCUpload --> RepoUpdates
    PyPIUpload --> WebsiteUpload
```

Sources: [misc/make-release.py:1-79](), [nuitka/tools/release/Release.py:1-253]()

## Branch-Based Release Categories

Nuitka uses different Git branches to manage release categories, each with specific distribution targets and validation requirements.

**Branch and Release Category Mapping**

| Branch Pattern | Category | Distribution Channels | Purpose |
|---------------|----------|----------------------|---------|
| `main` | `stable` | PyPI, Debian stable, OSC Nuitka | Official releases |
| `release/*` | `stable` | Same as main | Release preparation |
| `hotfix/*` | `stable` | Same as main | Critical fixes |
| `develop` | `develop` | Debian unstable, OSC Nuitka-Unstable | Development builds |
| `factory` | `factory` | OSC Nuitka-experimental | Experimental builds |

The `getBranchCategory()` function maps branch names to release categories, which determines the appropriate distribution channels and validation requirements.

Sources: [nuitka/tools/release/Release.py:113-130](), [nuitka/tools/release/bump/__main__.py:95-104]()

## Version Management System

**Version Bumping Process**

```mermaid
flowchart LR
    subgraph "Version Types"
        PreRelease["Prerelease<br/>X.Y.ZrcN"]
        Release["Release<br/>X.Y.Z"]
        Hotfix["Hotfix<br/>X.Y.Z.N"]
    end
    
    subgraph "Bump Logic"
        GetBumpedVersion["getBumpedVersion()"]
        UpdateVersion["Update nuitka/Version.py"]
        UpdateChangelog["updateDebianChangelog()"]
    end
    
    subgraph "Branch Detection"
        AutoMode["Auto-detect from branch"]
        ManualMode["Manual mode selection"]
    end
    
    AutoMode --> GetBumpedVersion
    ManualMode --> GetBumpedVersion
    GetBumpedVersion --> UpdateVersion
    UpdateVersion --> UpdateChangelog
    
    PreRelease -.-> GetBumpedVersion
    Release -.-> GetBumpedVersion
    Hotfix -.-> GetBumpedVersion
```

The version management system automatically determines the appropriate version increment based on the current Git branch and existing version format. Version numbers follow semantic versioning with release candidate support.

Sources: [nuitka/tools/release/bump/__main__.py:17-58](), [nuitka/tools/release/Debian.py:57-85]()

## Source Distribution Creation

The `makeNuitkaSourceDistribution()` function creates standardized source packages for all distribution channels. It handles multiple archive formats, file permissions, and package metadata cleanup.

**Source Distribution Components**

| Component | Source | Purpose |
|-----------|--------|---------|
| Python packages | `recursive-include lib *.py` | Core Nuitka modules |
| Test suites | `recursive-include tests/ *.py` | Validation tests |
| Templates | `recursive-include nuitka/code_generation/templates_c *.j2` | C code generation |
| Plugin configs | `include nuitka/plugins/standard/*.yml` | Plugin definitions |
| Documentation | `include *.rst`, `include doc/` | User documentation |
| Build tools | `include bin/` | Helper scripts |

The distribution creation process:

1. Uses a virtual environment with controlled `setuptools` version
2. Creates multiple archive formats (`tar.gz`, `tar.bz2`, `zip`)
3. Removes `requires.txt` to prevent tool conflicts
4. Applies proper file permissions (`chmod 644`)
5. Optionally signs packages with GPG

Sources: [nuitka/tools/release/Release.py:149-237](), [MANIFEST.in:1-58]()

## Platform-Specific Packaging

**Debian Package Creation**

```mermaid
flowchart TD
    subgraph "Debian Build Process"
        SourceClean["Clean source for Debian<br/>cleanupTarfileForDebian()"]
        Py2dsc["py2dsc conversion<br/>runPy2dsc()"]
        Debuild["Package build<br/>debuild command"]
        PBuilder["Validation in pbuilder<br/>chroot environment"]
    end
    
    subgraph "Configuration Files"
        DebianControl["debian/control<br/>Package dependencies"]
        DebianRules["debian/rules<br/>Build rules"]
        Changelog["debian/changelog<br/>Version history"]
    end
    
    subgraph "Distribution Targets"
        StableRepo["Stable repository"]
        UnstableRepo["Unstable repository"]
        MentorsUpload["debian-mentors upload"]
    end
    
    SourceClean --> Py2dsc
    Py2dsc --> Debuild
    Debuild --> PBuilder
    
    DebianControl -.-> Debuild
    DebianRules -.-> Debuild
    Changelog -.-> Debuild
    
    PBuilder --> StableRepo
    PBuilder --> UnstableRepo
    Debuild --> MentorsUpload
```

The Debian packaging system removes inline dependencies that conflict with Debian policies, creates proper source packages with the `+ds` suffix, and validates packages in clean `pbuilder` environments.

Sources: [nuitka/tools/release/debian/__main__.py:91-301](), [debian/control:1-69](), [debian/rules:1-45]()

**RPM Package Creation**

The OpenSUSE Build Service (OSC) integration creates RPM packages by:

1. Uploading source tarballs to OSC projects
2. Generating spec files with version substitution
3. Building packages across multiple distributions
4. Monitoring build status with automated checks

Different branches target different OSC projects:
- `stable` → `Nuitka`
- `develop` → `Nuitka-Unstable`  
- `factory` → `Nuitka-experimental`

Sources: [nuitka/tools/release/osc_upload/__main__.py:22-82](), [nuitka/tools/release/osc_check/__main__.py:22-151]()

## Distribution Channels and Upload Process

**Multi-Channel Distribution System**

```mermaid
flowchart TB
    subgraph "Source Generation"
        SourceDist["Source Distribution<br/>makeNuitkaSourceDistribution()"]
    end
    
    subgraph "Distribution Channels"
        PyPI["PyPI<br/>twine upload"]
        DebianRepos["Debian Repositories<br/>reprepro + rsync"]
        OSCRepos["OpenSUSE Build Service<br/>osc upload"]
        Website["nuitka.net<br/>rsync upload"]
    end
    
    subgraph "Validation Steps"
        TwineCheck["twine check"]
        VirtualenvTest["Virtual environment testing"]
        BuildTest["Build validation"]
    end
    
    SourceDist --> TwineCheck
    TwineCheck --> VirtualenvTest
    VirtualenvTest --> PyPI
    
    SourceDist --> BuildTest
    BuildTest --> DebianRepos
    BuildTest --> OSCRepos
    
    PyPI --> Website
    DebianRepos --> Website
    OSCRepos --> Website
```

**Upload Coordination**

The `misc/make-upload.py` script coordinates uploads across different channels based on branch names:

- Pushes Git branches to multiple remotes (`origin`, `github`)
- Uploads release artifacts to the Nuitka website via `rsync`
- Handles branch-specific upload policies

Sources: [misc/make-upload.py:21-77](), [nuitka/tools/release/pypi/__main__.py:53-132]()

## Quality Assurance and Validation

**Multi-Level Validation Process**

| Validation Level | Tool/Process | Purpose |
|------------------|--------------|---------|
| Source validation | `twine check` | PyPI compliance |
| Installation testing | Virtual environments | Package installation |
| Compilation testing | Basic test compilation | Runtime verification |
| Build system testing | `pbuilder` (Debian) | Clean environment builds |
| Repository validation | `lintian` (Debian) | Package policy compliance |
| Distribution monitoring | OSC status checks | Multi-platform build status |

The validation process ensures that:

1. Packages install correctly in fresh environments
2. Core functionality works after installation  
3. Platform-specific builds complete successfully
4. Repository policies are followed

**Automated Quality Gates**

```mermaid
flowchart LR
    subgraph "Pre-Upload Validation"
        SourceCheck["Source package validation"]
        InstallTest["Installation testing"]
        BasicCompile["Basic compilation test"]
    end
    
    subgraph "Post-Upload Monitoring"
        BuildMonitor["Build status monitoring"]
        RepoValidation["Repository validation"]
        DistroTesting["Distribution testing"]
    end
    
    SourceCheck --> InstallTest
    InstallTest --> BasicCompile
    BasicCompile --> BuildMonitor
    BuildMonitor --> RepoValidation
    RepoValidation --> DistroTesting
```

Sources: [nuitka/tools/release/pypi/__main__.py:101-132](), [nuitka/tools/release/debian/__main__.py:187-197](), [nuitka/tools/release/osc_check/__main__.py:67-150]()

## Release Automation Architecture

**Core Release Module Structure**

```mermaid
flowchart TD
    subgraph "Release Tools Core"
        ReleaseBase["nuitka.tools.release.Release<br/>Common functionality"]
        DebianTools["nuitka.tools.release.Debian<br/>Debian-specific tools"]
        DocTools["nuitka.tools.release.Documentation<br/>Documentation validation"]
    end
    
    subgraph "Release Entry Points"
        MainRelease["misc/make-release.py<br/>Main release script"]
        UploadScript["misc/make-upload.py<br/>Upload coordinator"]
        BumpTool["nuitka/tools/release/bump<br/>Version management"]
    end
    
    subgraph "Distribution Entry Points"
        PyPITool["nuitka/tools/release/pypi<br/>PyPI uploads"]
        DebianTool["nuitka/tools/release/debian<br/>Debian packaging"]
        OSCTool["nuitka/tools/release/osc_upload<br/>RPM packaging"]
        MentorsTool["nuitka/tools/release/debian_mentors<br/>Debian mentors"]
    end
    
    ReleaseBase --> MainRelease
    ReleaseBase --> UploadScript
    ReleaseBase --> BumpTool
    
    DebianTools --> DebianTool
    DebianTools --> MentorsTool
    DocTools --> PyPITool
    
    MainRelease --> PyPITool
    MainRelease --> DebianTool
    MainRelease --> OSCTool
```

The release system provides:

- **Centralized validation**: `checkAtHome()`, `checkBranchName()`, `checkReleaseDocumentation()`
- **Git integration**: Branch detection, remote management, repository validation
- **Virtual environment isolation**: Clean build and test environments
- **Multi-format support**: Different archive formats for different distribution needs
- **Automated signing**: GPG signature generation for release verification

Sources: [nuitka/tools/release/Release.py:24-111](), [misc/make-release.py:36-63](), [nuitka/tools/release/pypi/__main__.py:22-51]()