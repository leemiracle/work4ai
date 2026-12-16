<!-- source: DeepWiki mcp.deepwiki.com · repo p4lang/p4c · page 8 P4Tools Platform · fetched 2026-11-22 -->

# P4Tools Platform

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dco.yml](.github/dco.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [backends/p4tools/cmake/README.md](backends/p4tools/cmake/README.md)
- [backends/p4tools/common/README.md](backends/p4tools/common/README.md)
- [backends/p4tools/common/lib/README.md](backends/p4tools/common/lib/README.md)
- [backends/p4tools/common/lib/model.cpp](backends/p4tools/common/lib/model.cpp)
- [backends/p4tools/common/lib/model.h](backends/p4tools/common/lib/model.h)
- [backends/p4tools/common/lib/symbolic_env.cpp](backends/p4tools/common/lib/symbolic_env.cpp)
- [backends/p4tools/common/lib/trace_event_types.cpp](backends/p4tools/common/lib/trace_event_types.cpp)
- [backends/p4tools/common/lib/trace_event_types.h](backends/p4tools/common/lib/trace_event_types.h)
- [backends/p4tools/modules/smith/README.md](backends/p4tools/modules/smith/README.md)
- [backends/p4tools/modules/testgen/README.md](backends/p4tools/modules/testgen/README.md)
- [backends/p4tools/modules/testgen/core/small_step/abstract_stepper.cpp](backends/p4tools/modules/testgen/core/small_step/abstract_stepper.cpp)
- [backends/p4tools/modules/testgen/core/small_step/abstract_stepper.h](backends/p4tools/modules/testgen/core/small_step/abstract_stepper.h)
- [backends/p4tools/modules/testgen/core/small_step/cmd_stepper.cpp](backends/p4tools/modules/testgen/core/small_step/cmd_stepper.cpp)
- [backends/p4tools/modules/testgen/core/small_step/cmd_stepper.h](backends/p4tools/modules/testgen/core/small_step/cmd_stepper.h)
- [backends/p4tools/modules/testgen/core/small_step/expr_stepper.cpp](backends/p4tools/modules/testgen/core/small_step/expr_stepper.cpp)
- [backends/p4tools/modules/testgen/core/small_step/expr_stepper.h](backends/p4tools/modules/testgen/core/small_step/expr_stepper.h)
- [backends/p4tools/modules/testgen/core/small_step/extern_stepper.cpp](backends/p4tools/modules/testgen/core/small_step/extern_stepper.cpp)
- [backends/p4tools/modules/testgen/core/small_step/table_stepper.cpp](backends/p4tools/modules/testgen/core/small_step/table_stepper.cpp)
- [backends/p4tools/modules/testgen/core/small_step/table_stepper.h](backends/p4tools/modules/testgen/core/small_step/table_stepper.h)
- [backends/p4tools/modules/testgen/lib/README.md](backends/p4tools/modules/testgen/lib/README.md)
- [backends/p4tools/modules/testgen/lib/execution_state.cpp](backends/p4tools/modules/testgen/lib/execution_state.cpp)
- [backends/p4tools/modules/testgen/lib/final_state.cpp](backends/p4tools/modules/testgen/lib/final_state.cpp)
- [backends/p4tools/modules/testgen/lib/final_state.h](backends/p4tools/modules/testgen/lib/final_state.h)
- [backends/p4tools/modules/testgen/lib/test_backend.cpp](backends/p4tools/modules/testgen/lib/test_backend.cpp)
- [backends/p4tools/modules/testgen/lib/test_backend.h](backends/p4tools/modules/testgen/lib/test_backend.h)
- [backends/p4tools/modules/testgen/lib/test_spec.cpp](backends/p4tools/modules/testgen/lib/test_spec.cpp)
- [backends/p4tools/modules/testgen/lib/test_spec.h](backends/p4tools/modules/testgen/lib/test_spec.h)
- [backends/p4tools/modules/testgen/options.cpp](backends/p4tools/modules/testgen/options.cpp)
- [backends/p4tools/modules/testgen/options.h](backends/p4tools/modules/testgen/options.h)
- [backends/p4tools/modules/testgen/targets/bmv2/cmd_stepper.cpp](backends/p4tools/modules/testgen/targets/bmv2/cmd_stepper.cpp)
- [backends/p4tools/modules/testgen/targets/bmv2/constants.h](backends/p4tools/modules/testgen/targets/bmv2/constants.h)
- [backends/p4tools/modules/testgen/targets/bmv2/expr_stepper.cpp](backends/p4tools/modules/testgen/targets/bmv2/expr_stepper.cpp)
- [backends/p4tools/modules/testgen/targets/bmv2/program_info.cpp](backends/p4tools/modules/testgen/targets/bmv2/program_info.cpp)
- [backends/p4tools/modules/testgen/targets/bmv2/program_info.h](backends/p4tools/modules/testgen/targets/bmv2/program_info.h)
- [backends/p4tools/modules/testgen/targets/bmv2/test/README.md](backends/p4tools/modules/testgen/targets/bmv2/test/README.md)
- [backends/p4tools/modules/testgen/targets/bmv2/test/gtest_utils.h](backends/p4tools/modules/testgen/targets/bmv2/test/gtest_utils.h)
- [backends/p4tools/modules/testgen/targets/bmv2/test/testgen_api/api_test.cpp](backends/p4tools/modules/testgen/targets/bmv2/test/testgen_api/api_test.cpp)
- [backends/p4tools/modules/testgen/targets/bmv2/test/testgen_api/benchmark.cpp](backends/p4tools/modules/testgen/targets/bmv2/test/testgen_api/benchmark.cpp)
- [backends/p4tools/modules/testgen/targets/bmv2/test/testgen_api/control_plane_filter_test.cpp](backends/p4tools/modules/testgen/targets/bmv2/test/testgen_api/control_plane_filter_test.cpp)
- [backends/p4tools/modules/testgen/targets/bmv2/test/testgen_api/output_option_test.cpp](backends/p4tools/modules/testgen/targets/bmv2/test/testgen_api/output_option_test.cpp)
- [backends/p4tools/modules/testgen/targets/ebpf/cmd_stepper.cpp](backends/p4tools/modules/testgen/targets/ebpf/cmd_stepper.cpp)
- [backends/p4tools/modules/testgen/targets/ebpf/expr_stepper.cpp](backends/p4tools/modules/testgen/targets/ebpf/expr_stepper.cpp)
- [backends/p4tools/modules/testgen/targets/ebpf/program_info.cpp](backends/p4tools/modules/testgen/targets/ebpf/program_info.cpp)
- [backends/p4tools/modules/testgen/targets/pna/dpdk/cmd_stepper.cpp](backends/p4tools/modules/testgen/targets/pna/dpdk/cmd_stepper.cpp)
- [backends/p4tools/modules/testgen/targets/pna/dpdk/program_info.cpp](backends/p4tools/modules/testgen/targets/pna/dpdk/program_info.cpp)
- [backends/p4tools/modules/testgen/testgen.cpp](backends/p4tools/modules/testgen/testgen.cpp)
- [backends/p4tools/modules/testgen/testgen.h](backends/p4tools/modules/testgen/testgen.h)
- [backends/p4tools/p4tools.def](backends/p4tools/p4tools.def)
- [backends/ubpf/docs/EXAMPLES.md](backends/ubpf/docs/EXAMPLES.md)
- [backends/ubpf/tests/README.md](backends/ubpf/tests/README.md)
- [docs/assets/Architecture.drawio](docs/assets/Architecture.drawio)
- [docs/assets/Architecture.svg](docs/assets/Architecture.svg)
- [docs/assets/Architecture_unanimated.svg](docs/assets/Architecture_unanimated.svg)
- [docs/assets/architecture_unanimated.html](docs/assets/architecture_unanimated.html)
- [docs/assets/css/cards.css](docs/assets/css/cards.css)
- [docs/assets/css/flow.css](docs/assets/css/flow.css)
- [docs/assets/css/p4c_custom.css](docs/assets/css/p4c_custom.css)
- [docs/doxygen/Doxymain.md](docs/doxygen/Doxymain.md)
- [ir/solver.h](ir/solver.h)
- [midend/coverage.cpp](midend/coverage.cpp)
- [midend/coverage.h](midend/coverage.h)

</details>



The P4Tools platform is a collection of tools designed to enhance the development, testing, and verification of P4 programs. It leverages the core P4C infrastructure to provide advanced analysis capabilities, such as automated test generation and random program synthesis.

The platform is architected as an extensible framework within the `p4tools` directory, supporting multiple target-specific modules.

### Platform Components

| Tool | Purpose | Primary Classes |
|:---|:---|:---|
| **P4Testgen** | Automated input-output test generation using symbolic execution. | `TestgenOptions`, `SymbolicExecutor`, `TestBackEnd` |
| **P4Smith** | Random P4 program generation for compiler fuzzing. | `P4Smith` |

---

## P4Testgen

P4Testgen is an extensible test oracle that uses symbolic execution to automatically generate tests for P4 programs [backends/p4tools/modules/testgen/README.md:49-50](). For a given P4 program, it explores execution paths and generates a test suite consisting of an input packet, control-plane configuration, and the expected output packet [backends/p4tools/modules/testgen/README.md:53-55]().

### Symbolic Execution Engine
The core of P4Testgen is a symbolic executor that traverses the program's control flow. It maintains an `ExecutionState` that tracks symbolic variables and path constraints [backends/p4tools/modules/testgen/lib/execution_state.h:1-20](). When the executor reaches a branching point (e.g., an `IfStatement`), it uses an SMT solver (typically Z3) to determine which branches are feasible [backends/p4tools/modules/testgen/README.md:95-97]().

### Path Selection Policies
P4Testgen supports several heuristics to manage path exploration:
* **Depth First Search**: Explores paths deeply before backtracking [backends/p4tools/modules/testgen/testgen.cpp:54-54]().
* **Greedy Statement Coverage**: Prioritizes paths that cover previously unvisited P4 statements [backends/p4tools/modules/testgen/testgen.cpp:44-46]().
* **Random Backtrack**: Randomly selects a branch point to explore upon backtracking [backends/p4tools/modules/testgen/testgen.cpp:47-49]().

### Small-Step Semantics
The execution is driven by "steppers" that implement small-step operational semantics for P4 constructs:
* `CmdStepper`: Handles statements like assignments, parser states, and control blocks [backends/p4tools/modules/testgen/core/small_step/cmd_stepper.cpp:53-173]().
* `ExprStepper`: Evaluates expressions, including method calls and member accesses [backends/p4tools/modules/testgen/core/small_step/expr_stepper.cpp:45-88]().
* `TableStepper`: Models P4 table matching logic, including Exact, Ternary, and LPM match types [backends/p4tools/modules/testgen/core/small_step/table_stepper.cpp:90-147]().

### Test Generation Workflow

The following diagram illustrates the transition from a P4 source program to a concrete test case.

**P4Testgen Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["P4 Source Code"]
        Strategy["Search Strategy"]
    end

    subgraph "Code Entity Space"
        P4C["P4C Frontend/Midend"]
        TGO["TestgenOptions"]
        SE["SymbolicExecutor"]
        Z3["Z3Solver"]
        TBE["TestBackEnd"]
    end

    Input --> P4C
    P4C --> SE
    Strategy --> TGO
    TGO --> SE
    SE <--> Z3
    SE --> TBE
    TBE --> Final["Concrete Test (STF/PTF)"]
```
Sources: [backends/p4tools/modules/testgen/testgen.cpp:41-103](), [backends/p4tools/modules/testgen/options.h:25-115]()

For details, see [P4Testgen](#8.1).

---

## P4Smith

P4Smith is a random P4 program generator used primarily for compiler fuzzing and stress-testing backends. It generates syntactically correct and type-consistent P4 programs to uncover bugs in the P4C compiler or target-specific backends.

### Architecture
P4Smith is designed to be extensible, allowing developers to define target-specific constraints (e.g., maximum table sizes or supported externs) to ensure the generated programs are compatible with specific architectures like BMv2 or DPDK.

### Random Generation Logic
The tool uses a set of generation rules to produce:
* Random header and metadata structures.
* Complex parser graphs with loops and transitions.
* Control blocks containing randomized table matches and action logic.

**P4Smith System Overview**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Target["Target Specification"]
        Prob["Generation Probabilities"]
    end

    subgraph "Code Entity Space"
        PS["P4Smith"]
        GEN["AbstractGenerator"]
        TGEN["TargetSpecificGenerator"]
        IR["IR::P4Program"]
    end

    Target --> TGEN
    Prob --> GEN
    GEN --> TGEN
    TGEN --> IR
    IR --> Out["Random .p4 File"]
```
Sources: [backends/p4tools/modules/smith/README.md:1-20]()

For details, see [P4Smith](#8.2).

---

## Target Support

Both P4Testgen and P4Smith utilize a target-specific extension system to model different P4 architectures.

| Target | Architecture | Location |
|:---|:---|:---|
| **BMv2** | v1model | `backends/p4tools/modules/testgen/targets/bmv2` |
| **DPDK** | PNA | `backends/p4tools/modules/testgen/targets/pna` |
| **eBPF** | ebpf_model | `backends/p4tools/modules/testgen/targets/ebpf` |

Sources: [backends/p4tools/modules/testgen/README.md:74-90](), [backends/p4tools/modules/testgen/targets/bmv2/program_info.cpp:39-45]()

---

