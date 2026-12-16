<!-- source: DeepWiki mcp.deepwiki.com · repo verilator/verilator · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [Changes](Changes)
- [Makefile.in](Makefile.in)
- [README.rst](README.rst)
- [bin/verilator](bin/verilator)
- [ci/ci-install.bash](ci/ci-install.bash)
- [configure.ac](configure.ac)
- [docs/CONTRIBUTORS](docs/CONTRIBUTORS)
- [docs/guide/connecting.rst](docs/guide/connecting.rst)
- [docs/guide/contributors.rst](docs/guide/contributors.rst)
- [docs/guide/deprecations.rst](docs/guide/deprecations.rst)
- [docs/guide/example_binary.rst](docs/guide/example_binary.rst)
- [docs/guide/example_cc.rst](docs/guide/example_cc.rst)
- [docs/guide/example_dist.rst](docs/guide/example_dist.rst)
- [docs/guide/example_sc.rst](docs/guide/example_sc.rst)
- [docs/guide/exe_sim.rst](docs/guide/exe_sim.rst)
- [docs/guide/exe_verilator.rst](docs/guide/exe_verilator.rst)
- [docs/guide/extensions.rst](docs/guide/extensions.rst)
- [docs/guide/faq.rst](docs/guide/faq.rst)
- [docs/guide/install-cmake.rst](docs/guide/install-cmake.rst)
- [docs/guide/install.rst](docs/guide/install.rst)
- [docs/guide/languages.rst](docs/guide/languages.rst)
- [docs/guide/overview.rst](docs/guide/overview.rst)
- [docs/guide/simulating.rst](docs/guide/simulating.rst)
- [docs/guide/verilating.rst](docs/guide/verilating.rst)
- [docs/guide/warnings.rst](docs/guide/warnings.rst)
- [docs/spelling.txt](docs/spelling.txt)
- [examples/make_hello_binary/.gitignore](examples/make_hello_binary/.gitignore)
- [examples/make_hello_binary/Makefile](examples/make_hello_binary/Makefile)
- [include/verilated.mk.in](include/verilated.mk.in)
- [include/verilated_funcs.h](include/verilated_funcs.h)
- [include/verilated_types.h](include/verilated_types.h)
- [nodist/fuzzer/actual_fail](nodist/fuzzer/actual_fail)
- [nodist/fuzzer/generate_dictionary](nodist/fuzzer/generate_dictionary)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/Makefile.in](src/Makefile.in)
- [src/Makefile_obj.in](src/Makefile_obj.in)
- [src/V3Ast.cpp](src/V3Ast.cpp)
- [src/V3Ast.h](src/V3Ast.h)
- [src/V3AstNodeDType.h](src/V3AstNodeDType.h)
- [src/V3AstNodeExpr.h](src/V3AstNodeExpr.h)
- [src/V3AstNodeOther.h](src/V3AstNodeOther.h)
- [src/V3AstNodes.cpp](src/V3AstNodes.cpp)
- [src/V3Const.cpp](src/V3Const.cpp)
- [src/V3EmitCFunc.cpp](src/V3EmitCFunc.cpp)
- [src/V3EmitCFunc.h](src/V3EmitCFunc.h)
- [src/V3EmitMk.cpp](src/V3EmitMk.cpp)
- [src/V3Error.cpp](src/V3Error.cpp)
- [src/V3Error.h](src/V3Error.h)
- [src/V3FileLine.cpp](src/V3FileLine.cpp)
- [src/V3FileLine.h](src/V3FileLine.h)
- [src/V3Global.cpp](src/V3Global.cpp)
- [src/V3Global.h](src/V3Global.h)
- [src/V3LinkDot.cpp](src/V3LinkDot.cpp)
- [src/V3LinkParse.cpp](src/V3LinkParse.cpp)
- [src/V3Number.cpp](src/V3Number.cpp)
- [src/V3Number.h](src/V3Number.h)
- [src/V3Options.cpp](src/V3Options.cpp)
- [src/V3Options.h](src/V3Options.h)
- [src/V3Param.cpp](src/V3Param.cpp)
- [src/V3ParseImp.cpp](src/V3ParseImp.cpp)
- [src/V3ParseImp.h](src/V3ParseImp.h)
- [src/V3SymTable.h](src/V3SymTable.h)
- [src/V3Task.cpp](src/V3Task.cpp)
- [src/V3Width.cpp](src/V3Width.cpp)
- [src/Verilator.cpp](src/Verilator.cpp)
- [src/config_package.h.in](src/config_package.h.in)
- [src/config_rev](src/config_rev)
- [src/verilog.l](src/verilog.l)
- [src/verilog.y](src/verilog.y)
- [test_regress/Makefile_obj](test_regress/Makefile_obj)
- [test_regress/t/t_concat_string.py](test_regress/t/t_concat_string.py)
- [test_regress/t/t_const_number_unsized_parse.py](test_regress/t/t_const_number_unsized_parse.py)
- [test_regress/t/t_flag_make_cmake_pch.py](test_regress/t/t_flag_make_cmake_pch.py)
- [test_regress/t/t_hier_block_cmake/CMakeLists.txt](test_regress/t/t_hier_block_cmake/CMakeLists.txt)
- [test_regress/t/t_hier_block_cmake_symlink.py](test_regress/t/t_hier_block_cmake_symlink.py)
- [verilator-config.cmake.in](verilator-config.cmake.in)

