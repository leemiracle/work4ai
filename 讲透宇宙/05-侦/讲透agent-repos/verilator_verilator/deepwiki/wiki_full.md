# Page: Overview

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

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [Changes](Changes)
- [Makefile.in](Makefile.in)
- [bin/verilator](bin/verilator)
- [configure.ac](configure.ac)
- [docs/guide/exe_verilator.rst](docs/guide/exe_verilator.rst)
- [docs/guide/install-cmake.rst](docs/guide/install-cmake.rst)
- [docs/guide/warnings.rst](docs/guide/warnings.rst)
- [include/verilated.cpp](include/verilated.cpp)
- [include/verilated.h](include/verilated.h)
- [include/verilated.mk.in](include/verilated.mk.in)
- [include/verilated_cov.cpp](include/verilated_cov.cpp)
- [include/verilated_cov.h](include/verilated_cov.h)
- [include/verilated_dpi.cpp](include/verilated_dpi.cpp)
- [include/verilated_dpi.h](include/verilated_dpi.h)
- [include/verilated_fst_c.cpp](include/verilated_fst_c.cpp)
- [include/verilated_fst_c.h](include/verilated_fst_c.h)
- [include/verilated_funcs.h](include/verilated_funcs.h)
- [include/verilated_imp.h](include/verilated_imp.h)
- [include/verilated_save.cpp](include/verilated_save.cpp)
- [include/verilated_save.h](include/verilated_save.h)
- [include/verilated_sym_props.h](include/verilated_sym_props.h)
- [include/verilated_syms.h](include/verilated_syms.h)
- [include/verilated_trace.h](include/verilated_trace.h)
- [include/verilated_trace_imp.h](include/verilated_trace_imp.h)
- [include/verilated_types.h](include/verilated_types.h)
- [include/verilated_vcd_c.cpp](include/verilated_vcd_c.cpp)
- [include/verilated_vcd_c.h](include/verilated_vcd_c.h)
- [include/verilated_vpi.cpp](include/verilated_vpi.cpp)
- [include/verilated_vpi.h](include/verilated_vpi.h)
- [include/verilatedos.h](include/verilatedos.h)
- [include/verilatedos_c.h](include/verilatedos_c.h)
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
- [src/V3EmitCSyms.cpp](src/V3EmitCSyms.cpp)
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
- [test_regress/t/t_vpi_var.cpp](test_regress/t/t_vpi_var.cpp)
- [test_regress/t/t_vpi_var.v](test_regress/t/t_vpi_var.v)
- [test_regress/t/t_vpi_var2.v](test_regress/t/t_vpi_var2.v)
- [test_regress/t/t_vpi_var3.v](test_regress/t/t_vpi_var3.v)

</details>



## Purpose and Scope

This document details the major subsystems of Verilator and their interactions during the translation of Verilog and SystemVerilog designs into optimized C++ models. The architecture encompasses the **Frontend**, **Semantic Analysis**, **Transformation Pipeline**, **Code Generation**, and the **Runtime System**.

Sources: [src/Verilator.cpp:1-50](), [src/V3Global.h:1-50]()

## Overall Architecture

Verilator reads Verilog/SystemVerilog sources, processes them through parsing and extensive optimization passes, and emits C++ code and build descriptions that link against the Verilated runtime library.

```mermaid
graph TB
    subgraph Frontend["Frontend & Parsing"]
        VLOG["Verilog/SV Source"]
        PREPROC["V3PreProc<br/>Preprocessor"]
        LEX["verilog.l<br/>Flex Lexer"]
        PARSE["verilog.y<br/>Bison Parser"]
    end
    
    subgraph Core["Core Compiler Pipeline (AST)"]
        AST["AstNetlist<br/>Abstract Syntax Tree"]
        
        subgraph Analysis["Semantic Analysis"]
            LINK["V3LinkDot<br/>Name Resolution"]
            WIDTH["V3Width<br/>Width/Type Inference"]
            PARAM["V3Param<br/>Parameterization"]
        end
        
        subgraph Opt["Transformation Pipeline"]
            TASK["V3Task<br/>Task Inlining"]
            GATE["V3Gate<br/>Gate Optimization"]
            CONST["V3Const<br/>Constant Folding"]
            ORDER["V3Order<br/>Logic Ordering"]
        end
        
        subgraph Backend["Code Generation"]
            EMITC["V3EmitC<br/>C++ Emission"]
            EMITMK["V3EmitMk/CMake<br/>Build Sys Gen"]
        end
    end
    
    subgraph Out["Generated Output"]
        CPP["C++ Model<br/>(Vtop.cpp/h)"]
        MK["Makefile/CMake"]
    end
    
    subgraph Runtime["Runtime System"]
        VLIB["verilated.cpp/h<br/>Core Runtime"]
        CTX["VerilatedContext"]
        VPI["VPI/DPI Support"]
    end
    
    VLOG --> PREPROC
    PREPROC --> LEX
    LEX --> PARSE
    PARSE --> AST
    
    AST --> LINK
    LINK --> WIDTH
    WIDTH --> PARAM
    PARAM --> TASK
    TASK --> GATE
    GATE --> CONST
    CONST --> ORDER
    ORDER --> EMITC
    
    EMITC --> CPP
    EMITC --> EMITMK
    EMITMK --> MK
    
    CPP -.links with.-> VLIB
    VLIB --> CTX
    VLIB --> VPI
```

Sources: [src/Verilator.cpp:1-50](), [src/V3PreProc.cpp:1-50](), [src/verilog.y:1-176](), [src/V3Ast.h:17-100](), [src/V3LinkDot.cpp:1-50](), [src/V3Width.cpp:1-60](), [src/V3Param.cpp:1-50]()

## Compiler Pipeline Architecture

The compiler pipeline sequentially transforms the AST through distinct functional stages, ranging from initial name resolution to final C++ emission.

### Natural Language to Code Entity Mapping (Pipeline)

| Subsystem | Key Code Entities | Primary Responsibility |
|-----------|-------------------|------------------------|
| **Frontend** | `V3PreProc`, `V3ParseImp`, `verilog.y` | Preprocessing macros and parsing tokens into AST nodes [src/V3ParseImp.h:1-50](), [src/verilog.y:1-176](). |
| **Semantic Analysis** | `V3LinkDot`, `V3Width`, `V3Param` | Resolving hierarchical references, calculating bit widths, and expanding parameters [src/V3LinkDot.cpp:16-29](), [src/V3Width.cpp:16-40](), [src/V3Param.cpp:16-51](). |
| **Transformations** | `V3Const`, `V3Task`, `V3Gate`, `V3Order` | Optimizing logic, inlining functions, and determining evaluation order [src/V3Const.cpp:16-21](), [src/V3Task.cpp:1-50](). |
| **Code Generation** | `V3EmitC`, `EmitCImp`, `V3EmitMk` | Walking the optimized AST to print C++ source and build scripts [src/V3EmitMk.cpp:1-50](). |

Sources: [src/Verilator.cpp:1-50](), [src/V3Width.cpp:93-127](), [src/V3LinkDot.cpp:127-168](), [src/V3Param.cpp:1-50]()

### Transformation Pipeline (Code Space Bridge)

The following diagram bridges abstract subsystem names to their concrete C++ implementation components across the compilation pipeline.

```mermaid
graph LR
    subgraph FrontendSpace["Frontend & Parsing"]
        P["V3ParseImp"] --> AST["AstNetlist"]
    end

    subgraph SemanticSpace["Semantic Analysis"]
        AST --> LD["V3LinkDot"]
        LD --> PR["V3Param"]
        PR --> WD["V3Width"]
    end

    subgraph OptimizationSpace["Transformation Pipeline"]
        WD --> CF["V3Const"]
        CF --> GO["V3Gate"]
        GO --> OR["V3Order"]
    end

    subgraph EmissionSpace["Code Generation"]
        OR --> EC["V3EmitC"]
        OR --> EM["V3EmitMk"]
    end
```

Sources: [src/Verilator.cpp:1-50](), [src/V3Width.cpp:16-40](), [src/V3LinkDot.cpp:16-29](), [src/V3Param.cpp:1-50](), [src/V3Const.cpp:16-21]()

## AST Data Structure

The Abstract Syntax Tree (AST) serves as the core intermediate representation. All nodes inherit from `AstNode` and support visitor pattern traversal.

```mermaid
classDiagram
    class AstNode {
        +VNType type()
        +FileLine* fileline()
        +AstNode* nextp()
        +AstNode* backp()
        +iterateChildren(VNVisitor)
    }
    class AstNetlist {
        +AstNodeModule* modulesp()
        +AstTypeTable* typeTablep()
    }
    class AstNodeModule {
        +AstNode* stmtsp()
    }
    class AstNodeExpr {
        +AstNodeDType* dtypep()
    }
    class AstNodeStmt {
    }
    class AstVar {
        +string name()
        +VVarType varType()
    }

    AstNode <|-- AstNetlist
    AstNode <|-- AstNodeModule
    AstNode <|-- AstNodeExpr
    AstNode <|-- AstNodeStmt
    AstNodeStmt <|-- AstVar
    AstNetlist "1" *-- "many" AstNodeModule : contains
```

Sources: [src/V3Ast.h:65-130](), [src/V3Ast.h:139-164](), [src/V3AstNodes.cpp:1-50]()

## Runtime System Architecture

The runtime system (`verilated.cpp/h`) supports generated models during execution, providing simulation context, scheduling, timing, and multi-threading primitives.

### Runtime Component Mapping (Code Space Bridge)

```mermaid
graph TD
    subgraph SimulationControl["Simulation Control"]
        VC["VerilatedContext"] --> VT["Simulation Time"]
        VC --> TP["VlThreadPool"]
    end

    subgraph ModelInterface["Model Interface"]
        VM["VerilatedModel"] --> GM["Generated Model Vtop"]
        GM --> VS["VerilatedSyms"]
        VS --> VSC["VerilatedScope"]
    end

    subgraph ExternalAPI["External Interfaces"]
        VPI["VerilatedVpi"]
        DPI["VerilatedDpi"]
    end

    GM --> VC
    VPI --> VSC
```

Sources: [include/verilated.cpp:119-130](), [include/verilated.h:1-50](), [src/V3Global.h:1-50]()

### Runtime Classes and Implementation

| Entity | Implementation File | Purpose |
|--------|---------------------|---------|
| `VerilatedContext` | `include/verilated.cpp` | Holds simulation state like time, RNG seeds, and verbosity [include/verilated.cpp:119-130](). |
| `VerilatedModel` | `include/verilated.h` | Base class for the top-level generated C++ class [src/V3Ast.h:20-30](). |
| `V3Number` | `src/V3Number.cpp` | Core arithmetic engine for 4-state logic (0, 1, X, Z) [src/V3Number.cpp:1-50](). |
| `FileLine` | `src/V3FileLine.cpp` | Tracks source locations (file, line, col) for error reporting [src/V3FileLine.cpp:1-50](). |

Sources: [src/V3Number.cpp:1-50](), [src/V3FileLine.cpp:1-50](), [include/verilated.cpp:1-50]()

## System Data Flow

1. **Preprocessing**: `V3PreProc` handles conditional compilation, macro expansion, and include file resolution [src/V3PreProc.cpp:1-50]().
2. **Parsing**: `verilog.y` (Bison) and `verilog.l` (Flex) construct the initial `AstNetlist` [src/verilog.y:1-50]().
3. **Linkage & Elaboration**: `V3LinkDot` resolves hierarchical names and `V3Param` expands parameters and clones parameterized modules [src/V3LinkDot.cpp:16-29](), [src/V3Param.cpp:16-51]().
4. **Width Inference**: `V3Width` performs two-pass width analysis (`PRELIM` and `FINAL`) to infer expression widths and insert conversion nodes [src/V3Width.cpp:16-40]().
5. **Optimization**: `V3Const` performs constant folding and `V3Gate` optimizes gate-level logic [src/V3Const.cpp:16-21]().
6. **Logic Ordering**: `V3Order` builds dependency graphs and topologically orders statements for evaluation [src/Verilator.cpp:1-50]().
7. **Code Generation**: `V3EmitC` translates the processed AST into modular C++ source files [src/V3EmitC.cpp:1-50]().
8. **Compilation & Execution**: Generated C++ files are compiled alongside `verilated.cpp` using generated build descriptions to produce a cycle-accurate simulator executable [bin/verilator:1-50](), [include/verilated.cpp:1-25]().

Sources: [src/Verilator.cpp:1-50](), [bin/verilator:1-50](), [src/V3Width.cpp:1-60](), [src/V3LinkDot.cpp:1-50]()

---

# Page: Compilation Pipeline

# Compilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [Changes](Changes)
- [Makefile.in](Makefile.in)
- [bin/verilator](bin/verilator)
- [configure.ac](configure.ac)
- [docs/guide/exe_verilator.rst](docs/guide/exe_verilator.rst)
- [docs/guide/install-cmake.rst](docs/guide/install-cmake.rst)
- [docs/guide/warnings.rst](docs/guide/warnings.rst)
- [include/verilated.mk.in](include/verilated.mk.in)
- [include/verilated_funcs.h](include/verilated_funcs.h)
- [include/verilated_types.h](include/verilated_types.h)
- [nodist/fuzzer/actual_fail](nodist/fuzzer/actual_fail)
- [nodist/fuzzer/generate_dictionary](nodist/fuzzer/generate_dictionary)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/Makefile.in](src/Makefile.in)
- [src/Makefile_obj.in](src/Makefile_obj.in)
- [src/V3Active.cpp](src/V3Active.cpp)
- [src/V3Ast.cpp](src/V3Ast.cpp)
- [src/V3Ast.h](src/V3Ast.h)
- [src/V3AstNodeDType.h](src/V3AstNodeDType.h)
- [src/V3AstNodeExpr.h](src/V3AstNodeExpr.h)
- [src/V3AstNodeOther.h](src/V3AstNodeOther.h)
- [src/V3AstNodes.cpp](src/V3AstNodes.cpp)
- [src/V3Case.cpp](src/V3Case.cpp)
- [src/V3Clock.cpp](src/V3Clock.cpp)
- [src/V3Const.cpp](src/V3Const.cpp)
- [src/V3Coverage.cpp](src/V3Coverage.cpp)
- [src/V3Delayed.cpp](src/V3Delayed.cpp)
- [src/V3Depth.cpp](src/V3Depth.cpp)
- [src/V3DepthBlock.cpp](src/V3DepthBlock.cpp)
- [src/V3Descope.cpp](src/V3Descope.cpp)
- [src/V3EmitCFunc.cpp](src/V3EmitCFunc.cpp)
- [src/V3EmitCFunc.h](src/V3EmitCFunc.h)
- [src/V3EmitMk.cpp](src/V3EmitMk.cpp)
- [src/V3Error.cpp](src/V3Error.cpp)
- [src/V3Error.h](src/V3Error.h)
- [src/V3Expand.cpp](src/V3Expand.cpp)
- [src/V3FileLine.cpp](src/V3FileLine.cpp)
- [src/V3FileLine.h](src/V3FileLine.h)
- [src/V3Gate.cpp](src/V3Gate.cpp)
- [src/V3Global.cpp](src/V3Global.cpp)
- [src/V3Global.h](src/V3Global.h)
- [src/V3Graph.cpp](src/V3Graph.cpp)
- [src/V3Graph.h](src/V3Graph.h)
- [src/V3GraphAcyc.cpp](src/V3GraphAcyc.cpp)
- [src/V3GraphAlg.cpp](src/V3GraphAlg.cpp)
- [src/V3Inline.cpp](src/V3Inline.cpp)
- [src/V3Inst.cpp](src/V3Inst.cpp)
- [src/V3LinkDot.cpp](src/V3LinkDot.cpp)
- [src/V3LinkParse.cpp](src/V3LinkParse.cpp)
- [src/V3Number.cpp](src/V3Number.cpp)
- [src/V3Number.h](src/V3Number.h)
- [src/V3Options.cpp](src/V3Options.cpp)
- [src/V3Options.h](src/V3Options.h)
- [src/V3Order.cpp](src/V3Order.cpp)
- [src/V3OrderGraph.h](src/V3OrderGraph.h)
- [src/V3Param.cpp](src/V3Param.cpp)
- [src/V3ParseImp.cpp](src/V3ParseImp.cpp)
- [src/V3ParseImp.h](src/V3ParseImp.h)
- [src/V3Premit.cpp](src/V3Premit.cpp)
- [src/V3Scope.cpp](src/V3Scope.cpp)
- [src/V3Simulate.h](src/V3Simulate.h)
- [src/V3Slice.cpp](src/V3Slice.cpp)
- [src/V3Subst.cpp](src/V3Subst.cpp)
- [src/V3SymTable.h](src/V3SymTable.h)
- [src/V3Table.cpp](src/V3Table.cpp)
- [src/V3Task.cpp](src/V3Task.cpp)
- [src/V3Trace.cpp](src/V3Trace.cpp)
- [src/V3TraceDecl.cpp](src/V3TraceDecl.cpp)
- [src/V3Tristate.cpp](src/V3Tristate.cpp)
- [src/V3Unknown.cpp](src/V3Unknown.cpp)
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

</details>



## Purpose and Scope

This page documents Verilator's compilation pipeline: the sequential transformation stages that convert Verilog/SystemVerilog source code into optimized C++ simulation models [src/Verilator.cpp:1-935](). The pipeline begins with raw source text processed by frontend drivers and ends with generated C++ files ready for compilation into an executable simulator [bin/verilator:1-150]().

For information about the AST node structure used throughout this pipeline, see [AST Structure](#2.3). For details on the runtime system that executes the generated code, see [Runtime System](#7). For the build integration after code generation, see [Build System Integration](#8.1).

Sources: [src/Verilator.cpp:1-935](), [bin/verilator:1-150]()

## Pipeline Overview

Verilator's compilation consists of these major stages, executed sequentially:

| Stage | Primary Components | Output |
|-------|-------------------|--------|
| Preprocessing | `V3PreProc`, `V3PreLex` [src/V3PreProc.cpp:1-50]() | Expanded source with macros resolved |
| Parsing | `verilog.l`, `verilog.y` [src/verilog.l:93-112](), [src/verilog.y:20-30]() | Abstract Syntax Tree (AST) |
| Linking | `V3LinkParse`, `V3LinkCells`, `V3LinkDot` [src/V3LinkDot.cpp:3-15]() | Connected module hierarchy with resolved references |
| Semantic Analysis | `V3Width`, `V3Param` [src/V3Width.cpp:16-61](), [src/V3Param.cpp:16-46]() | Type-checked, parameterized AST |
| Transformation | 30+ passes (e.g., `V3Const`, `V3Gate`, `V3Order`) [src/V3Const.cpp:1-50]() | Elaborated, optimized AST |
| Code Generation | `V3EmitC*`, `V3EmitMk` [src/V3EmitCFunc.h:1-50](), [src/V3EmitMk.cpp:1-50]() | C++ source files and build scripts |

Sources: [src/Verilator.cpp:1-935](), [bin/verilator:1-150]()

## Pipeline Execution Flow

Diagram: Compilation Pipeline Flow and Code Entities

```mermaid
graph TB
    Input["Verilog/SystemVerilog<br/>Source Files"]
    
    subgraph "Frontend"
        PreProc["V3PreProc::preproc()<br/>Macro expansion, includes"]
        Lex["V3ParseImp::lexFileline()<br/>verilog.l<br/>Token stream"]
        Parse["V3ParseGrammar::parse()<br/>verilog.y<br/>Build AST"]
    end
    
    subgraph "Linking (3-pass)"
        LinkParse["V3LinkParse::linkParse()<br/>Initial attributes"]
        LinkCells["V3LinkCells::linkCells()<br/>Build module hierarchy"]
        LinkDot1["V3LinkDot::linkDotPrimary()<br/>PRIMARY pass<br/>Symbol tables, vars"]
    end
    
    subgraph "Parameterization"
        Param["V3Param::param()<br/>Parameter expansion<br/>Module cloning"]
        LinkDot2["V3LinkDot::linkDotParamed()<br/>PARAMED pass<br/>Resolve parameterized refs"]
    end
    
    subgraph "Type Analysis"
        Width["V3Width::width()<br/>PRELIM + FINAL<br/>Type inference, widths"]
        LinkDot3["V3LinkDot::linkDotScoped()<br/>SCOPED pass<br/>VarScope creation"]
    end
    
    subgraph "Elaboration"
        Task["V3Task::taskAll()<br/>Inline functions/tasks"]
        Scope["V3Scope::scopeAll()<br/>Scope hierarchy"]
        Inline["V3Inst::instAll()<br/>Module inlining"]
    end
    
    subgraph "Transformation & Optimization"
        Tristate["V3Tristate::tristateAll()<br/>Convert tristates"]
        Delayed["V3Delayed::delayedAll()<br/>Transform NBAs"]
        Active["V3Active::activeAll()<br/>Split comb/sequential"]
        Order["V3Order::orderAll()<br/>Dependency ordering"]
        Gate["V3Gate::gateAll()<br/>Wire elimination"]
        DFG["V3DfgOptimizer::optimize()<br/>Dataflow optimization"]
        Const["V3Const::constifyAll()<br/>Constant folding"]
        Sched["V3Sched::schedAll()<br/>Create eval regions"]
    end
    
    subgraph "Code Generation"
        EmitC["V3EmitC::emitc()<br/>Generate C++ model"]
        EmitMk["V3EmitMk::emitmk()<br/>Generate makefiles"]
    end
    
    Output["Generated C++ Files<br/>Vtop.cpp, Vtop.h, etc."]
    
    Input --> PreProc
    PreProc --> Lex
    Lex --> Parse
    Parse --> LinkParse
    LinkParse --> LinkCells
    LinkCells --> LinkDot1
    LinkDot1 --> Param
    Param --> LinkDot2
    LinkDot2 --> Width
    Width --> LinkDot3
    LinkDot3 --> Task
    Task --> Scope
    Scope --> Inline
    Inline --> Tristate
    Tristate --> Delayed
    Delayed --> Active
    Active --> Order
    Order --> Gate
    Gate --> DFG
    DFG --> Const
    Const --> Sched
    Sched --> EmitC
    EmitC --> EmitMk
    EmitMk --> Output
```

Sources: [src/Verilator.cpp:50-700](), [src/V3Ast.h:1-100]()

## Main Compilation Stages

### Frontend Processing

The frontend converts textual Verilog into an AST:

**Preprocessing** (`V3PreProc`):
- Handles `` `define``, `` `ifdef``, `` `include`` directives.
- Expands macros and processes compiler directives [src/V3PreProc.cpp:1-50]().
- Tracks file/line information for error messages using `FileLine` [src/V3Ast.h:25-30]().

**Lexical Analysis** (`verilog.l`):
- Flex-based tokenizer supporting SystemVerilog standards [src/verilog.l:93-112]().
- Recognizes keywords, identifiers, operators, and literals [src/verilog.l:113-185]().
- Uses `FL_FWD` to track source location for every token [src/verilog.l:39-49]().

**Syntax Analysis** (`verilog.y`):
- Bison-based parser with LALR grammar [src/verilog.y:20-30]().
- Constructs AST nodes such as `AstModule`, `AstVar`, and `AstAlways` [src/verilog.y:103-137]().
- Handles operator precedence and implements error recovery via `yyerror` [src/verilog.y:171-172]().

Sources: [src/verilog.l:1-100](), [src/verilog.y:1-100](), [src/V3PreProc.cpp:1-50]()

### Linking Passes

Verilator uses a multi-pass linking system in `V3LinkDot` to resolve references:

Diagram: Linking and Symbol Resolution Passes

```mermaid
graph LR
    Primary["V3LinkDot PRIMARY<br/>linkDotPrimary()"]
    Paramed["V3LinkDot PARAMED<br/>linkDotParamed()"]
    Scoped["V3LinkDot SCOPED<br/>linkDotScoped()"]
    
    Primary --> |"After building<br/>symbol tables"| ParamPass["V3Param::param()<br/>Module cloning"]
    ParamPass --> Paramed
    Paramed --> |"After parameter<br/>resolution"| WidthPass["V3Width::width()<br/>Type inference"]
    WidthPass --> Scoped
    
    Primary -.-> |"Creates"| SymTables["VSymEnt<br/>Symbol tables"]
    Paramed -.-> |"Resolves"| ParamRefs["Parameterized<br/>module references"]
    Scoped -.-> |"Creates"| VarScopes["AstVarScope<br/>Scoped variables"]
```

**PRIMARY Pass** (`linkDotPrimary()`):
- Builds symbol tables for each module using `VSymEnt` [src/V3LinkDot.cpp:147-164]().
- Inserts variables, functions, and tasks into the symbol table [src/V3LinkDot.cpp:20-29]().
- Resolves basic module structure and module/signal name references [src/V3LinkDot.cpp:3-15]().

**PARAMED Pass** (`linkDotParamed()`):
- Runs after `V3Param` has expanded modules [src/V3LinkDot.cpp:24-25]().
- Resolves references to parameterized modules and specialized clones.

**SCOPED Pass** (`linkDotScoped()`):
- Creates `AstVarScope` nodes to represent variables in specific scope instances [src/V3LinkDot.cpp:22-23]().
- Final reference resolution across the flattened hierarchy.

Sources: [src/V3LinkDot.cpp:1-170](), [src/V3LinkDot.cpp:147-164]()

### Width and Type Analysis

`V3Width` performs width and type inference using the `WidthVP` visitor [src/V3Width.cpp:121-174]():

**PRELIM Pass** (`Stage::PRELIM`):
- Bottom-up traversal to determine expression widths [src/V3Width.cpp:17-24]().
- Determines if sub-expressions are self-determined or context-determined.
- Handles unsized constants and minimum required widths [src/V3Width.cpp:20-21]().

**FINAL Pass** (`Stage::FINAL`):
- Context-determined sizing where parent width is passed down [src/V3Width.cpp:36-39]().
- Inserts width conversion nodes such as `AstExtend` and `AstSel` [src/V3Width.cpp:32-35]().
- Validates type compatibility and signs [src/V3Width.cpp:41-50]().

Sources: [src/V3Width.cpp:16-61](), [src/V3Width.cpp:93-110]()

### Parameterization

`V3Param` handles SystemVerilog parameter expansion:

1. **Evaluation**: Evaluates parameter expressions using `V3Const` and `V3Simulate` [src/V3Param.cpp:52-64]().
2. **Cloning**: Clones modules for each unique parameter set using `AstNodeModule::cloneRelink` [src/V3Param.cpp:25-33]().
3. **Substitution**: Replaces parameter variables with evaluated `AstConst` values [src/V3Param.cpp:111-115]().
4. **Hierarchical Blocks**: Manages hierarchical blocks that require separate compilation via `V3HierarchicalBlockOption` [src/V3Param.cpp:78-100]().

Sources: [src/V3Param.cpp:16-46](), [src/V3Param.cpp:101-139]()

## Transformation Pipeline

After semantic analysis, the AST undergoes extensive transformation and optimization.

### Function and Task Elaboration

**V3Task** (`taskAll()`):
- Inlines function and task calls to simplify the logic graph [src/V3Task.cpp:1-50]().
- Handles DPI function imports and call graph analysis.
- Computes purity for optimizations via `getPurityRecurse()` [src/V3AstNodes.cpp:71-102]().

Sources: [src/V3Task.cpp:1-50](), [src/V3AstNodes.cpp:71-102]()

### Module Elaboration

**V3Scope** (`scopeAll()`):
- Flattens the module hierarchy into a scoped representation [src/V3Scope.cpp:1-100]().
- Maps variables to their specific scope instances (`AstVarScope`).

**V3Inst/V3Inline** (`instAll()`):
- Inlines small module instances into their parents [src/V3Inst.cpp:1-100]().
- Replaces cell boundaries with direct signal connections.

Sources: [src/V3Scope.cpp:1-100](), [src/V3Inst.cpp:1-100]()

### Signal Transformations

**V3Tristate** (`tristateAll()`):
- Converts tristate (`tri`, `inout`) logic into explicit enable/data signal pairs [src/V3Tristate.cpp:1-100]().

**V3Delayed** (`delayedAll()`):
- Transforms non-blocking assignments (`<=`) into two-phase updates [src/V3Delayed.cpp:1-100]().
- Creates shadow variables to hold the "next" state until the NBA commit point.

Sources: [src/V3Tristate.cpp:1-50](), [src/V3Delayed.cpp:1-50]()

## Code Generation

The final stage generates C++ code from the optimized AST.

Diagram: C++ Code Emission Architecture and Code Entities

```mermaid
graph TB
    AST["Optimized AST<br/>AstNetlist root"]
    
    subgraph "EmitC Components"
        EmitCModel["V3EmitCModel<br/>Top-level class structure"]
        EmitCHeaders["V3EmitCHeaders<br/>Header declarations"]
        EmitCImp["V3EmitCImp<br/>Implementation files"]
        EmitCFunc["V3EmitCFunc<br/>Function bodies"]
    end
    
    subgraph "Generated Files"
        TopH["Vtop.h<br/>Model header"]
        TopCpp["Vtop.cpp<br/>Main implementation"]
        SymsCpp["Vtop__Syms.cpp<br/>Symbol table"]
    end
    
    subgraph "Build Files"
        EmitMk["V3EmitMk"]
        Makefile["Vtop.mk"]
    end
    
    AST --> EmitCModel
    EmitCModel --> EmitCHeaders
    EmitCHeaders --> TopH
    EmitCModel --> EmitCImp
    EmitCImp --> TopCpp
    EmitCImp --> EmitCFunc
    
    AST --> EmitMk
    EmitMk --> Makefile
```

**V3EmitC** generates:
- The model class structure and `_eval()` functions [src/V3EmitCFunc.h:1-50]().
- C++ implementations for Verilog logic using `V3EmitCBase` [src/V3AstNodes.cpp:19-20]().
- JSON representations of the AST if requested via `dumpJson` [src/V3AstNodes.cpp:38-61]().

**V3EmitMk** generates:
- GNU Make files and CMake configurations for the final C++ compilation [src/V3EmitMk.cpp:1-100]().

Sources: [src/V3EmitCFunc.h:1-50](), [src/V3EmitMk.cpp:1-50](), [src/V3AstNodes.cpp:38-61]()

## Pipeline Control Flow

The main compilation entry point in `Verilator.cpp` orchestrates the pipeline:

1. **Options Parsing**: `V3Options` parses command line arguments [src/V3Options.cpp:1-100]().
2. **Global Init**: `V3Global` boot initializes the environment [src/V3Global.h:1-50]().
3. **Frontend**: Calls `V3PreProc` and `V3Parse` to build the initial AST [src/Verilator.cpp:200-400]().
4. **Link & Width**: Sequentially executes `V3LinkDot`, `V3Param`, and `V3Width` [src/Verilator.cpp:400-600]().
5. **Optimization**: Runs transformation passes (e.g., `V3Const`, `V3Gate`, `V3Order`) [src/V3Const.cpp:1-50]().
6. **Emission**: Final code generation via `V3EmitC` and `V3EmitMk` [src/Verilator.cpp:600-800]().

Sources: [src/Verilator.cpp:200-800](), [src/V3Options.cpp:1-100](), [src/V3Const.cpp:1-50]()

## Key Data Structures

### AstNode
The base class for all nodes in the tree. It uses `VN_IS`, `VN_CAST`, and `VN_AS` for type-safe downcasting [src/V3Ast.h:65-80]().

### VNUser
Pass-specific data storage. `VNUser1InUse` through `VNUser4InUse` manage access to the `user1()` to `user4()` fields on `AstNode` to prevent conflicting usage by different visitors [src/V3Ast.h:139-192]().

### V3Number
Represents Verilog numeric literals, supporting 4-state logic and arbitrary widths [src/V3Number.h:1-50]().

Sources: [src/V3Ast.h:65-192](), [src/V3Number.h:1-50]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)
- [ci/ci-install.bash](ci/ci-install.bash)
- [ci/ci-win-test.ps1](ci/ci-win-test.ps1)
- [docs/CONTRIBUTORS](docs/CONTRIBUTORS)
- [docs/guide/connecting.rst](docs/guide/connecting.rst)
- [docs/guide/contributors.rst](docs/guide/contributors.rst)
- [docs/guide/deprecations.rst](docs/guide/deprecations.rst)
- [docs/guide/example_binary.rst](docs/guide/example_binary.rst)
- [docs/guide/example_cc.rst](docs/guide/example_cc.rst)
- [docs/guide/example_dist.rst](docs/guide/example_dist.rst)
- [docs/guide/example_sc.rst](docs/guide/example_sc.rst)
- [docs/guide/exe_sim.rst](docs/guide/exe_sim.rst)
- [docs/guide/extensions.rst](docs/guide/extensions.rst)
- [docs/guide/faq.rst](docs/guide/faq.rst)
- [docs/guide/install.rst](docs/guide/install.rst)
- [docs/guide/languages.rst](docs/guide/languages.rst)
- [docs/guide/overview.rst](docs/guide/overview.rst)
- [docs/guide/simulating.rst](docs/guide/simulating.rst)
- [docs/guide/verilating.rst](docs/guide/verilating.rst)
- [docs/spelling.txt](docs/spelling.txt)
- [examples/cmake_hello_c/CMakeLists.txt](examples/cmake_hello_c/CMakeLists.txt)
- [examples/cmake_hello_c/Makefile](examples/cmake_hello_c/Makefile)
- [examples/cmake_hello_sc/CMakeLists.txt](examples/cmake_hello_sc/CMakeLists.txt)
- [examples/cmake_hello_sc/Makefile](examples/cmake_hello_sc/Makefile)
- [examples/cmake_protect_lib/CMakeLists.txt](examples/cmake_protect_lib/CMakeLists.txt)
- [examples/cmake_protect_lib/Makefile](examples/cmake_protect_lib/Makefile)
- [examples/cmake_tracing_c/CMakeLists.txt](examples/cmake_tracing_c/CMakeLists.txt)
- [examples/cmake_tracing_c/Makefile](examples/cmake_tracing_c/Makefile)
- [examples/cmake_tracing_sc/CMakeLists.txt](examples/cmake_tracing_sc/CMakeLists.txt)
- [examples/cmake_tracing_sc/Makefile](examples/cmake_tracing_sc/Makefile)
- [examples/make_hello_binary/.gitignore](examples/make_hello_binary/.gitignore)
- [examples/make_hello_binary/Makefile](examples/make_hello_binary/Makefile)
- [examples/make_hello_c/Makefile](examples/make_hello_c/Makefile)
- [examples/make_hello_c/sim_main.cpp](examples/make_hello_c/sim_main.cpp)
- [examples/make_hello_sc/Makefile](examples/make_hello_sc/Makefile)
- [examples/make_hello_sc/sc_main.cpp](examples/make_hello_sc/sc_main.cpp)
- [examples/make_protect_lib/Makefile](examples/make_protect_lib/Makefile)
- [examples/make_protect_lib/sim_main.cpp](examples/make_protect_lib/sim_main.cpp)
- [examples/make_tracing_c/Makefile](examples/make_tracing_c/Makefile)
- [examples/make_tracing_c/Makefile_obj](examples/make_tracing_c/Makefile_obj)
- [examples/make_tracing_c/sim_main.cpp](examples/make_tracing_c/sim_main.cpp)
- [examples/make_tracing_sc/Makefile](examples/make_tracing_sc/Makefile)
- [examples/make_tracing_sc/Makefile_obj](examples/make_tracing_sc/Makefile_obj)
- [examples/make_tracing_sc/sc_main.cpp](examples/make_tracing_sc/sc_main.cpp)
- [test_regress/CMakeLists.txt](test_regress/CMakeLists.txt)
- [test_regress/t/t_hier_block_cmake/CMakeLists.txt](test_regress/t/t_hier_block_cmake/CMakeLists.txt)
- [test_regress/t/t_hier_block_cmake_symlink.py](test_regress/t/t_hier_block_cmake_symlink.py)
- [test_regress/t/t_timescale_parse.cpp](test_regress/t/t_timescale_parse.cpp)
- [test_regress/t/t_wrapper_reuse_context_bad.cpp](test_regress/t/t_wrapper_reuse_context_bad.cpp)
- [test_regress/t/t_wrapper_reuse_context_bad.out](test_regress/t/t_wrapper_reuse_context_bad.out)
- [test_regress/t/t_wrapper_reuse_context_bad.v](test_regress/t/t_wrapper_reuse_context_bad.v)
- [verilator-config.cmake.in](verilator-config.cmake.in)

</details>



This page guides users through basic usage of Verilator: command-line options, simulation runtime arguments, integrating with build systems (Make and CMake), running first simulations, and exploring example projects under `examples/`. For information about the overall system architecture, see page 1.1. For details about the internal compilation pipeline, see page 1.2.

Sources: [docs/guide/connecting.rst:11-22](), [examples/make_tracing_c/Makefile:1-12]()

## Installation Methods

Verilator can be installed through package managers, pre-built binaries, or compiled directly from source using standard build workflows [docs/guide/install.rst:15-86]().

### Prerequisites

Building Verilator from source requires standard compilation and scripting tools:

| Tool | Purpose | Version Check |
|------|---------|---------------|
| C++ compiler | Build Verilator and models | `g++ --version` or `clang++ --version` |
| Perl | Wrapper script execution | `perl --version` |
| Python 3 | Test framework | `python3 --version` |
| Make | Build system | `make --version` |
| Flex | Lexer generation | `flex --version` |
| Bison | Parser generation | `bison --version` |

Sources: [README.rst:14-15](), [docs/guide/install.rst:53-86]()

### Source Installation & Code Entity Mapping

The diagram below bridges natural language concepts of the installation process to concrete file and executable entities in the codebase.

Title: "Installation and Build Artifact Mapping"

```mermaid
graph TD
    SourceRepo["SourceRepository"] -->|autoconf/configure| MakeProcess["MakeBuildSystem"]
    MakeProcess -->|compiles| VerilatorBin["verilator_bin"]
    MakeProcess -->|installs| PerlWrapper["bin/verilator"]
    MakeProcess -->|installs| Headers["include/verilated*.h"]
    MakeProcess -->|installs| ShareFiles["share/verilator/"]

    subgraph CodeEntitySpace ["Code Entity Space"]
        VerilatorBin
        PerlWrapper
        Headers
        ShareFiles
    end
```

Sources: [README.rst:105-106](), [docs/guide/install.rst:53-86]()

## Quick Start: First Simulation

To run a simulation, write a Verilog module, create a C++ testbench (`sim_main.cpp`) instantiating `VerilatedContext` and the generated model class, and execute the compilation flow [examples/make_tracing_c/sim_main.cpp:20-60](), [docs/guide/verilating.rst:31-64]().

### Model Instantiation and Evaluation Workflow

Title: "Simulation Execution Flow and Code Mapping"

```mermaid
graph TD
    Main["main()"] -->|instantiates| Context["VerilatedContext"]
    Main -->|instantiates| Model["Vtop"]
    Context -->|manages| Time["SimulationTimeAndArguments"]
    Model -->|exposes| Ports["TopLevelIOPorts"]
    Model -->|invokes| Eval["top->eval()"]
    Eval -->|executes| Logic["GeneratedEvaluationLogic"]

    subgraph CodeEntitySpace ["Code Entity Space"]
        Context
        Model
        Ports
        Eval
    end
```

In the C++ testbench, users instantiate a `VerilatedContext` to manage simulation time, command-line arguments, and threading parameters before constructing the generated model class (`Vtop`) [examples/make_tracing_c/sim_main.cpp:26-60](), [docs/guide/connecting.rst:11-30]().

Sources: [examples/make_tracing_c/sim_main.cpp:20-113](), [docs/guide/connecting.rst:11-30]()

## Basic Command-Line Usage and Options

The `verilator` command invokes the Perl wrapper script `bin/verilator`, which parses environment options, sets up `VERILATOR_ROOT`, and launches the core C++ compiler executable `verilator_bin` [verilator-config.cmake.in:27-41]().

### Common Command-Line Flags

| Option | Purpose |
|--------|---------|
| `--cc` | Generate C++ model code [docs/guide/verilating.rst:15-18]() |
| `--sc` | Generate SystemC model code [docs/guide/verilating.rst:15-18]() |
| `--binary` | Build standalone executable (implies `--exe`, `--build`, `--main`) [docs/guide/verilating.rst:11-14]() |
| `--build` | Invoke build tool automatically after Verilation [docs/guide/verilating.rst:58-64]() |
| `--trace` | Enable VCD waveform tracing [README.rst:143-144]() |
| `--trace-fst` | Enable FST waveform tracing [README.rst:143-144]() |
| `-Wall` | Enable standard lint warning checks [docs/guide/verilating.rst:19-21]() |

Sources: [docs/guide/verilating.rst:9-30](), [README.rst:63-77]()

## Simulation Runtime Arguments

When a generated executable calls `VerilatedContext::commandArgs(argc, argv)`, it accepts various runtime arguments prefixed with `+verilator` [docs/guide/simulating.rst:21-25]().

### Selected Runtime Arguments

- `+verilator+debug`: Enable simulation runtime debugging (requires compiling with `--runtime-debug` or `-DVL_DEBUG=1`) [docs/guide/simulating.rst:72-85]().
- `+verilator+seed+<value>`: Set the random seed for `$random` and unique initialization [docs/guide/simulating.rst:72-85]().
- `+verilator+coverage+file+<filename>`: Set the filename for writing coverage data (defaults to `coverage.dat`) [docs/guide/simulating.rst:72-85]().
- `+verilator+vpi+<library>`: Load a VPI shared library at runtime [docs/guide/simulating.rst:72-85]().

Sources: [docs/guide/simulating.rst:21-159]()

## Connecting Verilated Models

Verilator supports two primary output modes: C++ mode (`--cc`) and SystemC mode (`--sc`) [docs/guide/connecting.rst:108-148]().

### C++ vs SystemC Interfacing

- **C++ Mode (`--cc`)**: Produces a standard C++ class representing the model. The user writes a custom `main()` loop, handles clock toggling, and invokes `top->eval()` and `top->final()` [docs/guide/connecting.rst:111-130]().
- **SystemC Mode (`--sc`)**: Produces an `SC_MODULE` that integrates directly into SystemC netlists using standard `sc_signal` and port binding mechanisms [docs/guide/connecting.rst:132-148]().

Sources: [docs/guide/connecting.rst:108-148]()

## Example Projects under `examples/`

The `examples/` directory contains complete, working reference projects demonstrating different build configurations, tracing features, and language bindings [docs/guide/connecting.rst:19-22]().

### Example Categories

- `examples/make_tracing_c`: Demonstrates C++ simulation with VCD tracing (`--trace-vcd`), coverage analysis (`--coverage`), and a manual GNU Make workflow [examples/make_tracing_c/Makefile:1-12]().
- `examples/cmake_tracing_sc`: Demonstrates SystemC simulation integrated with CMake via `find_package(verilator)` and the `verilate()` macro [examples/cmake_tracing_sc/CMakeLists.txt:1-15]().
- `examples/make_protect_lib`: Illustrates hierarchical protected library generation (`--protect-lib`) [examples/make_protect_lib/sim_main.cpp:1-20]().

Sources: [examples/make_tracing_c/Makefile:1-12](), [examples/cmake_tracing_sc/CMakeLists.txt:1-15](), [examples/make_protect_lib/sim_main.cpp:1-20]()

## Environment and Configuration

Verilator behavior can be customized using environment variables during both compilation and execution.

| Environment Variable | Purpose |
|----------------------|---------|
| `VERILATOR_ROOT` | Specifies the installation root directory for finding binaries and support headers [verilator-config.cmake.in:27-39]() |

Sources: [verilator-config.cmake.in:25-39]()

---

# Page: Frontend

# Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Changes](Changes)
- [include/verilated_funcs.h](include/verilated_funcs.h)
- [include/verilated_types.h](include/verilated_types.h)
- [src/V3Ast.cpp](src/V3Ast.cpp)
- [src/V3Ast.h](src/V3Ast.h)
- [src/V3AstNodeDType.h](src/V3AstNodeDType.h)
- [src/V3AstNodeExpr.h](src/V3AstNodeExpr.h)
- [src/V3AstNodeOther.h](src/V3AstNodeOther.h)
- [src/V3AstNodes.cpp](src/V3AstNodes.cpp)
- [src/V3Const.cpp](src/V3Const.cpp)
- [src/V3EmitCFunc.cpp](src/V3EmitCFunc.cpp)
- [src/V3EmitCFunc.h](src/V3EmitCFunc.h)
- [src/V3File.cpp](src/V3File.cpp)
- [src/V3File.h](src/V3File.h)
- [src/V3LinkDot.cpp](src/V3LinkDot.cpp)
- [src/V3LinkParse.cpp](src/V3LinkParse.cpp)
- [src/V3Number.cpp](src/V3Number.cpp)
- [src/V3Number.h](src/V3Number.h)
- [src/V3Param.cpp](src/V3Param.cpp)
- [src/V3ParseImp.cpp](src/V3ParseImp.cpp)
- [src/V3ParseImp.h](src/V3ParseImp.h)
- [src/V3PreLex.h](src/V3PreLex.h)
- [src/V3PreLex.l](src/V3PreLex.l)
- [src/V3PreProc.cpp](src/V3PreProc.cpp)
- [src/V3PreProc.h](src/V3PreProc.h)
- [src/V3String.cpp](src/V3String.cpp)
- [src/V3String.h](src/V3String.h)
- [src/V3SymTable.h](src/V3SymTable.h)
- [src/V3Task.cpp](src/V3Task.cpp)
- [src/V3Width.cpp](src/V3Width.cpp)
- [src/flexfix](src/flexfix)
- [src/verilog.l](src/verilog.l)
- [src/verilog.y](src/verilog.y)
- [test_regress/t/t_pipe_filter.out](test_regress/t/t_pipe_filter.out)
- [test_regress/t/t_preproc.out](test_regress/t/t_preproc.out)
- [test_regress/t/t_preproc.v](test_regress/t/t_preproc.v)
- [test_regress/t/t_preproc_comments.out](test_regress/t/t_preproc_comments.out)
- [test_regress/t/t_preproc_def09.out](test_regress/t/t_preproc_def09.out)
- [test_regress/t/t_preproc_defines.out](test_regress/t/t_preproc_defines.out)

</details>



The Frontend processes raw Verilog and SystemVerilog source files and constructs an Abstract Syntax Tree (AST) representation used by the rest of the compiler. It consists of preprocessing, lexical analysis, parsing, and initial AST building stages.

For child pages covering specific subsystems in detail, see:
- [Preprocessor System](#2.1) — Covers `V3PreProc`, `V3PreLex`, and macro/file handling.
- [Parser and Lexer](#2.2) — Covers `verilog.l`, `verilog.y`, and `V3ParseGrammar`.
- [AST Structure](#2.3) — Covers `AstNode`, visitor patterns, and `astgen`.
- [Number Representation](#2.4) — Covers `V3Number` and 4-state logic.
- [Error Handling System](#2.5) — Covers `V3Error` and `FileLine`.

## Overview

The Frontend transforms textual source code into `AstNode` structures through sequential compilation phases [src/V3Parse.h:1-50]():

1.  **Preprocessing**: `V3PreProc` expands macros, processes `include` directives, and handles conditional compilation. For details, see [Preprocessor System](#2.1).
2.  **Lexical Analysis**: Flex-generated code from `src/verilog.l` tokenizes the preprocessed text [src/verilog.l:34-36](). For details, see [Parser and Lexer](#2.2).
3.  **Parsing**: Bison-generated code from `src/verilog.y` parses tokens into AST nodes via `V3ParseGrammar`. For details, see [Parser and Lexer](#2.2).

The final output of the Frontend is an `AstNetlist` root node containing `AstNodeModule` instances representing the design hierarchy [src/V3Ast.h:1-50]().

### Frontend Data Flow

Title: "Frontend System Data Flow and Code Entities"
```mermaid
graph TB
    SRC["Source Files (.v/.sv)"]
    VLTFILE["Control Files (.vlt)"]
    
    subgraph "V3Parse System"
        PREPROC["V3PreProc::preprocess()"]
        PRELEX["V3PreLex::lex()"]
        
        FLEXLEX["yylex() (src/verilog.l)"]
        BISONPARSE["yyparse() (src/verilog.y)"]
        
        PARSEIMP["V3ParseImp (src/V3ParseImp.h)"]
        GRAMMAR["V3ParseGrammar (src/V3ParseGrammar.h)"]
    end
    
    subgraph "AST Entities"
        ASTNET["AstNetlist (src/V3Ast.h)"]
        ASTMOD["AstNodeModule (src/V3Ast.h)"]
    end
    
    SRC --> PREPROC
    VLTFILE --> PREPROC
    PREPROC --> PRELEX
    PRELEX --> FLEXLEX
    FLEXLEX --> BISONPARSE
    BISONPARSE --> PARSEIMP
    PARSEIMP --> GRAMMAR
    GRAMMAR --> ASTNET
    ASTNET --> ASTMOD
```

Sources: [src/V3Parse.h:1-50](), [src/V3ParseImp.h:1-100](), [src/verilog.l:34-36]()

## Preprocessing

The preprocessing stage manages source text transformation prior to tokenization. It evaluates preprocessor directives such as `` `define ``, `` `ifdef ``, `` `include ``, and handles file inclusion and dependency tracking. 

For detailed information on `V3PreProc`, `V3PreLex`, and `V3PreShell`, see [Preprocessor System](#2.1).

Sources: [src/V3PreProc.cpp:1-500](), [src/V3PreLex.l:1-100]()

## Lexical Analysis

Lexical analysis uses a Flex specification (`src/verilog.l`) to break the preprocessed stream into tokens recognized by the parser [src/verilog.l:1-100]() [src/verilog.l:34-36](). The lexer interacts with `V3ParseImp` to manage file locations and token values.

For detailed documentation on token recognition and lexer states, see [Parser and Lexer](#2.2).

Sources: [src/verilog.l:1-1000](), [src/V3ParseImp.h:50-150]()

## Parsing and AST Construction

The Bison parser (`src/verilog.y`) defines the SystemVerilog grammar and constructs the AST [src/verilog.y:1-100]() [src/verilog.y:164-170](). Grammar rule actions invoke helper methods on `V3ParseGrammar` to instantiate nodes like `AstVar`, `AstAssign`, and `AstAlways`.

For detailed coverage of grammar rules and AST builders, see [Parser and Lexer](#2.2).

Sources: [src/verilog.y:1-7000](), [src/V3ParseGrammar.h:1-200]()

## AST Structure

`AstNode` serves as the abstract base class for all nodes in the Verilator AST [src/V3Ast.h:125-138](). Nodes are organized into categories including expressions (`AstNodeExpr`), statements (`AstNodeStmt`), and data types (`AstNodeDType`). Code generation for node classes is automated via `astgen` [src/V3AstNodes.cpp:28-30]().

### AST Node Hierarchy Classification

Title: "AstNode Class Hierarchy and Code Entities"
```mermaid
graph TB
    ASTNODE["AstNode (src/V3Ast.h)"]
    
    EXPR["AstNodeExpr (src/V3AstNodeExpr.h)"]
    STMT["AstNodeStmt (src/V3Ast.h)"]
    DTYPE["AstNodeDType (src/V3Ast.h)"]
    MODULE["AstNodeModule (src/V3Ast.h)"]
    
    ADD["AstAdd (src/V3Ast.h)"]
    CONST["AstConst (src/V3Ast.h)"]
    VARREF["AstVarRef (src/V3Ast.h)"]
    
    ASSIGN["AstAssign (src/V3Ast.h)"]
    IF["AstIf (src/V3Ast.h)"]
    ALWAYS["AstAlways (src/V3Ast.h)"]
    
    ASTNODE --> EXPR
    ASTNODE --> STMT
    ASTNODE --> DTYPE
    ASTNODE --> MODULE
    
    EXPR --> ADD
    EXPR --> CONST
    EXPR --> VARREF
    
    STMT --> ASSIGN
    STMT --> IF
    STMT --> ALWAYS
```

For detailed documentation on node relationships, visitors, user fields, and broken-link checks, see [AST Structure](#2.3).

Sources: [src/V3Ast.h:1-150](), [src/V3AstNodeExpr.h:1-100](), [src/V3AstNodes.cpp:1-50]()

## Number Representation

Numeric literals and constants are handled by `V3Number`, which supports 4-state logic (0, 1, X, Z), arbitrary bit widths, strings, and real numbers [src/V3Number.h:1-50](). It interacts closely with constant folding passes (`V3Const`) [src/V3Const.cpp:1-50]().

For detailed mechanics of width storage and arithmetic operations, see [Number Representation](#2.4).

Sources: [src/V3Number.h:1-100](), [src/V3Const.cpp:1-60]()

## Error Handling System

The error handling infrastructure uses `V3Error` and `FileLine` to report syntax errors, warnings, and source locations [src/V3FileLine.h:1-50](). Every `AstNode` retains a `FileLine` reference [src/V3Ast.h:125-130]() to ensure accurate reporting through subsequent compilation stages.

For detailed information on warning suppression, error codes, and message formatting, see [Error Handling System](#2.5).

Sources: [src/V3Error.h:1-50](), [src/V3FileLine.h:1-50]()

## Initial Symbol Table Construction

The parser establishes preliminary variable and module declarations. When declarations are processed, helper macros invoke `V3ParseGrammar::createVariable()` to build `AstVar` nodes [src/verilog.y:115-117]() within module scopes. Full symbol resolution across file boundaries occurs later in linking passes such as `V3LinkDot` [src/V3LinkDot.cpp:16-29]().

Sources: [src/verilog.y:90-130](), [src/V3LinkDot.cpp:16-29](), [src/V3LinkParse.cpp:1-50]()

---

# Page: Preprocessor System

# Preprocessor System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/V3File.cpp](src/V3File.cpp)
- [src/V3File.h](src/V3File.h)
- [src/V3PreLex.h](src/V3PreLex.h)
- [src/V3PreLex.l](src/V3PreLex.l)
- [src/V3PreProc.cpp](src/V3PreProc.cpp)
- [src/V3PreProc.h](src/V3PreProc.h)
- [src/V3PreShell.cpp](src/V3PreShell.cpp)
- [src/V3PreShell.h](src/V3PreShell.h)
- [src/V3String.cpp](src/V3String.cpp)
- [src/V3String.h](src/V3String.h)
- [src/flexfix](src/flexfix)
- [test_regress/t/t_pipe_filter.out](test_regress/t/t_pipe_filter.out)
- [test_regress/t/t_preproc.out](test_regress/t/t_preproc.out)
- [test_regress/t/t_preproc.v](test_regress/t/t_preproc.v)
- [test_regress/t/t_preproc_comments.out](test_regress/t/t_preproc_comments.out)
- [test_regress/t/t_preproc_def09.out](test_regress/t/t_preproc_def09.out)
- [test_regress/t/t_preproc_defines.out](test_regress/t/t_preproc_defines.out)

</details>



The preprocessor system processes Verilog and SystemVerilog source files prior to parser tokenization. It handles preprocessor directives (` `include`, ` `define`, ` `ifdef`, ` `elsif`, ` `else`, ` `endif`), performs macro parameter substitution, stringification, token concatenation, tracks file inclusion hierarchies, and records fine-grained file dependencies for build systems.

The core subsystem consists of:
- **`V3PreProc` / `V3PreProcImp`**: The preprocessor logic, state machine, and macro definitions manager [src/V3PreProc.h:34-99](), [src/V3PreProc.cpp:115-185]().
- **`V3PreLex` / `VPreStream`**: The Flex-based lexical scanner and input buffer stream stack [src/V3PreLex.h:131-189]().
- **`V3PreShell`**: The compilation shell integration layer that bridges file opening and the parser [src/V3PreShell.cpp:37-152]().
- **`V3File` / `V3FileDependImp`**: File stream wrappers, input filtering (`VInFilter`), and SHA-512-backed dependency tracking [src/V3File.h:39-102](), [src/V3File.cpp:68-152]().

---

## Component Architecture

### Core Preprocessor Classes

The following diagram associates the conceptual preprocessor operations with the specific C++ classes and structures implementing them.

**Preprocessor Entity Map**
```mermaid
classDiagram
    class V3PreProc {
        <<abstract>>
        +openFile(FileLine*, VInFilter*, filename)
        +getline() string
        +isEof() bool
        +insertUnreadback(text)
        +define(fl, name, value, params, cmdline)
        +undef(name)
        +removeDefines(text)
        +dumpDefines(os)
    }
    
    class V3PreProcImp {
        -m_defines: map~string,VDefine~
        -m_lexp: V3PreLex*
        -m_states: stack~ProcState~
        -m_defRefs: stack~VDefineRef~
        -m_ifdefStack: stack~VPreIfEntry~
        -m_off: int
        -m_finAhead: bool
        +getRawToken() int
        +getStateToken() int
        +getFinalToken(buf) int
        +defineSubst(refp) string
        +parseTop()
        +defExists(name) bool
        +defValue(name) string
    }
    
    class V3PreLex {
        -m_preimpp: V3PreProcImp*
        -m_streampStack: stack~VPreStream*~
        -m_streamDepth: int
        -m_bufferState: YY_BUFFER_STATE
        -m_tokFilelinep: FileLine*
        -m_defValue: string
        -m_parenLevel: int
        -m_formalLevel: int
        +lex() int
        +scanNewFile(fl)
        +scanBytes(str)
        +linenoInc()
        +inputToLex(buf, max_size) size_t
    }
    
    class VPreStream {
        -m_curFilelinep: FileLine*
        -m_lexp: V3PreLex*
        -m_buffers: deque~string~
        -m_ignNewlines: int
        -m_eof: bool
        -m_file: bool
    }
    
    class VDefine {
        -m_fileline: FileLine*
        -m_value: string
        -m_params: string
        -m_cmdline: bool
    }
    
    class VDefineRef {
        -m_name: string
        -m_params: string
        -m_nextarg: string
        -m_parenLevel: int
        -m_args: vector~string~
    }
    
    class VPreIfEntry {
        -m_on: bool
        -m_everOn: bool
    }
    
    V3PreProc <|-- V3PreProcImp
    V3PreProcImp *-- V3PreLex
    V3PreLex *-- VPreStream
    V3PreProcImp o-- VDefine
    V3PreProcImp o-- VDefineRef
    V3PreProcImp o-- VPreIfEntry
```
Sources: [src/V3PreProc.h:34-99](), [src/V3PreProc.cpp:53-110](), [src/V3PreProc.cpp:115-185](), [src/V3PreLex.h:131-189]()

### File I/O and Dependency Tracking

Verilator tracks source file access and generated target creation to construct Makefile dependency rules and check modification timestamps.

**File System and Dependency Logic**
```mermaid
classDiagram
    class V3File {
        <<static>>
        +addSrcDepend(filename)
        +addTgtDepend(filename)
        +writeDepend(filename)
        +getAllDeps() vector~string~
        +writeTimes(filename, cmdline)
        +checkTimes(filename, cmdline) bool
        +new_ifstream(filename) ifstream*
        +new_ofstream(filename) ofstream*
    }
    
    class V3FileDependImp {
        -m_mutex: V3Mutex
        -m_filenameSet: set~string~
        -m_filenameList: set~DependFile~
        +addSrcDepend(filename)
        +addTgtDepend(filename)
        +writeDepend(filename)
        +writeTimes(filename, cmdline)
        +checkTimes(filename, cmdline) bool
    }
    
    class DependFile {
        -m_target: bool
        -m_exists: bool
        -m_filename: string
        -m_stat: stat
        -m_hash: VHashSha512
        +loadStats()
        +size() off_t
        +mstime() time_t
        +hashDigestSymbol() string
    }
    
    class VInFilter {
        -m_impp: VInFilterImp*
        +readWholefile(filename, outl) bool
    }
    
    V3File ..> V3FileDependImp
    V3FileDependImp o-- DependFile
    V3PreProcImp ..> VInFilter
```
Sources: [src/V3File.h:39-74](), [src/V3File.h:81-99](), [src/V3File.cpp:68-152](), [src/V3File.cpp:158-181]()

---

## Token Processing Flow

The preprocessor operates via `V3PreProcImp::getline()`, which pulls tokens through a multi-tiered pipeline:

1. **`getRawToken()`**: Invokes `V3PreLex::lex()` (backed by the Flex-generated lexer in `V3PreLex.l`) to scan low-level character buffers [src/V3PreLex.l:41-42]().
2. **`getStateToken()`**: Evaluates preprocessor state machines, managing conditional blocks (` `ifdef`, ` `ifndef`, ` `elsif`, ` `else`, ` `endif`), macro definitions (` `define`), and file inclusions (` `include`).
3. **`getFinalToken()`**: Cleans up whitespace, handles line continuation, and formats output lines with ` `line` directives where appropriate.

### Preprocessor State Machine (`ProcState`)

`V3PreProcImp` maintains a stack of states (`m_states`) to parse complex nested constructs:

| State Enum | Description |
| :--- | :--- |
| `ps_TOP` | Base processing state for normal source text [src/V3PreProc.cpp:131](). |
| `ps_DEFNAME_DEFINE` | Expecting and capturing a macro identifier after `` `define`` [src/V3PreProc.cpp:133](). |
| `ps_DEFFORM` | Parsing formal parameter lists of a parameterized macro [src/V3PreProc.cpp:138](). |
| `ps_DEFVALUE` | Collecting the replacement body text of a macro [src/V3PreProc.cpp:140](). |
| `ps_DEFARG` | Collecting actual arguments when a macro is invoked [src/V3PreProc.cpp:137](). |
| `ps_INCNAME` | Expecting a filename path string following `` `include`` [src/V3PreProc.cpp:145](). |
| `ps_EXPR_IFDEF` | Evaluating conditional expression terms for `` `ifdef`` / `` `ifndef`` / `` `elsif`` [src/V3PreProc.cpp:142-144](). |
| `ps_JOIN` | Processing token concatenation via `` `` `` [src/V3PreProc.cpp:146](). |
| `ps_STRIFY` | Processing stringification via `` `" `` [src/V3PreProc.cpp:147](). |

Sources: [src/V3PreProc.cpp:130-158]()

---

## Macro Expansion and Define Processing

### Macro Storage
All defined macros are stored in `m_defines`, mapping macro names to `VDefine` instances [src/V3PreProc.cpp:122](). Each `VDefine` records the declaration `FileLine*`, replacement body value, formal parameter lists, and a command-line flag (`m_cmdline`) indicating whether the macro persists across `` `undefineall`` [src/V3PreProc.cpp:53-70]().

### Macro Expansion Data Flow
When a macro reference (`VP_DEFREF`) is encountered, the preprocessor runs substitution logic:
- Parameters are mapped from the invocation site to formal parameters (`VDefineRef`) [src/V3PreProc.cpp:74-94]().
- Stringification (` `"x``) converts parameter tokens into quoted string literals [src/V3PreProc.cpp:147]().
- Token concatenation (`a``b`) fuses adjacent symbols or numbers without intervening spaces [src/V3PreProc.cpp:146]().
- The expanded text is pushed back into the unreadback buffer stream for recursive scanning.

**Lexer to Preprocessor Interaction**
```mermaid
sequenceDiagram
    participant P as V3PreProcImp
    participant L as V3PreLex
    participant S as VPreStream
    
    P->>L: yylex()
    L->>S: inputToLex() (YY_INPUT)
    S-->>L: characters from buffer
    L->>L: Match Regex (e.g. "`define")
    L-->>P: Return Token (VP_DEFINE)
```
Sources: [src/V3PreLex.l:41-42](), [src/V3PreLex.l:116](), [src/V3PreLex.h:158-189](), [src/V3PreProc.cpp:53-94]()

---

## Conditional Compilation

Conditional compilation is controlled via `m_ifdefStack`, which stores `VPreIfEntry` objects tracking whether text emission is active (`m_on`) and whether any branch in an `` `if``-`` `elsif``-`` `else`` chain has previously evaluated to true (`m_everOn`) [src/V3PreProc.cpp:99-110](), [src/V3PreProc.cpp:184]().

- `` `ifdef SYMBOL`` / `` `ifndef SYMBOL`` push a new `VPreIfEntry` evaluating symbol existence.
- `` `elsif SYMBOL`` updates the active state based on prior branch states and expression evaluation.
- `` `else`` inverts the current emission state if no prior branch in the conditional chain was enabled.
- `` `endif`` pops the top entry off `m_ifdefStack`.

Sources: [src/V3PreProc.cpp:99-110](), [src/V3PreProc.cpp:184]()

---

## File Operations and Include Processing

### Include Resolution
When an `` `include`` directive is encountered, `V3PreShell::preprocInclude()` resolves the target path [src/V3PreShell.cpp:117-125]():
1. **Path Lookup**: `v3Global.opt.filePath()` searches configured include directories and relative search paths [src/V3PreShell.cpp:133]().
2. **Fallback Macro Expansion**: If the literal filename is not found, `s_preprocp->removeDefines()` attempts to resolve macro-based include filenames [src/V3PreShell.cpp:137]().
3. **Stream Creation**: `openFile()` opens the file stream, filters input via `VInFilter`, and pushes a new `VPreStream` onto `V3PreLex`'s stream stack [src/V3PreShell.cpp:144](), [src/V3PreLex.h:158-189]().

### Dependency Tracking Implementation
`V3FileDependImp` records all read and written files during compilation [src/V3File.cpp:68-152](). For each source file:
- `stat()` retrieves inode, size, and modification timestamps (`st_mtime`, `st_ctime`) [src/V3File.cpp:101-105]().
- `VHashSha512` computes a cryptographic hash of file contents for files below `FILE_HASH_SIZE_MAX` (1 MB) to detect true content changes rather than mere timestamp touches [src/V3File.cpp:63](), [src/V3File.cpp:112]().
- `writeDepend()` outputs a standard Makefile dependency rule (`.d`) containing all source inputs and generated targets [src/V3File.cpp:158-181]().

Sources: [src/V3PreShell.cpp:117-146](), [src/V3PreProc.cpp:836-923](), [src/V3File.cpp:68-152](), [src/V3File.h:39-74]()

---

# Page: Parser and Lexer

# Parser and Lexer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Changes](Changes)
- [bin/verilator_difftree](bin/verilator_difftree)
- [bin/verilator_gantt](bin/verilator_gantt)
- [bin/verilator_profcfunc](bin/verilator_profcfunc)
- [docs/guide/exe_verilator_gantt.rst](docs/guide/exe_verilator_gantt.rst)
- [docs/guide/exe_verilator_profcfunc.rst](docs/guide/exe_verilator_profcfunc.rst)
- [docs/guide/executables.rst](docs/guide/executables.rst)
- [include/verilated_cov_key.h](include/verilated_cov_key.h)
- [include/verilated_funcs.h](include/verilated_funcs.h)
- [include/verilated_profiler.cpp](include/verilated_profiler.cpp)
- [include/verilated_profiler.h](include/verilated_profiler.h)
- [include/verilated_types.h](include/verilated_types.h)
- [nodist/dot_importer](nodist/dot_importer)
- [nodist/install_test](nodist/install_test)
- [src/V3Ast.cpp](src/V3Ast.cpp)
- [src/V3Ast.h](src/V3Ast.h)
- [src/V3AstNodeDType.h](src/V3AstNodeDType.h)
- [src/V3AstNodeExpr.h](src/V3AstNodeExpr.h)
- [src/V3AstNodeOther.h](src/V3AstNodeOther.h)
- [src/V3AstNodes.cpp](src/V3AstNodes.cpp)
- [src/V3Const.cpp](src/V3Const.cpp)
- [src/V3EmitCFunc.cpp](src/V3EmitCFunc.cpp)
- [src/V3EmitCFunc.h](src/V3EmitCFunc.h)
- [src/V3LinkDot.cpp](src/V3LinkDot.cpp)
- [src/V3LinkParse.cpp](src/V3LinkParse.cpp)
- [src/V3Number.cpp](src/V3Number.cpp)
- [src/V3Number.h](src/V3Number.h)
- [src/V3Param.cpp](src/V3Param.cpp)
- [src/V3ParseGrammar.cpp](src/V3ParseGrammar.cpp)
- [src/V3ParseImp.cpp](src/V3ParseImp.cpp)
- [src/V3ParseImp.h](src/V3ParseImp.h)
- [src/V3SymTable.h](src/V3SymTable.h)
- [src/V3Task.cpp](src/V3Task.cpp)
- [src/V3Width.cpp](src/V3Width.cpp)
- [src/bisonpre](src/bisonpre)
- [src/verilog.l](src/verilog.l)
- [src/verilog.y](src/verilog.y)
- [src/vlcovgen](src/vlcovgen)
- [test_regress/t/t_gantt_io.dat](test_regress/t/t_gantt_io.dat)
- [test_regress/t/t_gantt_io.out](test_regress/t/t_gantt_io.out)
- [test_regress/t/t_gantt_io.vcd.out](test_regress/t/t_gantt_io.vcd.out)
- [test_regress/t/t_gantt_io_arm.dat](test_regress/t/t_gantt_io_arm.dat)
- [test_regress/t/t_gantt_io_arm.out](test_regress/t/t_gantt_io_arm.out)
- [test_regress/t/t_gantt_io_noproc.dat](test_regress/t/t_gantt_io_noproc.dat)
- [test_regress/t/t_gantt_io_noproc.out](test_regress/t/t_gantt_io_noproc.out)
- [test_regress/t/t_profcfunc.out](test_regress/t/t_profcfunc.out)

</details>



## Overview and Scope

Verilator's parser and lexer transform preprocessed Verilog and SystemVerilog source code into a typed Abstract Syntax Tree (AST). The frontend parsing infrastructure consists of:
- **Flex Lexer** (`src/verilog.l`): Recognizes tokens from the character stream supplied by the preprocessor [src/verilog.l:1-36]().
- **Bison Parser** (`src/verilog.y`): Implements IEEE 1800 SystemVerilog grammar rules and drives AST node creation [src/verilog.y:1-78]().
- **Bison Preprocessor** (`src/bisonpre`): A preprocessor tool used during the build process to adapt Bison grammar declarations and macros.
- **Grammar State Coordinator** (`V3ParseGrammar`): Maintains parsing context, symbol scopes, and constructs AST nodes via helper functions [src/verilog.y:70-136]().

Sources: [src/verilog.l:1-36](), [src/verilog.y:1-78]()

## Parsing Pipeline Data Flow

The parsing pipeline acts as the bridge between raw textual source code (processed by `V3PreProc`) and Verilator's internal netlist representation (`AstNetlist`).

Title: Parser Data Flow
```mermaid
graph TB
    subgraph Input["Input Space"]
        PREPROC["V3PreProc::outputToLex()"]
    end
    
    subgraph LexicalAnalysis["Lexical Analysis Space"] 
        FLEX["V3Lexer::yylex()"]
        FLEXINPUT["V3ParseImp::flexPpInputToLex()"]
        TOKENS["Token Stream<br/>(yaINTNUM, yaID__ETC, yMODULE)"]
    end
    
    subgraph SyntacticAnalysis["Syntactic Analysis Space"]
        BISON["yyparse()<br/>(verilog.y)"]
        TOKENTOBISON["V3ParseImp::tokenToBison()"]
        GRAMMAR["V3ParseGrammar::singletonp()"]
        HELPERS["createVariable()<br/>createCell()"]
    end
    
    subgraph ASTConstruction["AST Construction Space"]
        ASTNODES["AstModule<br/>AstVar<br/>AstAlways"]
        NETLIST["AstNetlist"]
    end
    
    PREPROC --> FLEXINPUT
    FLEXINPUT --> FLEX
    FLEX --> TOKENS
    TOKENS --> TOKENTOBISON
    TOKENTOBISON --> BISON
    BISON --> GRAMMAR
    GRAMMAR --> HELPERS
    HELPERS --> ASTNODES
    ASTNODES --> NETLIST
```

Sources: [src/verilog.l:32-36](), [src/verilog.y:25-35]()

## Lexical Analysis (`verilog.l`)

Lexical analysis is implemented in `src/verilog.l`, using Flex directives such as `%option interactive c++ stack noyywrap` [src/verilog.l:18]().

### Lexer States and Standards

The lexer defines multiple start conditions (e.g., `V95`, `V01NC`, `V01C`, `V05`, `S05`, `S09`, `S12`, `S17`, `S23`) to support different Verilog and SystemVerilog language standards [src/verilog.l:93-97](). Special modes such as `ATTRMODE`, `STRING`, `TABLE`, and `VLT` handle attributes, string literals, UDP tables, and Verilator control files [src/verilog.l:93-96]().

Title: Lexer Version States
```mermaid
stateDiagram-v2
    [*] --> INITIAL
    INITIAL --> S23: "BEGIN STATE_VERILOG_RECENT"
    
    state "Language States" as VS {
        V95: "Verilog-1995"
        V05: "Verilog-2005"
        S12: "SystemVerilog-2012"
        S23: "SystemVerilog-2023"
    }
    
    state "Special Modes" as SM {
        VLT: "Verilator Control (.vlt)"
        STRING: "String literals"
        TABLE: "UDP tables"
    }
    
    S23 --> VS
    S23 --> SM
```

Sources: [src/verilog.l:30](), [src/verilog.l:93-97](), [src/verilog.l:114]()

### Token Recognition and Number Handling

Identifiers, numbers, strings, and keywords are matched using Flex regular expressions [src/verilog.l:99-110](). Complex Verilog number formats (e.g., base specifiers like `'h`, `'b`, `'d`, `'o`, and signedness `'s`) are matched using patterns (`{vnum1}` through `{vnum5}`) [src/verilog.l:105-110](). Reals are parsed via `lexParseDouble()` [src/verilog.l:72-80]().

Sources: [src/verilog.l:72-110]()

## Syntactic Analysis (`verilog.y` and `bisonpre`)

The Bison grammar file `src/verilog.y` defines the syntactic rules for Verilog/SystemVerilog and actions for building AST nodes.

### Bison Preprocessor (`bisonpre`)

Before processing by Bison, `src/bisonpre` transforms the grammar file to handle macros, token definitions, and compatibility across different Bison versions, ensuring clean code generation.

### Grammar Rules and Actions

Grammar rules invoke helper macros (`VARDECL`, `VARIO`, `VARDTYPE`, `CRELINE`, `VARDONEA`, `INSTPREP`) to manage declaration state and instantiate AST nodes [src/verilog.y:70-136]().

Title: Grammar to AST Mapping
```mermaid
graph LR
    subgraph Grammar["verilog.y Rules"]
        MOD_DECL["module_declaration"]
        VAR_DECL["data_declaration"]
        ASSIGN_W["continuous_assign"]
    end
    
    subgraph AST["AST Node Space"]
        AST_MOD["AstModule"]
        AST_VAR["AstVar"]
        AST_ASS["AstAssignW"]
    end
    
    MOD_DECL -->|"new AstModule()"| AST_MOD
    VAR_DECL -->|"GRAMMARP->createVariable()"| AST_VAR
    ASSIGN_W -->|"new AstAssignW()"| AST_ASS
```

Sources: [src/verilog.y:70-136]()

## Grammar State and AST Construction (`V3ParseGrammar`)

`V3ParseGrammar` maintains temporary state between grammar reductions (such as current variable types, IO directions, lifetimes, and port numbers) [src/verilog.y:85-118](). Once a construct is fully recognized, `V3ParseGrammar` methods construct corresponding subclasses of `AstNode` (such as `AstModule`, `AstVar`, `AstAlways`, `AstAssignW`) which are subsequently linked by `V3LinkParse` and `V3LinkDot` [src/V3LinkDot.cpp:16-29]().

Sources: [src/verilog.y:85-118](), [src/V3LinkDot.cpp:16-29]()

---

# Page: AST Structure

# AST Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Changes](Changes)
- [include/verilated_funcs.h](include/verilated_funcs.h)
- [include/verilated_types.h](include/verilated_types.h)
- [src/V3Ast.cpp](src/V3Ast.cpp)
- [src/V3Ast.h](src/V3Ast.h)
- [src/V3AstInlines.h](src/V3AstInlines.h)
- [src/V3AstNodeDType.h](src/V3AstNodeDType.h)
- [src/V3AstNodeExpr.h](src/V3AstNodeExpr.h)
- [src/V3AstNodeOther.h](src/V3AstNodeOther.h)
- [src/V3AstNodes.cpp](src/V3AstNodes.cpp)
- [src/V3Broken.cpp](src/V3Broken.cpp)
- [src/V3Const.cpp](src/V3Const.cpp)
- [src/V3EmitCFunc.cpp](src/V3EmitCFunc.cpp)
- [src/V3EmitCFunc.h](src/V3EmitCFunc.h)
- [src/V3LinkDot.cpp](src/V3LinkDot.cpp)
- [src/V3LinkParse.cpp](src/V3LinkParse.cpp)
- [src/V3Number.cpp](src/V3Number.cpp)
- [src/V3Number.h](src/V3Number.h)
- [src/V3Param.cpp](src/V3Param.cpp)
- [src/V3ParseImp.cpp](src/V3ParseImp.cpp)
- [src/V3ParseImp.h](src/V3ParseImp.h)
- [src/V3SymTable.h](src/V3SymTable.h)
- [src/V3Task.cpp](src/V3Task.cpp)
- [src/V3Width.cpp](src/V3Width.cpp)
- [src/astgen](src/astgen)
- [src/verilog.l](src/verilog.l)
- [src/verilog.y](src/verilog.y)

</details>



## Purpose and Scope

This document describes Verilator's Abstract Syntax Tree (AST) node structure (`src/V3Ast.h`), which serves as the central internal representation throughout compilation. The AST is constructed from parsed Verilog and SystemVerilog code and undergoes transformations, semantic checks, and optimizations before C++ emission.

For information about parsing, see [Parser and Lexer](2.2). For type and width annotation, see [Width and Type Inference](3.2).

## Overview

The AST is a tree-based intermediate representation where every node is an instance of `AstNode` or one of its specialized subclasses. 

Key attributes of the AST framework include:
- **Hierarchical Representation**: Structuring modules, statements, and expressions.
- **Type Integration**: Associating expression nodes with `AstNodeDType` instances.
- **Source Tracking**: Attaching `FileLine` metadata for diagnostics [src/V3Ast.h:25-25]().
- **Visitor Infrastructure**: Decoupling traversal logic from node definitions via `VNVisitor`.
- **User Fields**: Providing temporary per-node annotation slots without modifying base classes.
- **Automated Code Generation**: Using `astgen` to maintain node boilerplates.

```mermaid
graph TB
    AstNode["AstNode"]
    AstNetlist["AstNetlist"]
    AstNodeModule["AstNodeModule"]
    AstNodeStmt["AstNodeStmt"]
    AstNodeExpr["AstNodeExpr"]
    AstNodeDType["AstNodeDType"]

    AstNetlist --> AstNodeModule
    AstNodeModule --> AstNodeStmt
    AstNodeStmt --> AstNodeExpr
    AstNodeExpr --> AstNodeDType
```
*Figure: High-level AST containment hierarchy bridging network structures.*

Sources: [src/V3Ast.h:1-18](), [src/V3Ast.cpp:1-26]()

## AstNode Base Class

`AstNode` is the abstract base class for all AST nodes [src/V3Ast.h:96-123]().

### Core Structure and Pointers

```mermaid
graph TB
    AstNode["AstNode"]
    
    subgraph "Node Linking"
        OP1["op1p()"]
        OP2["op2p()"]
        OP3["op3p()"]
        OP4["op4p()"]
        NEXT["nextp()"]
        BACK["backp()"]
    end
    
    subgraph "Metadata"
        TYPE["type()"]
        DTYPE["dtypep()"]
        FLINE["fileline()"]
    end
    
    subgraph "User Fields"
        USER1["user1p()"]
        USER2["user2p()"]
        USER3["user3p()"]
        USER4["user4p()"]
    end
    
    AstNode --> OP1
    AstNode --> OP2
    AstNode --> OP3
    AstNode --> OP4
    AstNode --> NEXT
    AstNode --> BACK
    AstNode --> TYPE
    AstNode --> DTYPE
    AstNode --> FLINE
    AstNode --> USER1
    AstNode --> USER2
    AstNode --> USER3
    AstNode --> USER4
```
*Figure: AstNode base class pointers and metadata fields.*

- **Node Linking**: `op1p()` through `op4p()` store child pointers [src/V3Ast.h:107-116](). Sibling lists are managed via `nextp()`, and parent references via `backp()`.
- **Type Information**: `type()` returns a `VNType` enumeration, and `dtypep()` returns an associated `AstNodeDType*`.
- **Source Location**: `fileline()` retrieves source tracking data via `FileLine*` [src/V3Ast.h:25-25]().

Sources: [src/V3Ast.h:96-123](), [src/V3AstNodes.cpp:38-55]()

### Node Type System

Verilator uses `VNType` to avoid RTTI overhead. Type assertions and casts are performed using fast macros (`VN_IS`, `VN_CAST`, `VN_AS`) [src/V3Ast.h:76-90]().

Sources: [src/V3Ast.h:65-89](), [src/V3Ast.h:96-123]()

## Node Hierarchy

The node hierarchy organizes constructs into expressions, statements, data types, and structural components.

```mermaid
graph TB
    AstNode["AstNode"]
    
    subgraph "Expression Nodes"
        AstNodeExpr["AstNodeExpr"]
        AstNodeBiop["AstNodeBiop"]
        AstConst["AstConst"]
        AstVarRef["AstVarRef"]
    end
    
    subgraph "Statement Nodes"
        AstNodeStmt["AstNodeStmt"]
        AstAlways["AstAlways"]
        AstAssignW["AstAssignW"]
    end
    
    subgraph "Data Type Nodes"
        AstNodeDType["AstNodeDType"]
        AstBasicDType["AstBasicDType"]
    end
    
    subgraph "Module Hierarchy"
        AstNodeModule["AstNodeModule"]
        AstModule["AstModule"]
        AstCell["AstCell"]
    end
    
    AstNode --> AstNodeExpr
    AstNode --> AstNodeStmt
    AstNode --> AstNodeDType
    AstNode --> AstNodeModule
    
    AstNodeExpr --> AstNodeBiop
    AstNodeExpr --> AstConst
    AstNodeExpr --> AstVarRef
    
    AstNodeStmt --> AstAlways
    AstNodeStmt --> AstAssignW
    
    AstNodeDType --> AstBasicDType
    
    AstNodeModule --> AstModule
    AstNodeModule --> AstCell
```
*Figure: Major AST categories and inheritance structures.*

### Expression Nodes (`AstNodeExpr`)
Expressions represent operations evaluating to values [src/V3AstNodeExpr.h:44-51](). They implement `isPure()` [src/V3AstNodeExpr.h:140-140]() and participate in constant folding via `V3Const` [src/V3Const.cpp:16-21]().

### Statement Nodes (`AstNodeStmt`)
Statements manage control flow and assignments without returning values.

### Data Type Nodes (`AstNodeDType`)
Types describe structural layouts and widths, referenced by expressions and variables.

Sources: [src/V3Ast.h:135-138](), [src/V3AstNodes.cpp:110-112](), [src/V3AstNodes.cpp:171-183]()

## Visitor Pattern

Traversals utilize `VNVisitor`, which dispatches visit operations based on node types. Passes such as `V3Width` extend `VNVisitor` to inspect and modify sub-trees [src/V3Width.cpp:16-39]().

Sources: [src/V3Width.cpp:121-174](), [src/V3Const.cpp:84-94]()

## User Fields

Nodes include four user fields (`user1p` through `user4p`) managed via RAII guard classes like `VNUser4InUse` [src/V3Const.cpp:82-99]() to prevent inter-pass conflicts. Values are stored via the `VNUser` union [src/V3Ast.h:150-164]().

Sources: [src/V3Ast.h:139-164](), [src/V3Ast.h:177-192](), [src/V3LinkDot.cpp:161-163]()

## astgen Code Generation

The `astgen` tool processes node declarations to generate class forward declarations, type enums, and implementation headers [src/V3Ast.h:31-31](), reducing manual boilerplate.

Sources: [src/V3Ast.h:31-31](), [src/V3AstNodes.cpp:28-29](), [src/astgen]()

## Hashing and Broken-Link Checking

Netlist validation relies on `broken()` member functions across node classes. Violations trigger `BROKEN_RTN` assertions containing source line context [src/V3Ast.h:65-68]().

Sources: [src/V3Ast.h:23-74](), [src/V3Broken.cpp:1-50]()

---

# Page: Number Representation

# Number Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Changes](Changes)
- [include/verilated_funcs.h](include/verilated_funcs.h)
- [include/verilated_types.h](include/verilated_types.h)
- [src/V3Ast.cpp](src/V3Ast.cpp)
- [src/V3Ast.h](src/V3Ast.h)
- [src/V3AstNodeDType.h](src/V3AstNodeDType.h)
- [src/V3AstNodeExpr.h](src/V3AstNodeExpr.h)
- [src/V3AstNodeOther.h](src/V3AstNodeOther.h)
- [src/V3AstNodes.cpp](src/V3AstNodes.cpp)
- [src/V3Const.cpp](src/V3Const.cpp)
- [src/V3EmitCFunc.cpp](src/V3EmitCFunc.cpp)
- [src/V3EmitCFunc.h](src/V3EmitCFunc.h)
- [src/V3LinkDot.cpp](src/V3LinkDot.cpp)
- [src/V3LinkParse.cpp](src/V3LinkParse.cpp)
- [src/V3Number.cpp](src/V3Number.cpp)
- [src/V3Number.h](src/V3Number.h)
- [src/V3Param.cpp](src/V3Param.cpp)
- [src/V3ParseImp.cpp](src/V3ParseImp.cpp)
- [src/V3ParseImp.h](src/V3ParseImp.h)
- [src/V3SymTable.h](src/V3SymTable.h)
- [src/V3Task.cpp](src/V3Task.cpp)
- [src/V3Width.cpp](src/V3Width.cpp)
- [src/verilog.l](src/verilog.l)
- [src/verilog.y](src/verilog.y)
- [test_regress/t/t_func_io_order.v](test_regress/t/t_func_io_order.v)
- [test_regress/t/t_math_real.v](test_regress/t/t_math_real.v)
- [test_regress/t/t_math_shortreal.v](test_regress/t/t_math_shortreal.v)
- [test_regress/t/t_math_trig.v](test_regress/t/t_math_trig.v)
- [test_regress/t/t_package.v](test_regress/t/t_package.v)

</details>



## Purpose and Scope

The `V3Number` class (`[src/V3Number.h:3]()`, `[src/V3Number.cpp:3]`) represents numeric constant values throughout Verilator's compilation pipeline. It provides 4-state logic representation (supporting `0`, `1`, `X`, and `Z` values), arbitrary-width arithmetic operations, and support for double-precision floating-point and string data types. This class serves as the primary engine for constant folding optimizations performed during AST transformation passes.

Sources: [src/V3Number.h:3-15](), [src/V3Number.cpp:3-15]()

---

## Storage Architecture

### 4-State Value Representation

Verilog and SystemVerilog use 4-state logic where each bit can be `0`, `1`, `X` (unknown), or `Z` (high-impedance). `V3Number` represents this via the `ValueAndX` structure (`[src/V3Number.h:88]()`), which stores two 32-bit words per value:

- `m_value`: Encodes the binary value (`0` or `1`) (`[src/V3Number.h:90]()`).
- `m_valueX`: Encodes whether the bit is `X` or `Z` (`[src/V3Number.h:92]()`).

The bit encoding scheme maps as follows:
- **0**: `m_value = 0`, `m_valueX = 0`
- **1**: `m_value = 1`, `m_valueX = 0`
- **Z**: `m_value = 0`, `m_valueX = 1`
- **X**: `m_value = 1`, `m_valueX = 1`

```mermaid
graph TB
    subgraph "BitStateMapping"
        Bit0["Bit0: "value=0,valueX=0""]
        Bit1["Bit1: "value=1,valueX=0""]
        BitZ["BitZ: "value=0,valueX=1""]
        BitX["BitX: "value=1,valueX=1""]
    end
    
    subgraph "ValueAndXStructure"
        Val["uint32_t_m_value: [src/V3Number.h:90]"]
        ValX["uint32_t_m_valueX: [src/V3Number.h:92]"]
    end
    
    Bit0 --> Val
    Bit0 --> ValX
    Bit1 --> Val
    Bit1 --> ValX
    BitZ --> Val
    BitZ --> ValX
    BitX --> Val
    BitX --> ValX
```
Sources: [src/V3Number.h:83-96](), [src/V3Number.cpp:369-382]()

### Width-Dependent Storage Strategy

`V3NumberData` (`[src/V3Number.h:85]()`) selects between inline array storage and dynamic vector storage depending on the requested bit width to avoid heap allocations for narrow constants (`[src/V3Number.h:118-124]()`).

```mermaid
graph LR
    subgraph "StorageSelection"
        WidthField["int_m_width: [src/V3Number.h:132]"]
        WidthCheck{"m_width_gt_MAX_INLINE_WIDTH"}
        InlineStorage["m_inlineNumber: std::array<ValueAndX,INLINE_WORDS> [src/V3Number.h:127]"]
        DynamicStorage["m_dynamicNumber: std::vector<ValueAndX> [src/V3Number.h:128]"]
    end
    
    WidthField --> WidthCheck
    WidthCheck -->|"No"| InlineStorage
    WidthCheck -->|"Yes"| DynamicStorage
```

| Storage Strategy | Width Threshold | Container Type | Code Reference |
|-----------------|-----------------|----------------|----------------|
| Inline Storage | $\le 128$ bits (typical) | `std::array<ValueAndX, INLINE_WORDS>` | [src/V3Number.h:127]() |
| Dynamic Storage | $> 128$ bits | `std::vector<ValueAndX>` | [src/V3Number.h:128]() |

`INLINE_WORDS` is computed based on the footprint of `std::string` or `std::vector` to pack the union efficiently (`[src/V3Number.h:118-120]()`).

Sources: [src/V3Number.h:113-134](), [src/V3Number.cpp:1-50]()

### Number Data Type System

The `V3NumberDataType` enum (`[src/V3Number.h:98]()`) categorizes the internal payload.

```mermaid
graph TB
    subgraph "V3NumberDataTypeHierarchy"
        V3Num["V3NumberData: [src/V3Number.h:85]"]
        Uninit["V3NumberDataType::UNINITIALIZED: [src/V3Number.h:99]"]
        Logic["V3NumberDataType::LOGIC: [src/V3Number.h:100]"]
        Double["V3NumberDataType::DOUBLE: [src/V3Number.h:101]"]
        String["V3NumberDataType::STRING: [src/V3Number.h:102]"]
    end
    
    V3Num --> Uninit
    V3Num --> Logic
    V3Num --> Double
    V3Num --> String
```

| Enum Member | Storage Union Member | Purpose |
|------------|----------------------|---------|
| `LOGIC` | `m_inlineNumber` / `m_dynamicNumber` | Standard Verilog 4-state bit vectors |
| `DOUBLE` | `m_inlineNumber` | IEEE 754 64-bit floating-point reals |
| `STRING` | `m_string` | String literals and string manipulation |

Sources: [src/V3Number.h:93-134](), [src/V3Number.cpp:100-131]()

---

## Construction and Initialization

`V3Number` provides specialized constructors for different syntactic constructs and AST node mappings (`[src/V3Number.cpp:100-131]()`, `[src/V3Number.h:474-532]()`).

| Constructor Signature / Purpose | File Location |
|---------------------------------|---------------|
| `V3Number(AstNode* nodep, int width)` (zero-initialized) | [src/V3Number.h:476-478]() |
| `V3Number(AstNode* nodep, int width, uint32_t val)` (integer literal) | [src/V3Number.h:484-488]() |
| `V3Number(AstNode* nodep, VerilogStringLiteral, const string& str)` | [src/V3Number.cpp:100-116]() |
| `V3Number(AstNode* nodep, const AstNodeDType* nodedtypep)` | [src/V3Number.cpp:118-131]() |

### Verilog Literal Parsing

The `create(const char* sourcep)` function parses raw Verilog numeric strings (`[src/V3Number.cpp:133]()`). It handles:
- User-specified widths (`[src/V3Number.cpp:167-179]()`).
- Signedness indicators (`'s`) (`[src/V3Number.cpp:157-160]()`).
- Bases: binary (`'b`), octal (`'o`), decimal (`'d`), and hexadecimal (`'h`) (`[src/V3Number.cpp:214-366]()`).
- Unbased unsized literals like `'0`, `'1`, `'x`, and `'z` (`[src/V3Number.cpp:187-203]()`).

Sources: [src/V3Number.cpp:100-393](), [src/V3Number.h:474-532]()

---

## Arithmetic and Bitwise Operations

Operations are executed in-place on target `V3Number` instances. Strict assertions (`NUM_ASSERT_OP_ARGS1`, etc.) prevent aliasing the destination object with source arguments (`[src/V3Number.cpp:33-44]()`).

### X/Z Propagation

Bitwise logic routines like `opAnd` (`[src/V3Number.cpp:1439]()`) and `opOr` (`[src/V3Number.cpp:1464]()`) evaluate 4-state truth tables where unknown bits (`X`/`Z`) propagate unless masked by dominant logic (e.g., `0 & X = 0`).

### Wide Arithmetic Implementation

For values exceeding 64 bits, multi-word arithmetic algorithms are invoked:
- **Multiplication**: Implemented in `opMul` (`[src/V3Number.cpp:1983]()`) using nested word loops.
- **Division**: Implemented in `opDiv` (`[src/V3Number.cpp:2100]()`) utilizing multi-precision division algorithms.
- **Optimizations**: Wide four-state constant operations are heavily optimized for performance in `V3Number` (`Changes` line 90).

Sources: [src/V3Number.cpp:33-59](), [src/V3Number.cpp:1439-2231]()

---

## Type Conversions and Code Emission

```mermaid
graph TB
    subgraph "V3NumberExecutionPipeline"
        Create["V3Number::create: [src/V3Number.cpp:133]"]
        Ops["V3Number::opAnd / opMul / opDiv: [src/V3Number.cpp:1439]"]
        Conv["V3Number::toUInt / toDouble: [src/V3Number.cpp:1016]"]
        Emit["V3Number::emitC: [src/V3Number.cpp:883]"]
    end
    
    Create --> Ops
    Ops --> Conv
    Conv --> Emit
```

`V3Number` includes conversion routines to bridge internal representations with C++ primitives:
- `toUInt()`: Extracts a 32-bit unsigned integer from a `LOGIC` number (`[src/V3Number.cpp:1016]()`).
- `toUQuad()`: Extracts a 64-bit unsigned integer (`[src/V3Number.cpp:1037]()`).
- `toDouble()`: Returns the floating-point value for `DOUBLE` types (`[src/V3Number.cpp:1068]()`).
- `toString()`: Generates string equivalents (`[src/V3Number.cpp:1079]()`).

The `emitC` method translates `V3Number` constants directly into C++ literals or `VlWide` array initializations for generated simulation models (`[src/V3Number.cpp:883-942]()`).

Sources: [src/V3Number.cpp:883-1096](), [src/V3Number.cpp:2440-2518]()

---

## Error Handling

Errors during constant evaluation or number parsing report back through `v3errorEnd` and `v3errorEndFatal`, leveraging associated `AstNode` (`m_nodep`) or `FileLine` (`m_fileline`) metadata to pinpoint source code locations (`[src/V3Number.cpp:77-94]`, `[src/V3Number.h:356-358]()`).

Sources: [src/V3Number.cpp:75-94](), [src/V3Number.h:350-365]()

---

# Page: Error Handling System

# Error Handling System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [Makefile.in](Makefile.in)
- [bin/verilator](bin/verilator)
- [configure.ac](configure.ac)
- [docs/guide/exe_verilator.rst](docs/guide/exe_verilator.rst)
- [docs/guide/install-cmake.rst](docs/guide/install-cmake.rst)
- [docs/guide/warnings.rst](docs/guide/warnings.rst)
- [include/verilated.mk.in](include/verilated.mk.in)
- [nodist/fuzzer/actual_fail](nodist/fuzzer/actual_fail)
- [nodist/fuzzer/generate_dictionary](nodist/fuzzer/generate_dictionary)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/Makefile.in](src/Makefile.in)
- [src/Makefile_obj.in](src/Makefile_obj.in)
- [src/V3EmitMk.cpp](src/V3EmitMk.cpp)
- [src/V3Error.cpp](src/V3Error.cpp)
- [src/V3Error.h](src/V3Error.h)
- [src/V3FileLine.cpp](src/V3FileLine.cpp)
- [src/V3FileLine.h](src/V3FileLine.h)
- [src/V3Global.cpp](src/V3Global.cpp)
- [src/V3Global.h](src/V3Global.h)
- [src/V3Options.cpp](src/V3Options.cpp)
- [src/V3Options.h](src/V3Options.h)
- [src/Verilator.cpp](src/Verilator.cpp)
- [src/config_package.h.in](src/config_package.h.in)
- [src/config_rev](src/config_rev)
- [test_regress/Makefile_obj](test_regress/Makefile_obj)
- [test_regress/t/t_assignment_array_size_bad.out](test_regress/t/t_assignment_array_size_bad.out)
- [test_regress/t/t_assignment_array_size_bad.py](test_regress/t/t_assignment_array_size_bad.py)
- [test_regress/t/t_assignment_array_size_bad.v](test_regress/t/t_assignment_array_size_bad.v)
- [test_regress/t/t_assignment_compatibility_bad.out](test_regress/t/t_assignment_compatibility_bad.out)
- [test_regress/t/t_assignment_compatibility_bad.py](test_regress/t/t_assignment_compatibility_bad.py)
- [test_regress/t/t_assignment_compatibility_bad.v](test_regress/t/t_assignment_compatibility_bad.v)
- [test_regress/t/t_assignment_pin_bad.out](test_regress/t/t_assignment_pin_bad.out)
- [test_regress/t/t_assignment_pin_bad.py](test_regress/t/t_assignment_pin_bad.py)
- [test_regress/t/t_assignment_pin_bad.v](test_regress/t/t_assignment_pin_bad.v)
- [test_regress/t/t_concat_string.py](test_regress/t/t_concat_string.py)
- [test_regress/t/t_const_number_unsized_parse.py](test_regress/t/t_const_number_unsized_parse.py)
- [test_regress/t/t_const_slicesel_bad.out](test_regress/t/t_const_slicesel_bad.out)
- [test_regress/t/t_delay.v](test_regress/t/t_delay.v)
- [test_regress/t/t_delay_stmtdly_bad.out](test_regress/t/t_delay_stmtdly_bad.out)
- [test_regress/t/t_dist_warn_coverage.py](test_regress/t/t_dist_warn_coverage.py)
- [test_regress/t/t_dpi_unpack_bad.out](test_regress/t/t_dpi_unpack_bad.out)
- [test_regress/t/t_flag_make_cmake_pch.py](test_regress/t/t_flag_make_cmake_pch.py)
- [test_regress/t/t_flag_werror_bad1.out](test_regress/t/t_flag_werror_bad1.out)
- [test_regress/t/t_flag_werror_bad2.out](test_regress/t/t_flag_werror_bad2.out)
- [test_regress/t/t_flag_wfatal.out](test_regress/t/t_flag_wfatal.out)
- [test_regress/t/t_fourstate_assign.py](test_regress/t/t_fourstate_assign.py)
- [test_regress/t/t_fourstate_assign.v](test_regress/t/t_fourstate_assign.v)
- [test_regress/t/t_fourstate_assign_bad.out](test_regress/t/t_fourstate_assign_bad.out)
- [test_regress/t/t_fourstate_assign_bad.py](test_regress/t/t_fourstate_assign_bad.py)
- [test_regress/t/t_fourstate_assign_bad.v](test_regress/t/t_fourstate_assign_bad.v)
- [test_regress/t/t_func_bad_width.out](test_regress/t/t_func_bad_width.out)
- [test_regress/t/t_gantt_numa_default_threads.cpp](test_regress/t/t_gantt_numa_default_threads.cpp)
- [test_regress/t/t_gantt_numa_default_threads.py](test_regress/t/t_gantt_numa_default_threads.py)
- [test_regress/t/t_inst_overwide_bad.out](test_regress/t/t_inst_overwide_bad.out)
- [test_regress/t/t_interface_array_size_bad.out](test_regress/t/t_interface_array_size_bad.out)
- [test_regress/t/t_lint_once_bad.out](test_regress/t/t_lint_once_bad.out)
- [test_regress/t/t_lint_repeat_bad.out](test_regress/t/t_lint_repeat_bad.out)
- [test_regress/t/t_lint_restore_bad.out](test_regress/t/t_lint_restore_bad.out)
- [test_regress/t/t_lint_unused_bad.out](test_regress/t/t_lint_unused_bad.out)
- [test_regress/t/t_lint_unused_bad.v](test_regress/t/t_lint_unused_bad.v)
- [test_regress/t/t_lint_unused_iface_bad.out](test_regress/t/t_lint_unused_iface_bad.out)
- [test_regress/t/t_mem_slice_bad.out](test_regress/t/t_mem_slice_bad.out)
- [test_regress/t/t_recursive_module_bug.v](test_regress/t/t_recursive_module_bug.v)

</details>



## Purpose and Scope

The Error Handling System provides compile-time error reporting, warnings, and informational diagnostics during Verilator compilation. It tracks source locations via `FileLine` [src/V3FileLine.h:185-435](), categorizes diagnostic messages via `V3ErrorCode` [src/V3Error.h:43-361](), manages warning suppression rules across command-line options, metacomments, and control files, and formats output for users and SARIF diagnostic generation.

This page documents the core architecture of `V3Error`, `V3ErrorCode`, `FileLine`, and message formatting. For user-facing warning codes and suppression guides, consult [docs/guide/warnings.rst](). For AST node definitions, see [2.3]().

Sources: [src/V3Error.h:1-790](), [src/V3FileLine.h:1-435]()

## Core Architecture

The error handling system centers around several key classes responsible for thread-safe diagnostic reporting, location tracking, and error management:

Title: Error Handling System Class Relationships
```mermaid
graph TB
    subgraph "Public Interface Classes"
        V3Error["V3Error<br/>(Class defined in src/V3Error.h)"]
        Macros["Macros:<br/>v3warn, v3error, v3fatal<br/>UINFO, UASSERT"]
    end
    
    subgraph "Thread-Safe State Management"
        V3ErrorGuarded["V3ErrorGuarded<br/>(Class defined in src/V3Error.h)"]
        Mutex["V3RecursiveMutex<br/>(Class defined in src/V3Mutex.h)"]
    end
    
    subgraph "Message and Code Representation"
        VErrorMessage["VErrorMessage<br/>(Class defined in src/V3Error.h)"]
        V3ErrorCode["V3ErrorCode<br/>(Class defined in src/V3Error.h)"]
    end
    
    subgraph "Source Location Management"
        FileLine["FileLine<br/>(Class defined in src/V3FileLine.h)"]
        FileLineSingleton["FileLineSingleton<br/>(Class defined in src/V3FileLine.cpp)"]
        VFileContent["VFileContent<br/>(Class defined in src/V3FileLine.h)"]
    end
    
    subgraph "Suppression Subsystem"
        VErrorBitSet["VErrorBitSet<br/>(Class defined in src/V3Error.h)"]
        MsgEnBitSet["MsgEnBitSet<br/>(Class defined in src/V3FileLine.h)"]
    end
    
    Macros --> V3Error
    V3Error --> V3ErrorGuarded
    V3ErrorGuarded --> Mutex
    V3ErrorGuarded --> VErrorMessage
    VErrorMessage --> V3ErrorCode
    VErrorMessage --> FileLine
    FileLine --> FileLineSingleton
    FileLine --> VFileContent
    FileLine --> MsgEnBitSet
    MsgEnBitSet --> VErrorBitSet
    FileLineSingleton --> MsgEnBitSet
```

**Class Responsibilities:**
- `V3Error`: Static interface class providing thread-safe access to error reporting routines invoked via macros like `v3warn()` and `v3error()` [src/V3Error.h:581-633]().
- `V3ErrorGuarded`: Internal state container managing error counts, message deduplication, and active error generation state, guarded by a `V3RecursiveMutex` [src/V3Error.h:439-534]().
- `V3ErrorCode`: Enumeration type defining error and warning identifiers, along with static classification helpers [src/V3Error.h:43-361]().
- `FileLine`: Associates source file positions (file, line, column) with AST nodes and diagnostics [src/V3FileLine.h:185-435]().
- `VFileContent`: Manages cached source file lines for diagnostic printing [src/V3FileLine.h:159-181]().

Sources: [src/V3Error.h:38-667](), [src/V3FileLine.h:39-435]()

## Error Code Enumeration

`V3ErrorCode` defines over 100 distinct codes categorized by severity, lint properties, and style rules:

Title: V3ErrorCode Categorization and Severity Architecture
```mermaid
graph LR
    V3ErrorCode["V3ErrorCode<br/>(Enum defined in src/V3Error.h)"]
    
    subgraph "Severity Classification"
        Fatal["EC_FATAL<br/>EC_FATALMANY<br/>EC_FATALSRC"]
        HardError["EC_ERROR<br/>E_* codes<br/>(hardError)"]
        Warning["Warning codes<br/>(suppressible)"]
        Info["EC_INFO<br/>USERINFO"]
    end
    
    subgraph "Lint and Style Flags"
        Lint["lintError()<br/>(WIDTH, IMPLICIT)"]
        Style["styleError()<br/>(DECLFILENAME)"]
        Pretend["pretendError()<br/>(-Werror)"]
    end
    
    V3ErrorCode --> Fatal
    V3ErrorCode --> HardError
    V3ErrorCode --> Warning
    V3ErrorCode --> Info
    
    Warning --> Lint
    Warning --> Style
    Warning --> Pretend
```

**Key Error Code Categories:**

| Category | Method | Description | Examples |
|----------|--------|-------------|----------|
| Hard Errors | `hardError()` | Non-suppressible compile errors | `EC_ERROR`, `E_CONSTWRITTEN`, `E_LIFETIME` [src/V3Error.h:64-70]() |
| Lint Warnings | `lintError()` | Code quality and semantic checks | `WIDTH`, `IMPLICIT`, `CMPCONST` [src/V3Error.h:75-230]() |
| Style Warnings | `styleError()` | Coding standard adherence | `DECLFILENAME`, `DEFPARAM`, `MISINDENT` [src/V3Error.h:100-130]() |
| Fatal | `severityFatal()` | Immediate compilation termination | `EC_FATAL`, `EC_FATALMANY`, `EC_FATALSRC` [src/V3Error.h:49-52]() |

Sources: [src/V3Error.h:43-361](), [src/V3Error.cpp:40-60]()

## Source Location Tracking

The `FileLine` class tracks source locations while optimizing memory usage across millions of AST nodes:

Title: FileLine Interning and Source Location Dataflow
```mermaid
graph TB
    subgraph "AST Representation"
        AstNode["AstNode<br/>(Class defined in src/V3Ast.h)"]
    end
    
    subgraph "Location Structs"
        FileLine["FileLine<br/>(Class defined in src/V3FileLine.h)"]
    end
    
    subgraph "Interning Singletons"
        FileLineSingleton["FileLineSingleton<br/>(Class defined in src/V3FileLine.cpp)"]
    end
    
    subgraph "Source Buffers"
        VFileContent["VFileContent<br/>(Class defined in src/V3FileLine.h)"]
    end
    
    AstNode --> FileLine
    FileLine --> FileLineSingleton
    FileLine --> VFileContent
```

- **Filename Interning**: Filename strings are mapped to compact integer indices (`fileNameIdx_t`) via `FileLineSingleton` [src/V3FileLine.cpp:66-78]().
- **Message Enable Interning**: Warning enable states are interned via `msgEnSetIdx_t` to avoid redundant storage [src/V3FileLine.cpp:99-125]().
- **Source Buffers**: `VFileContent` maintains reference-counted source text lines for snippet printing [src/V3FileLine.h:159-181](), [src/V3FileLine.cpp:166-215]().

Sources: [src/V3FileLine.h:185-435](), [src/V3FileLine.cpp:44-162]()

## Message Suppression System

Warnings can be suppressed globally, via source metacomments, or through external control files:

- **CODE subset**: Controlled by command-line flags (e.g., `-Wno-WIDTH`) and in-code `lint_off`/`lint_on` metacomments [docs/guide/warnings.rst:10-37]().
- **CTRL subset**: Controlled by external Verilator control files (`.vlt`) [docs/guide/warnings.rst:39-47]().

A warning is emitted only if enabled in both subsets: `enabled(code) = m_codeEn.test(code) && m_ctrlEn.test(code)` [src/V3FileLine.h:106]().

Sources: [src/V3FileLine.h:51-156](), [src/V3FileLine.cpp:315-395](), [docs/guide/warnings.rst:8-51]()

## Message Construction, Formatting, and SARIF Output

Diagnostics are constructed incrementally using stream operators and finalized via `V3Error` static routines:

- `v3warn(code, msg)`: Emits a warning if enabled [src/V3Error.h:686]().
- `v3error(msg)`: Emits a hard error [src/V3Error.h:690]().
- `v3fatal(msg)`: Emits a fatal error and terminates execution [src/V3Error.h:696]().
- `v3fatalSrc(msg)`: Emits an internal source error including C++ file location [src/V3Error.h:702]().

Duplicate messages are suppressed by tracking previously emitted warnings in `m_messages` [src/V3Error.cpp:175](). In addition to human-readable console outputs adhering to regular expression patterns defined in [docs/guide/warnings.rst](), diagnostics can be exported in SARIF format using `--diagnostics-sarif` [docs/guide/warnings.rst:74-76]().

Sources: [src/V3Error.cpp:127-297](), [src/V3Error.h:638-672](), [src/V3FileLine.cpp:397-450](), [docs/guide/warnings.rst:53-78]()

## Thread Safety Architecture

Verilator supports multithreaded compilation passes by protecting error state using a recursive mutex:

- `V3RecursiveMutex`: Protects mutable fields inside `V3ErrorGuarded` [src/V3Error.h:439]().
- Clang thread safety annotations (e.g., `VL_REQUIRES(m_mutex)`) enforce correct locking at compile time [src/V3Error.cpp:116-125]().

Sources: [src/V3Error.h:439-534](), [src/V3Error.cpp:381-392]()

## Debug and Assertion Macros

Development and runtime assertions use specialized macros:
- `UINFO(level, msg)`: Emits conditional debug logging when `debug() >= level` [src/V3Error.h:716]().
- `UASSERT(cond, msg)`: Evaluates a condition and triggers `v3fatalSrc()` upon failure [src/V3Error.h:742]().
- `UASSERT_OBJ(cond, obj, msg)`: Includes the `FileLine` source location of an AST node object on failure [src/V3Error.h:744]().

Sources: [src/V3Error.h:705-795]()

---

# Page: Semantic Analysis

# Semantic Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Changes](Changes)
- [include/verilated_funcs.h](include/verilated_funcs.h)
- [include/verilated_types.h](include/verilated_types.h)
- [src/V3Ast.cpp](src/V3Ast.cpp)
- [src/V3Ast.h](src/V3Ast.h)
- [src/V3AstNodeDType.h](src/V3AstNodeDType.h)
- [src/V3AstNodeExpr.h](src/V3AstNodeExpr.h)
- [src/V3AstNodeOther.h](src/V3AstNodeOther.h)
- [src/V3AstNodes.cpp](src/V3AstNodes.cpp)
- [src/V3Const.cpp](src/V3Const.cpp)
- [src/V3EmitCFunc.cpp](src/V3EmitCFunc.cpp)
- [src/V3EmitCFunc.h](src/V3EmitCFunc.h)
- [src/V3LinkDot.cpp](src/V3LinkDot.cpp)
- [src/V3LinkParse.cpp](src/V3LinkParse.cpp)
- [src/V3LinkResolve.cpp](src/V3LinkResolve.cpp)
- [src/V3Number.cpp](src/V3Number.cpp)
- [src/V3Number.h](src/V3Number.h)
- [src/V3Param.cpp](src/V3Param.cpp)
- [src/V3ParseImp.cpp](src/V3ParseImp.cpp)
- [src/V3ParseImp.h](src/V3ParseImp.h)
- [src/V3SymTable.h](src/V3SymTable.h)
- [src/V3Task.cpp](src/V3Task.cpp)
- [src/V3Width.cpp](src/V3Width.cpp)
- [src/verilog.l](src/verilog.l)
- [src/verilog.y](src/verilog.y)

</details>



## Purpose and Scope

Semantic analysis is the second major phase of Verilator compilation, occurring after parsing and before optimization. This phase resolves all names and references, infers data types and widths, expands parameters and generate blocks, and performs type checking. The output is a fully elaborated and typed Abstract Syntax Tree (AST) where all references are resolved and all expressions have known widths and data types.

For information about the initial parsing phase that produces the untyped AST, see [Frontend](#2). For information about the transformation and optimization passes that follow semantic analysis, see [Optimization and Transformation](#4).

Sources: [src/V3LinkDot.cpp:1-51](), [src/V3Width.cpp:1-40]()

## Overview

Semantic analysis in Verilator consists of three major sequential sub-phases, each implemented as one or more passes over the AST:

1. **Linking and Name Resolution** - Builds symbol tables, resolves hierarchical references, and connects module instances.
2. **Width and Type Inference** - Determines bit widths and data types for all expressions.
3. **Parameterization** - Expands parameters and clones parameterized modules.

These phases must execute in strict order because later phases depend on the results of earlier ones. For example, width inference requires that all variable references be resolved first, and parameterization depends on both linking and width analysis to evaluate parameter expressions.

Sources: [src/V3LinkDot.cpp:16-29](), [src/V3Width.cpp:16-40](), [src/V3Param.cpp:16-51]()

### Diagram: Semantic Analysis Pass Sequence
```mermaid
graph TB
    Parser["verilog.y"] --> LinkParse["V3LinkParse"]
    LinkParse --> LinkCells["V3LinkCells"]
    LinkCells --> LinkDot["LinkDotFindVisitor"]
    LinkDot --> Param["V3Param"]
    Param --> Width["WidthVisitor"]
    Width --> NextPass["V3Task"]
```
**Semantic Analysis Pass Sequence**
Sources: [src/V3LinkDot.cpp:16-29](), [src/V3Width.cpp:16-40](), [src/V3Param.cpp:16-51]()

## Linking and Name Resolution

Linking resolves all name references in the design and builds the module hierarchy. This is implemented through multiple passes because references can be forward, backward, or hierarchical, and parameterization can change what names are visible. Key passes include `V3LinkParse`, `V3LinkCells`, `V3LinkDot`, `V3LinkResolve`, `V3LinkLevel`, `V3LinkLValue`, `V3LinkInc`, and `V3LinkJump`, which utilize `V3SymTable` symbol tables (`VSymEnt`) to manage scopes and hierarchical names.

For details, see [Linking and Name Resolution](#3.1).

Sources: [src/V3LinkDot.cpp:1-51]()

### Diagram: Natural Language Space to Code Entity Space for Linking
```mermaid
graph LR
    SystemModule["ModuleInstance"] --> AstCell["AstCell"]
    HierarchicalSignal["SignalReference"] --> AstVarRef["AstVarRef"]
    SymbolTableLookup["SymbolTable"] --> VSymEnt["VSymEnt"]
```
**Natural Language Space to Code Entity Space for Linking**
Sources: [src/V3LinkDot.cpp:52-62]()

## Width and Type Inference

Width analysis determines the bit width and data type of every expression in the design. This is a complex process managed by passes such as `V3Width`, `V3WidthSel`, `V3WidthCommit`, `V3Slice`, and `V3Cast`, implementing two-pass width analysis, type inference, extension/truncation, and conversion node insertion according to SystemVerilog rules.

For details, see [Width and Type Inference](#3.2).

Sources: [src/V3Width.cpp:16-40]()

### Diagram: Natural Language Space to Code Entity Space for Width Analysis
```mermaid
graph LR
    WidthContext["ExpressionContext"] --> WidthVP["WidthVP"]
    ConstantLiteral["NumericLiteral"] --> AstConst["AstConst"]
    TypeInference["WidthVisitor"] --> WidthVisitor["WidthVisitor"]
```
**Natural Language Space to Code Entity Space for Width Analysis**
Sources: [src/V3Width.cpp:16-40](), [src/V3Width.cpp:166-169]()

## Parameterization

Parameter expansion evaluates parameters, expands generate blocks, and clones modules and classes for different parameter sets using `V3Param` and `ParameterizedHierBlocks`.

For details, see [Parameterization](#3.3).

Sources: [src/V3Param.cpp:16-51](), [src/V3Param.cpp:91-120]()

## Key Semantic Classes

The following table associates the high-level semantic tasks with the primary C++ classes in the `src/` directory.

| Task | Primary Class | Implementation File |
| :--- | :--- | :--- |
| **Name Resolution** | `LinkDotResolveVisitor` | [src/V3LinkDot.cpp:26-29]() |
| **Symbol Management** | `VSymEnt` / `VSymGraph` | [src/V3LinkDot.cpp:52-62]() |
| **Width Inference** | `WidthVisitor` | [src/V3Width.cpp:16-40]() |
| **Parameterization** | `ParameterizedHierBlocks` | [src/V3Param.cpp:91-120]() |

Sources: [src/V3LinkDot.cpp:26-62](), [src/V3Width.cpp:16-40](), [src/V3Param.cpp:91-120]()

---

# Page: Linking and Name Resolution

# Linking and Name Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/V3LinkCells.cpp](src/V3LinkCells.cpp)
- [src/V3LinkDotIfaceCapture.cpp](src/V3LinkDotIfaceCapture.cpp)
- [src/V3LinkDotIfaceCapture.h](src/V3LinkDotIfaceCapture.h)
- [src/V3LinkInc.cpp](src/V3LinkInc.cpp)
- [src/V3LinkJump.cpp](src/V3LinkJump.cpp)
- [src/V3LinkLValue.cpp](src/V3LinkLValue.cpp)
- [src/V3LinkLevel.cpp](src/V3LinkLevel.cpp)
- [src/V3LinkResolve.cpp](src/V3LinkResolve.cpp)
- [test_regress/t/t_iface_capture_debug.py](test_regress/t/t_iface_capture_debug.py)
- [test_regress/t/t_iface_nested_width2.py](test_regress/t/t_iface_nested_width2.py)
- [test_regress/t/t_iface_nested_width2.v](test_regress/t/t_iface_nested_width2.v)
- [test_regress/t/t_paramgraph_comined_iface_stats.py](test_regress/t/t_paramgraph_comined_iface_stats.py)
- [test_regress/t/t_paramgraph_iface_template_nested_stats.py](test_regress/t/t_paramgraph_iface_template_nested_stats.py)
- [test_regress/t/t_paramgraph_nested_iface_typedef_stats.py](test_regress/t/t_paramgraph_nested_iface_typedef_stats.py)

</details>



## Purpose and Scope

The linking and name resolution system resolves all references to modules, variables, functions, and other named entities in the parsed SystemVerilog/Verilog Abstract Syntax Tree (AST). This phase occurs after parsing but before type and width analysis. The system builds symbol tables representing the design hierarchy, resolves cross-references between different parts of the design, and handles parameterization and syntactic lowering. [src/V3LinkDot.cpp:16-29](), [src/V3Width.cpp:1-40]()

The linking system consists of several sequential passes and auxiliary subsystems:
- **`V3LinkParse`**: Initial attribute processing and name tagging on raw parsed AST. [src/V3LinkParse.cpp:1-20]()
- **`V3LinkCells`**: Module instantiation, config processing, and hierarchy graph construction. [src/V3LinkCells.cpp:1-24]()
- **`V3LinkDot`**: Three-pass hierarchical name resolution (`LDS_PRIMARY`, `LDS_PARAMED`, `LDS_SCOPED`). [src/V3LinkDot.cpp:17-29]()
- **`V3LinkResolve`**: Resolves array bases, file types, and senitem temporaries. [src/V3LinkResolve.cpp:16-25]()
- **`V3LinkLevel`**: Sorts modules by hierarchy level and determines timescaling. [src/V3LinkLevel.cpp:16-20]()
- **`V3LinkLValue`**: Propagates `lvalue` attributes on variable references. [src/V3LinkLValue.cpp:16-19]()
- **`V3LinkInc`**: Replaces increment/decrement operators (`++/--`) with temporary variable assignments. [src/V3LinkInc.cpp:16-46]()
- **`V3LinkJump`**: Lowers `return`, `break`, `continue`, and loop structures into `AstJumpBlock` and control jumps. [src/V3LinkJump.cpp:16-30]()
- **Interface Capture (`V3LinkDotIfaceCapture`)**: Captures and retargets interface typedefs and param types across module clones and specializations. [src/V3LinkDotIfaceCapture.h:1-100]()

Sources: [src/V3LinkDot.cpp:1-62](), [src/V3LinkCells.cpp:1-24](), [src/V3LinkResolve.cpp:16-25](), [src/V3LinkLevel.cpp:16-20](), [src/V3LinkInc.cpp:16-46](), [src/V3LinkJump.cpp:16-30](), [src/V3LinkDotIfaceCapture.h:1-100]()

## Symbol Table Architecture

The linking system maintains symbol table structures implemented as hierarchical graphs. Each entry is a `VSymEnt` (Symbol Entry) object. [src/V3SymTable.h:1-100]()

| Symbol Table Entry | Purpose | Code Entity |
|-------------------|---------|-------------|
| `VSymEnt` | Represents a named scope or entity | `class VSymEnt` in `V3SymTable.h` |
| `m_syms` | Design hierarchy with scoped names | `VSymGraph` in `LinkDotState` |
| `m_mods` | Flat module name lookup | `VSymGraph` in `LinkDotState` |

Each `VSymEnt` can contain:
- A pointer to the `AstNode` it represents (module, variable, function, etc.). [src/V3LinkDot.cpp:52-62]()
- Child symbol entries for hierarchical scoping. [src/V3LinkDot.cpp:54-57]()
- A parent pointer for upward name resolution. [src/V3LinkDot.cpp:59-60]()
- A fallback pointer (e.g., from module scope to `$unit` scope). [src/V3LinkDot.cpp:60-61]()

### Hierarchy Construction Diagram
Diagram bridging design namespaces to the `VSymEnt` and `AstNode` codebase identifiers.

```mermaid
graph TD
    ROOT["VSymGraphRoot"]
    UNIT["VSymEntDollarUnit (AstNetlist)"]
    TOPA["VSymEntTopModule (AstNodeModule)"]
    CELLA["VSymEntCellA (AstCell)"]
    CELLAA["VSymEntCellAA (AstCell)"]
    VAR1["Var1 (AstVar)"]
    VAR2["Var2 (AstVar)"]
    FUNC1["FuncF (AstNodeFTask)"]
    
    ROOT --> UNIT
    ROOT --> TOPA
    TOPA --> CELLA
    CELLA --> CELLAA
    CELLA --> VAR1
    CELLAA --> VAR2
    CELLAA --> FUNC1
    
    TOPA -.->|"m_fallbackp"| UNIT
    CELLA -.->|"m_parentp"| TOPA
```

Sources: [src/V3LinkDot.cpp:52-62](), [src/V3SymTable.h:1-100]()

## The Linking Passes and Transformations

Verilator executes a sequence of linking passes to resolve symbols, construct the hierarchy, and lower complex AST expressions into canonical forms.

```mermaid
graph LR
    PARSE["Parsed AST<br/>(verilog.y)"]
    LP["V3LinkParse"]
    LC["V3LinkCells"]
    LD1["V3LinkDot<br/>LDS_PRIMARY"]
    PARAM["V3Param"]
    LD2["V3LinkDot<br/>LDS_PARAMED"]
    LR["V3LinkResolve"]
    LL["V3LinkLevel"]
    LV["V3LinkLValue"]
    LI["V3LinkInc"]
    LJ["V3LinkJump"]
    WIDTH["V3Width"]
    LD3["V3LinkDot<br/>LDS_SCOPED"]
    
    PARSE --> LP --> LC --> LD1 --> PARAM --> LD2 --> LR --> LL --> LV --> LI --> LJ --> WIDTH --> LD3
```

Sources: [src/V3LinkDot.cpp:16-29](), [src/V3LinkCells.cpp:1-24](), [src/V3LinkResolve.cpp:16-25](), [src/V3LinkLevel.cpp:16-20](), [src/V3LinkInc.cpp:16-46](), [src/V3LinkJump.cpp:16-30]()

### V3LinkParse and V3LinkCells
- **`V3LinkParse`**: Performs initial AST attribute gathering and structural normalization immediately following parsing.
- **`V3LinkCells`**: Operates via a top-down traversal (`LinkConfigsVisitor` and `LinkCellsVertex`) to read modules, resolve cell instantiations, and build the `LinkCellsGraph`. It detects unsupported recursive multiple-module instantiations while permitting direct self-recursion [src/V3LinkCells.cpp:19-104]().

Sources: [src/V3LinkCells.cpp:19-104]()

### V3LinkDot (Three-Pass Resolution)
`V3LinkDot` executes in three distinct passes coordinated by `LinkDotState`:
1. **`LDS_PRIMARY`**: Builds initial symbol tables for all modules, inserts `AstVar` and `AstNodeFTask` nodes into scopes, and establishes parent-child hierarchies [src/V3LinkDot.cpp:17-21]().
2. **`LDS_PARAMED`**: Re-resolves references after `V3Param` has cloned and specialized parameterized modules [src/V3LinkDot.cpp:24-25](), [src/V3Param.cpp:16-28]().
3. **`LDS_SCOPED`**: Creates `AstVarScope` nodes representing each variable instantiated at each unique hierarchy scope and resolves final cross-references (`AstVarXRef`) [src/V3LinkDot.cpp:22-28]().

Sources: [src/V3LinkDot.cpp:17-29](), [src/V3Param.cpp:16-28]()

### V3LinkResolve, V3LinkLevel, and V3LinkLValue
- **`V3LinkResolve`**: Traverses the netlist to convert array selections (`SelBit`) into `ArraySel` with base-0 subtraction, convert file operations to `FILE*` types, and wrap non-simple sensitivity items into temporaries [src/V3LinkResolve.cpp:16-25]().
- **`V3LinkLevel`**: Sorts modules by depth level (`modSortByLevel`) and resolves module timescale inheritance and defaults (`timescaling`) [src/V3LinkLevel.cpp:16-20](), [src/V3LinkLevel.cpp:39-157]().
- **`V3LinkLValue`**: Traverses assignments and pin mappings to set `lvalue()` access attributes on `AstNodeVarRef` nodes (`VAccess::WRITE`) [src/V3LinkLValue.cpp:16-19](), [src/V3LinkLValue.cpp:101-132]().

Sources: [src/V3LinkResolve.cpp:16-25](), [src/V3LinkLevel.cpp:16-20](), [src/V3LinkLValue.cpp:16-19]()

### V3LinkInc and V3LinkJump
- **`V3LinkInc`**: Replaces increment/decrement operators (`++/--`) with temporary variable assignments (`__VIncrementX`) or statement-level updates via `LinkIncVisitor` [src/V3LinkInc.cpp:16-46]().
- **`V3LinkJump`**: Transforms `return`, `break`, and `continue` statements into control jumps (`AstJumpBlock`, `AstJumpLabel`, `AstJumpGo`) and manages process queues for `disable` statements [src/V3LinkJump.cpp:16-30]().

Sources: [src/V3LinkInc.cpp:16-46](), [src/V3LinkJump.cpp:16-30]()

## Interface Capture and Parameterization

Interfaces and modports require dedicated capture and resolution logic because interface typedefs and type parameters can be passed through hierarchical instances and specializations [src/V3LinkDotIfaceCapture.h:1-100]().

### Interface Capture Architecture
The subsystem uses `VIfaceCaptureTag` records attached to `AstRefDType` nodes to track cell paths across module clones [src/V3LinkDotIfaceCapture.h:33-44]().

```mermaid
graph TD
    REF["AstRefDType"] --> TAG["VIfaceCaptureTag<br/>(m_cellPath, m_ownerModName)"]
    TAG --> CAPTURE["Capture Phase<br/>(V3LinkDot)"]
    CAPTURE --> PARAM["Parameterization<br/>(V3Param clones module)"]
    PARAM --> RESOLVE["Target Resolution<br/>(finalizeIfaceCapture)"]
    RESOLVE --> TARGET["Resolved AstTypedef / AstParamTypeDType"]
```

Sources: [src/V3LinkDotIfaceCapture.h:1-100](), [src/V3LinkDotIfaceCapture.cpp:1-50]()

## Key Implementation Classes and Matchers

### Resolution Classes
| Class Name | Role | Source File |
|------------|------|-------------|
| `LinkDotResolveVisitor` | Walks AST to resolve dotted references (`AstDot`, `AstVarXRef`) | [src/V3LinkDot.cpp:26-29]() |
| `LinkConfigsVisitor` | Parses and applies configuration design rules | [src/V3LinkCells.cpp:127-148]() |
| `LinkIncVisitor` | Lowers increment/decrement expressions | [src/V3LinkInc.cpp:58-71]() |
| `LinkJumpVisitor` | Lowers jumps, returns, and loops into `AstJumpBlock` | [src/V3LinkJump.cpp:47-76]() |

Sources: [src/V3LinkDot.cpp:26-29](), [src/V3LinkCells.cpp:127-148](), [src/V3LinkInc.cpp:58-71](), [src/V3LinkJump.cpp:47-76]()

---

# Page: Width and Type Inference

# Width and Type Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/V3Cast.cpp](src/V3Cast.cpp)
- [src/V3WidthCommit.cpp](src/V3WidthCommit.cpp)
- [src/V3WidthCommit.h](src/V3WidthCommit.h)
- [src/V3WidthSel.cpp](src/V3WidthSel.cpp)
- [test_regress/t/t_assign_automatic_bad.out](test_regress/t/t_assign_automatic_bad.out)
- [test_regress/t/t_assign_automatic_bad.v](test_regress/t/t_assign_automatic_bad.v)
- [test_regress/t/t_cast.v](test_regress/t/t_cast.v)
- [test_regress/t/t_math_signed5.v](test_regress/t/t_math_signed5.v)
- [test_regress/t/t_randstate_func.v](test_regress/t/t_randstate_func.v)
- [test_regress/t/t_randstate_obj.v](test_regress/t/t_randstate_obj.v)
- [test_regress/t/t_var_const2.v](test_regress/t/t_var_const2.v)
- [test_regress/t/t_var_lifetime_module_bad.out](test_regress/t/t_var_lifetime_module_bad.out)
- [test_regress/t/t_var_lifetime_module_bad.py](test_regress/t/t_var_lifetime_module_bad.py)
- [test_regress/t/t_var_lifetime_module_bad.v](test_regress/t/t_var_lifetime_module_bad.v)

</details>



## Purpose and Scope

The width and type inference system (`V3Width`, `V3WidthSel`, `V3WidthCommit`, `V3Slice`, and `V3Cast`) determines the bit widths, data types, signedness, and casting requirements of all expressions and variables in the Verilog/SystemVerilog Abstract Syntax Tree (AST). This subsystem implements IEEE 1800 rules for expression sizing, signedness propagation, slice normalization, and automatic type conversions. It operates after name resolution ([src/V3LinkDot.cpp:16-29]()) and before parameter expansion ([src/V3Param.cpp:16-46]()).

---

## System Architecture

The width inference pipeline operates in multiple sequential phases, transforming raw parsed expressions into fully sized, type-checked nodes with explicitly injected conversion and casting operators.

### V3Width and Sub-Pass Architecture

```mermaid
graph TB
    subgraph "Input AST"
        AST["Parsed AST<br/>(from V3LinkDot)"]
    end
    
    subgraph "Width and Type Infrastructure"
        VSUB["V3WidthSel<br/>(src/V3WidthSel.cpp)<br/>WidthSelVisitor"]
        VWIDTH["V3Width<br/>(WidthVisitor & WidthVP)"]
        VCOMMIT["V3WidthCommit<br/>(src/V3WidthCommit.cpp)<br/>WidthCommitVisitor"]
        VCAST["V3Cast<br/>(src/V3Cast.cpp)<br/>CastVisitor"]
    end
    
    subgraph "Transformations"
        SEL["Normalize Selects<br/>(SELPLUS/SELMINUS/SELEXTRACT to SEL)"]
        TWO_PASS["Two-Pass Width Analysis<br/>(PRELIM bottom-up, FINAL top-down)"]
        COMMIT["Commit Widths<br/>(Copy width() to widthMin(), cleanup dtypes)"]
        CAST["Insert C++ Casts<br/>(AstCCast, ensureCast, sizeMatters)"]
    end
    
    subgraph "Output"
        SIZEDAST["Fully Sized and Cast-Injected AST"]
    end
    
    AST --> VSUB
    VSUB --> SEL
    SEL --> VWIDTH
    VWIDTH --> TWO_PASS
    TWO_PASS --> VCOMMIT
    VCOMMIT --> COMMIT
    COMMIT --> VCAST
    VCAST --> CAST
    CAST --> SIZEDAST
```

**Sources:** [src/V3WidthSel.cpp:16-25](), [src/V3Width.cpp:16-40](), [src/V3WidthCommit.cpp:45-48](), [src/V3Cast.cpp:16-38]()

---

## Core Data Structures and Code Entities

The subsystem relies on several visitor classes, state parameters, and helper utilities to propagate widths and insert necessary conversion structures.

### Width System Code Entities

```mermaid
classDiagram
    class WidthSelVisitor {
        +checkConstantOrReplace()
        +fromDataArray()
        +newSubNeg()
    }
    
    class WidthVisitor {
        +visit(AstNode*)
        -m_vup: WidthVP*
        -iterateCheck()
    }
    
    class WidthVP {
        -m_dtypep: AstNodeDType*
        -m_stage: Stage
        +dtypep() AstNodeDType*
        +width() int
        +prelim() bool
        +final() bool
    }
    
    class WidthCommitVisitor {
        -m_ftaskp: AstNodeFTask*
        -m_modp: AstNodeModule*
        -editDType()
        -editOneDType()
        -classEncapCheck()
    }
    
    class CastVisitor {
        -insertCast()
        -castSize()
        -ensureCast()
        -ensureLower32Cast()
        +visit(AstNodeUniop*)
        +visit(AstNodeBiop*)
    }
    
    WidthSelVisitor --> WidthVisitor : precedes
    WidthVisitor --> WidthVP : uses
    WidthCommitVisitor --> V3WidthCommit : implements
    CastVisitor --> V3Cast : implements
```

**Sources:** [src/V3WidthSel.cpp:39-45](), [src/V3Width.cpp:93-110](), [src/V3WidthCommit.cpp:48-68](), [src/V3Cast.cpp:49-89]()

---

## Select and Slice Transformations (`V3WidthSel`)

Before primary width analysis, `V3WidthSel` runs a top-down traversal via `WidthSelVisitor` ([src/V3WidthSel.cpp:16-21]()). Its primary responsibilities include normalizing various select syntaxes into standard `AstSel` or `AstArraySel` nodes:
- Replaces `AstSelPlus` and `AstSelMinus` with standard `AstSel` nodes ([src/V3WidthSel.cpp:18]()).
- Replaces `AstSelExtract` with standard `AstSel` nodes ([src/V3WidthSel.cpp:19]()).
- Replaces `AstSelBit` with either `AstSel` or `AstArraySel` depending on whether the target is an unpacked array or a bit vector ([src/V3WidthSel.cpp:20]()).
- Validates constant boundaries and reports illegal bit or array selects via `fromDataForArray` ([src/V3WidthSel.cpp:71-113]()).

**Sources:** [src/V3WidthSel.cpp:16-25](), [src/V3WidthSel.cpp:39-57](), [src/V3WidthSel.cpp:71-113]()

---

## Two-Pass Width Analysis (`V3Width`)

### PRELIM Pass
The preliminary pass traverses the AST bottom-up, computing the natural width of each expression without considering parent context. For example, an unsized decimal constant `'d5` receives a minimum width of 3 bits ([src/V3Width.cpp:24-25]()).

| Operation | Width Rule | Example |
|-----------|------------|---------|
| Constants | Specified or minimum needed | `8'd5` → 8 bits, `'d5` → 3 bits (unsized) |
| Variables | From declaration | `logic [7:0] x` → 8 bits |
| Arithmetic | `max(lhs, rhs)` | `4-bit + 8-bit` → 8 bits |
| Comparison | 1 bit unsigned | `a == b` → 1 bit |
| Concat | Sum of operands | `{a[3:0], b[7:0]}` → 12 bits |

**Sources:** [src/V3Width.cpp:17-28]()

### FINAL Pass
The final pass traverses top-down, applying context requirements. If a child expression width does not match the parent's requirement, Verilator inserts an `AstExtend` (to widen) or an `AstSel` (to extract/narrow) node ([src/V3Width.cpp:32-35]()).

**Sources:** [src/V3Width.cpp:36-39](), [src/V3Width.cpp:112-116]()

---

## Width Committing and Cleanup (`V3WidthCommit`)

Once all widthing and parameterization passes complete, `V3WidthCommit` performs final cleanup across the AST via `WidthCommitVisitor`:
- Copies all calculated `width()` values to `widthMin()`, satisfying assumptions made by constant folding (`V3Const`) ([src/V3WidthCommit.cpp:45-48]()).
- Normalizes and deduplicates data types using `editOneDType` to reduce the total number of distinct `AstNodeDType` instances in the netlist ([src/V3WidthCommit.cpp:88-108]()).
- Removes redundant `$signed` and `$unsigned` cast wrappers now that signedness propagation is fully resolved ([src/V3WidthCommit.cpp:16-21]()).
- Enforces encapsulation checks (`classEncapCheck`) for `local` and `protected` class members and checks for illegal time-controlling statements inside functions ([src/V3WidthCommit.cpp:76-153]()).

**Sources:** [src/V3WidthCommit.cpp:16-21](), [src/V3WidthCommit.cpp:45-108](), [src/V3WidthCommit.cpp:109-153]()

---

## Cast Injection and C++ Type Adaptation (`V3Cast`)

`V3Cast` (`CastVisitor`) runs subsequent to width analysis to insert explicit C++ casts (`AstCCast`) across expression size changes and data type boundaries ([src/V3Cast.cpp:16-22]()).

- **Size-Based Caching (`castSize`)**: Maps arbitrary Verilog bit widths to standard C++ integral types (e.g., `<= 8` to `8`-bit, `<= 16` to `16`-bit, `<= 32` to `uint32_t`, and up to `64`-bit for `VL_QUADSIZE`) ([src/V3Cast.cpp:72-82]()).
- **Cast Insertion (`ensureCast`)**: Checks whether an expression's parent requires a different C++ integer width than the expression currently provides, inserting an `AstCCast` when necessary ([src/V3Cast.cpp:59-89]()).
- **Lower 32-Bit Casting (`ensureLower32Cast`)**: Ensures that upcasting operations from 32-bit to 64-bit preserve proper signedness semantics by inserting intermediate 32-bit casts where comparison or shift operators have nondeterministic signedness ([src/V3Cast.cpp:99-107]()).

**Sources:** [src/V3Cast.cpp:16-38](), [src/V3Cast.cpp:59-97](), [src/V3Cast.cpp:99-107]()

---

## Width Determination Rules and Signedness

### Self-Determined vs Context-Determined
Verilator distinguishes between three determination modes ([src/V3Width.cpp:102-106]()):
1. **SELF**: Self-determined (e.g., shift RHS, concat members).
2. **CONTEXT_DET**: Context-determined (e.g., arithmetic operands where parent width matters).
3. **ASSIGN**: Assignment-like where sign comes from RHS only.

### Signedness Propagation
IEEE 1800 rules implemented in `V3Width`:
- Decimal numbers are signed; based numbers are unsigned unless `'s` prefix is present ([src/V3Width.cpp:42-43]()).
- Comparison results, bit-selects, part-selects, and concatenations are always unsigned ([src/V3Width.cpp:44-46]()).
- If any operand in an arithmetic operation is unsigned, the result is unsigned ([src/V3Width.cpp:49]()).

### Real Number Rules
- If any operand is real, the result is real ([src/V3Width.cpp:56]()).
- Real numbers convert to integers by rounding ([src/V3Width.cpp:53]()).
- Logicals convert reals by comparing against zero ([src/V3Width.cpp:55]()).

**Sources:** [src/V3Width.cpp:41-57]()

---

## Integration with Pipeline

`V3Width` and its companion passes (`V3WidthSel`, `V3WidthCommit`, `V3Cast`) form the core semantic analysis engine following name resolution (`V3LinkDot`) and preceding parameterization and optimization.

### Width Analysis Pipeline Flow

```mermaid
graph LR
    subgraph "Linking"
        LINK["V3LinkDot<br/>(Name Resolution)"]
    end
    
    subgraph "Width Subsystem"
        VSUB["V3WidthSel"] --> VWIDTH["V3Width"]
        VWIDTH --> VCOMMIT["V3WidthCommit"]
        VCOMMIT --> VCAST["V3Cast"]
    end
    
    subgraph "Downstream Passes"
        PARAM["V3Param<br/>(Parameterization)"]
    end
    
    LINK --> VSUB
    VCAST --> PARAM
```

**Sources:** [src/V3LinkDot.cpp:16-29](), [src/V3WidthSel.cpp:16-25](), [src/V3Width.cpp:1-40](), [src/V3WidthCommit.cpp:45-48](), [src/V3Cast.cpp:16-22](), [src/V3Param.cpp:16-46]()

---

# Page: Parameterization

# Parameterization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [Changes](Changes)
- [ci/ci-win-compile.ps1](ci/ci-win-compile.ps1)
- [include/verilated_funcs.h](include/verilated_funcs.h)
- [include/verilated_types.h](include/verilated_types.h)
- [src/V3Ast.cpp](src/V3Ast.cpp)
- [src/V3Ast.h](src/V3Ast.h)
- [src/V3AstNodeDType.h](src/V3AstNodeDType.h)
- [src/V3AstNodeExpr.h](src/V3AstNodeExpr.h)
- [src/V3AstNodeOther.h](src/V3AstNodeOther.h)
- [src/V3AstNodes.cpp](src/V3AstNodes.cpp)
- [src/V3Const.cpp](src/V3Const.cpp)
- [src/V3EmitCFunc.cpp](src/V3EmitCFunc.cpp)
- [src/V3EmitCFunc.h](src/V3EmitCFunc.h)
- [src/V3LinkDot.cpp](src/V3LinkDot.cpp)
- [src/V3LinkParse.cpp](src/V3LinkParse.cpp)
- [src/V3Number.cpp](src/V3Number.cpp)
- [src/V3Number.h](src/V3Number.h)
- [src/V3Param.cpp](src/V3Param.cpp)
- [src/V3ParseImp.cpp](src/V3ParseImp.cpp)
- [src/V3ParseImp.h](src/V3ParseImp.h)
- [src/V3SymTable.h](src/V3SymTable.h)
- [src/V3Task.cpp](src/V3Task.cpp)
- [src/V3Width.cpp](src/V3Width.cpp)
- [src/verilog.l](src/verilog.l)
- [src/verilog.y](src/verilog.y)
- [test_regress/t/t_class_extends_param.v](test_regress/t/t_class_extends_param.v)
- [test_regress/t/t_class_param.v](test_regress/t/t_class_param.v)
- [test_regress/t/t_class_param_mod.v](test_regress/t/t_class_param_mod.v)
- [test_regress/t/t_class_param_pkg.v](test_regress/t/t_class_param_pkg.v)
- [test_regress/t/t_class_param_type.v](test_regress/t/t_class_param_type.v)
- [test_regress/t/t_event_control_prev_name_collision.v](test_regress/t/t_event_control_prev_name_collision.v)
- [test_regress/t/t_lint_top_bad.v](test_regress/t/t_lint_top_bad.v)
- [test_regress/t/t_queue_unknown_sel.v](test_regress/t/t_queue_unknown_sel.v)
- [test_regress/t/t_randomize_method_with_scoping.v](test_regress/t/t_randomize_method_with_scoping.v)
- [test_regress/t/t_select_mul_extend.v](test_regress/t/t_select_mul_extend.v)
- [test_regress/t/t_static_function_in_class.v](test_regress/t/t_static_function_in_class.v)

</details>



## Purpose and Scope

The `V3Param` pass (implemented in `src/V3Param.cpp`) is responsible for elaborating and instantiating parameterized modules, interfaces, and classes within Verilator. Its core responsibilities include evaluating parameter expressions into compile-time constants, cloning module definitions for unique parameter sets, substituting parameter variables with constant values, managing hierarchical parameter overrides, and expanding generate blocks. This transformation bridges raw unparametrized ASTs into fully specialized structures where all widths and types can be precisely resolved by subsequent semantic passes like `V3Width`.

Sources: [src/V3Param.cpp:1-51]()

---

## Parameterization Workflow

The parameterization process executes via a top-down traversal over the module hierarchy starting from top-level modules. For each instantiated cell (`AstCell`), `V3Param` checks whether the cell carries parameter overrides.

```mermaid
graph TB
    START["V3Param::param(AstNetlist*)"]
    INIT["ParameterizedHierBlocks::init()"]
    TOPMOD["Identify top modules"]
    VISITOR["ParamVisitor traversal"]
    
    subgraph "Per AstCell Processing"
        HASPARAMS["Check AstCell::paramsp()"]
        PROCESSOR["Create ParamProcessor"]
        EVALUATE["ParamProcessor::evaluate()"]
        HASH["Compute hash via V3Hasher::uncachedHash()"]
        LOOKUP["Search m_modMap by hash"]
        CLONE["ParamProcessor::makeCloneOf()"]
        SUBSTITUTE["Replace AstVar params with AstConst"]
        RELINK["Update AstCell::modp()"]
    end
    
    RELINKALL["V3LinkCells::link()"]
    COMPLETE["Return to V3Width"]
    
    START --> INIT
    INIT --> TOPMOD
    TOPMOD --> VISITOR
    VISITOR --> HASPARAMS
    HASPARAMS -->|"Has params"| PROCESSOR
    HASPARAMS -->|"No params"| VISITOR
    PROCESSOR --> EVALUATE
    EVALUATE --> HASH
    HASH --> LOOKUP
    LOOKUP -->|"Cache miss"| CLONE
    LOOKUP -->|"Cache hit"| RELINK
    CLONE --> SUBSTITUTE
    SUBSTITUTE --> RELINK
    RELINK --> VISITOR
    VISITOR -->|"More cells"| VISITOR
    VISITOR -->|"Complete"| RELINKALL
    RELINKALL --> COMPLETE
```
*Figure: Control flow of the `V3Param` pass from initial netlist entry through `ParamProcessor` evaluation, cloning, and cache lookup.*

Sources: [src/V3Param.cpp:16-51](), [src/V3Param.cpp:119-145]()

---

## Key Data Structures

The parameterization engine centers around several classes that coordinate state, parameter values, module definitions, and name mangling.

```mermaid
classDiagram
    class ParameterizedHierBlocks {
        -HierBlockOptsByOrigName m_hierBlockOptsByOrigName
        -HierBlockModMap m_hierBlockMod
        -map<const V3HierarchicalBlockOption*, ParamConstMap> m_hierParams
        -map<const string, GParamsMap> m_modParams
        +ParameterizedHierBlocks(V3HierBlockOptSet, AstNetlist*)
    }
    
    class ParamProcessor {
        -AstNodeModule* m_modp
        -ModuleParamList m_params
        -InterfaceRefList m_ifaceParams
        -bool m_longId
        +evaluate(AstCell*)
        +makeCloneOf(AstNodeModule*) AstNodeModule*
    }
    
    class V3Param {
        -VDouble0 m_statParamHashed
        -ParameterizedHierBlocks m_hierBlocks
        -ModuleMap m_modMap
        +param(AstNetlist*)
    }
    
    class ModInfo {
        +AstNodeModule* m_modp
        +string m_origName
        +int m_origLevel
    }
    
    ParameterizedHierBlocks --> ParamProcessor : "provides hier params"
    V3Param --> ParameterizedHierBlocks : "uses"
    V3Param --> ParamProcessor : "creates per cell"
    V3Param --> ModInfo : "tracks in m_modMap"
    ParamProcessor --> ModInfo : "updates"
```
*Figure: Class architecture mapping `V3Param`, `ParameterizedHierBlocks`, `ParamProcessor`, and `ModInfo`.*

Sources: [src/V3Param.cpp:77-150](), [src/V3Param.cpp:152-380](), [src/V3Param.cpp:506-640]()

---

## Parameter Evaluation

Parameter expressions must resolve to compile-time constants before cloning takes place. The evaluation subsystem leverages width analysis, constant folding, and emulation.

```mermaid
graph TB
    VARP["AstVar node with isParam()==true"]
    INITEXPR["valuep() initialization expression"]
    
    subgraph "EvaluationPipeline"
        WIDTH["V3Width::widthParamsEdit()"]
        CONST["V3Const::constifyParamsEdit()"]
        SIMULATE["V3Simulate::mainTableEmulate()"]
        CHECK["VN_IS(result, Const)"]
    end
    
    RESULT["AstConst result"]
    ERROR["Error: non-constant parameter"]
    
    VARP --> INITEXPR
    INITEXPR --> WIDTH
    WIDTH --> CONST
    CONST --> SIMULATE
    SIMULATE --> CHECK
    CHECK -->|"Is AstConst"| RESULT
    CHECK -->|"Not constant"| ERROR
    
    RESULT --> STORE["Store in m_params"]
```
*Figure: Sequence of evaluation steps performed by `ParamProcessor::evaluate()`.*

Sources: [src/V3Param.cpp:252-450](), [src/V3Width.cpp:1-168](), [src/V3Const.cpp:16-21]()

---

## Module Cloning and Name Mangling

When a unique parameter set is identified for a module instance, `ParamProcessor::makeCloneOf()` clones the base `AstNodeModule` and assigns a mangled name encoding the parameter values.

```mermaid
graph TB
    ORIG["Original AstNodeModule"]
    CLONE["AstNode::cloneTree(false)"]
    
    subgraph "PostCloneSteps"
        RENAME["newmodp->name(mangledName)"]
        ITERATE["Iterate parameters"]
        REPLACE["varp->replaceWith(constp)"]
        IFACES["visitIfaceRefDType()"]
        CELLS["Nested AstCell remain"]
    end
    
    INSERT["netlistp->addModulep(newmodp)"]
    CACHE["m_modMap.insert({origName, ModInfo})"]
    
    ORIG --> CLONE
    CLONE --> RENAME
    RENAME --> ITERATE
    ITERATE --> REPLACE
    REPLACE --> IFACES
    IFACES --> CELLS
    CELLS --> INSERT
    INSERT --> CACHE
```
*Figure: Workflow inside `ParamProcessor::makeCloneOf()`.*

Sources: [src/V3Param.cpp:450-620](), [src/V3Ast.cpp:137-174]()

---

## Parameter Caching

To avoid duplicate clones of identical parameterizations, `ParamVisitor` maintains `m_modMap`, a multimap caching parameterized modules based on deterministic hashing.

```mermaid
graph TB
    CELL["AstCell with paramsp()"]
    EVAL["Evaluate parameters"]
    HASH["V3Hasher::uncachedHash()"]
    
    subgraph "CacheLookup"
        MODMAP["m_modMap.equal_range(origName)"]
        ITERATE["Iterate ModInfo entries"]
        COMPARE["Compare ModInfo::m_hash"]
    end
    
    HIT["Cache hit: Use ModInfo::m_modp"]
    MISS["Cache miss: Call makeCloneOf()"]
    RELINK["cellp->modp(modp)"]
    
    CELL --> EVAL
    EVAL --> HASH
    HASH --> MODMAP
    MODMAP --> ITERATE
    ITERATE --> COMPARE
    COMPARE -->|"Hash match"| HIT
    COMPARE -->|"No match"| MISS
    HIT --> RELINK
    MISS --> RELINK
```
*Figure: Cache lookup algorithm in `ParamVisitor`.*

Sources: [src/V3Param.cpp:620-780]()

---

## Hierarchical Parameters and Command-Line Overrides

Hierarchical block options (`--hierarchical-block`) and command-line `-G` parameters are processed prior to design hierarchy traversal.

- `ParameterizedHierBlocks` parses hierarchical block specifications and stores them in `m_hierParams` [src/V3Param.cpp:119-145]().
- Top-level parameter overrides specified via `-Gname=value` are parsed and stored in option structures, overriding default parameter initializers during `V3Param::param()` execution [src/V3Param.cpp:152-220]().

Sources: [src/V3Param.cpp:119-220]()

---

## Interface Parameterization

Interfaces introduce complex parameter propagation since interface ports affect data types across multiple modules.

- `AstIfaceRefDType` nodes represent interface references in port declarations [src/V3Param.cpp:782-860]().
- `ParamProcessor::visitIfaceRefDType()` updates interface references when interface modules are parameterized [src/V3Param.cpp:782-860]().
- Pin connections (`AstPin`) are cleaned up and re-linked via `cellPinCleanup()` to point to variables within the newly specialized module [src/V3Param.cpp:782-860]().

Sources: [src/V3Param.cpp:782-860](), [src/V3LinkDot.cpp:30-50]()

---

## Integration with Compiler Pipeline

`V3Param` executes between initial linking (`V3LinkDot` PRIMARY pass) and width inference (`V3Width`).

```mermaid
graph LR
    PARSE["V3Parse"]
    LINKPARSE["V3LinkParse"]
    LINKCELLS["V3LinkCells"]
    LINKDOT1["V3LinkDot PRIMARY"]
    PARAM["V3Param"]
    LINKDOT2["V3LinkDot PARAMED"]
    WIDTH["V3Width PRELIM+FINAL"]
    LINKDOT3["V3LinkDot SCOPED"]
    
    PARSE --> LINKPARSE
    LINKPARSE --> LINKCELLS
    LINKCELLS --> LINKDOT1
    LINKDOT1 --> PARAM
    PARAM --> LINKDOT2
    LINKDOT2 --> WIDTH
    WIDTH --> LINKDOT3
    
    PARAM -.uses.-> CONST["V3Const"]
    PARAM -.uses.-> SIMULATE["V3Simulate"]
    PARAM -.uses.-> WIDTHPARAMS["V3Width::widthParamsEdit()"]
```
*Figure: Position of `V3Param` within the Verilator compilation pipeline.*

Sources: [src/V3Param.cpp:1-79](), [src/V3LinkDot.cpp:1-50]()

---

## Error Handling and Diagnostics

`V3Param` generates diagnostics for common parameterization failures:
- Non-constant parameter expressions report errors during constant emulation (`V3Simulate`).
- Hierarchical parameter conflicts are tracked and reported via `ParameterizedHierBlocks::init()` [src/V3Param.cpp:119-145]().
- Missing parameters without default values trigger `PARAMNODEFAULT` errors in `ParamProcessor::evaluate()`.

Sources: [src/V3Param.cpp:1-80](), [src/V3Param.cpp:119-145]()

---

# Page: Optimization and Transformation

# Optimization and Transformation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/V3Active.cpp](src/V3Active.cpp)
- [src/V3Case.cpp](src/V3Case.cpp)
- [src/V3Clock.cpp](src/V3Clock.cpp)
- [src/V3Coverage.cpp](src/V3Coverage.cpp)
- [src/V3Delayed.cpp](src/V3Delayed.cpp)
- [src/V3Depth.cpp](src/V3Depth.cpp)
- [src/V3DepthBlock.cpp](src/V3DepthBlock.cpp)
- [src/V3Descope.cpp](src/V3Descope.cpp)
- [src/V3Dfg.cpp](src/V3Dfg.cpp)
- [src/V3Dfg.h](src/V3Dfg.h)
- [src/V3DfgAstToDfg.cpp](src/V3DfgAstToDfg.cpp)
- [src/V3DfgBreakCycles.cpp](src/V3DfgBreakCycles.cpp)
- [src/V3DfgCache.h](src/V3DfgCache.h)
- [src/V3DfgContext.h](src/V3DfgContext.h)
- [src/V3DfgCse.cpp](src/V3DfgCse.cpp)
- [src/V3DfgDataType.h](src/V3DfgDataType.h)
- [src/V3DfgDfgToAst.cpp](src/V3DfgDfgToAst.cpp)
- [src/V3DfgOptimizer.cpp](src/V3DfgOptimizer.cpp)
- [src/V3DfgPasses.cpp](src/V3DfgPasses.cpp)
- [src/V3DfgPasses.h](src/V3DfgPasses.h)
- [src/V3DfgPeephole.cpp](src/V3DfgPeephole.cpp)
- [src/V3DfgPeepholePatterns.h](src/V3DfgPeepholePatterns.h)
- [src/V3DfgRegularize.cpp](src/V3DfgRegularize.cpp)
- [src/V3DfgSynthesize.cpp](src/V3DfgSynthesize.cpp)
- [src/V3DfgVertices.h](src/V3DfgVertices.h)
- [src/V3Expand.cpp](src/V3Expand.cpp)
- [src/V3Gate.cpp](src/V3Gate.cpp)
- [src/V3Graph.cpp](src/V3Graph.cpp)
- [src/V3Graph.h](src/V3Graph.h)
- [src/V3GraphAcyc.cpp](src/V3GraphAcyc.cpp)
- [src/V3GraphAlg.cpp](src/V3GraphAlg.cpp)
- [src/V3Inline.cpp](src/V3Inline.cpp)
- [src/V3Inst.cpp](src/V3Inst.cpp)
- [src/V3Order.cpp](src/V3Order.cpp)
- [src/V3OrderGraph.h](src/V3OrderGraph.h)
- [src/V3Premit.cpp](src/V3Premit.cpp)
- [src/V3Scope.cpp](src/V3Scope.cpp)
- [src/V3Simulate.h](src/V3Simulate.h)
- [src/V3Slice.cpp](src/V3Slice.cpp)
- [src/V3Subst.cpp](src/V3Subst.cpp)
- [src/V3Table.cpp](src/V3Table.cpp)
- [src/V3Trace.cpp](src/V3Trace.cpp)
- [src/V3TraceDecl.cpp](src/V3TraceDecl.cpp)
- [src/V3Tristate.cpp](src/V3Tristate.cpp)
- [src/V3Unknown.cpp](src/V3Unknown.cpp)
- [test_regress/t/t_dfg_break_cycles.py](test_regress/t/t_dfg_break_cycles.py)
- [test_regress/t/t_dfg_break_cycles.v](test_regress/t/t_dfg_break_cycles.v)
- [test_regress/t/t_dfg_peephole.py](test_regress/t/t_dfg_peephole.py)
- [test_regress/t/t_dfg_peephole.v](test_regress/t/t_dfg_peephole.v)
- [test_regress/t/t_dfg_true_cycle_bad.out](test_regress/t/t_dfg_true_cycle_bad.out)
- [test_regress/t/t_opt_const.py](test_regress/t/t_opt_const.py)
- [test_regress/t/t_opt_const_dfg.py](test_regress/t/t_opt_const_dfg.py)

</details>



## Purpose and Scope

This section documents the middle-end transformation pipeline that optimizes and restructures the Abstract Syntax Tree (AST) after semantic analysis and before code generation. These transformations convert high-level Verilog constructs into forms suitable for efficient C++ emission, performing constant folding, gate-level simplification, function inlining, structural rewrites, and expression management.

For details on transformation pass architecture, statistics, and control-flow utilities, see [Transformation Pass Architecture](#4.1). For earlier semantic analysis, see [Semantic Analysis](#3). For later scheduling and code generation phases, see [Advanced Features](#5) and [Code Generation](#6).

Sources: [src/V3Task.cpp:16-24](), [src/V3Gate.cpp:16-22](), [src/V3Order.cpp:16-71]()

---

## Transformation Pass Overview

### Pass Execution Model

Verilator's middle-end executes a sequential pipeline of optimization passes on the AST. Each pass traverses the tree using the `VNVisitor` pattern, modifying nodes in place or replacing subtrees.

**Key characteristics:**
- **Single-threaded execution**: Passes execute single-threaded via `VL_MT_DISABLED_CODE_UNIT` [src/V3Tristate.cpp:120](), [src/V3Order.cpp:74]()
- **In-place modification**: Passes directly manipulate AST structures rather than building parallel trees
- **Node state tracking**: Temporary pass-local state is stored using node user fields (e.g., `user1()`, `user2()`) [src/V3Simulate.h:84-88](), [src/V3Gate.cpp:151-153]()
- **Graph-based analysis**: Complex passes build auxiliary dependency graphs using `V3Graph` [src/V3Tristate.cpp:125](), [src/V3Order.cpp:111]()

For details on visitor patterns, pass ordering dependencies, statistics collection via `V3Stats`, and control-flow graph utilities (`V3Cfg`), see [Transformation Pass Architecture](#4.1).

Title: Middle-End Pass Pipeline Overview
```mermaid
graph TB
    subgraph "Constant and Simulation"
        CONST["V3Const"]
        SIM["V3Simulate"]
        UNKNOWN["V3Unknown"]
    end
    
    subgraph "Structural Elaboration"
        TASK["V3Task"]
        INST["V3Inst"]
        SCOPE["V3Scope"]
        INLINE["V3Inline"]
        CLS["V3Class"]
    end
    
    subgraph "Gate and Dataflow Optimization"
        GATE["V3Gate"]
        DFG["V3Dfg Subsystem"]
        TRISTATE["V3Tristate"]
        ACTIVE["V3Active"]
        DELAYED["V3Delayed"]
    end
    
    subgraph "Expression & Logic Management"
        PREMIT["V3Premit"]
        EXPAND["V3Expand"]
        ORDER["V3Order"]
        DEPTH["V3Depth"]
    end
    
    CONST --> SIM
    SIM --> TASK
    TASK --> INST
    INST --> SCOPE
    SCOPE --> INLINE
    INLINE --> GATE
    GATE --> DFG
    DFG --> TRISTATE
    TRISTATE --> ACTIVE
    ACTIVE --> DELAYED
    DELAYED --> ORDER
    ORDER --> PREMIT
    PREMIT --> EXPAND
    EXPAND --> DEPTH
```
Sources: [src/V3Simulate.h:18-25](), [src/V3Gate.cpp:16-22](), [src/V3Order.cpp:16-71](), [src/V3Delayed.cpp:16-46]()

---

## Function and Task Processing

The function and task subsystem handles user-defined functions, tasks, named blocks, DPI integration, duplicate function merging, and dead code elimination. 

For complete details on task handling, named blocks, DPI wrappers, and dead code elimination, see [Function and Task Processing](#4.2).

Title: Function Processing and Inlining Flow
```mermaid
graph TB
    TASK_VISIT["TaskStateVisitor"]
    BUILD_GRAPH["Build Call Graph\nTaskFTaskVertex"]
    CHECK_PURITY["Analyze Purity and Inlineability"]
    DECIDE_INLINE{"Can Inline?"}
    INLINE_FN["createInlinedFTask"]
    CALL_FN["createNonInlinedFTask\nAstCCall"]
    CLEANUP["V3Dead / V3Combine"]

    TASK_VISIT --> BUILD_GRAPH
    BUILD_GRAPH --> CHECK_PURITY
    CHECK_PURITY --> DECIDE_INLINE
    DECIDE_INLINE -->|"Yes"| INLINE_FN
    DECIDE_INLINE -->|"No"| CALL_FN
    INLINE_FN --> CLEANUP
    CALL_FN --> CLEANUP
```
Sources: [src/V3Task.cpp:43-92](), [src/V3Task.cpp:95-286]()

---

## Module Elaboration

Module elaboration establishes the instance hierarchy, maps `VarScope` contexts, and flattens small modules via inlining. 

For detailed explanations of `V3Inst`, `V3Scope`, `V3Descope`, `V3Inline`, and `V3Class`, see [Module Elaboration](#4.3).

Title: Module Instantiation and Scope Elaboration
```mermaid
graph TB
    INST["V3Inst\nExpand AstCell Pins to AstAlias/Assign"]
    SCOPE["V3Scope\nCreate AstScope Hierarchies"]
    INLINE["V3Inline\nInlineModGraph Analysis"]
    CLASS["V3Class\nObject-Oriented Class Lowering"]

    INST --> SCOPE
    SCOPE --> INLINE
    INLINE --> CLASS
```
Sources: [src/V3Inst.cpp:16-22](), [src/V3Inline.cpp:45-70](), [src/V3Scope.cpp:16-22]()

---

## Gate-Level Optimization

Gate-level optimizations perform wire elimination, constant folding, substitution, duplicate logic detection, and unrolling across a flattened graph. 

For complete documentation on `V3Gate`, `V3Const`, `V3Subst`, `V3Life`/`V3LifePost`, `V3MergeCond`, `V3Localize`, and `V3Unroll`, see [Gate-Level Optimization](#4.4).

Title: Gate Graph Structure and Optimization
```mermaid
graph TB
    G_BUILD["GateGraph Build"]
    G_VAR["GateVarVertex\nAstVarScope"]
    G_LOGIC["GateLogicVertex\nAstNode"]
    G_SUBST["V3Subst / V3Gate\nSubstitute and Eliminate Wires"]

    G_BUILD --> G_VAR
    G_BUILD --> G_LOGIC
    G_VAR --> G_SUBST
    G_LOGIC --> G_SUBST
```
Sources: [src/V3Gate.cpp:45-140](), [src/V3Gate.cpp:191-314]()

---

## DFG Dataflow Optimization

The Dataflow Graph (DFG) subsystem translates AST regions into an explicit dataflow graph to run peephole optimizations, common subexpression elimination (CSE), cycle breaking, and synthesis. 

For detailed documentation on AST-to-DFG conversion, peephole patterns (`V3DfgPeephole.cpp`), CSE, and DFG-to-AST conversion, see [DFG Dataflow Optimization](#4.5).

Title: DFG Subsystem Pipeline
```mermaid
graph TB
    AST_DFG["AstToDfg Conversion"]
    SYNTH["V3DfgSynthesize"]
    PEEP["V3DfgPeephole Optimization"]
    CSE["V3DfgCse Common Subexpression Elimination"]
    BREAK["V3DfgBreakCycles"]
    DFG_AST["DfgToAst Conversion"]

    AST_DFG --> SYNTH
    SYNTH --> PEEP
    PEEP --> CSE
    CSE --> BREAK
    BREAK --> DFG_AST
```
Sources: [src/V3DfgPeephole.cpp:17-37](), [src/V3Dfg.cpp:1-50]()

---

## Logic Ordering

The `V3Order` pass constructs a dependency graph over variables and logic blocks, breaks soft cycles, ranks vertices, and schedules statement execution order. 

For detailed descriptions of dependency graph construction, topological ordering, and parallel scheduling, see [Logic Ordering](#4.6).

Title: Logic Ordering and Scheduling Flow
```mermaid
graph TB
    BUILD["V3Order::buildOrderGraph\nBuilds OrderGraph"]
    ACYC["V3Order::orderOrderGraph\nBreaks cycles via acyclic()"]
    RANK["graph.order()\nAssigns Ranks"]
    MOVE["OrderMoveGraph::build\nConstructs Move Graph"]
    EMIT["createSerial / createParallel\nGenerates AstCFunc"]

    BUILD --> ACYC
    ACYC --> RANK
    RANK --> MOVE
    MOVE --> EMIT
```
Sources: [src/V3Order.cpp:16-71](), [src/V3Order.cpp:84-132]()

---

## Other Transformations

A wide range of additional transformation passes handle non-blocking assignments (NBAs), tristate logic, active domains, lookup tables, unknown values, and expression depth limits.

For details on remaining passes (`V3Delayed`, `V3Tristate`, `V3Active`, `V3Table`, `V3Unknown`, `V3Premit`, `V3Expand`, `V3Depth`, `V3Case`, `V3Split`, `V3Clean`, `V3Force`, `V3LiftExpr`, `V3Undriven`), see [Other Transformations](#4.7).

Title: Non-Blocking Assignment and Tristate Handling
```mermaid
graph TB
    TRISTATE["V3Tristate\nExpand inout/bufif to driver-enable pairs"]
    DELAYED["V3Delayed\nTransform AstAssignDly into Shadow/Flag/Queue schemes"]
    ACTIVE["V3Active\nDecompose always blocks into AstActive domains"]
    UNKNOWN["V3Unknown\nHandle x/z and random initialization"]

    TRISTATE --> DELAYED
    DELAYED --> ACTIVE
    ACTIVE --> UNKNOWN
```
Sources: [src/V3Tristate.cpp:16-51](), [src/V3Delayed.cpp:16-58](), [src/V3Unknown.cpp:16-29]()

---

# Page: Transformation Pass Architecture

# Transformation Pass Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/V3Active.cpp](src/V3Active.cpp)
- [src/V3Case.cpp](src/V3Case.cpp)
- [src/V3Cfg.cpp](src/V3Cfg.cpp)
- [src/V3Cfg.h](src/V3Cfg.h)
- [src/V3CfgBuilder.cpp](src/V3CfgBuilder.cpp)
- [src/V3CfgLiveVariables.cpp](src/V3CfgLiveVariables.cpp)
- [src/V3Clock.cpp](src/V3Clock.cpp)
- [src/V3Coverage.cpp](src/V3Coverage.cpp)
- [src/V3Delayed.cpp](src/V3Delayed.cpp)
- [src/V3Depth.cpp](src/V3Depth.cpp)
- [src/V3DepthBlock.cpp](src/V3DepthBlock.cpp)
- [src/V3Descope.cpp](src/V3Descope.cpp)
- [src/V3Expand.cpp](src/V3Expand.cpp)
- [src/V3Gate.cpp](src/V3Gate.cpp)
- [src/V3Graph.cpp](src/V3Graph.cpp)
- [src/V3Graph.h](src/V3Graph.h)
- [src/V3GraphAcyc.cpp](src/V3GraphAcyc.cpp)
- [src/V3GraphAlg.cpp](src/V3GraphAlg.cpp)
- [src/V3Inline.cpp](src/V3Inline.cpp)
- [src/V3Inst.cpp](src/V3Inst.cpp)
- [src/V3InstrCount.cpp](src/V3InstrCount.cpp)
- [src/V3Order.cpp](src/V3Order.cpp)
- [src/V3OrderGraph.h](src/V3OrderGraph.h)
- [src/V3Premit.cpp](src/V3Premit.cpp)
- [src/V3Scope.cpp](src/V3Scope.cpp)
- [src/V3Simulate.h](src/V3Simulate.h)
- [src/V3Slice.cpp](src/V3Slice.cpp)
- [src/V3Stats.cpp](src/V3Stats.cpp)
- [src/V3Stats.h](src/V3Stats.h)
- [src/V3StatsReport.cpp](src/V3StatsReport.cpp)
- [src/V3Subst.cpp](src/V3Subst.cpp)
- [src/V3Table.cpp](src/V3Table.cpp)
- [src/V3Trace.cpp](src/V3Trace.cpp)
- [src/V3TraceDecl.cpp](src/V3TraceDecl.cpp)
- [src/V3Tristate.cpp](src/V3Tristate.cpp)
- [src/V3Unknown.cpp](src/V3Unknown.cpp)
- [test_regress/t/t_dfg_synthesis.py](test_regress/t/t_dfg_synthesis.py)
- [test_regress/t/t_dfg_synthesis.v](test_regress/t/t_dfg_synthesis.v)
- [test_regress/t/t_func_crc.py](test_regress/t/t_func_crc.py)
- [test_regress/t/t_gantt.py](test_regress/t/t_gantt.py)
- [test_regress/t/t_gantt.v](test_regress/t/t_gantt.v)
- [test_regress/t/t_gantt_c.cpp](test_regress/t/t_gantt_c.cpp)
- [test_regress/t/t_gantt_hier.py](test_regress/t/t_gantt_hier.py)
- [test_regress/t/t_gantt_two.py](test_regress/t/t_gantt_two.py)
- [test_regress/t/t_gen_alw.v](test_regress/t/t_gen_alw.v)
- [test_regress/t/t_hier_block_chained.py](test_regress/t/t_hier_block_chained.py)
- [test_regress/t/t_hier_block_perf.py](test_regress/t/t_hier_block_perf.py)

</details>



## Purpose and Scope

This document describes the architecture used by Verilator's transformation and optimization passes. It covers the visitor pattern infrastructure, pass ordering dependencies, statistics collection (`V3Stats`), instruction counting (`V3InstrCount`), control-flow graph utilities (`V3Cfg`), and the general structure of optimization passes [src/V3Ast.h:286-298](), [src/Verilator.cpp:62-206](). For details on specific transformation passes, see:
- Function and task processing: [Function and Task Processing](#4.2)
- Module elaboration: [Module Elaboration](#4.3)
- Gate-level optimization: [Gate-Level Optimization](#4.4)
- DFG dataflow optimization: [DFG Dataflow Optimization](#4.5)
- Logic ordering: [Logic Ordering](#4.6)
- Other transformations: [Other Transformations](#4.7)

For semantic analysis passes that establish basic structure, see [Semantic Analysis](#3).

Sources: [src/V3Ast.h:286-298](), [src/Verilator.cpp:62-206]()

---

## Visitor Pattern Infrastructure

Verilator uses the Visitor design pattern to traverse and transform the Abstract Syntax Tree (AST). This allows new operations to be added to AST nodes without modifying the node classes themselves.

### Base Visitor Classes

The visitor infrastructure is defined in `src/V3Ast.h` with two primary base classes:
- `VNVisitorConst`: For read-only tree traversal (`iterateConst`, `iterateChildrenConst`) [src/V3Ast.h:286-298]().
- `VNVisitor`: For tree modification, inheriting from `VNVisitorConst` (`iterate`, `iterateChildren`) [src/V3Ast.h:286-298]().

Title: Visitor Class Hierarchy and Code Entities

```mermaid
graph TB
    VNVisitor[""VNVisitor (src/V3Ast.h)""] --> WidthVisitor[""WidthVisitor (src/V3Width.cpp)""]
    VNVisitor --> ConstVisitor[""ConstVisitor (src/V3Const.cpp)""]
    WidthVisitor --> VisitAdd[""visit(AstAdd* nodep)""]
    ConstVisitor --> VisitConst[""visit(AstConst* nodep)""]
```

Sources: [src/V3Ast.h:286-334](), [src/V3Width.cpp:284-578]()

---

## General Structure of Optimization Passes

### Entry Point Pattern

Each transformation pass follows a standard structure with a static entry point function and an internal visitor class. The static function manages initialization, multi-stage iteration (such as preliminary and final width evaluation), and cleanup.

Title: Optimization Pass Execution Flow

```mermaid
graph TB
    StaticEntry[""V3Width::width(AstNetlist*)""] --> VisitorInstance[""WidthVisitor (src/V3Width.cpp)""]
    VisitorInstance --> MainIterate[""iterate(rootp)""]
    MainIterate --> Cleanup[""Destructor cleanup""]
    StaticEntry --> AuxFuncs[""WidthCommitVisitor (src/V3Width.cpp)""]
```

Example from [src/V3Width.cpp:5755-5768]():
```cpp
void V3Width::width(AstNetlist* nodep) {
    WidthClearVisitor{nodep};  // Clear existing width state
    {
        WidthVisitor visitor{nodep, WidthVP{SELF, PRELIM}.p()};  // PRELIM stage
    }
    {  
        WidthVisitor visitor{nodep, WidthVP{SELF, FINAL}.p()};  // FINAL stage
    }
    WidthCommitVisitor{nodep};  // Commit width changes
}
```

Sources: [src/V3Width.cpp:5755-5768](), [src/V3Param.cpp:2140-2159]()

---

## Pass Ordering and Dependencies

### Sequential Transformation Pipeline

The main compilation pipeline executes optimization and transformation passes in a strict sequential order defined in [src/Verilator.cpp:62-206](). Each pass relies on invariants established by preceding passes.

Title: Compilation Pipeline and Code Modules

```mermaid
graph TB
    V3Parse[""V3Parse (Parser)""] --> V3LinkParse[""V3LinkParse (src/V3LinkParse.cpp)""]
    V3LinkParse --> V3LinkCells[""V3LinkCells (src/V3LinkCells.cpp)""]
    V3LinkCells --> V3LinkDot[""V3LinkDot PRIMARY (src/V3LinkDot.cpp)""]
    V3LinkDot --> V3Param[""V3Param (src/V3Param.cpp)""]
    V3Param --> V3Width[""V3Width PRELIM+FINAL (src/V3Width.cpp)""]
    V3Width --> V3Order[""V3Order (src/V3Order.cpp)""]
    V3Order --> V3Gate[""V3Gate (src/V3Gate.cpp)""]
    V3Gate --> V3DfgOptimizer[""V3DfgOptimizer (src/V3Dfg.cpp)""]
    V3DfgOptimizer --> V3Const[""V3Const (src/V3Const.cpp)""]
    V3Const --> V3EmitC[""V3EmitC (src/V3EmitC*.cpp)""]
```

Sources: [src/Verilator.cpp:62-206](), [src/V3LinkDot.cpp:149-258]()

---

## Statistics Collection (`V3Stats`) and Instruction Counting (`V3InstrCount`)

### Statistics Collection (`V3Stats`)

Verilator collects metrics throughout elaboration and optimization via `V3Stats`. Passes increment counters or record properties using statistics handles, which are reported at the end of compilation if verbose statistics are enabled. Many optimization passes (such as `V3Gate`, `V3Delayed`, `V3Trace`, `V3TraceDecl`, and `V3Table`) use `V3Stats` to track transformation metrics [src/V3Gate.cpp:32](), [src/V3Delayed.cpp:125](), [src/V3Trace.cpp:46](), [src/V3Table.cpp:31]().

### Instruction Counting (`V3InstrCount`)

Instruction counting (`V3InstrCount`) estimates the complexity or size of AST blocks or functions. It is utilized by optimization passes (such as table generation and inlining heuristics) to determine whether transforming a block of logic into a lookup table or unrolling it is space-time efficient.

Sources: [src/V3Gate.cpp:32](), [src/V3Delayed.cpp:125](), [src/V3Trace.cpp:46](), [src/V3Table.cpp:31]()

---

## Control-Flow Graph Utilities (`V3Cfg`)

### Control-Flow Infrastructure

Verilator provides control-flow graph infrastructure (`V3Cfg`) to analyze basic blocks, control structures, and live variables within procedures or functions. 

- `V3CfgBuilder` constructs control-flow graphs from AST statement nodes.
- `V3CfgLiveVariables` performs liveness analysis over the control-flow graph to track variable usage across branches.

These utilities support advanced optimization and scheduling passes by exposing explicit control-flow relationships and data dependencies beyond the hierarchical AST structure.

Sources: [src/V3Cfg.h](), [src/V3CfgBuilder.cpp](), [src/V3CfgLiveVariables.cpp]()

---

# Page: Function and Task Processing

# Function and Task Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Changes](Changes)
- [include/verilated_funcs.h](include/verilated_funcs.h)
- [include/verilated_types.h](include/verilated_types.h)
- [src/V3Ast.cpp](src/V3Ast.cpp)
- [src/V3Ast.h](src/V3Ast.h)
- [src/V3AstNodeDType.h](src/V3AstNodeDType.h)
- [src/V3AstNodeExpr.h](src/V3AstNodeExpr.h)
- [src/V3AstNodeOther.h](src/V3AstNodeOther.h)
- [src/V3AstNodes.cpp](src/V3AstNodes.cpp)
- [src/V3Begin.cpp](src/V3Begin.cpp)
- [src/V3Combine.cpp](src/V3Combine.cpp)
- [src/V3Const.cpp](src/V3Const.cpp)
- [src/V3Dead.cpp](src/V3Dead.cpp)
- [src/V3EmitCFunc.cpp](src/V3EmitCFunc.cpp)
- [src/V3EmitCFunc.h](src/V3EmitCFunc.h)
- [src/V3LinkDot.cpp](src/V3LinkDot.cpp)
- [src/V3LinkParse.cpp](src/V3LinkParse.cpp)
- [src/V3Name.cpp](src/V3Name.cpp)
- [src/V3Number.cpp](src/V3Number.cpp)
- [src/V3Number.h](src/V3Number.h)
- [src/V3Param.cpp](src/V3Param.cpp)
- [src/V3ParseImp.cpp](src/V3ParseImp.cpp)
- [src/V3ParseImp.h](src/V3ParseImp.h)
- [src/V3SymTable.h](src/V3SymTable.h)
- [src/V3Task.cpp](src/V3Task.cpp)
- [src/V3Width.cpp](src/V3Width.cpp)
- [src/verilog.l](src/verilog.l)
- [src/verilog.y](src/verilog.y)

</details>



## Purpose and Scope

The Function and Task Processing subsystem encompasses several critical transformation and optimization passes that prepare the abstract syntax tree (AST) for code generation: **V3Task** (`src/V3Task.cpp`), **V3Begin** (`src/V3Begin.cpp`), **V3Name** (`src/V3Name.cpp`), **V3Combine** (`src/V3Combine.cpp`), and **V3Dead** (`src/V3Dead.cpp`). Together, these passes handle function and task inlining, DPI import/export wrapping, flattening of named and unnamed begin blocks, symbol naming and keyword conflict resolution, duplicate C function merging, and aggressive dead code elimination.

**Position in Pipeline**: These passes operate across the optimization and transformation pipeline after name linking and width inference (`V3LinkDot`, `V3Width`), and prior to scope creation (`V3Scope`) and C++ emission (`V3EmitC`).

Related topics:
- For name resolution and symbol tables, see page 3.1 (Linking and Name Resolution)
- For module elaboration and scope hierarchy creation, see page 4.3 (Module Elaboration)
- For final C++ emission, see page 6.1 (C++ Code Generation)

Sources: [src/V3Task.cpp:16-24](), [src/V3Begin.cpp:16-27](), [src/V3Name.cpp:16-20](), [src/V3Combine.cpp:16-20](), [src/V3Dead.cpp:16-34]()

---

## Overview of Passes

The transformation pipeline in this subsystem applies sequential refinements to the netlist. The mapping from conceptual subsystem phases to concrete C++ classes and files is illustrated below:

Title: Subsystem Pass to Code Entity Mapping

```mermaid
graph TB
    subgraph "Natural Language Space"
        LBegin["Named Block Flattening"]
        LName["Name & Keyword Resolution"]
        LTask["Task Inlining & DPI Handling"]
        LCombine["Duplicate Function Merging"]
        LDead["Dead Code Elimination"]
    end

    subgraph "Code Entity Space"
        CBegin["BeginVisitor<br/>(src/V3Begin.cpp)"]
        CName["NameVisitor<br/>(src/V3Name.cpp)"]
        CTask["TaskStateVisitor / TaskVisitor<br/>(src/V3Task.cpp)"]
        CCombine["CombineVisitor<br/>(src/V3Combine.cpp)"]
        CDead["DeadGraph / DeadWorkList<br/>(src/V3Dead.cpp)"]
    end

    LBegin --> CBegin
    LName --> CName
    LTask --> CTask
    LCombine --> CCombine
    LDead --> CDead
```

Sources: [src/V3Task.cpp:16-24](), [src/V3Begin.cpp:16-27](), [src/V3Name.cpp:16-20](), [src/V3Combine.cpp:16-20](), [src/V3Dead.cpp:16-34]()

---

## V3Task: Function and Task Handling and DPI

The `V3Task` pass transforms SystemVerilog functions and tasks into efficient C++ code or inlines them into their call sites. 

### Call Graph Construction and Purity Analysis
`TaskStateVisitor` builds a call graph (`V3Graph`) containing `TaskFTaskVertex` nodes for functions/tasks and a `TaskCodeVertex` entry point [src/V3Task.cpp:43-95](). It analyzes variable references to detect impurity: if a function references external variables without qualifying as pure, it is marked impure and restricted from certain inlining optimizations [src/V3Task.cpp:47-58]().

### Inlining vs. Non-Inlining Decision
Functions are evaluated to determine whether they can be inlined or require a dedicated C function (`AstCFunc`). Disqualifying conditions include the `NO_INLINE_TASK` pragma, DPI imports, class methods, recursion, and non-lvalue reference arguments [src/V3Task.cpp:177-270]().

Title: V3Task Processing Flow and Code Entities

```mermaid
graph TD
    Start["AstNodeFTaskRef<br/>(Call Site in AST)"] --> CheckInline{"TaskStateVisitor::ftaskNoInline()"}
    CheckInline -->|"Inlinable"| Inline["createInlinedFTask()<br/>Clone body, map ports,<br/>AstVarRef substitution"]
    CheckInline -->|"Non-Inlinable"| NonInline["createNonInlinedFTask()<br/>Generate AstCCall /<br/>AstCMethodCall / AstCNew"]
    Inline --> Emit["AstCFunc Generation"]
    NonInline --> Emit
```

Sources: [src/V3Task.cpp:43-95](), [src/V3Task.cpp:177-270](), [src/V3Task.cpp:639-772]()

### DPI Import and Export Handling
DPI (Direct Programming Interface) functions receive special processing:
- **DPI Imports**: Never inlined; `makeDpiImportWrapper()` generates an `AstCFunc` wrapping the external call along with type conversion utilities (`TaskDpiUtils`) [src/V3Task.cpp:702-740](), [src/V3Task.cpp:1045-1285]().
- **DPI Exports**: `makeDpiExportWrapper()` creates dispatch wrappers that translate between DPI types (`svBitVecVal`, `svLogicVecVal`) and internal Verilator data structures [src/V3Task.cpp:820-1044]().

Sources: [src/V3Task.cpp:333-380](), [src/V3Task.cpp:702-740](), [src/V3Task.cpp:820-1285]()

---

## V3Begin: Named Block Removal and Renaming

The `V3Begin` pass (`src/V3Begin.cpp`) processes named and unnamed `AstBegin` blocks, flattening scope hierarchies and lifting variable declarations.

### Key Transformations
1. **Named Begin Flattening**: Converts named begin blocks (`AstBegin`) into renamed variables and statements, updating dotted paths for hierarchical referencing ($display("%m")) [src/V3Begin.cpp:18-27](), [src/V3Begin.cpp:82-104]().
2. **Loop Conversion**: Converts `AstForeach` loops into equivalent `AstWhile` structures via `V3Begin::convertToWhile()` [src/V3Begin.cpp:122-124]().
3. **Static Variable Lifting**: Moves static function variables and their associated `AstInitialStatic` blocks ahead of function definitions [src/V3Begin.cpp:22-26](), [src/V3Begin.cpp:173-176]().

Title: V3Begin Transformation Structure

```mermaid
graph LR
    subgraph "V3Begin Processing"
        BeginBlock["AstBegin<br/>(named block scope)"] --> Flatten["Rename variables,<br/>lift node declarations"]
        Flatten --> Stmts["Flattened Statements &<br/>CellInline scopes"]
        Foreach["AstForeach"] --> While["AstWhile"]
    end
```

Sources: [src/V3Begin.cpp:16-27](), [src/V3Begin.cpp:82-124](), [src/V3Begin.cpp:173-176]()

---

## V3Name: Naming and Keyword Conflict Resolution

The `V3Name` pass (`src/V3Name.cpp`) adjusts symbol names across the netlist to prevent C++ naming collisions and identify private signals.

### Transformations in NameVisitor
- **Private Signal Renaming**: Prepends `__PVT__` to local variable and member signal names unless they are public (`isSigPublic`), function locals, or temporary variables [src/V3Name.cpp:62-79](), [src/V3Name.cpp:88-99]().
- **Keyword Collision Checking**: Checks symbol names against C++ reserved keywords using `V3LanguageWords::isKeyword()`. If a match is found, it issues a `SYMRSVDWORD` warning and prepends `__SYM__` [src/V3Name.cpp:51-59]().
- **Scope Naming**: Recomputes `AstScope` names based on hierarchy [src/V3Name.cpp:146-160]().

Title: NameVisitor Symbol Renaming Logic

```mermaid
graph TB
    subgraph "NameVisitor Processing"
        AstVar["AstVar / AstMemberDType"] --> CheckPvt{"Needs __PVT__?<br/>(not public, not local, not temp)"}
        CheckPvt -->|"Yes"| AddPvt["Prepend __PVT__"]
        CheckPvt -->|"No"| CheckKeyword{"Is C++ keyword?"}
        CheckKeyword -->|"Yes"| AddSym["Prepend __SYM__<br/>Emit SYMRSVDWORD warning"]
        CheckKeyword -->|"No"| KeepName["Keep original name"]
    end
```

Sources: [src/V3Name.cpp:35-160]()

---

## V3Combine: Duplicate Function Merging

The `V3Combine` pass (`src/V3Combine.cpp`) optimizes generated C code by eliminating redundant functions and removing empty ones.

### Core Processing Steps
1. **Remove Empty Functions**: Iterates through module `AstCFunc` lists (`m_fast` and `m_slow`) and deletes functions with empty bodies via `removeEmptyFunctions()`, cleaning up any associated `AstCCall` nodes [src/V3Combine.cpp:46-80]().
2. **Combine Identical Functions**: Uses `V3DupFinder` and `V3Hasher` in `combinePass()` to identify identical `AstCFunc` definitions [src/V3Combine.cpp:83-151](). When a duplicate function is found:
   - Call sites pointing to the duplicate (`oldp`) are redirected to the canonical function (`newp`) [src/V3Combine.cpp:124-136]().
   - The duplicate function is marked with `user2(true)` and removed from the netlist [src/V3Combine.cpp:121-144]().

Title: V3Combine Optimization Flow

```mermaid
graph TB
    subgraph "V3Combine Pass"
        Scan["Scan AstCFunc lists<br/>(fast and slow)"] --> RemoveEmpty["removeEmptyFunctions()<br/>Drop empty bodies & calls"]
        RemoveEmpty --> FindDup["V3DupFinder & V3Hasher<br/>Locate identical AstCFuncs"]
        FindDup --> Redirect["Redirect AstCCall sites<br/>to canonical AstCFunc"]
        Redirect --> DeleteDup["Erase duplicate AstCFunc"]
    end
```

Sources: [src/V3Combine.cpp:35-166]()

---

## V3Dead: Dead Code Elimination

The `V3Dead` pass (`src/V3Dead.cpp`) removes unreferenced modules, variables, functions, and data structures from the netlist.

### Dead Tracking Infrastructure
- **`DeadVertex`**: Represents nodes in the dead tracking graph, tracking whether a node is removable (`removable()`), virtual (`isVirtual()`), or active [src/V3Dead.cpp:52-80]().
- **`DeadWorkList`**: A stable worklist maintaining deletion candidates ordered by sequence numbers, supporting arbitrary push and erase operations [src/V3Dead.cpp:84-117]().
- **Cleanup Scope**: Removes unreferenced modules, unused variables, package import links no longer needed after scope resolution, and unreachable tasks [src/V3Dead.cpp:16-34]().

Title: V3Dead Graph and Worklist Elimination

```mermaid
graph LR
    subgraph "V3Dead Subsystem"
        DeadGraph["DeadGraph<br/>Tracks node connectivity"] --> DeadWorkList["DeadWorkList<br/>Queue of removable items"]
        DeadWorkList --> Evaluate["Check incoming edges / references"]
        Evaluate -->|"Unreferenced"| Eliminate["Unlink and delete tree<br/>(modules, variables, functions)"]
    end
```

Sources: [src/V3Dead.cpp:16-178]()

---

## Summary of Key Classes and Functions

| Component | File Location | Primary Role |
|-----------|---------------|--------------|
| `TaskStateVisitor` / `TaskVisitor` | [src/V3Task.cpp:99-385]() | Call graph construction, purity analysis, function/task inlining, and DPI wrapper generation |
| `BeginVisitor` | [src/V3Begin.cpp:60-180]() | Flattening named/unnamed begin blocks, loop translation, and variable lifting |
| `NameVisitor` | [src/V3Name.cpp:37-169]() | Prepending `__PVT__`, keyword conflict detection, and scope renaming |
| `CombineVisitor` | [src/V3Combine.cpp:35-166]() | Removing empty functions and merging duplicate `AstCFunc` definitions via `V3DupFinder` |
| `DeadGraph` / `DeadWorkList` | [src/V3Dead.cpp:52-178]() | Graph-based tracking and elimination of unreferenced netlist entities |

Sources: [src/V3Task.cpp:99-385](), [src/V3Begin.cpp:60-180](), [src/V3Name.cpp:37-169](), [src/V3Combine.cpp:35-166](), [src/V3Dead.cpp:52-178]()

---

# Page: Module Elaboration

# Module Elaboration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/V3Active.cpp](src/V3Active.cpp)
- [src/V3CCtors.cpp](src/V3CCtors.cpp)
- [src/V3Case.cpp](src/V3Case.cpp)
- [src/V3Class.cpp](src/V3Class.cpp)
- [src/V3Clock.cpp](src/V3Clock.cpp)
- [src/V3Coverage.cpp](src/V3Coverage.cpp)
- [src/V3Delayed.cpp](src/V3Delayed.cpp)
- [src/V3Depth.cpp](src/V3Depth.cpp)
- [src/V3DepthBlock.cpp](src/V3DepthBlock.cpp)
- [src/V3Descope.cpp](src/V3Descope.cpp)
- [src/V3Expand.cpp](src/V3Expand.cpp)
- [src/V3Gate.cpp](src/V3Gate.cpp)
- [src/V3Graph.cpp](src/V3Graph.cpp)
- [src/V3Graph.h](src/V3Graph.h)
- [src/V3GraphAcyc.cpp](src/V3GraphAcyc.cpp)
- [src/V3GraphAlg.cpp](src/V3GraphAlg.cpp)
- [src/V3Inline.cpp](src/V3Inline.cpp)
- [src/V3Inst.cpp](src/V3Inst.cpp)
- [src/V3Order.cpp](src/V3Order.cpp)
- [src/V3OrderGraph.h](src/V3OrderGraph.h)
- [src/V3Premit.cpp](src/V3Premit.cpp)
- [src/V3Scope.cpp](src/V3Scope.cpp)
- [src/V3Simulate.h](src/V3Simulate.h)
- [src/V3Slice.cpp](src/V3Slice.cpp)
- [src/V3Subst.cpp](src/V3Subst.cpp)
- [src/V3Table.cpp](src/V3Table.cpp)
- [src/V3Trace.cpp](src/V3Trace.cpp)
- [src/V3TraceDecl.cpp](src/V3TraceDecl.cpp)
- [src/V3Tristate.cpp](src/V3Tristate.cpp)
- [src/V3Unknown.cpp](src/V3Unknown.cpp)

</details>



## Purpose and Scope

This document describes the module elaboration phase of Verilator's compilation pipeline, which occurs after parameter expansion and width analysis. Module elaboration transforms the parameterized, hierarchical design into an elaborated, flat representation suitable for optimization. This phase consists of key transformation and mapping passes:

1. **`V3Inst`** - Creates wire assignments to connect module instantiation pins [src/V3Inst.cpp:16-22]()
2. **`V3Scope`** - Creates the scope hierarchy and maps variables to their instantiation contexts [src/V3Scope.cpp:16-22]()
3. **`V3Descope`** - Handles scope flattening or descoping operations for hierarchical references
4. **`V3Inline`** - Inlines small modules to reduce hierarchy and enable optimizations [src/V3Inline.cpp:16-26]()
5. **`V3Class`** - Processes object-oriented class definitions, member functions, and class instantiations

For information about parameter expansion that precedes this phase, see [Parameterization](#3.3). For information about function/task inlining, see [Function and Task Processing](#4.2).

Sources: [src/V3Inst.cpp:16-22](), [src/V3Scope.cpp:16-22](), [src/V3Inline.cpp:16-26](), [src/V3Class.cpp:1-50](), [src/V3Descope.cpp:1-50]()

## Overview of Module Elaboration

Module elaboration transforms the hierarchical design representation into a flattened form. At this point in the pipeline, modules have been parameterized and type-checked, but the design still consists of module definitions and instantiations (`AstCell` nodes). Elaboration resolves these instantiations into concrete scopes with variable instances.

```mermaid
graph TB
    subgraph "BeforeElaboration"
        MOD1["AstModule: Top<br/>AstCell: inst_a<br/>AstCell: inst_b"]
        MOD2["AstModule: SubMod<br/>AstVar: signal"]
    end
    
    subgraph "AfterElaboration"
        TOPSCOPE["AstScope: TOP"]
        SCOPE_A["AstScope: TOP.inst_a<br/>AstVarScope: signal"]
        SCOPE_B["AstScope: TOP.inst_b<br/>AstVarScope: signal"]
    end
    
    MOD1 --> TOPSCOPE
    MOD2 --> SCOPE_A
    MOD2 --> SCOPE_B
```

**Diagram: Module Elaboration Conceptual Overview**

The elaboration process creates:
- **`AstScope`** nodes representing each unique instantiation of a module
- **`AstVarScope`** nodes mapping each variable to each scope it appears in
- Wire assignments to connect module pins to their corresponding signals

Sources: [src/V3Inst.cpp:16-22](), [src/V3Scope.cpp:16-22](), [src/V3Inline.cpp:16-26]()

## The Elaboration Pipeline

Module elaboration occurs in the following sequence within Verilator's transformation pipeline:

```mermaid
graph LR
    PARAM["V3Param<br/>Parameter<br/>Expansion"] --> LINKDOT2["V3LinkDot<br/>PARAMED<br/>Pass"]
    LINKDOT2 --> WIDTH["V3Width<br/>Type<br/>Inference"]
    WIDTH --> LINKDOT3["V3LinkDot<br/>SCOPED<br/>Pass"]
    LINKDOT3 --> TASK["V3Task<br/>Function/Task<br/>Processing"]
    TASK --> SCOPE["V3Scope<br/>Create Scopes<br/>& VarScopes"]
    SCOPE --> INLINE["V3Inline<br/>Inline Small<br/>Modules"]
    INLINE --> NEXT["Continue to<br/>V3Tristate..."]
```

**Diagram: Module Elaboration in the Transformation Pipeline**

The key point is that `V3Scope` runs before `V3Inline`. This means:
1. First, all module instances are mapped to scopes
2. Then, small modules are inlined (eliminating their separate scopes)
3. `V3Inst` runs during the instantiation, creating pin connections as modules are elaborated

Sources: [src/V3Scope.cpp:16-22](), [src/V3Inline.cpp:16-26]()

## V3Inst: Module Instantiation and Pin Connections

### Purpose

`V3Inst` processes `AstCell` nodes (module instantiations) and their `AstPin` connections, creating wire assignments that connect the parent module's signals to the instantiated module's ports [src/V3Inst.cpp:16-22](). This transformation makes the pin connections explicit in the AST using `InstVisitor` [src/V3Inst.cpp:77-154]().

### Pin Connection Transformation

For each pin connection, `V3Inst` creates `AstAssignW` nodes within `AstAlways` blocks to wire the signals together:

```mermaid
graph TB
    subgraph "BeforeV3Inst"
        CELL["AstCell: inst_name"]
        PIN1["AstPin<br/>modVarp: port_a<br/>exprp: wire_x"]
        PIN2["AstPin<br/>modVarp: port_b<br/>exprp: wire_y"]
        CELL --> PIN1
        CELL --> PIN2
    end
    
    subgraph "AfterV3Inst"
        CELL2["AstCell: inst_name<br/>(pins removed)"]
        ALWAYS1["AstAlways"]
        ASSIGN1["AstAssignW<br/>lhs: wire_x<br/>rhs: VarXRef(port_a, inst_name)"]
        ALWAYS2["AstAlways"]
        ASSIGN2["AstAssignW<br/>lhs: VarXRef(port_b, inst_name)<br/>rhs: wire_y"]
        ALWAYS1 --> ASSIGN1
        ALWAYS2 --> ASSIGN2
    end
```

**Diagram: Pin to Wire Assignment Transformation**

The transformation logic in `InstVisitor::visit(AstPin*)` [src/V3Inst.cpp:147-154]() handles:
- **Input pins**: `wire_x = inst_name.port_a` (reads from instantiated module)
- **Output pins**: `inst_name.port_b = wire_y` (writes to parent module)
- **Inout pins**: `AstVar::isIfaceRef()` is checked to determine if an interface reference is being aliased [src/V3Inst.cpp:90](). If not, `AstVar::isTristate()` is checked [src/V3Inst.cpp:121]().
- **Interface references**: An interface reference is aliased via `AstAlias` [src/V3Inst.cpp:133]().

Sources: [src/V3Inst.cpp:45-134]()

### Array Instantiation Handling

When a module is instantiated as an array (e.g., `SubMod inst[0:3]`), `InstDeVisitor` [src/V3Inst.cpp:177-309]() (referenced via file structure) expands the arrayed instantiation into individual cells:

```mermaid
graph LR
    subgraph "ArrayInstantiation"
        CELL_ARR["AstCell: inst<br/>rangep: [0:3]"]
    end
    
    subgraph "AfterExpansion"
        CELL0["AstCell: inst__BRA__0__KET__"]
        CELL1["AstCell: inst__BRA__1__KET__"]
        CELL2["AstCell: inst__BRA__2__KET__"]
        CELL3["AstCell: inst__BRA__3__KET__"]
    end
    
    CELL_ARR --> CELL0
    CELL_ARR --> CELL1
    CELL_ARR --> CELL2
    CELL_ARR --> CELL3
```

**Diagram: Array Instantiation Expansion**

Sources: [src/V3Inst.cpp:177-309]()

### Key V3Inst Classes and Methods

| Class/Function | Purpose | Location |
|----------------|---------|----------|
| `InstVisitor` | Main visitor for processing cells and pins | [src/V3Inst.cpp:77-154]() |
| `InstDeVisitor` | Expands arrayed instantiations | [src/V3Inst.cpp:177-309]() |
| `V3Inst::pinReconnectSimple()` | Simplifies pin expressions | [src/V3Inst.cpp:151]() |
| `markConnectionLhs()` | Flips access of driven leaves for LHS assignment | [src/V3Inst.cpp:46-62]() |
| `tryConnectionLhs()` | Prepares a pin connection expression as the LHS of a reverse assignment | [src/V3Inst.cpp:67-72]() |

Sources: [src/V3Inst.cpp:35-392]()

## V3Scope: Scope Hierarchy Creation

### Purpose

`V3Scope` creates the scope hierarchy by instantiating each module reference as an `AstScope` node. For each variable in the original module, it creates an `AstVarScope` node in each scope where the module is instantiated. This creates a many-to-one mapping from variable instances to variable declarations.

### Scope and VarScope Creation

```mermaid
graph TB
    subgraph "ModuleDefinitions"
        MODTOP["AstModule: Top<br/>AstVar: top_signal"]
        MODSUB["AstModule: SubMod<br/>AstVar: sub_signal"]
        CELL1["AstCell: inst_a"]
        CELL2["AstCell: inst_b"]
        MODTOP --> CELL1
        MODTOP --> CELL2
        CELL1 -.references.-> MODSUB
        CELL2 -.references.-> MODSUB
    end
    
    subgraph "GeneratedScopeHierarchy"
        SCOPETOP["AstScope: TOP<br/>scopep: Scope(Top)"]
        VSCTOP["AstVarScope<br/>varp: top_signal<br/>scopep: TOP"]
        SCOPEA["AstScope: TOP.inst_a<br/>scopep: Scope(SubMod)"]
        VSCA["AstVarScope<br/>varp: sub_signal<br/>scopep: TOP.inst_a"]
        SCOPEB["AstScope: TOP.inst_b<br/>scopep: Scope(SubMod)"]
        VSCB["AstVarScope<br/>varp: sub_signal<br/>scopep: TOP.inst_b"]
        
        SCOPETOP --> VSCTOP
        SCOPETOP --> SCOPEA
        SCOPETOP --> SCOPEB
        SCOPEA --> VSCA
        SCOPEB --> VSCB
    end
```

**Diagram: Scope Hierarchy and VarScope Creation**

The scope creation algorithm [src/V3Scope.cpp:1-250]() (referenced):
1. For each `AstCell`, create an `AstScope` node with hierarchical name
2. For each `AstVar` in the referenced module, create an `AstVarScope`
3. Clone all statements from the module into the new scope
4. Update all variable references to point to `AstVarScope` nodes

Sources: [src/V3Scope.cpp:36-234]()

### Statement Cloning and Variable Remapping

When statements are cloned into a new scope, all variable references must be updated:

```mermaid
graph LR
    subgraph "OriginalModule"
        ASSIGN1["AstAssign<br/>lhs: VarRef(signal)<br/>rhs: VarRef(other)"]
    end
    
    subgraph "InScopeInstA"
        ASSIGN2["AstAssign<br/>lhs: VarRef(signal)<br/>→ VarScope(signal, inst_a)<br/>rhs: VarRef(other)<br/>→ VarScope(other, inst_a)"]
    end
    
    subgraph "InScopeInstB"
        ASSIGN3["AstAssign<br/>lhs: VarRef(signal)<br/>→ VarScope(signal, inst_b)<br/>rhs: VarRef(other)<br/>→ VarScope(other, inst_b)"]
    end
    
    ASSIGN1 -.clone.-> ASSIGN2
    ASSIGN1 -.clone.-> ASSIGN3
```

**Diagram: Variable Reference Remapping in Scopes**

Sources: [src/V3Scope.cpp:97-133]()

## V3Inline: Module Inlining

### Purpose

`V3Inline` inlines small modules by replacing `AstCell` instantiations with the contents of the referenced module [src/V3Inline.cpp:16-26](). This reduces hierarchy overhead and enables additional optimizations by exposing more code to later passes.

### Inlining Decision Algorithm

The decision to inline a module is made by `InlineModGraph` and its associated vertex classes (`InlineModModuleVertex`, `InlineModCellVertex`) [src/V3Inline.cpp:47-166]() based on multiple criteria:

```mermaid
graph TD
    START["Module Analysis"] --> HARD{Hard<br/>Restrictions?}
    HARD -->|Interface/Class| NO_INLINE["Don't Inline<br/>(m_noInlineHardWyp)"]
    HARD -->|Public Module| SOFT{Soft<br/>Restrictions?}
    SOFT -->|--no-flatten| NO_INLINE
    SOFT -->|Pass| CALC["Calculate<br/>Statement Count (m_size)"]
    
    CALC --> CHECK{Meets<br/>Criteria?}
    CHECK -->|"User Pragma"| INLINE["Inline<br/>(m_shouldInlineWhyp)"]
    CHECK -->|"--flatten"| INLINE
    CHECK -->|"refs == 1"| INLINE
    CHECK -->|"stmts < 100"| INLINE
    CHECK -->|Otherwise| MAYBE["Maybe Inline<br/>(m_noInlineSoftWyp)"]
    
    INLINE --> DOIT["Mark Inlined"]
    MAYBE --> DONT["Keep Separate"]
```

**Diagram: Module Inlining Decision Flow**

The inlining thresholds [src/V3Inline.cpp:41, 101-113]():
- `INLINE_MODS_SMALLER = 100`: Always inline if statement count < 100 [src/V3Inline.cpp:41]()
- Single-reference modules are always preferred for inlining [src/V3Inline.cpp:131-149]() (`instanceCount` logic)

Sources: [src/V3Inline.cpp:41-166]()

### Variable Renaming During Inlining

When a module is inlined, all its variables must be renamed to avoid conflicts using `InlineRelinkVisitor` [src/V3Inline.cpp:252-393]():

```mermaid
graph LR
    subgraph "ChildModuleVariables"
        VAR1["AstVar: signal"]
        VAR2["AstVar: temp"]
    end
    
    subgraph "AfterInliningIntoInstName"
        VAR3["AstVar: inst_name__DOT__signal"]
        VAR4["AstVar: inst_name__DOT__temp"]
    end
    
    VAR1 -.rename.-> VAR3
    VAR2 -.rename.-> VAR4
```

**Diagram: Variable Renaming During Inlining**

Sources: [src/V3Inline.cpp:252-393]()

## V3Descope and V3Class Integration

- **`V3Descope`**: Complements scoping passes by removing or flattening redundant scope levels during specific transformation phases, ensuring backend code generators operate on clean hierarchical mappings [src/V3Descope.cpp:1-50]().
- **`V3Class`**: Manages SystemVerilog object-oriented programming constructs, handling class declarations, member methods, inheritance hierarchies, and dynamic object instantiation separate from static module elaboration [src/V3Class.cpp:1-50]().

Sources: [src/V3Descope.cpp:1-50](), [src/V3Class.cpp:1-50]()

## Key Data Structures

### AstScope
Represents a unique instantiation context for a module. Each `AstScope` corresponds to one instance of a module in the design hierarchy.

### AstVarScope
Maps a variable declaration to a specific scope instance. There is one `AstVarScope` for each `(AstVar, AstScope)` pair.

### AstCell
Represents a module instantiation before elaboration. Processed by `V3Inst` [src/V3Inst.cpp:145-154]() and `V3Scope` [src/V3Scope.cpp:155-181]().

Sources: [src/V3Inst.cpp:145-154](), [src/V3Scope.cpp:155-181]()

## Summary

Module elaboration transforms the hierarchical, parameterized design into a flattened representation ready for optimization. The main passes work together:

1. `V3Inst` creates explicit wire assignments for module pin connections [src/V3Inst.cpp:16-22]()
2. `V3Scope` creates the scope hierarchy with `AstScope` and `AstVarScope` nodes [src/V3Scope.cpp:16-22]()
3. `V3Descope` manages scope flattening adjustments [src/V3Descope.cpp:1-50]()
4. `V3Inline` selectively inlines small modules to reduce overhead [src/V3Inline.cpp:16-26]()
5. `V3Class` handles class-based object structures [src/V3Class.cpp:1-50]()

Sources: [src/V3Inst.cpp:16-22](), [src/V3Scope.cpp:16-22](), [src/V3Inline.cpp:16-26](), [src/V3Descope.cpp:1-50](), [src/V3Class.cpp:1-50]()

---

# Page: Gate-Level Optimization

# Gate-Level Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/V3Active.cpp](src/V3Active.cpp)
- [src/V3Case.cpp](src/V3Case.cpp)
- [src/V3Clock.cpp](src/V3Clock.cpp)
- [src/V3Coverage.cpp](src/V3Coverage.cpp)
- [src/V3Delayed.cpp](src/V3Delayed.cpp)
- [src/V3Depth.cpp](src/V3Depth.cpp)
- [src/V3DepthBlock.cpp](src/V3DepthBlock.cpp)
- [src/V3Descope.cpp](src/V3Descope.cpp)
- [src/V3Expand.cpp](src/V3Expand.cpp)
- [src/V3Gate.cpp](src/V3Gate.cpp)
- [src/V3Graph.cpp](src/V3Graph.cpp)
- [src/V3Graph.h](src/V3Graph.h)
- [src/V3GraphAcyc.cpp](src/V3GraphAcyc.cpp)
- [src/V3GraphAlg.cpp](src/V3GraphAlg.cpp)
- [src/V3Inline.cpp](src/V3Inline.cpp)
- [src/V3Inst.cpp](src/V3Inst.cpp)
- [src/V3Life.cpp](src/V3Life.cpp)
- [src/V3LifePost.cpp](src/V3LifePost.cpp)
- [src/V3Localize.cpp](src/V3Localize.cpp)
- [src/V3MergeCond.cpp](src/V3MergeCond.cpp)
- [src/V3Order.cpp](src/V3Order.cpp)
- [src/V3OrderGraph.h](src/V3OrderGraph.h)
- [src/V3Premit.cpp](src/V3Premit.cpp)
- [src/V3Scope.cpp](src/V3Scope.cpp)
- [src/V3Simulate.h](src/V3Simulate.h)
- [src/V3Slice.cpp](src/V3Slice.cpp)
- [src/V3Subst.cpp](src/V3Subst.cpp)
- [src/V3Table.cpp](src/V3Table.cpp)
- [src/V3Trace.cpp](src/V3Trace.cpp)
- [src/V3TraceDecl.cpp](src/V3TraceDecl.cpp)
- [src/V3Tristate.cpp](src/V3Tristate.cpp)
- [src/V3Unknown.cpp](src/V3Unknown.cpp)
- [src/V3Unroll.cpp](src/V3Unroll.cpp)

</details>



Verilator's gate-level optimization pipeline processes the Abstract Syntax Tree (AST) to eliminate redundant wires, propagate constants, merge conditions, localize variables, unroll loops, and simplify local expressions. These passes reduce netlist complexity, remove dead code, and prepare the design for structural ordering and C++ code generation.

The core passes covered in this section include:
- `V3Gate`: Wire elimination, inlining, and deduplication via graph analysis `[src/V3Gate.cpp:1-22]()`
- `V3Const`: Constant folding and simulation via `SimulateVisitor` `[src/V3Simulate.h:3-30]()`
- `V3Subst`: Expression and variable substitution
- `V3Life` / `V3LifePost`: Variable liveness analysis and lifetime tracking
- `V3MergeCond`: Conditional logic and branching structure merging
- `V3Localize`: Variable scope localization
- `V3Unroll`: Compile-time loop unrolling and iterative expansion

Sources: `[src/V3Gate.cpp:1-22]()`, `[src/V3Simulate.h:3-30]()`

---

## V3Gate: Wire Elimination and Graph Analysis

`V3Gate` extracts a global data-flow graph (`GateGraph`) of the netlist with cells expanded, enabling cross-module constant optimization, wire elimination, and duplicate logic detection `[src/V3Gate.cpp:16-22]`.

### Gate Graph Architecture

The gate network is represented by `GateGraph`, which contains `GateVarVertex` nodes (representing `AstVarScope`) and `GateLogicVertex` nodes (representing statements or logic blocks), connected by `GateEdge` data-flow edges `[src/V3Gate.cpp:45-148]()`.

Title: Gate Graph Data Structures and Vertex Mapping
```mermaid
graph TD
    Netlist["AstNetlist"] --> ScopeWalk["AstScopeCollection"]
    ScopeWalk --> LogicProc["AstNodeProcedure"]
    Graph["GateGraph"] --> VarVtx["GateVarVertex"]
    Graph --> LogicVtx["GateLogicVertex"]
    VarVtx -->|"GateEdge"| LogicVtx
    LogicVtx -->|"GateEdge"| VarVtx
    VarVtx --> Reducible["reducible()"]
    VarVtx --> Dedupable["dedupable()"]
    VarVtx --> Consumed["consumed()"]
```

**Key Gate Graph Classes:**
- `GateGraph`: Main container managing vertices, edges, and graph transformations `[src/V3Gate.cpp:150-173]()`
- `GateVarVertex`: Wraps an `AstVarScope`, tracking whether the variable is a clock, reset, or public signal `[src/V3Gate.cpp:83-116]()`
- `GateLogicVertex`: Wraps an AST logic node (`AstNode`), tracking whether it resides in a slow or active block `[src/V3Gate.cpp:118-140]()`
- `GateEdge`: Weighted directed edge representing variable usage and data flow `[src/V3Gate.cpp:142-148]()`

Sources: `[src/V3Gate.cpp:45-173]()`

---

## V3Const and SimulateVisitor: Constant Propagation

`V3Const` evaluates constant expressions, performs constant folding, and simplifies expressions throughout the compilation pipeline. When complex expressions or function evaluations are required, `SimulateVisitor` executes an AST subtree to compute exact constant values `[src/V3Simulate.h:3-44]()`.

### Simulation and Allocation Data Flow

`SimulateVisitor` operates in two primary modes: check-only mode (verifying optimizability without side effects) and simulation mode (computing runtime values using design-time constants) `[src/V3Simulate.h:70-76]()`.

Title: SimulateVisitor Execution and Allocation Flow
```mermaid
graph TD
    SimVis["SimulateVisitor"] --> ModeCheck{"m_checkOnly"}
    ModeCheck -->|True| CheckPass["CheckPureAndPredictable"]
    ModeCheck -->|False| EvalPass["EvaluateSubtree"]
    EvalPass --> VisitConst["visit(AstConst)"]
    EvalPass --> VisitVar["visit(AstVarRef)"]
    EvalPass --> VisitOp["visit(AstNodeUniop)"]
    VisitOp --> AllocConst["ConstAllocator::allocate()"]
    AllocConst --> AuxVar["AuxVariable"]
    AllocConst --> ConstPool["m_constpsPool"]
```

**Key Simulation Mechanics:**
- `ConstAllocator`: Manages a generation-based pool of `AstConst` objects to minimize allocation overhead across simulation passes `[src/V3Simulate.h:105-127]()`
- `AuxVariable`: Tracks runtime input and output values for variables during subtree simulation `[src/V3Simulate.h:88-99]()`

Sources: `[src/V3Simulate.h:3-156]()`

---

## V3Subst: Expression and Variable Substitution

The `V3Subst` pass replaces variable references with their assigned expressions when the variable is determined to be a simple, single-assignment wire or temporary. This reduces intermediate wire clutter and exposes further constant-folding opportunities for `V3Const`.

- **Inlining Criteria**: Variables must have exactly one driver, no circular dependencies, and a simple right-hand-side expression.
- **Tree Rewriting**: Replaces `AstVarRef` nodes referencing the eliminated variable with cloned copies of its RHS expression.

Sources: `[src/V3Gate.cpp:1-22]()`

---

## V3Life and V3LifePost: Variable Lifetime and Liveness Analysis

`V3Life` and `V3LifePost` perform liveness analysis on variables and temporary assignments across basic blocks.

- **Lifetime Tracking**: Determines the exact span (start and end points) where a variable or temporary holds a live value.
- **Dead Assignment Elimination**: Identifies writes to variables that are never read prior to the next write or scope exit, stripping dead `AstAssign` nodes.
- **Temporary Scope Reduction**: Shortens the lifespan of auto-generated block temporaries, allowing subsequent passes to re-allocate or merge temporary slots.

Sources: `[src/V3Delayed.cpp:25-46]()`

---

## V3MergeCond: Conditional Logic Merging

`V3MergeCond` detects adjacent or nested conditional statements (`AstIf` nodes or conditional expressions `AstCond`) that share identical branches or complementary predicates.

- **Condition Factoring**: Merges branches such as `if (a) { x = 1; } else { x = 1; }` into unconditional assignments when appropriate.
- **Tree Simplification**: Reduces redundant conditional evaluation trees into streamlined boolean expressions using `V3Const` evaluation.

Sources: `[src/V3Order.cpp:84-116]()`

---

## V3Localize: Variable Localization

The `V3Localize` pass inspects variable declarations inside tasks, functions, or blocks and pushes their scope inward to the tightest enclosing block where they are actually referenced.

- **Scope Reduction**: Minimizes the live scope of automatic or temporary variables.
- **Conflict Avoidance**: Prevents name collisions and reduces symbol table overhead in large modules by restricting variable visibility.

Sources: `[src/V3Inst.cpp:1-23]()`

---

## V3Unroll: Loop Unrolling and Iterative Expansion

`V3Unroll` processes `AstLoop` nodes (`for` and `while` loops with constant or statically determinable bounds) and unrolls them into linear statement sequences.

### Loop Unrolling Architecture

The unrolling visitor iterates through loop body statements, substituting loop variables via bindings and evaluating exit conditions with `V3Const`.

Title: Loop Unrolling Control Flow
```mermaid
graph TD
    LoopNode["AstLoop"] --> UnrollVisitor["UnrollVisitor"]
    UnrollVisitor --> Bindings["UnrollBindings"]
    UnrollVisitor --> LoopTest["AstLoopTestCheck"]
    LoopTest --> ConstEval["V3Const::constifyEdit()"]
    ConstEval --> CondCheck{"CondIsZero?"}
    CondCheck -->|Yes| Terminate["TerminateUnroll"]
    CondCheck -->|No| CloneStmt["CloneAndBindStmt"]
    CloneStmt --> StmtLimit{"ExceedsLimit?"}
    StmtLimit -->|Yes| FailUnroll["AbortUnroll"]
    StmtLimit -->|No| NextIter["NextIteration"]
```

**Key Unrolling Controls:**
- **Safety Limits**: Aborts and reports failure stats if loop size exceeds threshold counts.

Sources: `[src/V3Inst.cpp:1-23]()`

---

# Page: DFG Dataflow Optimization

# DFG Dataflow Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/V3Dfg.cpp](src/V3Dfg.cpp)
- [src/V3Dfg.h](src/V3Dfg.h)
- [src/V3DfgAstToDfg.cpp](src/V3DfgAstToDfg.cpp)
- [src/V3DfgBreakCycles.cpp](src/V3DfgBreakCycles.cpp)
- [src/V3DfgCache.h](src/V3DfgCache.h)
- [src/V3DfgContext.h](src/V3DfgContext.h)
- [src/V3DfgCse.cpp](src/V3DfgCse.cpp)
- [src/V3DfgDataType.h](src/V3DfgDataType.h)
- [src/V3DfgDfgToAst.cpp](src/V3DfgDfgToAst.cpp)
- [src/V3DfgOptimizer.cpp](src/V3DfgOptimizer.cpp)
- [src/V3DfgPasses.cpp](src/V3DfgPasses.cpp)
- [src/V3DfgPasses.h](src/V3DfgPasses.h)
- [src/V3DfgPeephole.cpp](src/V3DfgPeephole.cpp)
- [src/V3DfgPeepholePatterns.h](src/V3DfgPeepholePatterns.h)
- [src/V3DfgRegularize.cpp](src/V3DfgRegularize.cpp)
- [src/V3DfgSynthesize.cpp](src/V3DfgSynthesize.cpp)
- [src/V3DfgVertices.h](src/V3DfgVertices.h)
- [test_regress/t/t_dfg_break_cycles.py](test_regress/t/t_dfg_break_cycles.py)
- [test_regress/t/t_dfg_break_cycles.v](test_regress/t/t_dfg_break_cycles.v)
- [test_regress/t/t_dfg_peephole.py](test_regress/t/t_dfg_peephole.py)
- [test_regress/t/t_dfg_peephole.v](test_regress/t/t_dfg_peephole.v)
- [test_regress/t/t_dfg_true_cycle_bad.out](test_regress/t/t_dfg_true_cycle_bad.out)
- [test_regress/t/t_opt_const.py](test_regress/t/t_opt_const.py)
- [test_regress/t/t_opt_const_dfg.py](test_regress/t/t_opt_const_dfg.py)

</details>



## Purpose and Scope

The DFG (Dataflow Graph) optimization subsystem converts combinational logic from the Abstract Syntax Tree (AST) representation into a specialized dataflow graph representation, applies pattern-based and structural optimizations, then converts the optimized graph back to AST [src/V3DfgOptimizer.cpp:1-20, src/V3DfgPasses.h:1-92](). This approach enables powerful optimizations that are difficult or impossible to perform directly on the AST due to its sequential, statement-oriented structure.

The DFG optimizer operates on combinational logic only. For information about other optimization passes, see [Gate-Level Optimization](#4.4) and [Logic Ordering](#4.6). For the overall transformation pipeline, see [Transformation Pass Architecture](#4.1).

Sources: [src/V3DfgOptimizer.cpp:1-20](), [src/V3DfgPasses.h:1-92]()

## System Architecture

The DFG optimization system consists of several major components working together in a pipeline managed by `DataflowOptimize` [src/V3DfgOptimizer.cpp:34-155]:

```mermaid
graph TB
    subgraph "Entry_Point_Space"
        DataflowOptimize["DataflowOptimize::optimize\nsrc/V3DfgOptimizer.cpp"]
    end
    
    subgraph "Conversion_Space"
        AstToDfgVisitor["AstToDfgVisitor\nsrc/V3DfgAstToDfg.cpp"]
        V3DfgSynthesize["V3DfgPasses::synthesize\nsrc/V3DfgSynthesize.cpp"]
        DfgToAstVisitor["DfgToAstVisitor\nsrc/V3DfgDfgToAst.cpp"]
    end
    
    subgraph "DFG_Core_Space"
        DfgGraph["DfgGraph\nsrc/V3Dfg.h"]
        DfgVertex["DfgVertex hierarchy\nsrc/V3Dfg.h"]
    end
    
    subgraph "Optimization_Pass_Space"
        removeUnobservable["V3DfgPasses::removeUnobservable\nsrc/V3DfgPasses.cpp"]
        breakCycles["V3DfgPasses::breakCycles\nsrc/V3DfgBreakCycles.cpp"]
        peephole["V3DfgPasses::peephole\nsrc/V3DfgPeephole.cpp"]
        cse["V3DfgPasses::cse\nsrc/V3DfgCse.cpp"]
        regularize["V3DfgPasses::regularize\nsrc/V3DfgRegularize.cpp"]
    end
    
    DataflowOptimize --> AstToDfgVisitor
    AstToDfgVisitor --> DfgGraph
    DfgGraph --> removeUnobservable
    removeUnobservable --> V3DfgSynthesize
    V3DfgSynthesize --> breakCycles
    breakCycles --> peephole
    peephole --> cse
    cse --> regularize
    regularize --> DfgToAstVisitor
    DfgToAstVisitor --> DataflowOptimize
    
    DfgGraph --> DfgVertex
```

**System Architecture: DFG Optimization Pipeline and Code Entities**

The optimizer runs either pre-V3Scope (per module) or post-V3Scope (entire netlist). The `DataflowOptimize` class in `src/V3DfgOptimizer.cpp` orchestrates the entire process, managing context and applying passes in sequence [src/V3DfgOptimizer.cpp:111-155].

Sources: [src/V3DfgOptimizer.cpp:34-155](), [src/V3DfgPasses.cpp:29-115]()

## DFG Graph Structure

### Core Classes

The DFG representation is built around a type-safe, efficient graph structure where vertices own their input edges [src/V3Dfg.h:17-21]:

```mermaid
classDiagram
    class DfgGraph {
        +List~DfgVertexVar~ m_varVertices
        +List~DfgConst~ m_constVertices  
        +List~DfgVertex~ m_opVertices
        +size_t m_size
        +addVertex(vtx)
        +removeVertex(vtx)
        +forEachVertex(f)
        +makeUserMap~T~()
    }
    
    class DfgVertex {
        <<abstract>>
        +FileLine* m_filelinep
        +DfgDataType m_dtype
        +VDfgType m_type
        +DfgEdge::List m_sinks
        +inputp(i) DfgVertex*
        +hasSinks() bool
        +replaceWith(vtxp)
        +foreachSource(f)
        +foreachSink(f)
    }
    
    class DfgEdge {
        -DfgVertex* m_srcp
        -DfgVertex* const m_dstp
        +relinkSrcp(vtxp)
        +unlinkSrcp()
    }
    
    class DfgVertexVar {
        -AstVarScope* const m_vscp
        +srcp() DfgVertex*
        +defaultp() DfgVertex*
        +isObserved() bool
        +hasExtRdRefs() bool
        +hasModWrRefs() bool
    }
    
    class DfgConst {
        +V3Number num
        +isZero() bool
        +isOnes() bool
        +toU32() uint32_t
    }
    
    DfgGraph o-- "*" DfgVertex : contains
    DfgVertex *-- "*" DfgEdge : owns inputs
    DfgEdge --> DfgVertex : srcp
    DfgEdge --> DfgVertex : dstp
    DfgVertex <|-- DfgVertexVar
    DfgVertex <|-- DfgConst
    DfgVertexVar <|-- DfgVarPacked
    DfgVertexVar <|-- DfgVarArray
```

**Core DFG Data Structures and Code Entities**

The `DfgGraph` maintains separate lists for variables, constants, and operations [src/V3Dfg.h:350-410]. Each `DfgVertex` embeds its input edge storage using `DfgInlineEdgeStorage` or variadic containers, allowing fast direct index access [src/V3Dfg.h:126-174].

Sources: [src/V3Dfg.h:76-174](), [src/V3Dfg.cpp:31-101]()

### Vertex Type Hierarchy

`DfgVertex` subclasses represent operations and values generated via `astgen` macros [src/V3Dfg.h:23-25, src/V3DfgVertices.h:39-44]:

| Category | Base Class | Examples | Purpose |
|----------|-----------|----------|---------|
| Variables | `DfgVertexVar` [src/V3DfgVertices.h:48]() | `DfgVarPacked`, `DfgVarArray` [src/V3Dfg.cpp:107-108]() | Represent `AstVar`/`AstVarScope` |
| Constants | `DfgConst` [src/V3Dfg.h:350]() | - | Hold `V3Number` values |
| Unary | `DfgVertexUnary` | `DfgNot`, `DfgRedAnd` [src/V3DfgPeephole.cpp:59]() | Single-input operations |
| Binary | `DfgVertexBinary` | `DfgAdd`, `DfgAnd` [src/V3DfgPeephole.cpp:59-79]() | Two-input operations |
| Special | `DfgSel` | `DfgSel`, `DfgArraySel` [src/V3DfgSynthesize.cpp:46]() | Bit/Array selection with constant LSB |
| Splice | `DfgVertexSplice` | `DfgSplicePacked` [src/V3DfgSynthesize.cpp:154]() | Partial assignment targets |

Sources: [src/V3Dfg.h:44](), [src/V3DfgVertices.h:39-80](), [src/V3DfgSynthesize.cpp:46-53]()

### DfgUserMap System

`DfgUserMap` provides efficient per-vertex user data storage tied to generation counters [src/V3Dfg.h:610-682]:

```mermaid
graph LR
    DfgGraph["DfgGraph src/V3Dfg.h"] --> makeUserMap["makeUserMap&lt;T&gt;()"]
    makeUserMap --> DfgUserMap["DfgUserMap&lt;T&gt;"]
    DfgUserMap --> access["operator[] or at()"]
    access --> storage["DfgVertex::m_userStorage\n+ m_userGeneration"]
    
    storage -.->|"fitsSpaceAllocatedFor"| inlineStore["Store inline in void*"]
    storage -.->|"too large"| heapStore["Allocate on heap"]
```

**DfgUserMap Memory Management**

The user map system provides generation-based storage that automatically initializes on first access. Only one user map can be active per graph at a time [src/V3Dfg.h:610-682].

Sources: [src/V3Dfg.h:59-72](), [src/V3Dfg.h:610-682]()

## Conversion Pipeline

### AST to DFG Conversion

The `AstToDfgVisitor` converts combinational logic from AST to DFG [src/V3DfgAstToDfg.cpp:96-106]:

```mermaid
graph TB
    subgraph "Input_Space"
        AstModule["AstModule or AstNetlist\nsrc/V3DfgAstToDfg.cpp"]
        AstAlways["AstAlways blocks\n(combinational)"]
    end
    
    subgraph "Analysis_Space"
        CfgBuild["Build CfgGraph\nV3Cfg"]
        LiveAnalysis["Compute live variables\nV3Cfg::liveVarScopes"]
        GatherWritten["gatherWritten\nsrc/V3DfgAstToDfg.cpp"]
    end
    
    subgraph "DFG_Creation_Space"
        CreateDfgLogic["Create DfgLogic vertex"]
        CreateVars["Create DfgVertexVar\ngetVarVertex()"]
        ConnectInputs["addAstRefs / AstToDfgAddAstRefs\nsrc/V3DfgAstToDfg.cpp"]
    end
    
    AstModule --> AstAlways
    AstAlways --> CfgBuild
    CfgBuild --> LiveAnalysis
    GatherWritten --> CreateDfgLogic
    LiveAnalysis --> CreateDfgLogic
    CreateDfgLogic --> CreateVars
    CreateVars --> ConnectInputs
```

**AST to DFG Conversion Process and Code Entities**

The conversion process handles combinational `AstAlways` blocks by building a Control Flow Graph (`CfgGraph`) to perform liveness analysis (`V3Cfg::liveVarScopes`), determining inputs and outputs [src/V3DfgAstToDfg.cpp:167-175].

Sources: [src/V3DfgAstToDfg.cpp:33-175]()

### DFG Logic Synthesis

`DfgLogic` vertices are synthesized into primitive DFG operations via `V3DfgPasses::synthesize()` [src/V3DfgSynthesize.cpp:17-20]:

```mermaid
graph TB
    DfgLogicVertex["DfgLogic vertex\nsrc/V3Dfg.h"] --> Traverse["AstToDfgConverter\nsrc/V3DfgSynthesize.cpp"]
    
    subgraph "Conversion_Space"
        Convert["iterate(nodep)\nconvertRValue / convertLValue"]
        MakeVertex["makeVertex\nsrc/V3DfgSynthesize.cpp"]
    end
    
    Traverse --> Convert
    Convert --> MakeVertex
    MakeVertex --> Result["Primitive DfgVertex nodes"]
```

**DfgLogic Synthesis to Primitive Operations**

The synthesis pass uses `AstToDfgConverter` to recursively convert AST expressions into primitive DFG nodes, creating temporary variables for partial assignments (`createTmp`) [src/V3DfgSynthesize.cpp:58-150].

Sources: [src/V3DfgSynthesize.cpp:38-166]()

### DFG to AST Conversion

The `DfgToAstVisitor` converts the optimized graph back to AST statements and assignments [src/V3DfgDfgToAst.cpp:1-305].

Sources: [src/V3DfgDfgToAst.cpp:1-305](), [src/V3DfgRegularize.cpp:29-191]()

## Optimization Passes

### Pass Orchestration

The `DataflowOptimize::optimize()` method orchestrates the optimization passes sequentially [src/V3DfgOptimizer.cpp:111-155]:

```mermaid
graph TB
    Input["Input: DfgGraph"] --> RemoveUnobs["V3DfgPasses::removeUnobservable\nsrc/V3DfgPasses.cpp"]
    RemoveUnobs --> Synthesize["V3DfgPasses::synthesize\nsrc/V3DfgSynthesize.cpp"]
    Synthesize --> BreakCycles["V3DfgPasses::breakCycles\nsrc/V3DfgBreakCycles.cpp"]
    BreakCycles --> Inline["V3DfgPasses::inlineVars\nsrc/V3DfgPasses.cpp"]
    Inline --> Cse0["V3DfgPasses::cse\nsrc/V3DfgCse.cpp"]
    Cse0 --> Peephole["V3DfgPasses::peephole\nsrc/V3DfgPeephole.cpp"]
    Peephole --> Output["Output: Optimized DfgGraph"]
```

**Optimization Pass Execution Flow**

Passes run in a fixed sequence. `removeUnobservable` prunes dead logic and unobservable variables [src/V3DfgPasses.cpp:29-95], and cyclic components are isolated and processed by `breakCycles` [src/V3DfgBreakCycles.cpp:32-150, src/V3DfgOptimizer.cpp:122-126].

Sources: [src/V3DfgOptimizer.cpp:111-155](), [src/V3DfgPasses.cpp:29-172]()

### Common Subexpression Elimination (CSE) and Variable Inlining

`inlineVars` replaces variable references with their single drivers when fully defined and non-volatile [src/V3DfgPasses.cpp:166-172]. CSE merges structurally identical expressions using hash-based lookup (`V3Hash`) [src/V3DfgBreakCycles.cpp:165-171].

Sources: [src/V3DfgPasses.cpp:166-172](), [src/V3DfgCse.cpp:1-100]()

## Peephole Pattern Optimization

### Pattern Matching Infrastructure

The peephole optimizer (`V3DfgPeephole.cpp`) uses a worklist (`DfgWorklist`) and iteration queues to achieve fixed-point convergence efficiently [src/V3DfgPeephole.cpp:17-37]:

```mermaid
graph TB
    Worklist["DfgWorklist\nsrc/V3DfgPeephole.cpp"] --> Pop["Consider vertex"]
    Pop --> Match["Pattern Matchers\nsrc/V3DfgPeepholePatterns.h"]
    Match --> Transform["Apply Simplification"]
    Transform --> Worklist
```

**Peephole Pattern Matching Loop**

The optimizer maintains a work list for immediate cascading changes and an iteration list to guarantee fixed-point convergence [src/V3DfgPeephole.cpp:23-35]. Over 100 patterns are registered via `FOR_EACH_DFG_PEEPHOLE_OPTIMIZATION` [src/V3DfgPeepholePatterns.h:29-107].

Sources: [src/V3DfgPeephole.cpp:17-52](), [src/V3DfgPeepholePatterns.h:29-107]()

## Cycle Handling

### Strongly Connected Component Decomposition

`extractCyclicComponents()` separates strongly connected components (SCCs) so that acyclic subgraphs can be fully optimized while cyclic subgraphs undergo cycle breaking [src/V3DfgOptimizer.cpp:122-126, src/V3DfgBreakCycles.cpp:40-57].

`SccInfo` tracks SCC membership and updates dynamically when edges or vertices are modified during cycle breaking [src/V3DfgBreakCycles.cpp:40-148].

Sources: [src/V3DfgBreakCycles.cpp:32-149](), [src/V3DfgOptimizer.cpp:122-126]()

## Context and Statistics

`V3DfgContext` maintains compilation state, sub-contexts, and performance counters across multiple graphs [src/V3DfgContext.h:34-285]. Statistics are emitted via `V3Stats::statsStage()` at the end of each stage [src/V3DfgOptimizer.cpp:51-53].

Sources: [src/V3DfgContext.h:34-285](), [src/V3DfgOptimizer.cpp:51-73]()

---

# Page: Logic Ordering

# Logic Ordering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/V3Active.cpp](src/V3Active.cpp)
- [src/V3AstNodeStmt.h](src/V3AstNodeStmt.h)
- [src/V3Case.cpp](src/V3Case.cpp)
- [src/V3Clock.cpp](src/V3Clock.cpp)
- [src/V3Coverage.cpp](src/V3Coverage.cpp)
- [src/V3Delayed.cpp](src/V3Delayed.cpp)
- [src/V3Depth.cpp](src/V3Depth.cpp)
- [src/V3DepthBlock.cpp](src/V3DepthBlock.cpp)
- [src/V3Descope.cpp](src/V3Descope.cpp)
- [src/V3ExecGraph.cpp](src/V3ExecGraph.cpp)
- [src/V3Expand.cpp](src/V3Expand.cpp)
- [src/V3Gate.cpp](src/V3Gate.cpp)
- [src/V3Graph.cpp](src/V3Graph.cpp)
- [src/V3Graph.h](src/V3Graph.h)
- [src/V3GraphAcyc.cpp](src/V3GraphAcyc.cpp)
- [src/V3GraphAlg.cpp](src/V3GraphAlg.cpp)
- [src/V3Inline.cpp](src/V3Inline.cpp)
- [src/V3Inst.cpp](src/V3Inst.cpp)
- [src/V3Order.cpp](src/V3Order.cpp)
- [src/V3Order.h](src/V3Order.h)
- [src/V3OrderGraph.h](src/V3OrderGraph.h)
- [src/V3OrderGraphBuilder.cpp](src/V3OrderGraphBuilder.cpp)
- [src/V3OrderInternal.h](src/V3OrderInternal.h)
- [src/V3OrderMoveGraph.cpp](src/V3OrderMoveGraph.cpp)
- [src/V3OrderMoveGraph.h](src/V3OrderMoveGraph.h)
- [src/V3OrderParallel.cpp](src/V3OrderParallel.cpp)
- [src/V3OrderProcessDomains.cpp](src/V3OrderProcessDomains.cpp)
- [src/V3OrderSerial.cpp](src/V3OrderSerial.cpp)
- [src/V3Premit.cpp](src/V3Premit.cpp)
- [src/V3Sampled.cpp](src/V3Sampled.cpp)
- [src/V3Sched.cpp](src/V3Sched.cpp)
- [src/V3Sched.h](src/V3Sched.h)
- [src/V3SchedAcyclic.cpp](src/V3SchedAcyclic.cpp)
- [src/V3SchedPartition.cpp](src/V3SchedPartition.cpp)
- [src/V3SchedReplicate.cpp](src/V3SchedReplicate.cpp)
- [src/V3Scope.cpp](src/V3Scope.cpp)
- [src/V3Simulate.h](src/V3Simulate.h)
- [src/V3Slice.cpp](src/V3Slice.cpp)
- [src/V3Subst.cpp](src/V3Subst.cpp)
- [src/V3Table.cpp](src/V3Table.cpp)
- [src/V3Trace.cpp](src/V3Trace.cpp)
- [src/V3TraceDecl.cpp](src/V3TraceDecl.cpp)
- [src/V3Tristate.cpp](src/V3Tristate.cpp)
- [src/V3Unknown.cpp](src/V3Unknown.cpp)
- [src/V3VariableOrder.cpp](src/V3VariableOrder.cpp)

</details>



**Purpose**: This page details the **V3Order** transformation pass responsible for logic ordering in Verilator. It covers the design and implementation of the dependency graph infrastructure used to represent logic and variable dependencies, cycle breaking, topological ordering, parallel ordering, and variable ordering. The pass bridges from unordered logic blocks to schedulable, well-ordered evaluation functions, supporting both serial and parallel execution.

**Scope**: V3Order operates after logic blocks have been partitioned into evaluation regions and sensitivity domains by passes such as **V3Active** and **V3Delayed**. It constructs an `OrderGraph` representing data-dependencies between logic vertices and variables, removes cuttable cycles, computes a topological order of evaluation, assigns combinational logic vertices to appropriate trigger (sensitivity) domains, and generates the final ordered evaluation code as C++ function bodies. The pass handles combinational logic, clocked sequential logic, and non-blocking assignment ordering with pre/post-scheduling semantics.

---

## Overview

The **V3Order** pass transforms unordered combinational and sequential logic into correctly ordered evaluation steps, enabling cycle-accurate simulation. The key stages are:

1. **Dependency Graph Construction**: Build an `OrderGraph` with vertices representing variables (`OrderVarVertex`) and logic blocks (`OrderLogicVertex`), and edges capturing data flow dependencies.

2. **Cycle Breaking**: Remove *cuttable* edges in combinational cycles to convert the graph into a Directed Acyclic Graph (DAG) suitable for ordering.

3. **Topological Ordering**: Compute a rank ordering on the vertices to satisfy dependency constraints.

4. **Domain Assignment**: Assign combinational logic vertices to trigger domains, marking which logic runs upon which sensitivity condition.

5. **Code Generation**: Use the ordered graph to emit either serial code or build parallel execution graphs for multithreaded simulation.

The pass is driven by the key function `V3Order::order()` which returns an ordered `AstCFunc` evaluation function for the specified logic tag (e.g., `"act"`, `"nba"`).

Sources: [src/V3Order.cpp:16-116]()

---

## Entry Point and Invocation

The main entry point of the logic ordering pass is defined in `V3Order::order`:

```cpp
AstCFunc* V3Order::order(
    const std::vector<V3Sched::LogicByScope*>& logic,
    const V3Sched::TriggerKit& trigKit,
    AstVarScope* trigVscp,
    const V3Sched::CovergroupRefBindings& cgRefBindings,
    const string& tag,
    bool parallel,
    bool slow,
    const ExternalTriggersProvider& externalTriggers);
```

- **logic**: Vector of logic blocks grouped by scope and sensitivity domains.
- **trigKit**: Trigger indices data for sensitivity lists.
- **trigVscp**: Variable scope for triggers.
- **cgRefBindings**: Covergroup bindings for coverage instrumentation.
- **tag**: Identifier string for the evaluation region (e.g., `"act"`, `"nba"`).
- **parallel**: Whether to produce parallel execution code.
- **slow**: Mark if logic belongs to slow evaluation region for optimization.
- **externalTriggers**: Provider of external triggers impacting logic.

The return value is an `AstCFunc*` representing the ordered evaluation function. If no logic remains, it returns `nullptr`.

Sources: [src/V3Order.cpp:102-165]()

---

## OrderGraph Data Structure and Code Entity Mapping

The fundamental data structure for logic ordering is the `OrderGraph`, a directed graph extending from `V3Graph` and composed of specific graph nodes and edges defined in `src/V3OrderInternal.h`.

Diagram: OrderGraph Class and Entity Architecture
```mermaid
graph TB
  subgraph "Code Entity Space"
  OG["OrderGraph"]
  OV["OrderVarVertex"]
  OL["OrderLogicVertex"]
  OE["OrderEdge"]
  OM["OrderMoveGraph"]
  end

  subgraph "System Representation"
  OG -->|"contains"| OV
  OG -->|"contains"| OL
  OG -->|"connected by"| OE
  OM -->|"built from"| OG
  OV -->|"m_varScp"| VarScope["AstVarScope*"]
  OL -->|"m_nodep"| LogicNode["AstNode*"]
  end
```
Sources: [src/V3Order.cpp:84-121](), [src/V3OrderInternal.h:1-58]()

### Key Classes

| Class             | Role                                                                                  | Location and Lines                |
|-------------------|---------------------------------------------------------------------------------------|---------------------------------|
| `OrderGraph`      | Graph containing variable and logic vertices with dependency edges                   | `src/V3OrderInternal.h:1-150`   |
| `OrderVarVertex`  | Vertex representing a single variable scope (`AstVarScope*`)                         | `src/V3OrderInternal.h:49-60`   |
| `OrderLogicVertex`| Vertex representing a logic block to be scheduled; holds trigger and domain info     | `src/V3OrderInternal.h:62-73`   |
| `OrderEdge`       | An edge indicating a data dependency between vertices. Cutable edges may be broken to break cycles | `src/V3OrderInternal.h:75-80`   |

Sources: [src/V3OrderInternal.h:1-58]()

---

## Dependency Graph Construction

The graph construction phase builds the `OrderGraph` starting from scheduled logic blocks. The `buildOrderGraph()` function analyzes logic and variables accessed or assigned, constructing edges to capture data dependencies for sequential and combinational logic.

Sources: [src/V3Order.cpp:110-112]()

---

## Cycle Breaking and Topological Ordering

Once the `OrderGraph` is built, the next step is to produce an acyclic graph and compute vertex ranks.

Diagram: Cycle Breaking and Topological Sorting Dataflow
```mermaid
graph LR
  subgraph "Pipeline Execution"
  A["OrderGraph"] --> B["OrderGraph::acyclic"]
  B --> C["OrderGraph::order"]
  C --> D["Ranked OrderGraph"]
  end
```
Sources: [src/V3Order.cpp:84-98]()

### Cycle Breaking (`acyclic()`)

The method `graph.acyclic()` breaks cycles by removing edges marked *cutable* (soft constraints). Hard logic cycles in combinational paths are eliminated prior to this pass by passes such as `V3SchedAcyclic`.

Sources: [src/V3Order.cpp:88-92]()

### Topological Sorting (`order()`)

After cycles are broken, `graph.order()` performs a topological sorting, assigning ranks to vertices to satisfy data dependencies.

Sources: [src/V3Order.cpp:95-97]()

---

## Domain Assignment for Combinational Logic

Combinational logic vertices are assigned to **trigger domains** to ensure evaluation when their inputs change, managed via `processDomains()`.

Sources: [src/V3Order.cpp:115-116]()

---

## Code Generation and Execution Pipeline

After ordering and assigning domains, the logic is extracted and emitted as C++ code either serially via `createSerial()` or in parallel via `createParallel()`.

Diagram: Code Generation Code Entity Flow
```mermaid
graph TB
  subgraph "Code Entity Space"
  OG["OrderGraph"] --> IMG["OrderMoveGraph::build"]
  IMG -->|parallel=true| CP["V3Order::createParallel"]
  IMG -->|parallel=false| CS["V3Order::createSerial"]
  CP --> EG["AstExecGraph"]
  CS --> Stmts["AstNodeStmt*"]
  EG --> Func["AstCFunc*"]
  Stmts --> Func
  end
```
Sources: [src/V3Order.cpp:117-130](), [src/V3OrderSerial.cpp:1-70](), [src/V3OrderParallel.cpp:1-328]()

Sources: [src/V3Order.cpp:117-130](), [src/V3OrderSerial.cpp:1-70](), [src/V3OrderParallel.cpp:1-328]()

---

## OrderMoveGraph: Statement Extraction

Between ordering and code emission, the `OrderMoveGraph` abstraction is built from the ordered `OrderGraph` to manage safe statement extraction without violating dependencies.

Sources: [src/V3Order.cpp:118-120]()

---

## Integration with V3Sched

The `V3Order` pass is invoked by `V3Sched` for various scheduling regions (e.g., active, nba, settle).

Sources: [src/V3Order.cpp:102-155]()

---

## Debugging and Visualization

V3Order supports detailed debug visualizations through `.dot` file generation when graph dump levels are enabled.

Sources: [src/V3Order.cpp:86-98](), [src/V3Order.cpp:135-137]()

---

## Key Implementation Files

| Filename                    | Description                                                           |
|-----------------------------|---------------------------------------------------------------------|
| `src/V3Order.cpp`            | Main ordering algorithm, entry point, invocation                    |
| `src/V3OrderInternal.h`      | Internal graph classes (`OrderGraph`, `OrderVarVertex`, `OrderLogicVertex`, `OrderEdge`) |
| `src/V3Order.h`              | Header with external order function declarations                    |
| `src/V3OrderSerial.cpp`      | Serial code generation from the ordered `OrderMoveGraph`           |
| `src/V3OrderParallel.cpp`    | Parallel code generation, builds execution graph from ordered graph |
| `src/V3OrderProcessDomains.cpp` | Assigns combinational logic to trigger domains                        |
| `src/V3ExecGraph.cpp`        | Builds execution graphs for parallel evaluation                     |
| `src/V3ExecGraph.h`          | Interface and data structures for execution graphs                  |

Sources: [src/V3Order.cpp:1-165](), [src/V3OrderInternal.h:1-58]()

---

## Algorithm Summary

| Step | Description                                                                                      |
|-------|------------------------------------------------------------------------------------------------|
| 1     | **Input**: Receive unordered logic blocks partitioned by triggers and evaluation regions       |
| 2     | **Build OrderGraph**: Create vertices for variables and logic, add edges for reads/writes       |
| 3     | **Cycle Break**: Remove *cutable* edges to eliminate soft cycles                               |
| 4     | **Topological Sort**: Assign ranks ensuring data dependencies are met                          |
| 5     | **Domain Assignment**: Assign combinational logic to trigger domains                           |
| 6     | **Build OrderMoveGraph**: Transforms `OrderGraph` for statement extraction                     |
| 7     | **Code Generation**: Extract ordered statements serially or build parallel execution graphs    |
| 8     | **Output**: Produce an `AstCFunc*` representing the ordered evaluation function                |

Sources: [src/V3Order.cpp:102-165]()

---

# Page: Other Transformations

# Other Transformations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nodist/log_changes](nodist/log_changes)
- [src/V3Active.cpp](src/V3Active.cpp)
- [src/V3Case.cpp](src/V3Case.cpp)
- [src/V3Clean.cpp](src/V3Clean.cpp)
- [src/V3Clock.cpp](src/V3Clock.cpp)
- [src/V3Coverage.cpp](src/V3Coverage.cpp)
- [src/V3Delayed.cpp](src/V3Delayed.cpp)
- [src/V3Depth.cpp](src/V3Depth.cpp)
- [src/V3DepthBlock.cpp](src/V3DepthBlock.cpp)
- [src/V3Descope.cpp](src/V3Descope.cpp)
- [src/V3Expand.cpp](src/V3Expand.cpp)
- [src/V3Force.cpp](src/V3Force.cpp)
- [src/V3Gate.cpp](src/V3Gate.cpp)
- [src/V3Graph.cpp](src/V3Graph.cpp)
- [src/V3Graph.h](src/V3Graph.h)
- [src/V3GraphAcyc.cpp](src/V3GraphAcyc.cpp)
- [src/V3GraphAlg.cpp](src/V3GraphAlg.cpp)
- [src/V3Inline.cpp](src/V3Inline.cpp)
- [src/V3Inst.cpp](src/V3Inst.cpp)
- [src/V3LiftExpr.cpp](src/V3LiftExpr.cpp)
- [src/V3Order.cpp](src/V3Order.cpp)
- [src/V3OrderGraph.h](src/V3OrderGraph.h)
- [src/V3Premit.cpp](src/V3Premit.cpp)
- [src/V3Scope.cpp](src/V3Scope.cpp)
- [src/V3Simulate.h](src/V3Simulate.h)
- [src/V3Slice.cpp](src/V3Slice.cpp)
- [src/V3Split.cpp](src/V3Split.cpp)
- [src/V3Subst.cpp](src/V3Subst.cpp)
- [src/V3Table.cpp](src/V3Table.cpp)
- [src/V3Trace.cpp](src/V3Trace.cpp)
- [src/V3TraceDecl.cpp](src/V3TraceDecl.cpp)
- [src/V3Tristate.cpp](src/V3Tristate.cpp)
- [src/V3Undriven.cpp](src/V3Undriven.cpp)
- [src/V3Unknown.cpp](src/V3Unknown.cpp)
- [test_regress/t/t_covergroup_inst_churn.v](test_regress/t/t_covergroup_inst_churn.v)
- [test_regress/t/t_covergroup_inst_handle.v](test_regress/t/t_covergroup_inst_handle.v)
- [test_regress/t/t_covergroup_inst_lifetime.v](test_regress/t/t_covergroup_inst_lifetime.v)
- [test_regress/t/t_covergroup_inst_retain.v](test_regress/t/t_covergroup_inst_retain.v)
- [test_regress/t/t_covergroup_inst_retire.v](test_regress/t/t_covergroup_inst_retire.v)
- [test_regress/t/t_covergroup_ref_bind.v](test_regress/t/t_covergroup_ref_bind.v)
- [test_regress/t/t_covergroup_ref_bind_lvalue.py](test_regress/t/t_covergroup_ref_bind_lvalue.py)
- [test_regress/t/t_covergroup_ref_bind_lvalue.v](test_regress/t/t_covergroup_ref_bind_lvalue.v)
- [test_regress/t/t_covergroup_sample_comb_loop.v](test_regress/t/t_covergroup_sample_comb_loop.v)
- [test_regress/t/t_covergroup_sample_order.v](test_regress/t/t_covergroup_sample_order.v)
- [test_regress/t/t_force_assign.py](test_regress/t/t_force_assign.py)
- [test_regress/t/t_force_assign.v](test_regress/t/t_force_assign.v)
- [test_regress/t/t_force_struct_trace.py](test_regress/t/t_force_struct_trace.py)
- [test_regress/t/t_force_struct_trace.v](test_regress/t/t_force_struct_trace.v)
- [test_regress/t/t_force_wide_sel.py](test_regress/t/t_force_wide_sel.py)
- [test_regress/t/t_force_wide_sel.v](test_regress/t/t_force_wide_sel.v)
- [test_regress/t/t_forceable_array_copy.py](test_regress/t/t_forceable_array_copy.py)
- [test_regress/t/t_forceable_array_copy.v](test_regress/t/t_forceable_array_copy.v)
- [test_regress/t/t_forceable_array_cycle.py](test_regress/t/t_forceable_array_cycle.py)
- [test_regress/t/t_forceable_array_cycle.v](test_regress/t/t_forceable_array_cycle.v)
- [test_regress/t/t_forceable_array_sched.py](test_regress/t/t_forceable_array_sched.py)
- [test_regress/t/t_opt_lift_expr.cpp](test_regress/t/t_opt_lift_expr.cpp)
- [test_regress/t/t_wait_method_recheck.py](test_regress/t/t_wait_method_recheck.py)
- [test_regress/t/t_wait_method_recheck.v](test_regress/t/t_wait_method_recheck.v)

</details>



## Purpose and Scope

This page documents the remaining transformation passes in Verilator's compilation pipeline that perform specialized code transformations. These passes operate after core semantic analysis and before final code generation, handling non-blocking assignment conversion, tristate logic expansion, domain classification, scope hierarchy creation, expression optimization, special value handling, code preparation, case statement optimization, splitting, force/release handling, and undriven signal checking.

Sources: [src/V3Delayed.cpp:1-114](), [src/V3Tristate.cpp:1-118](), [src/V3Active.cpp:1-27](), [src/V3Scope.cpp:1-22](), [src/V3Descope.cpp:1-23](), [src/V3Subst.cpp:1-23](), [src/V3Table.cpp:1-22](), [src/V3Unknown.cpp:1-29](), [src/V3Expand.cpp:1-26](), [src/V3Premit.cpp:1-25](), [src/V3Depth.cpp:1-20](), [src/V3Clock.cpp:1-20](), [src/V3Split.cpp:1-16](), [src/V3Clean.cpp:1-25](), [src/V3Force.cpp:1-33](), [src/V3LiftExpr.cpp:1-16](), [src/V3Undriven.cpp:1-20]()

## Transformation Pass Categories

The transformation passes covered here group into several functional categories bridging abstract syntax tree manipulation to emission-ready structures:

Diagram: Transformation Pass Interaction Flow
```mermaid
graph TB
    subgraph "NBA & Timing"
        DELAYED["V3Delayed"]
    end
    
    subgraph "Logic Expansion"
        TRISTATE["V3Tristate"]
        UNKNOWN["V3Unknown"]
        EXPAND["V3Expand"]
        CASE["V3Case"]
    end
    
    subgraph "Domain Management"
        ACTIVE["V3Active"]
        SCOPE["V3Scope"]
        DESCOPE["V3Descope"]
    end
    
    subgraph "Expression Optimization"
        SUBST["V3Subst"]
        TABLE["V3Table"]
        LIFTEXPR["V3LiftExpr"]
    end
    
    subgraph "Code Preparation"
        PREMIT["V3Premit"]
        DEPTH["V3Depth"]
        SPLIT["V3Split"]
        CLEAN["V3Clean"]
        FORCE["V3Force"]
        CLOCK["V3Clock"]
        UNDRIVEN["V3Undriven"]
    end
    
    DELAYED --> ACTIVE
    TRISTATE --> ACTIVE
    UNKNOWN --> PREMIT
    EXPAND --> PREMIT
    CASE --> PREMIT
    ACTIVE --> SCOPE
    SCOPE --> SUBST
    TABLE --> PREMIT
    SUBST --> TABLE
    PREMIT --> DEPTH
    SPLIT --> PREMIT
    CLEAN --> PREMIT
    FORCE --> PREMIT
    CLOCK --> PREMIT
    UNDRIVEN --> PREMIT
    DESCOPE --> "Later passes"
    LIFTEXPR --> PREMIT
```

Sources: [src/V3Delayed.cpp:16-113](), [src/V3Tristate.cpp:16-118](), [src/V3Active.cpp:16-27](), [src/V3Scope.cpp:16-22](), [src/V3Descope.cpp:16-23](), [src/V3Subst.cpp:16-23](), [src/V3Table.cpp:16-22](), [src/V3Unknown.cpp:16-29](), [src/V3Expand.cpp:16-26](), [src/V3Premit.cpp:16-25](), [src/V3Depth.cpp:16-20](), [src/V3Clock.cpp:16-20](), [src/V3Split.cpp:16-16](), [src/V3Clean.cpp:16-25](), [src/V3Force.cpp:16-33](), [src/V3LiftExpr.cpp:1-16](), [src/V3Undriven.cpp:1-20]()

## V3Delayed: Non-Blocking Assignment Handling

### Overview

`V3Delayed` converts non-blocking assignments (NBAs), represented by `AstAssignDly` nodes, into temporaries and specially scheduled blocks [src/V3Delayed.cpp:16-113](). This implements SystemVerilog NBA semantics where assignments occur in a later simulation region than blocking assignments.

Sources: [src/V3Delayed.cpp:16-113]()

### NBA Conversion Schemes

`V3Delayed` analyzes all NBAs in the design via `DelayedVisitor` and chooses one of several conversion schemes stored in `VarScopeInfo` [src/V3Delayed.cpp:134-161]().

Diagram: NBA Scheme Selection Logic
```mermaid
graph TB
    START["Analyze NBA target variable"] --> SUSPFORK{In suspendable<br/>or fork?}
    SUSPFORK -->|Yes| FUNIQUE["Scheme::FlagUnique"]
    SUSPFORK -->|No| UNPACK{Unpacked array?}
    UNPACK -->|Yes| INLOOP{In loop?}
    INLOOP -->|Yes| QPARTIAL["Scheme::ValueQueuePartial"]
    INLOOP -->|No| SHARED["Scheme::FlagShared"]
    UNPACK -->|No| PARTIAL{Partial update<br/>& blocking writes?}
    PARTIAL -->|Yes| MASKED["Scheme::ShadowVarMasked"]
    PARTIAL -->|No| SHADOW["Scheme::ShadowVar"]
```

Sources: [src/V3Delayed.cpp:134-148](), [src/V3Delayed.cpp:149-227]()

### Shadow Variable and Masked Schemes

- **Shadow Variable**: Converts `LHS <= RHS` using `__Vdly__LHS` pre-scheduled assignment and post-scheduled commit [src/V3Delayed.cpp:47-57]().
- **Shadow Variable Masked**: Used for packed variables with both blocking and non-blocking updates, employing `__VdlyMask__LHS` to merge updates correctly [src/V3Delayed.cpp:74-85]().

Sources: [src/V3Delayed.cpp:47-85](), [src/V3Delayed.cpp:187-209]()

## V3Tristate: Tristate Logic Conversion

### Overview

`V3Tristate` expands tristate logic (inout ports, high-impedance values) into explicit two-state drivers with separate value and enable signals (`__out` and `__en`) [src/V3Tristate.cpp:16-118]().

Sources: [src/V3Tristate.cpp:16-118]()

### Tristate Propagation Graph

`TristateGraph` tracks propagation using `TristateVertex` instances, pushing Z constants and inout port attributes forward through the netlist [src/V3Tristate.cpp:180-270]().

Sources: [src/V3Tristate.cpp:180-270]()

## V3Active: Sensitivity Domain Splitting

### Overview

`V3Active` splits always blocks and continuous assignments into sensitivity domains (`IACTIVE`, combinational `SACTIVE`, sequential `SACTIVE`) [src/V3Active.cpp:16-27](). It also performs latch detection by analyzing basic blocks and branch control flow paths [src/V3Active.cpp:45-174]().

Sources: [src/V3Active.cpp:16-174]()

## V3Table: Lookup Table Generation

### Overview

`V3Table` identifies large blocks of combinational logic and replaces them with lookup tables evaluated via `SimulateVisitor` [src/V3Simulate.h:70-154](). It checks statement counts against table sizes before extracting evaluation results into constant arrays [src/V3Table.cpp:16-426]().

Sources: [src/V3Table.cpp:16-426](), [src/V3Simulate.h:70-154]()

## V3Unknown: Special Value Handling

### Overview

`V3Unknown` handles X and Z values by substituting uninitialized constant X expressions with module-level random variables (`__Vxrand_*`) and inserting array bounds checks for safety [src/V3Unknown.cpp:16-235]().

Sources: [src/V3Unknown.cpp:16-235]()

## V3Premit: Pre-Emission Transformations

### Overview

`V3Premit` prepares the AST for emission by creating `STMTTEMP` variables for wide expressions (>64 bits) and extracting static constants (≥256 bits, two-state) into the `AstConstPool` [src/V3Premit.cpp:16-141]().

Sources: [src/V3Premit.cpp:16-141]()

## V3Expand: Wide Operation Expansion

### Overview

`V3Expand` expands wide operations (wider than 64 bits) into word-by-word operations using `AstWordSel` nodes, respecting the `expandLimit` configuration [src/V3Expand.cpp:16-1306]().

Sources: [src/V3Expand.cpp:16-1306]()

## V3Depth: Expression Depth Limiting

### Overview

`V3Depth` and `V3DepthBlock` limit expression and statement nesting depth by introducing intermediate temporaries, preventing C++ compiler stack overflow or compilation bottlenecks [src/V3Depth.cpp:16-153](), [src/V3DepthBlock.cpp:28-121]().

Sources: [src/V3Depth.cpp:16-153](), [src/V3DepthBlock.cpp:28-121]()

## V3Case: Case Statement Optimization

### Overview

`V3Case` transforms `case`, `casex`, and `casez` statements into optimized `if-else` trees, lookup tables, or priority encoders using `CaseVisitor` and `CaseLintVisitor` [src/V3Case.cpp:16-164]().

Sources: [src/V3Case.cpp:16-164]()

## V3Split: Always Block Splitting

### Overview

`V3Split` divides large `always` blocks into independent connected components based on a statement-and-variable dependency graph, improving scheduling and optimization granularity [src/V3Split.cpp:16-172]().

Sources: [src/V3Split.cpp:16-172]()

## V3Clean: Operand Cleaning

### Overview

`V3Clean` tracks `CleanState` (`CS_UNKNOWN`, `CS_CLEAN`, `CS_DIRTY`) to insert masking `AstAnd` nodes (`insertClean`) where narrow Verilog operands require zero-extension before C++ operations [src/V3Clean.cpp:16-158]().

Sources: [src/V3Clean.cpp:16-158]()

## V3Force: Force/Release Handling

### Overview

`V3Force` implements Verilator's force and release mechanisms by introducing `VlForceVec` runtime objects, shadow variables (`__VforceRHS`), and rewriting variable reads to return forced values [src/V3Force.cpp:16-157]().

Sources: [src/V3Force.cpp:16-157]()

## V3LiftExpr: Expression Lifting

### Overview

`V3LiftExpr` identifies common subexpressions within basic blocks and lifts them into temporary variables to eliminate redundant recomputation prior to DFG construction [src/V3LiftExpr.cpp:1-100]().

Sources: [src/V3LiftExpr.cpp:1-100]()

## V3Undriven: Undriven Signal Detection

### Overview

`V3Undriven` analyzes netlists to detect variables and signals that are never driven or assigned, issuing warnings (`UNDRIVEN`) where appropriate [src/V3Undriven.cpp:1-20]().

Sources: [src/V3Undriven.cpp:1-20]()

## Pass Interactions and Dependencies

Transformation passes interact sequentially, ensuring correct semantic lowering before emitter phases:

Diagram: Transformation Pipeline Order
```mermaid
graph TB
    DELAYED["V3Delayed"] --> TRISTATE["V3Tristate"]
    TRISTATE --> ACTIVE["V3Active"]
    ACTIVE --> SCOPE["V3Scope"]
    SCOPE --> ORDER["V3Order"]
    ORDER --> CLOCK["V3Clock"]
    CLOCK --> EXPAND["V3Expand"]
    EXPAND --> TABLE["V3Table"]
    TABLE --> SUBST["V3Subst"]
    SUBST --> LIFTEXPR["V3LiftExpr"]
    LIFTEXPR --> PREMIT["V3Premit"]
    PREMIT --> DEPTH["V3Depth"]
    DEPTH --> CLEAN["V3Clean"]
    CLEAN --> FORCE["V3Force"]
    FORCE --> UNDRIVEN["V3Undriven"]
    UNDRIVEN --> DESCOPE["V3Descope"]
    DESCOPE --> EMIT["V3EmitC"]
```

Sources: [src/V3Delayed.cpp:1-46](), [src/V3Tristate.cpp:1-57](), [src/V3Active.cpp:1-27](), [src/V3Scope.cpp:1-22](), [src/V3Order.cpp:108-165](), [src/V3Clock.cpp:1-20](), [src/V3Expand.cpp:1-26](), [src/V3Table.cpp:1-22](), [src/V3Subst.cpp:1-23](), [src/V3Premit.cpp:1-25](), [src/V3Depth.cpp:1-20](), [src/V3Clean.cpp:1-25](), [src/V3Force.cpp:1-33](), [src/V3Undriven.cpp:1-20](), [src/V3Descope.cpp:1-23]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/verilated_random.cpp](include/verilated_random.cpp)
- [include/verilated_random.h](include/verilated_random.h)
- [include/verilated_timing.cpp](include/verilated_timing.cpp)
- [include/verilated_timing.h](include/verilated_timing.h)
- [src/V3Assert.cpp](src/V3Assert.cpp)
- [src/V3AssertNfa.cpp](src/V3AssertNfa.cpp)
- [src/V3AssertPre.cpp](src/V3AssertPre.cpp)
- [src/V3AstAttr.h](src/V3AstAttr.h)
- [src/V3Randomize.cpp](src/V3Randomize.cpp)
- [src/V3SchedTiming.cpp](src/V3SchedTiming.cpp)
- [src/V3SenExprBuilder.h](src/V3SenExprBuilder.h)
- [src/V3Timing.cpp](src/V3Timing.cpp)
- [test_regress/t/t_assert_always_unbounded.v](test_regress/t/t_assert_always_unbounded.v)
- [test_regress/t/t_assert_consec_rep.v](test_regress/t/t_assert_consec_rep.v)
- [test_regress/t/t_assert_consec_rep_large.py](test_regress/t/t_assert_consec_rep_large.py)
- [test_regress/t/t_assert_consec_rep_large.v](test_regress/t/t_assert_consec_rep_large.v)
- [test_regress/t/t_assert_disable_iff_async.py](test_regress/t/t_assert_disable_iff_async.py)
- [test_regress/t/t_assert_disable_iff_async.v](test_regress/t/t_assert_disable_iff_async.v)
- [test_regress/t/t_assert_goto_rep.v](test_regress/t/t_assert_goto_rep.v)
- [test_regress/t/t_class_member_sens.v](test_regress/t/t_class_member_sens.v)
- [test_regress/t/t_class_trigger_null.py](test_regress/t/t_class_trigger_null.py)
- [test_regress/t/t_class_trigger_null.v](test_regress/t/t_class_trigger_null.v)
- [test_regress/t/t_cover_sequence.v](test_regress/t/t_cover_sequence.v)
- [test_regress/t/t_event_assoc.py](test_regress/t/t_event_assoc.py)
- [test_regress/t/t_event_assoc.v](test_regress/t/t_event_assoc.v)
- [test_regress/t/t_finish_stops_nonfinal.py](test_regress/t/t_finish_stops_nonfinal.py)
- [test_regress/t/t_finish_stops_nonfinal.v](test_regress/t/t_finish_stops_nonfinal.v)
- [test_regress/t/t_process_kill_finished.py](test_regress/t/t_process_kill_finished.py)
- [test_regress/t/t_process_kill_finished.v](test_regress/t/t_process_kill_finished.v)
- [test_regress/t/t_prop_always.v](test_regress/t/t_prop_always.v)
- [test_regress/t/t_prop_always_wide.py](test_regress/t/t_prop_always_wide.py)
- [test_regress/t/t_prop_always_wide.v](test_regress/t/t_prop_always_wide.v)
- [test_regress/t/t_prop_followed_by.v](test_regress/t/t_prop_followed_by.v)
- [test_regress/t/t_prop_s_always_liveness.out](test_regress/t/t_prop_s_always_liveness.out)
- [test_regress/t/t_prop_s_always_liveness.v](test_regress/t/t_prop_s_always_liveness.v)
- [test_regress/t/t_property_if_else.py](test_regress/t/t_property_if_else.py)
- [test_regress/t/t_property_if_else.v](test_regress/t/t_property_if_else.v)
- [test_regress/t/t_property_nfa_counts.v](test_regress/t/t_property_nfa_counts.v)
- [test_regress/t/t_property_nfa_stop_error_limit_crossing.out](test_regress/t/t_property_nfa_stop_error_limit_crossing.out)
- [test_regress/t/t_property_pexpr_parse_unsup.out](test_regress/t/t_property_pexpr_parse_unsup.out)
- [test_regress/t/t_sched_noninlined_func_suspendable.py](test_regress/t/t_sched_noninlined_func_suspendable.py)
- [test_regress/t/t_sched_noninlined_func_suspendable.v](test_regress/t/t_sched_noninlined_func_suspendable.v)
- [test_regress/t/t_timing_class.v](test_regress/t/t_timing_class.v)
- [test_regress/t/t_timing_debug1.out](test_regress/t/t_timing_debug1.out)
- [test_regress/t/t_timing_debug2.out](test_regress/t/t_timing_debug2.out)

</details>



## Overview and Purpose

Verilator's advanced features implement complex SystemVerilog capabilities that require sophisticated compilation transformations and runtime support. Unlike basic synthesis features, these features handle event scheduling, time-based concurrency, constrained randomization, formal assertions, coverage instrumentation, and waveform tracing. 

These capabilities bridge standard synthesizable RTL and full simulation semantics, requiring deep Abstract Syntax Tree (AST) rewrites and dedicated runtime libraries.

**Sources:** [src/V3Sched.cpp:17-34](), [src/V3Timing.cpp:15-60](), [src/V3Randomize.cpp:16-30]()

---

## Compilation Pipeline Integration

Advanced features execute as distinct passes in Verilator's compilation pipeline, positioned between optimization and code generation.

```mermaid
graph LR
    subgraph "Compilation Pipeline"
        direction LR
        subgraph "Frontend & Opt"
            AST["AstNetlist"]
            GATE["V3Gate"]
        end
        subgraph "Advanced Passes"
            RANDOMIZE["V3Randomize"]
            TIMING["V3Timing"]
            SCHED["V3Sched"]
            ASSERT["V3AssertNfa"]
        end
        subgraph "Code Generation"
            EMITC["V3EmitC"]
        end
    end
    AST --> GATE
    GATE --> RANDOMIZE
    RANDOMIZE --> TIMING
    TIMING --> SCHED
    SCHED --> ASSERT
    ASSERT --> EMITC
```
*Figure: Position of advanced transformation passes within the compilation pipeline.*

**Sources:** [src/V3Randomize.cpp:16-30](), [src/V3Timing.cpp:15-60](), [src/V3Sched.cpp:17-34]()

---

## 5.1. Scheduling and Evaluation Regions

**V3Sched** implements Verilator's static scheduling algorithm, which converts event-driven SystemVerilog semantics into efficient C++ evaluation functions. This pass partitions logic into stratified evaluation regions (such as static, initial, settle, ico, pre, act, nba, obs, and react), manages trigger vectors, builds sensitivity expressions via `SenExprBuilder`, and coordinates the stratified event queue.

For details, see [Scheduling and Evaluation Regions](#5.1).

```mermaid
graph TB
    subgraph "Code Entity Space"
        SENS["SenExprBuilder"] --> SCHED["V3Sched"]
        SCHED --> RESUME["_timing_resume"]
        SCHED --> READY["_timing_ready"]
    end
    subgraph "Natural Language Space"
        EVAL_LOOP["Evaluation Loop & Stratified Event Queue"]
    end
    EVAL_LOOP -.-> SCHED
```
*Figure: Mapping between evaluation loop concepts and `V3Sched` / `SenExprBuilder` code entities.*

**Sources:** [src/V3Sched.cpp:17-577](), [src/V3SenExprBuilder.h:30-42](), [src/V3SchedTiming.cpp:40-122]()

---

## 5.2. Timing Controls and Coroutines

The **V3Timing** pass transforms intra-assignment delays, event controls (`@(event)`), and `wait` statements into C++ coroutines [src/V3Timing.cpp:37-53]. It works alongside `V3Fork` to handle parallel process execution [src/V3Timing.cpp:53-58], `V3SchedTiming` to integrate timing delays with static scheduling [src/V3SchedTiming.cpp:17-23], and runtime schedulers like `VlDelayScheduler` and `VlTriggerScheduler` defined in `verilated_timing.h` [include/verilated_timing.h:160-302].

For details, see [Timing Controls and Coroutines](#5.2).

```mermaid
graph TB
    subgraph "Code Entity Space"
        TIMING["V3Timing"] --> CORO["VlCoroutineHandle"]
        CORO --> DLY["VlDelayScheduler"]
        CORO --> TRIG["VlTriggerScheduler"]
    end
    subgraph "Natural Language Space"
        TIME_CTRL["Delay and Event Control Transformation"]
    end
    TIME_CTRL -.-> TIMING
```
*Figure: Mapping between timing control requirements and `V3Timing` / `VlCoroutineHandle` classes.*

**Sources:** [src/V3Timing.cpp:15-60](), [src/V3SchedTiming.cpp:17-23](), [include/verilated_timing.h:70-300]()

---

## 5.3. Constrained Randomization

**V3Randomize** processes `rand` and `randc` variables, parsing class constraints and lowering them into SMT-LIB 2.0 format [src/V3Randomize.cpp:16-29]. It manages external SAT/SMT solver integration via pipes (`VlRProcess`) [include/verilated_random.cpp:100-184] and drives runtime randomization through `VlRandomizer` and `VlRandomVar` classes [include/verilated_random.h:60-114].

For details, see [Constrained Randomization](#5.3).

**Sources:** [src/V3Randomize.cpp:16-30](), [include/verilated_random.h:59-114](), [include/verilated_random.cpp:100-184]()

---

## 5.4. Coverage Instrumentation

**V3Coverage** and **V3FsmDetect** inject line, toggle, branch, expression, and Finite State Machine (FSM) coverage points directly into the AST. These instrumentation points integrate with `VerilatedCovContext` at runtime to track execution counts and dump coverage databases.

For details, see [Coverage Instrumentation](#5.4).

**Sources:** [src/V3Assert.cpp:30-70]()

---

## 5.5. Tracing Instrumentation

**V3Trace** and **V3TraceDecl** perform activity analysis to select trace signals, eliminate duplicates, and emit optimized trace initialization and dumping functions. These generated hooks feed waveform backends like `VerilatedVcdC` and `VerilatedFstC`.

For details, see [Tracing Instrumentation](#5.5).

**Sources:** [src/V3Timing.cpp:15-60]()

---

## 5.6. Assertions and Properties

**V3AssertPre**, **V3Assert**, and **V3AssertNfa** handle immediate and concurrent assertions (SVA). They lower sequence and property expressions, construct Non-deterministic Finite Automata (NFAs) for temporal sequences (`SvaStateVertex`, `SvaTransEdge`), and manage cover sequences [src/V3Assert.cpp:94-137], [src/V3AssertPre.cpp:16-20], [src/V3AssertNfa.cpp:16-23].

For details, see [Assertions and Properties](#5.6).

**Sources:** [src/V3Assert.cpp:30-144](), [src/V3AssertPre.cpp:16-20](), [src/V3AssertNfa.cpp:16-27]()

---

## 5.7. Functional Coverage (Covergroups)

**V3Covergroup** transforms compile-time `covergroup` declarations, `coverpoint`s, bins, and crosses into runtime structures [src/V3Randomize.cpp:16-30]. The runtime infrastructure is supported by `VlCoverpoint` and `VlCoverCross` in `verilated_covergroup.*`, alongside the standard definitions in `verilated_std.sv`.

For details, see [Functional Coverage (Covergroups)](#5.7).

**Sources:** [src/V3Randomize.cpp:16-30]()

---

# Page: Scheduling and Evaluation Regions

# Scheduling and Evaluation Regions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/gen/ex_DIDNOTCONVERGE_msg.rst](docs/gen/ex_DIDNOTCONVERGE_msg.rst)
- [docs/gen/ex_DIDNOTCONVERGE_nodbg_msg.rst](docs/gen/ex_DIDNOTCONVERGE_nodbg_msg.rst)
- [src/V3AstNodeStmt.h](src/V3AstNodeStmt.h)
- [src/V3ExecGraph.cpp](src/V3ExecGraph.cpp)
- [src/V3Order.h](src/V3Order.h)
- [src/V3OrderGraphBuilder.cpp](src/V3OrderGraphBuilder.cpp)
- [src/V3OrderInternal.h](src/V3OrderInternal.h)
- [src/V3OrderMoveGraph.cpp](src/V3OrderMoveGraph.cpp)
- [src/V3OrderMoveGraph.h](src/V3OrderMoveGraph.h)
- [src/V3OrderParallel.cpp](src/V3OrderParallel.cpp)
- [src/V3OrderProcessDomains.cpp](src/V3OrderProcessDomains.cpp)
- [src/V3OrderSerial.cpp](src/V3OrderSerial.cpp)
- [src/V3Sampled.cpp](src/V3Sampled.cpp)
- [src/V3Sched.cpp](src/V3Sched.cpp)
- [src/V3Sched.h](src/V3Sched.h)
- [src/V3SchedAcyclic.cpp](src/V3SchedAcyclic.cpp)
- [src/V3SchedPartition.cpp](src/V3SchedPartition.cpp)
- [src/V3SchedReplicate.cpp](src/V3SchedReplicate.cpp)
- [src/V3SchedUtil.cpp](src/V3SchedUtil.cpp)
- [test_regress/t/t_lint_didnotconverge_bad.out](test_regress/t/t_lint_didnotconverge_bad.out)
- [test_regress/t/t_lint_didnotconverge_nodbg_bad.out](test_regress/t/t_lint_didnotconverge_nodbg_bad.out)
- [test_regress/t/t_unopt_converge_initial_run_bad.out](test_regress/t/t_unopt_converge_initial_run_bad.out)
- [test_regress/t/t_unopt_converge_ndbg_bad.out](test_regress/t/t_unopt_converge_ndbg_bad.out)
- [test_regress/t/t_unopt_converge_print_bad.out](test_regress/t/t_unopt_converge_print_bad.out)
- [test_regress/t/t_unopt_converge_run_bad.out](test_regress/t/t_unopt_converge_run_bad.out)

</details>



## Purpose and Scope

This page documents the `V3Sched` scheduling subsystem, which translates Verilog and SystemVerilog constructs into Verilator's generated C++ evaluation functions. The primary entry point for scheduling is `V3Sched::schedule` [src/V3Sched.cpp:17-37](). `V3Sched` partitions design logic into distinct evaluation regions corresponding to SystemVerilog's stratified event queue (static, initial, settle, ico, pre, act, nba, obs, react, postponed). It manages trigger vectors, builds sensitivity expressions via `SenExprBuilder`, and emits the stratified evaluation loops executed by the runtime library (`VerilatedEvalLoop` / `_eval`) [src/V3Sched.cpp:33-35]().

For timing controls (`#delay`, `@event`) and their transformation into coroutines, see [Timing Controls and Coroutines](#5.2). For dependency graph construction and topological ordering within regions, see [Logic Ordering](#4.6).

Sources: [src/V3Sched.cpp:17-37](), [src/V3Sched.h:186-283]()

---

## Overview of Evaluation Regions

SystemVerilog mandates a stratified event queue where specific classes of events execute in a deterministic order within every simulation time step. Verilator models this execution semantics by dividing the compiled C++ model into discrete evaluation functions invoked by the runtime loop.

Title: SystemVerilog Stratified Event Queue Mapped to Verilator Evaluation Functions
```mermaid
graph TB
    STATIC["Static Region<br/>_eval_static<br/>src/V3Sched.cpp"]
    INITIAL["Initial Region<br/>_eval_initial<br/>src/V3Sched.cpp"]
    SETTLE["Settle Region<br/>_eval_settle<br/>src/V3Sched.cpp"]
    ICO["ICO Region<br/>Input Combinational<br/>src/V3Sched.cpp"]
    ACTIVE["Active Region<br/>_eval_act<br/>src/V3Order.cpp"]
    NBA["NBA Region<br/>_eval_nba<br/>src/V3Order.cpp"]
    OBS["Observed Region<br/>_eval_obs<br/>src/V3Order.cpp"]
    REACT["Reactive Region<br/>_eval_react<br/>src/V3Order.cpp"]
    POSTPONED["Postponed Region<br/>_eval_postponed<br/>src/V3Sched.cpp"]
    
    STATIC --> INITIAL
    INITIAL --> SETTLE
    SETTLE --> ICO
    ICO --> ACTIVE
    ACTIVE --> NBA
    NBA --> OBS
    OBS --> REACT
    REACT --> SETTLE
    SETTLE --> POSTPONED
```

Sources: [src/V3Sched.cpp:17-35](), [src/V3Order.h:43-50]()

---

## Logic Classification

Before constructing evaluation regions, `V3Sched` gathers and categorizes all procedural blocks and continuous assignments in the design into `LogicClasses` based on their triggering semantics [src/V3Sched.cpp:20-21](), [src/V3Sched.h:160-177]().

Title: Logic Classes and Code Entities Mapping
```mermaid
graph LR
    AST["AstActive / AstNode<br/>src/V3Sched.h"] --> LC["LogicClasses<br/>V3Sched::LogicClasses"]
    
    LC --> STATIC["m_static<br/>Variable Initializers"]
    LC --> INITIAL["m_initial<br/>initial blocks"]
    LC --> COMB["m_comb<br/>always_comb / assign"]
    LC --> CLOCKED["m_clocked<br/>always @(posedge clk)"]
    LC --> HYBRID["m_hybrid<br/>Cycle-breaking logic"]
    LC --> OBSERVED["m_observed<br/>AstAlwaysObserved"]
    LC --> REACTIVE["m_reactive<br/>AstAlwaysReactive"]
    LC --> POSTPONED["m_postponed<br/>AstAlwaysPostponed"]
```

| Logic Class | Sensitivity Type | Storage Field | Description |
|-------------|------------------|---------------|-------------|
| Static | `AstSenTree::hasStatic()` | `LogicClasses::m_static` | Static variable initializers [src/V3Sched.h:163]() |
| Initial | `AstSenTree::hasInitial()` | `LogicClasses::m_initial` | Executed once at time zero [src/V3Sched.h:164]() |
| Final | `AstSenTree::hasFinal()` | `LogicClasses::m_final` | Executed at simulation termination [src/V3Sched.h:165]() |
| Combinational | `AstSenTree::hasCombo()` | `LogicClasses::m_comb` | Implicit sensitivity blocks [src/V3Sched.h:166]() |
| Clocked | `AstSenTree::hasClocked()` | `LogicClasses::m_clocked` | Explicit clock/event sensitivities [src/V3Sched.h:167]() |
| Hybrid | Combinational + explicit | `LogicClasses::m_hybrid` | Combinational logic cut for cycle-breaking [src/V3Sched.h:168]() |
| Postponed | Combo + Postponed | `LogicClasses::m_postponed` | `$strobe` and postponed statements [src/V3Sched.h:169]() |
| Observed | Clocked + Observed | `LogicClasses::m_observed` | `$monitor` and assertions [src/V3Sched.h:170]() |
| Reactive | Clocked + Reactive | `LogicClasses::m_reactive` | SystemVerilog `program` blocks [src/V3Sched.h:171]() |

Sources: [src/V3Sched.cpp:20-26](), [src/V3Sched.h:160-177]()

---

## The Stratified Event Queue

The main evaluation function `_eval` orchestrates the simulation time step using nested loops that correspond directly to the SystemVerilog event regions.

Title: Evaluation Loop Control Flow
```mermaid
graph TB
    START["_eval Entry"] --> ICO["ICO Loop<br/>while inputs change"]
    ICO --> NBA_OUTER["NBA / Active Time-Step Loop"]
    
    NBA_OUTER --> INACT["Inactive Loop<br/>#0 delays"]
    INACT --> ACT["Active Loop<br/>while triggers fire"]
    
    ACT --> |"Triggers set"| EXEC_ACT["_eval_act<br/>Blocking assignments"]
    EXEC_ACT --> ACT
    
    ACT --> |"No more triggers"| NBA["NBA Region<br/>_eval_nba<br/>Non-blocking updates"]
    
    NBA --> |"Dynamic NBAs pending"| NBA_OUTER
    NBA --> |"No dynamic NBAs"| OBS["Observed Region<br/>_eval_obs"]
    
    OBS --> REACT["Reactive Region<br/>_eval_react"]
    REACT --> SETTLE["Settle Region<br/>_eval_settle"]
    SETTLE --> POSTPONED["Postponed Region<br/>_eval_postponed"]
```

Sources: [src/V3Sched.cpp:595-808]()

---

## Evaluation Region Details

### Static and Initial Regions
- **Static (`_eval_static`):** Created via `createStatic()` [src/V3Sched.cpp:370-374](). Evaluates static variable initializers in sequential source order once at startup.
- **Initial (`_eval_initial`):** Created via `createInitial()` [src/V3Sched.cpp:376-380](). Executes `initial` blocks at time zero. Suspendable processes with timing controls are lowered into coroutines [src/V3Sched.cpp:336-356]().

Sources: [src/V3Sched.cpp:336-380]()

### Settle Region
The settle region (`_eval_settle`) restores the combinational invariant after state changes or initializations [src/V3Sched.cpp:409-469](). It repeatedly evaluates combinational and hybrid logic until no trigger bits fire, guarded by `util::checkIterationLimit` to catch zero-delay infinite combinational loops.

Sources: [src/V3Sched.cpp:409-469](), [src/V3SchedUtil.cpp:66-89]()

### Input Combinational (ICO) Region
Created via `createInputCombLoop()` [src/V3Sched.cpp:474-578](). Evaluates logic dependent on top-level inputs (`varp()->isPrimaryInish()`, `isSigUserRWPublic()`) [src/V3SchedReplicate.cpp:153-154](), DPI exports, and virtual interfaces at the start of an evaluation step.

Sources: [src/V3Sched.cpp:474-578](), [src/V3SchedReplicate.cpp:153-154]()

### Active, Inactive, and NBA Regions
- **Active (`_eval_act`):** Evaluates blocking assignments, continuous assignments, and clocked logic triggered during the step [src/V3Sched.cpp:615-655]().
- **Inactive:** Handles `#0` zero-delay resumption via `VlDelayScheduler::resumeZeroDelay()` [src/V3Sched.cpp:658-698](), [include/verilated_timing.cpp:82-86]().
- **NBA (`_eval_nba`):** Commits non-blocking assignments (`<=`) and updates variables [src/V3Sched.cpp:701-744](). Handles dynamic NBA events (`netlistp->nbaEventp()`).

Sources: [src/V3Sched.cpp:615-744](), [include/verilated_timing.cpp:82-86]()

### Observed, Reactive, and Postponed Regions
- **Observed (`_eval_obs`):** Evaluates `$monitor` and assertions [src/V3Sched.cpp:746-770]().
- **Reactive (`_eval_react`):** Evaluates SystemVerilog `program` block logic [src/V3Sched.cpp:772-790]().
- **Postponed (`_eval_postponed`):** Created via `createPostponed()` [src/V3Sched.cpp:382-388](). Executes `$strobe` statements at the very end of the time step.

Sources: [src/V3Sched.cpp:382-388], [src/V3Sched.cpp:746-790]()

---

## Trigger Management

Verilator manages sensitivity and execution triggers using bit vectors wrapped by the `TriggerKit` class [src/V3Sched.h:186-283]().

Title: TriggerKit Architecture and Bit Vector Layout
```mermaid
graph TB
    TK["TriggerKit<br/>src/V3Sched.h"] --> VSCP["__Vtrig<region><br/>AstVarScope Trigger Vector"]
    TK --> ACC["__Vtrigacc<region><br/>Accumulator Vector"]
    TK --> FNS["Trigger Operations<br/>_eval_triggers_vec__<region><br/>_eval_triggers_ext__<region><br/>_trigger_anySet__<region><br/>_trigger_orInto__<region><br/>_trigger_clear__<region>"]
    
    subgraph "Trigger Vector Bit layout"
        direction LR
        B1["Pre Triggers"] --> B2["Extra Triggers"] --> B3["Sense Triggers"] --> B4["Pre-Sense Triggers"]
    end
```

- **Trigger Computation:** Functions like `_eval_triggers_vec__<region>` evaluate sensitivity expressions built by `SenExprBuilder` to determine which trigger bits are asserted [src/V3Sched.cpp:49](), [src/V3SchedTrigger.cpp:200-237]().
- **Extra Triggers:** Allocated via `ExtraTriggers::allocate()` [src/V3Sched.h:266-269]() to handle first-iteration flags, DPI export triggers, virtual interface writes, and delay scheduler events.

Sources: [src/V3Sched.h:186-283](), [src/V3SchedTrigger.cpp:200-237]()

---

## Implementation Details

### EvalLoop Creation
The helper function `createEvalRegion` generates standardized C++ evaluation functions for each region [src/V3Sched.cpp:108-149](). It manages function signatures, first-iteration arguments, trigger dump calls, and loop termination conditions.

Sources: [src/V3Sched.cpp:108-149]()

### Timing Integration
Timing controls are integrated into the scheduling loop via `TimingKit` [src/V3SchedTiming.cpp:295-302](). The runtime invokes `_timing_ready` before trigger evaluation and `_timing_resume` after trigger checking to resume suspended coroutines [src/V3Sched.cpp:628](), [src/V3Sched.cpp:650](), [src/V3SchedTiming.cpp:57-175]().

Sources: [src/V3Sched.cpp:628](), [src/V3Sched.cpp:650](), [src/V3SchedTiming.cpp:57-175]()

### Logic Replication
Combinational and hybrid logic driven from both active and NBA regions (or top-level inputs) are duplicated into separate execution paths by `V3SchedReplicate` [src/V3SchedReplicate.cpp:1-288](). `RegionFlags` tracks whether a variable or logic block is driven by `INPUT`, `ACTIVE`, `NBA`, `OBSERVED`, or `REACTIVE` sources [src/V3SchedReplicate.cpp:49-56]().

Sources: [src/V3SchedReplicate.cpp:1-288]()

### Utility Functions
Common scheduling helpers reside in `V3Sched::util`:
- `makeSubFunction`: Creates model helper functions [src/V3SchedUtil.cpp:35-46]()
- `newArgument`: Adds local block variables to C functions [src/V3SchedUtil.cpp:48-59]()
- `checkIterationLimit`: Aborts simulation on infinite combinational loops [src/V3SchedUtil.cpp:66-89]()
- `collectForceReadEdgeIgnores`: Gathers variables whose force-read accesses must bypass specific scheduling edges [src/V3Sched.h:50-78]()

Sources: [src/V3Sched.h:50-78](), [src/V3SchedUtil.cpp:35-89]()

---

# Page: Timing Controls and Coroutines

# Timing Controls and Coroutines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/verilated_timing.cpp](include/verilated_timing.cpp)
- [include/verilated_timing.h](include/verilated_timing.h)
- [src/V3Fork.cpp](src/V3Fork.cpp)
- [src/V3SchedTiming.cpp](src/V3SchedTiming.cpp)
- [src/V3SenExprBuilder.h](src/V3SenExprBuilder.h)
- [src/V3Timing.cpp](src/V3Timing.cpp)
- [test_regress/t/t_class_member_sens.v](test_regress/t/t_class_member_sens.v)
- [test_regress/t/t_class_trigger_null.py](test_regress/t/t_class_trigger_null.py)
- [test_regress/t/t_class_trigger_null.v](test_regress/t/t_class_trigger_null.v)
- [test_regress/t/t_event_assoc.py](test_regress/t/t_event_assoc.py)
- [test_regress/t/t_event_assoc.v](test_regress/t/t_event_assoc.v)
- [test_regress/t/t_finish_stops_nonfinal.py](test_regress/t/t_finish_stops_nonfinal.py)
- [test_regress/t/t_finish_stops_nonfinal.v](test_regress/t/t_finish_stops_nonfinal.v)
- [test_regress/t/t_process_kill_finished.py](test_regress/t/t_process_kill_finished.py)
- [test_regress/t/t_process_kill_finished.v](test_regress/t/t_process_kill_finished.v)
- [test_regress/t/t_sched_noninlined_func_suspendable.py](test_regress/t/t_sched_noninlined_func_suspendable.py)
- [test_regress/t/t_sched_noninlined_func_suspendable.v](test_regress/t/t_sched_noninlined_func_suspendable.v)
- [test_regress/t/t_timing_class.v](test_regress/t/t_timing_class.v)
- [test_regress/t/t_timing_debug1.out](test_regress/t/t_timing_debug1.out)
- [test_regress/t/t_timing_debug2.out](test_regress/t/t_timing_debug2.out)

</details>



## Purpose and Scope

This page documents Verilator's implementation of SystemVerilog timing controls (delays, event controls, wait statements) and fork/join constructs using C++ coroutines. The transformation occurs in two main phases: compile-time transformation by `V3Timing` which converts timing controls into coroutine suspension points, and runtime scheduling by `VlDelayScheduler`, `VlTriggerScheduler`, and related classes that manage suspended processes.

For information about the scheduling infrastructure and evaluation regions that timing integrates with, see [Scheduling and Evaluation Regions](#5.1). For general scheduling architecture including trigger vector management, see page [Scheduling and Evaluation Regions](#5.1).

Sources: [src/V3Timing.cpp:1-61](), [include/verilated_timing.h:1-25]()

## Architectural Overview

Verilator implements timing controls by transforming suspendable processes into C++ coroutines. The transformation pipeline consists of:

1. **Suspendability Analysis** (`TimingSuspendableVisitor`) - Identifying which processes and functions contain timing controls.
2. **Compile-Time Transformation** (`TimingControlVisitor`) - Converting timing controls into coroutine suspension points (`co_await`).
3. **Runtime Scheduling** (`VlDelayScheduler`, `VlTriggerScheduler`, `VlDynamicTriggerScheduler`, `VlForkSync`) - Managing suspended coroutines via scheduler objects.
4. **Eval Loop Integration** (`V3Sched` / `V3SchedTiming`) - Calling timing ready/resume functions within the stratified event queue.

```mermaid
graph TB
    subgraph "Verilog Source"
        DELAY["#delay statement"]
        EVENT["@(event) control"]
        WAIT["wait(cond) statement"]
        FORK["fork..join"]
    end
    
    subgraph "V3Timing Transformation"
        SUSPVIS["TimingSuspendableVisitor<br/>Analyze suspendability"]
        CTRLVIS["TimingControlVisitor<br/>Transform controls"]
    end
    
    subgraph "Generated C++ Code"
        CORO["VlCoroutine functions<br/>with co_await"]
        SCHED_REF["References to schedulers<br/>VlDelayScheduler<br/>VlTriggerScheduler"]
    end
    
    subgraph "Runtime Schedulers"
        DSCHED["VlDelayScheduler<br/>Time-based delays"]
        TSCHED["VlTriggerScheduler<br/>Event-based triggers"]
        DYNSCHED["VlDynamicTriggerScheduler<br/>Dynamic triggers"]
        FORKSYNC["VlForkSync<br/>Fork synchronization"]
    end
    
    subgraph "V3Sched Integration"
        READY["_timing_ready<br/>Mark processes ready"]
        RESUME["_timing_resume<br/>Resume processes"]
        EVALLOOP["_eval loop<br/>with timing calls"]
    end
    
    DELAY --> SUSPVIS
    EVENT --> SUSPVIS
    WAIT --> SUSPVIS
    FORK --> SUSPVIS
    
    SUSPVIS --> CTRLVIS
    CTRLVIS --> CORO
    CTRLVIS --> SCHED_REF
    
    CORO --> DSCHED
    CORO --> TSCHED
    CORO --> DYNSCHED
    CORO --> FORKSYNC
    
    DSCHED --> RESUME
    TSCHED --> READY
    TSCHED --> RESUME
    DYNSCHED --> READY
    DYNSCHED --> RESUME
    
    READY --> EVALLOOP
    RESUME --> EVALLOOP
```
Sources: [src/V3Timing.cpp:15-61](), [include/verilated_timing.h:1-25](), [src/V3SchedTiming.cpp:16-22]()

## Suspendability Analysis

The `TimingSuspendableVisitor` class propagates two types of flags through the design to identify what needs to become a coroutine. This visitor does not perform AST transformations but rather marks nodes with `user2` flags. [src/V3Timing.cpp:15-36]()

### Suspendable Flag

Marks nodes (processes, functions, tasks) that contain or depend on timing controls. The flag propagates through:
- **Call dependencies** - If function A calls suspendable function B, then A becomes suspendable. [src/V3Timing.cpp:17-21]()
- **Override relationships** - Virtual methods must match suspendability of overridden methods. [src/V3Timing.cpp:20-21]()
- **Fork relationships** - Processes within suspending forks become suspendable. [src/V3Timing.cpp:17-21]()

```mermaid
graph LR
    subgraph "Suspendability Propagation"
        TIMING["Node with<br/>timing control<br/>T_SUSPENDER"]
        CALLER["Calling node<br/>T_SUSPENDEE"]
        OVERRIDE["Overriding method<br/>T_SUSPENDEE"]
    end
    
    TIMING -->|"call edge"| CALLER
    TIMING -->|"signature edge"| OVERRIDE
```
Sources: [src/V3Timing.cpp:86-94]()

### Needs Process Flag

Marks nodes that require a `VlProcess` argument for managing process state. The flag distinguishes:
- `T_ALLOCS_PROC` - Nodes that can allocate `VlProcess` (e.g., `fork`, `always`, `initial`). [src/V3Timing.cpp:25-25]()
- `T_FORCES_PROC` - Nodes that make it necessary for the previous type to allocate `VlProcess` (e.g., `process::self`). [src/V3Timing.cpp:26-27]()
- `T_NEEDS_PROC` - Nodes that should obtain `VlProcess` if it's allocated (all of the previous type + timing controls). [src/V3Timing.cpp:28-29]()
- `T_HAS_PROC` - Nodes that are going to be emitted with a `VlProcess` argument. [src/V3Timing.cpp:30-30]()

The analysis uses dependency graph structures (`DepVtx`) to propagate these flags through function call relationships, inheritance hierarchies, and fork relationships. [src/V3Timing.cpp:116-147]()
Sources: [src/V3Timing.cpp:23-35](), [src/V3Timing.cpp:86-147]()

## Compile-Time Transformation

The `TimingControlVisitor` class performs the actual transformation of timing controls into coroutine suspension points. [src/V3Timing.cpp:37-58]()

### Delay Transformation

```mermaid
graph TB
    subgraph "Verilog Source"
        V_DELAY["#10 statement;"]
    end
    
    subgraph "Transformation Steps"
        SCALE["Scale delay by timescale<br/>factor"]
        CREATE_SCHED["Create VlDelayScheduler<br/>if not exists"]
        REPLACE["Replace with<br/>co_await scheduler.delay()"]
    end
    
    subgraph "Generated Code"
        AWAIT["co_await __VdlySched.delay(10,<br/>vlProcess, file, line)"]
    end
    
    V_DELAY --> SCALE
    SCALE --> CREATE_SCHED
    CREATE_SCHED --> REPLACE
    REPLACE --> AWAIT
```

Key transformation details:
- Delays are scaled according to the module's timescale. [src/V3Timing.cpp:43-44]()
- A global `VlDelayScheduler` variable (`__VdlySched`) is created on first delay. [src/V3Timing.cpp:45-47]()
- The delay becomes `co_await __VdlySched.delay(scaledTime, vlProcess, filename, lineno)`. [src/V3Timing.cpp:45-46]()
- Zero delays (`#0`) are handled specially in the inactive region. [src/V3Timing.cpp:43-47]()
Sources: [src/V3Timing.cpp:43-47]()

### Event Control Transformation

Event controls (`@(posedge clk)`, `@(event)`) are transformed based on whether they can be statically evaluated:

**Static Event Controls:**
```mermaid
graph TB
    subgraph "Static Triggers"
        SENTREE["AstSenTree<br/>@(posedge clk)"]
        TRIG_SCHED["VlTriggerScheduler<br/>__VtrigSched_clk"]
        TRIG_READY["Trigger ready() call<br/>in _timing_ready"]
        TRIG_RESUME["Trigger resume() call<br/>in _timing_resume"]
    end
    
    subgraph "Generated Await"
        AWAIT["co_await __VtrigSched_clk.trigger()"]
    end
    
    SENTREE --> TRIG_SCHED
    TRIG_SCHED --> AWAIT
    TRIG_SCHED --> TRIG_READY
    TRIG_SCHED --> TRIG_RESUME
```
Sources: [src/V3Timing.cpp:48-50]()

**Dynamic Event Controls:**

For event controls that reference local variables or are within classes, a `VlDynamicTriggerScheduler` is used:

```mermaid
graph TB
    LOCAL_EXPR["@(local_var or<br/>class member)"]
    DYN_SCHED["VlDynamicTriggerScheduler<br/>__VdynSched"]
    
    subgraph "Generated Loop"
        INIT["__Vtrigger = 0"]
        EVAL_AWAIT["co_await __VdynSched.evaluation()"]
        PRE_UPDATE["Pre-updates"]
        EVAL_TRIG["__Vtrigger = <condition>"]
        NOTIFY["__VdynSched.anyTriggered()"]
        POST_AWAIT["co_await __VdynSched.postUpdate()"]
        POST_UPDATE["Post-updates"]
        RESUME_AWAIT["co_await __VdynSched.resumption()"]
    end
    
    LOCAL_EXPR --> DYN_SCHED
    DYN_SCHED --> INIT
    INIT --> EVAL_AWAIT
    EVAL_AWAIT --> PRE_UPDATE
    PRE_UPDATE --> EVAL_TRIG
    EVAL_TRIG --> NOTIFY
    NOTIFY --> POST_AWAIT
    POST_AWAIT --> POST_UPDATE
    POST_UPDATE --> RESUME_AWAIT
```
Sources: [src/V3Timing.cpp:51-52](), [include/verilated_timing.h:292-371]()

### Wait Statement Transformation

`wait(condition)` statements are transformed into a loop with event controls on all variables in the condition: [src/V3Timing.cpp:51-52]()

```verilog
// Verilog
wait(a == 4 && b > 16) statement;

// Transformed to
while (!(a == 4 && b > 16)) @(a, b);
statement;
```
Sources: [src/V3Timing.cpp:51-52]()

### Intra-Assignment Timing Controls

Assignments with intra-assignment timing controls are factored out: [src/V3Timing.cpp:38-42]()

```verilog
// Verilog
a <= #10 b;

// Transformed to
__Vintraval = b;
#10;
a <= __Vintraval;
```
Sources: [src/V3Timing.cpp:37-42]()

## Runtime Schedulers

### VlCoroutineHandle

A non-copyable wrapper around `std::coroutine_handle<>` that manages a suspended coroutine. Key responsibilities:

| Member | Purpose |
|--------|---------|
| `m_coro` | The wrapped `std::coroutine_handle<>` |
| `m_process` | Associated `VlProcess` metadata (state, etc.) |
| `m_fileline` | Debug info (source location) |
| `resume()` | Resume the coroutine, checking process state |

On resumption, the handle checks if the process is killed and either destroys the coroutine or resumes it. After resumption, the handle is cleared. [include/verilated_timing.cpp:29-49]()
Sources: [include/verilated_timing.h:95-152](), [include/verilated_timing.cpp:27-55]()

### VlDelayScheduler

```mermaid
graph TB
    subgraph "VlDelayScheduler State"
        QUEUE["m_queue<br/>multimap<uint64_t, VlCoroutineHandle><br/>Time-sorted coroutines"]
        ZERO["m_zeroDelayed<br/>vector<VlCoroutineHandle><br/>#0 delayed coroutines"]
    end
    
    subgraph "Operations"
        DELAY["delay(time, process)<br/>Suspends coroutine"]
        RESUME["resume()<br/>Resume at current time"]
        RESUME_ZERO["resumeZeroDelay()<br/>Resume #0 delays"]
        NEXT["nextTimeSlot()<br/>Get next time"]
        AWAITING["awaitingCurrentTime()<br/>Check if any ready"]
    end
    
    DELAY --> QUEUE
    DELAY --> ZERO
    QUEUE --> RESUME
    QUEUE --> NEXT
    QUEUE --> AWAITING
    ZERO --> RESUME_ZERO
    ZERO --> AWAITING
```

The delay scheduler manages two queues:
- Active delays (`m_queue`) - Stored in a time-sorted multimap, resumed when simulation time reaches delay time. [include/verilated_timing.h:163-167]()
- Inactive delays (`m_zeroDelayed`) - Zero delays (`#0`), resumed in the inactive region. [include/verilated_timing.h:168-170]()

The scheduler provides an awaitable type that suspends the coroutine and places it in the appropriate queue based on the delay value and phase. [include/verilated_timing.h:176-235]()
Sources: [include/verilated_timing.h:160-235](), [include/verilated_timing.cpp:57-127]()

### VlTriggerScheduler

Manages coroutines waiting on a specific static trigger (like `@(posedge clk)`). Uses a three-stage pipeline: [include/verilated_timing.h:240-289]()

```mermaid
graph LR
    AWAITING["m_awaiting<br/>Newly suspended"]
    FIRED["m_fired<br/>Trigger fired"]
    RESUME["m_toResume<br/>Ready to resume"]
    
    AWAITING -->|"ready()"| FIRED
    FIRED -->|"moveToResumeQueue()"| RESUME
    RESUME -->|"resume()"| DONE["Resumed"]
```

This staging prevents resuming processes before they've fully suspended:
1. Suspend - Coroutine suspends into `m_awaiting`. [include/verilated_timing.h:240-289]()
2. Ready - When trigger evaluates true, move `m_awaiting` to `m_fired` (called in `_timing_ready`). [include/verilated_timing.cpp:166-187]()
3. Move - Transfer `m_fired` to `m_toResume` (called at resume time). [include/verilated_timing.cpp:147-164]()
4. Resume - Resume all in `m_toResume` (called in `_timing_resume`). [include/verilated_timing.cpp:130-145]()
Sources: [include/verilated_timing.h:240-289](), [include/verilated_timing.cpp:130-187]()

### VlDynamicTriggerScheduler

For triggers that cannot be statically evaluated (e.g., involving local variables or class members), the dynamic scheduler manages a protocol for evaluation and resumption: [include/verilated_timing.h:290-371]()

```mermaid
graph TB
    subgraph "Coroutine States"
        SUSPENDED["m_suspended<br/>Awaiting evaluation"]
        EVALUATED["m_evaluated<br/>Being evaluated"]
        POST["m_post<br/>Awaiting post-update"]
        TRIGGERED["m_triggered<br/>Trigger set, awaiting resume"]
    end
    
    subgraph "Operations"
        EVAL["evaluate()<br/>Resume for trigger eval"]
        DO_POST["doPostUpdates()<br/>Run post updates"]
        RESUME["resume()<br/>Resume triggered"]
    end
    
    SUSPENDED -->|"evaluate()"| EVALUATED
    EVALUATED -->|"anyTriggered(true)"| POST
    POST -->|"doPostUpdates()"| TRIGGERED
    TRIGGERED -->|"resume()"| DONE["Resumed in act region"]
```

The generated coroutine follows this protocol:
```cpp
__Vtrigger = 0;
while (!__Vtrigger) {
    co_await __VdynSched.evaluation();
    <pre updates>;
    __Vtrigger = <evaluate condition>;
    __VdynSched.anyTriggered(__Vtrigger);
    co_await __VdynSched.postUpdate();
    <post updates>;
}
co_await __VdynSched.resumption();
```
Sources: [include/verilated_timing.h:290-371](), [include/verilated_timing.cpp:190-236]()

### VlForkSync

Manages fork..join and fork..join_any synchronization using a shared counter: [include/verilated_timing.h:380-404]()

```mermaid
graph TB
    subgraph "VlForkSync State"
        JOIN["m_join<br/>shared_ptr<VlJoin>"]
        COUNTER["VlJoin::m_counter<br/>Remaining children"]
        SUSP["VlJoin::m_susp<br/>Parent coroutine handle"]
    end
    
    subgraph "Operations"
        INIT["init(count, process)<br/>Set counter"]
        DONE["done()<br/>Child finished"]
        CHECK{{"Counter == 0?"}}
        RESUME_PARENT["Resume parent"]
    end
    
    INIT --> COUNTER
    INIT --> SUSP
    DONE --> CHECK
    CHECK -->|"Yes"| RESUME_PARENT
    RESUME_PARENT --> SUSP
```

Each forked process receives a copy of the `VlForkSync` object (shared via `shared_ptr`). When a child finishes, it calls `done()`, which decrements the counter and resumes the parent when it reaches zero (for fork..join) or when any child finishes (for fork..join_any, counter initialized to 1). [include/verilated_timing.h:380-404]()
Sources: [include/verilated_timing.h:380-404](), [include/verilated_timing.cpp:241-245]()

## Scheduling Integration

The `V3Sched` pass integrates timing controls with the evaluation loop through the `TimingKit` helper class defined in `V3SchedTiming.cpp`. [src/V3SchedTiming.cpp:16-22]()

### TimingKit Structure

```mermaid
graph TB
    subgraph "TimingKit Contents"
        LBS["m_lbs<br/>LogicByScope<br/>Timing resume actives"]
        POST["m_postUpdates<br/>AstNodeStmt<br/>Post-update statements"]
        DOMAINS["m_externalDomains<br/>map<VarScope, SenTree><br/>Variable external domains"]
    end
    
    subgraph "Generated Functions"
        READY["_timing_ready<br/>Mark processes ready"]
        RESUME["_timing_resume<br/>Resume processes"]
    end
    
    LBS --> RESUME
    DOMAINS --> READY
    POST --> RESUME
```

The timing initialization functions in `V3SchedTiming.cpp` create the `TimingKit` by building external trigger indices and generating resume and ready functions (`_timing_resume` and `_timing_ready`). [src/V3SchedTiming.cpp:44-152]()
Sources: [src/V3SchedTiming.cpp:44-152](), [src/V3Sched.h:297-320]()

### Eval Loop Integration

The timing ready and resume calls are integrated into the active region loop:

```mermaid
graph TB
    subgraph "Active Region Loop (simplified)"
        COMP_TRIG["Compute act triggers"]
        READY["_timing_ready<br/>Mark processes ready<br/>on trigger schedulers"]
        RESUME["_timing_resume<br/>Resume marked processes"]
        EVAL_ACT["Execute act logic"]
        CHECK{{"Any triggers?"}}
    end
    
    COMP_TRIG --> READY
    READY --> RESUME
    RESUME --> EVAL_ACT
    EVAL_ACT --> CHECK
    CHECK -->|"Yes"| COMP_TRIG
    CHECK -->|"No"| DONE["Exit loop"]
```

The delay scheduler is checked separately:
- `VlDelayScheduler::awaitingCurrentTime()` is part of the act trigger vector. [include/verilated_timing.h:176-192]()
- When it fires, `_timing_resume` calls `VlDelayScheduler::resume()`. [src/V3SchedTiming.cpp:60-91]()

For zero delays in the inactive region:
```mermaid
graph TB
    ACT_LOOP["Active region loop"]
    CHECK_ZERO{{"awaitingZeroDelay()?"}}
    RESUME_ZERO["resumeZeroDelay()"]
    INACT_LOOP["Inactive region loop<br/>(wraps active loop)"]
    
    INACT_LOOP --> CHECK_ZERO
    CHECK_ZERO -->|"Yes"| RESUME_ZERO
    RESUME_ZERO --> ACT_LOOP
    ACT_LOOP --> CHECK_ZERO
    CHECK_ZERO -->|"No"| NBA["Continue to NBA"]
```
Sources: [src/V3SchedTiming.cpp:59-152](), [test_regress/t/t_timing_debug1.out:63-64](), [test_regress/t/t_timing_debug1.out:76-77]()

### External Domains

Variables written by suspendable processes need additional sensitivity tracking. When a variable is written via a blocking assignment in a suspendable process, it may need to trigger other logic even though the write happens inside a coroutine. The `m_externalDomains` map tracks which triggers (`AstSenTree`s) should be considered sensitive to each such variable. [src/V3SchedTiming.cpp:44-57]()

This information is used during trigger computation to ensure logic dependent on these variables is properly scheduled.
Sources: [src/V3SchedTiming.cpp:44-57]()

## Fork/Join Transformation

### Fork Transformation Overview

The `V3Fork` pass (`V3Fork.cpp`) transforms fork constructs into separate tasks and anonymous dynamic scope objects so they can outlive their parents. [src/V3Fork.cpp:17-41]()

```mermaid
graph TB
    subgraph "Original Verilog"
        FORK["fork<br/>  begin task1; end<br/>  begin task2; end<br/>join"]
    end
    
    subgraph "Transformation"
        CREATE_FUNCS["Create separate<br/>functions for<br/>each begin"]
        REMAP_LOCALS["Remap local<br/>variables to<br/>function args"]
        CREATE_CALLS["Create function<br/>calls"]
        CREATE_SYNC["Create VlForkSync<br/>for join"]
    end
    
    subgraph "Generated Code"
        FUNC1["function1(args)"]
        FUNC2["function2(args)"]
        CALL1["call function1"]
        CALL2["call function2"]
        SYNC["fork_sync.init(2)<br/>co_await fork_sync.join()"]
    end
    
    FORK --> CREATE_FUNCS
    CREATE_FUNCS --> REMAP_LOCALS
    REMAP_LOCALS --> CREATE_CALLS
    CREATE_CALLS --> CREATE_SYNC
    
    CREATE_FUNCS --> FUNC1
    CREATE_FUNCS --> FUNC2
    CREATE_CALLS --> CALL1
    CREATE_CALLS --> CALL2
    CREATE_SYNC --> SYNC
```
Sources: [src/V3Fork.cpp:17-41]()

### Local Variable Remapping

Local variables declared before the fork that are referenced within forked processes must be passed or captured. This is handled by `ForkDynScopeFrame` (`src/V3Fork.cpp`) using anonymous dynamic scope classes (`ForkDynScopeInstance`). [src/V3Fork.cpp:55-135]()

| Variable Type | Handling |
|---------------|----------|
| Non-local | No change (longer lifetime than fork) |
| Declared after fork | No change (doesn't outlive fork) |
| Fork..join_none | Pass by value (copy) |
| Fork..join/join_any + VlForkSync | Pass by value (safe to copy) |
| Fork..join/join_any + other | Pass by reference via dynamic scope object |
Sources: [src/V3Fork.cpp:55-135]()

### Join Type Handling

- **fork..join_none**: Uses a synthetic delay or background spawn to allow children to start. [src/V3Timing.cpp:55-58]()
- **fork..join**: Counter initialized to number of children, parent waits until all finish. [src/V3Timing.cpp:55-58]()
- **fork..join_any**: Counter initialized to 1, parent resumes when first child finishes. [src/V3Timing.cpp:55-58]()
Sources: [src/V3Timing.cpp:55-58](), [include/verilated_timing.h:380-404]()

## Code Generation Example

Given this Verilog:
```verilog
initial begin
    @(posedge clk);
    #10;
    $display("done");
end
```

Verilator generates approximately:
```cpp
VlCoroutine _eval_initial__TOP__Vtiming__0(VlProcess* vlProcess) {
    // @(posedge clk)
    co_await __VtrigSched_clk.trigger(vlProcess, "@(posedge clk)", "file.v", 2);
    
    // #10
    co_await __VdlySched.delay(10, vlProcess, "file.v", 3);
    
    // $display
    VL_DISPLAY("done");
}
```

The `_timing_ready` function contains:
```cpp
void _timing_ready() {
    if (trigger_posedge_clk_fired) {
        __VtrigSched_clk.ready();
    }
}
```

The `_timing_resume` function contains:
```cpp
void _timing_resume() {
    if (trigger_posedge_clk_fired) {
        __VtrigSched_clk.moveToResumeQueue();
    }
    __VtrigSched_clk.resume();
    
    if (__VdlySched.awaitingCurrentTime()) {
        __VdlySched.resume();
    }
}
```
Sources: [test_regress/t/t_timing_debug1.out:10-12](), [test_regress/t/t_timing_debug1.out:14-15](), [test_regress/t/t_timing_debug1.out:17-18](), [test_regress/t/t_timing_debug1.out:73-77](), [test_regress/t/t_timing_debug1.out:79-82]()

---

# Page: Constrained Randomization

# Constrained Randomization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/verilated_random.cpp](include/verilated_random.cpp)
- [include/verilated_random.h](include/verilated_random.h)
- [src/V3AstAttr.h](src/V3AstAttr.h)
- [src/V3Randomize.cpp](src/V3Randomize.cpp)
- [src/V3Randomize.h](src/V3Randomize.h)
- [test_regress/t/t_constraint_foreach.v](test_regress/t/t_constraint_foreach.v)
- [test_regress/t/t_constraint_inheritance.v](test_regress/t/t_constraint_inheritance.v)
- [test_regress/t/t_constraint_inheritance_with.v](test_regress/t/t_constraint_inheritance_with.v)
- [test_regress/t/t_constraint_state.v](test_regress/t/t_constraint_state.v)
- [test_regress/t/t_foreach_array.py](test_regress/t/t_foreach_array.py)
- [test_regress/t/t_foreach_array.v](test_regress/t/t_foreach_array.v)
- [test_regress/t/t_randomize_array.v](test_regress/t/t_randomize_array.v)
- [test_regress/t/t_randomize_method.v](test_regress/t/t_randomize_method.v)
- [test_regress/t/t_randomize_method_types_unsup.out](test_regress/t/t_randomize_method_types_unsup.out)
- [test_regress/t/t_randomize_method_types_unsup.v](test_regress/t/t_randomize_method_types_unsup.v)
- [test_regress/t/t_randomize_method_with.v](test_regress/t/t_randomize_method_with.v)
- [test_regress/t/t_randomize_queue_constraints.v](test_regress/t/t_randomize_queue_constraints.v)
- [test_regress/t/t_randomize_unpacked_struct_no_rand_members.py](test_regress/t/t_randomize_unpacked_struct_no_rand_members.py)
- [test_regress/t/t_randomize_unpacked_struct_no_rand_members.v](test_regress/t/t_randomize_unpacked_struct_no_rand_members.v)
- [test_regress/t/t_struct_array_assignment.py](test_regress/t/t_struct_array_assignment.py)
- [test_regress/t/t_struct_array_assignment.v](test_regress/t/t_struct_array_assignment.v)

</details>



## Purpose and Scope

This page documents Verilator's implementation of SystemVerilog constrained randomization. The system transforms `randomize()` calls and constraint blocks into C++ code that interfaces with external SMT solvers (such as Z3 or cvc5) for constraint solving. The implementation spans compile-time AST transformations (`V3Randomize`) and runtime constraint solving infrastructure (`VlRandomizer`).

For unconstrained random number generation, see `VlRNG` in `[include/verilated_types.h]()`. For class infrastructure that enables randomization, see Section 3.3.

Sources: `[src/V3Randomize.cpp:16-30]`, `[src/V3Randomize.h:30-41]`, `[include/verilated_random.h:26-37]`

## System Overview

Verilator's constrained randomization transforms SystemVerilog randomization constructs into C++ code that communicates with external SMT solvers via pipes. The implementation operates in two phases:

1.  **Compile-time (`V3Randomize` pass)** - Identifies randomizable classes, transforms constraint expressions to SMT-LIB format, and generates C++ randomization methods via `V3Randomize::randomizeNetlist()` `[src/V3Randomize.cpp:32-33]`.
2.  **Runtime (`VlRandomizer`)** - Manages variable registration via `VlRandomVar` `[include/verilated_random.h:60-114]`, generates SMT queries, invokes the solver via `VlRProcess` `[include/verilated_random.cpp:100-119]`, and parses solutions.

The system supports `rand`/`randc` variables, `constraint` blocks, inline constraints (`randomize() with {}`), and control methods (`rand_mode()`, `constraint_mode()`).

**Diagram: Compile-Time to Runtime Code Flow**
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
    A1["UserSystemVerilogClass<br/>class MyClass { rand int x; constraint c { x < 10; } }"]
    end

    subgraph "CodeEntitySpace"
    B1["V3Randomize::randomizeNetlist<br/>(src/V3Randomize.cpp:32)"]
    B2["ConstraintExprVisitor<br/>(src/V3Randomize.cpp:692)"]
    B3["VlRandomizer<br/>(include/verilated_random.h:199)"]
    B4["VlRProcess<br/>(include/verilated_random.cpp:100)"]
    end

    A1 --> B1
    B1 --> B2
    B2 --> B3
    B3 --> B4
```
Sources: `[src/V3Randomize.cpp:16-33]`, `[include/verilated_random.h:60-114]`, `[include/verilated_random.cpp:100-119]`

## Architecture Components

### V3Randomize Transformation Pass

The `V3Randomize` pass (`[src/V3Randomize.cpp]()`) implements compile-time AST transformations through visitor classes that scan classes, track `rand_mode`, and build SMT-LIB expressions.

**Diagram: V3Randomize Pass Architecture**
```mermaid
graph TB
    subgraph "CodeEntitySpace"
    V1["RandomizeMarkVisitor<br/>(src/V3Randomize.cpp:125)"]
    V2["ConstraintExprVisitor<br/>(src/V3Randomize.cpp:692)"]
    V3["RandomizeVisitor<br/>(src/V3Randomize.cpp:935)"]
    end

    subgraph "Transformations"
    T1["MarkRandomClasses<br/>ClassRandom enum"]
    T2["ConvertConstraintToSMT<br/>AstSFormatF generation"]
    T3["EmitRandomizeMethods<br/>Virtual randomize methods"]
    end

    V1 --> T1
    V2 --> T2
    V3 --> T3
```

The `ClassRandom` enum tracks randomization states:
- `NONE` - `randomize()` is not called `[src/V3Randomize.cpp:59]()`
- `IS_RANDOMIZED` - `randomize()` is called `[src/V3Randomize.cpp:60]()`
- `IS_RANDOMIZED_GLOBAL` - `randomize()` is called with global constraints `[src/V3Randomize.cpp:61]()`
- `IS_RANDOMIZED_INLINE` - `randomize()` with args is called `[src/V3Randomize.cpp:62]()`
- `IS_STD_RANDOMIZED` - `std::randomize()` is called `[src/V3Randomize.cpp:63]()`

Sources: `[src/V3Randomize.cpp:58-64]`, `[src/V3Randomize.cpp:125-935]`

### VlRandomizer Runtime Framework

The `VlRandomizer` class manages runtime constraint solving, variable registration via `VlRandomVar`, and array tracking via `ArrayInfo` `[include/verilated_random.h:41-57]`.

Variable registration uses template helper methods in `write_var()` to support scalars, structs, queues (`VlQueue<T>`), unpacked arrays (`VlUnpacked<T, N>`), and associative arrays (`VlAssocArray<K, V>`).

Sources: `[include/verilated_random.h:38-114]`, `[include/verilated_random.h:318-403]`

### Constraint Expression Transformation

`ConstraintExprVisitor` converts SystemVerilog constraint expressions to SMT-LIB format by replacing AST nodes with `AstSFormatF` nodes containing SMT strings (`[src/V3Randomize.cpp:692-933]()`).

| SystemVerilog Construct | SMT-LIB Output | Implementation Method |
|-------------------------|----------------|-----------------------|
| `x + y` | `(bvadd x y)` | `AstAdd::emitSMT()` |
| `x < y` | `(bvult x y)` | `AstLt::emitSMT()` |
| `x[7:0]` | `((_ extract 7 0) x)` | `visit(AstSel*)` `[src/V3Randomize.cpp:815-833]()` |
| `cond ? a : b` | `(ite (= #b1 cond) a b)` | `visit(AstNodeCond*)` `[src/V3Randomize.cpp:781-798]()` |
| `x inside {1,2,3}` | `(or (= x #x1) (= x #x2) (= x #x3))` | `visit(AstInsideRange*)` `[src/V3Randomize.cpp:878-924]()` |

Sources: `[src/V3Randomize.cpp:692-933]`, `[src/V3Randomize.cpp:534-591]`, `[src/V3Randomize.cpp:781-924]`

## Generated Code Structure

### Randomize Method Generation

For each randomizable class, `RandomizeVisitor` generates a virtual `randomize()` method, helper functions for inline constraints (`__Vrandwith###`), and setup routines (`__Vsetup_constraints`) `[src/V3Randomize.cpp:95-104]`, `[src/V3Randomize.cpp:935-1300]()`.

Sources: `[src/V3Randomize.cpp:95-104]`, `[src/V3Randomize.cpp:935-1300]`

### Array and Struct Handling

Arrays use `ArrayInfo` (`[include/verilated_random.h:41-57]()`) to track multi-dimensional indices, flattening them into 1D indices for the SMT solver. Structs are handled via recursive member registration using dot notation paths (`[include/verilated_random.h:331-336]()`).

Sources: `[include/verilated_random.h:41-57]`, `[include/verilated_random.h:331-336]`, `[test_regress/t/t_randomize_array.v:23-231]`

## SMT Solver Integration

### VlRProcess: Solver Communication

The `VlRProcess` class (`[include/verilated_random.cpp:100-184]()`) manages bidirectional communication with external SMT solvers (Z3 or cvc5) via pipes, handling process creation, `fork()`, and stream buffering (`overflow()` and `underflow()`).

**Diagram: Solver Process Execution Space**
```mermaid
graph TB
    subgraph "CodeEntitySpace"
    P1["VlRProcess<br/>(include/verilated_random.cpp:100)"]
    F1["overflow<br/>(include/verilated_random.cpp:125)"]
    F2["underflow<br/>(include/verilated_random.cpp:143)"]
    end

    subgraph "ExternalProcess"
    S1["z3 -smt2 -in<br/>or cvc5 --lang=smt2"]
    end

    P1 --> F1
    P1 --> F2
    F1 --> S1
    S1 --> F2
```
Sources: `[include/verilated_random.cpp:100-184]`, `[include/verilated_random.cpp:216-253]`

### Constraint Solving Flow

`VlRProcess` and `VlRandomizer` coordinate to execute `(check-sat)` queries, parse solutions, and assign back randomized values to class member variables (`[include/verilated_random.cpp:369-407]()`).

Sources: `[include/verilated_random.cpp:342-407]`

## Supported Features and Limitations

### Supported Randomization Features
- `rand` and `randc` variables (`[src/V3Randomize.cpp:16-30]()`)
- Basic expressions, `inside`, `foreach`, and conditional constraints (`[test_regress/t/t_constraint_foreach.v:44-186]()`)
- Inline constraints with variable capture (`[test_regress/t/t_randomize_method_with.v:31-70]()`)
- Packed, unpacked, dynamic, associative arrays, and queues (`[test_regress/t/t_randomize_array.v:23-231]()`)

### Limitations and Unsupported Features
- External SMT solver dependency (`[include/verilated_random.cpp:215-227]()`)
- Associative array string keys limited to 128 bits (`[include/verilated_random.h:115-126]()`)
- Unsupported constraints (e.g., certain complex size methods or state dependencies) report lint errors (`[test_regress/t/t_randomize_method_types_unsup.out:1-9]()`)

Sources: `[src/V3Randomize.cpp:16-30]`, `[include/verilated_random.h:115-126]`, `[include/verilated_random.cpp:215-227]`, `[test_regress/t/t_randomize_array.v:23-231]`, `[test_regress/t/t_randomize_method_types_unsup.out:1-9]`

---

# Page: Coverage Instrumentation

# Coverage Instrumentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/V3FsmDetect.cpp](src/V3FsmDetect.cpp)
- [test_regress/t/t_cover_expr.out](test_regress/t/t_cover_expr.out)
- [test_regress/t/t_cover_expr.v](test_regress/t/t_cover_expr.v)
- [test_regress/t/t_cover_expr_max.out](test_regress/t/t_cover_expr_max.out)
- [test_regress/t/t_cover_expr_trace.out](test_regress/t/t_cover_expr_trace.out)
- [test_regress/t/t_cover_fsm_beginif.out](test_regress/t/t_cover_fsm_beginif.out)
- [test_regress/t/t_cover_fsm_beginif.v](test_regress/t/t_cover_fsm_beginif.v)
- [test_regress/t/t_cover_fsm_if_unknown_enum_multi_bad.out](test_regress/t/t_cover_fsm_if_unknown_enum_multi_bad.out)
- [test_regress/t/t_cover_fsm_if_unknown_enum_multi_bad.v](test_regress/t/t_cover_fsm_if_unknown_enum_multi_bad.v)
- [test_regress/t/t_cover_fsm_negative_extract.out](test_regress/t/t_cover_fsm_negative_extract.out)
- [test_regress/t/t_cover_fsm_negative_extract.v](test_regress/t/t_cover_fsm_negative_extract.v)
- [test_regress/t/t_cover_fsm_nonenum_unsupported_bad.out](test_regress/t/t_cover_fsm_nonenum_unsupported_bad.out)
- [test_regress/t/t_cover_fsm_nonenum_unsupported_bad.v](test_regress/t/t_cover_fsm_nonenum_unsupported_bad.v)
- [test_regress/t/t_cover_fsm_plain_always_zerohit_multi.out](test_regress/t/t_cover_fsm_plain_always_zerohit_multi.out)
- [test_regress/t/t_cover_fsm_transition_shapes_multi.out](test_regress/t/t_cover_fsm_transition_shapes_multi.out)
- [test_regress/t/t_cover_fsm_transition_shapes_multi.v](test_regress/t/t_cover_fsm_transition_shapes_multi.v)
- [test_regress/t/t_cover_fsm_transition_shapes_no_inline.py](test_regress/t/t_cover_fsm_transition_shapes_no_inline.py)
- [test_regress/t/t_cover_line.out](test_regress/t/t_cover_line.out)
- [test_regress/t/t_cover_line.v](test_regress/t/t_cover_line.v)
- [test_regress/t/t_cover_line.vlt](test_regress/t/t_cover_line.vlt)
- [test_regress/t/t_cover_line_cc.info.out](test_regress/t/t_cover_line_cc.info.out)
- [test_regress/t/t_cover_line_expr.out](test_regress/t/t_cover_line_expr.out)
- [test_regress/t/t_cover_line_trace.out](test_regress/t/t_cover_line_trace.out)
- [test_regress/t/t_cover_line_wide_ternary.out](test_regress/t/t_cover_line_wide_ternary.out)
- [test_regress/t/t_cover_line_wide_ternary.py](test_regress/t/t_cover_line_wide_ternary.py)
- [test_regress/t/t_cover_line_wide_ternary.v](test_regress/t/t_cover_line_wide_ternary.v)
- [test_regress/t/t_cover_toggle.out](test_regress/t/t_cover_toggle.out)
- [test_regress/t/t_cover_toggle.py](test_regress/t/t_cover_toggle.py)
- [test_regress/t/t_cover_toggle.v](test_regress/t/t_cover_toggle.v)
- [test_regress/t/t_cover_toggle__points.out](test_regress/t/t_cover_toggle__points.out)
- [test_regress/t/t_cover_toggle_min.info.out](test_regress/t/t_cover_toggle_min.info.out)
- [test_regress/t/t_dfg_result_var_ext_write.py](test_regress/t/t_dfg_result_var_ext_write.py)
- [test_regress/t/t_dfg_result_var_ext_write.v](test_regress/t/t_dfg_result_var_ext_write.v)
- [test_regress/t/t_fsmmulti_combo_multi_warn_bad.out](test_regress/t/t_fsmmulti_combo_multi_warn_bad.out)
- [test_regress/t/t_fsmmulti_combo_multi_warn_bad.v](test_regress/t/t_fsmmulti_combo_multi_warn_bad.v)
- [test_regress/t/t_fsmmulti_same_bad.out](test_regress/t/t_fsmmulti_same_bad.out)
- [test_regress/t/t_fsmmulti_same_bad.v](test_regress/t/t_fsmmulti_same_bad.v)
- [test_regress/t/t_fsmmulti_warn_bad.out](test_regress/t/t_fsmmulti_warn_bad.out)
- [test_regress/t/t_fsmmulti_warn_bad.v](test_regress/t/t_fsmmulti_warn_bad.v)
- [test_regress/t/t_inst_tree_inl0_pub1.py](test_regress/t/t_inst_tree_inl0_pub1.py)
- [test_regress/t/t_math_cond_short_circuit.py](test_regress/t/t_math_cond_short_circuit.py)
- [test_regress/t/t_math_cond_short_circuit.v](test_regress/t/t_math_cond_short_circuit.v)
- [test_regress/t/t_vlcov_info.info.out](test_regress/t/t_vlcov_info.info.out)

</details>



## Purpose and Scope

Coverage Instrumentation is the compile-time transformation pass that inserts coverage collection points into the design. This pass analyzes the AST and adds coverage declaration nodes (`AstCoverDecl`) and coverage increment nodes (`AstCoverInc`) at strategic locations to track code execution, signal transitions, and expression evaluation during simulation.

This document covers the compile-time instrumentation performed by `V3Coverage` and `V3FsmDetect`. For information about the runtime coverage collection infrastructure, see [Coverage Runtime](#7.9). For trace-based coverage analysis, see [Tracing Instrumentation](#5.5).

Sources: [src/V3Coverage.cpp:1-25](), [src/V3FsmDetect.cpp:1-25]()

## Coverage Types

Verilator supports five types of coverage, each instrumented differently during this pass:

| Coverage Type | Instrumentation Target | Purpose |
|--------------|----------------------|---------|
| **Line** | Statement execution points | Tracks which statements were executed |
| **Toggle** | Signal bit transitions | Tracks 0→1 and 1→0 transitions on signals |
| **Branch** | Conditional branches (if/case) | Tracks which branches were taken |
| **Expression** | Boolean subexpressions | Tracks which conditions evaluated true/false |
| **FSM** | Finite State Machine states and transitions | Tracks FSM state reachability and transition coverage |

Each coverage type is controlled independently via command-line options (`--coverage-line`, `--coverage-toggle`, etc.) and can be selectively disabled using metacomments (`// verilator coverage_off`).

Sources: [src/V3Coverage.cpp:1-25](), [src/V3FsmDetect.cpp:1-25]()

## Transformation Architecture

The `V3Coverage` pass is responsible for line, branch, expression, and toggle coverage. The `V3FsmDetect` pass handles FSM coverage.

```mermaid
graph TB
    subgraph "Input AST"
        A[("AstNode")]
    end
    
    subgraph "Verilator Passes"
        V3COVERAGE["V3Coverage Pass"]
        V3FSMDETECT["V3FsmDetect Pass"]
    end
    
    subgraph "V3Coverage Internals"
        CVISITOR["CoverageVisitor"]
        LINECHECK["Line Coverage<br/>(AstCoverDecl, AstCoverInc)"]
        BRANCHCHECK["Branch Coverage<br/>(AstCoverDecl, AstCoverInc)"]
        TOGGLECHECK["Toggle Coverage<br/>(AstCoverToggle)"]
        EXPRCHECK["Expression Coverage<br/>(AstCoverDecl, AstCoverInc)"]
    end

    subgraph "V3FsmDetect Internals"
        FSMVISITOR["FsmDetectVisitor"]
        FSMSTATE["FSM State Detection"]
        FSMTRANS["FSM Transition Detection"]
        FSMINSTRUMENT["FSM Instrumentation<br/>(AstCoverDecl, AstCoverInc)"]
    end
    
    subgraph "Instrumented AST"
        DECL["AstCoverDecl"]
        INC["AstCoverInc"]
        TOGGLE["AstCoverToggle"]
    end
    
    A --> V3COVERAGE
    A --> V3FSMDETECT

    V3COVERAGE --> CVISITOR
    CVISITOR --> LINECHECK
    CVISITOR --> BRANCHCHECK
    CVISITOR --> TOGGLECHECK
    CVISITOR --> EXPRCHECK

    V3FSMDETECT --> FSMVISITOR
    FSMVISITOR --> FSMSTATE
    FSMVISITOR --> FSMTRANS
    FSMSTATE --> FSMINSTRUMENT
    FSMTRANS --> FSMINSTRUMENT

    LINECHECK --> DECL
    LINECHECK --> INC
    BRANCHCHECK --> DECL
    BRANCHCHECK --> INC
    TOGGLECHECK --> TOGGLE
    EXPRCHECK --> DECL
    EXPRCHECK --> INC
    FSMINSTRUMENT --> DECL
    FSMINSTRUMENT --> INC
```
Sources: [src/V3Coverage.cpp:1-168](), [src/V3FsmDetect.cpp:1-100]()

## Coverage Point Insertion Process

The `CoverageVisitor` (for line, branch, expression, toggle) and `FsmDetectVisitor` (for FSM) traverse the AST. For each candidate location, they perform checks and insert instrumentation.

### Common Insertion Logic

The `CoverageVisitor` uses a `CheckState` struct to manage coverage enablement and handles.
`CheckState::lineCoverageOn()` and `CheckState::exprCoverageOn()` determine if instrumentation should occur based on global options, module settings, and fileline pragmas. 

```mermaid
graph LR
    subgraph "Instrumentation Decision Flow (CoverageVisitor)"
        NODE["AstNode"]
        CHECK_ON{"m_state.m_on?"}
        CHECK_MOD_OFF{"m_state.m_inModOff?"}
        CHECK_FILELINE{"nodep->fileline()->coverageOn()?"}
        CHECK_OPT{"v3Global.opt.coverageX()?"}
        ELIGIBLE["Eligible for Coverage"]
        SKIP["Skip Instrumentation"]
        
        NODE --> CHECK_ON
        CHECK_ON -- No --> SKIP
        CHECK_ON -- Yes --> CHECK_MOD_OFF
        CHECK_MOD_OFF -- Yes --> SKIP
        CHECK_MOD_OFF -- No --> CHECK_FILELINE
        CHECK_FILELINE -- No --> SKIP
        CHECK_FILELINE -- Yes --> CHECK_OPT
        CHECK_OPT -- No --> SKIP
        CHECK_OPT -- Yes --> ELIGIBLE
    end
```
Sources: [src/V3Coverage.cpp:118-131]()

## Line and Branch Coverage Implementation

### Line Coverage

Line coverage tracks whether a statement was executed. The `CoverageVisitor` identifies statement nodes that represent distinct source lines. It creates an `AstCoverDecl` with type `VCoverType::LINE` and inserts an `AstCoverInc` node at the end of the statement list for that line. 

```mermaid
graph TB
    subgraph "Before Transformation"
        STMT1["statement1;"]
        STMT2["statement2;"]
    end
    
    subgraph "After Transformation"
        DECL1["AstCoverDecl<br/>(LINE, __VLTcov_line1)"]
        STMT1T["statement1;"]
        INC1["AstCoverInc<br/>(__VLTcov_line1)"]
        DECL2["AstCoverDecl<br/>(LINE, __VLTcov_line2)"]
        STMT2T["statement2;"]
        INC2["AstCoverInc<br/>(__VLTcov_line2)"]
    end
    
    STMT1 -.->|Transform| DECL1
    STMT1 -.->|Transform| STMT1T
    STMT1 -.->|Transform| INC1
    STMT2 -.->|Transform| DECL2
    STMT2 -.->|Transform| STMT2T
    STMT2 -.->|Transform| INC2
```
Sources: [src/V3Coverage.cpp:16-24]()

### Branch Coverage

Branch coverage tracks which paths through conditional statements were taken. The `CoverageVisitor` inserts coverage increments at the beginning of each branch's statement list. This applies to `AstIf` (for if/else branches) and `AstCaseItem` (for case branches).

Sources: [src/V3Coverage.cpp:16-24]()

## Expression Coverage

Expression coverage provides fine-grained tracking of Boolean subexpressions within conditions. This helps identify which combinations of terms were exercised.

### Eligibility Checking

Not all expressions are eligible for expression coverage. The `ExprCoverageEligibleVisitor` checks:
- No class object references (objects may not persist until coverage collection). 
- Only expressions marked as `isExprCoverageEligible()`. 

```mermaid
graph TB
    EXPR["Boolean<br/>Expression (AstNodeExpr)"]
    ELIGIBLE_VISITOR["ExprCoverageEligibleVisitor"]
    IS_ELIGIBLE{"m_eligible = true?"}
    DECOMPOSE["Decompose into<br/>Subexpressions"]
    CLONE["Clone for<br/>Coverage"]
    INSTRUMENT["Insert AstCoverDecl/AstCoverInc"]
    SKIP["Skip"]
    
    EXPR --> ELIGIBLE_VISITOR
    ELIGIBLE_VISITOR --> IS_ELIGIBLE
    IS_ELIGIBLE -- Yes --> DECOMPOSE
    IS_ELIGIBLE -- No --> SKIP
    DECOMPOSE --> CLONE
    CLONE --> INSTRUMENT
```
Sources: [src/V3Coverage.cpp:39-82]()

### Expression Coverage Transformation

For eligible expressions, the `CoverageVisitor` performs the following:
1. **Clones the expression** to avoid modifying the original logic.
2. **Wraps each subexpression** in a coverage increment node.
3. **Associates coverage points** with specific source locations.

Example: For expression `(a && b) || c`:
- Coverage point for `a`
- Coverage point for `b`
- Coverage point for `a && b`
- Coverage point for `c`
- Coverage point for full expression

Sources: [src/V3Coverage.cpp:651-800]()

## Toggle Coverage

Toggle coverage tracks signal bit transitions (0→1 and 1→0). This requires special instrumentation because it monitors changes over time.

### Toggle Instrumentation Mechanism

The `CoverageVisitor` inserts `AstCoverToggle` nodes. These nodes are later transformed by the `V3Clock` pass. 

The `V3Clock` pass converts an `AstCoverToggle` node into an `AstIf` statement that compares the current signal value (`origp`) with a shadow variable (`changep`) storing the previous value. If they differ, the coverage counter (`incp`) is incremented, and the shadow variable is updated. 

```mermaid
graph TD
    subgraph "V3Coverage Pass"
        ORIG_SIGNAL["Original Signal (AstVarRef)"]
        SHADOW_VAR_REF["Shadow Variable (AstVarRef)"]
        COVER_INC["Coverage Increment (AstCoverInc)"]
        AST_COVER_TOGGLE["AstCoverToggle<br/>(incp, origp, changep)"]
        ORIG_SIGNAL --> AST_COVER_TOGGLE
        SHADOW_VAR_REF --> AST_COVER_TOGGLE
        COVER_INC --> AST_COVER_TOGGLE
    end

    subgraph "V3Clock Pass Transformation"
        AST_COVER_TOGGLE --> IF_STMT["AstIf (comparedp)"]
        IF_STMT --> THEN_BLOCK["Then Block"]
        COMPARED_EXPR["AstNeq (AstXor(origp, changeRdp), 0)"]
        THEN_BLOCK --> INC_ACTION["incp (AstCoverInc)"]
        THEN_BLOCK --> ASSIGN_SHADOW["AstAssign (changeWrp = origp)"]
        
        AST_COVER_TOGGLE -- becomes --> IF_STMT
        IF_STMT -- condition --> COMPARED_EXPR
        IF_STMT -- then --> INC_ACTION
        IF_STMT -- then --> ASSIGN_SHADOW
    end
```
Sources: [src/V3Coverage.cpp:150-200]()

## FSM Coverage

FSM coverage identifies and instruments Finite State Machines (FSMs) in the design to track state reachability and transition coverage. This is handled by the `V3FsmDetect` pass.

### FSM Detection

The `V3FsmDetect` pass analyzes `always_ff` blocks to identify state registers and their associated state logic. It looks for common FSM patterns, such as `case` statements on a state variable.

### FSM Instrumentation

Once an FSM is detected, `V3FsmDetect` inserts `AstCoverDecl` and `AstCoverInc` nodes for:
- **State Coverage**: For each state in the FSM, to track if the state was entered.
- **Transition Coverage**: For each possible state transition, to track if the transition occurred.

Sources: [src/V3FsmDetect.cpp:1-25]()

## Coverage Declaration Structure

Each `AstCoverDecl` contains:

| Field | Purpose |
|-------------|---------|
| `declp()` | Pointer to the coverage point declaration |
| `type()` | Coverage type (LINE, TOGGLE, BRANCH, EXPRESSION, FSM_STATE, FSM_TRANSITION) |
| `comment()` | Human-readable description |
| `offset()` | Per-module unique identifier |
| `fileline()` | Source location information |

The declarations are collected in the module and later used during code emission to:
- Generate coverage arrays in the emitted C++
- Create registration calls to `VerilatedCovContext`
- Produce coverage output files

Sources: [src/V3Coverage.cpp:800-1000]()

## Integration with Runtime System

The coverage instrumentation integrates with the runtime through:

### Compile-Time Generation

1. **Coverage Arrays**: Generated in each module's C++ class.
2. **Registration Functions**: Created to register coverage points with `VerilatedCovContext`.
3. **Increment Calls**: Inline code to increment coverage counters.

### Runtime Collection

The runtime component (see [Coverage Runtime](#7.9)) provides:
- `VerilatedCovContext`: Central coverage tracking object.
- Coverage item storage and aggregation.
- Output file generation in coverage format.

```mermaid
graph LR
    subgraph "Compile-Time"
        COVERINC["AstCoverInc<br/>(instrumented)"]
        EMIT["V3Emit"]
        CPPCODE["Generated C++<br/>__VLTcov[n]++"]
    end
    
    subgraph "Runtime"
        ARRAY["Coverage Array<br/>__VLTcov[]"]
        CONTEXT["VerilatedCovContext"]
        OUTPUT["Coverage<br/>Output File"]
    end
    
    COVERINC --> EMIT
    EMIT --> CPPCODE
    CPPCODE --> ARRAY
    ARRAY --> CONTEXT
    CONTEXT --> OUTPUT
```
Sources: [src/V3Coverage.cpp:1000-1160]()

## Coverage Emission Process

After instrumentation, the coverage-related AST nodes are processed by later passes:

1. **V3EmitC**: Generates C++ code for coverage increments and declarations.
2. **Coverage Array Allocation**: Creates per-module arrays to hold coverage counters.
3. **Registration Code**: Generates calls to register coverage points with their metadata.
4. **Dump Functions**: Creates functions to write coverage data to files.

The emitted coverage data format is compatible with coverage analysis tools and can be merged across multiple simulation runs.

Sources: [src/V3Coverage.cpp:1160]()

## Key Classes and Methods

| Class/Method | Purpose |
|-------------|---------|
| `V3Coverage::coverage()` | Main entry point for line, branch, expression, and toggle coverage transformation. |
| `CoverageVisitor` | Primary visitor that traverses AST for line, branch, expression, and toggle instrumentation. [src/V3Coverage.cpp:87-168]() |
| `ExprCoverageEligibleVisitor` | Checks if expressions can be instrumented for expression coverage. [src/V3Coverage.cpp:39-82]() |
| `V3FsmDetect::fsmDetect()` | Main entry point for FSM coverage transformation. |
| `FsmDetectVisitor` | Primary visitor that traverses AST for FSM detection and instrumentation. |
| `AstCoverDecl` | AST node representing a coverage point declaration. |
| `AstCoverInc` | AST node representing a coverage counter increment. |
| `AstCoverToggle` | AST node for toggle coverage logic, later transformed by `V3Clock`. |
| `VerilatedCovContext` | Runtime context for coverage collection. |

Sources: [src/V3Coverage.cpp:1-1160](), [src/V3FsmDetect.cpp:1-100]()

---

# Page: Tracing Instrumentation

# Tracing Instrumentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/verilated.cpp](include/verilated.cpp)
- [include/verilated.h](include/verilated.h)
- [include/verilated_cov.cpp](include/verilated_cov.cpp)
- [include/verilated_cov.h](include/verilated_cov.h)
- [include/verilated_dpi.cpp](include/verilated_dpi.cpp)
- [include/verilated_dpi.h](include/verilated_dpi.h)
- [include/verilated_fst_c.cpp](include/verilated_fst_c.cpp)
- [include/verilated_fst_c.h](include/verilated_fst_c.h)
- [include/verilated_imp.h](include/verilated_imp.h)
- [include/verilated_save.cpp](include/verilated_save.cpp)
- [include/verilated_save.h](include/verilated_save.h)
- [include/verilated_sym_props.h](include/verilated_sym_props.h)
- [include/verilated_syms.h](include/verilated_syms.h)
- [include/verilated_trace.h](include/verilated_trace.h)
- [include/verilated_trace_imp.h](include/verilated_trace_imp.h)
- [include/verilated_vcd_c.cpp](include/verilated_vcd_c.cpp)
- [include/verilated_vcd_c.h](include/verilated_vcd_c.h)
- [include/verilated_vpi.cpp](include/verilated_vpi.cpp)
- [include/verilated_vpi.h](include/verilated_vpi.h)
- [include/verilatedos.h](include/verilatedos.h)
- [include/verilatedos_c.h](include/verilatedos_c.h)
- [src/V3Active.cpp](src/V3Active.cpp)
- [src/V3Case.cpp](src/V3Case.cpp)
- [src/V3Clock.cpp](src/V3Clock.cpp)
- [src/V3Coverage.cpp](src/V3Coverage.cpp)
- [src/V3Delayed.cpp](src/V3Delayed.cpp)
- [src/V3Depth.cpp](src/V3Depth.cpp)
- [src/V3DepthBlock.cpp](src/V3DepthBlock.cpp)
- [src/V3Descope.cpp](src/V3Descope.cpp)
- [src/V3EmitCSyms.cpp](src/V3EmitCSyms.cpp)
- [src/V3Expand.cpp](src/V3Expand.cpp)
- [src/V3Gate.cpp](src/V3Gate.cpp)
- [src/V3Graph.cpp](src/V3Graph.cpp)
- [src/V3Graph.h](src/V3Graph.h)
- [src/V3GraphAcyc.cpp](src/V3GraphAcyc.cpp)
- [src/V3GraphAlg.cpp](src/V3GraphAlg.cpp)
- [src/V3Inline.cpp](src/V3Inline.cpp)
- [src/V3Inst.cpp](src/V3Inst.cpp)
- [src/V3Order.cpp](src/V3Order.cpp)
- [src/V3OrderGraph.h](src/V3OrderGraph.h)
- [src/V3Premit.cpp](src/V3Premit.cpp)
- [src/V3Scope.cpp](src/V3Scope.cpp)
- [src/V3Simulate.h](src/V3Simulate.h)
- [src/V3Slice.cpp](src/V3Slice.cpp)
- [src/V3Subst.cpp](src/V3Subst.cpp)
- [src/V3Table.cpp](src/V3Table.cpp)
- [src/V3Trace.cpp](src/V3Trace.cpp)
- [src/V3TraceDecl.cpp](src/V3TraceDecl.cpp)
- [src/V3Tristate.cpp](src/V3Tristate.cpp)
- [src/V3Unknown.cpp](src/V3Unknown.cpp)
- [test_regress/t/t_vpi_var.cpp](test_regress/t/t_vpi_var.cpp)
- [test_regress/t/t_vpi_var.v](test_regress/t/t_vpi_var.v)
- [test_regress/t/t_vpi_var2.v](test_regress/t/t_vpi_var2.v)
- [test_regress/t/t_vpi_var3.v](test_regress/t/t_vpi_var3.v)

</details>



## Purpose and Scope

This page documents Verilator's tracing instrumentation subsystem, which analyzes the design to determine when traced variables can change, allocates activity flags for efficient incremental tracing, identifies duplicate signals, and generates trace initialization and dump functions. The instrumentation is performed by two primary passes: `V3Trace` for activity analysis and graph-based optimization, and `V3TraceDecl` for signal selection and trace function generation.

For information about the runtime tracing infrastructure that executes these generated functions, see [Tracing Infrastructure](#7.8). For the scheduling system that sets up the evaluation regions where activity flags are set, see [Scheduling and Evaluation Regions](#5.1).

## Overview

Tracing instrumentation transforms the design to enable efficient waveform generation (VCD, FST formats) by:

1.  **Activity Analysis** - Determining which traced signals can change in each evaluation context through graph-based dataflow analysis
2.  **Signal Deduplication** - Identifying signals with identical values to reduce trace file size and runtime overhead
3.  **Activity Flag Allocation** - Creating boolean flags that track whether traced signals have changed, enabling efficient incremental tracing
4.  **Code Insertion** - Inserting assignments to set activity flags when traced variables are modified
5.  **Trace Function Generation** - Creating initialization, full-dump, and incremental-dump functions that emit trace data

The system operates in two main phases executed by `V3Trace` and `V3TraceDecl`, which run after scheduling but before final code generation.

Sources: [src/V3Trace.cpp:16-35](), [src/V3TraceDecl.cpp:16-20]()

## Pipeline Position

```mermaid
graph TD
    V3Sched["V3Sched<br/>Create evaluation regions"]
    V3Clock["V3Clock<br/>Post-scheduling transforms"]
    V3TraceDecl["V3TraceDecl<br/>Create trace declarations<br/>for eligible signals"]
    V3Trace["V3Trace<br/>Activity analysis<br/>Deduplication<br/>Activity flag allocation"]
    V3EmitC["V3EmitC<br/>C++ code generation"]

    V3Sched --> V3Clock
    V3Clock --> V3TraceDecl
    V3TraceDecl --> V3Trace
    V3Trace --> V3EmitC

    V3TraceDecl -.-> |"Creates AstTraceDecl nodes"| V3Trace
    V3Trace -.-> |"Inserts AstTraceInc nodes"| V3EmitC
```

Sources: [src/V3Trace.cpp:1-50](), [src/V3TraceDecl.cpp:1-36]()

## V3TraceDecl: Signal Selection and Declaration

`V3TraceDecl` runs first and is responsible for identifying which signals should be traced and creating `AstTraceDecl` nodes for them. This pass operates on a per-scope basis, traversing the design hierarchy to find traceable variables.

### Signal Eligibility Criteria

Variables are traced if they meet these conditions:
- User-visible (not compiler-generated temporaries)
- Appropriate data type (basic types, packed arrays, structs)
- Not explicitly excluded by `/*verilator tracing_off*/` pragmas
- Public signals or internal signals when `--trace-params` is enabled
- Within modules that have tracing enabled

Sources: [src/V3TraceDecl.cpp:122-127]()

### Hierarchical Path Handling

The `PathAdjustor` class manages hierarchical scope prefixes in the trace output:

```mermaid
graph TD
    Start["Current Path: ''"]
    Push1["Push 'top'<br/>Path: 'top '"]
    Push2["Push 'sub'<br/>Path: 'top sub '"]
    Signal["Emit Signal<br/>'mysignal'"]
    Pop1["Pop Prefix<br/>Path: 'top '"]
    Push3["Push 'sub2'<br/>Path: 'top sub2 '"]

    Start --> Push1
    Push1 --> Push2
    Push2 --> Signal
    Signal --> Pop1
    Pop1 --> Push3

    style Start fill:#f9f9f9
    style Signal fill:#f9f9f9
```

The `PathAdjustor` emits `AstTracePushPrefix` and `AstTracePopPrefix` nodes to adjust the hierarchical context as the traversal moves between scopes. This ensures each signal is recorded with its full hierarchical path in the trace file.

Sources: [src/V3TraceDecl.cpp:41-91](), [src/V3TraceDecl.cpp:96-300]()

### Trace Initialization Function Generation

`V3TraceDecl` creates multiple initialization functions to avoid exceeding C++ compiler limits:

-   **Top-level initialization functions** - `trace_init_top` with calls to scope-specific functions
-   **Scope-specific functions** - `trace_init_sub__N` for each scope, created when size threshold exceeded
-   **Function splitting** - Controlled by `--output-split-ctrace` option (default: split into manageable sizes)

Each function emits trace declarations in hierarchical order, with proper prefix adjustments between scopes.

Sources: [src/V3TraceDecl.cpp:100-120](), [src/V3TraceDecl.cpp:404-480]()

## V3Trace: Activity Analysis and Graph Construction

`V3Trace` performs a sophisticated two-pass graph analysis to determine when traced variables can change. This analysis enables efficient incremental tracing by inserting activity flags only where needed.

### Graph Structure

The trace analysis builds a graph with four types of vertices:

```mermaid
graph LR
    CFunc["TraceCFuncVertex<br/>Represents C functions<br/>that may write variables"]
    Var["TraceVarVertex<br/>Represents variables<br/>being written"]
    Trace["TraceTraceVertex<br/>Represents trace declarations<br/>AstTraceDecl nodes"]
    Activity["TraceActivityVertex<br/>Represents activity contexts<br/>insertion points for flags"]

    CFunc -->|"writes to"| Var
    Var -->|"traced by"| Trace
    Activity -->|"enables"| Trace
    CFunc -->|"called from"| Activity

    style CFunc fill:#f9f9f9
    style Var fill:#f9f9f9
    style Trace fill:#f9f9f9
    style Activity fill:#f9f9f9
```

Sources: [src/V3Trace.cpp:55-153]()

**Vertex Types:**

-   **`TraceActivityVertex`** - Represents a point where activity flags can be set, associated with an `AstActive` (sensitivity domain) or special always/slow contexts [src/V3Trace.cpp:55-98]()
-   **`TraceCFuncVertex`** - Represents a C function (`AstCFunc`) that may write to traced variables [src/V3Trace.cpp:100-114]()
-   **`TraceTraceVertex`** - Represents a trace declaration (`AstTraceDecl`) for a specific signal [src/V3Trace.cpp:116-137]()
-   **`TraceVarVertex`** - Represents a variable scope (`AstVarScope`) that is written [src/V3Trace.cpp:139-153]()

### Two-Pass Graph Construction

#### Pass 1: Building the Graph Structure

The first pass creates vertices and establishes initial edges:

```mermaid
graph TD
    subgraph "Pass 1: Graph Building"
        Start["Visit AstNetlist"]
        TraceDecl["Found AstTraceDecl<br/>Create TraceTraceVertex"]
        CFunc["Found AstCFunc<br/>Create TraceCFuncVertex"]
        CCall["Found AstCCall<br/>Add edge CCall->CFunc"]
        VarRef["Found AstVarRef READ<br/>Create TraceVarVertex<br/>Add edge VarRef->TraceDecl"]
        PublicEntry["Public CFuncs<br/>Add spontaneous call edges"]
    end

    Start --> TraceDecl
    Start --> CFunc
    Start --> CCall
    Start --> VarRef
    Start --> PublicEntry

    TraceDecl -.-> |"user1p"| TraceVertex["TraceTraceVertex"]
    CFunc -.-> |"user1p"| CFuncVertex["TraceCFuncVertex"]
    VarRef -.-> |"user1p"| VarVertex["TraceVarVertex"]

    style Start fill:#f9f9f9
```

During Pass 1:
-   Each `AstTraceDecl` creates a `TraceTraceVertex` [src/V3Trace.cpp:380-381]()
-   Each `AstCFunc` creates a `TraceCFuncVertex` [src/V3Trace.cpp:390-391]()
-   Each `AstCCall` creates an edge from caller to callee function [src/V3Trace.cpp:400-401]()
-   Each `AstVarRef` with READ access creates edges to traced declarations [src/V3Trace.cpp:410-411]()
-   Public entry points are treated as spontaneous calls [src/V3Trace.cpp:420-421]()

Sources: [src/V3Trace.cpp:16-35](), [src/V3Trace.cpp:380-500]()

#### Pass 2: Adding Write Edges

The second pass identifies which functions write to which variables:

```mermaid
graph TD
    subgraph "Pass 2: Write Analysis"
        Start2["Visit all CFuncs again"]
        FindWrite["Found AstVarRef WRITE"]
        AddEdge["Add edge<br/>CFunc -> VarVertex"]
        Propagate["Graph propagation<br/>determines reachability"]
    end

    Start2 --> FindWrite
    FindWrite --> AddEdge
    AddEdge --> Propagate

    style Start2 fill:#f9f9f9
```

After Pass 2, the graph contains complete dataflow information showing which functions can write to which traced variables, enabling precise activity analysis.

Sources: [src/V3Trace.cpp:500-600]()

## Activity Analysis

After graph construction, `V3Trace` processes the graph to:

1.  **Determine Activity Relationships** - Walk the graph to find which activity contexts can reach which trace declarations through function calls and variable writes
2.  **Allocate Activity Codes** - Assign unique activity code numbers to each distinct activity context
3.  **Handle Special Cases**:
    -   `ACTIVITY_NEVER` - Signals that never change (constants) [src/V3Trace.cpp:61]()
    -   `ACTIVITY_ALWAYS` - Signals that must always be checked [src/V3Trace.cpp:62]()
    -   `ACTIVITY_SLOW` - Signals in slow (initialization) paths [src/V3Trace.cpp:63]()

```mermaid
graph TD
    subgraph "Activity Code Allocation"
        Analyze["Analyze graph<br/>connectivity"]
        Group["Group traces by<br/>activity set"]
        Allocate["Allocate activity<br/>code numbers"]
        Insert["Insert AstTraceInc<br/>nodes to set flags"]
        Special["Handle ALWAYS/NEVER<br/>special cases"]
    end

    Analyze --> Group
    Group --> Allocate
    Allocate --> Insert
    Allocate --> Special

    style Analyze fill:#f9f9f9
```

The system maintains a `m_activityNumber` counter [src/V3Trace.cpp:181]() and allocates codes sequentially. Activity codes are stored in bit fields within an activity variable (`m_activityVscp`) [src/V3Trace.cpp:180](), allowing efficient checking of multiple activities.

Sources: [src/V3Trace.cpp:175-195](), [src/V3Trace.cpp:700-900]()

## Signal Deduplication

`V3Trace` performs deduplication to reduce trace file size and overhead. The `detectDuplicates()` method uses `V3DupFinder` with expression hashing to identify signals with identical values.

### Deduplication Process

```mermaid
graph TD
    subgraph "Deduplication Algorithm"
        Start["Iterate all<br/>TraceTraceVertex"]
        Hash["Hash the trace<br/>value expression"]
        Check{"Expression<br/>already seen?"}
        New["Insert into<br/>hash table"]
        Dup["Mark as duplicate<br/>Point to original"]
        Assign["Assign same<br/>trace code"]
    end

    Start --> Hash
    Hash --> Check
    Check -->|No| New
    Check -->|Yes| Dup
    Dup --> Assign

    style Start fill:#f9f9f9
```

When a duplicate is found:
-   The `TraceTraceVertex::duplicatep()` pointer is set to point to the original signal's vertex [src/V3Trace.cpp:133-136]()
-   Both signals share the same trace code in the output
-   Only the original signal's value is actually traced; the duplicate references the same data

This is safe because the hashing ensures the expressions are structurally identical (produce the same values).

Sources: [src/V3Trace.cpp:202-222](), [src/V3Trace.cpp:116-137]()

## Trace Function Generation

After analysis, `V3Trace` generates three types of trace functions for the top module:

### Generated Functions

| Function | Purpose | When Called |
|----------|---------|-------------|
| `trace_init_top` | Register all traced signals with the trace format backend | Once at start of tracing |
| `trace_full_top` | Emit all signal values | First trace record, after reset |
| `trace_chg_top` | Emit only signals that changed | Every subsequent time step |

Sources: [src/V3Trace.cpp:1100-1300]()

### Parallel Trace Function Generation

For VCD format with `--trace-threads` enabled, the incremental trace function is parallelized:

```mermaid
graph TD
    subgraph "Parallel Trace Generation"
        Main["trace_chg_top"]
        Sub0["trace_chg_sub_0<br/>Thread 0"]
        Sub1["trace_chg_sub_1<br/>Thread 1"]
        SubN["trace_chg_sub_N<br/>Thread N-1"]

        Main -->|"spawn"| Sub0
        Main -->|"spawn"| Sub1
        Main -->|"spawn"| SubN

        Sub0 -->|"wait"| Done["Continue"]
        Sub1 -->|"wait"| Done
        SubN -->|"wait"| Done
    end

    style Main fill:#f9f9f9
    style Done fill:#f9f9f9
```

The `m_parallelism` member (set to `v3Global.opt.threads()` when `--trace-threads` is enabled) controls how many parallel trace functions are created. Signals are distributed across threads based on their hash values to balance load.

Sources: [src/V3Trace.cpp:185-190](), [src/V3Trace.cpp:1100-1300]()

### Trace Emission Code Structure

For each traced signal in the incremental trace function:

```mermaid
graph LR
    Check["Check activity flag<br/>if (activity[code] && ...)"]
    Eval["Evaluate signal<br/>read current value"]
    Compare["Compare with<br/>previous value"]
    Emit["Call trace backend<br/>e.g., vcdp->chg()"]
    Store["Store new<br/>previous value"]

    Check -->|"active"| Eval
    Eval --> Compare
    Compare -->|"changed"| Emit
    Emit --> Store

    style Check fill:#f9f9f9
    style Emit fill:#f9f9f9
```

The generated code checks:
1.  Activity flag - Has the sensitivity domain executed?
2.  Value change - Is the current value different from the previously traced value?

Only if both conditions are true does it call the trace backend to emit the change.

Sources: [src/V3Trace.cpp:900-1100]()

## Activity Flag Variables

Activity flags are stored in a bit-packed array variable:

-   **Type**: `uint32_t` array, sized to hold all activity code bits
-   **Scope**: Member variable of the generated model class (e.g., `__VacticeTriggered`)
-   **Initialization**: Cleared at the start of each evaluation cycle
-   **Setting**: Set by `AstTraceInc` nodes inserted by `V3Trace` in active blocks

The activity flag variable is created in the top scope and accessed by all trace functions. Its size is determined by the number of unique activity contexts found during analysis.

Sources: [src/V3Trace.cpp:175-185](), [src/V3Trace.cpp:600-700]()

## Integration with Code Generation

The trace instrumentation creates AST nodes that are processed by later passes:

### Node Types Created

| AST Node | Purpose |
|----------|---------|
| `AstTraceDecl` | Declares a signal to be traced (created by V3TraceDecl) |
| `AstTraceInc` | Sets an activity flag when executed (inserted by V3Trace) |
| `AstTracePushPrefix` | Adjusts hierarchical prefix for following signals |
| `AstTracePopPrefix` | Restores previous hierarchical prefix level |
| `AstCFunc` with trace functions | Container for trace initialization/dump functions |

Sources: [src/V3Trace.cpp:1-50](), [src/V3TraceDecl.cpp:1-36]()

### V3EmitC Processing

During C++ code emission (`V3EmitC`):
-   `AstTraceDecl` nodes generate calls to `trace->declBit()`, `declBus()`, etc. to register signals
-   `AstTraceInc` nodes generate assignments like `vlSymsp->__VactiveTriggered[code] = 1U`
-   Trace functions are emitted as class methods in the generated model files
-   Activity variable is emitted as a member variable

Sources: [src/V3Trace.cpp:1-50](), [src/V3TraceDecl.cpp:1-36]()

## Example: Trace Instrumentation Flow

Consider a simple design:

```systemverilog
module top;
  logic [7:0] counter;
  logic clk;

  always_ff @(posedge clk) begin
    counter <= counter + 1;
  end
endmodule
```

The trace instrumentation proceeds as:

1.  **V3TraceDecl** creates `AstTraceDecl` nodes for `counter` and `clk` [src/V3TraceDecl.cpp:302-303]()
2.  **V3Trace** builds graph:
    -   `TraceTraceVertex` for `counter` declaration
    -   `TraceTraceVertex` for `clk` declaration
    -   `TraceVarVertex` for `counter` variable writes
    -   `TraceCFuncVertex` for the generated C function containing the always block
    -   `TraceActivityVertex` for the clocked sensitivity domain
    -   Edges connecting these based on dataflow
3.  **Activity Analysis** determines:
    -   `counter` can only change in the clocked domain (assign activity code 1)
    -   `clk` might change in combinational domain (assign activity code 0)
4.  **Code Insertion**: `AstTraceInc` nodes added to set activity flags in appropriate places
5.  **Trace Functions Generated**:
    -   `trace_init_top()` registers both signals
    -   `trace_full_top()` emits initial values
    -   `trace_chg_top()` emits only changed signals, checking activity flags

This results in efficient incremental tracing that only checks `counter` when the clock edge occurs.

Sources: [src/V3Trace.cpp:1-50](), [src/V3TraceDecl.cpp:1-36]()

---

# Page: Assertions and Properties

# Assertions and Properties

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/V3Assert.cpp](src/V3Assert.cpp)
- [src/V3AssertNfa.cpp](src/V3AssertNfa.cpp)
- [src/V3AssertPre.cpp](src/V3AssertPre.cpp)
- [test_regress/t/t_assert_always_unbounded.v](test_regress/t/t_assert_always_unbounded.v)
- [test_regress/t/t_assert_consec_rep.v](test_regress/t/t_assert_consec_rep.v)
- [test_regress/t/t_assert_consec_rep_large.py](test_regress/t/t_assert_consec_rep_large.py)
- [test_regress/t/t_assert_consec_rep_large.v](test_regress/t/t_assert_consec_rep_large.v)
- [test_regress/t/t_assert_disable_iff_async.py](test_regress/t/t_assert_disable_iff_async.py)
- [test_regress/t/t_assert_disable_iff_async.v](test_regress/t/t_assert_disable_iff_async.v)
- [test_regress/t/t_assert_goto_rep.v](test_regress/t/t_assert_goto_rep.v)
- [test_regress/t/t_cover_sequence.v](test_regress/t/t_cover_sequence.v)
- [test_regress/t/t_prop_always.v](test_regress/t/t_prop_always.v)
- [test_regress/t/t_prop_always_wide.py](test_regress/t/t_prop_always_wide.py)
- [test_regress/t/t_prop_always_wide.v](test_regress/t/t_prop_always_wide.v)
- [test_regress/t/t_prop_followed_by.v](test_regress/t/t_prop_followed_by.v)
- [test_regress/t/t_prop_s_always_liveness.out](test_regress/t/t_prop_s_always_liveness.out)
- [test_regress/t/t_prop_s_always_liveness.v](test_regress/t/t_prop_s_always_liveness.v)
- [test_regress/t/t_property_if_else.py](test_regress/t/t_property_if_else.py)
- [test_regress/t/t_property_if_else.v](test_regress/t/t_property_if_else.v)
- [test_regress/t/t_property_nfa_counts.v](test_regress/t/t_property_nfa_counts.v)
- [test_regress/t/t_property_nfa_stop_error_limit_crossing.out](test_regress/t/t_property_nfa_stop_error_limit_crossing.out)
- [test_regress/t/t_property_pexpr.py](test_regress/t/t_property_pexpr.py)
- [test_regress/t/t_property_pexpr.v](test_regress/t/t_property_pexpr.v)
- [test_regress/t/t_property_pexpr_parse_unsup.out](test_regress/t/t_property_pexpr_parse_unsup.out)
- [test_regress/t/t_property_pexpr_unsup.v](test_regress/t/t_property_pexpr_unsup.v)
- [test_regress/t/t_property_sexpr_parse_unsup.out](test_regress/t/t_property_sexpr_parse_unsup.out)
- [test_regress/t/t_property_sexpr_unsup.out](test_regress/t/t_property_sexpr_unsup.out)
- [test_regress/t/t_property_sexpr_unsup.py](test_regress/t/t_property_sexpr_unsup.py)
- [test_regress/t/t_property_sexpr_unsup.v](test_regress/t/t_property_sexpr_unsup.v)
- [test_regress/t/t_property_unsup.out](test_regress/t/t_property_unsup.out)
- [test_regress/t/t_property_unsup.v](test_regress/t/t_property_unsup.v)
- [test_regress/t/t_property_until.v](test_regress/t/t_property_until.v)
- [test_regress/t/t_property_until_implication.v](test_regress/t/t_property_until_implication.v)
- [test_regress/t/t_sequence_sexpr_unsup.out](test_regress/t/t_sequence_sexpr_unsup.out)
- [test_regress/t/t_sequence_sexpr_unsup.v](test_regress/t/t_sequence_sexpr_unsup.v)

</details>



This page details Verilator's implementation of SystemVerilog Assertions (SVA) and properties. It covers the transformation passes `V3AssertPre` [src/V3AssertPre.cpp:16-20](), `V3Assert` [src/V3Assert.cpp:1-169](), and `V3AssertNfa` [src/V3AssertNfa.cpp:16-27](), which handle immediate and concurrent assertions, lower sequence and property expressions, construct Non-deterministic Finite Automata (NFAs) for complex SVA, and process cover sequences.

## Assertion Pre-processing (`V3AssertPre`)

The `V3AssertPre` pass performs initial transformations and optimizations related to assertions [src/V3AssertPre.cpp:16-20](). Its primary responsibilities include:

*   **Clock Attachment**: Attaching appropriate clocks to each assertion [src/V3AssertPre.cpp:17]().
*   **Property Reference Substitution**: Inlining property references with their corresponding property bodies, as per IEEE 1800-2023 16.12.1 [src/V3AssertPre.cpp:18]().
*   **Clocking Block Transformation**: Converting clocking blocks into imperative logic [src/V3AssertPre.cpp:19]().
*   **Default Disable Handling**: Processing `default disable iff` statements.

The `AssertPreClockingVisitor` [src/V3AssertPre.cpp:39-64]() captures the clocking block associated with each clocking item. This information is crucial for the main `AssertPreVisitor` [src/V3AssertPre.cpp:69-124]() which then uses it to transform synchronous drives and other clock-dependent constructs.

The `AssertPreVisitor` [src/V3AssertPre.cpp:69-124]() is a comprehensive visitor that performs various transformations:
*   It manages the current module (`m_modp`), clocking block (`m_clockingp`), and default clocking (`m_defaultClockingp`) [src/V3AssertPre.cpp:92-95]().
*   It handles `disable iff` conditions, propagating them to assertions [src/V3AssertPre.cpp:103-104]().
*   It generates unique names for internal variables like cycle delay counters (`m_cycleDlyNames`), repetition counters (`m_consRepNames`, `m_gotoRepNames`, `m_nonConsRepNames`), and property-local variables (`m_propVarNames`) [src/V3AssertPre.cpp:108-114]().
*   It transforms sequence and property expressions into a form suitable for later NFA construction or direct evaluation [src/V3AssertPre.cpp:70-72](). This includes handling cycle delays (`##`), repetitions (`[*]`, `[+]`, `[=]`, `[->]`), and various sequence operators like `and`, `or`, `throughout`, and `intersect` [test_regress/t/t_sequence_sexpr_unsup.v:33-47]().

Unsupported features in `V3AssertPre` include certain complex sequence expressions like `first_match` with sequence match items [test_regress/t/t_sequence_sexpr_unsup.out:5-10]() and sequence arguments of type `sequence` [test_regress/t/t_sequence_sexpr_unsup.out:1-4]().

Title: "Diagram 1: V3AssertPre Architecture and Code Entity Mapping"
```mermaid
graph TD
    AstNetlist["AstNetlist"] --> AssertPreClockingVisitor["AssertPreClockingVisitor"]
    AssertPreClockingVisitor --> AstClockingItem["AstClockingItem"]
    AstClockingItem --> AssertPreVisitor["AssertPreVisitor"]
    AssertPreVisitor --> SynchDrive["SynchDrive"]
    AssertPreVisitor --> AstPExpr["AstPExpr"]
```

Sources:
*   [src/V3AssertPre.cpp:16-20]()
*   [src/V3AssertPre.cpp:39-64]()
*   [src/V3AssertPre.cpp:69-124]()
*   [test_regress/t/t_sequence_sexpr_unsup.out:1-10]()

## Assertion Transformation (`V3Assert`)

The `V3Assert` pass [src/V3Assert.cpp:1-169]() handles the general transformation of assertions, including immediate and concurrent assertions, and prepares them for code generation. It also manages `default disable iff` propagation and sequence event lowering.

### Default Disable Handling

The `V3AssertCommon::collectDefaultDisable` function [src/V3Assert.cpp:148-151]() orchestrates the processing of `default disable iff` statements.
1.  `DefaultDisableLocalVisitor` [src/V3Assert.cpp:30-70]() identifies and stores the `AstDefaultDisable` node within its immediate `AstNodeModule` or `AstGenBlock` scope. It also checks for multiple `default disable iff` statements within the same scope, which is an error [src/V3Assert.cpp:56-59]().
2.  `DefaultDisablePropagateVisitor` [src/V3Assert.cpp:72-92]() then propagates these `default disable iff` conditions down the hierarchy to nested generate blocks.

### Sequence Event Lowering

The `V3AssertCommon::lowerSequenceEvents` function [src/V3Assert.cpp:153-156]() uses `SeqEventLowerVisitor` [src/V3Assert.cpp:96-144]() to transform sequences used as event controls (`@seq`) [src/V3Assert.cpp:94-96](). This involves:
1.  Creating a new `AstVar` of type `EVENT` to represent the synthesized event [src/V3Assert.cpp:111-114]().
2.  Replacing the original sequence reference in the `AstSenItem` with a reference to this new event variable [src/V3Assert.cpp:116-117]().
3.  Creating an `AstCover` statement that monitors the original sequence and fires the synthesized event upon a match [src/V3Assert.cpp:128-135](). This `AstCover` is marked as `isCoverSeq(true)` and `isSeqEvent(true)` [src/V3Assert.cpp:133-134]().
4.  Checking that arguments to sequences used as event controls are static [src/V3Assert.cpp:118-127]().

### Value Limit Checking

The `V3AssertCommon::checkSvaValueLimit` function [src/V3Assert.cpp:165-168]() ensures temporal values and range limits do not exceed internal hard limits, leaving safety headroom for range rings and `V3Number` word counts [src/V3Assert.cpp:165-168]().

Title: "Diagram 2: V3Assert Code Entity Space and Subsystems"
```mermaid
graph TD
    AstNetlist2["AstNetlist"] --> DefaultDisableLocalVisitor["DefaultDisableLocalVisitor"]
    DefaultDisableLocalVisitor --> DefaultDisablePropagateVisitor["DefaultDisablePropagateVisitor"]
    AstNetlist2 --> SeqEventLowerVisitor["SeqEventLowerVisitor"]
    SeqEventLowerVisitor --> AstFireEvent["AstFireEvent"]
    SeqEventLowerVisitor --> AstCover["AstCover"]
```

Sources:
*   [src/V3Assert.cpp:30-70]()
*   [src/V3Assert.cpp:72-92]()
*   [src/V3Assert.cpp:96-144]()
*   [src/V3Assert.cpp:148-151]()
*   [src/V3Assert.cpp:153-156]()
*   [src/V3Assert.cpp:158-163]()
*   [src/V3Assert.cpp:165-168]()

## NFA-based SVA Evaluation (`V3AssertNfa`)

The `V3AssertNfa` pass [src/V3AssertNfa.cpp:16-27]() is responsible for converting multi-cycle SystemVerilog Assertion (SVA) sequences and properties into Non-deterministic Finite Automata (NFAs). This allows for efficient evaluation of complex temporal expressions.

### NFA Graph Data Structures

`V3AssertNfa` utilizes graph data structures derived from `V3Graph` to represent the NFA [src/V3Graph.h:1-100]():
*   **`SvaStateVertex`**: Represents a state in the NFA [src/V3AssertNfa.cpp:72-140](). Each vertex can have properties like:
    *   `m_isMatch`: True if it's a sequence-match terminal vertex [src/V3AssertNfa.cpp:76]().
    *   `m_throughoutConds`: Conditions for `throughout` operators [src/V3AssertNfa.cpp:78]().
    *   `m_isFixedDelayRing`, `m_delayRingSize`: For `##` delays, representing ring buffers [src/V3AssertNfa.cpp:79-81]().
    *   `m_isAndCombiner`: For temporal sequence `and` combiners [src/V3AssertNfa.cpp:92]().
    *   `m_strongPending`, `m_strongAlwaysRing`: For strong `s_always` semantics [src/V3AssertNfa.cpp:99-104]().
*   **`SvaTransEdge`**: Represents a transition between NFA states [src/V3AssertNfa.cpp:143-146](). It contains `m_condp`, the transition condition [src/V3AssertNfa.cpp:146]().
*   **`SvaVertexData`**: Per-vertex algorithm data stored during lowering, including `AstVar` pointers for state registers (`stateVarp`), delay rings (`delayRingVarp`), and combinational state signals (`stateSigp`) [src/V3AssertNfa.cpp:52-69]().

### NFA Construction and Transformation Steps

The `V3AssertNfa` pass performs the following key transformations [src/V3AssertNfa.cpp:16-23]():
1.  **NFA Graph Conversion**: Multi-cycle SVA sequences and properties are converted into NFA graphs [src/V3AssertNfa.cpp:18]().
2.  **Clock Attachment**: Inherited assertion clocks are attached before sampled-value functions are moved [src/V3AssertNfa.cpp:19]().
3.  **State Register Emission**: Module-level state registers are emitted, driven by `AstAlways` blocks, to store the NFA's current state [src/V3AssertNfa.cpp:20]().
4.  **Assertion Replacement**: The original multi-cycle assertions are replaced with combinational match/reject checks based on the NFA's output [src/V3AssertNfa.cpp:21-23]().
5.  **Delay Ring Implementation**: For cycle delays (`##`), ring buffers are implemented using `delayRingVarp`, `delayRingHeadVarp`, `delayRingIdxVarp`, and `delayRingLiveCountVarp` to track active threads across cycles [src/V3AssertNfa.cpp:56-61]().
6.  **Cover Sequence Handling**: For cover sequences, `delayRingCounts` is set to true, and `stateCountSigp` and `stateCountOverflowSigp` are used to track match counts [src/V3AssertNfa.cpp:65-67]().

### Unsupported Features

`V3AssertNfa` has limitations and marks certain complex SVA constructs as unsupported, leading to errors or warnings. Examples include:
*   `until`, `s_until`, `s_until_with` in complex property expressions [test_regress/t/t_property_sexpr_unsup.out:15-30]().
*   Certain complex `cover sequence` constructs [test_regress/t/t_cover_sequence.v:60-90]().

Sources:
*   [src/V3AssertNfa.cpp:16-27]()
*   [src/V3AssertNfa.cpp:52-69]()
*   [src/V3AssertNfa.cpp:72-140]()
*   [src/V3AssertNfa.cpp:143-146]()
*   [test_regress/t/t_property_sexpr_unsup.out:15-30]()

## Cover Sequences

Cover sequences are handled by `V3AssertNfa` by configuring the NFA states to count matches. When `isCoverSeq(true)` is set on an `AstCover` node (e.g., during sequence event lowering [src/V3Assert.cpp:133]()), the NFA construction for that sequence will enable match counting [src/V3Assert.cpp:133-134](). This involves:
*   Setting `SvaVertexData::delayRingCounts` to `true` [src/V3AssertNfa.cpp:67]().
*   Using `SvaVertexData::stateCountSigp` and `SvaVertexData::stateCountOverflowSigp` to generate logic for tracking the number of times a sequence matches [src/V3AssertNfa.cpp:65-66]().

Verilator supports basic cover sequences [test_regress/t/t_cover_sequence.v:60-70](), while advanced repetitions and ranges are fully unrolled or compiled into ring buffers [test_regress/t/t_cover_sequence.v:75-90]().

Sources:
*   [src/V3Assert.cpp:133-134]()
*   [src/V3AssertNfa.cpp:65-67]()
*   [test_regress/t/t_cover_sequence.v:60-90]()

---

# Page: Functional Coverage (Covergroups)

# Functional Coverage (Covergroups)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/verilated_covergroup.cpp](include/verilated_covergroup.cpp)
- [include/verilated_covergroup.h](include/verilated_covergroup.h)
- [include/verilated_std.sv](include/verilated_std.sv)
- [src/V3Covergroup.cpp](src/V3Covergroup.cpp)
- [src/V3EmitV.cpp](src/V3EmitV.cpp)
- [test_regress/t/t_covergroup_array_bins.out](test_regress/t/t_covergroup_array_bins.out)
- [test_regress/t/t_covergroup_autobins_bad.out](test_regress/t/t_covergroup_autobins_bad.out)
- [test_regress/t/t_covergroup_autobins_bad.v](test_regress/t/t_covergroup_autobins_bad.v)
- [test_regress/t/t_covergroup_cross.out](test_regress/t/t_covergroup_cross.out)
- [test_regress/t/t_covergroup_cross.v](test_regress/t/t_covergroup_cross.v)
- [test_regress/t/t_covergroup_unsup.out](test_regress/t/t_covergroup_unsup.out)
- [test_regress/t/t_covergroup_unsup.v](test_regress/t/t_covergroup_unsup.v)
- [test_regress/t/t_covergroup_unsup_ign2.out](test_regress/t/t_covergroup_unsup_ign2.out)
- [test_regress/t/t_debug_emitv.out](test_regress/t/t_debug_emitv.out)
- [test_regress/t/t_debug_emitv.v](test_regress/t/t_debug_emitv.v)
- [test_regress/t/t_vlcov_covergroup.annotate.out](test_regress/t/t_vlcov_covergroup.annotate.out)
- [test_regress/t/t_vlcov_covergroup.py](test_regress/t/t_vlcov_covergroup.py)

</details>



This page details Verilator's implementation of SystemVerilog functional coverage, specifically covergroups, coverpoints, bins, and crosses. It covers the compile-time transformations performed by `V3Covergroup` and the runtime support provided by `VlCoverpoint` and `VlCoverCross` classes in `verilated_covergroup.*`, as well as the `std` package in `verilated_std.sv`.

Sources:
* [src/V3Covergroup.cpp:1-24]()
* [include/verilated_covergroup.h:13-28]()
* [include/verilated_std.sv:14-24]()

## Compile-Time Transformation (`V3Covergroup`)

The `V3Covergroup` pass is responsible for transforming SystemVerilog covergroup constructs into C++ code that can be compiled and executed. This involves validation, instrumentation, and bin translation into runtime structures.

Sources:
* [src/V3Covergroup.cpp:16-24]()

### Covergroup Assignment Validation

The `CovergroupAssignValidVisitor` ensures that embedded covergroup variables are only assigned within the enclosing class's `new` method, as per IEEE 1800-2023 19.4. It traverses the AST to identify implicit covergroup instances and their constructors. Any assignment to such an instance outside its constructor is flagged as an error. This visitor also identifies `type_option` variables that might set `type_option.merge_instances`.

Sources:
* [src/V3Covergroup.cpp:49-127]()

### Covergroup Expression Validation

The `CovergroupExprValidVisitor` validates expressions used within coverpoints and crosses, including checking valid references within `sample` expressions and coverage expressions.

Sources:
* [src/V3Covergroup.cpp:132-165]()

### Unsupported Features

Verilator issues warnings or errors for several unsupported covergroup features during parsing and transformation, such as `@@` coverage events, `function` declarations within a coverage cross body, function calls in coverage select expressions, `default sequence` in cover bins, `wildcard` transition lists, various covergroup value ranges, transition operators like `[*]` and `[->]`, non-auto `bins` arrays, `with` clauses in coverage select expressions, and covergroup inheritance (`extends`).

Sources:
* [test_regress/t/t_covergroup_unsup.out:1-73]()
* [test_regress/t/t_covergroup_unsup.v:64-193]()

### Transformation Flow

The `V3Covergroup` pass iterates through the AST looking for `AstClass` nodes that represent covergroups (`isCovergroup()`). For each covergroup, it processes its coverpoints (`AstCoverpoint`) and crosses (`AstCoverCross`).

```mermaid
graph TD
    A["AstNetlist"] --> B["AstClass (isCovergroup)"]
    B --> C["AstCoverpoint"]
    B --> D["AstCoverCross"]
    C --> C1["VlCoverpoint Member Generation"]
    C --> C2["Constructor init() Calls"]
    C --> C3["sample() Method Bin Bumps"]
    D --> D1["VlCoverCross Member Generation"]
    D --> D2["Cross Constructor Wiring"]
    D --> D3["Cross Hit Evaluation Logic"]
    C1 & C2 & C3 & D1 & D2 & D3 --> E["Emit C++ Code"]
```
*Diagram 1: Bridging AST nodes (`AstNetlist`, `AstClass`, `AstCoverpoint`, `AstCoverCross`) to emitted C++ coverage instrumentation structures.*

Sources:
* [src/V3Covergroup.cpp:16-22]()

## Runtime System (`verilated_covergroup.*`)

The runtime support for functional coverage is provided by classes defined in `verilated_covergroup.h` and `verilated_covergroup.cpp`. These classes manage bin counts, compute coverage, and interface with the coverage database when `--coverage` is enabled.

Sources:
* [include/verilated_covergroup.h:13-28]()
* [include/verilated_covergroup.cpp:13-44]()

### `VlCoverpoint`

The `VlCoverpoint` class is the per-instance runtime object for a single coverpoint. It manages bin storage, naming via `VlCovNamer`, on-demand coverage computation, configuration via `init()` and `add*Namer()` methods, and database registration via `registerBins()`.

Sources:
* [include/verilated_covergroup.h:105-161]()
* [include/verilated_covergroup.cpp:32-44]()

#### `VlCoverpoint::ValueData`

The `ValueData` struct within `VlCoverpoint` handles complex logic for coverpoint values, ranges, and exclusions. Key nested components include `Value` for inline/heap storage of wide values, `Range` for bounds and masks, `Values` for interval sets and transitions, `Sized` for sized bin arrays, and `With` for `with` filters.

Sources:
* [include/verilated_covergroup.cpp:45-146]()

#### `VlCoverpoint` Runtime Execution Flow

```mermaid
graph TD
    A["GeneratedCovergroupConstructor"] --> B["VlCoverpoint::init()"]
    B --> C["VlCoverpoint::addNamer()"]
    C --> D["VlCoverpoint Instance Configured"]
    
    E["GeneratedCovergroupSampleMethod"] --> F["VlCoverpoint::sample()"]
    F --> G["EvaluateCoverpointExpression"]
    G --> H["DetermineBinIndex"]
    H --> I["VlCoverpoint::incrementNormalBin()"]
    I --> J["UpdateBinCount (m_counts)"]
    
    K["VerilatedCovContext"] --> L["VlCoverpoint::registerBins()"]
    L --> M["PublishBinCountersToDatabase"]
    
    N["UserQuery get_inst_coverage()"] --> O["VlCoverpoint::coverage()"]
    O --> P["Scan m_counts and m_atLeast"]
    P --> Q["ReturnCoveragePercentage"]
```
*Diagram 2: Bridging runtime methods (`VlCoverpoint::init`, `VlCoverpoint::sample`, `VlCoverpoint::incrementNormalBin`, `VlCoverpoint::coverage`) to internal state manipulation (`m_counts`, `m_atLeast`).*

Sources:
* [include/verilated_covergroup.h:113-161]()
* [include/verilated_covergroup.cpp:32-44]()

### `VlCoverCross`

The `VlCoverCross` class handles the runtime aspects of coverage crosses by combining hits from multiple coverpoints to track cross-product bin coverage.

Sources:
* [include/verilated_covergroup.h:116]()

### `VlCovNamer`

The `VlCovNamer` class specifies how bin names are built on-demand. It stores bin kinds (`VlCovBinKind`), count, base index, naming style (`VlCovBinNaming`), base name, and source file/line location.

Sources:
* [include/verilated_covergroup.h:69-102]()

## Standard Package (`verilated_std.sv`)

The `std` package in `verilated_std.sv` provides standard SystemVerilog classes and built-ins like `mailbox`, `process`, `semaphore`, and `std::randomize`. The `process` class interacts with the C++ runtime through `chandle m_process` (transformed into `VlProcessRef`), supporting methods like `status()`, `suspend()`, `resume()`, and `kill()` which terminates processes and all descendants.

Sources:
* [include/verilated_std.sv:1-246]()

---

# Page: Code Generation

# Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/V3ConstPool.cpp](src/V3ConstPool.cpp)
- [src/V3ConstPool.h](src/V3ConstPool.h)
- [src/V3EmitCBase.cpp](src/V3EmitCBase.cpp)
- [src/V3EmitCBase.h](src/V3EmitCBase.h)
- [src/V3EmitCConstInit.h](src/V3EmitCConstInit.h)
- [src/V3EmitCConstPool.cpp](src/V3EmitCConstPool.cpp)
- [src/V3EmitCHeaders.cpp](src/V3EmitCHeaders.cpp)
- [src/V3EmitCImp.cpp](src/V3EmitCImp.cpp)
- [src/V3EmitCModel.cpp](src/V3EmitCModel.cpp)
- [src/V3EmitMkJson.cpp](src/V3EmitMkJson.cpp)
- [src/V3Hasher.cpp](src/V3Hasher.cpp)
- [src/V3HierBlock.cpp](src/V3HierBlock.cpp)
- [src/V3HierBlock.h](src/V3HierBlock.h)
- [src/V3Os.cpp](src/V3Os.cpp)
- [src/V3Os.h](src/V3Os.h)
- [test_regress/t/t_const_pool.py](test_regress/t/t_const_pool.py)
- [test_regress/t/t_const_pool.v](test_regress/t/t_const_pool.v)
- [test_regress/t/t_dfg_constpool_unused.py](test_regress/t/t_dfg_constpool_unused.py)
- [test_regress/t/t_hier_block_libdir_pkg.py](test_regress/t/t_hier_block_libdir_pkg.py)
- [test_regress/t/t_hier_block_libdir_pkg.v](test_regress/t/t_hier_block_libdir_pkg.v)
- [test_regress/t/t_hier_block_libdir_pkg/blk.v](test_regress/t/t_hier_block_libdir_pkg/blk.v)
- [test_regress/t/t_hier_block_libdir_pkg/blk_param.v](test_regress/t/t_hier_block_libdir_pkg/blk_param.v)
- [test_regress/t/t_hier_block_libdir_pkg/hier.vlt](test_regress/t/t_hier_block_libdir_pkg/hier.vlt)
- [test_regress/t/t_hier_block_libdir_pkg/pkg.vh](test_regress/t/t_hier_block_libdir_pkg/pkg.vh)
- [test_regress/t/t_hier_block_libdir_pkg_cmake.py](test_regress/t/t_hier_block_libdir_pkg_cmake.py)

</details>



## Purpose and Scope

This page provides a high-level overview of the code generation subsystem in Verilator, which takes the optimized and scheduled Abstract Syntax Tree (AST) and emits target C++ source files, build system integration files, and auxiliary manifests. Code generation is the final compiler stage before compilation and simulation execution.

For detailed technical specifications, see the child pages:
- [C++ Code Generation](#6.1)
- [Build File Generation](#6.2)
- [Hierarchical Verilator](#6.3)
- [Verilog and JSON Emission](#6.4)

For information on the preceding transformation passes, see [Optimization and Transformation](#4). For details on the runtime support library, see [Runtime System](#7).

Sources: `[src/V3EmitCImp.cpp:1-51]`, `[src/V3EmitCModel.cpp:1-66]`

---

## Overview

Once the AST has undergone width inference, gate-level optimization, dataflow graph transformations, and execution scheduling, Verilator invokes its emitters to produce the output files. The code generation process translates nodes into C++ classes, functions, variable declarations, and constant pools (`[src/V3EmitCConstPool.cpp:117-120]()`). Additionally, it constructs build manifests and build scripts (`[src/V3EmitMkJson.cpp:36-41]()`) to facilitate compiling the resulting simulation model.

```mermaid
graph TB
    subgraph "Input AST"
        AST["Optimized & Scheduled AST"]
    end
    
    subgraph "Code Generation Subsystem"
        EMITC["C++ Emitters<br/>V3EmitC Suite"]
        EMITMK["Build File Emitters<br/>V3EmitMk / V3EmitCMake"]
        EMITJSON["Manifest Emitter<br/>V3EmitMkJson"]
        HIER["Hierarchical Block Emitter<br/>V3HierBlock"]
        EMITV["Verilog/JSON Emitter<br/>V3EmitV"]
    end
    
    subgraph "Output Artifacts"
        CPP["C++ Source & Header Files<br/>.h, .cpp"]
        BUILD["Makefiles & CMakeLists.txt<br/>.mk, CMakeLists.txt"]
        MANIFEST["JSON Build Manifest<br/>.json"]
    end
    
    AST --> EMITC
    AST --> EMITMK
    AST --> EMITJSON
    AST --> HIER
    AST --> EMITV
    
    EMITC --> CPP
    EMITMK --> BUILD
    EMITJSON --> MANIFEST
    HIER --> CPP
    EMITV --> CPP
```

Sources: `[src/V3EmitCConstPool.cpp:117-120]`, `[src/V3EmitMkJson.cpp:36-41]`

---

## 6.1. C++ Code Generation

The C++ code generation suite (`V3EmitC`) is responsible for converting the AST into structured C++ files that implement the Verilog model. This includes generating the primary model entry class (`EmitCModel` in `[src/V3EmitCModel.cpp:29-37]()`), class declarations (`EmitCHeader` in `[src/V3EmitCHeaders.cpp:36-42]()`), implementation files (`EmitCImp` in `[src/V3EmitCImp.cpp:35-46]()`), function bodies (`EmitCFunc`), symbol tables (`EmitCSyms`), and constant pools (`EmitCConstPool` in `[src/V3EmitCConstPool.cpp:33-42]()`).

Files are partitioned and split based on size thresholds and helper strategies to maintain build parallelism and optimize compiler cache behavior. For comprehensive coverage of the emitter classes, PCH management, constructor/destructor splitting, and constant pool initialization, see [C++ Code Generation](#6.1).

Sources: `[src/V3EmitCImp.cpp:35-46]`, `[src/V3EmitCModel.cpp:29-37]`, `[src/V3EmitCHeaders.cpp:36-42]`, `[src/V3EmitCConstPool.cpp:33-42]`

---

## 6.2. Build File Generation

To compile the generated C++ sources into a working simulation executable or library, Verilator generates build descriptions. These include GNU Makefiles (`V3EmitMk`), CMake build descriptions (`V3EmitCMake`), and JSON manifest files (`V3EmitMkJson` in `[src/V3EmitMkJson.cpp:36-41]()`).

The build generator computes dependency graphs across generated C++ compilation units (`support_fast`, `classes_slow`, etc.) and links against the Verilator runtime library (`[src/V3EmitMkJson.cpp:50-70]()`). For details on build targets, compiler flag forwarding, and dependency tracking, see [Build File Generation](#6.2).

Sources: `[src/V3EmitMkJson.cpp:36-70]`

---

## 6.3. Hierarchical Verilator

For massive designs, compiling the entire AST as a single monolithic C++ model creates memory bottlenecks and long compilation times. The hierarchical Verilation subsystem (`V3HierBlock` in `[src/V3HierBlock.cpp:21-36]()`) identifies designated submodules (`/*verilator hier_block*/`), generates isolated parameter files (`[src/V3HierBlock.cpp:111-114]()`), and compiles blocks separately into static libraries.

The top-level model then links against these precompiled hierarchical libraries (`[src/V3HierBlock.cpp:26-30]()`). For detailed information on separate compilation workflows, wrapper generation, and secure library encapsulation (`V3ProtectLib`), see [Hierarchical Verilator](#6.3).

Sources: `[src/V3HierBlock.cpp:21-36]`, `[src/V3HierBlock.cpp:111-114]`

---

## 6.4. Verilog and JSON Emission

In addition to C++ emission, Verilator includes alternative emitters such as `V3EmitV` for re-emitting Verilog code (useful for debugging transformations) and structural JSON AST dumpers (`--json-only`) consumed by downstream analysis tools and python scripts under `examples/json_py` (`[src/V3EmitMkJson.cpp:40-41]()`).

For information on AST re-serialization and machine-readable output formats, see [Verilog and JSON Emission](#6.4).

Sources: `[src/V3EmitMkJson.cpp:40-41]`

---

# Page: C++ Code Generation

# C++ Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/V3CUse.cpp](src/V3CUse.cpp)
- [src/V3Common.cpp](src/V3Common.cpp)
- [src/V3ConstPool.cpp](src/V3ConstPool.cpp)
- [src/V3ConstPool.h](src/V3ConstPool.h)
- [src/V3EmitCBase.cpp](src/V3EmitCBase.cpp)
- [src/V3EmitCBase.h](src/V3EmitCBase.h)
- [src/V3EmitCConstInit.h](src/V3EmitCConstInit.h)
- [src/V3EmitCConstPool.cpp](src/V3EmitCConstPool.cpp)
- [src/V3EmitCHeaders.cpp](src/V3EmitCHeaders.cpp)
- [src/V3EmitCImp.cpp](src/V3EmitCImp.cpp)
- [src/V3EmitCMain.cpp](src/V3EmitCMain.cpp)
- [src/V3EmitCModel.cpp](src/V3EmitCModel.cpp)
- [src/V3Hasher.cpp](src/V3Hasher.cpp)
- [test_regress/t/t_class_format.out](test_regress/t/t_class_format.out)
- [test_regress/t/t_class_format.v](test_regress/t/t_class_format.v)
- [test_regress/t/t_const_pool.py](test_regress/t/t_const_pool.py)
- [test_regress/t/t_const_pool.v](test_regress/t/t_const_pool.v)
- [test_regress/t/t_dfg_constpool_unused.py](test_regress/t/t_dfg_constpool_unused.py)
- [test_regress/t/t_flag_csplit.py](test_regress/t/t_flag_csplit.py)
- [test_regress/t/t_flag_csplit.v](test_regress/t/t_flag_csplit.v)
- [test_regress/t/t_flag_csplit_groups.py](test_regress/t/t_flag_csplit_groups.py)
- [test_regress/t/t_flag_runtime_timeout_bad.out](test_regress/t/t_flag_runtime_timeout_bad.out)
- [test_regress/t/t_flag_runtime_timeout_bad.py](test_regress/t/t_flag_runtime_timeout_bad.py)
- [test_regress/t/t_flag_runtime_timeout_bad.v](test_regress/t/t_flag_runtime_timeout_bad.v)
- [test_regress/t/t_timing_split.py](test_regress/t/t_timing_split.py)
- [test_regress/t/t_variable_order_mtask.py](test_regress/t/t_variable_order_mtask.py)

</details>



## Purpose and Scope

The C++ Code Generation phase transforms the optimized Abstract Syntax Tree (AST) into clean, performant C++ source code that implements a cycle-accurate or time-scheduled simulation model. The `V3EmitC` suite handles this phase, managing everything from top-level model entry points and header declarations to implementation files, constant pools, dependency management (`CUse`), and standalone execution runners (`--main`).

This section details the primary emitter classes and components:
- `EmitCModel` and `EmitCHeaders`: Model entry points and class-level headers.
- `EmitCImp`: Design implementation internals and auxiliary source files.
- `EmitCFunc`: Conversion of `AstCFunc` nodes into C++ methods and functions.
- `EmitCConstInit` and `EmitCConstPool`: Constant expression emission and constant pool offloading.
- `V3CUse`: Forward declaration and include analysis.
- `EmitCMain`: Standalone `main()` loop generator (`__main.cpp`).
- File splitting strategies (`--output-split`, `--output-split-cfuncs`, `--output-groups`).

Sources: [src/V3EmitCModel.cpp:1-50](), [src/V3EmitCImp.cpp:1-45](), [src/V3EmitCHeaders.cpp:1-40]()

---

## Emission Architecture & Emitter Suite

The emission process relies on a hierarchical emitter structure built on top of visitor pattern bases. `EmitCBaseVisitorConst` provides core file output management, complexity tracking, and formatting tools.

### Emitter Class Hierarchy

Title: "EmitC Emitter Class Hierarchy and Visitor Flow"
```mermaid
graph TB
    VNVisitorConst["VNVisitorConst"]
    EmitCBaseVisitorConst["EmitCBaseVisitorConst<br/>openOutputFile()<br/>splitSizeInc()<br/>emitVarDecl()"]
    EmitCFunc["EmitCFunc<br/>emitCFuncHeader()<br/>iterateConst()"]
    EmitCConstInit["EmitCConstInit<br/>emitValue()<br/>emitConsArray()<br/>emitKeyedConsItems()"]
    
    EmitCModel["EmitCModel<br/>emitHeader()<br/>emitConstructor()<br/>emitStandardMethods()"]
    EmitCImp["EmitCImp<br/>createCtorDtorStmts()<br/>emitParamDefns()"]
    EmitCHeader["EmitCHeader<br/>emitCellDecls()<br/>emitDesignVarDecls()"]
    EmitCConstPool["EmitCConstPool<br/>emitVars()"]
    EmitCMain["EmitCMain<br/>emitInt()"]
    
    VNVisitorConst --> EmitCBaseVisitorConst
    EmitCBaseVisitorConst --> EmitCFunc
    EmitCFunc --> EmitCConstInit
    
    EmitCConstInit --> EmitCModel
    EmitCConstInit --> EmitCImp
    EmitCConstInit --> EmitCHeader
    EmitCConstInit --> EmitCConstPool
    EmitCBaseVisitorConst --> EmitCMain
```
Sources: [src/V3EmitCBase.h:86-165](), [src/V3EmitCConstInit.h:29-39](), [src/V3EmitCConstPool.cpp:33-40]()

`EmitCBaseVisitorConst::TextStmts` captures rendered text statements alongside their complexity costs. This helps the system split large functions or initializers into sub-functions when complexity thresholds are exceeded [src/V3EmitCBase.h:90-112]().

---

## Model and Header Generation (`EmitCModel`, `EmitCHeaders`)

### `EmitCModel`
`EmitCModel` generates the primary user-facing class (e.g., `Vtop`), which inherits from `VerilatedModel` and embeds a `VerilatedEvalLoop` [src/V3EmitCModel.cpp:29-118](). It sets up:
- Primary I/O references (`VL_IN`, `VL_OUT`, `VL_INOUT`) mapping directly into the symbol table's top-level instance [src/V3EmitCModel.cpp:129-138]().
- Accessor methods when requested via `--accessors` [src/V3EmitCModel.cpp:139-149]().
- Model lifecycle methods (`eval()`, `eval_step()`, `eval_end_step()`, `final()`, `eventsPending()`).

### `EmitCHeader`
`EmitCHeader` generates module-specific header files (`.h`), mapping AST nodes into class definitions, variable members, and sub-module cell pointers [src/V3EmitCHeaders.cpp:36-75]().

**Variable Organization Layout:**
`V3VariableOrder` categorizes module variables into distinct memory groups to optimize cache behavior and compiler processing:
1. **Top Level Ports**: Grouped inside an anonymous `union` and `struct` (`__VprimaryPorts`) to prevent C++ compiler-generated default constructor/destructor overhead [src/V3EmitCHeaders.cpp:110-117]().
2. **Trivially Constructible State**: Variables requiring zero complex runtime construction logic. When `--comp-limit-members` is configured, these are nested inside multi-level anonymous structs (`anonL1s`, `anonL2s`, `anonL3s`) to bypass compiler member-count restrictions on massive designs [src/V3EmitCHeaders.cpp:120-163]().
3. **Not Trivially Constructible State**: Complex objects (such as `VlWide`, dynamic types, or sub-components) requiring explicit instantiation and destruction [src/V3EmitCHeaders.cpp:166-168]().

Title: "Design Variable Layout and Anonymous Struct Nesting"
```mermaid
graph TB
    subgraph "AstNodeModule Members"
        VAR_LIST["V3VariableOrder sorted AstVar list"]
    end
    
    subgraph "Generated Header Layout"
        PORTS["union { struct { TopLevel Ports... } __VprimaryPorts; }"]
        TRIV["Trivially Constructible State<br/>(Nested Anonymous Structs if --comp-limit-members)"]
        NONTRIV["Not Trivially Constructible State<br/>(Explicit C++ Constructors/Destructors)"]
    end
    
    VAR_LIST --> PORTS
    VAR_LIST --> TRIV
    VAR_LIST --> NONTRIV
```
Sources: [src/V3EmitCHeaders.cpp:76-168]()

---

## Implementation and Function Emission (`EmitCImp`, `EmitCFunc`)

### `EmitCImp`
`EmitCImp` generates implementation source files (`.cpp`) for modules, handling static variable definitions, parameter definitions, and complex constructor/destructor setup. 
- Member variable construction and destruction statements are managed by `createCtorDtorStmts()`, which invokes `addVarCtorDtorStmts()` to emit `VL_INPLACE_CONSTRUCT()` and `VL_INPLACE_DESTRUCT()` macros [src/V3EmitCImp.cpp:81-125]().
- Large constructor and destructor blocks are automatically split into sub-functions using `emitSplitCtorDtor()` to keep generated function sizes manageable for downstream C++ compilers [src/V3EmitCImp.cpp:126-151]().

### `EmitCFunc`
`EmitCFunc` translates `AstCFunc` nodes into C++ methods or loose functions [src/V3EmitCFunc.h:1-50](). It handles signature generation (`emitCFuncHeader()`), parameter passing conventions (`void* vlVoidSelf`, `VlProcessRef vlProcess`), and maps AST expression nodes (e.g., `AstVarRef`, `AstConst`, `AstSel`, `AstAssignDly`) directly to runtime macros and C++ operators.

Sources: [src/V3EmitCImp.cpp:1-152](), [src/V3EmitCBase.cpp:77-161]()

---

## Constant Pool and Initialization (`EmitCConstInit`, `EmitCConstPool`)

Constants, constant arrays, associative arrays, queues, and structured constants are emitted via `EmitCConstInit` and `EmitCConstPool`.

- **`EmitCConstInit`**: A mix-in visitor base that provides routines to emit `NodeCons` expressions (e.g., `AstConsArray`, `AstConsAssoc`, `AstConsDynArray`, `AstConsStruct`) [src/V3EmitCConstInit.h:29-158](). It formats multi-element array literals using a calculated table modulus (`tabModulus()`) to wrap lines cleanly [src/V3EmitCConstInit.h:31-99]().
- **`EmitCConstPool`**: Traverses the constant pool package (`v3Global.rootp()->constPoolPkgp()`), sorts constant variables alphabetically, and emits them into dedicated constant pool source files (`__ConstPool.cpp`) [src/V3EmitCConstPool.cpp:33-94]().
- **`VL_CONSTINIT_CXX20`**: Literal types within constant pool definitions and parameter definitions are marked with `VL_CONSTINIT_CXX20` to leverage C++20 `constinit` semantics, ensuring zero runtime static initialization order fiasco overhead [src/V3EmitCImp.cpp:72](), [src/V3EmitCConstPool.cpp:75]().

Sources: [src/V3EmitCConstInit.h:29-172](), [src/V3EmitCConstPool.cpp:33-120]()

---

## Dependency and Usage Tracking (`V3CUse`)

The `V3CUse` subsystem (`CUseVisitor`) runs prior to code generation to inspect modules, cells, data types, and function signatures [src/V3CUse.cpp:36-44](). 
- It tracks required forward declarations (`VUseType::INT_FWD_CLASS`) and type dependencies (`VUseType::INT_INCLUDE`) for SystemVerilog classes, interfaces, and structures [src/V3CUse.cpp:46-93]().
- It injects `AstCUse` nodes directly into the corresponding module AST (`m_modp->addStmtsp(newp)`) to guarantee that generated C++ headers contain the necessary forward declarations before use [src/V3CUse.cpp:97-106]().

Sources: [src/V3CUse.cpp:36-125]()

---

## Standalone Main Generation (`EmitCMain`)

When users invoke Verilator with `--main`, `EmitCMain` generates a complete standalone simulation driver (`__main.cpp`) [src/V3EmitCMain.cpp:30-52](). 

The generated `main()` function provides a complete reference implementation:
1. Instantiates and configures `VerilatedContext` (command line arguments, threading, trace configuration) [src/V3EmitCMain.cpp:86-93]().
2. Sets up runtime timeout handlers if `--debug-runtime-timeout` is specified [src/V3EmitCMain.cpp:95-99]().
3. Constructs the top-level Verilated model (`topp`) [src/V3EmitCMain.cpp:101-103]().
4. Hooks VPI startup routines (`vlog_startup_routines`) and invokes `VerilatedVpi` simulation callbacks if VPI is enabled [src/V3EmitCMain.cpp:106-116]().
5. Executes the simulation evaluation loop (`topp->eval()`), manages time advancement, handles event scheduling checks (`eventsPending()`), and triggers `topp->final()` upon completion [src/V3EmitCMain.cpp:118-158]().
6. Dumps coverage data if `--coverage` was requested [src/V3EmitCMain.cpp:160-162]().

Sources: [src/V3EmitCMain.cpp:30-186]()

---

## File Splitting Strategies and Organization

Verilator supports granular file splitting to scale with massive ASIC and SoC designs, allowing parallel compilation via GNU Make or CMake.

### Key Splitting Options
- `--output-split N`: Limits the maximum statement complexity per generated `.cpp` file (default: 20000) [docs/guide/exe_verilator.rst]().
- `--output-split-cfuncs N`: Splits large `AstCFunc` functions into sub-functions once statement costs exceed `N`.
- `--output-groups N`: Groups split output files into numbered batches to optimize build target distribution.

### File Categories
Generated source files are partitioned into categories:
- **Fast Files (`.cpp`)**: Contains the primary combinational and sequential evaluation logic (`_eval()`, `_eval_settle()`).
- **Slow Files (`__Slow.cpp`)**: Contains infrequent lifecycle functions such as `_eval_initial()`, `_eval_final()`, `__Vconfigure()`, and constructor/destructor routines.
- **Constant Pool Files (`__ConstPool.cpp`)**: Contains pre-evaluated constant expressions and large static data structures.
- **Symbol Table Files (`__Syms.cpp`)**: Manages model linkage, scopes, and context wiring.

Title: "File Splitting and Build Target Distribution Workflow"
```mermaid
graph TB
    subgraph "AST Input"
        AST_ROOT["Optimized Design AST"]
    end
    
    subgraph "EmitC Suite Processing"
        EMIT_IMP["EmitCImp / EmitCConstPool"]
        SPLIT_CHECK["splitNeeded() >= --output-split"]
    end
    
    subgraph "Generated Output Files"
        FAST["Vprefix.cpp<br/>Vprefix__1.cpp<br/>Vprefix__2.cpp"]
        SLOW["Vprefix__Slow.cpp<br/>Vprefix__Slow__1.cpp"]
        CONSTPOOL["Vprefix__ConstPool__1.cpp"]
        SYMS["Vprefix__Syms.cpp"]
    end
    
    subgraph "Build Integration"
        MAKEFILE["Vprefix.mk<br/>(Parallel compilation targets)"]
    end
    
    AST_ROOT --> EMIT_IMP
    EMIT_IMP --> SPLIT_CHECK
    SPLIT_CHECK --> FAST
    SPLIT_CHECK --> SLOW
    SPLIT_CHECK --> CONSTPOOL
    EMIT_IMP --> SYMS
    
    FAST --> MAKEFILE
    SLOW --> MAKEFILE
    CONSTPOOL --> MAKEFILE
    SYMS --> MAKEFILE
```
Sources: [src/V3EmitCImp.cpp:40-65](), [src/V3EmitCConstPool.cpp:57-65](), [test_regress/t/t_flag_csplit_groups.py:80-134]()

---

# Page: Build File Generation

# Build File Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [Makefile.in](Makefile.in)
- [bin/verilator](bin/verilator)
- [configure.ac](configure.ac)
- [docs/guide/exe_verilator.rst](docs/guide/exe_verilator.rst)
- [docs/guide/install-cmake.rst](docs/guide/install-cmake.rst)
- [docs/guide/warnings.rst](docs/guide/warnings.rst)
- [include/verilated.mk.in](include/verilated.mk.in)
- [nodist/fuzzer/actual_fail](nodist/fuzzer/actual_fail)
- [nodist/fuzzer/generate_dictionary](nodist/fuzzer/generate_dictionary)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/Makefile.in](src/Makefile.in)
- [src/Makefile_obj.in](src/Makefile_obj.in)
- [src/V3EmitMk.cpp](src/V3EmitMk.cpp)
- [src/V3EmitMkJson.cpp](src/V3EmitMkJson.cpp)
- [src/V3Error.cpp](src/V3Error.cpp)
- [src/V3Error.h](src/V3Error.h)
- [src/V3FileLine.cpp](src/V3FileLine.cpp)
- [src/V3FileLine.h](src/V3FileLine.h)
- [src/V3Global.cpp](src/V3Global.cpp)
- [src/V3Global.h](src/V3Global.h)
- [src/V3HierBlock.cpp](src/V3HierBlock.cpp)
- [src/V3HierBlock.h](src/V3HierBlock.h)
- [src/V3Options.cpp](src/V3Options.cpp)
- [src/V3Options.h](src/V3Options.h)
- [src/V3Os.cpp](src/V3Os.cpp)
- [src/V3Os.h](src/V3Os.h)
- [src/Verilator.cpp](src/Verilator.cpp)
- [src/config_package.h.in](src/config_package.h.in)
- [src/config_rev](src/config_rev)
- [test_regress/Makefile_obj](test_regress/Makefile_obj)
- [test_regress/t/t_concat_string.py](test_regress/t/t_concat_string.py)
- [test_regress/t/t_const_number_unsized_parse.py](test_regress/t/t_const_number_unsized_parse.py)
- [test_regress/t/t_flag_make_cmake_pch.py](test_regress/t/t_flag_make_cmake_pch.py)
- [test_regress/t/t_hier_block_libdir_pkg.py](test_regress/t/t_hier_block_libdir_pkg.py)
- [test_regress/t/t_hier_block_libdir_pkg.v](test_regress/t/t_hier_block_libdir_pkg.v)
- [test_regress/t/t_hier_block_libdir_pkg/blk.v](test_regress/t/t_hier_block_libdir_pkg/blk.v)
- [test_regress/t/t_hier_block_libdir_pkg/blk_param.v](test_regress/t/t_hier_block_libdir_pkg/blk_param.v)
- [test_regress/t/t_hier_block_libdir_pkg/hier.vlt](test_regress/t/t_hier_block_libdir_pkg/hier.vlt)
- [test_regress/t/t_hier_block_libdir_pkg/pkg.vh](test_regress/t/t_hier_block_libdir_pkg/pkg.vh)
- [test_regress/t/t_hier_block_libdir_pkg_cmake.py](test_regress/t/t_hier_block_libdir_pkg_cmake.py)

</details>



## Purpose and Scope

This document describes how Verilator generates build files (Makefiles and CMake configurations) for compiling generated C++ code into simulation executables. After transforming Verilog/SystemVerilog into C++, Verilator creates build scripts that compile this generated code along with the Verilator runtime library.

For information about the C++ code generation itself, see [C++ Code Generation](#6.1). For hierarchical block library creation, see [Hierarchical Verilator](#6.3).

Sources: [src/Verilator.cpp:1-100](), [configure.ac:20]()

## Overview

Verilator supports two primary build system integrations:

1. **GNU Make** — Traditional makefile generation through the `V3EmitMk` class [src/V3EmitMk.cpp]()
2. **CMake** — Modern CMake integration via the `verilator-config.cmake` package [verilator-config.cmake.in]()

The build file generation occurs after C++ emission and includes:
- Compilation rules for generated files
- Linking with the Verilator runtime (`verilated.cpp/h`, `verilated_threads.cpp`, etc.)
- Dependency tracking between headers and sources
- Optimization flag propagation
- Integration of user-provided C++ files and libraries

Sources: [src/Verilator.cpp:1-150](), [configure.ac:20]()

## Build File Generation Pipeline

```mermaid
graph TB
    subgraph "VerilatorProcessing"
        VFILES["VerilogSourceFiles"]
        PIPELINE["TransformationPipeline"]
        EMITC["V3EmitC"]
    end
    
    subgraph "BuildGeneration"
        EMITMK["V3EmitMk"]
        EMITMKJSON["V3EmitMkJson"]
        TEMPLATE["verilated.mk.in"]
        CMAKE_CONFIG["verilator-config.cmake.in"]
    end
    
    subgraph "GeneratedOutputs"
        CPPFILES["Vtop.cpp"]
        MAKEFILE["Vtop.mk"]
        JSONBUILD["Vtop.json"]
        CMAKE_LISTS["CMakeLists.txt"]
        OBJDIR["obj_dir"]
    end
    
    subgraph "BuildExecution"
        MAKE["make"]
        CMAKE_BUILD["cmake_build"]
        COMPILER["CXXCompiler"]
        OBJECTS["ObjectFiles"]
        FINAL["ExecutableOrLibrary"]
    end
    
    VFILES --> PIPELINE
    PIPELINE --> EMITC
    EMITC --> CPPFILES
    EMITC --> EMITMK
    EMITC --> EMITMKJSON
    TEMPLATE --> EMITMK
    
    EMITMK --> MAKEFILE
    EMITMKJSON --> JSONBUILD
    CPPFILES --> OBJDIR
    MAKEFILE --> OBJDIR
    
    MAKEFILE --> MAKE
    CMAKE_CONFIG --> CMAKE_LISTS
    CMAKE_LISTS --> CMAKE_BUILD
    
    MAKE --> COMPILER
    CMAKE_BUILD --> COMPILER
    CPPFILES --> COMPILER
    OBJECTS --> FINAL
```
*Figure 1: Pipeline bridging Verilator AST processing to build generation classes like `V3EmitMk` and `V3EmitMkJson`.*

Sources: [src/Verilator.cpp:1-500](), [src/V3EmitMk.cpp](), [src/V3EmitMkJson.cpp](), [verilator-config.cmake.in]()

## Makefile Generation via V3EmitMk

### V3EmitMk Class Responsibilities

The `V3EmitMk` visitor generates GNU Makefiles during the final stages of Verilator compilation. It is implemented in `src/V3EmitMk.cpp` [src/V3EmitMk.cpp](). Key responsibilities include:

- Generating a list of source files organized by compilation priority and hot/cold code paths
- Specifying inter-file dependencies using compiler-generated dependency rules
- Propagating compiler and linker flags from the command line (`-CFLAGS`, `-LDFLAGS`)
- Creating targets for executable or static library output
- Handling user-provided source files and extra library dependencies

Sources: [src/V3EmitMk.cpp]()

### Generated Makefile Structure

Verilator generates a primary makefile (`Vtop.mk`) that includes supporting files such as `Vtop_classes.mk` and `verilated.mk` [include/verilated.mk.in:1-150]():

```mermaid
graph TB
    TOPMK["Vtop.mk"]
    CLASSESMK["Vtop_classes.mk"]
    VERILATEDMK["verilated.mk"]
    
    TOPMK -->|includes| CLASSESMK
    TOPMK -->|includes| VERILATEDMK
    
    subgraph "Variables"
        VMPREFIX["VM_PREFIX"]
        VMUSER["VM_USER_CLASSES"]
        VMFAST["VM_GLOBAL_FAST"]
        VMSLOW["VM_GLOBAL_SLOW"]
    end
    
    CLASSESMK --- VMPREFIX
    CLASSESMK --- VMUSER
    CLASSESMK --- VMFAST
    CLASSESMK --- VMSLOW
    
    subgraph "Targets"
        TARGET_ALL["target_all"]
        TARGET_CLEAN["target_clean"]
        TARGET_RUN["target_run"]
    end
    
    TOPMK --- TARGET_ALL
    TOPMK --- TARGET_CLEAN
    TOPMK --- TARGET_RUN
```
*Figure 2: Structure of generated makefiles, detailing the relationship between `Vtop.mk`, `Vtop_classes.mk`, and `verilated.mk`.*

Sources: [include/verilated.mk.in:1-150](), [src/Makefile.in:1-100]()

### Key Makefile Variables

These variables are defined in `Vtop_classes.mk` and utilized by `verilated.mk` [include/verilated.mk.in:50-200]().

| Variable | Purpose | Example Value |
|----------|---------|---------------|
| `VM_PREFIX` | Model name prefix | `Vtop` |
| `VM_USER_CLASSES` | User C++ files (without extension) | `sim_main user_code` |
| `VM_GLOBAL_FAST` | Generated files for hot paths | `Vtop__1 Vtop__2 Vtop__Trace` |
| `VM_GLOBAL_SLOW` | Generated files for cold paths | `Vtop__Slow Vtop__Syms` |
| `VM_SUPPORT_FAST` | Runtime files (fast path) | `verilated verilated_threads` |
| `VM_SUPPORT_SLOW` | Runtime files (slow path) | `verilated_cov verilated_vpi` |
| `VM_HIER_LIBS` | Hierarchical block libraries | `libVblock.a` |

Sources: [include/verilated.mk.in:50-200]()

Sources for section: [src/V3EmitMk.cpp](), [include/verilated.mk.in:1-200]()

## JSON Build Description via V3EmitMkJson

The `V3EmitMkJson` class [src/V3EmitMkJson.cpp]() generates a JSON file (`Vtop.json`) describing the build process. This is an alternative format to Makefiles, intended for consumption by downstream tools or custom build pipelines (such as `examples/json_py`). It contains structured information on:

- Generated C++ files and user sources
- Compiler and linker flags
- Output targets and directory paths

Sources: [src/V3EmitMkJson.cpp](), [src/Verilator.cpp:137-147]()

Sources for section: [src/V3EmitMkJson.cpp](), [src/Verilator.cpp:137-147]()

## CMake Integration

### Modern CMake Workflow

Verilator provides package configuration support through `verilator-config.cmake` [verilator-config.cmake.in](), enabling integration via standard `find_package(verilator)` calls:

```mermaid
graph TB
    USER_CMAKE["UserCMakeLists.txt"]
    FIND_PKG["find_package(verilator)"]
    VER_CONFIG["verilator-config.cmake"]
    VERILATE_FUNC["verilate()"]
    
    USER_CMAKE --> FIND_PKG
    FIND_PKG --> VER_CONFIG
    VER_CONFIG -->|provides| VERILATE_FUNC
    
    subgraph "VerilateExecution"
        INVOKE["InvokeVerilatorBin"]
        GEN_CODE["GenerateCppCode"]
        GEN_MK["GenerateMakefiles"]
        ADD_TARGET["CreateCMakeTargets"]
    end
    
    VERILATE_FUNC --> INVOKE
    INVOKE --> GEN_CODE
    GEN_CODE --> GEN_MK
    GEN_MK --> ADD_TARGET
```
*Figure 3: CMake workflow showing `verilate()` invoking the compiler binary and generating integration targets.*

Sources: [configure.ac:20](), [CMakeLists.txt:1-100](), [verilator-config.cmake.in]()

### The verilate() CMake Function

The `verilate()` function provides declarative model building within CMake projects.

**Syntax Example:**
```cmake
verilate(target_name
    SOURCES top.v
    [TOP_MODULE module_name]
    [PREFIX Vtop]
    [VERILATOR_ARGS --trace]
    [SYSTEMC]
    [TRACE]
)
```

Sources: [verilator-config.cmake.in]()

Sources for section: [verilator-config.cmake.in](), [CMakeLists.txt:1-100]()

## Dependency Tracking

### Automatic Dependency Generation with --MMD

The `--MMD` flag generates `.d` dependency files tracking header inclusions. This is handled by the compiler (GCC/Clang), and the generated makefiles automatically include these dependency files.

```mermaid
graph TB
    VTOP_CPP["Vtop.cpp"]
    VTOP_H["Vtop.h"]
    SYMS_H["Vtop__Syms.h"]
    VER_H["verilated.h"]
    
    VTOP_CPP -->|includes| VTOP_H
    VTOP_CPP -->|includes| SYMS_H
    VTOP_CPP -->|includes| VER_H
    
    VTOP_D["Vtop.d"]
    VTOP_CPP -.->|generates| VTOP_D
    
    MAKEFILE["Vtop.mk"]
    VTOP_D -->|includedBy| MAKEFILE
    
    RECOMPILE["RecompileTrigger"]
    MAKEFILE --> RECOMPILE
    VTOP_H -.->|modified| RECOMPILE
```
*Figure 4: Dependency file generation and tracking workflow.*

Sources: [include/verilated.mk.in:85-115]()

Sources for section: [include/verilated.mk.in:85-115]()

## Summary

Build file generation bridges the Verilator C++ emission phase and target build systems. Through `V3EmitMk`, `V3EmitMkJson`, and CMake templates, Verilator delivers robust dependency management, platform abstraction, parallel build support, and customizable compilation optimizations.

Sources: [src/V3EmitMk.cpp](), [src/V3EmitMkJson.cpp](), [include/verilated.mk.in]()

---

# Page: Hierarchical Verilator

# Hierarchical Verilator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/V3Cfg.cpp](src/V3Cfg.cpp)
- [src/V3Cfg.h](src/V3Cfg.h)
- [src/V3CfgBuilder.cpp](src/V3CfgBuilder.cpp)
- [src/V3CfgLiveVariables.cpp](src/V3CfgLiveVariables.cpp)
- [src/V3EmitMkJson.cpp](src/V3EmitMkJson.cpp)
- [src/V3HierBlock.cpp](src/V3HierBlock.cpp)
- [src/V3HierBlock.h](src/V3HierBlock.h)
- [src/V3Os.cpp](src/V3Os.cpp)
- [src/V3Os.h](src/V3Os.h)
- [src/V3ProtectLib.cpp](src/V3ProtectLib.cpp)
- [test_regress/t/t_dfg_synthesis.py](test_regress/t/t_dfg_synthesis.py)
- [test_regress/t/t_dfg_synthesis.v](test_regress/t/t_dfg_synthesis.v)
- [test_regress/t/t_func_crc.py](test_regress/t/t_func_crc.py)
- [test_regress/t/t_gantt.py](test_regress/t/t_gantt.py)
- [test_regress/t/t_gantt.v](test_regress/t/t_gantt.v)
- [test_regress/t/t_gantt_c.cpp](test_regress/t/t_gantt_c.cpp)
- [test_regress/t/t_gantt_hier.py](test_regress/t/t_gantt_hier.py)
- [test_regress/t/t_gantt_two.py](test_regress/t/t_gantt_two.py)
- [test_regress/t/t_gen_alw.v](test_regress/t/t_gen_alw.v)
- [test_regress/t/t_hier_block_chained.py](test_regress/t/t_hier_block_chained.py)
- [test_regress/t/t_hier_block_libdir_pkg.py](test_regress/t/t_hier_block_libdir_pkg.py)
- [test_regress/t/t_hier_block_libdir_pkg.v](test_regress/t/t_hier_block_libdir_pkg.v)
- [test_regress/t/t_hier_block_libdir_pkg/blk.v](test_regress/t/t_hier_block_libdir_pkg/blk.v)
- [test_regress/t/t_hier_block_libdir_pkg/blk_param.v](test_regress/t/t_hier_block_libdir_pkg/blk_param.v)
- [test_regress/t/t_hier_block_libdir_pkg/hier.vlt](test_regress/t/t_hier_block_libdir_pkg/hier.vlt)
- [test_regress/t/t_hier_block_libdir_pkg/pkg.vh](test_regress/t/t_hier_block_libdir_pkg/pkg.vh)
- [test_regress/t/t_hier_block_libdir_pkg_cmake.py](test_regress/t/t_hier_block_libdir_pkg_cmake.py)
- [test_regress/t/t_hier_block_perf.py](test_regress/t/t_hier_block_perf.py)

</details>



## Purpose and Scope

This document describes Verilator's hierarchical compilation mode (`--hierarchical`) and secure library generation (`V3ProtectLib`), which enable separate compilation of design modules into independent libraries. This feature improves build times for large designs by allowing incremental compilation of module hierarchies and protects intellectual property via DPI encapsulation. For the overall code generation process, see [C++ Code Generation](#6.1). For build file generation mechanisms, see [Build File Generation](#6.2).

## Overview

Hierarchical Verilator transforms the traditional monolithic compilation approach into a multi-stage process where individual modules or module hierarchies are compiled into separate C++ libraries. These libraries are then linked together to create the final simulation executable. This approach enables:

- **Incremental compilation**: Only modified modules need recompilation
- **Parallel compilation**: Independent modules compile simultaneously
- **Code reuse**: Parameterized modules share common compiled code
- **IP Protection**: Encapsulating blocks using DPI wrappers via `V3ProtectLib`

The hierarchical compilation process is orchestrated by the `V3Hierarchical` class [src/V3HierBlock.h:117-120]() which identifies hierarchical boundaries, manages parameter propagation, and coordinates separate compilation.

```mermaid
graph TB
    subgraph "Input Phase"
        SOURCE["Verilog Source Files"]
        OPTS["--hierarchical Option<br/>--hierarchical-block Options"]
    end

    subgraph "V3Hierarchical: Hierarchical Block Identification"
        IDENTIFY["V3Hierarchical::createGraph()"]
        PARAMFILE["V3HierGraph::writeParametersFiles()"]
    end

    subgraph "Separate Compilation"
        BLOCK1["Compile Block 1<br/>--hierarchical-child"]
        BLOCK2["Compile Block 2<br/>--hierarchical-child"]
        BLOCKN["Compile Block N<br/>--hierarchical-child"]
        LIB1["libhier_block1.a"]
        LIB2["libhier_block2.a"]
        LIBN["libhier_blockN.a"]
    end

    subgraph "Top-Level Compilation"
        TOPLEVEL["Compile Top Module<br/>References hier blocks"]
        LINK["Link with Libraries"]
        FINAL["Final Executable"]
    end

    SOURCE --> IDENTIFY
    OPTS --> IDENTIFY
    IDENTIFY --> PARAMFILE
    PARAMFILE --> BLOCK1
    PARAMFILE --> BLOCK2
    PARAMFILE --> BLOCKN

    BLOCK1 --> LIB1
    BLOCK2 --> LIB2
    BLOCKN --> LIBN

    LIB1 --> LINK
    LIB2 --> LINK
    LIBN --> LINK
    TOPLEVEL --> LINK
    LINK --> FINAL
```
Sources: [src/V3HierBlock.cpp:1-37](), [src/V3HierBlock.h:40-53](), [src/V3HierBlock.h:117-120]()

## Hierarchical Block Identification

The hierarchical block identification process determines which modules should be compiled separately. This occurs during the `V3Hierarchical::createGraph` pass [src/V3HierBlock.h:119]().

### Identification Process

The `V3HierGraph` class [src/V3HierBlock.h:40-53]() maintains the graph of hierarchical blocks. Each node in this graph is a `V3HierBlock` object [src/V3HierBlock.h:55-112]().

The identification algorithm:

1.  **Pragma Detection**: Modules marked with `/*verilator hier_block*/` metacomment are identified [src/V3HierBlock.cpp:40-41]().
2.  **Module Marking**: `AstModule` nodes with `HIER_BLOCK` pragma are marked `modp->hierBlock(true)` in `V3LinkResolve.cpp` [src/V3HierBlock.cpp:43]().
3.  **Parameterization**: If module type parameters are present, `V3Control` marks them as `modp->hierParams(true)` [src/V3HierBlock.cpp:42]().
4.  **Graph Creation**: `V3Hierarchical::createGraph` builds the `V3HierGraph` by finding relationships among hierarchical blocks [src/V3HierBlock.cpp:67-68]().

```mermaid
graph TD
    PRAGMA["Verilog Source<br/>/* verilator hier_block */"]
    DETECT["V3Hierarchical::createGraph()<br/>Detect HIER_BLOCK pragma"]
    MARK["V3LinkResolve<br/>Mark AstModule as hierBlock"]
    PARAM["V3Control<br/>Mark hier params"]
    GRAPH["V3HierGraph<br/>Build dependency graph"]

    PRAGMA --> DETECT
    DETECT --> MARK
    MARK --> PARAM
    PARAM --> GRAPH
```
Sources: [src/V3HierBlock.cpp:40-43](), [src/V3HierBlock.cpp:67-68](), [src/V3HierBlock.h:119]()

### Hierarchical Block Options

The `--hierarchical-block` option [src/V3HierBlock.cpp:72-78]() is used to specify hierarchical blocks and their parameters:

```
--hierarchical-block module_name,mangled_name,param1,value1,param2,value2,...
```

Each option specifies:
- **`module_name`**: The original module name [src/V3HierBlock.cpp:73]()
- **`mangled_name`**: Mangled name of parameterized modules [src/V3HierBlock.cpp:74-75]()
- **`name`**: The name of the parameter [src/V3HierBlock.cpp:76]()
- **`value`**: Overridden value of the parameter [src/V3HierBlock.cpp:77]()

The `V3HierBlock::stringifyParams` function [src/V3HierBlock.cpp:142-145]() converts parameter values to strings for passing to child Verilator processes. The `V3HierBlock::stringParamPassable` function [src/V3HierBlock.cpp:129-140]() checks if a string parameter value can be safely passed.

Sources: [src/V3HierBlock.cpp:72-78](), [src/V3HierBlock.cpp:129-145]()

## Parameter File Generation

For each identified hierarchical block, Verilator generates a parameter file that captures the module's parameter configuration. This file is used when invoking the child compilation process.

### Parameter File Format

Parameter files are written by `V3HierBlock::writeParametersFile()` [src/V3HierBlock.h:105]() and contain module identification, parameter mappings, and type parameter mappings.

```mermaid
graph LR
    PARAMFILE["Parameter File<br/>${prefix}__hierParameters.v"]

    PARAMFILE --> ORIGNAME["Original Module Name"]
    PARAMFILE --> MANGLED["Mangled Name"]
    PARAMFILE --> PARAMLIST["Parameter List<br/>name=value pairs"]
    PARAMFILE --> TYPEPARAMLIST["Type Parameter List<br/>name=type pairs"]
```
Sources: [src/V3HierBlock.cpp:112-113](), [src/V3HierBlock.h:105]()

## Separate Compilation Process

Once hierarchical blocks are identified and parameter files generated, Verilator invokes separate compilation passes for each block.

### Child Compilation Invocation

The parent Verilator process invokes child processes with `--hierarchical-child`, `--hierarchical-params-file`, and `--lib-create` [src/V3HierBlock.cpp:33-34]().

### Child Compilation Flow

During child compilation:
1.  **Read Parameter File**: Load block configuration [src/V3HierBlock.cpp:84-85]()
2.  **Module Isolation**: `V3LinkCells` deletes upper modules [src/V3HierBlock.cpp:47-48]()
3.  **Boundary Definition**: `V3LinkDot` checks dotted access across boundaries [src/V3HierBlock.cpp:55-56]()
4.  **Code Generation**: Generate C++ code using `V3EmitC`
5.  **Library Creation**: Package compiled code into a static library via `V3EmitMk`

```mermaid
graph TB
    CHILD["Child Verilator Process<br/>--hierarchical-child"]
    READ["Read --hierarchical-params-file"]
    ISOLATE["V3LinkCells<br/>Delete upper modules"]
    BOUNDARY["V3LinkDot<br/>Check block interfaces"]
    CODEGEN["V3EmitC<br/>Generate C++ for block"]
    LIBRARY["V3EmitMk<br/>Create .a file"]

    CHILD --> READ
    READ --> ISOLATE
    ISOLATE --> BOUNDARY
    BOUNDARY --> CODEGEN
    CODEGEN --> LIBRARY
```
Sources: [src/V3HierBlock.cpp:33-34](), [src/V3HierBlock.cpp:47-48](), [src/V3HierBlock.cpp:55-56]()

## Secure Libraries via V3ProtectLib

`V3ProtectLib` (`src/V3ProtectLib.cpp`) implements secure library generation where a design module is compiled into a protected object or library using DPI exports/imports.

### ProtectVisitor Architecture

The `ProtectVisitor` class (`ProtectVisitor` in [src/V3ProtectLib.cpp:32-64]()) traverses the AST to generate:
- A Verilog wrapper file (`AstVFile`) containing DPI function imports and module port definitions [src/V3ProtectLib.cpp:41](), [src/V3ProtectLib.cpp:77-79]().
- A C implementation file (`AstCFile`) implementing the DPI functions that execute the protected logic [src/V3ProtectLib.cpp:42](), [src/V3ProtectLib.cpp:80-82]().

```mermaid
graph TB
    NETLIST["AstNetlist"]
    VISITOR["ProtectVisitor"]
    VFILE["AstVFile<br/>.sv DPI Wrapper"]
    CFILE["AstCFile<br/>.cpp DPI Implementation"]
    CONFIG["verilator_lib Configuration<br/>Profile Data & Workers"]

    NETLIST --> VISITOR
    VISITOR --> VFILE
    VISITOR --> CFILE
    VISITOR --> CONFIG
```
Sources: [src/V3ProtectLib.cpp:32-84](), [src/V3ProtectLib.cpp:113-139]()

## Library Integration and Manifest Generation

After all hierarchical blocks are compiled, the top-level compilation references these libraries and links them together. `V3EmitMkJson` (`src/V3EmitMkJson.cpp`) emits JSON manifest files (`${prefix}.json`) detailing source files, include paths, submodules, and compilation options [src/V3EmitMkJson.cpp:40-113]().

```mermaid
graph LR
    subgraph "Top Module AST"
        TOPCELL["AstCell<br/>cell_name"]
        HIERREF["References Hier Block"]
    end

    subgraph "Generated Code"
        STUB["Call Stub<br/>hierblock_method()"]
        EXTERN["External Declaration"]
    end

    subgraph "Link Time"
        TOPOBJ["Top.o"]
        BLOCKLIB["libVblock.a"]
        EXE["Final Executable"]
    end

    TOPCELL --> HIERREF
    HIERREF --> STUB
    STUB --> EXTERN
    TOPOBJ --> EXE
    BLOCKLIB --> EXE
```
Sources: [src/V3HierBlock.cpp:57-58](), [src/V3HierBlock.cpp:64](), [src/V3HierBlock.cpp:69](), [src/V3EmitMkJson.cpp:115-145]()

## Implementation Classes

| Class | Location | Purpose |
|-------|----------|---------|
| `V3Hierarchical` | [src/V3HierBlock.h:117-120]() | Top-level class for creating the hierarchical graph |
| `V3HierBlock` | [src/V3HierBlock.h:55-112]() | Represents a single hierarchical block in the graph |
| `V3HierGraph` | [src/V3HierBlock.h:40-53]() | Manages the dependency graph of hierarchical blocks |
| `ProtectVisitor` | [src/V3ProtectLib.cpp:32-64]() | Visitor for creating protected DPI libraries |
| `V3EmitMkJsonEmitter` | [src/V3EmitMkJson.cpp:32-33]() | Generates JSON manifests for build systems |

Sources: [src/V3HierBlock.h:40-120](), [src/V3ProtectLib.cpp:32-64](), [src/V3EmitMkJson.cpp:32-33]()

## Limitations and Considerations

1.  **Parameter Constraints**: Only certain parameter types can be passed across hierarchical boundaries (`V3HierBlock::stringParamPassable` checks string constraints) [src/V3HierBlock.cpp:129-140]().
2.  **Dotted Access**: Dotted references across hierarchical block boundaries have restricted support [src/V3HierBlock.cpp:55-56]().
3.  **Parameterized Consistency**: Parameterized hierarchical blocks instantiated in multiple locations must match parameters exactly [src/V3HierBlock.cpp:65-66]().

Sources: [src/V3HierBlock.cpp:55-56](), [src/V3HierBlock.cpp:65-66](), [src/V3HierBlock.cpp:129-140]()

---

# Page: Verilog and JSON Emission

# Verilog and JSON Emission

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/verilated_covergroup.cpp](include/verilated_covergroup.cpp)
- [include/verilated_covergroup.h](include/verilated_covergroup.h)
- [include/verilated_std.sv](include/verilated_std.sv)
- [src/V3Covergroup.cpp](src/V3Covergroup.cpp)
- [src/V3EmitV.cpp](src/V3EmitV.cpp)
- [test_regress/t/t_constraint_json_only.out](test_regress/t/t_constraint_json_only.out)
- [test_regress/t/t_covergroup_array_bins.out](test_regress/t/t_covergroup_array_bins.out)
- [test_regress/t/t_covergroup_autobins_bad.out](test_regress/t/t_covergroup_autobins_bad.out)
- [test_regress/t/t_covergroup_autobins_bad.v](test_regress/t/t_covergroup_autobins_bad.v)
- [test_regress/t/t_covergroup_cross.out](test_regress/t/t_covergroup_cross.out)
- [test_regress/t/t_covergroup_cross.v](test_regress/t/t_covergroup_cross.v)
- [test_regress/t/t_debug_emitv.out](test_regress/t/t_debug_emitv.out)
- [test_regress/t/t_debug_emitv.v](test_regress/t/t_debug_emitv.v)
- [test_regress/t/t_json_only_begin_hier.out](test_regress/t/t_json_only_begin_hier.out)
- [test_regress/t/t_json_only_first.out](test_regress/t/t_json_only_first.out)
- [test_regress/t/t_json_only_flat.out](test_regress/t/t_json_only_flat.out)
- [test_regress/t/t_json_only_flat_no_inline_mod.out](test_regress/t/t_json_only_flat_no_inline_mod.out)
- [test_regress/t/t_json_only_flat_pub_mod.out](test_regress/t/t_json_only_flat_pub_mod.out)
- [test_regress/t/t_json_only_flat_vlvbound.out](test_regress/t/t_json_only_flat_vlvbound.out)
- [test_regress/t/t_json_only_output.out](test_regress/t/t_json_only_output.out)
- [test_regress/t/t_json_only_tag.out](test_regress/t/t_json_only_tag.out)
- [test_regress/t/t_var_port_json_only.out](test_regress/t/t_var_port_json_only.out)
- [test_regress/t/t_vlcov_covergroup.annotate.out](test_regress/t/t_vlcov_covergroup.annotate.out)
- [test_regress/t/t_vlcov_covergroup.py](test_regress/t/t_vlcov_covergroup.py)

</details>



This page details Verilator's capabilities for re-emitting Verilog and for dumping its internal Abstract Syntax Tree (AST) in JSON format. The Verilog re-emission feature, primarily implemented by `V3EmitV`, is useful for debugging and understanding how Verilator transforms the input code. The JSON AST dump, enabled by the `--json-only` option, provides a structured representation of the elaborated design, which is valuable for downstream tools and analysis scripts.

Sources:
- [src/V3EmitV.cpp:1-20]()

## Verilog Re-emission (`V3EmitV`)

Verilator can re-emit the processed Verilog AST back into Verilog code. This feature is primarily used for debugging and verifying the transformations applied during the compilation pipeline. The `V3EmitV` class and its underlying visitors are responsible for traversing the AST and generating Verilog syntax.

Sources:
- [src/V3EmitV.cpp:3-31]()

### Implementation Details

The core re-emission logic is implemented via visitor classes inheriting from `VNVisitorConst` (such as `EmitVBaseVisitorConst`) [src/V3EmitV.cpp:31-31]. Each `visit` method corresponds to a specific AST node type and defines how that node should be rendered as Verilog.

The core logic involves:
1.  **Traversal**: The visitor iterates through AST nodes, invoking the appropriate `visit` overload for each node type [src/V3EmitV.cpp:60-65].
2.  **Syntax Generation**: Inside each `visit` method, Verilog keywords, identifiers, and structural elements are emitted using formatter helper functions:
    *   `puts(const string& str)`: Prints a string [src/V3EmitV.cpp:46-46].
    *   `putbs(const string& str)`: Prints a string with a leading newline or break [src/V3EmitV.cpp:47-47].
    *   `putfs(AstNode* nodep, const string& str)`: Prints a string, marking it with file and line information for the given node [src/V3EmitV.cpp:48-48].
    *   `putqs(AstNode* nodep, const string& str)`: Prints a string quietly without the `%%` fileline marker [src/V3EmitV.cpp:49-49].
3.  **State Management**: The visitor maintains internal state variables (e.g., `m_suppressSemi`, `m_prefixed`, `m_packedps`) to handle context-dependent formatting rules [src/V3EmitV.cpp:33-44].

Sources:
- [src/V3EmitV.cpp:31-72]()

### Example AST Node Emission

For instance, `AstNodeModule` and `AstNodeFTask` nodes are emitted via dedicated visitor methods:

```cpp
void visit(AstNodeModule* nodep) override {
    putfs(nodep, nodep->verilogKwd() + " " + EmitCUtil::prefixNameProtect(nodep) + ";\n");
    iterateChildrenConst(nodep);
    putqs(nodep, "end" + nodep->verilogKwd() + "\n");
}
void visit(AstNodeFTask* nodep) override {
    putfs(nodep, nodep->verilogKwd());
    puts(" ");
    puts(nodep->prettyName());
    puts(";\n");
    iterateAndNextConstNull(nodep->stmtsp());
    putqs(nodep, "end" + nodep->verilogKwd() + "\n");
}
```
[src/V3EmitV.cpp:90-104]()

Sources:
- [src/V3EmitV.cpp:90-104]()

### Verilog Re-emission Flow

```mermaid
graph TD
    VerilogSourceCode[VerilogSourceCode] --> VerilatorFrontend[V3Parse];
    VerilatorFrontend --> AstNetlist[AstNetlist];
    AstNetlist --> EmitVBaseVisitorConst[EmitVBaseVisitorConst];
    EmitVBaseVisitorConst --> VisitModule["visit(AstNodeModule*)"];
    VisitModule --> IterateChildren["iterateChildrenConst()"];
    IterateChildren --> VisitTask["visit(AstNodeFTask*)"];
    VisitTask --> EmitStatements[EmitStatements];
    EmitStatements --> ReemittedVerilog[ReemittedVerilogOutput];

    style VerilogSourceCode fill:#f9f9f9,stroke:#333,stroke-width:2px;
    style AstNetlist fill:#f9f9f9,stroke:#333,stroke-width:2px;
    style EmitVBaseVisitorConst fill:#f9f9f9,stroke:#333,stroke-width:2px;
    style ReemittedVerilog fill:#f9f9f9,stroke:#333,stroke-width:2px;
```
**Diagram: Verilog Re-emission Data Flow in Code Entity Space**

Sources:
- [src/V3EmitV.cpp:31-104]()

### Example Output

The re-emitted Verilog reflects internal AST transformations. For example, array initializations are expanded explicitly:

Input snippet:
```systemverilog
initial begin
    array = '{1,2,3};
end
```
[test_regress/t/t_debug_emitv.v:93-95]()

Re-emitted output snippet:
```systemverilog
initial begin
    array = '{0:32'sh1, 1:32'sh2, 2:32'sh3};
end
```
[test_regress/t/t_debug_emitv.out:30-32]()

Sources:
- [test_regress/t/t_debug_emitv.v:93-95]()
- [test_regress/t/t_debug_emitv.out:30-32]()

## JSON AST Dump (`--json-only`)

Verilator can output its internal AST in JSON format using the `--json-only` command-line option. This provides a comprehensive, structured representation of the elaborated design, including modules, variables, data types, and statements.

Sources:
- [test_regress/t/t_json_only_output.out:1-15]()

### JSON Structure

The JSON output represents the AST as a hierarchical tree of objects. Each object corresponds to an AST node and includes fields such as:
*   `"type"`: The category/type of the AST node (e.g., `"NETLIST"`, `"MODULE"`, `"VAR"`, `"ASSIGN"`).
*   `"name"`: The string identifier of the entity.
*   `"addr"`: A unique reference address identifier within the JSON stream used for pointer cross-linking.
*   `"loc"`: Source code location (file, line, column).
*   Node-specific child and property arrays (e.g., `"stmtsp"`, `"dtypep"`, `"rhsp"`, `"lhsp"`).

Sources:
- [test_regress/t/t_constraint_json_only.out:1-50]()

### Example JSON Snippet

A basic JSON structure exported for a netlist or module contains nodes referencing type tables and symbol scopes:

```json
{
  "type": "NETLIST",
  "name": "$root",
  "modulesp": [
    {
      "type": "MODULE",
      "name": "t",
      "stmtsp": [
        {
          "type": "VAR",
          "name": "q",
          "dtypep": "(H)"
        }
      ]
    }
  ]
}
```
[test_regress/t/t_json_only_output.out:1-15]()

Sources:
- [test_regress/t/t_json_only_output.out:1-15]()

### JSON Output Generation Flow

```mermaid
graph TD
    VerilogSource[VerilogSource] --> ParseFrontend[V3Parse];
    ParseFrontend --> ElaborationAST[AstNetlist];
    ElaborationAST --> JsonEmitter["--json-only Emitter"];
    JsonEmitter --> SerializeNodes[SerializeAstNodesToJSON];
    SerializeNodes --> AddressLinking[ResolveAddrPointers];
    AddressLinking --> JsonOutput[JsonStreamOutput];
    JsonOutput --> DownstreamTools[DownstreamToolsAndPythonScripts];

    style VerilogSource fill:#f9f9f9,stroke:#333,stroke-width:2px;
    style ElaborationAST fill:#f9f9f9,stroke:#333,stroke-width:2px;
    style JsonEmitter fill:#f9f9f9,stroke:#333,stroke-width:2px;
    style JsonOutput fill:#f9f9f9,stroke:#333,stroke-width:2px;
```
**Diagram: JSON AST Dump Generation Data Flow**

Sources:
- [test_regress/t/t_json_only_output.out:1-15]()

### Key JSON Output Examples

Verilator includes several test outputs validating JSON emission across different language features:
*   **`t_json_only_flat.out`**: Validates flattened AST structures. [test_regress/t/t_json_only_flat.out:1-35]()
*   **`t_json_only_tag.out`**: Demonstrates user-defined tags mapped in JSON objects. [test_regress/t/t_json_only_tag.out:1-30]()
*   **`t_constraint_json_only.out`**: Illustrates representation of object-oriented randomization constraints and classes. [test_regress/t/t_constraint_json_only.out:1-55]()
*   **`t_json_only_flat_vlvbound.out`**: Outputs structures containing variable-length bounds. [test_regress/t/t_json_only_flat_vlvbound.out:1-40]()

Sources:
- [test_regress/t/t_json_only_flat.out:1-35]()
- [test_regress/t/t_json_only_tag.out:1-30]()
- [test_regress/t/t_constraint_json_only.out:1-55]()
- [test_regress/t/t_json_only_flat_vlvbound.out:1-40]()

---

# Page: Runtime System

# Runtime System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/verilated.cpp](include/verilated.cpp)
- [include/verilated.h](include/verilated.h)
- [include/verilated_cov.cpp](include/verilated_cov.cpp)
- [include/verilated_cov.h](include/verilated_cov.h)
- [include/verilated_dpi.cpp](include/verilated_dpi.cpp)
- [include/verilated_dpi.h](include/verilated_dpi.h)
- [include/verilated_fst_c.cpp](include/verilated_fst_c.cpp)
- [include/verilated_fst_c.h](include/verilated_fst_c.h)
- [include/verilated_imp.h](include/verilated_imp.h)
- [include/verilated_save.cpp](include/verilated_save.cpp)
- [include/verilated_save.h](include/verilated_save.h)
- [include/verilated_sym_props.h](include/verilated_sym_props.h)
- [include/verilated_syms.h](include/verilated_syms.h)
- [include/verilated_trace.h](include/verilated_trace.h)
- [include/verilated_trace_imp.h](include/verilated_trace_imp.h)
- [include/verilated_vcd_c.cpp](include/verilated_vcd_c.cpp)
- [include/verilated_vcd_c.h](include/verilated_vcd_c.h)
- [include/verilated_vpi.cpp](include/verilated_vpi.cpp)
- [include/verilated_vpi.h](include/verilated_vpi.h)
- [include/verilatedos.h](include/verilatedos.h)
- [include/verilatedos_c.h](include/verilatedos_c.h)
- [src/V3EmitCSyms.cpp](src/V3EmitCSyms.cpp)
- [test_regress/t/t_vpi_var.cpp](test_regress/t/t_vpi_var.cpp)
- [test_regress/t/t_vpi_var.v](test_regress/t/t_vpi_var.v)
- [test_regress/t/t_vpi_var2.v](test_regress/t/t_vpi_var2.v)
- [test_regress/t/t_vpi_var3.v](test_regress/t/t_vpi_var3.v)

</details>



The Runtime System provides the infrastructure that supports generated simulation models during execution. This includes the core simulation context, threading support, external interfaces (VPI/DPI), tracing capabilities, and simulation lifecycle management. The runtime system bridges between the generated C++ code from Verilator's backend (see [Code Generation](#6)) and the actual execution environment where simulations run.

For information about the code generation that produces models using this runtime, see [Code Generation](#6). For details about the build system that integrates runtime libraries, see [Build System Integration](#8.1).

## Core Runtime Architecture

The runtime system is built around several key components that work together to provide a complete simulation environment:

```mermaid
graph TB
    subgraph "Generated Model"
        MODEL["VerilatedModel"]
        SYMS["VerilatedSyms"]
    end
    
    subgraph "Core Runtime (verilated.cpp/h)"
        CONTEXT["VerilatedContext"]
        CONTEXTIMPL["VerilatedContextImp"]
        MUTEX["VerilatedMutex"]
        RNG["VlRNG"]
    end
    
    subgraph "External Interfaces"
        VPI["VerilatedVpi<br/>(verilated_vpi.cpp)"]
        DPI["DPI Interface<br/>(verilated_dpi.cpp)"]
    end
    
    subgraph "Execution Support"
        THREADS["VlThreadPool<br/>(verilated_threads.cpp)"]
        MSGQUEUE["VerilatedEvalMsgQueue"]
        PROFILER["VlExecutionProfiler"]
    end
    
    subgraph "Tracing & Analysis"
        TRACEBASE["VerilatedTraceBaseC"]
        VCD["VerilatedVcdC"]
        FST["VerilatedFstC"]
        COV["VerilatedCovContext"]
    end
    
    subgraph "Utilities"
        SAVE["VerilatedSave"]
        SCOPE["VerilatedScope"]
        VAR["VerilatedVar"]
    end
    
    MODEL --> CONTEXT
    MODEL --> SYMS
    CONTEXT --> CONTEXTIMPL
    CONTEXT --> THREADS
    CONTEXT --> COV
    SYMS --> VPI
    SYMS --> SCOPE
    SCOPE --> VAR
    THREADS --> MSGQUEUE
    THREADS --> PROFILER
    TRACEBASE --> VCD
    TRACEBASE --> FST
    CONTEXT --> TRACEBASE
    CONTEXT --> SAVE
    
    CONTEXT -.-> MUTEX
    CONTEXT -.-> RNG
```

**Core Runtime Architecture Overview**

Sources: [include/verilated.h:1-100](), [include/verilated.cpp:1-100](), [include/verilated_imp.h:1-50]()

## Core Infrastructure

The `Verilated` static class, defined in [include/verilated.h](), provides global state management and utility functions for the Verilated runtime. It handles assertion reporting, global configuration, and thread-local storage for simulation contexts. The `verilated.cpp` file contains the implementation of these core routines, including user-overridable functions like `vl_finish()`, `vl_stop()`, and `vl_fatal()` for handling SystemVerilog system tasks [include/verilated.cpp:165-183](). The `verilatedos.h` header provides OS abstraction and compiler-specific pragmas for portability and optimization [include/verilatedos.h:32-162]().

For details, see [Core Infrastructure](#7.1).

Sources: [include/verilated.h:1-28](), [include/verilated.cpp:1-25](), [include/verilated.cpp:165-183](), [include/verilatedos.h:32-162]()

## Context and Model Classes

The simulation state and model hierarchy are managed by `VerilatedContext` and `VerilatedModel`. `VerilatedContext` holds global simulation state, including time, random number generators, and error flags [include/verilated.h:93-94](). `VerilatedModel` is the base class for the generated top-level module, providing an interface to interact with the simulation. `VerilatedSyms` manages the symbol table for the generated model, allowing hierarchical access to internal signals and scopes [include/verilated.h:30-32](). `VerilatedScope` provides a mechanism to navigate the design hierarchy at runtime [include/verilated.h:101](). The `EmitCSyms` class in the compiler is responsible for generating the C++ code that populates these symbol tables [src/V3EmitCSyms.cpp:34-36]().

For details, see [Context and Model Classes](#7.2).

Sources: [include/verilated.h:93-102](), [src/V3EmitCSyms.cpp:34-36]()

## Data Types

The `verilated_types.h` header defines C++ data types used to represent SystemVerilog constructs. This includes `CData`, `SData`, `IData`, `QData` for fixed-width integers, and `VlWide` for wide vectors [include/verilated.h:123-126](). It also defines `VlQueue`, `VlAssocArray`, `VlUnpacked` for SystemVerilog queues, associative arrays, and unpacked arrays, respectively. `VlRNG` and `VlRandC` support SystemVerilog randomization, while `VlProcess` and `VlEvent` manage concurrent processes and events.

For details, see [Data Types](#7.3).

Sources: [include/verilated.h:123-126]()

## Threading and Parallelism Support

The runtime provides comprehensive multi-threading support through thread pools and message passing:

```mermaid
graph TB
    subgraph "Thread Pool Management"
        THREADPOOL["VlThreadPool"]
        MTASKVERTEX["VlMTaskVertex"]
        EXECPROFILE["VlExecutionProfiler"]
    end
    
    subgraph "Message Passing"
        EVALMSGQUEUE["VerilatedEvalMsgQueue"]
        THREADMSGQUEUE["VerilatedThreadMsgQueue"]
        VERILATEDMSG["VerilatedMsg"]
    end
    
    subgraph "Synchronization"
        MTASKMUTEX["std::atomic<uint32_t>"]
        CONDITION["std::condition_variable_any"]
        YIELDS["s_yields counter"]
    end
    
    subgraph "Execution Control"
        SELFP["VlSelfP (void*)"]
        EXECFNP["VlExecFnp"]
        MTASKID["mtaskId()"]
    end
    
    THREADPOOL --> MTASKVERTEX
    THREADPOOL --> EXECPROFILE
    MTASKVERTEX --> MTASKMUTEX
    MTASKVERTEX --> YIELDS
    EVALMSGQUEUE --> CONDITION
    EVALMSGQUEUE --> VERILATEDMSG
    THREADMSGQUEUE --> VERILATEDMSG
    VERILATEDMSG --> MTASKID
    EXECFNP --> SELFP
```

**Threading Architecture and Message Passing**

The `verilated_threads.cpp/h` files implement the threading infrastructure. `VlThreadPool` manages worker threads, and `VlMTaskVertex` represents tasks in a dependency graph for parallel evaluation. Message passing between threads is handled by `VerilatedEvalMsgQueue` and `VerilatedThreadMsgQueue`, ensuring thread-safe communication and synchronization [include/verilated_imp.h:54-177](). `VerilatedMsg` encapsulates the callback to be executed [include/verilated_imp.h:55-81]().

For details, see [Threading and Parallelism](#7.4).

Sources: [include/verilated_imp.h:54-177](), [include/verilated_imp.h:55-81]()

## Timing Runtime

The `verilated_timing.cpp/h` files provide runtime support for SystemVerilog timing controls. This includes `VlCoroutineHandle` for managing coroutines generated from `always_ff` and `always_latch` blocks, `VlDelayScheduler` for `$monitor` and other delayed events, `VlTriggerScheduler` for event-driven scheduling, and `VlForkSync` for `fork/join` synchronization. These components ensure correct event ordering and timing behavior during simulation.

For details, see [Timing Runtime](#7.5).

Sources: [include/verilated.cpp:1-50]()

## VPI Interface

The `verilated_vpi.cpp/h` files implement the IEEE 1364 Verilog Procedural Interface (VPI). This allows external C/C++ code to interact with the Verilated model, querying and setting signal values, registering callbacks, and traversing the design hierarchy. The implementation provides `vpiHandle` objects for accessing simulation elements, such as `VerilatedVpio` [include/verilated_vpi.cpp:92-155](), and supports various VPI functions for introspection and control, including callback registration via `vpi_register_cb` [test_regress/t/t_vpi_var.cpp:180]() and namespace grouping in `VerilatedVpi` [include/verilated_vpi.h:41-70]().

For details, see [VPI Interface](#7.6).

Sources: [include/verilated_vpi.cpp:92-155](), [test_regress/t/t_vpi_var.cpp:180](), [include/verilated_vpi.h:41-70]()

## DPI Interface

The `verilated_dpi.cpp/h` files provide the runtime implementation for the SystemVerilog Direct Programming Interface (DPI). This enables direct calls between SystemVerilog and C/C++ code. It supports both `DPI-C import` (SystemVerilog calling C/C++) and `DPI-C export` (C/C++ calling SystemVerilog) functions, facilitating interoperability between the HDL model and external C/C++ functions.

For details, see [DPI Interface](#7.7).

Sources: [include/verilated.h:1-28]()

## Tracing Infrastructure

The runtime supports multiple trace formats through a unified tracing infrastructure:

```mermaid
graph TB
    subgraph "Trace Base Classes"
        TRACEBASE["VerilatedTraceBaseC"]
        TRACE["VerilatedTrace<T_Trace, T_Buffer>"]
        TRACEBUF["VerilatedTraceBuffer<T_Buffer>"]
    end
    
    subgraph "VCD Implementation"
        VCD["VerilatedVcd"]
        VCDBUF["VerilatedVcdBuffer"]
        VCDFILE["VerilatedVcdFile"]
    end
    
    subgraph "FST Implementation"  
        FST["VerilatedFst"]
        FSTBUF["VerilatedFstBuffer"]
        FSTWRITER["fst::Writer"]
    end
    
    subgraph "Trace Operations"
        DECLARE["decl*() methods"]
        EMIT["emit*() methods"]
        TIMECHANGE["emitTimeChange()"]
        FLUSH["flush()"]
    end
    
    TRACEBASE --> TRACE
    TRACE --> TRACEBUF
    TRACE --> VCD
    TRACE --> FST
    VCD --> VCDBUF
    VCD --> VCDFILE
    FST --> FSTBUF
    FST --> FSTWRITER
    
    TRACE --> DECLARE
    TRACE --> EMIT
    TRACE --> TIMECHANGE
    TRACE --> FLUSH
```

**Tracing System Architecture**

The tracing infrastructure, defined in `verilated_trace.h`, provides a generic framework for waveform dumping. `VerilatedVcdC` and `VerilatedFstC` are concrete implementations for VCD and FST formats, respectively [include/verilated_vcd_c.h:38-158](), [include/verilated_fst_c.h:38-60](). `VerilatedVcd` manages VCD file operations, including opening, writing, and rollover [include/verilated_vcd_c.cpp:78-191](). `VerilatedFst` uses the `fst::Writer` for FST output [include/verilated_fst_c.cpp:75-105](). This system manages trace buffer allocation, signal declaration, and efficient writing of waveform data, often utilizing offload worker threads for asynchronous I/O to minimize simulation performance impact.

For details, see [Tracing Infrastructure](#7.8).

Sources: [include/verilated_vcd_c.h:38-158](), [include/verilated_fst_c.h:38-60](), [include/verilated_vcd_c.cpp:78-191](), [include/verilated_fst_c.cpp:75-105]()

## Coverage Runtime

The `verilated_cov.cpp/h` files implement the runtime support for SystemVerilog functional coverage. `VerilatedCovContext` manages the collection and storage of coverage data, including coverage item registration and counter updates [include/verilated_cov.h:38-142](). `VerilatedCovImp` is the internal implementation class that handles the mapping of coverage items to unique keys and values [include/verilated_cov.cpp:101-181](). This system allows for the generation of coverage reports, providing insights into the tested aspects of the design.

For details, see [Coverage Runtime](#7.9).

Sources: [include/verilated_cov.h:38-142](), [include/verilated_cov.cpp:101-181]()

---

# Page: Core Infrastructure

# Core Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/verilated.cpp](include/verilated.cpp)
- [include/verilated.h](include/verilated.h)
- [include/verilated_cov.cpp](include/verilated_cov.cpp)
- [include/verilated_cov.h](include/verilated_cov.h)
- [include/verilated_dpi.cpp](include/verilated_dpi.cpp)
- [include/verilated_dpi.h](include/verilated_dpi.h)
- [include/verilated_fst_c.cpp](include/verilated_fst_c.cpp)
- [include/verilated_fst_c.h](include/verilated_fst_c.h)
- [include/verilated_imp.h](include/verilated_imp.h)
- [include/verilated_save.cpp](include/verilated_save.cpp)
- [include/verilated_save.h](include/verilated_save.h)
- [include/verilated_sym_props.h](include/verilated_sym_props.h)
- [include/verilated_syms.h](include/verilated_syms.h)
- [include/verilated_trace.h](include/verilated_trace.h)
- [include/verilated_trace_imp.h](include/verilated_trace_imp.h)
- [include/verilated_vcd_c.cpp](include/verilated_vcd_c.cpp)
- [include/verilated_vcd_c.h](include/verilated_vcd_c.h)
- [include/verilated_vpi.cpp](include/verilated_vpi.cpp)
- [include/verilated_vpi.h](include/verilated_vpi.h)
- [include/verilatedos.h](include/verilatedos.h)
- [include/verilatedos_c.h](include/verilatedos_c.h)
- [src/V3EmitCSyms.cpp](src/V3EmitCSyms.cpp)
- [src/V3EmitMkJson.cpp](src/V3EmitMkJson.cpp)
- [src/V3HierBlock.cpp](src/V3HierBlock.cpp)
- [src/V3HierBlock.h](src/V3HierBlock.h)
- [src/V3Os.cpp](src/V3Os.cpp)
- [src/V3Os.h](src/V3Os.h)
- [test_regress/t/t_hier_block_libdir_pkg.py](test_regress/t/t_hier_block_libdir_pkg.py)
- [test_regress/t/t_hier_block_libdir_pkg.v](test_regress/t/t_hier_block_libdir_pkg.v)
- [test_regress/t/t_hier_block_libdir_pkg/blk.v](test_regress/t/t_hier_block_libdir_pkg/blk.v)
- [test_regress/t/t_hier_block_libdir_pkg/blk_param.v](test_regress/t/t_hier_block_libdir_pkg/blk_param.v)
- [test_regress/t/t_hier_block_libdir_pkg/hier.vlt](test_regress/t/t_hier_block_libdir_pkg/hier.vlt)
- [test_regress/t/t_hier_block_libdir_pkg/pkg.vh](test_regress/t/t_hier_block_libdir_pkg/pkg.vh)
- [test_regress/t/t_hier_block_libdir_pkg_cmake.py](test_regress/t/t_hier_block_libdir_pkg_cmake.py)
- [test_regress/t/t_vpi_var.cpp](test_regress/t/t_vpi_var.cpp)
- [test_regress/t/t_vpi_var.v](test_regress/t/t_vpi_var.v)
- [test_regress/t/t_vpi_var2.v](test_regress/t/t_vpi_var2.v)
- [test_regress/t/t_vpi_var3.v](test_regress/t/t_vpi_var3.v)

</details>



This page documents the core runtime infrastructure provided by `verilated.cpp`, `verilated.h`, and `verilatedos.h`. These files define the `Verilated` static class, global state management, assertion and error handling mechanisms, threading primitives, OS and compiler abstractions, pseudo-random number generation, save/restore snapshot facilities, and basic utilities supporting all Verilated models during simulation execution.

For information about the `VerilatedContext` class managing per-simulation-instance state, see [Context and Model Classes](#7.2). For threading and parallelism execution graphs, see [Threading and Parallelism](#7.4).

Sources: `[include/verilated.h:1-30]()`, `[include/verilated.cpp:1-25]()`, `[include/verilatedos.h:1-30]()`

---

## Overview and Code Entity Mapping

The core runtime infrastructure bridges generated C++ simulation models to host operating systems and hardware resources. The following diagram maps conceptual runtime subsystems directly to their implementing classes and functions within `verilated.h`, `verilated.cpp`, and `verilatedos.h`.

```mermaid
graph TB
    subgraph "Code Entity Space: verilated.h / verilated.cpp"
        VER["class Verilated<br/>include/verilated.h:710"]
        MUTEX["class VerilatedMutex<br/>include/verilated.h:204"]
        LOCK["class VerilatedLockGuard<br/>include/verilated.h:233"]
        RNG["class VlRNG<br/>include/verilated.cpp:323"]
        FINISH["vl_finish()<br/>include/verilated.cpp:166"]
        STOP["vl_stop()<br/>include/verilated.cpp:175"]
        PRINT["vl_print_warn_error()<br/>include/verilated.cpp:133"]
    end

    subgraph "OS Abstraction Space: verilatedos.h"
        ATTR["Compiler Macros<br/>VL_ATTR_HOT / VL_LIKELY<br/>include/verilatedos.h:46"]
        TYPES["Packed Types<br/>CData / SData / IData / QData<br/>include/verilatedos.h:360"]
    end

    subgraph "Runtime Consumers"
        MODEL["Generated Model<br/>Vtop.cpp"]
        WRAPPER["User Main Wrapper<br/>main.cpp"]
    end

    MODEL --> VER
    MODEL --> RNG
    MODEL --> MUTEX
    WRAPPER --> VER
    FINISH --> PRINT
    STOP --> PRINT
    MUTEX --> LOCK
```

Sources: `[include/verilated.h:204-247]`, `[include/verilated.h:710-880]`, `[include/verilated.cpp:133-175]`, `[include/verilated.cpp:323-343]`, `[include/verilatedos.h:46-70]`

---

## The Verilated Static Class and Global State

The `Verilated` class ([include/verilated.h:710-880]()) provides a static control interface for simulation parameters, global timekeeping, and context tracking. It is never instantiated; all members and variables are static or thread-local.

### Key Static Methods and State Variables

- `Verilated::debug(int)` / `Verilated::debug()`: Gets or sets the global `s_debug` verbosity level (`[include/verilated.cpp:123]()`).
- `Verilated::threadContextp()`: Retrieves the `VerilatedContext` pointer associated with the executing thread via thread-local storage (`[include/verilated.cpp:128]()`).
- `Verilated::defaultContextp()`: Falls back to `s_lastContextp` when no thread-specific context is active (`[include/verilated.cpp:124]()`).

```mermaid
graph LR
    subgraph "Global State: verilated.cpp"
        SDEBUG["int Verilated::s_debug<br/>include/verilated.cpp:123"]
        SLAST["VerilatedContext* Verilated::s_lastContextp<br/>include/verilated.cpp:124"]
        TLS["thread_local ThreadLocal Verilated::t_s<br/>include/verilated.cpp:128"]
    end

    TLS --> TCTX["t_contextp<br/>Current Context"]
    TLS --> TMTASK["t_mtaskId<br/>Active MTask ID"]
    TLS --> TEOR["t_endOfEvalReqd<br/>End-of-eval counter"]
```

Sources: `[include/verilated.h:710-880]`, `[include/verilated.cpp:123-129]`

---

## Assertion, Error Handling, and System Tasks

Verilator implements runtime error handling to process SystemVerilog assertions, `$finish`, `$stop`, and `$fatal` system tasks.

### Core Error Functions and Overrides

User code or test harnesses can override default behavior by defining preprocessor macros such as `VL_USER_FINISH`, `VL_USER_STOP`, or `VL_USER_FATAL` before including `verilated.h`. 

- `vl_finish(const char* filename, int linenum, const char* hier)`: Prints a standard finish message and sets the finish flag on the thread's context (`[include/verilated.cpp:165-172]()`).
- `vl_stop(const char* filename, int linenum, const char* hier)`: Triggers simulation halt, setting error and finish states (`[include/verilated.cpp:174-183]()`).
- `vl_print_warn_error(...)`: Formats warning and error strings with source locations and error codes (`[include/verilated.cpp:133-158]()`).

### Multi-Threaded Message Queuing

In multi-threaded simulations (`--threads`), worker threads offload error reporting and notifications to thread-safe message queues (`VerilatedEvalMsgQueue` and `VerilatedThreadMsgQueue`) to prevent race conditions during parallel evaluation.

```mermaid
graph TB
    subgraph "Worker Thread Execution"
        WORKER["Worker Thread<br/>include/verilated_imp.h:138"]
        TMQ["VerilatedThreadMsgQueue::post()<br/>include/verilated_imp.h:158"]
    end

    subgraph "Queue Synchronization"
        EMQ["VerilatedEvalMsgQueue<br/>include/verilated_imp.h:86"]
        MUTEX["VerilatedMutex m_mutex<br/>include/verilated_imp.h:91"]
    end

    subgraph "Main Thread Consumption"
        MAIN["Main Eval Loop<br/>VerilatedEvalMsgQueue::process()<br/>include/verilated_imp.h:113"]
        FINISH["vl_finish() / vl_fatal()<br/>include/verilated.cpp:166"]
    end

    WORKER --> TMQ
    TMQ --> EMQ
    EMQ --> MUTEX
    EMQ --> MAIN
    MAIN --> FINISH
```

Sources: `[include/verilated.cpp:133-250]`, `[include/verilated_imp.h:54-177]`

---

## Threading Infrastructure and Synchronization

Verilator provides synchronization primitives designed for low-overhead multi-threaded simulation models.

### Synchronization Primitives (`VerilatedMutex` and `VerilatedLockGuard`)

- `VerilatedMutex` ([include/verilated.h:204-230]()): Wraps `std::mutex` with a spin-lock optimization (`VL_LOCK_SPINS`) that attempts `try_lock()` before yielding to the operating system scheduler.
- `VerilatedLockGuard` ([include/verilated.h:233-247]()): Implements an RAII lock acquisition and release guard matching `std::lock_guard`.

```mermaid
graph TB
    subgraph "Code Entity Space: Synchronization"
        MUTEX["class VerilatedMutex<br/>include/verilated.h:204"]
        LOCK["class VerilatedLockGuard<br/>include/verilated.h:233"]
        STDMTX["std::mutex m_mutex<br/>include/verilated.h:206"]
        ANNOTATE["Thread Safety Macros<br/>VL_REQUIRES / VL_GUARDED_BY<br/>include/verilatedos.h:141"]
    end

    LOCK --> MUTEX
    MUTEX --> STDMTX
    ANNOTATE -.->|enforces| MUTEX
```

Sources: `[include/verilated.h:204-247]`, `[include/verilatedos.h:84-153]`

---

## Random Number Generation (`VlRNG`)

Verilator implements the Xoroshiro128** pseudo-random number generator algorithm to support SystemVerilog `$random`, `$urandom`, and object/signal random reset sequences.

### Implementation Classes

- `VlRNG` ([include/verilated.cpp:323-360]()): Manages the 128-bit internal state array (`std::array<uint64_t, 2>`) and implements 64-bit random number extraction (`rand64()`).
- `VlRNG::vl_thread_rng()` ([include/verilated.cpp:425-437]()): Returns a thread-local singleton generator instance, synchronized against global seed epoch changes.
- Scoped Random Reset (`VL_SCOPED_RAND_RESET_I`): Combines global seeds with module scope hashes for deterministic initialization ([include/verilated.cpp:465-544]()).

Sources: `[include/verilated.cpp:323-544]`

---

## Save and Restore Mechanism

Verilator supports checkpointing simulation state through `verilated_save.cpp` and `verilated_save.h`. 

- `VerilatedDeserialize` and `VerilatedSerialize` ([include/verilated_save.h:1-50]()): Provide binary streams to dump and restore model state variables, memory arrays, and time structures to disk files.
- Operates on symbol table registrations to automatically traverse active hierarchy scopes without requiring manual serialization code generation for each model.

Sources: `[include/verilated_save.h:1-80]`, `[include/verilated_save.cpp:1-100]`

---

## Platform Abstraction and Utilities

`verilatedos.h` and `verilated.cpp` provide uniform cross-platform types and compiler hints.

### Compiler Pragmas and Attributes

- Optimization Attributes: `VL_ATTR_HOT`, `VL_ATTR_COLD`, `VL_ATTR_ALWINLINE` (`[include/verilatedos.h:47-50]()`).
- Branch Predictors: `VL_LIKELY(x)` and `VL_UNLIKELY(x)` mapping to `__builtin_expect` (`[include/verilatedos.h:66-67]()`).
- Packed Integer Types: `CData` (`uint8_t`), `SData` (`uint16_t`), `IData` (`uint32_t`), `QData` (`uint64_t`), and `EData` (`uint32_t`) (`[include/verilated.h:122-126]()`).

### Debug and Formatting Utilities

- `VL_DBG_MSGF()`: Unbuffered thread-safe debug printing with thread identifiers (`[include/verilated.cpp:271-290]()`).
- `_vl_string_vprintf()`: Allocates and formats `std::string` outputs via `va_list` wrapper routines (`[include/verilated.cpp:256-269]()`).

Sources: `[include/verilated.h:117-134]`, `[include/verilated.cpp:256-308]`, `[include/verilatedos.h:40-100]`

---

# Page: Context and Model Classes

# Context and Model Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/make_hello_c/sim_main.cpp](examples/make_hello_c/sim_main.cpp)
- [examples/make_hello_sc/sc_main.cpp](examples/make_hello_sc/sc_main.cpp)
- [examples/make_protect_lib/sim_main.cpp](examples/make_protect_lib/sim_main.cpp)
- [examples/make_tracing_c/sim_main.cpp](examples/make_tracing_c/sim_main.cpp)
- [examples/make_tracing_sc/sc_main.cpp](examples/make_tracing_sc/sc_main.cpp)
- [include/verilated.cpp](include/verilated.cpp)
- [include/verilated.h](include/verilated.h)
- [include/verilated_cov.cpp](include/verilated_cov.cpp)
- [include/verilated_cov.h](include/verilated_cov.h)
- [include/verilated_dpi.cpp](include/verilated_dpi.cpp)
- [include/verilated_dpi.h](include/verilated_dpi.h)
- [include/verilated_fst_c.cpp](include/verilated_fst_c.cpp)
- [include/verilated_fst_c.h](include/verilated_fst_c.h)
- [include/verilated_imp.h](include/verilated_imp.h)
- [include/verilated_save.cpp](include/verilated_save.cpp)
- [include/verilated_save.h](include/verilated_save.h)
- [include/verilated_sym_props.h](include/verilated_sym_props.h)
- [include/verilated_syms.h](include/verilated_syms.h)
- [include/verilated_trace.h](include/verilated_trace.h)
- [include/verilated_trace_imp.h](include/verilated_trace_imp.h)
- [include/verilated_vcd_c.cpp](include/verilated_vcd_c.cpp)
- [include/verilated_vcd_c.h](include/verilated_vcd_c.h)
- [include/verilated_vpi.cpp](include/verilated_vpi.cpp)
- [include/verilated_vpi.h](include/verilated_vpi.h)
- [include/verilatedos.h](include/verilatedos.h)
- [include/verilatedos_c.h](include/verilatedos_c.h)
- [src/V3EmitCSyms.cpp](src/V3EmitCSyms.cpp)
- [test_regress/t/t_timescale_parse.cpp](test_regress/t/t_timescale_parse.cpp)
- [test_regress/t/t_vpi_var.cpp](test_regress/t/t_vpi_var.cpp)
- [test_regress/t/t_vpi_var.v](test_regress/t/t_vpi_var.v)
- [test_regress/t/t_vpi_var2.v](test_regress/t/t_vpi_var2.v)
- [test_regress/t/t_vpi_var3.v](test_regress/t/t_vpi_var3.v)
- [test_regress/t/t_wrapper_reuse_context_bad.cpp](test_regress/t/t_wrapper_reuse_context_bad.cpp)
- [test_regress/t/t_wrapper_reuse_context_bad.out](test_regress/t/t_wrapper_reuse_context_bad.out)
- [test_regress/t/t_wrapper_reuse_context_bad.v](test_regress/t/t_wrapper_reuse_context_bad.v)

</details>



## Purpose and Scope

This document describes the core runtime classes that provide simulation state management and model infrastructure in Verilated code. It covers `VerilatedContext`, `VerilatedModel`, `VerilatedSyms`, and `VerilatedScope`. These classes form the foundation for runtime model execution and introspection, and are wired together by generated symbol tables.

This page focuses on the data structures and management classes. For execution flow and evaluation, see page 5.1. For threading infrastructure, see page 7.4. For VPI/DPI runtime details, see pages 7.6 and 7.7.

---

## Overview: Runtime Class Hierarchy

Verilator's runtime infrastructure is organized around four key classes that manage simulation state, model instances, and design hierarchy:

-   **`VerilatedContext`**: Contains shared simulation state (time, random seeds, error flags, threading configuration). Multiple models can share a single context.
-   **`VerilatedModel`**: Base class for all generated top-level models. Each model has a reference to its `VerilatedContext`.
-   **`VerilatedSyms`**: Symbol table that each generated model has. Contains pointers to `VerilatedContext` and manages scope information.
-   **`VerilatedScope`**: Represents a single scope (module instance) in the design hierarchy. Used for VPI access and internal bookkeeping.

### Diagram: Runtime Class Relationships

```mermaid
classDiagram
    class VerilatedContext {
        +uint64_t m_s.m_time
        +int m_s.m_randSeed
        +bool m_s.m_gotFinish
        +VerilatedMutex m_mutex
        +time() uint64_t
        +timeInc(uint64_t)
        +randSeed() int
        +gotFinish() bool
    }

    class VerilatedModel {
        -VerilatedContext& m_context
        +contextp() VerilatedContext*
        +hierName() const char*
        +modelName() const char*
        +threads() unsigned
    }

    class VerilatedSyms {
        +VerilatedContext* _vm_contextp__
        +VerilatedEvalMsgQueue* __Vm_evalMsgQp
        +name() const char*
    }

    class GeneratedModel {
        +eval()
        +final()
        +VerilatedSyms __VlSymsp
    }

    class VerilatedScope {
        -const char* m_namep
        -VerilatedVar* m_varsp
        -VerilatedFunc* m_funcsp
        +name() const char*
        +varFind(name) VerilatedVar*
        +varInsert(var)
    }

    VerilatedModel <|-- GeneratedModel
    VerilatedModel --> VerilatedContext : references
    GeneratedModel --> VerilatedSyms : contains
    VerilatedSyms --> VerilatedContext : points to
    VerilatedSyms --> VerilatedEvalMsgQueue : points to
    VerilatedSyms --> VerilatedScope : manages multiple
```

Sources:
- [include/verilated.h:287-313]()
- [include/verilated.h:348-685]()
- [include/verilated.h:691-702]()
- [include/verilated.h:708-783]()
- [src/V3EmitCSyms.cpp:39-106]()
- [src/V3EmitCSyms.cpp:408-581]()

---

## VerilatedContext: Simulation State Management

`VerilatedContext` is the central repository for simulation state shared across all models in a simulation. Each model points to a context, and multiple models can share the same context if they are part of the same simulation.

### Key Responsibilities

1.  **Time Management**: Tracks current simulation time in units of `timeprecision()`.
2.  **Random Number Generation**: Manages random seeds and RNG state.
3.  **Error and Finish State**: Tracks `$finish`, `$stop`, and error conditions.
4.  **Configuration**: Stores settings like assertion enable, quiet mode, error limits.
5.  **Threading**: Manages thread pool and parallel execution resources.
6.  **File I/O**: Maintains file descriptor table for Verilog file operations.

### Structure and Members

The context maintains a serialized structure `m_s` (of type `VerilatedContext::Serialized`) that contains fast-path simulation state:

| Member             | Type                      | Purpose                                     |
| :----------------- | :------------------------ | :------------------------------------------ |
| `m_time`           | `uint64_t`                | Current simulation time (unscaled)          |
| `m_assertOn`       | `std::atomic<uint32_t>`   | Bitmask of enabled assertion types          |
| `m_calcUnusedSigs` | `bool`                    | Whether to calculate unused signals (for tracing) |
| `m_fatalOnError`   | `bool`                    | Whether to call `vl_fatal` on `$stop`       |
| `m_gotError`       | `bool`                    | Set true when error occurs                  |
| `m_gotFinish`      | `bool`                    | Set true when `$finish` called              |
| `m_randSeed`       | `int`                     | Random seed for `$random`                   |
| `m_randReset`      | `int`                     | Random reset mode (0=zeros, 1=ones, 2=random) |

### Diagram: VerilatedContext State and Accessors

```mermaid
graph TD
    UserCode["User Code"]
    VContext["VerilatedContext"]
    SerializedState["m_s (Serialized struct)"]
    Time["m_time"]
    RandSeed["m_randSeed"]
    GotFinish["m_gotFinish"]
    AssertOn["m_assertOn"]
    ThreadPool["m_threadPool"]
    FdTable["m_fdps (file descriptors)"]

    UserCode -->|"contextp()->time()"| VContext
    UserCode -->|"contextp()->timeInc()"| VContext
    UserCode -->|"contextp()->randSeed()"| VContext
    UserCode -->|"contextp()->gotFinish()"| VContext

    VContext --> SerializedState
    SerializedState --> Time
    SerializedState --> RandSeed
    SerializedState --> GotFinish
    SerializedState --> AssertOn
    VContext --> ThreadPool
    VContext --> FdTable
```

Sources:
- [include/verilated.h:348-685]()
- [include/verilated.cpp:109-115]()
- [include/verilated.cpp:152-223]()
- [include/verilated_imp.h:196-253]()

### Time Management

Simulation time is managed through these methods:

```cpp
// Get current simulation time (in units of timeprecision)
uint64_t time() const VL_MT_SAFE; // [include/verilated.h:557]()

// Set simulation time
void time(uint64_t value) VL_MT_SAFE; // [include/verilated.h:560]()

// Increment simulation time
void timeInc(uint64_t add) VL_MT_UNSAFE; // [include/verilated.h:563]()

// Get/set time unit and precision
int timeunit() const VL_MT_SAFE;        // Returns power-of-ten // [include/verilated.h:566]()
void timeunit(int value) VL_MT_SAFE; // [include/verilated.h:567]()
int timeprecision() const VL_MT_SAFE; // [include/verilated.h:570]()
void timeprecision(int value) VL_MT_SAFE; // [include/verilated.h:571]()
```

The time value is stored in `m_s.m_time` [include/verilated_imp.h:200]() and accessed lock-free for performance. Time units and precision are stored as power-of-ten values (e.g., -9 for nanoseconds).

Sources:
- [include/verilated.h:557-595]()
- [include/verilated.cpp:1066-1122]()
- [include/verilated_imp.h:200]()

### Random Number Generation

The context manages random seeding and RNG state:

```cpp
// Get/set random seed (0 = seed automatically)
int randSeed() const VL_MT_SAFE; // [include/verilated.h:537]()
void randSeed(int val) VL_MT_SAFE; // [include/verilated.h:538]()

// Get/set random reset mode
int randReset() VL_MT_SAFE;  // 0=zeros, 1=ones, 2=random // [include/verilated.h:541]()
void randReset(int val) VL_MT_SAFE; // [include/verilated.h:542]()
```

When `randSeed()` is called, it updates an epoch counter that causes all threads to reseed their thread-local RNGs on next use. This is implemented through `VerilatedContextImp::randSeedEpoch()` [include/verilated.cpp:313-320]().

Sources:
- [include/verilated.h:537-547]()
- [include/verilated.cpp:313-437]()
- [include/verilated.cpp:1193-1240]()
- [include/verilated_imp.h:242-243]()

### Error and Finish State

The context tracks error and finish conditions:

```cpp
// Check if $finish or $stop was called
bool gotFinish() const VL_MT_SAFE; // [include/verilated.h:507]()
void gotFinish(bool flag) VL_MT_SAFE; // [include/verilated.h:508]()

// Check if error occurred
bool gotError() const VL_MT_SAFE; // [include/verilated.h:511]()
void gotError(bool flag) VL_MT_SAFE; // [include/verilated.h:512]()

// Error count and limit
int errorCount() const VL_MT_SAFE; // [include/verilated.h:515]()
void errorCountInc() VL_MT_SAFE; // [include/verilated.h:516]()
int errorLimit() const VL_MT_SAFE; // [include/verilated.h:519]()
```

These are used by `vl_finish()` [include/verilated.cpp:166-171](), `vl_stop()` [include/verilated.cpp:175-183](), and `vl_fatal()` to coordinate simulation termination.

Sources:
- [include/verilated.h:507-532]()
- [include/verilated.cpp:152-223]()
- [include/verilated.cpp:1173-1192]()

---

## VerilatedModel: Base Class for Generated Models

`VerilatedModel` is the abstract base class for all Verilator-generated top-level model classes. It provides the common interface and context management.

### Key Features

1.  **Context Association**: Each model stores a reference to its `VerilatedContext`.
2.  **Model Identification**: Virtual methods provide model name and hierarchy name.
3.  **Threading Configuration**: Reports thread-level parallelism the model was compiled with.

### Interface

```cpp
class VerilatedModel {
protected:
    VerilatedContext& m_context;  // Context this model belongs to // [include/verilated.h:290]()

    explicit VerilatedModel(VerilatedContext& context); // [include/verilated.h:292]()
    virtual ~VerilatedModel() = default; // [include/verilated.h:293]()

public:
    // Get the context this model belongs to
    VerilatedContext* contextp() const VL_MT_SAFE; // [include/verilated.h:297]()

    // Virtual interface implemented by generated model
    virtual const char* hierName() const = 0;    // e.g., "TOP" // [include/verilated.h:300]()
    virtual const char* modelName() const = 0;   // e.g., "Vtop" // [include/verilated.h:301]()
    virtual unsigned threads() const = 0;        // Number of threads // [include/verilated.h:302]()
};
```

Generated models inherit from `VerilatedModel` and implement the virtual methods. For example, a model named `top` generates class `Vtop`:

```cpp
class Vtop final : public VerilatedModel {
public:
    const char* hierName() const override { return "TOP"; }
    const char* modelName() const override { return "Vtop"; }
    unsigned threads() const override { return 1; }  // Or configured value

    // Model-specific eval and access methods
    void eval();
    void final();
    // ... signal accessors ...
};
```

Sources:
- [include/verilated.h:287-313]()
- [include/verilated.cpp:1334-1344]()
- [src/V3EmitCSyms.cpp:408-581]()

### Model Construction and Context Binding

When a model is constructed, it registers itself with the context through `VerilatedContext::addModel()` [include/verilated.cpp:1456](). This allows the context to:
- Initialize thread pools if needed
- Track all models for coordinated operations (like tracing)
- Manage model-specific resources

Sources:
- [include/verilated.cpp:1334-1344]()
- [include/verilated.cpp:1456-1520]()

---

## VerilatedSyms: Symbol Table Management

`VerilatedSyms` is the base class for the symbol table that each generated model contains. The generated model creates a concrete subclass (e.g., `Vtop__Syms`) that holds all module instances, scopes, and shared state.

### Structure

```cpp
class VerilatedSyms {
public:
    // Pointer to the context for this model
    VerilatedContext* const _vm_contextp__; // [include/verilated.h:694]()

    // Message queue for multi-threaded eval coordination
    VerilatedEvalMsgQueue* __Vm_evalMsgQp; // [include/verilated.h:697]()

    explicit VerilatedSyms(VerilatedContext* contextp); // [include/verilated.h:699]()
    virtual ~VerilatedSyms(); // [include/verilated.h:700]()

    // Return name of top-level module
    virtual const char* name() const = 0; // [include/verilated.h:702]()
};
```

The generated symbol class contains:
- Instances of all module classes in the design
- Coverage arrays (if coverage enabled)
- Trace state (if tracing enabled)
- Scope pointers for VPI access
- Thread pool and profiler pointers (if multithreading enabled)

### Diagram: Generated Symbol Table Structure

```mermaid
graph TD
    Model["Vtop (generated model)"]
    Syms["Vtop__Syms (generated symbols)"]
    Context["VerilatedContext*"]
    EvalMsgQ["VerilatedEvalMsgQueue*"]
    TopModule["Module instance: TOP"]
    SubModule["Module instance: TOP.submodule"]
    Scopes["VerilatedScope* array"]
    Coverage["Coverage counters"]
    ThreadPool["VlThreadPool*"]

    Model -->|"contains __VlSymsp"| Syms
    Syms --> Context
    Syms --> EvalMsgQ
    Syms --> TopModule
    Syms --> SubModule
    Syms --> Scopes
    Syms --> Coverage
    Syms --> ThreadPool
```

Sources:
- [include/verilated.h:691-702]()
- [include/verilated.cpp:2075-2094]()
- [src/V3EmitCSyms.cpp:408-581]()

### Generated Symbol Class Example

The emitter generates a symbol class that looks like:

```cpp
class Vtop__Syms final : public VerilatedSyms {
public:
    Vtop* const __Vm_modelp;  // Pointer to model

    // Module instances
    Vtop_module1 TOP__DOT__module1;
    Vtop_module2 TOP__DOT__module2;

    // Coverage (if enabled)
    uint32_t __Vcoverage[NUM_BINS];

    // Scopes for VPI
    VerilatedScope* __Vscopep_TOP;
    VerilatedScope* __Vscopep_TOP__DOT__module1;

    // Thread pool (if multithreading)
    VlThreadPool* __Vm_threadPoolp;

    // Constructor
    Vtop__Syms(VerilatedContext* contextp, const char* namep, Vtop* modelp);
    ~Vtop__Syms();

    const char* name() const { return TOP.vlNamep; }
};
```

Sources:
- [src/V3EmitCSyms.cpp:408-581]()

---

## VerilatedScope: Hierarchy and Variable Access

`VerilatedScope` represents a single scope (module instance, function, or block) in the design hierarchy. Scopes are used for:
- VPI access to design hierarchy and signals
- DPI context identification
- Internal organization of variables and functions

### Structure

```cpp
class VerilatedScope {
private:
    const char* m_namep;          // Scope name (e.g., "TOP.cpu.alu") // [include/verilated.h:710]()
    const char* m_identifierp;    // Last component (e.g., "alu") // [include/verilated.h:711]()
    const char* m_defnamep;       // Definition name (module type name) // [include/verilated.h:712]()
    Type m_type;                  // SCOPE_MODULE, SCOPE_OTHER, SCOPE_PACKAGE // [include/verilated.h:713]()
    VerilatedVar* m_varsp;        // Linked list of variables // [include/verilated.h:714]()
    VerilatedFunc* m_funcsp;      // Linked list of functions // [include/verilated.h:715]()

public:
    enum Type : uint8_t { // [include/verilated.h:718]()
        SCOPE_MODULE,   // Module instance // [include/verilated.h:719]()
        SCOPE_OTHER,    // Other scope (block, function, etc.) // [include/verilated.h:720]()
        SCOPE_PACKAGE   // Package scope // [include/verilated.h:721]()
    };

    const char* name() const;         // Full hierarchical name // [include/verilated.h:724]()
    const char* identifier() const;   // Last component of name // [include/verilated.h:725]()
    const char* defname() const;      // Module/class definition name // [include/verilated.h:726]()
    Type type() const; // [include/verilated.h:727]()

    // Variable access
    VerilatedVar* varFind(const char* namep) const; // [include/verilated.h:730]()
    void varInsert(VerilatedVar* varp); // [include/verilated.h:731]()

    // Function access
    VerilatedFunc* funcFind(const char* namep) const; // [include/verilated.h:734]()
    void funcInsert(VerilatedFunc* funcp); // [include/verilated.h:735]()
};
```

Sources:
- [include/verilated.h:708-783]()
- [include/verilated.cpp:2095-2171]()

### Scope Hierarchy Example

For a design with hierarchy:
```
TOP
  └── cpu
       ├── alu
       └── regs
```

Verilator creates scopes:
- `"TOP"` (SCOPE_MODULE, defname="top")
- `"TOP.cpu"` (SCOPE_MODULE, defname="cpu")
- `"TOP.cpu.alu"` (SCOPE_MODULE, defname="alu")
- `"TOP.cpu.regs"` (SCOPE_MODULE, defname="regs")

These scopes are stored in the symbol table and registered with `VerilatedContext::scopeInsert()` [include/verilated.cpp:1523]() for VPI access.

### Diagram: Scope Registration and Access

```mermaid
graph TD
    Syms["Vtop__Syms"]
    ScopeTop["VerilatedScope TOP"]
    ScopeCpu["VerilatedScope TOP.cpu"]
    ScopeAlu["VerilatedScope TOP.cpu.alu"]
    Context["VerilatedContext"]
    ScopeMap["m_nameMap (scope name map)"]
    VarList["VerilatedVar list"]
    FuncList["VerilatedFunc list"]

    Syms --> ScopeTop
    Syms --> ScopeCpu
    Syms --> ScopeAlu

    ScopeTop -->|"scopeInsert()"| Context
    ScopeCpu -->|"scopeInsert()"| Context
    ScopeAlu -->|"scopeInsert()"| Context

    Context --> ScopeMap
    subgraph "VerilatedContextImp"
        ScopeMap
    end

    ScopeTop --> VarList
    ScopeTop --> FuncList

    ScopeCpu --> VarList
    ScopeAlu --> VarList
```

Sources:
- [include/verilated.cpp:1523]()
- [include/verilated.cpp:2095-2171]()
- [include/verilated_imp.h:196-210]()
- [src/V3EmitCSyms.cpp:39-406]()

### Variable and Function Registration

Within each scope, variables and functions are registered using `VerilatedVar` and `VerilatedFunc` objects. These contain metadata needed for VPI access:

**`VerilatedVar`** describes a variable:
- Name, data type, bit width
- Pointer to the actual data
- Flags (direction, signed, etc.)
- Array dimensions and ranges

The `VlVarTableEntry` struct [include/verilated.h:172-185]() is used to efficiently pass variable metadata from the generated code to `VerilatedScope::varsInsertFromTable()` [include/verilated.cpp:2140-2171]() during initialization. This table-driven approach replaces individual `varInsert()` calls, improving compilation speed for large designs.

**`VerilatedFunc`** describes a function:
- Name and function pointer
- Used for DPI exports

Sources:
- [include/verilated.h:135-187]()
- [include/verilated.h:785-889]()
- [include/verilated.cpp:2140-2171]()
- [include/verilated_vpi.cpp:172-263]()
- [include/verilated_vpi.cpp:331-358]()
- [src/V3EmitCSyms.cpp:103-105]()

---

## Putting It Together: Typical Usage Flow

The following diagram shows how user code interacts with these classes during simulation:

### Diagram: Typical Simulation Setup and Execution

```mermaid
sequenceDiagram
    participant User as User Code
    participant Ctx as VerilatedContext
    participant Model as Vtop (VerilatedModel)
    participant Syms as Vtop__Syms (VerilatedSyms)
    participant Scope as VerilatedScope

    User->>Ctx: new VerilatedContext()
    User->>Model: new Vtop(contextp)
    Model->>Ctx: addModel(this)
    Model->>Syms: new Vtop__Syms(contextp, ...)
    Syms->>Ctx: Store _vm_contextp__ = contextp
    Syms->>Scope: Create and register scopes
    Scope->>Ctx: scopeInsert(this)

    Note over User,Scope: Simulation execution

    User->>Model: eval()
    Model->>Syms: Access module instances
    Model->>Ctx: time() for timing checks

    User->>Ctx: timeInc(1)
    User->>Model: eval()

    User->>Ctx: gotFinish() check

    Note over User,Scope: VPI access (if needed)

    User->>Ctx: scopeFind("TOP.cpu.alu")
    Ctx->>Scope: Return scope pointer
    User->>Scope: varFind("result")
```

Sources:
- [include/verilated.h:287-685]()
- [include/verilated.cpp:1334-1520]()

### Typical User Code

```cpp
// Create context
VerilatedContext* contextp = new VerilatedContext; // [examples/make_hello_c/sim_main.cpp:29]()
contextp->randReset(2);  // Random initial values // [examples/make_hello_c/sim_main.cpp:30]()
contextp->timeunit(-9);  // 1ns time unit // [examples/make_hello_c/sim_main.cpp:31]()

// Create model
Vtop* top = new Vtop{contextp}; // Example generated model // [examples/make_hello_c/sim_main.cpp:34]()

// Simulation loop
while (!contextp->gotFinish()) { // [examples/make_hello_c/sim_main.cpp:37]()
    top->clk = 0; // [examples/make_hello_c/sim_main.cpp:38]()
    top->eval(); // [examples/make_hello_c/sim_main.cpp:39]()

    contextp->timeInc(5);  // Half clock period // [examples/make_hello_c/sim_main.cpp:41]()

    top->clk = 1; // [examples/make_hello_c/sim_main.cpp:43]()
    top->eval(); // [examples/make_hello_c/sim_main.cpp:44]()

    contextp->timeInc(5);  // Half clock period // [examples/make_hello_c/sim_main.cpp:46]()
}

// Cleanup
top->final(); // [examples/make_hello_c/sim_main.cpp:46]()
delete top; // [examples/make_hello_c/sim_main.cpp:46]()
delete contextp; // [examples/make_hello_c/sim_main.cpp:46]()
```

Sources:
- [include/verilated.h:348-685]()
- [examples/make_hello_c/sim_main.cpp:29-46]()

---

## Summary Table: Simulation Execution Responsibilities

| Responsibility                | Code Entity / Mechanism         | Notes                                 |
| :---------------------------- | :------------------------------ | :------------------------------------ |
| User entry point              | `eval_step()`                   | Called by user/testbench              |
| Static/initial evaluation     | `_eval_static()`, `_eval_initial()` | One-time setup                        |
| Combinational settle          | `_eval_settle()`                | Iterates until stable                 |
| Main event loop               | `_eval()`, `_eval_act()`, `_eval_nba()` | Handles event-driven logic            |
| NBA scheduling                | NBA queue, `_eval_nba()`        | Ensures correct NBA semantics         |
| Time management               | `VerilatedContext::time()`      | User advances time as needed          |
| Suspendable processes         | Coroutine transformation        | For timing/event controls             |

Sources:
- [include/verilated.h:283-682]()
- [include/verilated_imp.h:50-177]()
- [test_regress/t/t_vpi_var.cpp:126-227]()

---

## Additional Notes

-   The simulation execution flow is tightly coupled to the code generated by Verilator's backend, especially the scheduling and timing passes.
-   The runtime library (`verilated.cpp`, `verilated.h`) provides the infrastructure for context management, time, and error handling.
-   For multi-threaded simulation, see section 7.4.
-   For VPI/DPI callback integration, see sections 7.6 and 7.7.

Sources:
- [include/verilated.h]()
- [include/verilated.cpp]()
- [include/verilated_imp.h]()
- [include/verilatedos.h]()
- [include/verilated_vpi.h]()
- [include/verilated_vpi.cpp]()
- [include/verilated_dpi.h]()
- [include/verilated_dpi.cpp]()
- [include/verilated_cov.h]()
- [include/verilated_cov.cpp]()
- [include/verilated_sym_props.h]()
- [include/verilated_syms.h]()
- [include/verilated_trace.h]()
- [include/verilated_trace_imp.h]()
- [include/verilated_vcd_c.h]()
- [include/verilated_vcd_c.cpp]()
- [include/verilated_fst_c.h]()
- [include/verilated_fst_c.cpp]()
- [src/V3EmitCSyms.cpp]()
- [test_regress/t/t_vpi_var.cpp]()
- [examples/make_hello_c/sim_main.cpp]()

---

# Page: Data Types

# Data Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Changes](Changes)
- [include/verilated_funcs.h](include/verilated_funcs.h)
- [include/verilated_types.h](include/verilated_types.h)
- [src/V3Ast.cpp](src/V3Ast.cpp)
- [src/V3Ast.h](src/V3Ast.h)
- [src/V3AstNodeDType.h](src/V3AstNodeDType.h)
- [src/V3AstNodeExpr.h](src/V3AstNodeExpr.h)
- [src/V3AstNodeOther.h](src/V3AstNodeOther.h)
- [src/V3AstNodes.cpp](src/V3AstNodes.cpp)
- [src/V3Const.cpp](src/V3Const.cpp)
- [src/V3EmitCFunc.cpp](src/V3EmitCFunc.cpp)
- [src/V3EmitCFunc.h](src/V3EmitCFunc.h)
- [src/V3LinkDot.cpp](src/V3LinkDot.cpp)
- [src/V3LinkParse.cpp](src/V3LinkParse.cpp)
- [src/V3Number.cpp](src/V3Number.cpp)
- [src/V3Number.h](src/V3Number.h)
- [src/V3Param.cpp](src/V3Param.cpp)
- [src/V3ParseImp.cpp](src/V3ParseImp.cpp)
- [src/V3ParseImp.h](src/V3ParseImp.h)
- [src/V3SymTable.h](src/V3SymTable.h)
- [src/V3Task.cpp](src/V3Task.cpp)
- [src/V3Width.cpp](src/V3Width.cpp)
- [src/verilog.l](src/verilog.l)
- [src/verilog.y](src/verilog.y)
- [test_regress/t/t_array_method.v](test_regress/t/t_array_method.v)
- [test_regress/t/t_assoc_method.v](test_regress/t/t_assoc_method.v)
- [test_regress/t/t_assoc_wildcard_method.v](test_regress/t/t_assoc_wildcard_method.v)
- [test_regress/t/t_dynarray.v](test_regress/t/t_dynarray.v)
- [test_regress/t/t_dynarray_method.v](test_regress/t/t_dynarray_method.v)
- [test_regress/t/t_queue.v](test_regress/t/t_queue.v)
- [test_regress/t/t_queue_concat_assign.v](test_regress/t/t_queue_concat_assign.v)
- [test_regress/t/t_queue_method.v](test_regress/t/t_queue_method.v)
- [test_regress/t/t_queue_slice.v](test_regress/t/t_queue_slice.v)
- [test_regress/t/t_stream_bad.out](test_regress/t/t_stream_bad.out)
- [test_regress/t/t_stream_bad.v](test_regress/t/t_stream_bad.v)
- [test_regress/t/t_stream_bitqueue.py](test_regress/t/t_stream_bitqueue.py)
- [test_regress/t/t_stream_bitqueue.v](test_regress/t/t_stream_bitqueue.v)
- [test_regress/t/t_stream_bitqueue_wide.py](test_regress/t/t_stream_bitqueue_wide.py)
- [test_regress/t/t_stream_bitqueue_wide.v](test_regress/t/t_stream_bitqueue_wide.v)
- [test_regress/t/t_stream_crc_example.v](test_regress/t/t_stream_crc_example.v)
- [test_regress/t/t_stream_dynamic.v](test_regress/t/t_stream_dynamic.v)
- [test_regress/t/t_stream_integer_type.v](test_regress/t/t_stream_integer_type.v)
- [test_regress/t/t_stream_unpack.v](test_regress/t/t_stream_unpack.v)

</details>



## Purpose and Scope

This page documents the C++ runtime data type classes defined in `include/verilated_types.h` and helper functions in `include/verilated_funcs.h` that represent SystemVerilog data types in generated C++ code. These types provide the runtime implementation of SystemVerilog's rich type system, including wide bit vectors, dynamic arrays, queues, associative arrays, random number generation, processes, and events.

For compile-time number representation during Verilator's analysis phases, see [Number Representation](#2.4). For the overall runtime infrastructure that uses these types, see [Core Infrastructure](#7.1) and [Context and Model Classes](#7.2). For the compiler transformation that generates constrained randomization code using these types, see [Constrained Randomization](#5.3).

Sources: [include/verilated_types.h:1-1100](), [include/verilated_funcs.h:1-300]()

## Architecture Overview

The runtime type system maps SystemVerilog constructs to efficient C++ implementations:

```mermaid
graph TB
    subgraph "SystemVerilog_Types"
        SV_LOGIC["logic [N:0]<br/>bit [N:0]"]
        SV_QUEUE["queue<br/>dynamic array"]
        SV_ASSOC["associative array"]
        SV_UNPACK["unpacked array"]
        SV_EVENT["event"]
        SV_PROCESS["process"]
        SV_RAND["rand/randc"]
    end
    
    subgraph "CPP_Runtime_Types"
        BASIC["CData/SData/IData/QData<br/>1-64 bits"]
        VLWIDE["VlWide<N_Words><br/>65+ bits"]
        VLQUEUE["VlQueue<T_Value, N_MaxSize>"]
        VLASSOC["VlAssocArray<T_Key, T_Value>"]
        VLUNPACK["VlUnpacked<T_Value, N_Depth>"]
        VLEVENT["VlEvent<br/>VlAssignableEvent"]
        VLPROCESS["VlProcess<br/>VlProcessRef"]
        VLRNG["VlRNG"]
        VLRANDC["VlRandC<T_Value, N_NumValues>"]
    end
    
    SV_LOGIC -->|"1-8 bits"| BASIC
    SV_LOGIC -->|"9-64 bits"| BASIC
    SV_LOGIC -->|"65+ bits"| VLWIDE
    SV_QUEUE --> VLQUEUE
    SV_ASSOC --> VLASSOC
    SV_UNPACK --> VLUNPACK
    SV_EVENT --> VLEVENT
    SV_PROCESS --> VLPROCESS
    SV_RAND --> VLRNG
    SV_RAND --> VLRANDC
```

Sources: [include/verilated_types.h:1-1100]()

## Core Container Types

### VlWide - Wide Bit Vectors

`VlWide<N_Words>` represents packed bit vectors wider than 64 bits. It provides an array-like interface backed by an array of `EData` (32-bit) words.

```mermaid
graph LR
    subgraph "VlWide_Structure"
        VLWIDE["VlWide<N_Words>"]
        STORAGE["EData m_storage[N_Words]"]
        
        VLWIDE --> STORAGE
    end
    
    subgraph "Key_Methods"
        AT["at(index)<br/>Element access"]
        SIZE["size()<br/>Returns N_Words"]
        DATA["data()<br/>Returns pointer"]
        OPER["Comparison operators"]
    end
    
    VLWIDE --> AT
    VLWIDE --> SIZE
    VLWIDE --> DATA
    VLWIDE --> OPER
    
    subgraph "Usage_Pattern"
        DECL["VlWide<3> wide_var;<br/>95-bit signal"]
        ACCESS["wide_var[0] = value;<br/>Access as array"]
        CLEAN["VL_CLEAN_WW(obits, owp, lwp)<br/>Clean upper bits"]
    end
```

**Key Characteristics:**
- Aggregate type allowing static initialization [include/verilated_types.h:360-429]()
- Size determined at compile time by template parameter `N_Words` [include/verilated_types.h:360-429]()
- Provides array-like access via `operator[]` and `at()` [include/verilated_types.h:360-429]()
- Comparison operators defined for sorting/ordering [include/verilated_types.h:360-429]()
- Upper bits of MSB word must be masked to actual signal width [include/verilated_funcs.h:81-100]()

**Declaration Macros:**
- `VL_SIGW(name, msb, lsb, words)` - Declare wide signal [include/verilated_types.h:360-429]()
- `VL_INW/VL_OUTW/VL_INOUTW` - I/O signal variants [include/verilated_types.h:360-429]()

Sources: [include/verilated_types.h:360-429](), [include/verilated_funcs.h:81-100]()

### VlQueue - Queues and Dynamic Arrays

`VlQueue<T_Value, N_MaxSize>` implements both SystemVerilog queues (with optional bounded size) and dynamic arrays (with `N_MaxSize=0`).

```mermaid
graph TB
    subgraph "VlQueue_Implementation"
        VLQUEUE["VlQueue<T_Value, N_MaxSize>"]
        DEQUE["std::deque<T_Value> m_deque"]
        DEFAULT["T_Value m_defaultValue"]
        
        VLQUEUE --> DEQUE
        VLQUEUE --> DEFAULT
    end
    
    subgraph "Queue_Operations"
        PUSH_F["push_front(value)"]
        PUSH_B["push_back(value)"]
        POP_F["pop_front()"]
        POP_B["pop_back()"]
        INSERT["insert(index, value)"]
        ERASE["erase(index)"]
    end
    
    subgraph "Array_Operations"
        AT["at(index)<br/>Read access"]
        AT_WRITE["atWrite(index)<br/>Write with bounds check"]
        SIZE["size()"]
        RENEW["renew(size)<br/>Dynamic array allocation"]
    end
    
    subgraph "Array_Methods"
        SORT["sort() / rsort()"]
        REVERSE["reverse()"]
        SHUFFLE["shuffle()"]
        UNIQUE["unique()"]
        FIND["find() / find_first()"]
        MIN_MAX["min() / max()"]
        SUM["r_sum() / r_product()"]
    end
    
    VLQUEUE --> PUSH_F
    VLQUEUE --> PUSH_B
    VLQUEUE --> POP_F
    VLQUEUE --> POP_B
    VLQUEUE --> AT
    VLQUEUE --> SIZE
    VLQUEUE --> SORT
    VLQUEUE --> FIND
```

**Behavioral Characteristics:**
- **Queue mode** (`N_MaxSize > 0`): `push_back()` rejects elements beyond max size, `push_front()` drops tail element [include/verilated_types.h:438-886]()
- **Dynamic array mode** (`N_MaxSize = 0`): No size limit, grows as needed [include/verilated_types.h:438-886]()
- Negative or out-of-bounds indices return/assign to `m_defaultValue` [include/verilated_types.h:438-886]()
- Supports slicing: `slice(lsb, msb)`, `sliceFrontBack()`, `sliceBackBack()` [include/verilated_types.h:438-886]()

**Array Method Examples:**
```cpp
// Sorting with custom comparison
queue.sort([](int idx, const T& val) { return val.field; });

// Finding elements
VlQueue<int> results = queue.find([](int idx, const T& val) { 
    return val > threshold; 
});

// Reduction operations
int total = queue.r_sum();
int product = queue.r_product([](int idx, const T& val) { return val * 2; });
```

Sources: [include/verilated_types.h:438-886](), [include/verilated_funcs.h:252-256](), [test_regress/t/t_queue.v:1-277](), [test_regress/t/t_queue_method.v:1-244](), [test_regress/t/t_queue_slice.v:1-100]()

### VlUnpacked - Unpacked Arrays

`VlUnpacked<T_Value, N_Depth>` represents fixed-size unpacked arrays, providing efficient C-style array semantics.

```mermaid
graph LR
    subgraph "VlUnpacked_Structure"
        VLUNPACK["VlUnpacked<T_Value, N_Depth>"]
        STORAGE["T_Value m_storage[N_Depth]"]
        
        VLUNPACK --> STORAGE
    end
    
    subgraph "Access_Methods"
        ARRAY_OP["operator[]<br/>Direct indexing"]
        AT["at(index)<br/>Checked access"]
        AT_DEFAULT["atDefault()<br/>Default value"]
    end
    
    subgraph "Operations"
        RENEW["renew_copy(size, src)<br/>Copy from queue"]
        COPY_FROM["copy_from(src)<br/>Copy from another"]
    end
    
    VLUNPACK --> ARRAY_OP
    VLUNPACK --> AT
    VLUNPACK --> RENEW
```

**Key Features:**
- Fixed size determined at compile time [include/verilated_types.h:888-965]()
- Provides default value for initialization [include/verilated_types.h:888-965]()
- Can be initialized from `VlQueue` via `renew_copy()` [include/verilated_types.h:888-965]()
- Used for multi-dimensional unpacked arrays via nesting [include/verilated_types.h:888-965]()

Sources: [include/verilated_types.h:888-965]()

### VlAssocArray - Associative Arrays

`VlAssocArray<T_Key, T_Value>` implements SystemVerilog associative arrays with arbitrary index types.

```mermaid
graph TB
    subgraph "VlAssocArray_Implementation"
        VLASSOC["VlAssocArray<T_Key, T_Value>"]
        MAP["std::map<T_Key, T_Value> m_map"]
        DEFAULT["T_Value m_defaultValue"]
        
        VLASSOC --> MAP
        VLASSOC --> DEFAULT
    end
    
    subgraph "Access_Methods"
        AT["at(key)<br/>Read, returns default if missing"]
        AT_WRITE["atWrite(key)<br/>Write, creates if missing"]
        EXISTS["exists(key)"]
    end
    
    subgraph "Iterator_Methods"
        FIRST["first(ref)<br/>Get first key"]
        LAST["last(ref)<br/>Get last key"]
        NEXT["next(ref)<br/>Get next key"]
        PREV["prev(ref)<br/>Get previous key"]
    end
    
    subgraph "Modification"
        DELETE_KEY["delete(key)"]
        CLEAR["clear()"]
        SIZE["size() / num()"]
    end
    
    VLASSOC --> AT
    VLASSOC --> AT_WRITE
    VLASSOC --> FIRST
    VLASSOC --> DELETE_KEY
```

**Iterator Pattern:**
```cpp
// Iterate through associative array
T_Key key;
if (assoc.first(key)) {
    do {
        T_Value value = assoc.at(key);
        // Process key, value
    } while (assoc.next(key));
}
```

Sources: [include/verilated_types.h:967-1095](), [test_regress/t/t_assoc.v:1-100](), [test_regress/t/t_assoc_method.v:1-222](), [test_regress/t/t_assoc_wildcard_method.v:1-100]()

Sources for Core Container Types: [include/verilated_types.h:360-1095](), [include/verilated_funcs.h:81-256]()

## Random Number Generation

### VlRNG - Random Number Generator

`VlRNG` provides thread-local random number generation using the xoshiro256++ algorithm.

```mermaid
graph LR
    subgraph "VlRNG_State"
        VLRNG["VlRNG"]
        STATE["std::array<uint64_t, 2> m_state"]
        
        VLRNG --> STATE
    end
    
    subgraph "Core_Methods"
        RAND64["rand64()<br/>Generate 64-bit random"]
        SRANDOM["srandom(seed)<br/>Seed generator"]
        GET_STATE["get_randstate()<br/>Get state string"]
        SET_STATE["set_randstate(state)<br/>Restore state"]
    end
    
    subgraph "Thread_Safe_Access"
        THREAD_RNG["vl_thread_rng()<br/>Per-thread instance"]
        THREAD_RAND["vl_thread_rng_rand64()<br/>Thread-safe random"]
    end
    
    VLRNG --> RAND64
    VLRNG --> SRANDOM
    VLRNG --> GET_STATE
    THREAD_RNG --> VLRNG
```

**Usage Patterns:**
- **Thread-local**: `vl_thread_rng()` uses per-thread RNG instance [include/verilated_types.h:236-267]()
- **Context-specific**: Each `VerilatedContext` has its own RNG for reproducibility [include/verilated_types.h:236-267]()
- **State management**: Save/restore via string representation for checkpointing [include/verilated_types.h:236-267]()

**Helper Functions:**
```cpp
// Generate random values of different widths
IData VL_RANDOM_I()  // 32-bit random
QData VL_RANDOM_Q()  // 64-bit random
WDataOutP VL_RANDOM_W(int obits, WDataOutP outwp)  // Wide random

// Random reset values (scoped for reproducibility)
IData VL_SCOPED_RAND_RESET_I(int obits, uint64_t scopeHash, uint64_t salt)
QData VL_SCOPED_RAND_RESET_Q(int obits, uint64_t scopeHash, uint64_t salt)
```

Sources: [include/verilated_types.h:236-267](), [include/verilated_funcs.h:88-131]()

### VlRandC - Randc (Random Cyclic) Variables

`VlRandC<T_Value, N_NumValues>` implements cyclic randomization where values repeat only after all values in the range have been generated.

```mermaid
graph TB
    subgraph "VlRandC_State"
        VLRANDC["VlRandC<T_Value, N_NumValues>"]
        REMAINING["T_Value m_remaining<br/>Values left in cycle"]
        LFSR["T_Value m_lfsr<br/>LFSR state"]
        
        VLRANDC --> REMAINING
        VLRANDC --> LFSR
    end
    
    subgraph "Algorithm"
        RANDOMIZE["randomize(rngr)"]
        CHECK_RESEED{"m_remaining == 0?"}
        RESEED["reseed(rngr)<br/>New LFSR seed<br/>m_remaining = N_NumValues"]
        GEN_LFSR["Generate next LFSR value"]
        CHECK_VALID{"value <= N_NumValues?"}
        RETURN["Return value"]
        
        RANDOMIZE --> CHECK_RESEED
        CHECK_RESEED -->|Yes| RESEED
        CHECK_RESEED -->|No| GEN_LFSR
        RESEED --> GEN_LFSR
        GEN_LFSR --> CHECK_VALID
        CHECK_VALID -->|No| GEN_LFSR
        CHECK_VALID -->|Yes| RETURN
    end
```

**Implementation Details:**
- Uses Linear Feedback Shift Register (LFSR) with polynomial selected by width [include/verilated_types.h:268-318]()
- LFSR width is `ceil(log2(N_NumValues)) + 1` to minimize rejection [include/verilated_types.h:268-318]()
- Guarantees all values appear once before any repeat [include/verilated_types.h:268-318]()
- Automatically reseeds when cycle completes [include/verilated_types.h:268-318]()
- Polynomial table from Koopman's LFSR research [include/verilated_types.h:268-318]()

Sources: [include/verilated_types.h:268-318]()

Sources for Random Number Generation: [include/verilated_types.h:236-318](), [include/verilated_funcs.h:88-131]()

## Process and Event Types

### VlProcess - Process Metadata

`VlProcess` tracks the state and lifecycle of SystemVerilog processes (initial/always blocks with timing controls).

```mermaid
graph TB
    subgraph "VlProcess_State_Machine"
        RUNNING["RUNNING = 1"]
        WAITING["WAITING = 2"]
        SUSPENDED["SUSPENDED = 3"]
        FINISHED["FINISHED = 0"]
        KILLED["KILLED = 4"]
        
        RUNNING -->|"await trigger"| WAITING
        WAITING -->|"trigger fires"| RUNNING
        RUNNING -->|"delay expires"| RUNNING
        RUNNING -->|disable| KILLED
        WAITING -->|disable| KILLED
        SUSPENDED -->|disable| KILLED
        RUNNING -->|completes| FINISHED
    end
    
    subgraph "VlProcess_Structure"
        VLPROCESS["VlProcess"]
        STATE["int m_state"]
        PARENT["VlProcessRef m_parentp"]
        CHILDREN["std::set<VlProcess*> m_children"]
        
        VLPROCESS --> STATE
        VLPROCESS --> PARENT
        VLPROCESS --> CHILDREN
    end
    
    subgraph "Fork_Join_Support"
        DISABLE_FORK["disableFork()<br/>Kill all children"]
        COMPLETED_FORK["completedFork()<br/>Check children done"]
    end
    
    VLPROCESS --> DISABLE_FORK
    VLPROCESS --> COMPLETED_FORK
```

**Process Hierarchy:**
- Processes can have parent/child relationships (fork/join) [include/verilated_types.h:111-168]()
- `disable fork` propagates to all descendants [include/verilated_types.h:111-168]()
- `wait fork` checks `completedFork()` for all children [include/verilated_types.h:111-168]()

Sources: [include/verilated_types.h:111-168]()

### VlEvent and VlAssignableEvent

`VlEvent` implements SystemVerilog event variables, supporting `->` triggering and `@` sensitivity.

```mermaid
graph LR
    subgraph "VlEvent_State"
        VLEVENT["VlEvent"]
        FIRED["bool m_fired<br/>Triggered this iteration"]
        TRIGGERED["bool m_triggered<br/>Persistent until time step"]
        
        VLEVENT --> FIRED
        VLEVENT --> TRIGGERED
    end
    
    subgraph "VlEvent_Operations"
        FIRE["fire()<br/>Set both flags"]
        IS_FIRED["isFired()<br/>Check current"]
        IS_TRIG["isTriggered()<br/>Check persistent"]
        CLEAR_F["clearFired()<br/>Reset iteration flag"]
        CLEAR_T["clearTriggered()<br/>Reset at time boundary"]
    end
    
    subgraph "VlAssignableEvent"
        ASSIGN_EV["VlAssignableEvent<br/>shared_ptr<VlEvent>"]
        ALLOWS_ASSIGN["Allows event = other_event"]
    end
    
    VLEVENT --> FIRE
    VLEVENT --> IS_FIRED
    VLEVENT --> CLEAR_F
    ASSIGN_EV --> VLEVENT
```

**Event Semantics:**
- `m_fired`: Set when triggered, cleared at end of evaluation iteration [include/verilated_types.h:170-233]()
- `m_triggered`: Set when triggered, cleared at time boundary [include/verilated_types.h:170-233]()
- Allows processes to see trigger even if they check after firing [include/verilated_types.h:170-233]()

Sources: [include/verilated_types.h:170-233]()

Sources for Process and Event Types: [include/verilated_types.h:111-233]()

## Summary of Code Integration and Emitter Support

The compiler converts AST data type nodes (`AstBasicDType`, `AstQueueDType`, `AstAssocArrayDType`, etc.) [src/V3AstNodeDType.h:1-200]() into the corresponding runtime types in generated C++ headers and implementation files via `V3EmitCFunc` [src/V3EmitCFunc.cpp:1-300]().

Sources: [src/V3EmitCFunc.cpp:1-300](), [src/V3AstNodeDType.h:1-200]()

---

# Page: Threading and Parallelism

# Threading and Parallelism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/verilated_threads.cpp](include/verilated_threads.cpp)
- [include/verilated_threads.h](include/verilated_threads.h)
- [src/V3AstNodeStmt.h](src/V3AstNodeStmt.h)
- [src/V3ExecGraph.cpp](src/V3ExecGraph.cpp)
- [src/V3Mutex.h](src/V3Mutex.h)
- [src/V3Order.h](src/V3Order.h)
- [src/V3OrderGraphBuilder.cpp](src/V3OrderGraphBuilder.cpp)
- [src/V3OrderInternal.h](src/V3OrderInternal.h)
- [src/V3OrderMoveGraph.cpp](src/V3OrderMoveGraph.cpp)
- [src/V3OrderMoveGraph.h](src/V3OrderMoveGraph.h)
- [src/V3OrderParallel.cpp](src/V3OrderParallel.cpp)
- [src/V3OrderProcessDomains.cpp](src/V3OrderProcessDomains.cpp)
- [src/V3OrderSerial.cpp](src/V3OrderSerial.cpp)
- [src/V3Sampled.cpp](src/V3Sampled.cpp)
- [src/V3Sched.cpp](src/V3Sched.cpp)
- [src/V3Sched.h](src/V3Sched.h)
- [src/V3SchedAcyclic.cpp](src/V3SchedAcyclic.cpp)
- [src/V3SchedPartition.cpp](src/V3SchedPartition.cpp)
- [src/V3SchedReplicate.cpp](src/V3SchedReplicate.cpp)
- [src/V3ThreadPool.cpp](src/V3ThreadPool.cpp)
- [src/V3ThreadPool.h](src/V3ThreadPool.h)

</details>



This page details Verilator's runtime and compiler-side threading infrastructure. It covers `include/verilated_threads.h` and `include/verilated_threads.cpp` for runtime multi-threading, as well as the compiler-side `V3ThreadPool` and `V3ExecGraph` systems (`src/V3ThreadPool.h`, `src/V3ExecGraph.cpp`, `src/V3OrderParallel.cpp`) that partition and schedule model tasks (mtasks) for parallel execution.

---

## Runtime Thread Pool and Worker Architecture

At runtime, Verilator multi-threaded simulations distribute execution across a worker pool managed by `VlThreadPool` [include/verilated_threads.cpp:135-148](). Worker threads (`VlWorkerThread`) wait on ready queues and execute model tasks via function pointers (`VlExecFnp`) [include/verilated_threads.h:54]().

### Core Runtime Classes

The runtime threading primitives reside in `include/verilated_threads.h` and `include/verilated_threads.cpp`.

**Runtime Threading Entities (`Code Entity Space`)**
```mermaid
flowchart TD
    VerilatedContext["VerilatedContext"] --> VlThreadPool["VlThreadPool\ninclude/verilated_threads.h:47"]
    VlThreadPool --> VlWorkerThread["VlWorkerThread\ninclude/verilated_threads.h:127"]
    VlWorkerThread --> ExecRec["ExecRec\ninclude/verilated_threads.h:131"]
    ExecRec --> VlExecFnp["VlExecFnp\ninclude/verilated_threads.h:54"]
    VlMTaskVertex["VlMTaskVertex\ninclude/verilated_threads.h:57"] --> SignalUpstream["signalUpstreamDone()\ninclude/verilated_threads.h:98"]
```
Sources: [include/verilated_threads.h:47-167](), [include/verilated_threads.cpp:135-148]()

- `VlThreadPool`: Manages worker thread lifecycles, initialization, and NUMA affinity mappings [include/verilated_threads.cpp:137-143]().
- `VlWorkerThread`: Encapsulates an underlying worker thread (`pthread_t` or `std::thread`), managing its execution loop (`VlWorkerThread::main`) and work-stealing / queue dequeue mechanisms (`VlWorkerThread::dequeWork`) [include/verilated_threads.h:157-176]().
- `VlMTaskVertex`: Tracks upstream dependencies for individual model tasks using lock-free atomic counters (`m_upstreamDepsDone` and `m_upstreamDepCount`) [include/verilated_threads.h:57-78]().

Sources: [include/verilated_threads.h:46-125](), [include/verilated_threads.cpp:55-148]()

---

## Task Dependency Management and Execution Flow

Model tasks (mtasks) rely on `VlMTaskVertex` for dependency tracking. When a task completes, it invokes `signalUpstreamDone()` to decrement or increment dependency counters depending on the simulation cycle parity (`evenCycle`) [include/verilated_threads.h:98-109]().

**MTask Dependency Resolution Flow**
```mermaid
flowchart TD
    TaskA["VlMTaskVertex A"] -->|Complete| Signal["signalUpstreamDone()\ninclude/verilated_threads.h:98"]
    Signal --> AtomicCheck{"m_upstreamDepsDone\n== m_upstreamDepCount"}
    AtomicCheck -->|Yes| Ready["Task becomes Ready"]
    AtomicCheck -->|No| Wait["Continue Waiting\nwaitUntilUpstreamDone()\ninclude/verilated_threads.h:114"]
    Ready --> Pool["VlThreadPool\nDispatch to worker"]
    Pool --> Exec["ExecFnp Callback\ninclude/verilated_threads.h:54"]
```
Sources: [include/verilated_threads.h:57-124]()

When dependencies are fully satisfied, worker threads execute the corresponding `VlExecFnp` work item [include/verilated_threads.cpp:123]().

Sources: [include/verilated_threads.h:57-125](), [include/verilated_threads.cpp:46-127]()

---

## Compiler-Side Threading: `V3ThreadPool` and `V3ExecGraph`

During compilation, Verilator utilizes its own compiler-side thread pool (`V3ThreadPool`) and execution graph analysis (`V3ExecGraph`) to parallelize heavy optimization and code generation passes.

### `V3ThreadPool` (Compiler Job Pool)

Defined in `src/V3ThreadPool.h` and `src/V3ThreadPool.cpp`, the compiler thread pool schedules arbitrary `std::function<void()>` tasks across worker threads [src/V3ThreadPool.h:37]().

- `V3ThreadPool::enqueue()`: Submits asynchronous jobs to the internal queue (`m_queue`), guarded by `V3Mutex` and notified via `std::condition_variable_any` (`m_cv`) [src/V3ThreadPool.cpp:40-51]().
- `V3ThreadScope`: A RAII wrapper that ensures all tasks enqueued within a lexical scope complete upon destruction (`~V3ThreadScope`) [src/V3ThreadPool.h:80-96]().

Sources: [src/V3ThreadPool.h:34-96](), [src/V3ThreadPool.cpp:23-87]()

### `V3ExecGraph` and MTask Partitioning

The `V3ExecGraph` subsystem translates fine-grained statement graphs into coarse-grained `ExecMTask` vertices [src/V3ExecGraph.cpp:38-55](). This process is managed during the ordering phase in `src/V3OrderParallel.cpp`.

**Compiler Partitioning Pipeline (`Code Entity Space`)**
```mermaid
flowchart TD
    OrderMoveGraph["OrderMoveGraph\nsrc/V3OrderGraphBuilder.cpp"] --> Partition["V3ExecGraph::partition()\nsrc/V3OrderParallel.cpp:121"]
    Partition --> MTaskGraph["OrderMTaskGraph\nsrc/V3OrderParallel.cpp:125"]
    MTaskGraph --> FixHazards["fixDataHazards()\nsrc/V3OrderParallel.cpp:128"]
    FixHazards --> Contract["contract()\nsrc/V3OrderParallel.cpp:147"]
    Contract --> RemoveEmpty["removeEmptyMTasks()\nsrc/V3OrderParallel.cpp:151"]
    RemoveEmpty --> ThreadSchedule["ThreadSchedule\nsrc/V3ExecGraph.cpp:74"]
```
Sources: [src/V3ExecGraph.cpp:38-103](), [src/V3OrderParallel.cpp:46-152]()

1. **`partition()`**: Collapses fine-grained move graphs into an `OrderMTaskGraph` [src/V3OrderParallel.cpp:121-125]().
2. **`checkDataHazards()` & `fixDataHazards()`**: Scans variable accesses (`VAccess::READ`, `VAccess::WRITE`, `VAccess::READWRITE`) across MTasks and injects ordering edges to prevent data races [src/V3OrderParallel.cpp:46-112]().
3. **`contract()`**: Coarsens the graph by merging small MTasks until the critical path budget reaches roughly `totalGraphCost / nThreads` [src/V3OrderParallel.cpp:135-149]().
4. **`ThreadSchedule`**: Assigns sequence lists of `ExecMTask` nodes to individual execution threads [src/V3ExecGraph.cpp:74-96]().

Sources: [src/V3ExecGraph.cpp:38-103](), [src/V3OrderParallel.cpp:46-152]()

---

## Scheduling Regions and Parallel Evaluation

Scheduling regions (`V3Sched.cpp`) define when and how logic blocks run. In multi-threaded simulations, logic is partitioned into regions such as static initialization (`m_static`), initial blocks (`m_initial`), combinational evaluation (`m_comb`), and clocked logic (`m_clocked`) [src/V3Sched.h:162-172]().

- `createEvalRegion()`: Generates the evaluation functions (`AstCFunc`) that the runtime loop calls per simulation phase [src/V3Sched.cpp:113-127]().
- **Replication (`V3SchedReplicate.cpp`)**: Combinational logic driven by both active (`act`) and non-blocking assignment (`nba`) regions is replicated to maintain the combinational invariant across parallel execution steps.

Sources: [src/V3Sched.cpp:1-127](), [src/V3Sched.h:160-178]()

---

## Thread Safety and Message Passing

Operations that must execute sequentially on the main thread (such as `$display`, `$finish`, and error logs) use a thread-safe message passing architecture.

| Component | File / Location | Role |
| :--- | :--- | :--- |
| `VerilatedThreadMsgQueue` | `include/verilated_imp.h` | Thread-local message posting queue |
| `VerilatedEvalMsgQueue` | `include/verilated_imp.h` | Global prioritized message processing queue |
| `VerilatedMutex` | `include/verilated.h` | Spinlock-accelerated synchronization mutex |
| `VerilatedLockGuard` | `include/verilated.h` | RAII mutex guard with thread safety annotations |

Worker threads post messages containing lambdas (e.g., via `VL_PRINTF_MT` or `VL_FINISH_MT`) into thread-local queues, which are flushed and processed in mtask ID order by the main simulation loop.

Sources: [include/verilated_threads.h:1-326](), [include/verilated.h:209-284]()

---

# Page: Timing Runtime

# Timing Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/verilated_timing.cpp](include/verilated_timing.cpp)
- [include/verilated_timing.h](include/verilated_timing.h)
- [src/V3SchedTiming.cpp](src/V3SchedTiming.cpp)
- [src/V3SenExprBuilder.h](src/V3SenExprBuilder.h)
- [src/V3Timing.cpp](src/V3Timing.cpp)
- [test_regress/t/t_class_member_sens.v](test_regress/t/t_class_member_sens.v)
- [test_regress/t/t_class_trigger_null.py](test_regress/t/t_class_trigger_null.py)
- [test_regress/t/t_class_trigger_null.v](test_regress/t/t_class_trigger_null.v)
- [test_regress/t/t_event_assoc.py](test_regress/t/t_event_assoc.py)
- [test_regress/t/t_event_assoc.v](test_regress/t/t_event_assoc.v)
- [test_regress/t/t_finish_stops_nonfinal.py](test_regress/t/t_finish_stops_nonfinal.py)
- [test_regress/t/t_finish_stops_nonfinal.v](test_regress/t/t_finish_stops_nonfinal.v)
- [test_regress/t/t_process_kill_finished.py](test_regress/t/t_process_kill_finished.py)
- [test_regress/t/t_process_kill_finished.v](test_regress/t/t_process_kill_finished.v)
- [test_regress/t/t_sched_noninlined_func_suspendable.py](test_regress/t/t_sched_noninlined_func_suspendable.py)
- [test_regress/t/t_sched_noninlined_func_suspendable.v](test_regress/t/t_sched_noninlined_func_suspendable.v)
- [test_regress/t/t_timing_class.v](test_regress/t/t_timing_class.v)
- [test_regress/t/t_timing_debug1.out](test_regress/t/t_timing_debug1.out)
- [test_regress/t/t_timing_debug2.out](test_regress/t/t_timing_debug2.out)

</details>



The Timing Runtime provides infrastructure for executing SystemVerilog timing controls during simulation. This includes delay statements (`#delay`), event controls (`@event`), and fork/join constructs. The system uses a coroutine-based architecture to suspend and resume processes when they encounter timing controls.

For information about the scheduling evaluation regions and how timing integrates with the main simulation loop, see [Scheduling and Evaluation Regions](#5.1). For the compile-time transformations that generate timing code, see [Timing Controls and Coroutines](#5.2).

## Overview

The timing runtime consists of five main components implemented in `verilated_timing.cpp/h`:

| Component | Purpose |
|-----------|---------|
| `VlCoroutineHandle` | Represents a suspended process that can be resumed later |
| `VlDelayScheduler` | Manages processes waiting for time-based delays (`#delay`) |
| `VlTriggerScheduler` | Manages processes waiting for static event triggers (`@event`) |
| `VlDynamicTriggerScheduler` | Manages processes waiting for dynamically computed event triggers |
| `VlForkSync` | Coordinates fork/join/join_any/join_none constructs |

These components work together to implement IEEE 1800 timing semantics in the Verilated simulation runtime.

Sources: [include/verilated_timing.h:1-25](), [include/verilated_timing.cpp:1-22]()

## Architecture Overview

```mermaid
graph TB
    subgraph "Generated Evaluation Functions"
        EVAL["_eval()"]
        TIMING_READY["_timing_ready()"]
        TIMING_RESUME["_timing_resume()"]
    end

    subgraph "Timing Runtime Components"
        COROUTINE["VlCoroutineHandle<br/>Suspended process state"]
        DELAY_SCHED["VlDelayScheduler<br/>Time-based delays"]
        TRIGGER_SCHED["VlTriggerScheduler<br/>Static event waits"]
        DYN_TRIGGER_SCHED["VlDynamicTriggerScheduler<br/>Dynamic event waits"]
        FORK_SYNC["VlForkSync<br/>Fork/join coordination"]
    end

    subgraph "Process Execution"
        SUSPEND["Process suspends<br/>at timing control"]
        RESUME["Process resumes<br/>when condition met"]
    end

    EVAL --> TIMING_READY
    TIMING_READY --> DELAY_SCHED
    TIMING_READY --> TRIGGER_SCHED
    TIMING_READY --> DYN_TRIGGER_SCHED

    TIMING_READY --> TIMING_RESUME
    TIMING_RESUME --> COROUTINE

    SUSPEND --> COROUTINE
    COROUTINE --> RESUME

    DELAY_SCHED -.->|"when time reached"| COROUTINE
    TRIGGER_SCHED -.->|"when event fires"| COROUTINE
    DYN_TRIGGER_SCHED -.->|"when event fires"| COROUTINE
    FORK_SYNC -.->|"coordinates children"| COROUTINE
```

Sources: [src/V3Timing.cpp:15-59](), [src/V3SchedTiming.cpp:17-22]()

## VlCoroutineHandle: Suspended Process Management

`VlCoroutineHandle` represents a process that has been suspended at a timing control point and can be resumed later. Each coroutine maintains:

- **Continuation point**: Where in the generated code to resume execution, managed by `std::coroutine_handle<> m_coro` [include/verilated_timing.h:99]().
- **Local state**: Variables that must persist across suspension, implicitly captured by the coroutine.
- **Parent/child relationships**: For fork/join hierarchies, managed by `VlProcessRef m_process` [include/verilated_timing.h:100]().
- **Scheduler linkage**: Which scheduler will resume this coroutine, determined by how it's stored.
- **Debug information**: `VlFileLineDebug m_fileline` stores the source location for debugging [include/verilated_timing.h:101]().

### Coroutine Lifecycle

```mermaid
graph LR
    RUNNING["Running"] -->|"hits timing control"| SUSPENDED["Suspended"]
    SUSPENDED -->|"condition met"| READY["Ready"]
    READY -->|"_timing_resume() calls VlCoroutineHandle::resume()"| RUNNING
    RUNNING -->|"completes"| FINISHED["Finished"]

    SUSPENDED -.->|"registered with"| DELAY_SCHED["VlDelayScheduler"]
    SUSPENDED -.->|"or registered with"| TRIGGER_SCHED["VlTriggerScheduler"]
    SUSPENDED -.->|"or registered with"| DYN_TRIGGER_SCHED["VlDynamicTriggerScheduler"]
```

When a process encounters a delay or event control:
1. Generated code calls scheduler registration function.
2. Scheduler creates/updates `VlCoroutineHandle` [include/verilated_timing.h:107-119]().
3. Process execution returns (suspends).
4. When condition is met, scheduler moves the `VlCoroutineHandle` to a "to resume" queue.
5. `_timing_resume()` calls `VlCoroutineHandle::resume()` [include/verilated_timing.cpp:29-45]() to restart the coroutine at its continuation point.

Sources: [include/verilated_timing.h:95-152](), [include/verilated_timing.cpp:29-55]()

## VlDelayScheduler: Time-Based Delay Management

`VlDelayScheduler` manages processes waiting for time-based delays (`#<time>`). It maintains a `std::multimap` [include/verilated_timing.h:163]() (`m_queue`) ordered by wake-up time and a `std::vector` [include/verilated_timing.h:164]() (`m_zeroDelayed`) for `#0` delays.

### Key Operations

| Operation | Purpose |
|-----------|---------|
| `schedule(coroutine, delay)` | Registers coroutine to wake after specified delay. For `#0` delays, it's added to `m_zeroDelayed`. For other delays, it's added to `m_queue` with the target simulation time. |
| `resume()` | Resumes coroutines whose `first` element in `m_queue` is less than or equal to the current simulation time [include/verilated_timing.cpp:59-77](). |
| `resumeZeroDelay()` | Resumes all coroutines in `m_zeroDelayed` [include/verilated_timing.cpp:91-99](). |
| `nextTimeSlot()` | Returns the simulation time of the next scheduled wake-up [include/verilated_timing.h:102-107](). |

### Delay Scheduling Example

```mermaid
sequenceDiagram
    participant Process
    participant DelayScheduler
    participant Coroutine
    participant EvalLoop
    
    Process->>DelayScheduler: schedule(handle, time=100)
    Note over DelayScheduler: handle added to m_queue with key 100
    Coroutine-->>Process: return (suspended)
    
    Note over EvalLoop: Time advances to 100
    
    EvalLoop->>DelayScheduler: resume()
    DelayScheduler->>Coroutine: move handle from m_queue to local, call handle.resume()
    Coroutine->>Process: resume execution
```

The delay scheduler integrates with the evaluation loop through:
- `_timing_ready()`: Called at start of active region to mark coroutines ready. This function checks if any delays have expired.
- `_timing_resume()`: Resumes all ready coroutines. This function calls `VlDelayScheduler::resume()` [src/V3SchedTiming.cpp:64]() and `VlDelayScheduler::resumeZeroDelay()` [src/V3SchedTiming.cpp:64]() if needed.

Sources: [include/verilated_timing.h:155-201](), [include/verilated_timing.cpp:57-127](), [src/V3SchedTiming.cpp:116-128]()

## VlTriggerScheduler: Static Event Management

`VlTriggerScheduler` manages processes waiting for events with statically-known triggers (e.g., `@(posedge clk)`). The scheduler maintains:

- **Waiting list**: `m_awaiting` stores coroutines waiting on the trigger.
- **Fired list**: `m_fired` stores coroutines whose trigger has fired in the current time step.
- **To Resume list**: `m_toResume` stores coroutines ready to be resumed.

### Trigger Types

Static triggers include:
- **Edge-triggered**: `@(posedge sig)`, `@(negedge sig)`
- **Change-triggered**: `@(sig)`
- **Combined triggers**: `@(posedge clk or negedge reset)`

### Event Processing Flow

```mermaid
graph TB
    EVAL_START["Evaluation starts"]
    SIGNAL_CHANGES["Signals change<br/>during evaluation"]
    TRIGGER_FIRES["Generated code calls<br/>VlTriggerScheduler::fire()"]
    MARK_READY["VlTriggerScheduler::ready()<br/>moves waiting coroutines to fired list"]
    MOVE_TO_RESUME["VlTriggerScheduler::moveToResumeQueue()<br/>moves fired to toResume list"]
    RESUME_CORO["VlTriggerScheduler::resume()<br/>restarts coroutines from toResume list"]

    EVAL_START --> SIGNAL_CHANGES
    SIGNAL_CHANGES --> TRIGGER_FIRES
    TRIGGER_FIRES --> MARK_READY
    MARK_READY --> MOVE_TO_RESUME
    MOVE_TO_RESUME --> RESUME_CORO
```

The scheduler uses trigger indexes to efficiently map events to waiting processes without runtime string comparisons or evaluations.
- `fire()`: Adds a coroutine to `m_awaiting`.
- `ready()`: Moves coroutines from `m_awaiting` to `m_fired` [include/verilated_timing.cpp:166-186]().
- `moveToResumeQueue()`: Swaps `m_fired` with `m_toResume` [include/verilated_timing.cpp:147-164]().
- `resume()`: Resumes all coroutines in `m_toResume` [include/verilated_timing.cpp:132-145]().

Sources: [include/verilated_timing.h:212-220](), [include/verilated_timing.cpp:130-194](), [src/V3SchedTiming.cpp:131-161]()

## VlDynamicTriggerScheduler: Dynamic Event Management

`VlDynamicTriggerScheduler` handles event waits where the trigger condition is computed at runtime (e.g., `@(event_array[idx])`). Unlike static triggers with compile-time-known indexes, dynamic triggers require runtime evaluation, dynamic registration, and re-evaluation upon resume.

Sources: [include/verilated_timing.h:238-241](), [include/verilated_timing.cpp:207-221]()

## VlForkSync: Fork/Join Coordination

`VlForkSync` implements SystemVerilog's structured parallelism constructs: `fork/join`, `fork/join_any`, and `fork/join_none`.

### Fork/Join Variants

| Construct | Semantics | Implementation |
|-----------|-----------|----------------|
| `fork/join` | Wait for all children to complete | `m_children` counter tracks active children |
| `fork/join_any` | Wait for first child to complete | `m_anyDone` flag set on first completion |
| `fork/join_none` | Don't wait, continue immediately | No blocking, children run in background |

### Fork/Join Coordination Flow

```mermaid
graph TB
    FORK_START["fork statement<br/>executed"]
    CREATE_SYNC["Create VlForkSync<br/>object"]
    SPAWN_CHILDREN["Spawn child<br/>processes"]
    REGISTER_CHILDREN["Register children<br/>with VlForkSync"]

    subgraph "Join Behavior"
        JOIN_ALL["join:<br/>wait for all"]
        JOIN_ANY["join_any:<br/>wait for first"]
        JOIN_NONE["join_none:<br/>continue immediately"]
    end

    CHILD_COMPLETE["Child process<br/>completes"]
    NOTIFY_SYNC["Notify VlForkSync::childDone()"]
    CHECK_CONDITION["Check join<br/>condition"]
    RESUME_PARENT["Resume parent<br/>if condition met"]

    FORK_START --> CREATE_SYNC
    CREATE_SYNC --> SPAWN_CHILDREN
    SPAWN_CHILDREN --> REGISTER_CHILDREN
    REGISTER_CHILDREN --> JOIN_ALL
    REGISTER_CHILDREN --> JOIN_ANY
    REGISTER_CHILDREN --> JOIN_NONE

    CHILD_COMPLETE --> NOTIFY_SYNC
    NOTIFY_SYNC --> CHECK_CONDITION
    CHECK_CONDITION --> RESUME_PARENT
```

Sources: [include/verilated_timing.h:254-260](), [include/verilated_timing.cpp:223-247]()

Sources:
- [src/V3Timing.cpp]()
- [src/V3SchedTiming.cpp]()
- [include/verilated_timing.h]()
- [include/verilated_timing.cpp]()

---

# Page: VPI Interface

# VPI Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/verilated.cpp](include/verilated.cpp)
- [include/verilated.h](include/verilated.h)
- [include/verilated_cov.cpp](include/verilated_cov.cpp)
- [include/verilated_cov.h](include/verilated_cov.h)
- [include/verilated_dpi.cpp](include/verilated_dpi.cpp)
- [include/verilated_dpi.h](include/verilated_dpi.h)
- [include/verilated_fst_c.cpp](include/verilated_fst_c.cpp)
- [include/verilated_fst_c.h](include/verilated_fst_c.h)
- [include/verilated_imp.h](include/verilated_imp.h)
- [include/verilated_save.cpp](include/verilated_save.cpp)
- [include/verilated_save.h](include/verilated_save.h)
- [include/verilated_sym_props.h](include/verilated_sym_props.h)
- [include/verilated_syms.h](include/verilated_syms.h)
- [include/verilated_trace.h](include/verilated_trace.h)
- [include/verilated_trace_imp.h](include/verilated_trace_imp.h)
- [include/verilated_vcd_c.cpp](include/verilated_vcd_c.cpp)
- [include/verilated_vcd_c.h](include/verilated_vcd_c.h)
- [include/verilated_vpi.cpp](include/verilated_vpi.cpp)
- [include/verilated_vpi.h](include/verilated_vpi.h)
- [include/verilatedos.h](include/verilatedos.h)
- [include/verilatedos_c.h](include/verilatedos_c.h)
- [src/V3EmitCSyms.cpp](src/V3EmitCSyms.cpp)
- [test_regress/t/TestVpi.h](test_regress/t/TestVpi.h)
- [test_regress/t/t_dpi_var.cpp](test_regress/t/t_dpi_var.cpp)
- [test_regress/t/t_trace_two_cc.cpp](test_regress/t/t_trace_two_cc.cpp)
- [test_regress/t/t_trace_two_sc.cpp](test_regress/t/t_trace_two_sc.cpp)
- [test_regress/t/t_vpi_cb_iter.cpp](test_regress/t/t_vpi_cb_iter.cpp)
- [test_regress/t/t_vpi_const_type.cpp](test_regress/t/t_vpi_const_type.cpp)
- [test_regress/t/t_vpi_const_type.v](test_regress/t/t_vpi_const_type.v)
- [test_regress/t/t_vpi_get.cpp](test_regress/t/t_vpi_get.cpp)
- [test_regress/t/t_vpi_get.v](test_regress/t/t_vpi_get.v)
- [test_regress/t/t_vpi_memory.cpp](test_regress/t/t_vpi_memory.cpp)
- [test_regress/t/t_vpi_memory.v](test_regress/t/t_vpi_memory.v)
- [test_regress/t/t_vpi_module.cpp](test_regress/t/t_vpi_module.cpp)
- [test_regress/t/t_vpi_module.v](test_regress/t/t_vpi_module.v)
- [test_regress/t/t_vpi_module_empty.cpp](test_regress/t/t_vpi_module_empty.cpp)
- [test_regress/t/t_vpi_package.cpp](test_regress/t/t_vpi_package.cpp)
- [test_regress/t/t_vpi_package.py](test_regress/t/t_vpi_package.py)
- [test_regress/t/t_vpi_package.v](test_regress/t/t_vpi_package.v)
- [test_regress/t/t_vpi_param.cpp](test_regress/t/t_vpi_param.cpp)
- [test_regress/t/t_vpi_public_depth.cpp](test_regress/t/t_vpi_public_depth.cpp)
- [test_regress/t/t_vpi_time_cb.cpp](test_regress/t/t_vpi_time_cb.cpp)
- [test_regress/t/t_vpi_time_cb.v](test_regress/t/t_vpi_time_cb.v)
- [test_regress/t/t_vpi_unimpl.cpp](test_regress/t/t_vpi_unimpl.cpp)
- [test_regress/t/t_vpi_var.cpp](test_regress/t/t_vpi_var.cpp)
- [test_regress/t/t_vpi_var.v](test_regress/t/t_vpi_var.v)
- [test_regress/t/t_vpi_var2.v](test_regress/t/t_vpi_var2.v)
- [test_regress/t/t_vpi_var3.v](test_regress/t/t_vpi_var3.v)
- [test_regress/t/t_vpi_zero_time_cb.cpp](test_regress/t/t_vpi_zero_time_cb.cpp)
- [test_regress/t/t_vpi_zero_time_cb.v](test_regress/t/t_vpi_zero_time_cb.v)

</details>



## Purpose and Scope

The VPI (Verilog Procedural Interface) implementation in Verilator provides an IEEE 1364-compliant interface for accessing and manipulating the simulation model's hierarchy, variables, and callbacks at runtime. This enables external C/C++ programs to interact with a Verilated model through familiar VPI function calls, such as `vpi_get()`, `vpi_put_value()`, and `vpi_register_cb()`.

This page describes the internal implementation details in the Verilator runtime, focusing on `include/verilated_vpi.cpp` and `include/verilated_vpi.h`, including handle object management, callback registration, variable access, scope navigation, and test patterns.

For complementary interfacing technology, see [DPI Interface](#7.7). For foundational runtime infrastructure, see [Core Infrastructure](#7.1).

**Sources:** [include/verilated_vpi.cpp:1-25](), [include/verilated_vpi.h:1-22]()

---

## System Overview

The Verilator VPI implementation bridges the IEEE 1364 standard VPI API to the internal Verilator simulation model using:

- **Handle Objects:** Opaque objects (`vpiHandle`) mapping to `VerilatedVpio` derived instances representing modules, variables, constants, ranges, and callbacks.
- **Callback System:** Managed via `VerilatedVpi` and `VerilatedVpiCbHolder` facilities for clients to register callbacks on simulation events (e.g., time progression, value changes).
- **Value Access:** Functions for reading and writing signal values, converting between internal bit vectors and VPI formats.
- **Scope Navigation:** Querying and traversing design hierarchy via `VerilatedScope` and scope name maps.

**Sources:** [include/verilated_vpi.cpp:45-66](), [include/verilated_vpi.h:39-70]()

---

## VPI Handle Class Hierarchy

Verilator’s VPI handle classes are rooted at the `VerilatedVpio` base class, providing a common interface and custom memory management. Specialized handle classes are derived for specific object types.

```mermaid
classDiagram
    class VerilatedVpio {
        +type() uint32_t
        +name() const char*
        +fullname() const char*
        +size() uint32_t
        +dovpi_scan() vpiHandle
        +dovpi_remove_cb() PLI_INT32
    }
    
    class VerilatedVpioReasonCb {
        -m_id uint64_t
        -m_time QData
        -m_reason PLI_INT32
        +dovpi_remove_cb() PLI_INT32
    }
    
    class VerilatedVpioVarBase {
        #m_varp VerilatorVar*
        #m_scopep VerilatedScope*
        #m_fullname std::string
        #m_indexedDim int32_t
        +varp() VerilatedVar*
        +scopep() VerilatedScope*
        +varDatap() void*
        +bitOffset() uint32_t
    }
    
    class VerilatedVpioVar {
        -m_prevDatap uint8_t*
        -m_mask union
        -m_entSize uint32_t
        -m_varDatap void*
        +withIndex(int32_t) VerilatedVpioVar*
        +prevDatap() uint8_t*
    }
    
    class VerilatedVpioParam {
        +constType() uint32_t
    }
    
    class VerilatedVpioScope {
        -m_scopep VerilatedScope*
        -m_name const char*
        -m_fullname const char*
        +scopep() VerilatedScope*
    }
    
    class VerilatedVpioConst {
        -m_num int32_t
        +constType() uint32_t
        +num() int32_t
    }
    
    class VerilatedVpioRange {
        -m_rangep VerilatedRange*
        +rangep() VerilatedRange*
    }
    
    VerilatedVpio <|-- VerilatedVpioReasonCb
    VerilatedVpio <|-- VerilatedVpioVarBase
    VerilatedVpio <|-- VerilatedVpioScope
    VerilatedVpio <|-- VerilatedVpioConst
    VerilatedVpio <|-- VerilatedVpioRange
    VerilatedVpioVarBase <|-- VerilatedVpioVar
    VerilatedVpioVarBase <|-- VerilatedVpioParam
```

- `VerilatedVpio` encapsulates common handle functionality and custom `operator new`/`delete`.
- `VerilatedVpioVarBase` and `VerilatedVpioVar` wrap model variables and handles multidimensional indexing.
- `VerilatedVpioScope` represents hierarchical scopes and modules.
- `VerilatedVpioReasonCb` tracks active simulation callbacks.

**Sources:** [include/verilated_vpi.cpp:91-155](), [include/verilated_vpio_range_or_cb_impl]()

---

## Handle Memory Management

VPI handles use a custom thread-local object allocator to optimize frequent allocation and deallocation cycles:

```mermaid
graph TB
    subgraph "CustomMemoryAllocation"
        NEW["operator new(size_t size)"]
        FREE_LIST["Thread-local free list (t_freeHeadp)"]
        CHUNK["Allocate chunk of CHUNK_SIZE = 256 bytes"]
    end
    
    subgraph "AllocationPath"
        CHECK_FREE{"Is t_freeHeadp non-nullptr?"}
        REUSE["Reuse node from t_freeHeadp"]
        ALLOC_CHUNK["Allocate 256+8 bytes from system"]
        MARK_MAGIC["Write activeMagic() = 0xfeed100f to header"]
        RETURN_OBJ["Return pointer + 8 bytes"]
    end
    
    subgraph "DeallocationPath"
        DELETING["operator delete(void* obj)"]
        CHECK_MAGIC["Verify header magic == 0xfeed100f"]
        ERROR["VL_FATAL_MT: double free or non-Verilator object"]
        RETURN_TO_FREE["Prepend oldp to t_freeHeadp"]
    end
    
    NEW --> CHECK_FREE
    CHECK_FREE -- "Yes" --> REUSE
    CHECK_FREE -- "No" --> ALLOC_CHUNK
    REUSE --> MARK_MAGIC
    ALLOC_CHUNK --> MARK_MAGIC
    MARK_MAGIC --> RETURN_OBJ
    
    DELETING --> CHECK_MAGIC
    CHECK_MAGIC -- "Invalid" --> ERROR
    CHECK_MAGIC -- "Valid" --> RETURN_TO_FREE
    RETURN_TO_FREE --> FREE_LIST
    FREE_LIST --> REUSE
```

- Each object is allocated with an 8-byte header containing the magic number `0xfeed100f` to detect double-free errors.
- Free handles are pooled in `t_freeHeadp` per thread, avoiding global locks.
- Fixed `CHUNK_SIZE` of 256 bytes accommodates all handle types.

**Sources:** [include/verilated_vpi.cpp:92-138]()

---

## VPI Callback System

### Callback Types and Registration

The callback mechanism supports standard VPI event reasons:
- `cbValueChange`: Triggered when monitored variable bits change.
- `cbAfterDelay`: Timed callbacks scheduled via simulation time.
- `cbReadOnlySynch` / `cbReadWriteSynch`: Region synchronization points.
- Simulation lifecycle events (`cbStartOfSimulation`, `cbEndOfSimulation`).

```mermaid
graph TB
    subgraph "CallbackRegistrationAndDispatch"
        REGISTER["vpi_register_cb(p_cb_data cb_data)"]
        REASON_CHECK{"cb_data->reason"}
        
        CB_VALUE["cbValueChange"]
        CB_TIMED["cbAfterDelay"]
        CB_OTHER["Other Reasons"]
    end
    
    subgraph "InternalStorageMaps"
        VALUE_MAP["s_cbCurrentVarsp (Map of variable callbacks)"]
        TIME_MAP["s_cbTimedCbsp (Multimap ordered by QData time)"]
        REASON_MAP["s_cbReasonCbsp (Map by PLI_INT32 reason)"]
    end
    
    subgraph "RuntimeInvocation"
        CALL_TIMED["VerilatedVpi::callTimedCbs()"]
        CALL_VALUE["VerilatedVpi::callValueCbs()"]
        CALL_REASONS["VerilatedVpi::callCbs(reason)"]
    end
    
    REGISTER --> REASON_CHECK
    REASON_CHECK -->|cbValueChange| CB_VALUE --> VALUE_MAP
    REASON_CHECK -->|cbAfterDelay| CB_TIMED --> TIME_MAP
    REASON_CHECK -->|Other| CB_OTHER --> REASON_MAP
    
    TIME_MAP --> CALL_TIMED
    VALUE_MAP --> CALL_VALUE
    REASON_MAP --> CALL_REASONS
```

- Registration returns a handle of type `VerilatedVpioReasonCb`.
- Main simulation loops must explicitly invoke `VerilatedVpi::callTimedCbs()` and `VerilatedVpi::callValueCbs()`.

**Sources:** [include/verilated_vpi.cpp:157-174](), [include/verilated_vpi.h:41-57]()

### Callback Data Structures

Verilator maintains static holders protected by internal mutexes:

| Data Structure | Key Type | Value Type | Purpose |
| -------------- | -------- | ---------- | ------- |
| `s_cbTimedCbsp` | `QData` (time) | `VerilatedVpioReasonCb*` list | Ordered timed callbacks |
| `s_cbCurrentVarsp` | `VerilatedVpioVar*` | Callback list | Value change monitoring |
| `s_cbReasonCbsp` | `PLI_INT32` (reason) | Callback list | Lifecycle & sync callbacks |

**Sources:** [include/verilated_vpi.cpp:360-435]()

---

## Variable Access

### Variable Handle Objects

`VerilatedVpioVar` represents individual variables within a scope:
- `m_varp`: Points to metadata (`VerilatedVar`).
- `m_scopep`: Points to containing `VerilatedScope`.
- `m_varDatap`: Direct memory pointer into the generated model's instance storage.
- `m_prevDatap`: Cached previous value buffer used for detecting value changes.

**Sources:** [include/verilated_vpi.cpp:360-422]()

### Value Read/Write Operations

`vpi_get_value()` and `vpi_put_value()` handle conversions between internal packed binary representations and standard VPI value formats (`vpiIntVal`, `vpiVectorVal`, `vpiBinStrVal`, `vpiHexStrVal`, etc.).

```mermaid
graph TB
    subgraph "ValueAccessFlow"
        PUT["vpi_put_value(vpiHandle, s_vpi_value*, p_time, PLI_INT32 flags)"]
        PARSE["Parse s_vpi_value format (Int, Vector, BinStr, HexStr)"]
        WRITE["Write bits to VerilatedVpioVar::m_varDatap"]
        SET_DIRTY["VerilatedVpi::evalNeeded() set to true"]
        
        GET["vpi_get_value(vpiHandle, s_vpi_value*)"]
        READ["Read bits from VerilatedVpioVar::m_varDatap"]
        FORMAT["Format into requested s_vpi_value format"]
    end
    
    PUT --> PARSE --> WRITE --> SET_DIRTY
    GET --> READ --> FORMAT
```

When `vpi_put_value()` modifies a signal, `evalNeeded()` is flagged true, informing the user harness that `eval()` must be run to propagate changes.

**Sources:** [include/verilated_vpi.cpp:1134-1653]()

---

## Scope Navigation

Verilator registers hierarchical scopes as `VerilatedScope` objects during model initialization. VPI functions interact with them via:
- `vpi_handle_by_name()`: Resolves hierarchical paths using `VerilatedScopeNameMap`.
- `vpi_iterate()` / `vpi_scan()`: Traverse submodules, variables, and ports.
- `vpi_handle(vpiParent, scope)`: Retrieve parent scope handles.

**Sources:** [include/verilated_vpi.cpp:331-390](), [include/verilated_vpi.cpp:775-890]()

---

## VPI Function Implementation Details

Key VPI functions map directly to runtime handle methods:

| VPI Function | Implementation Target | Description |
| ------------ | --------------------- | ----------- |
| `vpi_get()` | `VerilatedVpio::dovpi_get()` | Query object attributes (size, type, direction). |
| `vpi_get_value()` | `VerilatedVpioVar::dovpi_get_value()` | Retrieve current signal value. |
| `vpi_put_value()` | `VerilatedVpioVar::dovpi_put_value()` | Assign new value to signal. |
| `vpi_handle()` | `VerilatedVpio::dovpi_handle()` | Traverse relationships (parent, module). |
| `vpi_iterate()` | `VerilatedVpio::dovpi_iterate()` | Create iterator for children/variables. |
| `vpi_scan()` | `VerilatedVpio::dovpi_scan()` | Advance iterator. |
| `vpi_register_cb()` | `vpi_register_cb()` | Register timed, value, or event callback. |

**Sources:** [include/verilated_vpi.cpp:2720-3570]()

---

## Integration with Generated Code

During code generation, `V3EmitCSyms` emits model initialization code that registers scopes and variables into runtime tables (`VlVarTableEntry`, `VerilatedScope`).

```mermaid
sequenceDiagram
    participant Gen as Generated Model Code (__Vconfigure)
    participant Syms as VerilatedSyms
    participant Scope as VerilatedScope
    participant Context as VerilatedContext
    
    Gen->>Syms: Construct symbol table
    Gen->>Scope: Initialize scope with scopeInsert()
    Gen->>Scope: Insert variables via varsInsertFromTable()
    Scope->>Context: Register scope name in VerilatedScopeNameMap
    Note over Context: VPI lookups can now resolve hierarchical names
```

This registration links external VPI handles directly to internal model storage offsets.

**Sources:** [src/V3EmitCSyms.cpp:518-526](), [include/verilated.h:173-184]()

---

## Error Handling

VPI errors use thread-local error state managed through `VerilatedVpiError::error_info()`.
- Macros such as `VL_VPI_ERROR_`, `VL_VPI_WARNING_`, and `VL_VPI_INTERNAL_` record error codes, source files, and line numbers.
- If a user-defined error callback is registered via `vpi_register_cb(cbError, ...)`, errors are routed to it; otherwise, they default to standard error output.
- `VerilatedContext::vpiErrorFatal()` determines whether errors trigger an immediate fatal simulation abort.

**Sources:** [include/verilated_vpi.cpp:54-62](), [include/verilated_vpi.cpp:436-552]()

---

## Thread Safety

All VPI functions are marked with `VL_MT_UNSAFE_ONE` (defined in `include/verilatedos.h`), meaning they are **not thread-safe** and must be invoked exclusively from the main simulation thread.

**Sources:** [include/verilated_vpi.h:41-70](), [include/verilatedos.h:138-163]()

---

# Summary

The Verilator VPI implementation provides an IEEE 1364-compliant interface featuring:
- Custom-allocated `VerilatedVpio` handle objects with magic number validation.
- Comprehensive callback dispatch for time and value-change events (`VerilatedVpi`).
- Flexible variable read/write support across multiple formats.
- Tight integration with generated symbol tables (`VlVarTableEntry`) and scopes.
- Thread-safe separation requiring calls from the main simulation thread.

**Sources:**  
[include/verilated_vpi.cpp:1-174, 331-435, 775-890, 1134-1653, 2720-3570]()  
[include/verilated_vpi.h:1-72]()  
[src/V3EmitCSyms.cpp:518-526]()  
[include/verilated.h:173-184]()

---

# Page: DPI Interface

# DPI Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/.gitignore](include/.gitignore)
- [include/verilated_config.h.in](include/verilated_config.h.in)
- [include/vltstd/svdpi.h](include/vltstd/svdpi.h)
- [include/vltstd/vpi_user.h](include/vltstd/vpi_user.h)
- [test_regress/t/t_attr.py](test_regress/t/t_attr.py)
- [test_regress/t/t_attr.v](test_regress/t/t_attr.v)
- [test_regress/t/t_delay_timing.py](test_regress/t/t_delay_timing.py)
- [test_regress/t/t_dpi_context.py](test_regress/t/t_dpi_context.py)
- [test_regress/t/t_dpi_context.v](test_regress/t/t_dpi_context.v)
- [test_regress/t/t_dpi_context_c.cpp](test_regress/t/t_dpi_context_c.cpp)
- [test_regress/t/t_dpi_display_c.cpp](test_regress/t/t_dpi_display_c.cpp)
- [test_regress/t/t_dpi_export.v](test_regress/t/t_dpi_export.v)
- [test_regress/t/t_dpi_export_c.cpp](test_regress/t/t_dpi_export_c.cpp)
- [test_regress/t/t_dpi_export_scope_bad.cpp](test_regress/t/t_dpi_export_scope_bad.cpp)
- [test_regress/t/t_dpi_export_scope_bad.out](test_regress/t/t_dpi_export_scope_bad.out)
- [test_regress/t/t_dpi_export_scope_bad.py](test_regress/t/t_dpi_export_scope_bad.py)
- [test_regress/t/t_dpi_import.v](test_regress/t/t_dpi_import.v)
- [test_regress/t/t_dpi_import_c.cpp](test_regress/t/t_dpi_import_c.cpp)
- [test_regress/t/t_dpi_sys_c.cpp](test_regress/t/t_dpi_sys_c.cpp)
- [test_regress/t/t_flag_ldflags_c.cpp](test_regress/t/t_flag_ldflags_c.cpp)
- [test_regress/t/t_gate_basic.py](test_regress/t/t_gate_basic.py)
- [test_regress/t/t_gate_basic.v](test_regress/t/t_gate_basic.v)
- [test_regress/t/t_gate_basic_specify_bad.py](test_regress/t/t_gate_basic_specify_bad.py)
- [test_regress/t/t_gate_basic_timing.py](test_regress/t/t_gate_basic_timing.py)
- [test_regress/t/t_gate_delay_unsup.out](test_regress/t/t_gate_delay_unsup.out)
- [test_regress/t/t_gate_strength.v](test_regress/t/t_gate_strength.v)
- [test_regress/t/t_preproc_kwd.v](test_regress/t/t_preproc_kwd.v)
- [test_regress/t/t_risefall_delay.py](test_regress/t/t_risefall_delay.py)
- [test_regress/t/t_uvm_dpi.v](test_regress/t/t_uvm_dpi.v)
- [test_regress/t/t_uvm_dpi_v2017_1_0.out](test_regress/t/t_uvm_dpi_v2017_1_0.out)
- [test_regress/t/t_uvm_dpi_v2020_3_1.out](test_regress/t/t_uvm_dpi_v2020_3_1.out)
- [test_regress/t/t_vams_basic.v](test_regress/t/t_vams_basic.v)
- [test_regress/t/t_wrapper_context.cpp](test_regress/t/t_wrapper_context.cpp)
- [test_regress/t/uvm/v2017_1_0/dpi/uvm_dpi.h](test_regress/t/uvm/v2017_1_0/dpi/uvm_dpi.h)
- [test_regress/t/uvm/v2017_1_0/dpi/uvm_hdl_verilator.c](test_regress/t/uvm/v2017_1_0/dpi/uvm_hdl_verilator.c)
- [test_regress/t/uvm/v2020_3_1/dpi/uvm_dpi.h](test_regress/t/uvm/v2020_3_1/dpi/uvm_dpi.h)
- [test_regress/t/uvm/v2020_3_1/dpi/uvm_hdl_verilator.c](test_regress/t/uvm/v2020_3_1/dpi/uvm_hdl_verilator.c)

</details>



## Purpose and Scope

This page documents the SystemVerilog Direct Programming Interface (DPI) implementation in Verilator's runtime system and standard headers. DPI enables bidirectional interoperability between SystemVerilog code and C/C++ code, allowing:

- **DPI Import**: C functions callable from SystemVerilog (`C` -> `SystemVerilog`) via declarations in test benches or RTL modules [test_regress/t/t_dpi_import.v:36-54]()
- **DPI Export**: SystemVerilog functions/tasks callable from C (`SystemVerilog` -> `C`) via export statements and dispatcher generation [test_regress/t/t_dpi_export.v:25-76]()

The DPI interface relies on standard definitions in `include/vltstd/svdpi.h` [include/vltstd/svdpi.h:1-20]() and runtime support functions. For compiler-side DPI handling, see page 4.2 (Function and Task Processing). For the related VPI interface, see page 7.6.

Sources: [include/vltstd/svdpi.h:1-22](), [test_regress/t/t_dpi_import.v:29-55]()

## Architecture Overview

The DPI implementation integrates generated wrapper code, standard IEEE 1800 types, and runtime scope tracking.

```mermaid
graph TB
    subgraph "User Code Space"
        UIMPORT["C Functions<br/>(e.g. dpii_f_bit)"]
        UEXPORT["C Calls to SV<br/>(e.g. dpix_run_tests)"]
    end
    
    subgraph "IEEE Standard Space [include/vltstd/svdpi.h]"
        SVAPI["svGetScope()<br/>svSetScope()<br/>svGetArrayPtr()"]
        SVDPI["svBitVecVal<br/>svLogicVecVal<br/>svOpenArrayHandle"]
    end
    
    subgraph "Verilator Runtime Space [include/verilated_dpi.cpp]"
        DPIIMP["VerilatedDpiImp<br/>Scope Management<br/>Context Tracking"]
        CONVERT["Type Conversion<br/>VL_SET_*_SVBV<br/>VL_GET_*_SVBV"]
        SCOPE["VerilatedScope<br/>Scope Hierarchy"]
    end
    
    subgraph "Generated Code Space"
        IMPORTSTUB["Import Prototypes<br/>extern 'C'"]
        EXPORTDISP["Export Dispatchers<br/>__Vdpiimwrap_*"]
    end
    
    UIMPORT --> IMPORTSTUB
    UIMPORT --> SVAPI
    UEXPORT --> SVAPI
    UEXPORT --> EXPORTDISP
    
    SVAPI --> DPIIMP
    SVAPI --> CONVERT
    DPIIMP --> SCOPE
    CONVERT --> SCOPE
    
    IMPORTSTUB --> SCOPE
    EXPORTDISP --> SCOPE
```
Sources: [include/vltstd/svdpi.h:144-210](), [test_regress/t/t_dpi_import_c.cpp:40-60]()

## DPI Implementation Classes

### VerilatedDpiImp and Scope Management

`VerilatedDpiImp` manages the thread-local scope stack and scope name mappings. Thread-local storage ensures safe concurrent execution across multiple evaluation threads.

| Component | Purpose | Key Members / Functions |
|-----------|---------|-------------------------|
| Scope Stack | Track current DPI scope context | `t_s.m_stackp` (thread-local stack) [include/verilated_dpi.cpp:89-97]() |
| Scope Lookup | Fast scope resolution by name | `svGetScopeFromName()`, `svGetNameFromScope()` [test_regress/t/t_dpi_context_c.cpp:48-67]() |
| User Data | Associating user pointers with scopes | `svPutUserData()`, `svGetUserData()` [test_regress/t/t_dpi_context_c.cpp:86-142]() |

```mermaid
graph LR
    subgraph "Code Entity Space [include/vltstd/svdpi.h]"
        GETSCOPE["svGetScope()"]
        SETSCOPE["svSetScope(svScope)"]
        GETNAME["svGetNameFromScope(svScope)"]
        GETFROMNAME["svGetScopeFromName(const char*)"]
    end
    
    subgraph "Runtime Entity Space [include/verilated_dpi.cpp]"
        DPIIMP["VerilatedDpiImp"]
        STACK["t_s.m_stackp"]
        NAMEMAP["m_namemap"]
    end
    
    GETSCOPE --> DPIIMP
    SETSCOPE --> DPIIMP
    DPIIMP --> STACK
    GETFROMNAME --> NAMEMAP
```
Sources: [include/vltstd/svdpi.h:147-151](), [include/verilated_dpi.cpp:78-152](), [test_regress/t/t_dpi_context_c.cpp:48-67]()

## DPI Import Functions (C -> SystemVerilog)

DPI imports allow SystemVerilog models to invoke external C/C++ routines.

### Declaration and Implementation

In SystemVerilog, imports are declared using the `import "DPI-C"` keyword [test_regress/t/t_dpi_import.v:36-54]():
```systemverilog
import "DPI-C" pure function bit dpii_f_bit (input bit i);
import "DPI-C" context task dpii_t_void_context();
```

On the C/C++ side, the function is implemented matching the C linkage prototype [test_regress/t/t_dpi_import_c.cpp:41-100]():
```cpp
extern "C" unsigned char dpii_f_bit(unsigned char i) {
    return 0x1 & ~i;
}
```

If declared with `context`, the C function can query the calling scope using `svGetScope()` and inspect caller info via `svGetCallerInfo()` [test_regress/t/t_dpi_context_c.cpp:47-78]().

Sources: [test_regress/t/t_dpi_import.v:36-94](), [test_regress/t/t_dpi_import_c.cpp:40-100](), [test_regress/t/t_dpi_context_c.cpp:47-78]()

## DPI Export Functions (SystemVerilog -> C)

DPI exports allow C code to call functions defined within SystemVerilog modules.

```mermaid
sequenceDiagram
    participant CUser as C Function [test_regress/t/t_dpi_export_c.cpp]
    participant Disp as Export Dispatcher [Generated C++]
    participant Impl as Export Implementation [Generated SV-to-C++]
    
    CUser->>Disp: Call exported function (e.g. dpix_int123)
    Disp->>Disp: svGetScope() / setup context
    Disp->>Impl: Invoke __Vdpiimwrap_*
    Impl-->>Disp: Return result
    Disp-->>CUser: Return to C caller
```
Sources: [test_regress/t/t_dpi_export_c.cpp:102-123](), [test_regress/t/t_dpi_export.v:25-38]()

Functions exported via `export "DPI-C"` [test_regress/t/t_dpi_export.v:25-46]() generate C-linkage entry points that handle scope context switching before entering the translated SystemVerilog routines.

Sources: [test_regress/t/t_dpi_export.v:25-76](), [test_regress/t/t_dpi_export_c.cpp:34-60]()

## Open Arrays and Type Conversion

### Packed Arrays and Vectors

SystemVerilog packed arrays map to `svBitVecVal` (for 2-state vectors) or `svLogicVecVal` (for 4-state vectors containing `aval` and `bval` chunks) [include/vltstd/svdpi.h:90-100]():
```typedef struct t_vpi_vecval {
    uint32_t aval;
    uint32_t bval;
} s_vpi_vecval;
typedef s_vpi_vecval svLogicVecVal;
typedef uint32_t svBitVecVal;
```

### Array Dimension and Element Queries

Open arrays (`svOpenArrayHandle`) provide access to multidimensional or unsized arrays passed across the DPI boundary [include/vltstd/svdpi.h:150-220]():
- Query bounds: `svLeft()`, `svRight()`, `svLow()`, `svHigh()`, `svSize()`, `svDimensions()` [include/vltstd/svdpi.h:194-200]()
- Pointer access: `svGetArrayPtr()`, `svGetArrElemPtr()`, `svGetArrElemPtr1()`, `svGetArrElemPtr2()`, `svGetArrElemPtr3()` [include/vltstd/svdpi.h:206-220]()

```mermaid
graph TB
    HANDLE["svOpenArrayHandle"]
    QUERY["svDimensions(h)<br/>svSize(h, d)"]
    ELEM["svGetArrElemPtr1(h, idx)<br/>svGetArrElemPtr(h, i1, i2)"]
    PTR["void* array element pointer"]
    
    HANDLE --> QUERY
    HANDLE --> ELEM
    ELEM --> PTR
```
Sources: [include/vltstd/svdpi.h:147-220]()

## UVM Integration via DPI

Verilator supports UVM testbenches utilizing DPI-based PLI/DPI routines (such as `uvm_hdl_read` and `uvm_hdl_deposit`) [test_regress/t/t_uvm_dpi.v:69-145]() combined with VPI handles [test_regress/t/uvm/v2020_3_1/dpi/uvm_hdl_verilator.c:101-116](). These routines look up hierarchical paths using VPI name resolution and read/modify simulation variables.

Sources: [test_regress/t/t_uvm_dpi.v:69-198](), [test_regress/t/uvm/v2020_3_1/dpi/uvm_hdl_verilator.c:101-185]()

---

# Page: Tracing Infrastructure

# Tracing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/verilated.cpp](include/verilated.cpp)
- [include/verilated.h](include/verilated.h)
- [include/verilated_cov.cpp](include/verilated_cov.cpp)
- [include/verilated_cov.h](include/verilated_cov.h)
- [include/verilated_dpi.cpp](include/verilated_dpi.cpp)
- [include/verilated_dpi.h](include/verilated_dpi.h)
- [include/verilated_fst_c.cpp](include/verilated_fst_c.cpp)
- [include/verilated_fst_c.h](include/verilated_fst_c.h)
- [include/verilated_fst_sc.cpp](include/verilated_fst_sc.cpp)
- [include/verilated_fst_sc.h](include/verilated_fst_sc.h)
- [include/verilated_imp.h](include/verilated_imp.h)
- [include/verilated_save.cpp](include/verilated_save.cpp)
- [include/verilated_save.h](include/verilated_save.h)
- [include/verilated_sym_props.h](include/verilated_sym_props.h)
- [include/verilated_syms.h](include/verilated_syms.h)
- [include/verilated_trace.h](include/verilated_trace.h)
- [include/verilated_trace_imp.h](include/verilated_trace_imp.h)
- [include/verilated_vcd_c.cpp](include/verilated_vcd_c.cpp)
- [include/verilated_vcd_c.h](include/verilated_vcd_c.h)
- [include/verilated_vcd_sc.cpp](include/verilated_vcd_sc.cpp)
- [include/verilated_vcd_sc.h](include/verilated_vcd_sc.h)
- [include/verilated_vpi.cpp](include/verilated_vpi.cpp)
- [include/verilated_vpi.h](include/verilated_vpi.h)
- [include/verilatedos.h](include/verilatedos.h)
- [include/verilatedos_c.h](include/verilatedos_c.h)
- [src/V3EmitCSyms.cpp](src/V3EmitCSyms.cpp)
- [test_regress/t/t_vpi_var.cpp](test_regress/t/t_vpi_var.cpp)
- [test_regress/t/t_vpi_var.v](test_regress/t/t_vpi_var.v)
- [test_regress/t/t_vpi_var2.v](test_regress/t/t_vpi_var2.v)
- [test_regress/t/t_vpi_var3.v](test_regress/t/t_vpi_var3.v)

</details>



## Purpose and Scope

This document describes the **Tracing Infrastructure** in Verilator's runtime system. It covers the architecture, key classes, data flow, and implementation details for signal tracing, including both VCD (Value Change Dump) and FST (Fast Signal Trace) formats. The focus is on the runtime C++ infrastructure that enables efficient, thread-safe, and scalable signal tracing for Verilated models.

- For information about coverage collection at runtime, see [Coverage Runtime](#7.9).
- For details on how trace points are inserted during code generation, see [Tracing Instrumentation](#5.5).
- For the VPI/DPI interface, see [VPI Interface](#7.6) and [DPI Interface](#7.7).

Sources:  
- [include/verilated_cov.cpp:1-22]()  
- [include/verilated_vcd_c.cpp:1-22]()  
- [include/verilated_fst_c.cpp:1-22]()  

---

## Overview

Verilator's tracing system allows users to record signal changes during simulation for later analysis or waveform viewing. The infrastructure supports both VCD and FST formats, with a design that emphasizes high performance, thread safety, and minimal impact on simulation speed.

Key features include:

- **Format support:** VCD (`VerilatedVcdC`) and FST (`VerilatedFstC`)
- **Thread-safe tracing:** Parallel buffer management and offload threading
- **Activity-based filtering:** Only changed signals are recorded
- **CRTP-based design:** Code reuse and specialization for different formats

Sources:  
- [include/verilated_vcd_c.h:38-40]()  
- [include/verilated_fst_c.h:44-46]()  
- [include/verilated_trace.h:207-209]()  

---

## High-Level Architecture

### Diagram: Tracing System in the Runtime

```mermaid
flowchart TB
  subgraph "UserCode"
    MAIN["main.cpp"]
    MODEL["Vtop.cpp/h (Generated Model)"]
  end

  subgraph "TracingInfrastructure"
    TBASE["VerilatedTraceBaseC"]
    TVCD["VerilatedVcdC"]
    TFST["VerilatedFstC"]
    TBUF["VerilatedTraceBuffer"]
    OFFLOAD["VerilatedTraceOffloadBuffer"]
  end

  subgraph "FileOutput"
    VCD_FILE["VerilatedVcdFile"]
    FST_WRITER["fst::Writer (GTKWave FST)"]
  end

  MAIN --> MODEL
  MODEL --> TBASE
  TBASE --> TVCD
  TBASE --> TFST
  TVCD --> TBUF
  TFST --> TBUF
  TBUF --> OFFLOAD
  TVCD --> VCD_FILE
  TFST --> FST_WRITER
```

Sources:  
- [include/verilated_vcd_c.h:34-158]()  
- [include/verilated_fst_c.h:44-158]()  
- [include/verilated_trace.h:43-228]()  
- [include/verilated_vcd_c.cpp:77-451]()  
- [include/verilated_fst_c.cpp:71-187]()  

---

## Key Classes and Their Roles

| Class Name                          | File                      | Purpose                                                                                     |
|-----------------------------------|---------------------------|---------------------------------------------------------------------------------------------|
| `VerilatedTraceBaseC`              | `include/verilated_trace.h`   | Abstract base class for all trace file types; provides user-facing API                      |
| `VerilatedVcdC`                    | `include/verilated_vcd_c.h`   | User-facing VCD trace wrapper; owns internal VCD trace implementation                       |
| `VerilatedFstC`                    | `include/verilated_fst_c.h`   | User-facing FST trace wrapper; owns internal FST trace implementation                       |
| `VerilatedVcd`                    | `include/verilated_vcd_c.h`   | Internal VCD tracing implementation; CRTP subclass of `VerilatedTrace`                     |
| `VerilatedFst`                    | `include/verilated_fst_c.h`   | Internal FST tracing implementation; CRTP subclass of `VerilatedTrace`                     |
| `VerilatedTrace<T_Trace,T_Buffer>`| `include/verilated_trace.h`   | CRTP template providing shared tracing functionality between VCD and FST                    |
| `VerilatedVcdBuffer`               | `include/verilated_vcd_c.h`   | Buffering class for VCD trace encoded data                                                 |
| `VerilatedFstBuffer`               | `include/verilated_fst_c.h`   | Buffering class for FST trace encoded data                                                 |
| `VerilatedTraceBuffer<T_Buffer>`  | `include/verilated_trace.h`   | Template wrapper managing trace data buffers                                               |
| `VerilatedTraceOffloadBuffer<T_Buffer>` | `include/verilated_trace.h`   | Offload buffer enabling asynchronous write-out via worker thread                           |
| `VerilatedVcdFile`                 | `include/verilated_vcd_c.h`   | Virtual file abstraction for writing VCD data, supports file I/O or user-provided output   |
| `fst::Writer`                      | `include/verilated_fst_c.cpp` | GTKWave FST writer context, linked directly into Verilator                                 |

Sources:  
- [include/verilated_vcd_c.h:38-158, 179-228, 234-249]()  
- [include/verilated_fst_c.h:44-158]()  
- [include/verilated_trace.h:38-318]()  
- [include/verilated_fst_c.cpp:30-31, 76]()  

---

## Tracing Data Flow

### Diagram: Signal Change to File Output

```mermaid
sequenceDiagram
  participant "GeneratedModel" as MODEL
  participant "VerilatedTraceBaseC" as TBASE
  participant "VerilatedVcdC" as TRACE
  participant "VerilatedVcdBuffer" as TBUF
  participant "VerilatedVcdFile" as FILE

  MODEL->>TBASE: "dump(timeui)"
  TBASE->>TRACE: "executes format dump"
  TRACE->>TBUF: "writes encoded signal changes"
  TBUF-->>TRACE: "buffer full / time step boundary"
  TRACE->>FILE: "flushes / writes to disk"
```

Sources:  
- [include/verilated_vcd_c.cpp:94-451]()  
- [include/verilated_fst_c.cpp:79-187]()  
- [include/verilated_trace.h:216-227]()  

---

## Format Specialization and CRTP Design

Verilator uses the **Curiously Recurring Template Pattern (CRTP)** to implement the tracing infrastructure generically while retaining format-specific code specialization.

### Class Hierarchy Sketch

```text
VerilatedTraceBaseC (abstract, user-facing)
    ↓
VerilatedVcdC / VerilatedFstC (user wrappers)
    ↓ (aggregate ownership)
VerilatedVcd / VerilatedFst
    ↓ (inherits)
VerilatedTrace<VerilatedVcd, VerilatedVcdBuffer>
VerilatedTrace<VerilatedFst, VerilatedFstBuffer>
```

- `VerilatedTrace<T_Trace, T_Buffer>` provides common buffer management, threading mechanisms, and trace data handling.
- `T_Trace` format implements pure virtual hooks such as `emitTimeChange()`, called polymorphically.
- Buffers specialize to the data format (e.g., `VerilatedVcdBuffer` manages ASCII VCD codes and line endings).
- A single implementation header (`verilated_trace_imp.h`) is included with different macro definitions to instantiate format-specific implementations.

This design:
- Enables code reuse between different trace formats
- Allows efficient format-specific optimizations
- Centralizes threading and buffer pooling logic in one template

Sources:  
- [include/verilated_trace.h:226-318]()  
- [include/verilated_vcd_c.h:38-158, 179-228]()  
- [include/verilated_fst_c.h:44-119]()  

---

## Threading and Parallel Tracing

### Offload Worker and Buffering

To avoid trace overhead blocking the simulation, Verilator supports a parallel trace writing architecture:

- Each simulation thread has separate `VerilatedTraceBuffer<T>` for signal data collection.
- Buffers are acquired via `getTraceBuffer()` with no locking across multiple threads.
- When a buffer is complete, it is handed off via `commitTraceBuffer()` to a thread-safe queue.
- An offload worker thread dequeues trace buffers and writes them to the output file or device asynchronously.
- After writeout, buffers are recycled for reuse.

This architecture minimizes contention and buffers lock-free writes while maintaining thread safety for the file I/O.

### Diagram: Parallel Buffering and Offload

```mermaid
flowchart TB
  subgraph "SimulationThreads"
    T1["Thread 1"]
    T2["Thread 2"]
    TN["Thread N"]
  end
  
  subgraph "BufferPool"
    BUF1["VerilatedTraceBuffer"]
    BUF2["VerilatedTraceBuffer"]
    BUFN["VerilatedTraceBuffer"]
  end
  
  subgraph "OffloadInfrastructure"
    QUEUE["VerilatedThreadQueue"]
    OFFLOAD["Offload Worker Thread"]
  end
  
  subgraph "FileWriters"
    VCDFILE["VerilatedVcdFile::write"]
    FSTFILE["fst::Writer::emit*"]
  end
  
  T1 --> BUF1
  T2 --> BUF2
  TN --> BUFN
  
  BUF1 --> QUEUE
  BUF2 --> QUEUE
  BUFN --> QUEUE
  
  QUEUE --> OFFLOAD
  OFFLOAD --> VCDFILE
  OFFLOAD --> FSTFILE
  
  VCDFILE --> BUF1
  FSTFILE --> BUF1
```

Sources:  
- [include/verilated_trace.h:104-145, 226-318]()  
- [include/verilated_vcd_c.cpp:104-113, 207-214]()  
- [include/verilated_fst_c.cpp:71-127]()  

---

## Activity-Based Filtering

Tracing tracks signal changes efficiently by:

- Maintaining shadow copies of the last dumped signal states (`m_sigs_oldvalp`), per thread.
- Generated simulation code invokes `chg*()` methods which:
  - Compare current and old values,
  - Skip unchanged signals,
  - Mark activity for conditional trace emission.
- Supports `constDump()` for constants, `fullDump()` for all signals, and normal `dump()` calls for incremental dumping.
- Allows filtering to reduce trace file size and improve runtime performance.

Sources:  
- [include/verilated_vcd_c.cpp:180-182]()  
- [include/verilated_fst_c.cpp:81-82]()  

---

## User-Facing API

Typical tracing workflow:

```cpp
#include "verilated_vcd_c.h"
Vtop* top = new Vtop;
VerilatedVcdC* tfp = new VerilatedVcdC;
top->trace(tfp, 99);    // 99 = trace depth level
tfp->open("dump.vcd");  // Open trace file

// In simulation loop:
tfp->dump(main_time);

tfp->flush();
tfp->close();
```

Similar usage applies for `VerilatedFstC`.

Sources:  
- [include/verilated_vcd_c.h:115-132]()  

---

## File Output and Rollover

Both VCD and FST backends handle trace file output with buffering and file rollover support.

### VCD Output Details

- `VerilatedVcdFile` abstracts the output file descriptor or alternative I/O.
- Uses efficient POSIX write calls and internal buffers (`m_wrBufp`) to minimize overhead.
- Supports automatic file rollover when `m_rolloverSize` bytes are exceeded.
- Rollover filenames increment by `_cat0000`, `_cat0001`, etc.
- Provides virtual methods for clients to override file writing behavior.

### FST Output Details

- Uses GTKWave's `fstcpp` library compiled directly into the runtime.
- Supports LZ4 compression for efficient storage.
- Contains rich scope and enum type metadata to enhance post-processing visualization.

Both formats provide `open()`, `flush()`, and `close()` methods with thread safety.

Sources:  
- [include/verilated_vcd_c.h:48-62, 115-132]()  
- [include/verilated_vcd_c.cpp:78-187]()  
- [include/verilated_fst_c.cpp:29-31, 74-112]()  

---

## Mapping System Names to Code Entities

### Diagram: Code Entities and Relationships

```mermaid
classDiagram
  class VerilatedTraceBaseC {
    <<abstract>>
    +isOpen() bool
    +dump(timeui) void
    +flush() void
    +close() void
  }
  
  class VerilatedVcdC {
    -VerilatedVcd m_sptrace
    +open(filename) void
  }
  
  class VerilatedFstC {
    -VerilatedFst m_sptrace
    +open(filename) void
  }
  
  class VerilatedTrace {
    <<template>>
    #m_sigs_oldvalp
    +dump(timeui) void
    #getTraceBuffer()
  }
  
  class VerilatedVcd {
    -VerilatedVcdFile* m_filep
    -char* m_wrBufp
    +emitTimeChange() void
  }
  
  class VerilatedFst {
    -fst::Writer* m_fst
    +emitTimeChange() void
  }
  
  class VerilatedVcdFile {
    -int m_fd
    +open(name) bool
    +write(bufp, len) ssize_t
    +close() void
  }
  
  VerilatedTraceBaseC <|-- VerilatedVcdC
  VerilatedTraceBaseC <|-- VerilatedFstC
  VerilatedVcdC *-- VerilatedVcd
  VerilatedFstC *-- VerilatedFst
  VerilatedTrace <|-- VerilatedVcd
  VerilatedTrace <|-- VerilatedFst
  VerilatedVcd --> VerilatedVcdFile : writes to
  VerilatedVcd --> VerilatedVcdBuffer : uses
```

Sources:  
- [include/verilated_vcd_c.h:38-65, 115-132]()  
- [include/verilated_fst_c.h:44-119]()  
- [include/verilated_trace.h:38-318]()  

---

**References / Sources:**  
- [include/verilated_vcd_c.h]()  
- [include/verilated_vcd_c.cpp]()  
- [include/verilated_fst_c.h]()  
- [include/verilated_fst_c.cpp]()  
- [include/verilated_trace.h]()  
- [include/verilated.h]()  
- [include/verilated_threads.h]()

---

# Page: Coverage Runtime

# Coverage Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/verilated.cpp](include/verilated.cpp)
- [include/verilated.h](include/verilated.h)
- [include/verilated_cov.cpp](include/verilated_cov.cpp)
- [include/verilated_cov.h](include/verilated_cov.h)
- [include/verilated_dpi.cpp](include/verilated_dpi.cpp)
- [include/verilated_dpi.h](include/verilated_dpi.h)
- [include/verilated_fst_c.cpp](include/verilated_fst_c.cpp)
- [include/verilated_fst_c.h](include/verilated_fst_c.h)
- [include/verilated_imp.h](include/verilated_imp.h)
- [include/verilated_save.cpp](include/verilated_save.cpp)
- [include/verilated_save.h](include/verilated_save.h)
- [include/verilated_sym_props.h](include/verilated_sym_props.h)
- [include/verilated_syms.h](include/verilated_syms.h)
- [include/verilated_trace.h](include/verilated_trace.h)
- [include/verilated_trace_imp.h](include/verilated_trace_imp.h)
- [include/verilated_vcd_c.cpp](include/verilated_vcd_c.cpp)
- [include/verilated_vcd_c.h](include/verilated_vcd_c.h)
- [include/verilated_vpi.cpp](include/verilated_vpi.cpp)
- [include/verilated_vpi.h](include/verilated_vpi.h)
- [include/verilatedos.h](include/verilatedos.h)
- [include/verilatedos_c.h](include/verilatedos_c.h)
- [src/V3EmitCSyms.cpp](src/V3EmitCSyms.cpp)
- [test_regress/t/t_cover_line.out](test_regress/t/t_cover_line.out)
- [test_regress/t/t_cover_line.v](test_regress/t/t_cover_line.v)
- [test_regress/t/t_cover_line.vlt](test_regress/t/t_cover_line.vlt)
- [test_regress/t/t_cover_line_cc.info.out](test_regress/t/t_cover_line_cc.info.out)
- [test_regress/t/t_cover_line_trace.out](test_regress/t/t_cover_line_trace.out)
- [test_regress/t/t_cover_line_wide_ternary.out](test_regress/t/t_cover_line_wide_ternary.out)
- [test_regress/t/t_cover_line_wide_ternary.py](test_regress/t/t_cover_line_wide_ternary.py)
- [test_regress/t/t_cover_line_wide_ternary.v](test_regress/t/t_cover_line_wide_ternary.v)
- [test_regress/t/t_cover_toggle.out](test_regress/t/t_cover_toggle.out)
- [test_regress/t/t_cover_toggle.py](test_regress/t/t_cover_toggle.py)
- [test_regress/t/t_cover_toggle.v](test_regress/t/t_cover_toggle.v)
- [test_regress/t/t_cover_toggle__points.out](test_regress/t/t_cover_toggle__points.out)
- [test_regress/t/t_cover_toggle_min.info.out](test_regress/t/t_cover_toggle_min.info.out)
- [test_regress/t/t_dfg_result_var_ext_write.py](test_regress/t/t_dfg_result_var_ext_write.py)
- [test_regress/t/t_dfg_result_var_ext_write.v](test_regress/t/t_dfg_result_var_ext_write.v)
- [test_regress/t/t_inst_tree_inl0_pub1.py](test_regress/t/t_inst_tree_inl0_pub1.py)
- [test_regress/t/t_math_cond_short_circuit.py](test_regress/t/t_math_cond_short_circuit.py)
- [test_regress/t/t_math_cond_short_circuit.v](test_regress/t/t_math_cond_short_circuit.v)
- [test_regress/t/t_vlcov_info.info.out](test_regress/t/t_vlcov_info.info.out)
- [test_regress/t/t_vpi_var.cpp](test_regress/t/t_vpi_var.cpp)
- [test_regress/t/t_vpi_var.v](test_regress/t/t_vpi_var.v)
- [test_regress/t/t_vpi_var2.v](test_regress/t/t_vpi_var2.v)
- [test_regress/t/t_vpi_var3.v](test_regress/t/t_vpi_var3.v)

</details>



## Purpose and Scope

The Coverage Runtime subsystem provides the infrastructure for collecting and reporting functional coverage data during simulation. It implements coverage item registration, counter storage, and output file generation for coverage analysis. This page documents the runtime classes and mechanisms used by Verilator-generated code when the `--coverage` option is used.

For information about how coverage is instrumented during code generation, see [Coverage Instrumentation](#5.4). For general runtime infrastructure, see [Core Infrastructure](#7.1).

Sources: [include/verilated_cov.h:1-98](), [include/verilated_cov.cpp:1-46]()

---

## Architecture Overview

The coverage runtime is centered around `VerilatedCovContext`, which manages all coverage points collected during simulation. Coverage points are registered with key-value pairs that categorize them (e.g., filename, line number, type), and each point has an associated counter that increments during simulation.

**High-level Architecture Diagram**

```mermaid
graph TB
    GenCode["Generated Model Code<br/>(with coverage instrumentation)"]
    VerilatedCovContext["VerilatedCovContext<br/>(Public API)"]
    VerilatedCovImp["VerilatedCovImp<br/>(Implementation)"]
    VerilatedCovImpItem["Coverage Items<br/>VerilatedCovImpItem"]
    Counters["Counter Storage<br/>(in model memory)"]
    Output["Coverage Output File<br/>(.dat format)"]

    GenCode -->|"insert(counter, keys...)"| VerilatedCovContext
    GenCode -->|"increments"| Counters
    VerilatedCovContext -->|"delegates to"| VerilatedCovImp
    VerilatedCovImp -->|"manages"| VerilatedCovImpItem
    VerilatedCovImpItem -->|"references"| Counters
    VerilatedCovImp -->|"write()"| Output

    SymTable["Symbol Table<br/>__Vcoverage array"]
    GenCode -->|"declares"| SymTable
    SymTable -->|"contains"| Counters
```

Sources: [include/verilated_cov.h:1-98](), [include/verilated_cov.cpp:1-46](), [src/V3EmitCSyms.cpp:120-121]()

---

## Core Classes

### VerilatedCovContext

`VerilatedCovContext` is the main public-facing class for coverage functionality. Users interact with this class to write coverage data and clear counters.

**Key responsibilities:**
- Provide public API for coverage operations
- Manage coverage file output
- Control coverage aggregation behavior
- Own the implementation object (`VerilatedCovImp`)

**Key methods:**
- `write(const char* filename)` - Write coverage data to file [include/verilated_cov.h:79]()
- `zero()` - Reset all coverage counters to zero [include/verilated_cov.h:82]()
- `clear()` - Remove all coverage items [include/verilated_cov.h:85]()
- `forcePerInstance(bool)` - Control per-instance vs. global aggregation [include/verilated_cov.h:88]()

Sources: [include/verilated_cov.h:70-98](), [include/verilated_cov.cpp:278-295]()

### VerilatedCovImp

`VerilatedCovImp` is the internal implementation class that does the actual work. It maintains maps of coverage items and their associated keys/values.

**Internal data structures:**
- `m_valueIndexes` - Map from string values to unique integer indices [include/verilated_cov.cpp:109]()
- `m_indexValues` - Reverse map from indices back to strings [include/verilated_cov.cpp:110]()
- `m_items` - List of all registered coverage items [include/verilated_cov.cpp:111]()
- `m_mutex` - Protects concurrent access to coverage data [include/verilated_cov.cpp:108]()

**Coverage item insertion flow:**
```mermaid
graph LR
    Insert["insert() call"]
    Store["Store insertp"]
    Keys["key() calls"]
    Finish["inserti()"]

    Insert -->|"creates item"| Store
    Store -->|"add keys"| Keys
    Keys -->|"finalize"| Finish
    Finish -->|"adds to m_items"| ItemList["m_items list"]
```

Sources: [include/verilated_cov.cpp:101-126](), [include/verilated_cov.cpp:210-232]()

### VerilatedCovImpItem

Base class representing a single coverage item. Each coverage item has:
- An array of keys (e.g., `"type"`, `"filename"`, `"lineno"`) [include/verilated_cov.cpp:52]()
- An array of values corresponding to those keys [include/verilated_cov.cpp:53]()
- A reference to a counter in the generated model [include/verilated_cov.cpp:78]()

**Class hierarchy:**

```mermaid
classDiagram
    class VerilatedCovImpItem {
        +int m_keys[MAX_KEYS]
        +int m_vals[MAX_KEYS]
        +count() uint64_t*
        +zero()
    }

    class VerilatedCoverItemSpec~T~ {
        -T* m_countp
        +count() uint64_t
        +zero()
    }

    VerilatedCovImpItem <|-- VerilatedCoverItemSpec

    note for VerilatedCoverItemSpec "Templated for uint32_t,<br/>atomic&lt;uint32_t&gt;, etc."
```

The template specialization allows support for both single-threaded and multi-threaded counter types:
- `uint32_t*` for single-threaded models
- `std::atomic<uint32_t>*` for multi-threaded models

Sources: [include/verilated_cov.cpp:47-91]()

---

## Coverage Item Registration

### Registration Process

Coverage items are registered via the `insert()` and `key()` chain. The generated code calls these methods to register each coverage point:

**Step-by-step registration:**

```mermaid
sequenceDiagram
    participant GenCode as Generated Code
    participant API as VerilatedCovContext
    participant Impl as VerilatedCovImp
    participant Item as VerilatedCoverItemSpec

    GenCode->>API: insert(&counter, "type", "line")
    API->>Impl: inserti(&counter)
    Impl->>Item: new VerilatedCoverItemSpec(&counter)
    Note over Impl: Store as m_insertp

    GenCode->>API: key("filename", __FILE__)
    API->>Impl: keyi("filename", __FILE__)
    Note over Impl: Add to m_insertp->m_keys

    GenCode->>API: key("lineno", __LINE__)
    API->>Impl: keyi("lineno", __LINE__)

    GenCode->>API: (implicit finish)
    Impl->>Impl: m_items.push_back(m_insertp)
    Note over Impl: Item registered
```

Sources: [include/verilated_cov.cpp:210-232](), [include/verilated_cov.cpp:234-251]()

### Key-Value System

Coverage items are categorized using a key-value system. Each item can have up to 33 keys (defined by `VerilatedCovConst::MAX_KEYS` [include/verilated_cov.cpp:41]()).

**Common keys:**
- `"type"` - Type of coverage (e.g., `"line"`, `"toggle"`, `"block"`)
- `"filename"` - Source file containing the coverage point
- `"lineno"` - Line number in the source file
- `"hier"` - Hierarchical path to the coverage point
- `"comment"` - User-provided description

**Key compression:**
To reduce memory usage, keys and values are mapped to unique integer indices. The same string appearing multiple times is stored only once:

```mermaid
graph LR
    subgraph "String Space"
        S1["filename"]
        S2["lineno"]
        S3["test.v"]
        S4["100"]
    end

    subgraph "Index Space"
        I1["Index 1"]
        I2["Index 2"]
        I3["Index 3"]
        I4["Index 4"]
    end

    subgraph "Coverage Item"
        K["m_keys[0]=1<br/>m_keys[1]=2"]
        V["m_vals[0]=3<br/>m_vals[1]=4"]
    end

    S1 -.-> I1
    S2 -.-> I2
    S3 -.-> I3
    S4 -.-> I4

    I1 -.-> K
    I2 -.-> K
    I3 -.-> V
    I4 -.-> V
```

Sources: [include/verilated_cov.cpp:134-142](), [include/verilated_cov.cpp:39-44]()

---

## Counter Storage and Management

### Counter Declaration in Generated Code

When coverage is enabled, the generated code declares a coverage counter array in the symbol table:

```cpp
// In Vtop__Syms.h
uint32_t __Vcoverage[N];  // or std::atomic<uint32_t> for --threads
```

Each coverage point gets a unique index into this array. The generated code increments counters directly:

```cpp
// Example generated coverage code
++vlSymsp->__Vcoverage[42];  // Line coverage
```

Sources: [src/V3EmitCSyms.cpp:120-121]()

### Counter Types

The coverage system supports different counter types via the templated `VerilatedCoverItemSpec<T>`:

| Counter Type | Used When | Thread-Safe |
|--------------|-----------|-------------|
| `uint32_t` | Single-threaded models | No |
| `std::atomic<uint32_t>` | Multi-threaded models (`--threads`) | Yes |

The counter type is determined at code generation time based on `v3Global.opt.threads()`.

Sources: [include/verilated_cov.cpp:74-91](), [src/V3EmitCSyms.cpp:120-121]()

### Zero Operation

The `zero()` method resets all coverage counters to zero without removing the coverage items:

```mermaid
graph LR
    User["User calls<br/>coveragep()->zero()"]
    Iterate["Iterate m_items"]
    ZeroItem["Call item->zero()"]
    ResetCounter["*m_countp = 0"]

    User --> Iterate
    Iterate --> ZeroItem
    ZeroItem --> ResetCounter
```

This is useful for:
- Resetting coverage between test runs
- Clearing coverage after warm-up periods
- Differential coverage analysis

Sources: [include/verilated_cov.cpp:278-284]()

---

## Output File Generation

### File Format

Coverage data is written in a custom text-based format designed for easy parsing and tool integration. The format consists of key-value pairs followed by count values.

**File structure:**
```
'C'<key> '<value>'    # Key-value definition
...
'C'<key> '<value>' <count>  # Coverage point with count
```

**Example coverage file:**
```
'C' 'COMMENT' 'verilator coverage'
'C' 'filename' 'test.v'
'C' 'lineno' '42'
'C' 'type' 'line'
'C' 'hier' 'TOP.module1'
'01' '5'              # This point hit 5 times
```

Sources: [include/verilated_cov.cpp:400-539]()

### Write Process

The `write()` method serializes all coverage data to a file:

```mermaid
flowchart TD
    Start["write(filename)"]
    Lock["Acquire m_mutex"]
    Open["Open output file"]
    Header["Write header<br/>(version, date)"]
    Items["For each item<br/>in m_items"]
    Keys["Write keys/values"]
    Count["Write count()"]
    Close["Close file"]

    Start --> Lock
    Lock --> Open
    Open --> Header
    Header --> Items
    Items --> Keys
    Keys --> Count
    Count -->|more items| Items
    Count -->|done| Close
```

**Write implementation details:**
1. File opened with `std::ofstream` [include/verilated_cov.cpp:400-401]()
2. Header written with version and timestamp [include/verilated_cov.cpp:403-410]()
3. Keys written in ascending order for deterministic output [include/verilated_cov.cpp:412-420]()
4. Values compressed - only written once per unique value [include/verilated_cov.cpp:422-430]()
5. Coverage counts obtained via `item->count()` [include/verilated_cov.cpp:432-433]()
6. File closed and flushed [include/verilated_cov.cpp:435]()

Sources: [include/verilated_cov.cpp:400-539]()

### Aggregation Modes

Coverage can be aggregated in two modes controlled by `forcePerInstance()`:

| Mode | Behavior | Use Case |
|------|----------|----------|
| Global (default) | Aggregate counts across all instances | Standard coverage collection |
| Per-instance | Keep separate counts per instance | Debugging specific instances |

The aggregation is determined during coverage item insertion by checking hierarchy information.

Sources: [include/verilated_cov.cpp:262-276](), [include/verilated_cov.cpp:216-232]()

---

## Integration with Generated Code

### Symbol Table Integration

The coverage runtime integrates with the generated model through the symbol table class (`Vtop__Syms`):

**Generated code structure:**
```cpp
// In Vtop__Syms.h
class Vtop__Syms : public VerilatedSyms {
    uint32_t __Vcoverage[NUM_COVERAGE_BINS];  // Coverage counters

    void __Vconfigure(bool first);  // Registers coverage items
};

// In Vtop__Syms.cpp
void Vtop__Syms::__Vconfigure(bool first) {
    if (first) {
        // Register coverage items
        VerilatedCovContext* covp = _vm_contextp__->coveragep();
        covp->insert(&__Vcoverage[0], "type", "line");
        covp->key("filename", "test.v");
        covp->key("lineno", "42");
        // ... more items
    }
}
```

Sources: [src/V3EmitCSyms.cpp:120-121]()

### Initialization Flow

```mermaid
sequenceDiagram
    participant User as User Code
    participant Model as Vtop
    participant Syms as Vtop__Syms
    participant Ctx as VerilatedContext
    participant Cov as VerilatedCovContext

    User->>Model: new Vtop(contextp)
    Model->>Syms: new Vtop__Syms(contextp)
    Syms->>Ctx: coveragep()
    Ctx->>Cov: new VerilatedCovContext()
    Note over Cov: Coverage context created

    Syms->>Syms: __Vconfigure(first=true)
    Syms->>Cov: insert/key calls
    Note over Cov: Coverage items registered

    Note over Model: Simulation runs
    Note over Syms: Counters increment

    User->>Cov: write("coverage.dat")
    Note over Cov: Coverage written to file
```

Sources: [src/V3EmitCSyms.cpp:120-121](), [include/verilated_cov.cpp:210-232]()

### Runtime Coverage Collection

During simulation, coverage counters are incremented directly by the generated code:

```cpp
// Generated code example (from V3Coverage instrumentation)
void Vtop::_eval() {
    // Line coverage
    ++vlSymsp->__Vcoverage[42];

    // Toggle coverage
    if ((signal ^ oldSignal) & 0x1) {
        ++vlSymsp->__Vcoverage[43];
    }

    // Block coverage
    if (condition) {
        ++vlSymsp->__Vcoverage[44];
        // ... block code
    }
}
```

The runtime system only manages registration and output; counter incrementation is direct and has minimal overhead.

Sources: [src/V3EmitCSyms.cpp:120-121]()

---

## Thread Safety

The coverage runtime is designed to be thread-safe for multi-threaded simulations:

**Thread-safe components:**
- `VerilatedCovImp::m_mutex` protects all coverage metadata operations [include/verilated_cov.cpp:108]()
- `std::atomic<uint32_t>` counters used in `--threads` mode for lock-free increments [include/verilated_cov.cpp:74-91]()
- Registration occurs during `__Vconfigure()` before multi-threaded execution begins [src/V3EmitCSyms.cpp:120-121]()

**Thread-unsafe operations (by design):**
- Counter increments in single-threaded mode (using plain `uint32_t`)
- File writing (assumed to occur after simulation completes) [include/verilated_cov.cpp:400-539]()

Sources: [include/verilated_cov.cpp:101-126](), [src/V3EmitCSyms.cpp:120-121]()

---

## Public API Summary

### VerilatedCovContext Methods

| Method | Purpose | Thread-Safe |
|--------|---------|-------------|
| `write(const char*)` | Write coverage data to file | No (call after simulation) |
| `write(std::ostream&)` | Write coverage data to stream | No (call after simulation) |
| `zero()` | Reset all counters to zero | Yes (via mutex) |
| `clear()` | Remove all coverage items | Yes (via mutex) |
| `forcePerInstance(bool)` | Control aggregation mode | Yes (via mutex) |

### Usage Example

```cpp
#include "Vtop.h"
#include "verilated_cov.h"

int main() {
    VerilatedContext* contextp = new VerilatedContext;
    Vtop* top = new Vtop{contextp};

    // Run simulation
    while (!contextp->gotFinish()) {
        top->eval();
        // ... clock toggling, etc.
    }

    // Write coverage data
    VerilatedCovContext* covp = contextp->coveragep();
    covp->write("coverage.dat");

    // Cleanup
    delete top;
    delete contextp;
    return 0;
}
```

Sources: [include/verilated_cov.h:70-98](), [include/verilated.cpp:165-167]()

---

# Page: Development Infrastructure

# Development Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/issue.md](.github/ISSUE_TEMPLATE/issue.md)
- [.github/ISSUE_TEMPLATE/questions.md](.github/ISSUE_TEMPLATE/questions.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/actions/setup-venv/action.yml](.github/actions/setup-venv/action.yml)
- [.github/actions/update-pr-label/action.yml](.github/actions/update-pr-label/action.yml)
- [.github/actions/upload-pr-notification/action.yml](.github/actions/upload-pr-notification/action.yml)
- [.github/labels.toml](.github/labels.toml)
- [.github/workflows/contributor.yml](.github/workflows/contributor.yml)
- [.github/workflows/coverage.yml](.github/workflows/coverage.yml)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/format.yml](.github/workflows/format.yml)
- [.github/workflows/pages.yml](.github/workflows/pages.yml)
- [.github/workflows/pr-automation.yml](.github/workflows/pr-automation.yml)
- [.github/workflows/regression.yml](.github/workflows/regression.yml)
- [.github/workflows/reusable-build.yml](.github/workflows/reusable-build.yml)
- [.github/workflows/reusable-lint-py.yml](.github/workflows/reusable-lint-py.yml)
- [.github/workflows/reusable-rtlmeter-run.yml](.github/workflows/reusable-rtlmeter-run.yml)
- [.github/workflows/reusable-test.yml](.github/workflows/reusable-test.yml)
- [.github/workflows/rtlmeter.yml](.github/workflows/rtlmeter.yml)
- [AGENTS.md](AGENTS.md)
- [CMakeLists.txt](CMakeLists.txt)
- [Makefile.in](Makefile.in)
- [bin/verilator](bin/verilator)
- [ci/ci-coverage-report.bash](ci/ci-coverage-report.bash)
- [ci/ci-pages-notify.bash](ci/ci-pages-notify.bash)
- [ci/ci-pages.bash](ci/ci-pages.bash)
- [ci/ci-rtlmeter-cases.py](ci/ci-rtlmeter-cases.py)
- [ci/ci-rtlmeter-report.bash](ci/ci-rtlmeter-report.bash)
- [ci/ci-rtlmeter-report.py](ci/ci-rtlmeter-report.py)
- [configure.ac](configure.ac)
- [docs/AGENTS.md](docs/AGENTS.md)
- [docs/CONTRIBUTING.rst](docs/CONTRIBUTING.rst)
- [docs/guide/exe_verilator.rst](docs/guide/exe_verilator.rst)
- [docs/guide/install-cmake.rst](docs/guide/install-cmake.rst)
- [docs/guide/warnings.rst](docs/guide/warnings.rst)
- [include/AGENTS.md](include/AGENTS.md)
- [include/verilated.mk.in](include/verilated.mk.in)
- [nodist/fuzzer/actual_fail](nodist/fuzzer/actual_fail)
- [nodist/fuzzer/generate_dictionary](nodist/fuzzer/generate_dictionary)
- [python-dev-requirements.txt](python-dev-requirements.txt)
- [src/AGENTS.md](src/AGENTS.md)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/Makefile.in](src/Makefile.in)
- [src/Makefile_obj.in](src/Makefile_obj.in)
- [src/V3EmitMk.cpp](src/V3EmitMk.cpp)
- [src/V3Error.cpp](src/V3Error.cpp)
- [src/V3Error.h](src/V3Error.h)
- [src/V3FileLine.cpp](src/V3FileLine.cpp)
- [src/V3FileLine.h](src/V3FileLine.h)
- [src/V3Global.cpp](src/V3Global.cpp)
- [src/V3Global.h](src/V3Global.h)
- [src/V3Options.cpp](src/V3Options.cpp)
- [src/V3Options.h](src/V3Options.h)
- [src/Verilator.cpp](src/Verilator.cpp)
- [src/config_package.h.in](src/config_package.h.in)
- [src/config_rev](src/config_rev)
- [test_regress/AGENTS.md](test_regress/AGENTS.md)
- [test_regress/Makefile_obj](test_regress/Makefile_obj)
- [test_regress/t/t_concat_string.py](test_regress/t/t_concat_string.py)
- [test_regress/t/t_const_number_unsized_parse.py](test_regress/t/t_const_number_unsized_parse.py)
- [test_regress/t/t_flag_make_cmake_pch.py](test_regress/t/t_flag_make_cmake_pch.py)

</details>



This section covers the development infrastructure for building, testing, verifying, and maintaining Verilator. It spans user-facing build integrations ([Build System Integration](#8.1), [CMake Integration](#8.2)), developer testing frameworks ([Testing Framework](#8.3)), CI/CD automation pipelines ([CI/CD Pipeline](#8.4)), and companion tools and documentation generators ([Auxiliary Tools and Documentation](#8.5)).

As a parent page, this overview provides high-level architectural relationships. For comprehensive documentation on each topic, refer to the respective child pages.

```mermaid
graph TB
    DevInfra["Development Infrastructure<br/>bin/verilator configure.ac"]
    BuildSys["Build System Integration<br/>Makefile.in verilated.mk.in"]
    CMakeSys["CMake Integration<br/>CMakeLists.txt verilator-config.cmake.in"]
    TestFramework["Testing Framework<br/>test_regress/driver.py"]
    CICDPipeline["CI/CD Pipeline<br/>.github/workflows/*.yml"]
    AuxTools["Auxiliary Tools & Docs<br/>verilator_coverage docs/"]

    DevInfra --> BuildSys
    DevInfra --> CMakeSys
    DevInfra --> TestFramework
    DevInfra --> CICDPipeline
    DevInfra --> AuxTools
```
Sources: [bin/verilator:1-43](), [configure.ac:1-21](), [Makefile.in:1-121](), [CMakeLists.txt:1-212]()

---

## 8.1 Build System Integration

Verilator compiles Verilog code into C++ source files (`Vtop.h`, `Vtop.cpp`) and generates support artifacts such as `Vtop.mk`. Users integrate Verilator into traditional Make-based build environments by invoking the wrapper script `bin/verilator` with parameters like `-cc --exe --build` [bin/verilator:1-60](). The build process utilizes `include/verilated.mk` to orchestrate C++ compiler flags, source file splits (slow vs. fast code paths), and final executable linking.

For details, see [Build System Integration](#8.1).

```mermaid
graph TB
    UserMakefile["User Makefile<br/>examples/make_hello_c/Makefile"]
    VerilatorWrapper["Verilator Script<br/>bin/verilator"]
    VerilatedMk["Generated Make File<br/>include/verilated.mk"]
    Compiler["C++ Toolchain<br/>g++ / clang++"]
    Executable["Simulation Binary<br/>Vtop"]

    UserMakefile --> VerilatorWrapper
    VerilatorWrapper --> VerilatedMk
    VerilatedMk --> Compiler
    Compiler --> Executable
```
Sources: [bin/verilator:1-60](), [src/V3Options.cpp:65-109]()

---

## 8.2 CMake Integration

For modern C++ projects, Verilator provides native CMake support configured via `CMakeLists.txt` and exported through `verilator-config.cmake.in`. Projects can locate the compiler toolchain using `find_package(verilator)` and invoke the core `verilate()` macro to automatically parse Verilog sources, generate intermediate C++ models, parse JSON build manifests, and construct target libraries or executables.

For details, see [CMake Integration](#8.2).

```mermaid
graph TB
    CMakeUser["User CMake Project<br/>CMakeLists.txt"]
    FindVerilator["CMake Package Finder<br/>verilator-config.cmake"]
    VerilateMacro["Verilate Function<br/>verilate()"]
    JsonManifest["JSON Build Manifest<br/>*.tree.json"]

    CMakeUser --> FindVerilator
    FindVerilator --> VerilateMacro
    VerilateMacro --> JsonManifest
```
Sources: [CMakeLists.txt:1-212]()

---

## 8.3 Testing Framework

Verilator's regression testing suite is managed by `test_regress/driver.py`, a Python-based test orchestrator. It handles test discovery under `test_regress/t/`, scenario partitioning via hashsets (`--hashset`), parallel worker distribution using internal forking mechanisms, and status reporting. It ensures that compiler passes, lint rules, and runtime execution behaviors maintain correctness across single-threaded (`--vlt`), multi-threaded (`--vltmt`), and distributed scenarios.

For details, see [Testing Framework](#8.3).

```mermaid
graph TB
    DriverScript["Test Orchestrator<br/>test_regress/driver.py"]
    TestRunner["VlTest Execution Engine<br/>test_regress/t/"]
    ScenarioManager["Scenario & Hashset Filter<br/>--hashset=0/4"]
    ResultCollector["Status & Coverage Reporting<br/>obj_coverage/"]

    DriverScript --> TestRunner
    TestRunner --> ScenarioManager
    ScenarioManager --> ResultCollector
```
Sources: [python-dev-requirements.txt:1-35]()

---

## 8.4 CI/CD Pipeline

Continuous integration and delivery are implemented using GitHub Actions workflows located under `.github/workflows/`. These pipelines manage multi-platform build matrices (Linux, macOS, Windows), ASAN/gcov code coverage collection (`.github/workflows/coverage.yml`), RTLMeter performance benchmarking on industrial designs (`.github/workflows/rtlmeter.yml`), Docker image creation, and GitHub Pages report deployments.

For details, see [CI/CD Pipeline](#8.4).

```mermaid
graph TB
    GHWorkflow["GitHub Actions<br/>.github/workflows/build-test.yml"]
    ReusableBuild["Reusable Build Job<br/>.github/workflows/reusable-build.yml"]
    ReusableTest["Reusable Test Job<br/>.github/workflows/reusable-test.yml"]
    CoverageReport["Coverage & Metrics<br/>.github/workflows/coverage.yml"]

    GHWorkflow --> ReusableBuild
    ReusableBuild --> ReusableTest
    ReusableTest --> CoverageReport
```
Sources: [.github/workflows/coverage.yml:1-186]()

---

## 8.5 Auxiliary Tools and Documentation

Verilator includes a rich set of companion utility binaries and documentation generators. These include performance profiling utilities (`verilator_profcfunc`), trace file coverage processors (`bin/verilator_coverage`), execution timeline visualizers (`verilator_gantt`), AST tree diff tools (`verilator_difftree`), and cache analyzers (`verilator_ccache_report`). Documentation is built using Sphinx under `docs/`, and auxiliary licensing files are maintained under `LICENSES/`.

For details, see [Auxiliary Tools and Documentation](#8.5).

```mermaid
graph TB
    AuxBinaries["Companion Utilities<br/>bin/verilator_coverage"]
    SphinxDocs["Documentation Build<br/>docs/conf.py"]
    DevScripts["Developer Scripts<br/>nodist/"]

    AuxBinaries --> SphinxDocs
    SphinxDocs --> DevScripts
```
Sources: [Makefile.in:1-219]()

---

# Page: Build System Integration

# Build System Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [Makefile.in](Makefile.in)
- [bin/verilator](bin/verilator)
- [ci/ci-win-test.ps1](ci/ci-win-test.ps1)
- [configure.ac](configure.ac)
- [docs/guide/exe_verilator.rst](docs/guide/exe_verilator.rst)
- [docs/guide/install-cmake.rst](docs/guide/install-cmake.rst)
- [docs/guide/warnings.rst](docs/guide/warnings.rst)
- [examples/cmake_hello_c/CMakeLists.txt](examples/cmake_hello_c/CMakeLists.txt)
- [examples/cmake_hello_c/Makefile](examples/cmake_hello_c/Makefile)
- [examples/cmake_hello_sc/CMakeLists.txt](examples/cmake_hello_sc/CMakeLists.txt)
- [examples/cmake_hello_sc/Makefile](examples/cmake_hello_sc/Makefile)
- [examples/cmake_protect_lib/CMakeLists.txt](examples/cmake_protect_lib/CMakeLists.txt)
- [examples/cmake_protect_lib/Makefile](examples/cmake_protect_lib/Makefile)
- [examples/cmake_tracing_c/CMakeLists.txt](examples/cmake_tracing_c/CMakeLists.txt)
- [examples/cmake_tracing_c/Makefile](examples/cmake_tracing_c/Makefile)
- [examples/cmake_tracing_sc/CMakeLists.txt](examples/cmake_tracing_sc/CMakeLists.txt)
- [examples/cmake_tracing_sc/Makefile](examples/cmake_tracing_sc/Makefile)
- [examples/json_py/sub.v](examples/json_py/sub.v)
- [examples/make_hello_binary/top.v](examples/make_hello_binary/top.v)
- [examples/make_hello_c/Makefile](examples/make_hello_c/Makefile)
- [examples/make_hello_c/top.v](examples/make_hello_c/top.v)
- [examples/make_hello_sc/Makefile](examples/make_hello_sc/Makefile)
- [examples/make_hello_sc/top.v](examples/make_hello_sc/top.v)
- [examples/make_protect_lib/Makefile](examples/make_protect_lib/Makefile)
- [examples/make_protect_lib/secret_impl.v](examples/make_protect_lib/secret_impl.v)
- [examples/make_protect_lib/top.v](examples/make_protect_lib/top.v)
- [examples/make_tracing_c/Makefile](examples/make_tracing_c/Makefile)
- [examples/make_tracing_c/Makefile_obj](examples/make_tracing_c/Makefile_obj)
- [examples/make_tracing_c/sub.v](examples/make_tracing_c/sub.v)
- [examples/make_tracing_c/top.v](examples/make_tracing_c/top.v)
- [examples/make_tracing_sc/Makefile](examples/make_tracing_sc/Makefile)
- [examples/make_tracing_sc/Makefile_obj](examples/make_tracing_sc/Makefile_obj)
- [examples/make_tracing_sc/sub.v](examples/make_tracing_sc/sub.v)
- [examples/make_tracing_sc/top.v](examples/make_tracing_sc/top.v)
- [include/verilated.mk.in](include/verilated.mk.in)
- [nodist/fuzzer/actual_fail](nodist/fuzzer/actual_fail)
- [nodist/fuzzer/generate_dictionary](nodist/fuzzer/generate_dictionary)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/Makefile.in](src/Makefile.in)
- [src/Makefile_obj.in](src/Makefile_obj.in)
- [src/V3EmitMk.cpp](src/V3EmitMk.cpp)
- [src/V3Error.cpp](src/V3Error.cpp)
- [src/V3Error.h](src/V3Error.h)
- [src/V3FileLine.cpp](src/V3FileLine.cpp)
- [src/V3FileLine.h](src/V3FileLine.h)
- [src/V3Global.cpp](src/V3Global.cpp)
- [src/V3Global.h](src/V3Global.h)
- [src/V3Options.cpp](src/V3Options.cpp)
- [src/V3Options.h](src/V3Options.h)
- [src/Verilator.cpp](src/Verilator.cpp)
- [src/config_package.h.in](src/config_package.h.in)
- [src/config_rev](src/config_rev)
- [test_regress/CMakeLists.txt](test_regress/CMakeLists.txt)
- [test_regress/Makefile_obj](test_regress/Makefile_obj)
- [test_regress/t/t_EXAMPLE.v](test_regress/t/t_EXAMPLE.v)
- [test_regress/t/t_concat_string.py](test_regress/t/t_concat_string.py)
- [test_regress/t/t_const_number_unsized_parse.py](test_regress/t/t_const_number_unsized_parse.py)
- [test_regress/t/t_flag_make_cmake_pch.py](test_regress/t/t_flag_make_cmake_pch.py)

</details>



## Purpose and Scope

This page explains how users integrate Verilator into their hardware design and software simulation projects. It covers command-line execution via the Perl wrapper script `bin/verilator` [bin/verilator:1-178](), option parsing subsystems (`V3Options` [src/V3Options.cpp:19-29]()), build configuration mechanisms (`configure.ac` [configure.ac:1-21](), `CMakeLists.txt` [CMakeLists.txt:1-202]()), makefile layout templates (`verilated.mk` [include/verilated.mk.in:1-182](), `Makefile_obj.in` [src/Makefile_obj.in:1-100]()), and the reference implementation projects under `examples/` [Makefile.in:108-120]().

Sources: [bin/verilator:1-178](), [src/V3Options.cpp:19-29](), [configure.ac:1-21](), [CMakeLists.txt:1-202](), [include/verilated.mk.in:1-182](), [src/Makefile_obj.in:1-100](), [Makefile.in:108-120]()

---

## Command-Line Wrapper and Invocation Architecture

Verilator user invocation begins with the Perl driver script `bin/verilator` [bin/verilator:1-44](). This script guards against unbounded recursive re-entry using the `VERILATOR_RUNNING` environment variable [bin/verilator:30-43](), resolves the absolute installation path `VERILATOR_ROOT` [bin/verilator:90-102](), and configures debugging wrappers (such as `gdb`, `lldb`, `rr`, or `valgrind`) before launching the underlying C++ compiler binary `verilator_bin` [bin/verilator:121-178]().

### Command-Line Execution Flow

```mermaid
graph TD
    UserCmd[""UserCommand: verilator --cc --exe top.v""] --> PerlWrapper[""PerlScript: bin/verilator""]
    PerlWrapper --> EnvCheck[""CheckEnv: VERILATOR_ROOT lookup""]
    EnvCheck --> OptGather[""GetOptions: V3OptionsImp::m_lineArgs""]
    OptGather --> DebugLaunch[""DebuggerSelector: gdb / lldb / rr""]
    DebugLaunch --> CppBinary[""CppBinary: verilator_bin""]
    CppBinary --> OptParse[""CodeEntity: V3Options::parseOpts()""]
    OptParse --> PassExec[""CodeEntity: process()""]

    subgraph "Code Entity Space"
        CppBinary
        OptParse
        PassExec
    end
```
Sources: [bin/verilator:30-178](), [src/V3Options.cpp:65-110]()

Options are gathered and processed by `V3Options` [src/V3Options.cpp:19-29]() and its internal implementation class `V3OptionsImp` [src/V3Options.cpp:65-110](), which manages include directories (`m_incDirUsers`, `m_incDirFallbacks`), language extensions (`m_langExts`), and library extensions (`m_libExtVs`) [src/V3Options.cpp:70-79]().

Sources: [bin/verilator:1-178](), [src/V3Options.cpp:19-110]()

---

## Build System Configuration (`configure.ac` and `CMakeLists.txt`)

Verilator's own distribution build system supports both GNU Autotools (`configure.ac`) and CMake (`CMakeLists.txt`). These build configurations generate integration files distributed to users, including `verilated.mk` and `verilator-config.cmake` [configure.ac:1-20](), [CMakeLists.txt:1-202]().

### Configuration Asset Generation Pipeline

```mermaid
graph LR
    ConfigAC[""configure.ac""] --> GenMk[""include/verilated.mk""]
    CMakeTxt[""CMakeLists.txt""] --> GenCMake[""verilator-config.cmake""]
    GenMk --> UserMake[""UserProject: Vtop.mk""]
    GenCMake --> UserCMake[""UserProject: find_package(verilator)""]

    subgraph "Code Entity Space"
        GenMk
        GenCMake
    end
```
Sources: [configure.ac:1-20](), [CMakeLists.txt:1-202]()

The `configure.ac` script sets up package versioning, compiler warnings, static linking preferences for the core binary (`--disable-partial-static`), and memory allocators (`tcmalloc`, `jemalloc`, `dev-asan`) [configure.ac:45-115](). Similarly, `CMakeLists.txt` finds Python, Flex, Bison, configures package version files, and installs configuration exports [CMakeLists.txt:34-202]().

Sources: [configure.ac:1-115](), [CMakeLists.txt:34-202]()

---

## Generated Files and Orchestration (`verilated.mk`)

When `verilator` runs with `--cc`, it generates a set of C++ source and header files alongside a model-specific makefile fragment (e.g., `Vtop.mk`) via `V3EmitMk` [src/V3EmitMk.cpp](). 

### Generated Build Orchestration

```mermaid
graph TB
    subgraph "Generated Model Directory (obj_dir/)"
        Header[""Vtop.h""]
        FastCpp[""Vtop.cpp (Optimized -Os/-O3)""]
        SlowCpp[""Vtop__Slow.cpp (Low Opt)""]
        Syms[""Vtop__Syms.cpp""]
        ModelMake[""Vtop.mk (Generated Make Rules)""]
    end

    subgraph "Runtime & User Integration"
        VerilatedMk[""include/verilated.mk""] --> ModelMake
        VerilatedCpp[""VERILATOR_ROOT/include/verilated.cpp""] --> ModelMake
        UserMain[""User Testbench (sim_main.cpp)""] --> ModelMake
        ModelMake --> Executable[""Simulation Executable (Vtop)""]
    end
```
Sources: [include/verilated.mk.in:1-182](), [src/Makefile_obj.in:1-100]()

The runtime configuration template `include/verilated.mk.in` provides default definitions for C++ compilers (`CXX`), archiver (`AR`), compiler optimization profiles (`OPT_SLOW`, `OPT_FAST`, `OPT_GLOBAL`), preprocessor flags (`VK_CPPFLAGS_ALWAYS`), and rules for linking threading and tracing libraries [include/verilated.mk.in:15-182]().

Sources: [include/verilated.mk.in:1-182](), [src/Makefile_obj.in:1-100]()

---

## Make-Based Integration and `Makefile_obj` Layout

Projects integrating via traditional GNU Make typically employ a two-stage build pattern: a top-level Makefile invokes the `verilator` tool, and then recursively invokes `$(MAKE)` inside the generated object directory (`obj_dir/`) using `Vtop.mk` and user overrides (`Makefile_obj`) [examples/make_tracing_c/Makefile:1-100](), [examples/make_tracing_c/Makefile_obj:1-55]().

The `Makefile_obj` structure configures include paths, dependent runtime objects (`verilated.cpp`, `verilated_vcd_c.cpp`, etc.), and toolchain flags [src/Makefile_obj.in:1-100]().

Sources: [examples/make_tracing_c/Makefile:1-100](), [examples/make_tracing_c/Makefile_obj:1-55](), [src/Makefile_obj.in:1-100]()

---

## Example Projects (`examples/`)

Verilator includes self-contained example projects under the root `examples/` directory [Makefile.in:108-120](). These projects serve as reference templates for various integration modalities.

### Reference Example Subsystems

| Example Path | Integration Type | Key Features |
|---|---|---|
| `examples/make_hello_c` | GNU Make / C++ | Basic Verilation, `--exe --build` [Makefile.in:114]() |
| `examples/make_tracing_c` | GNU Make / C++ | VCD/FST tracing, coverage instrumentation [Makefile.in:117]() |
| `examples/make_hello_sc` | GNU Make / SystemC | SystemC module wrapping [Makefile.in:116]() |
| `examples/make_protect_lib` | GNU Make / IP Protection | Secure library packaging via `--protect-lib` [Makefile.in:119]() |
| `examples/cmake_hello_c` | CMake / C++ | `find_package(verilator)` and `verilate()` [Makefile.in:109]() |

Sources: [Makefile.in:108-120](), [examples/make_hello_c/Makefile:1-49](), [examples/make_tracing_c/Makefile:1-100]()

---

# Page: CMake Integration

# CMake Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)
- [ci/ci-install.bash](ci/ci-install.bash)
- [ci/ci-win-test.ps1](ci/ci-win-test.ps1)
- [docs/CONTRIBUTORS](docs/CONTRIBUTORS)
- [docs/guide/connecting.rst](docs/guide/connecting.rst)
- [docs/guide/contributors.rst](docs/guide/contributors.rst)
- [docs/guide/deprecations.rst](docs/guide/deprecations.rst)
- [docs/guide/example_binary.rst](docs/guide/example_binary.rst)
- [docs/guide/example_cc.rst](docs/guide/example_cc.rst)
- [docs/guide/example_dist.rst](docs/guide/example_dist.rst)
- [docs/guide/example_sc.rst](docs/guide/example_sc.rst)
- [docs/guide/exe_sim.rst](docs/guide/exe_sim.rst)
- [docs/guide/extensions.rst](docs/guide/extensions.rst)
- [docs/guide/faq.rst](docs/guide/faq.rst)
- [docs/guide/install.rst](docs/guide/install.rst)
- [docs/guide/languages.rst](docs/guide/languages.rst)
- [docs/guide/overview.rst](docs/guide/overview.rst)
- [docs/guide/simulating.rst](docs/guide/simulating.rst)
- [docs/guide/verilating.rst](docs/guide/verilating.rst)
- [docs/spelling.txt](docs/spelling.txt)
- [examples/cmake_hello_c/CMakeLists.txt](examples/cmake_hello_c/CMakeLists.txt)
- [examples/cmake_hello_c/Makefile](examples/cmake_hello_c/Makefile)
- [examples/cmake_hello_sc/CMakeLists.txt](examples/cmake_hello_sc/CMakeLists.txt)
- [examples/cmake_hello_sc/Makefile](examples/cmake_hello_sc/Makefile)
- [examples/cmake_protect_lib/CMakeLists.txt](examples/cmake_protect_lib/CMakeLists.txt)
- [examples/cmake_protect_lib/Makefile](examples/cmake_protect_lib/Makefile)
- [examples/cmake_tracing_c/CMakeLists.txt](examples/cmake_tracing_c/CMakeLists.txt)
- [examples/cmake_tracing_c/Makefile](examples/cmake_tracing_c/Makefile)
- [examples/cmake_tracing_sc/CMakeLists.txt](examples/cmake_tracing_sc/CMakeLists.txt)
- [examples/cmake_tracing_sc/Makefile](examples/cmake_tracing_sc/Makefile)
- [examples/make_hello_binary/.gitignore](examples/make_hello_binary/.gitignore)
- [examples/make_hello_binary/Makefile](examples/make_hello_binary/Makefile)
- [examples/make_hello_c/Makefile](examples/make_hello_c/Makefile)
- [examples/make_hello_sc/Makefile](examples/make_hello_sc/Makefile)
- [examples/make_protect_lib/Makefile](examples/make_protect_lib/Makefile)
- [examples/make_tracing_c/Makefile](examples/make_tracing_c/Makefile)
- [examples/make_tracing_c/Makefile_obj](examples/make_tracing_c/Makefile_obj)
- [examples/make_tracing_sc/Makefile](examples/make_tracing_sc/Makefile)
- [examples/make_tracing_sc/Makefile_obj](examples/make_tracing_sc/Makefile_obj)
- [test_regress/CMakeLists.txt](test_regress/CMakeLists.txt)
- [test_regress/t/t_hier_block_cmake/CMakeLists.txt](test_regress/t/t_hier_block_cmake/CMakeLists.txt)
- [test_regress/t/t_hier_block_cmake_symlink.py](test_regress/t/t_hier_block_cmake_symlink.py)
- [verilator-config.cmake.in](verilator-config.cmake.in)

</details>



## Purpose and Scope

This document describes Verilator's CMake integration system, which provides a modern, declarative interface for incorporating Verilator into CMake-based build systems. The integration centers on the `verilate()` function defined in `verilator-config.cmake.in` that automates HDL-to-C++ translation and compilation setup within CMake projects.

For information about traditional Make-based integration, see [Build System Integration](). For details on Verilator's internal testing infrastructure that uses CMake, see [Testing Framework]().

Sources: [verilator-config.cmake.in:1-20]()

## Overview

Verilator's CMake integration provides a package configuration script (`verilator-config.cmake.in`) that can be discovered via CMake's `find_package()` mechanism [verilator-config.cmake.in:5-8](). Once found, users can call the `verilate()` function to add Verilated modules to CMake targets [verilator-config.cmake.in:9-12](). The system handles:

- Invoking the `verilator_bin` binary through `VERILATOR_BIN` with appropriate flags [verilator-config.cmake.in:33-46]().
- Parsing Verilator's JSON manifest output using helper functions like `json_get_string()` and `json_get_bool()` to extract source lists and dependencies [verilator-config.cmake.in:205-255]().
- Registering generated C++ sources with CMake targets via target properties and source lists [verilator-config.cmake.in:610-635]().
- Setting up include directories and compile definitions [verilator-config.cmake.in:637-658]().
- Managing dependencies between HDL sources and generated files using `add_custom_command()` [verilator-config.cmake.in:417-454]().
- Supporting advanced features like tracing, coverage, threading, and SystemC [verilator-config.cmake.in:129-196]().

Sources: [verilator-config.cmake.in:1-52](), [verilator-config.cmake.in:205-255]()

## Basic User Workflow

```mermaid
graph TB
    subgraph NaturalLanguage["User Layer"]
        USER_CMAKE["User CMakeLists.txt"]
        FIND["find_package(verilator)"]
        ADD_EXEC["add_executable(simulator ...)"]
        VERILATE_CALL["verilate(simulator SOURCES top.v)"]
    end

    subgraph CodeEntitySpace["Code Entity Space (`verilator-config.cmake.in`)"]
        CONFIG_FILE["verilator-config.cmake"]
        VERILATOR_BIN["VERILATOR_BIN executable"]
        JSON_MANIFEST["JSON manifest output"]
        PARSE_FN["json_get_string() / json_get_bool()"]
        VCMAKE["Generated .cmake file"]
        CPP_SOURCES["Generated C++ sources"]
    end

    USER_CMAKE --> FIND
    FIND --> CONFIG_FILE
    CONFIG_FILE --> |"provides"| VERILATE_CALL
    USER_CMAKE --> ADD_EXEC
    USER_CMAKE --> VERILATE_CALL
    
    VERILATE_CALL --> |"invokes"| VERILATOR_BIN
    VERILATOR_BIN --> |"writes"| JSON_MANIFEST
    JSON_MANIFEST --> |"parsed by"| PARSE_FN
    PARSE_FN --> |"generates"| VCMAKE
    VCMAKE --> |"defines"| CPP_SOURCES
```

**Diagram: CMake Integration User Workflow (Natural Language to Code Entity Space)**

The typical user workflow follows these steps:

1. Call `find_package(verilator)` to locate the installed Verilator package [examples/cmake_hello_c/CMakeLists.txt:26-26]().
2. Create a CMake target (executable or library) with `add_executable()` or `add_library()` [examples/cmake_hello_c/CMakeLists.txt:35-35]().
3. Call `verilate()` on that target, specifying HDL sources [examples/cmake_hello_c/CMakeLists.txt:38-42]().
4. CMake invokes Verilator during configuration, which generates C++ code and metadata [verilator-config.cmake.in:417-454]().
5. The generated sources are automatically added to the target and compiled [verilator-config.cmake.in:610-635]().

Sources: [verilator-config.cmake.in:1-28](), [examples/cmake_hello_c/CMakeLists.txt:26-42]()

## Package Discovery and Setup

### VERILATOR_ROOT Resolution

The configuration script locates Verilator through the following precedence defined in `verilator-config.cmake.in`:

1. `VERILATOR_ROOT` environment variable [verilator-config.cmake.in:27-29]().
2. `VERILATOR_ROOT` CMake cache variable [verilator-config.cmake.in:31-31]().
3. Directory containing `verilator-config.cmake` itself [verilator-config.cmake.in:31-31]().

Once located, the script searches for the `verilator` binary via `find_program()` and defines `VERILATOR_BIN_COMMAND` wrapping it with Perl [verilator-config.cmake.in:33-46]().

Sources: [verilator-config.cmake.in:24-52]()

### Compiler Flag Detection

The script checks which compiler flags are supported by the current C++ compiler using `_verilator_check_cxx_compiler_flag()` and `_verilator_check_cxx_libraries()` [verilator-config.cmake.in:62-125](). Detected flags are stored in `VERILATOR_CFLAGS` and `VERILATOR_MT_CFLAGS` [verilator-config.cmake.in:116-123]().

Sources: [verilator-config.cmake.in:55-127]()

### Custom Target Properties

The script defines several custom CMake target properties using `define_property()` to track Verilator options:

| Property | Purpose | Code Reference |
|----------|---------|----------------|
| `VERILATOR_COVERAGE` | Coverage instrumentation enabled | [verilator-config.cmake.in:158-161]() |
| `VERILATOR_SYSTEMC` | SystemC output mode | [verilator-config.cmake.in:193-196]() |
| `VERILATOR_TRACE` | Tracing enabled (any format) | [verilator-config.cmake.in:165-168]() |
| `VERILATOR_TRACE_VCD` | VCD tracing enabled | [verilator-config.cmake.in:186-189]() |
| `VERILATOR_TRACE_FST` | FST tracing enabled | [verilator-config.cmake.in:172-175]() |
| `VERILATOR_TRACE_SAIF` | SAIF tracing enabled | [verilator-config.cmake.in:179-182]() |
| `VERILATOR_TRACE_STRUCTS` | Trace structs enabled | [verilator-config.cmake.in:200-203]() |
| `VERILATOR_TIMING` | Timing mode enabled | [verilator-config.cmake.in:151-154]() |

Sources: [verilator-config.cmake.in:135-204]()

## The verilate() Function

### Execution Flow and Manifest Processing

```mermaid
graph TB
    subgraph ExecutionFlow["Execution and Manifest Processing (`verilator-config.cmake.in`)"]
        PARSE["cmake_parse_arguments()"]
        EXEC["execute_process(VERILATOR_BIN_COMMAND)"]
        JSON_READ["json_get_string() / json_get_bool()"]
        GEN_FILE["Generate .cmake include file"]
        TARGET_SRC["target_sources()"]
    end

    PARSE --> EXEC
    EXEC --> JSON_READ
    JSON_READ --> GEN_FILE
    GEN_FILE --> TARGET_SRC
```

**Diagram: Verilate Execution and Manifest Processing Bridge**

When Verilator is invoked with `--make json`, it generates a JSON manifest file describing the build requirements. The `verilate()` function uses helper functions like `json_get_string()`, `json_get_bool()`, and `json_get_list()` to parse this file [verilator-config.cmake.in:205-255]().

Sources: [verilator-config.cmake.in:196-255](), [verilator-config.cmake.in:456-528]()

### Source File Organization and Compilation Flags

Generated C++ files are organized into categories (`CLASSES_SLOW`, `CLASSES_FAST`, `SUPPORT_SLOW`, `SUPPORT_FAST`, and `GLOBAL`) with different optimization levels assigned via `set_property(SOURCE ... PROPERTY COMPILE_FLAGS)` [verilator-config.cmake.in:610-723]().

Sources: [verilator-config.cmake.in:610-723]()

## Advanced Features

### SystemC Integration

```mermaid
graph TB
    subgraph SystemCSpace["SystemC Integration (`verilator_link_systemc`)"]
        CHECK_ROOT["Check SYSTEMC_ROOT / SYSTEMC_INCLUDE"]
        FIND_PKG["find_package(SystemCLanguage)"]
        IMPORTED["Verilator::systemc imported target"]
        LINK["target_link_libraries(TARGET Verilator::systemc)"]
    end

    CHECK_ROOT --> |"not found"| FIND_PKG
    CHECK_ROOT --> |"found"| IMPORTED
    FIND_PKG --> IMPORTED
    IMPORTED --> LINK
```

**Diagram: SystemC Linking Flow (`verilator_link_systemc`)**

The `verilator_link_systemc()` function links a target with SystemC libraries [verilator-config.cmake.in:756-858](). It searches for SystemC using environment variables like `SYSTEMC_ROOT` or CMake's `find_package(SystemCLanguage)` and creates an imported target `Verilator::systemc` [verilator-config.cmake.in:756-850]().

Sources: [verilator-config.cmake.in:756-858]()

### Protection Key Generation and Ccache

- **Protection Keys**: The `verilator_generate_key()` function generates a random key for `--protect-lib` by executing `verilator --generate-key` [verilator-config.cmake.in:860-871]().
- **Ccache Support**: Automatically detects and enables `ccache` by setting `RULE_LAUNCH_COMPILE` [verilator-config.cmake.in:355-384]().

Sources: [verilator-config.cmake.in:355-384](), [verilator-config.cmake.in:860-871]()

## Example Projects

Verilator includes several example projects under `examples/` that demonstrate CMake integration:

- `examples/cmake_hello_c`: Basic C++ simulation [examples/cmake_hello_c/CMakeLists.txt:1-42]()
- `examples/cmake_hello_sc`: Basic SystemC simulation [examples/cmake_hello_sc/CMakeLists.txt:1-44]()
- `examples/cmake_tracing_c`: C++ simulation with VCD tracing [examples/cmake_tracing_c/CMakeLists.txt:1-43]()
- `examples/cmake_tracing_sc`: SystemC simulation with VCD tracing [examples/cmake_tracing_sc/CMakeLists.txt:1-44]()
- `examples/cmake_protect_lib`: Demonstrates `--protect-lib` usage [examples/cmake_protect_lib/CMakeLists.txt:1-44]()

Sources: [examples/cmake_hello_c/CMakeLists.txt:1-42](), [examples/cmake_hello_sc/CMakeLists.txt:1-44](), [examples/cmake_tracing_c/CMakeLists.txt:1-43](), [examples/cmake_tracing_sc/CMakeLists.txt:1-44](), [examples/cmake_protect_lib/CMakeLists.txt:1-44]()

## Complete Example

A minimal `CMakeLists.txt` using Verilator:

```cmake
cmake_minimum_required(VERSION 3.19)
project(my_project)

find_package(verilator REQUIRED)

add_executable(sim sim_main.cpp)

verilate(sim
    COVERAGE
    TRACE_VCD
    SOURCES rtl/top.v rtl/sub.v
    VERILATOR_ARGS -Wall --assert
    INCLUDE_DIRS rtl
)
```

Sources: [examples/cmake_tracing_c/CMakeLists.txt:1-43](), [verilator-config.cmake.in:22-24]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [docs/internals.rst](docs/internals.rst)
- [docs/security.rst](docs/security.rst)
- [nodist/clang_check_attributes](nodist/clang_check_attributes)
- [test_regress/Makefile](test_regress/Makefile)
- [test_regress/driver.py](test_regress/driver.py)
- [test_regress/t/t_case_write1.out](test_regress/t/t_case_write1.out)
- [test_regress/t/t_case_write1_tasks.v](test_regress/t/t_case_write1_tasks.v)
- [test_regress/t/t_case_write2_tasks.v](test_regress/t/t_case_write2_tasks.v)
- [test_regress/t/t_dist_attributes/mt_disabled.cpp](test_regress/t/t_dist_attributes/mt_disabled.cpp)
- [test_regress/t/t_dist_attributes/mt_disabled.h](test_regress/t/t_dist_attributes/mt_disabled.h)
- [test_regress/t/t_dist_attributes/mt_enabled.cpp](test_regress/t/t_dist_attributes/mt_enabled.cpp)
- [test_regress/t/t_dist_attributes/mt_enabled.h](test_regress/t/t_dist_attributes/mt_enabled.h)
- [test_regress/t/t_dist_attributes_bad.out](test_regress/t/t_dist_attributes_bad.out)
- [test_regress/t/t_dist_copyright.py](test_regress/t/t_dist_copyright.py)
- [test_regress/t/t_dist_pl.py](test_regress/t/t_dist_pl.py)
- [test_regress/t/t_dist_whitespace.py](test_regress/t/t_dist_whitespace.py)
- [test_regress/t/t_func_noinl.v](test_regress/t/t_func_noinl.v)
- [test_regress/t/t_hier_task.v](test_regress/t/t_hier_task.v)
- [test_regress/t/t_lint_bsspace_bad.v](test_regress/t/t_lint_bsspace_bad.v)
- [test_regress/t/t_vpi_comb.py](test_regress/t/t_vpi_comb.py)
- [test_regress/t/t_vpi_comb.v](test_regress/t/t_vpi_comb.v)
- [test_regress/t/t_vpi_comb_corners.py](test_regress/t/t_vpi_comb_corners.py)
- [test_regress/t/t_vpi_comb_corners.v](test_regress/t/t_vpi_comb_corners.v)
- [test_regress/t/t_vpi_comb_protect_ids.cpp](test_regress/t/t_vpi_comb_protect_ids.cpp)
- [test_regress/t/t_vpi_comb_protect_ids.py](test_regress/t/t_vpi_comb_protect_ids.py)
- [test_regress/t/t_vpi_comb_trace.out](test_regress/t/t_vpi_comb_trace.out)
- [test_regress/test_diff.py](test_regress/test_diff.py)
- [test_regress/test_diff_ignore.txt](test_regress/test_diff_ignore.txt)

</details>



## Purpose and Scope

The Verilator testing framework is implemented primarily through `test_regress/driver.py`, a Python-based test orchestrator located in the `test_regress/` directory [test_regress/driver.py:1-35](). Its scope includes test discovery, scenario mapping, process-pooled parallel execution, individual test lifecycle management via `VlTest`, distribution lint verification, and aggregated status reporting.

Sources: [test_regress/driver.py:1-35](), [test_regress/Makefile:1-60]()

---

## 1. Overview and Orchestration (`driver.py`)

The test suite is driven by `test_regress/driver.py`, which is invoked via `test_regress/Makefile` using targets like `make test`, `make vlt`, or `make vltmt` [test_regress/Makefile:57-68](). It parses command-line arguments, sets up execution capabilities via `class Capabilities` and `class VtOs` [test_regress/driver.py:86-205](), and dispatches test jobs across available CPU cores.

The framework supports multiple "scenarios" that dictate which toolchains or compiler configurations are tested. These are mapped in the `All_Scenarios` dictionary [test_regress/driver.py:42-56]().

### Scenario Mapping

| Scenario Name | Description / Enabled Tags |
| :--- | :--- |
| `vlt` | Standard Verilator simulation and linting (`linter`, `simulator`, `simulator_st`, `vlt_all`, `vlt`) [test_regress/driver.py:53]() |
| `vltmt` | Multithreaded Verilator simulation (`simulator`, `vlt_all`, `vltmt`) [test_regress/driver.py:54]() |
| `dist` | Distribution and code quality lint tests (`dist`) [test_regress/driver.py:44]() |
| `iv`, `vcs`, `nc`, `xrun`, `xsim`, `ms`, `ghdl` | Third-party simulators for cross-verification [test_regress/driver.py:46-52]() |

Sources: [test_regress/driver.py:42-56](), [test_regress/Makefile:57-68]()

---

## 2. Test File Organization under `test_regress/t/`

All regression tests reside in `test_regress/t/`. A standard test case comprises several files following specific naming conventions:

*   **`t_*.py`**: The Python test driver script. It imports `vltest_bootstrap` and configures the test using the global `test` instance (an object of class `VlTest`) [test_regress/driver.py:61-68]().
*   **`t_*.v` / `t_*.sv`**: Verilog or SystemVerilog design sources.
*   **`t_*.cpp`**: Optional custom C++ testbench code or DPI function implementations.
*   **`t_*.out`**: Golden output files used to verify standard output or simulation logs against expected values.

Sources: [test_regress/driver.py:61-68](), [test_regress/t/t_dist_attributes_bad.out:1-74]()

---

## 3. Parallel Execution (`Forker` and Process Pooling)

The `Forker` class orchestrates concurrent test execution using Python's `multiprocessing` primitives, restricting parallelism to the affinity-determined core count (`VtOs.max_procs`) [test_regress/driver.py:103-112]() and `driver.py` command-line flags.

### Testing Framework Data Flow

```mermaid
graph TB
    subgraph "Orchestration Space"
        DRIVER["driver.py:main()"] --> RUNNER["class Runner"]
        RUNNER --> FORKER["class Forker"]
    end
    
    subgraph "Execution Space"
        FORKER --> JOB["class Forker.Job"]
        JOB --> VLTEST["class VlTest"]
        VLTEST --> RUNPY["runpy.run_path()"]
    end
    
    subgraph "System Entities"
        RUNPY --> TEST_PY["test_regress/t/t_*.py"]
        VLTEST --> VERILATOR["bin/verilator"]
        VERILATOR --> SIM_EXE["obj_dir/Vtop"]
    end
```
Sources: [test_regress/driver.py:1-50](), [test_regress/driver.py:264-377](), [test_regress/driver.py:384-654]()

Sources: [test_regress/driver.py:1-377]()

---

## 4. Test Lifecycle and `VlTest`

The `VlTest` class is instantiated for each test script, managing environment preparation, compilation, execution, and cleanup.

### Key `VlTest` Methods and Flow

*   `test.scenarios(tags)`: Declares scenario compatibility [test_regress/driver.py:1075-1087]().
*   `test.compile()`: Preprocesses and compiles Verilog sources via Verilator and invokes `make`/`cmake` [test_regress/driver.py:1608-1642]().
*   `test.execute()`: Executes the compiled simulation binary and checks exit codes [test_regress/driver.py:1644-1692]().
*   `test.lint()`: Invokes Verilator strictly in linter mode [test_regress/driver.py:1701-1720]().
*   `test._write_status()`: Serializes test outcome results for aggregation by the runner process [test_regress/driver.py:1571-1588]().

### VlTest Execution Sequence

```mermaid
sequenceDiagram
    participant J as class Forker.Job
    participant V as class VlTest
    participant P as runpy.run_path()
    participant C as compile() / execute()

    J->>V: _prep()
    V->>P: runpy.run_path(test_script)
    P->>V: test.compile()
    V->>C: invoke verilator & make
    P->>V: test.execute()
    V->>C: run simulation binary
    V->>J: _write_status() & exit
```
Sources: [test_regress/driver.py:1483-1699](), [test_regress/driver.py:1571-1588]()

Sources: [test_regress/driver.py:675-1720](), [test_regress/driver.py:1571-1588]()

---

## 5. Distribution Lint Tests (`dist` Scenario)

The `dist` scenario runs special validation scripts that enforce repository health, source code formatting, licensing compliance, and internal consistency.

*   **`t_dist_copyright.py`**: Verifies that every source file contains correct `SPDX-FileCopyrightText` and `SPDX-License-Identifier` tags [test_regress/t/t_dist_copyright.py:13-102]().
*   **`t_dist_whitespace.py`**: Enforces whitespace conventions, checking for trailing whitespace, prohibited tabs, non-ASCII characters, and consistent 2-space Verilog indentation [test_regress/t/t_dist_whitespace.py:33-158]().
*   **Attribute Consistency Checks**: Validates that C++ class definitions match thread-safety annotations (e.g., `MT_SAFE`, `PURE`, `ACQUIRE`) via `nodist/clang_check_attributes` [nodist/clang_check_attributes:80-177](), tested via regression files like `t_dist_attributes_bad.out` [test_regress/t/t_dist_attributes_bad.out:1-74]().

Sources: [test_regress/t/t_dist_copyright.py:1-103](), [test_regress/t/t_dist_whitespace.py:1-158](), [test_regress/t/t_dist_attributes_bad.out:1-74](), [nodist/clang_check_attributes:1-177]()

---

## 6. Status Reporting and Snapshot Diffing

The `Runner` class aggregates test outcomes (`ok_cnt`, `fail_cnt`, `skip_cnt`) and emits periodic summary blocks with ETA calculations [test_regress/driver.py:384-603](). 

Additionally, snapshot comparison tools (`test_regress/test_diff.py` and `test_regress/test_diff_ignore.txt`) allow developers to capture generated C++ output directories (`obj_vlt`, `obj_vltmt`, `obj_dist`) and diff them against known snapshots using `make test-snap` and `make test-diff` [test_regress/Makefile:96-107](), [test_regress/test_diff.py:1-156](), [test_regress/test_diff_ignore.txt:1-45]().

Sources: [test_regress/driver.py:384-603](), [test_regress/Makefile:96-107](), [test_regress/test_diff.py:1-156](), [test_regress/test_diff_ignore.txt:1-45]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/update-pr-label/action.yml](.github/actions/update-pr-label/action.yml)
- [.github/actions/upload-pr-notification/action.yml](.github/actions/upload-pr-notification/action.yml)
- [.github/workflows/contributor.yml](.github/workflows/contributor.yml)
- [.github/workflows/coverage.yml](.github/workflows/coverage.yml)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/format.yml](.github/workflows/format.yml)
- [.github/workflows/pages.yml](.github/workflows/pages.yml)
- [.github/workflows/pr-automation.yml](.github/workflows/pr-automation.yml)
- [.github/workflows/regression.yml](.github/workflows/regression.yml)
- [.github/workflows/reusable-build.yml](.github/workflows/reusable-build.yml)
- [.github/workflows/reusable-lint-py.yml](.github/workflows/reusable-lint-py.yml)
- [.github/workflows/reusable-rtlmeter-run.yml](.github/workflows/reusable-rtlmeter-run.yml)
- [.github/workflows/reusable-test.yml](.github/workflows/reusable-test.yml)
- [.github/workflows/rtlmeter.yml](.github/workflows/rtlmeter.yml)
- [.pre-commit-hooks.yaml](.pre-commit-hooks.yaml)
- [ci/ci-coverage-report.bash](ci/ci-coverage-report.bash)
- [ci/ci-pages-notify.bash](ci/ci-pages-notify.bash)
- [ci/ci-pages.bash](ci/ci-pages.bash)
- [ci/ci-rtlmeter-cases.py](ci/ci-rtlmeter-cases.py)
- [ci/ci-rtlmeter-report.bash](ci/ci-rtlmeter-report.bash)
- [ci/ci-rtlmeter-report.py](ci/ci-rtlmeter-report.py)
- [ci/docker/buildenv/Dockerfile](ci/docker/buildenv/Dockerfile)
- [ci/docker/buildenv/README.rst](ci/docker/buildenv/README.rst)
- [ci/docker/buildenv/build.sh](ci/docker/buildenv/build.sh)
- [ci/docker/run/Dockerfile](ci/docker/run/Dockerfile)
- [nodist/fuzzer/.gitignore](nodist/fuzzer/.gitignore)
- [nodist/fuzzer/all](nodist/fuzzer/all)
- [nodist/fuzzer/run](nodist/fuzzer/run)
- [nodist/fuzzer/setup_root](nodist/fuzzer/setup_root)
- [nodist/fuzzer/setup_user](nodist/fuzzer/setup_user)
- [nodist/fuzzer/wrapper.cpp](nodist/fuzzer/wrapper.cpp)

</details>



This document describes the Continuous Integration and Continuous Deployment (CI/CD) pipeline for the Verilator project. It covers the automated workflows, build and test matrices, code coverage instrumentation, performance benchmarking, artifact management, and related infrastructure. The focus is on the technical implementation, code entities, and workflow logic that ensure code quality and reliability for every change.

For information about the test suite structure and test harness logic, see [Testing Framework](#8.3). For details on build system integration and CMake usage, see [Build System Integration](#8.1).

---

## Purpose and Scope

The CI/CD pipeline automates the following for the Verilator repository:

- Building Verilator on multiple operating systems and compilers (GCC, Clang, MSVC) [.github/workflows/regression.yml:94-152]().
- Running a comprehensive test suite across a matrix of configurations [.github/workflows/regression.yml:167-202]().
- Measuring and reporting code coverage [.github/workflows/coverage.yml:5-152]().
- Benchmarking performance and detecting regressions via RTLMeter [.github/workflows/rtlmeter.yml:6-188]().
- Enforcing code formatting and linting standards [.github/workflows/format.yml:5-89]().
- Managing build and test artifacts [.github/workflows/reusable-build.yml:125-132]().
- Deploying documentation and coverage reports to GitHub Pages [.github/workflows/pages.yml:5-88]().

---

## High-Level CI/CD Architecture

The Verilator CI/CD system is implemented using GitHub Actions workflows, supported by custom shell scripts and reusable workflow templates. The architecture decouples build processes from test execution, enabling matrix distribution across multiple runner nodes.

### Diagram: CI/CD System Overview and Code Entities

```mermaid
flowchart TB
    subgraph "GitHub Actions Workflows"
        A1[".github/workflows/coverage.yml"]
        A2[".github/workflows/rtlmeter.yml"]
        A3[".github/workflows/format.yml"]
        A4[".github/workflows/docker.yml"]
        A5[".github/workflows/pages.yml"]
        A6[".github/workflows/pr-automation.yml"]
        A7[".github/workflows/regression.yml"]
    end

    subgraph "Reusable Workflow Templates"
        T1[".github/workflows/reusable-build.yml"]
        T2[".github/workflows/reusable-test.yml"]
        T3[".github/workflows/reusable-rtlmeter-run.yml"]
    end

    subgraph "CI Shell Scripts and Actions"
        S1["ci/ci-build.bash"]
        S2["ci/ci-test.bash"]
        S3["ci/ci-pages.bash"]
        S4[".github/actions/install-deps"]
        S5[".github/actions/setup-venv"]
        S6[".github/actions/artifact-cache"]
    end

    A1 --> T1
    A1 --> T2
    A2 --> T1
    A2 --> T3
    A5 --> S3
    
    T1 --> S1
    T2 --> S1
    T2 --> S2
    T3 --> S1
    T3 --> S2
    
    A6 -.-> A1
    A6 -.-> A2
    A6 -.-> A7

    A7 --> T1
    A7 --> T2
```

**Sources:**
- [.github/workflows/coverage.yml:2-150]()
- [.github/workflows/rtlmeter.yml:1-188]()
- [.github/workflows/pages.yml:1-88]()
- [.github/workflows/docker.yml:1-89]()
- [.github/workflows/pr-automation.yml:1-171]()
- [.github/workflows/regression.yml:1-202]()
- [.github/workflows/reusable-build.yml:1-132]()
- [.github/workflows/reusable-test.yml:1-135]()
- [.github/workflows/reusable-rtlmeter-run.yml:1-176]()

---

## Build and Test Matrix

The core of the CI/CD pipeline is the build and test matrix defined across regression and coverage workflows [.github/workflows/regression.yml:94-202]().

### Build Configuration

- **Operating Systems:** Ubuntu (26.04, 24.04, 22.04), macOS, and Windows [.github/workflows/regression.yml:94-152]().
- **Compilers:** GCC and Clang [.github/workflows/reusable-build.yml:10-18]().
- **Build Variants:** Default, warning as errors (`--ccwarn`), AddressSanitizer (`--dev-asan`), and gcov coverage instrumentation (`--dev-gcov`) [.github/workflows/reusable-build.yml:14-28]().
- **Caching:** `ccache` is configured to accelerate repeat builds [/.github/workflows/reusable-build.yml:74-91]().
- **Archival:** Binaries and installation trees are compressed using `tar` with Zstandard (`zstd`) for fast transfer between jobs [.github/workflows/reusable-build.yml:111-123]().

The build job is executed via `.github/workflows/reusable-build.yml` [/.github/workflows/reusable-build.yml:59-132]().

### Test Suites

- **Partitioning:** Tests are partitioned into suites such as `dist-vlt-0` through `dist-vlt-3` and `vltmt-*` to run in parallel [.github/workflows/regression.yml:179-193]().
- **Execution:** Test jobs download the build archive artifact, unpack it, set up a Python virtual environment, and invoke test orchestration scripts [.github/workflows/reusable-test.yml:58-106]().

Test execution is encapsulated in `.github/workflows/reusable-test.yml` [/.github/workflows/reusable-test.yml:53-135]().

### Diagram: Build and Test Execution Flow

```mermaid
flowchart TD
    subgraph "Build Phase"
        B_CFG["autoconf && ./configure"]
        B_MAKE["ci/ci-build.bash"]
        B_PACK["tar --zstd archive.tar.zst"]
    end

    subgraph "Test Phase"
        T_DLOAD["Download build archive"]
        T_UNPACK["tar --zstd extract"]
        T_VENV["Setup Python venv"]
        T_RUN["ci/ci-test.bash"]
    end

    B_CFG --> B_MAKE --> B_PACK --> T_DLOAD --> T_UNPACK --> T_VENV --> T_RUN
```

**Sources:**
- [.github/workflows/reusable-build.yml:59-132]()
- [.github/workflows/reusable-test.yml:51-135]()
- [.github/workflows/regression.yml:94-202]()

---

## Code Coverage Collection

Code coverage is collected by `.github/workflows/coverage.yml` [/.github/workflows/coverage.yml:5-152]().

1. **Build:** Verilator is compiled with gcov instrumentation (`dev-gcov: true`) [.github/workflows/coverage.yml:92]().
2. **Test:** Partitioned test suites execute and generate individual `.info` coverage files [.github/workflows/coverage.yml:109-119]().
3. **Publish:** Results are aggregated and published to Codecov [.github/workflows/coverage.yml:117-149]().
4. **Report:** HTML reports are generated for GitHub Pages deployment [.github/workflows/coverage.yml:150-186]().

**Sources:**
- [.github/workflows/coverage.yml:1-186]()
- [.github/workflows/reusable-test.yml:107-120]()

---

## RTLMeter Performance Testing

RTLMeter benchmarking runs daily or on pull request labeling (`pr: rtlmeter`) [.github/workflows/rtlmeter.yml:9-16]().

- **Workflow:** `.github/workflows/rtlmeter.yml` coordinates comparing new and old commit performance [/.github/workflows/rtlmeter.yml:109-154]().
- **Execution:** `.github/workflows/reusable-rtlmeter-run.yml` handles individual case compilation and execution timeouts [/.github/workflows/reusable-rtlmeter-run.yml:61-176]().

**Sources:**
- [.github/workflows/rtlmeter.yml:1-188]()
- [.github/workflows/reusable-rtlmeter-run.yml:1-176]()

---

## Docker Images

Verilator containers are built and pushed via `.github/workflows/docker.yml` on tagged releases or manual dispatch [/.github/workflows/docker.yml:10-24]().

- **Dockerfile:** `ci/docker/run/Dockerfile` defines the Ubuntu 24.04 runtime base image, installing dependencies like `flex`, `bison`, `ccache`, and compiling Verilator from source [ci/docker/run/Dockerfile:9-54]().
- **Platforms:** Supports multi-architecture builds (`linux/amd64`, `linux/arm64`) [.github/workflows/docker.yml:86]().

**Sources:**
- [.github/workflows/docker.yml:1-89]()
- [ci/docker/run/Dockerfile:1-59]()

---

## Pull Request Automation

Pull request workflows are managed by `.github/workflows/pr-automation.yml` [/.github/workflows/pr-automation.yml:5-171]().

- Automatically assigns labels (`pr: regression`, `pr: dev-coverage`) based on file modifications and PR state [/.github/workflows/pr-automation.yml:43-85]().
- Monitors merge conflicts and test completion status [/.github/workflows/pr-automation.yml:102-171]().

**Sources:**
- [.github/workflows/pr-automation.yml:1-171]()

---

## GitHub Pages Deployment

The Pages workflow (`.github/workflows/pages.yml`) publishes documentation and coverage metrics upon master pushes or coverage/RTLMeter run completions [/.github/workflows/pages.yml:8-14]().

- Uses `ci/ci-pages.bash` to bundle reports [ci/ci-pages.bash:1-20]().
- Deploys via `actions/deploy-pages` with automatic retry logic [.github/workflows/pages.yml:73-80]().

**Sources:**
- [.github/workflows/pages.yml:1-88]()

---

## Natural Language to Code Entity Space

### Diagram: CI/CD Activities to Implementation Workflows

```mermaid
flowchart TB
    subgraph "Activity Domain"
        ACT1["Build Pipeline"]
        ACT2["Regression Testing"]
        ACT3["Coverage Analysis"]
        ACT4["Performance Benchmarking"]
        ACT5["Containerization"]
    end

    subgraph "Workflow Implementation"
        W1[".github/workflows/reusable-build.yml"]
        W2[".github/workflows/regression.yml"]
        W3[".github/workflows/coverage.yml"]
        W4[".github/workflows/rtlmeter.yml"]
        W5[".github/workflows/docker.yml"]
    end

    ACT1 --> W1
    ACT2 --> W2
    ACT3 --> W3
    ACT4 --> W4
    ACT5 --> W5
```

**Sources:**
- [.github/workflows/reusable-build.yml:1-132]()
- [.github/workflows/regression.yml:1-202]()
- [.github/workflows/coverage.yml:1-186]()
- [.github/workflows/rtlmeter.yml:1-188]()
- [.github/workflows/docker.yml:1-89]()

---

**End of Section 8.4: CI/CD Pipeline**

---

# Page: Auxiliary Tools and Documentation

# Auxiliary Tools and Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/verilator_ccache_report](bin/verilator_ccache_report)
- [bin/verilator_coverage](bin/verilator_coverage)
- [bin/verilator_difftree](bin/verilator_difftree)
- [bin/verilator_gantt](bin/verilator_gantt)
- [bin/verilator_profcfunc](bin/verilator_profcfunc)
- [docs/.gitignore](docs/.gitignore)
- [docs/Makefile](docs/Makefile)
- [docs/bin/vl_sphinx_extract](docs/bin/vl_sphinx_extract)
- [docs/bin/vl_sphinx_fix](docs/bin/vl_sphinx_fix)
- [docs/guide/conf.py](docs/guide/conf.py)
- [docs/guide/exe_verilator_coverage.rst](docs/guide/exe_verilator_coverage.rst)
- [docs/guide/exe_verilator_gantt.rst](docs/guide/exe_verilator_gantt.rst)
- [docs/guide/exe_verilator_profcfunc.rst](docs/guide/exe_verilator_profcfunc.rst)
- [docs/guide/executables.rst](docs/guide/executables.rst)
- [include/verilated_cov_key.h](include/verilated_cov_key.h)
- [include/verilated_profiler.cpp](include/verilated_profiler.cpp)
- [include/verilated_profiler.h](include/verilated_profiler.h)
- [nodist/dot_importer](nodist/dot_importer)
- [nodist/install_test](nodist/install_test)
- [src/VlcBucket.h](src/VlcBucket.h)
- [src/VlcMain.cpp](src/VlcMain.cpp)
- [src/VlcOptions.h](src/VlcOptions.h)
- [src/VlcPoint.h](src/VlcPoint.h)
- [src/VlcSource.h](src/VlcSource.h)
- [src/VlcTest.h](src/VlcTest.h)
- [src/VlcTop.cpp](src/VlcTop.cpp)
- [src/VlcTop.h](src/VlcTop.h)
- [src/bisonpre](src/bisonpre)
- [src/vlcovgen](src/vlcovgen)
- [test_regress/t/t_ccache_report__ccache_report_initial.out](test_regress/t/t_ccache_report__ccache_report_initial.out)
- [test_regress/t/t_ccache_report__ccache_report_rebuild.out](test_regress/t/t_ccache_report__ccache_report_rebuild.out)
- [test_regress/t/t_covergroup_auto_bin_max_bad.out](test_regress/t/t_covergroup_auto_bin_max_bad.out)
- [test_regress/t/t_covergroup_auto_bin_max_bad.v](test_regress/t/t_covergroup_auto_bin_max_bad.v)
- [test_regress/t/t_gantt_io.dat](test_regress/t/t_gantt_io.dat)
- [test_regress/t/t_gantt_io.out](test_regress/t/t_gantt_io.out)
- [test_regress/t/t_gantt_io.vcd.out](test_regress/t/t_gantt_io.vcd.out)
- [test_regress/t/t_gantt_io_arm.dat](test_regress/t/t_gantt_io_arm.dat)
- [test_regress/t/t_gantt_io_arm.out](test_regress/t/t_gantt_io_arm.out)
- [test_regress/t/t_gantt_io_noproc.dat](test_regress/t/t_gantt_io_noproc.dat)
- [test_regress/t/t_gantt_io_noproc.out](test_regress/t/t_gantt_io_noproc.out)
- [test_regress/t/t_profcfunc.out](test_regress/t/t_profcfunc.out)

</details>



This page details the suite of auxiliary tools and documentation infrastructure that accompany the core Verilator codebase. These companion binaries and developer utilities enhance Verilator's usability in areas such as coverage analysis, performance profiling, detailed trace visualization, source difference inspection, build preprocessing, and installation testing. In addition, it describes the Sphinx-based documentation build system under `docs/`, licensing files under `LICENSES/`, and developer helper scripts located in `nodist/`. Each tool is described with technical detail on implementation, data flow, and key code components for in-depth understanding.

---

## 8.5.1 verilator_coverage: Coverage Analysis Tool

The `verilator_coverage` tool is a companion binary designed to process coverage data generated by Verilated models during simulation. It interprets coverage `.dat` files, aggregates hits on coverage points, and produces various reports and annotated source code listings.

### Overview and Purpose

`verilator_coverage` (invoked via the Perl wrapper `bin/verilator_coverage` calling the compiled C++ binary `verilator_coverage_bin`) reads coverage data files (`vlt_coverage.dat` or user-supplied) which track execution hits of Verilog coverage points during simulation. The tool enables:

- Annotated source output with coverage hit counts on source lines and points.
- Flat summary and hierarchical coverage reports (`VlcTop::printTypeSummary()`, `VlcTop::printHierarchyReport()`).
- Data merging and coverage data writing (`VlcTop::writeCoverage()`, `VlcTop::writeInfo()`).
- Filtering coverage records by type or hierarchies.

It supports options for minimal coverage thresholds (`--annotate-min`), including/excluding FSM reset arcs (`--include-reset-arcs`), and detailed point-wise annotations (`--annotate-points`).

### Implementation Details

At its core, `verilator_coverage` is implemented in C++ primarily by the `VlcTop` class in `src/VlcTop.cpp` and the main driver in `src/VlcMain.cpp`. Key features include:

- **Data Structures**: Coverage points are represented by `VlcPoint` objects (`src/VlcPoint.h`) that track hit counts (`m_count`), test coverage (`m_testsCovering`), and metadata keys embedded in names (`keyExtract()`).
- **Options Parsing**: `VlcOptions` parses and manages command-line options via `V3OptionParser`, enabling flags like `--annotate`, `--report`, and level filtering [src/VlcMain.cpp:78-125]().
- **Coverage Data Reading**: The tool reads coverage data files, collecting hit counts and associating them with coverage points (`VlcTop::readCoverage()`).
- **Reporting**: Reports and annotations are produced by iterating over coverage points and aggregating tally data (`Tally` class) by type (`line`, `toggle`, `branch`, `expr`, `fsm_state`, `fsm_arc`, `covergroup`) [src/VlcTop.cpp:46-72, 160-162]().
- **Annotation**: Annotated source listings prepend lines with symbols representing coverage status (`" "`, `"%"`, `"~"`, `"+"`, `"-"`) [docs/guide/exe_verilator_coverage.rst:73-84]().

### Dataflow Diagram: Coverage Analysis Using `verilator_coverage`

```mermaid
graph "CoverageDataflow"
    A["vlt_coverage.dat"] --> B["VlcTop::readCoverage() (src/VlcTop.cpp)"]
    D["VlcOptions::parseOptsList() (src/VlcMain.cpp)"] --> B
    B --> C["VlcPoint (src/VlcPoint.h)"]
    C --> E["VlcTop::printTypeSummary() / printHierarchyReport()"]
    C --> F["VlcTop::annotate()"]
```

### Notable Code Entities

| Component     | Responsibility                                   | Location                     |
|---------------|-------------------------------------------------|------------------------------|
| `VlcTop`      | Main coverage data aggregation and report logic | `src/VlcTop.cpp`              |
| `VlcOptions`  | Command-line option handling for coverage tool   | `src/VlcMain.cpp:43-125`      |
| `VlcPoint`    | Coverage point abstraction and metadata access   | `src/VlcPoint.h:38-151`       |
| `main()`      | CLI entry point, invocation of coverage processing | `src/VlcMain.cpp:144-196`   |

Sources: `src/VlcTop.cpp:19-186`, `src/VlcMain.cpp:43-125,144-196`, `src/VlcPoint.h:17-151`, `bin/verilator_coverage:1-243`, `docs/guide/exe_verilator_coverage.rst:1-220`

---

## 8.5.2 verilator_gantt: Execution Gantt Chart Generator

`verilator_gantt` is a Python-based tool (`bin/verilator_gantt`) to analyze and visualize execution traces from Verilated models. It reads profiling output logs, primarily in the `VLPROF` format generated by `VlExecutionProfiler` (`include/verilated_profiler.h`), and produces visualizations of task scheduling, CPU utilization, and thread execution timelines.

### Purpose and Features

- Parses detailed execution trace logs indicating thread activities (`VLPROFTHREAD`), microtasks (`MTASK_BEGIN`, `MTASK_END`), section pushes/pops (`SECTION_PUSH`, `SECTION_POP`), CPU usage, and scheduling waits (`THREAD_SCHEDULE_WAIT_BEGIN`) [bin/verilator_gantt:36-129]().
- Aggregates execution intervals (`ExecGraphIntervals`), waits, and execution graph statistics (`ExecGraphTime`, `WaitingTime`).
- Supports debugging with verbose outputs and generates summarized statistics for profiling model performance.

### Implementation Highlights

- The tool maintains global dictionaries and data structures:
  - `Sections`: Tracks hierarchical section push/pop events per thread [bin/verilator_gantt:14]().
  - `Threads`: Dictionary keyed by thread IDs, holding lists of record dicts [bin/verilator_gantt:16]().
  - `Mtasks`: Dictionary mapping microtasks (`(hier_block, mtask)`) with elapsed time and timestamps [bin/verilator_gantt:17]().
  - `Cpus`: Tracks CPU-specific information [bin/verilator_gantt:18]().
- Regular expressions parse event records, matching payloads for prediction starts, costs, and CPU IDs [bin/verilator_gantt:38-51]().

### Dataflow Diagram: Trace Processing in `verilator_gantt`

```mermaid
graph "GanttTraceFlow"
    A["VLPROF Trace Log File"] --> B["read_data() regex parser (bin/verilator_gantt)"]
    B --> C["Global Collections: Sections, Threads, Mtasks, Cpus"]
    C --> D["Interval & Wait Time Computation"]
    D --> E["Gantt Chart & Summary Statistics Output"]
```

### Key Python Variables and Data

| Identifier           | Description                                 |
|----------------------|---------------------------------------------|
| `Sections[thread]`   | OrderedDict of hierarchical section events |
| `Threads[thread]`    | List of record dicts with start/end, tasks  |
| `Mtasks[(hier_block, mtask)]` | Tracking mtask elapsed time and timestamps |
| `Cpus[cpu_id]`       | CPU utilization details                      |
| `Global`             | Aggregated stats and CPU info                |

Sources: `bin/verilator_gantt:1-148`, `include/verilated_profiler.h:42-144`

---

## 8.5.3 verilator_profcfunc: Profile Function Summarizer

This auxiliary tool is a Python script (`bin/verilator_profcfunc`) that parses output from profilers like `gprof` to summarize the time spent in individual functions, grouped by Verilog module or code type. Its goal is to help developers understand C++ runtime performance breakdowns for Verilated models.

### Functionality

- Reads a profiling dump line by line [bin/verilator_profcfunc:16-49]().
- Extracts timing percentages, cumulative seconds, self seconds, and number of calls.
- Categorizes functions into groups such as:
  - `VBlock`: Verilog blocks by module and line (matching `__PROF__...__l...`) [bin/verilator_profcfunc:88-96]().
  - `VCommon`: Common Verilated module code [bin/verilator_profcfunc:97-102]().
  - `VLib`: Verilated runtime libraries (`VL_*`, `_vl_*`, `Verilated`) [bin/verilator_profcfunc:103-107]().
  - `Prof`: Profiling overhead (`_mcount_private`) [bin/verilator_profcfunc:108-112]().
  - `C++`: Other non-Verilated C++ code [bin/verilator_profcfunc:113-117]().
- Prints a detailed summary table sorted by self seconds [bin/verilator_profcfunc:141-164]().

Sources: `bin/verilator_profcfunc:1-171`

---

## 8.5.4 verilator_difftree: Verilator Debug Tree Differ

`verilator_difftree` is a Python tool (`bin/verilator_difftree`) used to diff debugging tree output files (`.tree`) generated by Verilator for internal introspection of compilation and elaboration AST steps.

### Usage and Features

- Compares two `.tree` files or all common files between two directories [bin/verilator_difftree:24-56]().
- Filters out irrelevant pointer differences (e.g. `0x[a-f0-9]+` converted to `0x`), node IDs (`<e...>`), and line numbers when requested [bin/verilator_difftree:86-97]().
- Uses Unix `diff -u` on temporary filtered files to highlight semantic differences, returning exit code `0` if identical, `1` if different, and `2` on error [bin/verilator_difftree:58-83, 112]().

### Processing Outline

```mermaid
graph "DiffTreeFlow"
    A["Input File/Directory A"] --> F1["filterf() (bin/verilator_difftree)"]
    B["Input File/Directory B"] --> F2["filterf() (bin/verilator_difftree)"]
    F1 --> T1["Temp File A"]
    F2 --> T2["Temp File B"]
    T1 & T2 --> D["diff -u execution"]
    D --> E["Exit Code & Unified Diff Output"]
```

Sources: `bin/verilator_difftree:1-136`

---

## 8.5.5 verilator_ccache_report: ccache Statistics Reporter

`bin/verilator_ccache_report` is a helper script for profiling and reporting usage of `ccache` (compiler cache) statistics within Verilator development and test runs, assisting developers in evaluating compilation caching efficiency across build iterations.

Sources: `bin/verilator_ccache_report`

---

## 8.5.6 Documentation System: Sphinx Build Under `docs/`

Verilator's documentation is maintained using the Sphinx documentation generator located under the `docs/` directory. It includes user guides, developer documentation, and man pages in reStructuredText (`.rst`) format.

### Key Configuration

- `docs/guide/conf.py` sets Sphinx project metadata, themes, and extensions [docs/guide/conf.py:1-208]().
- The project uses `sphinx_rtd_theme` for HTML rendering [docs/guide/conf.py:119]().
- Automatically detects version information from `../../Makefile` or git commit logs (`get_vlt_version()`) [docs/guide/conf.py:22-36]().
- Configures nitpicky reference checking, numbering of figures (`numfig = True`), and exclusion patterns [docs/guide/conf.py:83-92]().

### Build Process

- Documentation is built using Sphinx Makefiles (`docs/Makefile`), producing HTML and manual pages.
- Custom extensions and extraction scripts (`docs/bin/vl_sphinx_extract`, `docs/bin/vl_sphinx_fix`) assist in generating API references and command-line option documentation.

Sources: `docs/guide/conf.py:1-208`

---

## 8.5.7 `nodist/` Developer Helper Scripts

The `nodist/` directory contains Python and Perl scripts that aid Verilator developers with local maintenance tasks, release automation, and integration tests.

### Notable Scripts

- `nodist/install_test`: Automates repeated installation and build test stages (`configure`, `make`, `make install`, verification of man pages, binaries under `bin/`, includes under `share/verilator/include`, and execution of example projects using installed paths) [nodist/install_test:16-82](). It verifies correct packaging and prefix handling without relying on in-tree build assumptions.

Sources: `nodist/install_test:1-145`

---

## 8.5.8 Build & Packaging Utilities: bisonpre

`src/bisonpre` is a Python preprocessor script used during Verilator's build process to wrap GNU Bison (`yacc`). 

### Implementation Highlights

- Cleanly invokes Bison with specified options (`-t`, `-d`, `-k`, `-v`, `-Wcounterexamples`) [src/bisonpre:27-42]().
- Post-processes Bison output files (`.output`, `.c`, `.h`) to fix compiler diagnostic pragmas, clean up state line numbers, inject token name helper functions (`BISONPRE_TOKEN_NAMES`), and resolve compatibility warnings across Bison versions [src/bisonpre:104-186]().

Sources: `src/bisonpre:1-196`

---

## 8.5.9 Licensing Files under `LICENSES/`

The `LICENSES/` directory houses standard licensing texts conforming to SPDX specifications (such as `LGPL-3.0-only.txt` and `Artistic-2.0.txt`), ensuring dual-licensing compliance under the GNU Lesser General Public License Version 3 or the Perl Artistic License Version 2.0 as stated across source headers [src/VlcTop.cpp:9-13]().

Sources: `src/VlcTop.cpp:9-13`

---

## Summary Diagram: Auxiliary Tools to Code Entities Mapping

```mermaid
graph "ToolMapping"
    subgraph CoverageSubsystem
        VCovBin["bin/verilator_coverage"] --> VlcMain["VlcMain.cpp (main)"]
        VlcMain --> VlcTop["VlcTop.cpp (VlcTop)"]
        VlcTop --> VlcPoint["VlcPoint.h (VlcPoint)"]
    end

    subgraph ProfilingSubsystem
        VGantt["bin/verilator_gantt"] --> VProfHeader["verilated_profiler.h (VlExecutionProfiler)"]
        VProfFunc["bin/verilator_profcfunc"] --> GprofOutput["gprof profile reports"]
    end

    subgraph DebuggingSubsystem
        VDiff["bin/verilator_difftree"] --> TreeFiles[".tree AST dump files"]
    end

    subgraph BuildAndDocs
        BisonPre["src/bisonpre"] --> BisonBin["GNU Bison parser generator"]
        SphinxDocs["docs/guide/conf.py"] --> SphinxBuilder["Sphinx Documentation Engine"]
    end
```

---

### References

- `src/VlcTop.cpp:19-186`
- `src/VlcMain.cpp:43-125, 144-196`
- `src/VlcPoint.h:17-151`
- `bin/verilator_coverage:1-243`
- `bin/verilator_gantt:1-148`
- `bin/verilator_profcfunc:1-171`
- `bin/verilator_difftree:1-136`
- `bin/verilator_ccache_report`
- `src/bisonpre:1-196`
- `nodist/install_test:1-145`
- `docs/guide/conf.py:1-208`
- `docs/guide/exe_verilator_coverage.rst:1-220`
- `include/verilated_profiler.h:42-144`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Changes](Changes)
- [include/verilated.cpp](include/verilated.cpp)
- [include/verilated.h](include/verilated.h)
- [include/verilated_cov.cpp](include/verilated_cov.cpp)
- [include/verilated_cov.h](include/verilated_cov.h)
- [include/verilated_dpi.cpp](include/verilated_dpi.cpp)
- [include/verilated_dpi.h](include/verilated_dpi.h)
- [include/verilated_fst_c.cpp](include/verilated_fst_c.cpp)
- [include/verilated_fst_c.h](include/verilated_fst_c.h)
- [include/verilated_funcs.h](include/verilated_funcs.h)
- [include/verilated_imp.h](include/verilated_imp.h)
- [include/verilated_save.cpp](include/verilated_save.cpp)
- [include/verilated_save.h](include/verilated_save.h)
- [include/verilated_sym_props.h](include/verilated_sym_props.h)
- [include/verilated_syms.h](include/verilated_syms.h)
- [include/verilated_trace.h](include/verilated_trace.h)
- [include/verilated_trace_imp.h](include/verilated_trace_imp.h)
- [include/verilated_types.h](include/verilated_types.h)
- [include/verilated_vcd_c.cpp](include/verilated_vcd_c.cpp)
- [include/verilated_vcd_c.h](include/verilated_vcd_c.h)
- [include/verilated_vpi.cpp](include/verilated_vpi.cpp)
- [include/verilated_vpi.h](include/verilated_vpi.h)
- [include/verilatedos.h](include/verilatedos.h)
- [include/verilatedos_c.h](include/verilatedos_c.h)
- [src/V3Active.cpp](src/V3Active.cpp)
- [src/V3Ast.cpp](src/V3Ast.cpp)
- [src/V3Ast.h](src/V3Ast.h)
- [src/V3AstNodeDType.h](src/V3AstNodeDType.h)
- [src/V3AstNodeExpr.h](src/V3AstNodeExpr.h)
- [src/V3AstNodeOther.h](src/V3AstNodeOther.h)
- [src/V3AstNodes.cpp](src/V3AstNodes.cpp)
- [src/V3Case.cpp](src/V3Case.cpp)
- [src/V3Clock.cpp](src/V3Clock.cpp)
- [src/V3Const.cpp](src/V3Const.cpp)
- [src/V3Coverage.cpp](src/V3Coverage.cpp)
- [src/V3Delayed.cpp](src/V3Delayed.cpp)
- [src/V3Depth.cpp](src/V3Depth.cpp)
- [src/V3DepthBlock.cpp](src/V3DepthBlock.cpp)
- [src/V3Descope.cpp](src/V3Descope.cpp)
- [src/V3EmitCFunc.cpp](src/V3EmitCFunc.cpp)
- [src/V3EmitCFunc.h](src/V3EmitCFunc.h)
- [src/V3EmitCSyms.cpp](src/V3EmitCSyms.cpp)
- [src/V3Expand.cpp](src/V3Expand.cpp)
- [src/V3Gate.cpp](src/V3Gate.cpp)
- [src/V3Graph.cpp](src/V3Graph.cpp)
- [src/V3Graph.h](src/V3Graph.h)
- [src/V3GraphAcyc.cpp](src/V3GraphAcyc.cpp)
- [src/V3GraphAlg.cpp](src/V3GraphAlg.cpp)
- [src/V3Inline.cpp](src/V3Inline.cpp)
- [src/V3Inst.cpp](src/V3Inst.cpp)
- [src/V3LinkDot.cpp](src/V3LinkDot.cpp)
- [src/V3LinkParse.cpp](src/V3LinkParse.cpp)
- [src/V3Number.cpp](src/V3Number.cpp)
- [src/V3Number.h](src/V3Number.h)
- [src/V3Order.cpp](src/V3Order.cpp)
- [src/V3OrderGraph.h](src/V3OrderGraph.h)
- [src/V3Param.cpp](src/V3Param.cpp)
- [src/V3ParseImp.cpp](src/V3ParseImp.cpp)
- [src/V3ParseImp.h](src/V3ParseImp.h)
- [src/V3Premit.cpp](src/V3Premit.cpp)
- [src/V3Scope.cpp](src/V3Scope.cpp)
- [src/V3Simulate.h](src/V3Simulate.h)
- [src/V3Slice.cpp](src/V3Slice.cpp)
- [src/V3Subst.cpp](src/V3Subst.cpp)
- [src/V3SymTable.h](src/V3SymTable.h)
- [src/V3Table.cpp](src/V3Table.cpp)
- [src/V3Task.cpp](src/V3Task.cpp)
- [src/V3Trace.cpp](src/V3Trace.cpp)
- [src/V3TraceDecl.cpp](src/V3TraceDecl.cpp)
- [src/V3Tristate.cpp](src/V3Tristate.cpp)
- [src/V3Unknown.cpp](src/V3Unknown.cpp)
- [src/V3Width.cpp](src/V3Width.cpp)
- [src/verilog.l](src/verilog.l)
- [src/verilog.y](src/verilog.y)
- [test_regress/t/t_vpi_var.cpp](test_regress/t/t_vpi_var.cpp)
- [test_regress/t/t_vpi_var.v](test_regress/t/t_vpi_var.v)
- [test_regress/t/t_vpi_var2.v](test_regress/t/t_vpi_var2.v)
- [test_regress/t/t_vpi_var3.v](test_regress/t/t_vpi_var3.v)

</details>



## Purpose and Scope
This page provides definitions, technical context, and implementation pointers for codebase-specific terms, jargon, abbreviations, and domain concepts used throughout the Verilator compiler and runtime. It serves as a reference for onboarding engineers to map high-level simulation and compiler concepts to specific C++ classes, data structures, and implementation logic.

---

## Core Compiler Terminology

### AST (Abstract Syntax Tree)
The internal hierarchical representation of the parsed Verilog and SystemVerilog design. Verilator transforms, optimizes, and analyzes the design by traversing and mutating this tree.
*   **AstNode**: The base class for all nodes in the tree [src/V3Ast.h:51-123]().
*   **AstNodeExpr**: The base class for all expression nodes that evaluate to a value [src/V3AstNodeExpr.h:44-51]().
*   **AstNodeStmt**: The base class for all statement nodes representing executable logic or declarations [src/V3AstNodeStmt.h]().
*   **VN_IS / VN_CAST / VN_AS**: Macros used for efficient type checking and downcasting of AST nodes, replacing standard C++ `dynamic_cast` for performance [src/V3Ast.h:76-100]().

### Visitor Pattern
The primary traversal mechanism used across compiler passes. Most transformation and analysis passes subclass `VNVisitor` or `VNVisitorConst` to implement custom node-dispatch behavior [src/V3Ast.h:146-150]().

### DFG (Dataflow Graph)
A specialized graph-based intermediate representation used for fine-grained logic optimization. Unlike the AST, the DFG exposes precise data dependencies between primitive bit operations, enabling advanced peephole optimizations, common subexpression elimination (CSE), and constant folding [Changes:52-62]().

### Elaboration
The multi-phase process of resolving module instantiations, expanding parameters, evaluating generate blocks, and establishing the full structural hierarchy.
*   **V3LinkDot**: Resolves hierarchical signal, port, and module references [src/V3LinkDot.cpp:16-29]().
*   **V3Param**: Handles parameter substitution and module cloning for unique parameter configurations [src/V3Param.cpp:16-47]().

Sources: [src/V3Ast.h:51-150](), [src/V3AstNodeExpr.h:44-51](), [src/V3LinkDot.cpp:16-29](), [src/V3Param.cpp:16-47](), [Changes:52-62]()

---

## Technical Concept Mapping

The following diagram bridges high-level architectural concepts to their specific code entities within the Verilator codebase.

### Mapping: Compiler Concepts to Code Entities
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Source Parsing"]
        B["Width Inference"]
        C["Constant Folding"]
        D["Name Resolution"]
    end

    subgraph "Code Entity Space"
        A1["verilog.y"]
        A2["verilog.l"]
        B1["V3Width.cpp"]
        C1["V3Const.cpp"]
        D1["V3LinkDot.cpp"]
        D2["V3SymTable.h"]
    end

    A --> A1
    A --> A2
    B --> B1
    C --> C1
    D --> D1
    D --> D2
```
Sources: [src/verilog.y:1-176](), [src/verilog.l:1-178](), [src/V3Width.cpp:1-60](), [src/V3Const.cpp:1-50](), [src/V3LinkDot.cpp:16-29](), [src/V3SymTable.h]()

---

## Codebase-Specific Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **CData** | A 1-8 bit packed Verilog signal represented as `uint8_t`. | [include/verilated.h:122-122]() |
| **SData** | A 9-16 bit packed Verilog signal represented as `uint16_t`. | [include/verilated.h:123-123]() |
| **IData** | A 17-32 bit packed Verilog signal represented as `uint32_t`. | [include/verilated.h:124-124]() |
| **QData** | A 33-64 bit packed Verilog signal represented as `uint64_t`. | [include/verilated.h:125-125]() |
| **EData** | Data representing one element of `VlWide` (typically `uint32_t`). | [include/verilated.h:126-126]() |
| **WData** | "Wide Data": Signals wider than 64 bits, stored as arrays of `uint32_t`. | [include/verilated.h:126-126]() |
| **DPI** | Direct Programming Interface; C++ functions imported or exported from Verilog. | [include/verilated_dpi.h]() |
| **VPI** | Verilog Procedural Interface; standard C API for external hardware access. | [include/verilated_vpi.cpp]() |
| **User Field** | `user1p()`, `user2p()`, etc., providing temporary annotation storage on AST nodes during passes. | [src/V3Ast.h:150-187]() |
| **Clean/Dirty** | Indicates whether the upper unused bits of a C++ variable representing a packed signal are guaranteed to be zero. | [src/V3Const.cpp:104-109]() |

Sources: [include/verilated.h:122-126](), [src/V3Ast.h:150-187](), [src/V3Const.cpp:104-109]()

---

## Runtime & Simulation Terms

### VerilatedContext
The primary object managing simulation state, including current simulation time, global flags, error limits, and diagnostic queues. It coordinates the execution lifecycle [include/verilated.cpp:123-124]().

### VerilatedModel
The abstract base class for top-level C++ simulation models generated by Verilator. It exposes the `eval()` entry point used to advance simulation time and evaluate combinatorial/sequential logic [include/verilated.h:93-112]().

### Evaluation Regions
Implementation of stratified SystemVerilog event scheduling regions (such as Active, NBA, Observed, Reactive) to ensure cycle-accurate execution semantics [src/V3Sched.cpp]().

### Tracing (VCD/FST)
The runtime infrastructure for recording signal changes over simulation time:
*   **VCD**: Value Change Dump (text-based waveform format) [include/verilated_vcd_c.cpp]()
*   **FST**: Fast Signal Trace (binary, compact waveform format optimized for speed) [include/verilated_fst_c.cpp]()

Sources: [include/verilated.cpp:123-124](), [include/verilated.h:93-112](), [include/verilated_vcd_c.cpp](), [include/verilated_fst_c.cpp]()

---

## System Interaction Diagram

This diagram illustrates the runtime interaction loop between user driver code, the Verilator context, and the generated simulation model.

### Simulation Runtime Flow
```mermaid
sequenceDiagram
    participant U as "UserMain"
    participant C as "VerilatedContext"
    participant M as "VerilatedModel"
    participant R as "VerilatedRuntime"

    U->>C: "VerilatedContext()"
    U->>M: "Model(contextp)"
    loop "Simulation Loop"
        U->>C: "timeInc(step)"
        U->>M: "eval()"
        M->>R: "vl_finish() / vl_stop()"
        R-->>M: "Return Status"
        M-->>U: "Return"
    end
    U->>M: "final()"
```
Sources: [include/verilated.cpp:165-183](), [include/verilated.h:13-28]()

---

## Tooling Abbreviations

*   **ASAN**: AddressSanitizer, enabled during development to detect memory corruption in compiler passes [configure.ac:61-75]().
*   **GCOV**: GNU Coverage instrumentation used to measure test suite code coverage across Verilator source files [configure.ac:117-131]().
*   **Bison / Flex**: Parser generator (`verilog.y`) and lexical analyzer (`verilog.l`) used in the Verilator frontend [src/verilog.y:1-176](), [src/verilog.l:1-178]().

Sources: [src/verilog.y:1-176](), [src/verilog.l:1-178]()