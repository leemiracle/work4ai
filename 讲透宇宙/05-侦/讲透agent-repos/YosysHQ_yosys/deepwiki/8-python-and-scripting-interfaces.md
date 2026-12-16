<!-- source: DeepWiki mcp.deepwiki.com · repo YosysHQ/yosys · page 8 Python and Scripting Interfaces · fetched 2026-11-19 -->

# Python and Scripting Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kernel/tclapi.cc](kernel/tclapi.cc)
- [pyosys/.gitignore](pyosys/.gitignore)
- [pyosys/__init__.py](pyosys/__init__.py)
- [pyosys/generator.py](pyosys/generator.py)
- [pyosys/hashlib.h](pyosys/hashlib.h)
- [pyosys/wrappers_tpl.cc](pyosys/wrappers_tpl.cc)
- [pyproject.toml](pyproject.toml)
- [tests/pyosys/test_dict.py](tests/pyosys/test_dict.py)
- [tests/pyosys/test_idict.py](tests/pyosys/test_idict.py)
- [tests/pyosys/test_idstring_lifetime.py](tests/pyosys/test_idstring_lifetime.py)
- [tests/pyosys/test_import.py](tests/pyosys/test_import.py)
- [tests/pyosys/test_indirect_inheritance.py](tests/pyosys/test_indirect_inheritance.py)
- [tests/pyosys/test_logs.py](tests/pyosys/test_logs.py)
- [tests/pyosys/test_monitor.py](tests/pyosys/test_monitor.py)
- [tests/pyosys/test_set.py](tests/pyosys/test_set.py)
- [tests/various/tcl_apis.tcl](tests/various/tcl_apis.tcl)
- [tests/various/tcl_apis.v](tests/various/tcl_apis.v)
- [tests/various/tcl_apis.ys](tests/various/tcl_apis.ys)

</details>



Yosys provides several interfaces for scripting and extending its functionality beyond the standard command-line interface. These include a high-performance Python binding system (**PyOsys**), a **Tcl API** for integration with industry-standard EDA workflows, and a **C++ Plugin System** for adding custom passes and commands.

### Interface Overview

The scripting interfaces allow users to manipulate the [RTLIL Representation](#2.1) directly or orchestrate complex synthesis flows.

| Interface | Primary Technology | File Pointers | Purpose |
|:---|:---|:---|:---|
| **PyOsys** | pybind11 / Python | [pyosys/generator.py:1-32](), [pyosys/wrappers_tpl.cc:1-41]() | High-level design manipulation and Python-based synthesis scripts. |
| **Tcl API** | Tcl / C++ | [kernel/tclapi.cc:1-30]() | Legacy EDA tool compatibility and command orchestration. |
| **Plugins** | C++ / Dynamic Loading | [kernel/register.h:1-50]() | Extending Yosys with new C++ passes and frontends. |

---

## PyOsys Python Bindings

**PyOsys** provides a comprehensive Python interface to the Yosys kernel. It is built using `pybind11` and features an automated wrapper generator that translates C++ kernel headers into Pythonic classes.

The system supports:
*   **Opaque Containers**: Efficiently bridging Yosys `hashlib` structures (like `dict` and `set`) to Python [pyosys/hashlib.h:31-50]().
*   **Virtual Method Overriding**: Allowing Python classes to inherit from C++ classes like `Pass` or `Monitor` and override their behavior [pyosys/wrappers_tpl.cc:46-90]().
*   **Automatic Header Parsing**: Using `cxxheaderparser` to scan kernel headers and generate bindings for classes like `IdString`, `SigSpec`, and `Module` [pyosys/generator.py:156-213]().

For details, see [PyOsys Python Bindings](#8.1).

### Python Binding Architecture

The following diagram illustrates how C++ kernel entities are mapped to Python via the `generator.py` script and `pybind11` templates.

**PyOsys Entity Mapping**
```mermaid
graph TD
    subgraph "C++ Kernel Space"
        RTLIL_Module["RTLIL::Module"]
        RTLIL_Design["RTLIL::Design"]
        Pass_Class["Pass"]
        Hashlib_Dict["dict<K,V>"]
    end

    subgraph "PyOsys Binding Layer"
        Gen_Script["generator.py"]
        Wrappers_CC["wrappers_tpl.cc"]
        Trampolines["PassTrampoline"]
        Opaque_Bindings["bind_set / bind_vector"]
    end

    subgraph "Python User Space"
        Py_Module["libyosys.Module"]
        Py_Design["libyosys.Design"]
        Py_Pass["class MyPass(ys.Pass)"]
    end

    RTLIL_Module -.->|"Parsed by"| Gen_Script
    RTLIL_Design -.->|"Parsed by"| Gen_Script
    Pass_Class --> Trampolines
    Hashlib_Dict --> Opaque_Bindings
    
    Gen_Script --> Wrappers_CC
    Wrappers_CC --> Py_Module
    Wrappers_CC --> Py_Design
    Trampolines --> Py_Pass
    Opaque_Bindings --> Py_Module
```
**Sources:** [pyosys/generator.py:135-215](), [pyosys/wrappers_tpl.cc:43-89](), [pyosys/hashlib.h:131-150]()

---

## Tcl API and Plugin System

Yosys includes an embedded Tcl interpreter that allows for advanced scripting and integration with other EDA tools. The Tcl interface is implemented in `kernel/tclapi.cc` and provides commands to interact with the design database and call internal passes.

Key features include:
*   **Command Mapping**: The `yosys -import` command in Tcl maps all registered Yosys passes to Tcl procedures [kernel/tclapi.cc:81-97]().
*   **Attribute/Parameter Access**: Specialized Tcl commands like `rtlil::get_attr` and `rtlil::get_param` for inspecting design elements [kernel/tclapi.cc:234-245]().
*   **Plugin Loading**: A dynamic loading mechanism that allows `.so` (or `.dll`) files to register new passes into the `pass_register` global map.

For details, see [Tcl API and Plugin System](#8.2).

### Tcl to Kernel Command Flow

This diagram shows how a Tcl command string is dispatched through the Yosys kernel to execute a C++ `Pass`.

**Tcl Command Dispatch**
```mermaid
graph LR
    subgraph "Tcl Environment"
        Tcl_Cmd["yosys opt_clean"]
    end

    subgraph "Kernel Scripting Bridge"
        Tcl_API["tcl_yosys_cmd"]
        Pass_Call["Pass::call"]
    end

    subgraph "Kernel Registry"
        Pass_Reg["pass_register (std::map)"]
        Clean_Pass["OptCleanPass::execute"]
    end

    Tcl_Cmd --> Tcl_API
    Tcl_API -->|[kernel/tclapi.cc:109]| Pass_Call
    Pass_Call -->|[kernel/register.cc]| Pass_Reg
    Pass_Reg --> Clean_Pass
```
**Sources:** [kernel/tclapi.cc:75-113](), [kernel/tclapi.cc:82-95]()

---

## See Also

*   [RTLIL Representation](#2.1) — The data structures manipulated by these scripts.
*   [Pass Management](#2.3) — How C++ passes are registered and made available to Tcl and Python.

---

