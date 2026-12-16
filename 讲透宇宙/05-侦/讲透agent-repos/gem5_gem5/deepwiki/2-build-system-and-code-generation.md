<!-- source: DeepWiki mcp.deepwiki.com · repo gem5/gem5 · page 2 Build System and Code Generation · fetched 2026-11-19 -->

# Build System and Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SConstruct](SConstruct)
- [build_tools/marshal.py](build_tools/marshal.py)
- [site_scons/gem5_scons/__init__.py](site_scons/gem5_scons/__init__.py)
- [site_scons/gem5_scons/configure.py](site_scons/gem5_scons/configure.py)
- [site_scons/gem5_scons/defaults.py](site_scons/gem5_scons/defaults.py)
- [site_scons/gem5_scons/kconfig.py](site_scons/gem5_scons/kconfig.py)
- [src/SConscript](src/SConscript)
- [src/base/SConscript](src/base/SConscript)
- [src/base/inet.cc](src/base/inet.cc)
- [src/base/inet.hh](src/base/inet.hh)
- [src/base/random.cc](src/base/random.cc)
- [src/base/random.hh](src/base/random.hh)
- [src/base/random.test.cc](src/base/random.test.cc)
- [src/cpu/SConscript](src/cpu/SConscript)
- [src/kern/SConscript](src/kern/SConscript)
- [src/python/SConscript](src/python/SConscript)
- [src/python/embedded.cc](src/python/embedded.cc)
- [src/python/embedded.hh](src/python/embedded.hh)
- [src/python/gem5py.cc](src/python/gem5py.cc)
- [src/python/importer.cc](src/python/importer.cc)
- [src/python/importer.py](src/python/importer.py)
- [src/python/m5/SimObject.py](src/python/m5/SimObject.py)
- [src/python/m5/__init__.py](src/python/m5/__init__.py)
- [src/python/m5/event.py](src/python/m5/event.py)
- [src/python/m5/main.py](src/python/m5/main.py)
- [src/python/m5/objects/__init__.py](src/python/m5/objects/__init__.py)
- [src/python/m5/options.py](src/python/m5/options.py)
- [src/python/m5/proxy.py](src/python/m5/proxy.py)
- [src/python/m5/simulate.py](src/python/m5/simulate.py)
- [src/python/m5/ticks.py](src/python/m5/ticks.py)
- [src/python/m5/trace.py](src/python/m5/trace.py)
- [src/python/m5/util/__init__.py](src/python/m5/util/__init__.py)
- [src/python/m5/util/convert.py](src/python/m5/util/convert.py)
- [src/python/m5/util/dot_writer.py](src/python/m5/util/dot_writer.py)
- [src/python/m5/util/fdthelper.py](src/python/m5/util/fdthelper.py)
- [src/python/m5/util/terminal.py](src/python/m5/util/terminal.py)
- [src/sim/ClockedObject.py](src/sim/ClockedObject.py)
- [src/sim/SConscript](src/sim/SConscript)
- [src/sim/SubSystem.py](src/sim/SubSystem.py)
- [src/sim/clocked_object.cc](src/sim/clocked_object.cc)
- [src/sim/clocked_object.hh](src/sim/clocked_object.hh)
- [src/sim/drain.cc](src/sim/drain.cc)
- [src/sim/drain.hh](src/sim/drain.hh)
- [src/sim/init.cc](src/sim/init.cc)
- [src/sim/init.hh](src/sim/init.hh)
- [src/sim/main.cc](src/sim/main.cc)
- [src/sim/mathexpr.cc](src/sim/mathexpr.cc)
- [src/sim/mathexpr.hh](src/sim/mathexpr.hh)
- [src/sim/power/MathExprPowerModel.py](src/sim/power/MathExprPowerModel.py)
- [src/sim/power/PowerModelState.py](src/sim/power/PowerModelState.py)
- [src/sim/power/SConscript](src/sim/power/SConscript)
- [src/sim/sim_object.cc](src/sim/sim_object.cc)
- [src/sim/sim_object.hh](src/sim/sim_object.hh)
- [src/sim/stat_register.hh](src/sim/stat_register.hh)
- [src/sim/sub_system.cc](src/sim/sub_system.cc)
- [src/sim/sub_system.hh](src/sim/sub_system.hh)
- [util/slicc](util/slicc)

