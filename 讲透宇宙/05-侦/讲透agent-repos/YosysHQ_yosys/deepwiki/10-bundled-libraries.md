<!-- source: DeepWiki mcp.deepwiki.com · repo YosysHQ/yosys · page 10 Bundled Libraries · fetched 2026-11-19 -->

# Bundled Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/ezsat/.gitignore](libs/ezsat/.gitignore)
- [libs/ezsat/Makefile](libs/ezsat/Makefile)
- [libs/ezsat/README](libs/ezsat/README)
- [libs/ezsat/demo_bit.cc](libs/ezsat/demo_bit.cc)
- [libs/ezsat/demo_cmp.cc](libs/ezsat/demo_cmp.cc)
- [libs/ezsat/demo_vec.cc](libs/ezsat/demo_vec.cc)
- [libs/ezsat/ezcmdline.cc](libs/ezsat/ezcmdline.cc)
- [libs/ezsat/ezcmdline.h](libs/ezsat/ezcmdline.h)
- [libs/ezsat/ezminisat.cc](libs/ezsat/ezminisat.cc)
- [libs/ezsat/ezminisat.h](libs/ezsat/ezminisat.h)
- [libs/ezsat/ezsat.cc](libs/ezsat/ezsat.cc)
- [libs/ezsat/ezsat.h](libs/ezsat/ezsat.h)
- [libs/ezsat/puzzle3d.cc](libs/ezsat/puzzle3d.cc)
- [libs/ezsat/puzzle3d.scad](libs/ezsat/puzzle3d.scad)
- [libs/ezsat/testbench.cc](libs/ezsat/testbench.cc)
- [libs/sha1/sha1.cpp](libs/sha1/sha1.cpp)
- [libs/sha1/sha1.h](libs/sha1/sha1.h)
- [libs/subcircuit/.gitignore](libs/subcircuit/.gitignore)
- [libs/subcircuit/Makefile](libs/subcircuit/Makefile)
- [libs/subcircuit/README](libs/subcircuit/README)
- [libs/subcircuit/scshell.cc](libs/subcircuit/scshell.cc)
- [libs/subcircuit/subcircuit.cc](libs/subcircuit/subcircuit.cc)
- [libs/subcircuit/subcircuit.h](libs/subcircuit/subcircuit.h)
- [libs/subcircuit/test_mine.txt](libs/subcircuit/test_mine.txt)
- [passes/sat/Makefile.inc](passes/sat/Makefile.inc)
- [passes/sat/example.v](passes/sat/example.v)
- [passes/sat/example.ys](passes/sat/example.ys)
- [passes/sat/synthprop.cc](passes/sat/synthprop.cc)

</details>



Yosys bundles several third-party and internal libraries to provide core functionality without requiring extensive external dependencies. These libraries range from logic solvers and subgraph isomorphism engines to utility functions for hashing and JSON parsing.

### Code-to-System Mapping

The following diagram maps high-level library functions to their respective code entities and file locations.

**Library Entity Map**
```mermaid
graph TD
    subgraph "SAT Solving"
        EZ["ezSAT (Abstraction Layer)"] --> EZ_H["libs/ezsat/ezsat.h"]
        EZ --> MS["MiniSAT (DPLL Solver)"]
        MS --> MS_S["libs/minisat/Solver.h"]
    end

    subgraph "Logic & Search"
        SC["SubCircuit (Isomorphism)"] --> SC_H["libs/subcircuit/subcircuit.h"]
        BI["BigInteger (Arithmetic)"] --> BI_F["libs/bigint/"]
    end

    subgraph "Utilities"
        SHA["SHA1 (Hashing)"] --> SHA_H["libs/sha1/sha1.h"]
        JSON["json11 (JSON Parser)"] --> JSON_F["libs/json11/"]
        FST["FST (Waveform)"] --> FST_F["libs/fst/"]
    end

    YOSYS["Yosys Kernel/Passes"] --> EZ
    YOSYS --> SC
    YOSYS --> SHA
```
**Sources:** [libs/ezsat/ezsat.h:30-46](), [libs/subcircuit/subcircuit.h:21-35](), [libs/sha1/sha1.h:28-51]()

---

## SAT and Logic Libraries

Yosys relies heavily on Boolean Satisfiability (SAT) solvers for formal verification, equivalence checking, and certain optimization passes (like `share`). 

### ezSAT and MiniSAT
`ezSAT` is an internal abstraction layer developed for Yosys that simplifies the generation of Conjunctive Normal Form (CNF) from high-level logical expressions. It provides a C++ API for defining variables and gates (`AND`, `OR`, `XOR`, etc.) and automatically handles the mapping to the underlying SAT solver.

- **ezSAT**: Manages a cache of expressions and literals to avoid redundant CNF clauses [libs/ezsat/ezsat.cc:57-61]().
- **ezMiniSAT**: A specialized implementation of `ezSAT` that interfaces directly with the bundled **MiniSAT** solver [libs/ezsat/ezminisat.h:38-69]().
- **ezCmdlineSAT**: Allows Yosys to use external SAT solvers by emitting DIMACS files and parsing the standard output [libs/ezsat/ezcmdline.cc:10-92]().

For details on SAT integration, see [SAT and Logic Libraries](#10.1).

**Sources:** [libs/ezsat/ezsat.h:30-46](), [libs/ezsat/ezminisat.cc:43-50](), [libs/ezsat/ezcmdline.cc:12-16]()

---

## Utility Libraries

Beyond logic solvers, Yosys bundles several specialized utilities for design manipulation and data handling.

### SubCircuit
The `SubCircuit` library implements the Ullmann Subgraph Isomorphism algorithm [libs/subcircuit/subcircuit.cc:2-4](). It is primarily used by the `extract` pass to find specific circuit patterns (like DSP slices or ALU blocks) within a larger netlist.

### Data Formats and Hashing
- **SHA1**: A public domain C++ implementation of the SHA-1 hashing algorithm, used for generating unique identifiers and checking file integrity [libs/sha1/sha1.h:28-51]().
- **json11**: A tiny JSON library for C++11, used for parsing configuration files and exporting design metadata.
- **FST (Fast Signal Trace)**: Used for handling simulation traces, particularly in the `sim` pass and `CXXRTL` backend.

### BigInteger
Provides arbitrary-precision arithmetic support, which is essential for constant folding and RTLIL signal evaluations involving widths greater than 64 bits.

For details on these utilities, see [Utility Libraries](#10.2).

**Sources:** [libs/subcircuit/subcircuit.cc:61-97](), [libs/sha1/sha1.cpp:36-39](), [libs/sha1/sha1.h:31-35]()

---

## Library Integration Flow

The following diagram illustrates how the bundled libraries interact with the Yosys pass system.

**Library Integration Architecture**
```mermaid
flowchart LR
    subgraph "Yosys Passes"
        P_SAT["sat pass"]
        P_EXT["extract pass"]
        P_SIM["sim pass"]
    end

    subgraph "Bundled Libs"
        EZ["ezMiniSAT"]
        SC["SubCircuit"]
        FST["FST Lib"]
    end

    P_SAT -->|"calls solver()"| EZ
    P_EXT -->|"uses Graph::createNode"| SC
    P_SIM -->|"writes traces"| FST
    
    EZ -->|"adds clauses"| MS["MiniSAT"]
```
**Sources:** [libs/ezsat/ezminisat.cc:102-120](), [libs/subcircuit/subcircuit.cc:108-119](), [passes/sat/Makefile.inc:2-10]()

---