</details>



## Purpose and Scope

This page introduces Verilator, a high-performance SystemVerilog-to-C++ compiler and cycle-accurate simulator [Changes:12-13](), [configure.ac:15-17](). It provides a high-level overview of Verilator's purpose, key capabilities, and overall architecture. 

For detailed technical descriptions of specific subsystems, see the following child pages:
- [System Architecture](#1.1) — Major subsystems of Verilator and their interactions.
- [Compilation Pipeline](#1.2) — Sequential flow from Verilog source to executable simulation.
- [Getting Started](#1.3) — Basic usage, command-line options, and build integration.

Sources: [Changes:12-13](), [configure.ac:15-17]()

## What is Verilator?

Verilator is a compiler rather than an event-driven interpreter [Changes:12-13](), [bin/verilator:1-42](). It translates synthesizable Verilog and SystemVerilog designs into optimized C++ or SystemC code [configure.ac:15-17](). When compiled with a standard C++ compiler (`g++` or `clang++`), this code yields a simulation executable that models cycle-accurate behavior significantly faster than traditional interpretive simulators [bin/verilator:1-180]().

Its primary use cases include static linting, design verification, co-simulation with C++ testbenches, and continuous integration workflows [Changes:1-11]().

Sources: [Changes:1-13](), [bin/verilator:1-180](), [configure.ac:15-17]()

## Sub-Topics and Architecture Overview

### System Architecture

Verilator is organized into major modular subsystems: the frontend (`V3PreProc`, `verilog.y`, `verilog.l`), semantic analysis (`V3LinkDot`, `V3Width`), a transformation and optimization pipeline (`V3Const`, `V3Param`), code emission (`V3EmitC`, `V3EmitMk`), and a C++ runtime (`verilated.cpp/h`) [src/V3Ast.h:51-80](), [src/V3Width.cpp:16-39](), [src/V3Param.cpp:16-46](). 

For detailed information on how these subsystems interact, see [System Architecture](#1.1).

Title: "Frontend and Semantic Analysis Code Entities"
```mermaid
graph TB
    subgraph "Natural Language Space"
        PP["Preprocessor Subsystem"]
        Parser["Parser & Lexer"]
        Linker["Name Resolution & Linking"]
        WidthEngine["Width & Type Inference"]
    end
    
    subgraph "Code Entity Space"
        V3PreProc["V3PreProc / V3PreShell<br/>[src/V3PreProc.h]"]
        FlexBison["verilog.l / verilog.y<br/>[src/verilog.y]"]
        V3LinkDot["V3LinkDot<br/>[src/V3LinkDot.cpp]"]
        V3Width["V3Width<br/>[src/V3Width.cpp]"]
    end
    
    PP --> V3PreProc
    Parser --> FlexBison
    Linker --> V3LinkDot
    WidthEngine --> V3Width
```
Sources: [src/V3Width.cpp:16-39](), [src/V3LinkDot.cpp:16-29](), [src/verilog.y:1-50]()

### Compilation Pipeline

The compilation flow proceeds sequentially from source preprocessing and parsing into an Abstract Syntax Tree (`AstNetlist`), through numerous optimization passes, and finally to C++ source and build file emission [src/V3Width.cpp:16-39](), [src/V3Param.cpp:16-46]().

For detailed information on each step of this pipeline, see [Compilation Pipeline](#1.2).

Title: "Optimization and Code Generation Code Entities"
```mermaid
graph TB
    subgraph "Natural Language Space"
        ParamEngine["Parameterization & Cloning"]
        ConstFolder["Constant Folding"]
        Emitter["C++ Code Emission"]
        RuntimeLib["Simulation Runtime"]
    end
    
    subgraph "Code Entity Space"
        V3Param["V3Param<br/>[src/V3Param.cpp]"]
        V3Const["V3Const<br/>[src/V3Const.cpp]"]
        V3EmitC["V3EmitC / V3EmitCFunc<br/>[src/V3EmitCFunc.cpp]"]
        VerilatedCpp["verilated.cpp<br/>[include/verilated.h]"]
    end
    
    ParamEngine --> V3Param
    ConstFolder --> V3Const
    Emitter --> V3EmitC
    RuntimeLib --> VerilatedCpp
```
Sources: [src/V3Const.cpp:16-21](), [src/V3Param.cpp:16-46](), [src/V3Ast.h:20-22]()

### Getting Started

Users interact with Verilator via the `verilator` Perl wrapper script and `verilator_bin` executable [bin/verilator:1-42](), integrating simulation models into standard build systems like Make (`verilated.mk`) or CMake (`verilator-config.cmake`) [configure.ac:20]().

For practical guides, command-line flags, and examples, see [Getting Started](#1.3).

Sources: [bin/verilator:1-42](), [src/V3Ast.h:51-80](), [src/V3Width.cpp:16-39](), [src/V3Param.cpp:16-46](), [configure.ac:20]()

---