</details>



## Purpose and Scope

This document provides a high-level overview of gem5's build system and code generation pipeline. It outlines how the gem5 simulator is built, including its integration with the SCons build system, the embedding and loading of Python modules, how SimObject code is generated and compiled, and the overall architecture of the build process.

Detailed technical explanations of each sub-topic are covered in child pages:

- [SCons Build Infrastructure](#2.1)
- [Python Embedding and Import System](#2.2)
- [SimObject Framework and Parameters](#2.3)
- [Code Generation Pipeline](#2.4)

---

## Build System Architecture

gem5 employs the SCons build system, augmented with custom infrastructure for configuration management, code generation, and embedding Python code into the binary. The top-level build script is the `SConstruct` file, which governs the entire build process.

The build process includes:

- Parsing build variants (e.g., `debug`, `opt`, `fast`) and ISA targets (e.g., `X86`, `ARM`).
- Integrating the Linux kernel-inspired Kconfig system for configuration selection.
- Generating code for SimObjects, ISA decoding, and enum definitions.
- Embedding Python configuration code as marshaled bytecode.
- Compiling generated and source C++/Python code.
- Linking final simulators with embedded Python runtimes.

### Build Orchestration Overview

```mermaid
graph TB
    CLI["User Build Command<br/>scons build/X86/gem5.opt"]

    SConstruct["SConstruct:1-1703<br/>Top-level build script"]

    CLI --> SConstruct

    subgraph "Configuration Phase"
        BuildOpts["build_opts/<br/>Predefined configurations (SConstruct:220-223)"]
        Kconfig["Kconfig system<br/>gem5_scons/kconfig.py"]
        BuildEnv["Build environment dictionary<br/>env['CONF'] (SConstruct:903)"]

        SConstruct --> BuildOpts
        BuildOpts --> Kconfig
        Kconfig --> BuildEnv
    end

    subgraph "Environment Setup"
        EnvDefaults["EnvDefaults Tool<br/>site_scons/gem5_scons/defaults.py"]
        CompilerCheck["Compiler detection and flags<br/>SConstruct:459-476"]
        ToolsInit["Custom SCons Tools Initialization<br/>SConstruct:193-196"]

        BuildEnv --> EnvDefaults
        EnvDefaults --> CompilerCheck
        CompilerCheck --> ToolsInit
    end

    subgraph "Sources and Code Generation"
        SConscript["src/SConscript:1-749<br/>Main build rules"]
        PySource["Python source wrapper<br/>src/SConscript:100-141"]
        SimObject["SimObject wrapper<br/>src/SConscript:142-240"]

        ToolsInit --> SConscript
        SConscript --> PySource
        SConscript --> SimObject
    end

    subgraph "Code Generators"
        Marshal["marshal.py: Python bytecode compiler<br/>build_tools/marshal.py"]
        SimObjGen["SimObject param struct generators<br/>sim_object_param_struct_hh.py, sim_object_param_struct_cc.py"]
        EnumGen["Enum generators<br/>enum_hh.py, enum_cc.py"]
        ISAParser["ISA parser (decoder.isa to C++)"]

        PySource --> Marshal
        SimObject --> SimObjGen
        SimObject --> EnumGen
        ISAParser
    end

    subgraph "Compilation and Linking"
        Compiler["Compiler (g++/clang++)"]
        Objects["Object files (.o, .do, .fo)"]
        Linker["Linker"]
        Binary["gem5 binaries (gem5.opt, gem5.debug, gem5.fast)"]

        Marshal --> Compiler
        SimObjGen --> Compiler
        EnumGen --> Compiler
        ISAParser --> Compiler
        Compiler --> Objects
        Objects --> Linker
        Linker --> Binary
    end
```

**Sources:** [SConstruct:1-1008](), [src/SConscript:1-748](), [site_scons/gem5_scons/defaults.py:46-114]()

---

## Kconfig Build Configuration

gem5 leverages a Kconfig-based system, inspired by the Linux kernel, to manage build-time configuration options. This system allows users to interactively select features and build options using text-based or graphical interfaces or by loading predefined configuration sets (defconfig).

### Kconfig Integration Flow

```mermaid
graph LR
    UserAction["User build commands:<br/>scons menuconfig build/X86<br/>scons build/ARM/gem5.opt"]

    KconfigAction["Kconfig action in SConstruct<br/>(SConstruct:393-422)"]
    KconfigTools["Kconfig helpers:<br/>gem5_scons/kconfig.py, menuconfig.py, guiconfig.py, defconfig.py"]
    BaseKconfig["Base Kconfig interface:<br/>build_tools/kconfig_base.py (SConstruct:893-900)"]

    MainKconfig["src/Kconfig file<br/>Main configuration"]
    ExtrasKconfig["Additional Kconfig files from EXTRAS<br/>(SConstruct:889)"]

    DotConfig[".config file:<br/>build gem5.build/config (SConstruct:577)"]

    ConfDict["Build environment dict:<br/>env['CONF'] (SConstruct:903)"]
    ConfigFile["ConfigFile builder:<br/>gem5_scons/builders.py (SConscript:597-598)"]

    UserAction --> KconfigAction --> KconfigTools --> BaseKconfig
    BaseKconfig --> MainKconfig
    BaseKconfig --> ExtrasKconfig
    MainKconfig --> DotConfig
    ExtrasKconfig --> DotConfig
    DotConfig --> ConfDict --> ConfigFile
```

### Common Kconfig Build Commands

| Command     | Description                            |
|-------------|------------------------------------|
| menuconfig  | Text interactive configuration UI  |
| guiconfig   | Graphical config interface          |
| defconfig   | Load predefined config template     |
| olddefconfig| Update config with default new opts |
| setconfig   | Set single config options explicitly|

**Sources:** [SConstruct:393-422](), [site_scons/gem5_scons/kconfig.py:32-91](), [SConstruct:889-900]()

---

## Code Generation Pipeline

Before compiling C++ sources, gem5's build system runs several code generation steps to prepare simulation parameters, embedded Python modules, and ISA decoders.

### High-Level Code Generation Architecture

```mermaid
graph TB
    subgraph "Source Inputs"
        PythonFiles["Python source files (.py)"]
        SimObjectDefs["SimObject definitions (e.g., mem/Cache.py)"]
        ISA_Files["ISA definition files (.isa)"]
    end

    subgraph "Generators"
        MarshalPy["marshal.py:<br/>Compiles Python to marshalled bytecode"]
        SimObjParams["SimObject param struct generators"]
        EnumGen["Enum header and source generators"]
        ISAParserTool["ISA parser tool (decodes .isa files)"]
    end

    subgraph "Generated Outputs"
        PyCCFiles[".py.cc files:<br/>Embedded Python bytecode<br/>src/SConscript:125-140"]
        ParamHHFiles["params/*.hh headers"]
        ParamCCFiles["python/_m5/param_*.cc bindings"]
        EnumHHFiles["enums/*.hh enum declarations"]
        EnumCCFiles["enums/*.cc enum implementations"]
        DecoderCppFiles["Parsed ISA decoder C++ files"]
    end

    PythonFiles --> MarshalPy --> PyCCFiles
    SimObjectDefs --> SimObjParams --> ParamHHFiles
    SimObjectDefs --> SimObjParams --> ParamCCFiles
    SimObjectDefs --> EnumGen --> EnumHHFiles
    SimObjectDefs --> EnumGen --> EnumCCFiles
    ISA_Files --> ISAParserTool --> DecoderCppFiles
```

**Sources:** [src/SConscript:100-283](), [build_tools/marshal.py:1-107]()

---

### Python Embedding with marshal.py

Python configuration scripts are compiled into bytecode and embedded as C++ files (`.py.cc`) inside gem5 binaries, enabling execution without requiring external Python files at runtime.

**Marshal Workflow**

```mermaid
graph LR
    PySourceDecl["PySource() class call<br/>src/SConscript:100-141"]
    Gem5pyExec["gem5py helper executable<br/>src/SConscript:90-93"]
    MarshalScript["marshal.py script<br/>build_tools/marshal.py"]
    GenCommand["SCons Command using gem5py<br/>src/SConscript:133-139"]

    CompilePy["compile() Python<br/>marshal.py:53"]
    MarshalBytecode["marshal.dumps() bytecode serialization<br/>marshal.py:54"]
    WriteCCFile["Write embedded .py.cc C++ file<br/>marshal.py:68-105"]

    PySourceDecl --> GenCommand
    GenCommand --> Gem5pyExec
    GenCommand --> MarshalScript
    MarshalScript --> CompilePy --> MarshalBytecode --> WriteCCFile
```

**Example Generated `.py.cc` File Structure**

```cpp
#include "python/embedded.hh"

namespace gem5 {
namespace {

uint8_t data[] = {
    // Marshaled Python bytecode bytes
    0x63, 0x00, 0x00, 0x00, ...
};

// Registration of the embedded module with the importer
EmbeddedPython embedded("m5.main", data, sizeof(data));

} // anonymous namespace
} // namespace gem5
```

**Sources:** [src/SConscript:100-141](), [build_tools/marshal.py:53-105]()

---

### SimObject Code Generation

SimObjects represent simulation components exposed to configuration and runtime. The build system generates C++ parameter structs and Python bindings automatically for defined SimObjects.

**SimObject Code Generation Flow**

```mermaid
graph TB
    SimObjectPy["SimObject Python class files<br/>Example: src/mem/Cache.py"]
    SimObjectCall["SimObject() call declaration<br/>src/SConscript:142-240"]

    ParamHHGen["Generate parameters header (.hh)<br/>src/SConscript:173-179"]
    ParamHHFile["params/BaseCache.hh<br/>Contains C++ Params struct"]

    ParamCCGen["Generate Python bindings (.cc)<br/>src/SConscript:182-192"]
    ParamCCFile["python/_m5/param_BaseCache.cc<br/>PyBind11 class bindings"]

    CXXConfigHHGen["Generate C++ config header (optional)<br/>src/SConscript:195-201"]
    CXXConfigCCGen["Generate C++ config source (optional)<br/>src/SConscript:204-212"]
    CXXConfigFiles["cxx_config/*.hh and *.cc"]

    EnumHHGen["Generate enums header (.hh)<br/>src/SConscript:216-225"]
    EnumCCGen["Generate enums source (.cc)<br/>src/SConscript:226-239"]
    EnumFiles["enums/*.hh and enums/*.cc"]

    SimObjectPy --> SimObjectCall
    SimObjectCall --> ParamHHGen --> ParamHHFile
    SimObjectCall --> ParamCCGen --> ParamCCFile
    SimObjectCall --> CXXConfigHHGen --> CXXConfigFiles
    SimObjectCall --> CXXConfigCCGen --> CXXConfigFiles
    SimObjectCall --> EnumHHGen --> EnumFiles
    SimObjectCall --> EnumCCGen --> EnumFiles
```

**Example generated Params struct header snippet**
```cpp
// params/BaseCache.hh
#ifndef __PARAMS__BaseCache__
#define __PARAMS__BaseCache__

namespace gem5 {
struct BaseCacheParams : public ClockedObjectParams {
    uint64_t size;
    // Other parameters...
};
} // namespace gem5
#endif
```

**Sources:** [src/SConscript:142-240](), [src/python/m5/SimObject.py:132-194]()

---

### Command Pattern for Code Generation

The build system uses helper executables, `gem5py` and `gem5py_m5`, to run Python scripts that generate code:

- `gem5py` is a minimal Python interpreter helper.
- `gem5py_m5` loads the `_m5` embedded module for generation requiring bindings.

All commands utilize `env.Command()` in SCons, with a wrapper `MakeAction` to improve readability of build steps.

**Command Execution Flow**

```mermaid
graph LR
    gem5py["gem5py executable<br/>src/SConscript:90-93"]
    gem5py_m5["gem5py_m5 executable<br/>src/SConscript:90-93"]

    MarshalScript["marshal.py<br/>build_tools/"]
    ParamHHScript["sim_object_param_struct_hh.py<br/>build_tools/"]
    ParamCCScript["sim_object_param_struct_cc.py<br/>build_tools/"]
    EnumHHScript["enum_hh.py<br/>build_tools/"]
    EnumCCScript["enum_cc.py<br/>build_tools/"]

    EnvCommand["SCons env.Command calls<br/>src/SConscript:133-139,173-192"]
    MakeAction["MakeAction wrapper<br/>Improved command output"]

    gem5py --> MarshalScript --> EnvCommand --> MakeAction
    gem5py_m5 --> ParamHHScript --> EnvCommand --> MakeAction
    gem5py_m5 --> ParamCCScript --> EnvCommand --> MakeAction
    gem5py_m5 --> EnumHHScript --> EnvCommand --> MakeAction
    gem5py_m5 --> EnumCCScript --> EnvCommand --> MakeAction
```

**Example command line for marshal.py:**

```bash
"gem5py" "marshal.py" "target.py.cc" "source.py" "module.path" "abspath"
```

**Sources:** [src/SConscript:90-93](), [src/SConscript:133-139](), [src/SConscript:173-192]()

---

## Build Variants and Compiler Setup

gem5 supports three main build variants to balance debug and performance needs:

- `debug`: Full debug symbols, no optimization, tracing and assertions enabled.
- `opt`: Optimized build with debug symbols and tracing.
- `fast`: Highest optimization, no debug/tracing, no assertions.

### Build Variants Architecture

```mermaid
graph TB
    BaseEnv["Base build environment<br/>(src/SConscript:553-673)"]

    DebugEnv["debug env<br/>OBJSUFFIX='.do'<br/>Flags: -ggdb3, -O0, GEM5_DEBUG (src/SConscript:674-693)"]
    OptEnv["opt env<br/>OBJSUFFIX='.o'<br/>Flags: -g, -O3, LTO, TRACING_ON=1"]
    FastEnv["fast env<br/>OBJSUFFIX='.fo'<br/>Flags: -O3, LTO, NDEBUG, TRACING_ON=0"]

    DebugBin["gem5.debug binary<br/>Full debug, assertions"]
    OptBin["gem5.opt binary<br/>Optimized with debug/tracing"]
    FastBin["gem5.fast binary<br/>Optimized fast"]

    BaseEnv --> DebugEnv --> DebugBin
    BaseEnv --> OptEnv --> OptBin
    BaseEnv --> FastEnv --> FastBin
```

| Variant | Object Suffix | Defines                     | Optimization | Debug Info | Use Case                    |
|---------|---------------|-----------------------------|--------------|------------|-----------------------------|
| debug   | `.do`         | `GEM5_DEBUG`, `TRACING_ON=1` | `-O0`        | `-ggdb3`   | Development and debugging   |
| opt     | `.o`          | `TRACING_ON=1`               | `-O3` + LTO  | `-g`       | Performance with tracing    |
| fast    | `.fo`         | `NDEBUG`, `TRACING_ON=0`     | `-O3` + LTO  | (none)     | Fast production simulations |

**Sources:** [src/SConscript:674-707](), [SConstruct:684-698]()

---

## Runtime Initialization and Python Embedding

At startup, gem5 initializes embedded Python modules and sets up the import system to support embedded configuration scripts seamlessly.

### Initialization Sequence Overview

```mermaid
graph TB
    Main["main() (src/sim/main.cc:48-97)"]
    InitSignals["initSignals()"]
    PyConfig["Set Python program name and flags"]
    ScopedInterpreter["py::scoped_interpreter object initializes Python runtime"]

    Importer["Import `importer` module<br/>src/python/importer.py"]
    InstallHook["Install CodeImporter instance and register import hook"]
    CodeImporterClass["CodeImporter custom import hook class"]

    ImportM5["Import 'm5' Python package"]
    M5Init["_m5 c++ module imported and initialized<br/>src/python/m5/__init__.py, src/sim/init.cc"]

    EmbeddedPythonReg["EmbeddedPython global constructors<br/>src/python/embedded.cc"]
    RegisterModules["Add embedded modules to CodeImporter"]

    UserMain["Run gem5.main() (src/python/m5/main.py)"]
    ParseOptions["Parse command line Python options"]
    UserScript["User configuration script execution (configs/example/*.py)"]
    Instantiate["Call m5.instantiate() to create simulation C++ objects"]
    Simulate["Call m5.simulate() to start simulation loop"]

    Main --> InitSignals --> PyConfig --> ScopedInterpreter
    ScopedInterpreter --> Importer --> InstallHook --> CodeImporterClass
    CodeImporterClass --> ImportM5 --> M5Init
    M5Init --> EmbeddedPythonReg --> RegisterModules
    RegisterModules --> UserMain --> ParseOptions --> UserScript --> Instantiate --> Simulate
```

### EmbeddedPython and CodeImporter

- `EmbeddedPython` objects (constructed from `.py.cc` files) register embedded Python bytecode modules globally.
- `CodeImporter` implements `sys.meta_path` import hooks that load embedded bytecode modules transparently.
- Optionally, environment variable `M5_OVERRIDE_PY_SOURCE` allows loading from filesystem instead of embedded modules for development ease.

**Sources:** [src/sim/main.cc:48-97](), [src/sim/init.cc:129-145](), [src/python/importer.py:48-92](), [src/python/embedded.cc:15-64](), [src/python/importer.cc:1-52](), [src/python/m5/main.py:388-672]()

---

## Build Product Classes and Source Management

gem5’s build system uses Python classes to manage build products and source files in a modular and extensible manner.

### Build Product Hierarchy

```mermaid
graph TB
    TopLevelMeta["TopLevelMeta metaclass<br/>src/SConscript:318-326"]
    TopLevelBase["TopLevelBase base class<br/>src/SConscript:327-371"]

    StaticLib["StaticLib (.a libs)<br/>src/SConscript:373-383"]
    SharedLib["SharedLib (.so/.dylib)<br/>src/SConscript:384-404"]
    
    Executable["Executable base class<br/>src/SConscript:406-436"]
    Gem5["Gem5 main binary<br/>src/SConscript:438-448"]
    GTest["GTest unit tests<br/>src/SConscript:451-478"]

    TopLevelMeta --> TopLevelBase
    TopLevelBase --> StaticLib
    TopLevelBase --> SharedLib
    TopLevelBase --> Executable
    Executable --> Gem5
    Executable --> GTest
```

**Example instantiation:**

```python
lib_name = 'gem5_${ENV_LABEL}'
lib_filter = with_tag('gem5 lib')

StaticLib(lib_name, lib_filter)   # libgem5_opt.a
SharedLib(lib_name, lib_filter)   # libgem5_opt.so

Gem5('gem5', with_any_tags('gem5 lib', 'main'))  # gem5.opt binary
```

### Source File Classes and Tags

The build system distinguishes different source types with tagging support for selective compilation:

- **Source**: Regular C++ source files.
- **PySource**: Python source files compiled to embedded bytecode.
- **SimObject**: SimObject definitions that trigger code generation.
- **ProtoBuf**, **GdbXml**: Other special source types.

Tags control inclusion in libraries or binaries, e.g., `gem5 lib`, `python`, `m5_module`, `gem5 trace`, `main`.

```mermaid
graph TB
    SourceItem["SourceItem base class"]
    SourceFile["SourceFile class"]
    SourceList["SourceList class"]

    Source["C++ source files"]
    PySource["Python source files"]
    SimObject["SimObject files"]
    ProtoBuf["Protocol Buffer files"]
    GdbXml["GDB XML files"]

    SourceItem --> SourceFile --> Source
    SourceFile --> PySource
    SourceFile --> SimObject
    SourceFile --> ProtoBuf
    SourceFile --> GdbXml
```

**Sources:** [src/SConscript:76-283](), [site_scons/gem5_scons/sources.py:1-end]()

---

## Build Process Summary

The build execution sequence is:

1. **Parse build target:** User invokes SCons with a target like `build/X86/gem5.opt`.
2. **Configure build:** The system loads or creates `.config` files using Kconfig, translating settings into `env['CONF']`.
3. **Prepare environment:** Compiler, flags, and custom SCons tools are initialized.
4. **Source scanning:** `SConscript` files across `src/` are loaded, declaring source sets.
5. **Code generation:** Python source is marshaled; SimObject parameters, enums, ISA decoders are generated as C++ sources.
6. **Compile code:** All generated and source C++ files are compiled into object files according to build variant rules.
7. **Link:** The final binaries (`gem5.opt`, `gem5.debug`, etc.) are linked, embedding Python bytecode.
8. **Runtime initialization:** On execution, embedded Python modules load through custom import hooks; the configuration script runs; SimObjects instantiate; simulation begins.

This intricate pipeline allows gem5 to seamlessly integrate Python configurability, C++ simulation speed, and flexible feature selection.

**Sources:** [SConstruct:1-1008](), [src/SConscript:1-748](), [src/sim/main.cc:48-97]()

---

For more detailed information on each component described here, visit the child pages:

- [SCons Build Infrastructure](#2.1)
- [Python Embedding and Import System](#2.2)
- [SimObject Framework and Parameters](#2.3)
- [Code Generation Pipeline](#2.4)

---

