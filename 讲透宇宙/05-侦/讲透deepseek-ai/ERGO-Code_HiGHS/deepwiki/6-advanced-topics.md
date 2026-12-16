<!-- source: DeepWiki mcp.deepwiki.com · repo ERGO-Code/HiGHS · page 6 Advanced Topics · fetched 2026-11-19 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [check/SpecialLps.h](check/SpecialLps.h)
- [check/TestBasis.cpp](check/TestBasis.cpp)
- [check/TestBasisSolves.cpp](check/TestBasisSolves.cpp)
- [check/TestCheckSolution.cpp](check/TestCheckSolution.cpp)
- [check/TestEkk.cpp](check/TestEkk.cpp)
- [check/TestFilereader.cpp](check/TestFilereader.cpp)
- [check/TestIis.cpp](check/TestIis.cpp)
- [check/TestInfo.cpp](check/TestInfo.cpp)
- [check/TestLpModification.cpp](check/TestLpModification.cpp)
- [check/TestLpOrientation.cpp](check/TestLpOrientation.cpp)
- [check/TestLpSolvers.cpp](check/TestLpSolvers.cpp)
- [check/TestLpValidation.cpp](check/TestLpValidation.cpp)
- [check/TestOptions.cpp](check/TestOptions.cpp)
- [check/TestRanging.cpp](check/TestRanging.cpp)
- [check/TestRays.cpp](check/TestRays.cpp)
- [check/TestSpecialLps.cpp](check/TestSpecialLps.cpp)
- [highs/Highs.h](highs/Highs.h)
- [highs/lp_data/HStruct.h](highs/lp_data/HStruct.h)
- [highs/lp_data/Highs.cpp](highs/lp_data/Highs.cpp)
- [highs/lp_data/HighsIis.cpp](highs/lp_data/HighsIis.cpp)
- [highs/lp_data/HighsIis.h](highs/lp_data/HighsIis.h)
- [highs/lp_data/HighsInterface.cpp](highs/lp_data/HighsInterface.cpp)
- [highs/lp_data/HighsLpSolverObject.h](highs/lp_data/HighsLpSolverObject.h)
- [highs/simplex/HApp.h](highs/simplex/HApp.h)

</details>



This page covers advanced usage patterns, debugging capabilities, and specialized functionality within HiGHS. It serves as a high-level overview of solution validation, the testing framework, and development tools.

## Solution Validation and Numerical Analysis

HiGHS provides comprehensive solution validation through KKT (Karush-Kuhn-Tucker) condition checking, numerical quality assessment, and Irreducible Inconsistent Subsystem (IIS) detection.

### KKT Validation System

**KKT Validation Architecture**
```mermaid
graph TD
    A["Highs::getKktFailures()"] --> B["Highs::getVariableKktFailures()"]
    A --> C["getComplementarityViolations()"]
    
    B --> B1["primal_infeasibility"]
    B --> B2["dual_infeasibility"]
    B --> B3["at_status"]
    B --> B4["mid_status"]
    
    E["HighsInfo"] --> E1["num_primal_infeasibilities"]
    E --> E2["max_primal_infeasibility"]
    E --> E3["num_dual_infeasibilities"]
    E --> E4["max_dual_infeasibility"]
    E --> E7["objective_function_value"]
    
    A --> E
```

HiGHS reassesses solution quality to ensure consistency across different solver algorithms. While Simplex solvers satisfy many KKT conditions by construction, the solver tracks various metrics in the `HighsInfo` struct [highs/lp_data/HStruct.h:210-222]().

Key validation metrics include:
- **Primal feasibility**: Assessed via `num_primal_infeasibilities` and `max_primal_infeasibility` [check/TestLpSolvers.cpp:195-197]().
- **Dual feasibility**: Assessed via `num_dual_infeasibilities` and `max_dual_infeasibility` [check/TestLpSolvers.cpp:200-202]().
- **Gap Analysis**: The relative primal-dual gap is monitored to ensure optimality [check/TestLpSolvers.cpp:23-26]().

Sources: [highs/lp_data/HStruct.h:210-222](), [check/TestLpSolvers.cpp:193-204](), [check/TestLpSolvers.cpp:9-26]()

### Ranging, Rays, and IIS

HiGHS supports sensitivity analysis (ranging), detection of unbounded directions (rays), and isolation of infeasibilities (IIS).
- **Ranging**: The `HighsRanging` structure provides cost and bound sensitivity [highs/Highs.h:19](). It tracks how much a cost or bound can change before the current basis becomes suboptimal [highs/lp_data/Highs.cpp:103-127]().
- **Ray Detection**: For unbounded models, HiGHS provides a `dual_ray_value` [check/TestRays.cpp:119](). The system validates these directions by ensuring they satisfy dual unboundedness conditions [check/TestRays.cpp:54-55]().
- **IIS Detection**: The `HighsIis` struct and `Highs::getIis()` method identify the minimal set of constraints causing infeasibility [highs/lp_data/HighsIis.h:18-28](). Strategies include `kIisStrategyFromLp` and `kIisStrategyFromRay` [check/TestIis.cpp:13-16]().

For details, see **[Solution Validation and Numerical Analysis](#6.1)**.

Sources: [highs/lp_data/Highs.cpp:103-127](), [check/TestRays.cpp:119-140](), [check/TestIis.cpp:65-80]()

## Testing Framework

HiGHS utilizes **Catch2** for its extensive testing suite, covering unit tests, integration tests, and regression tests.

**Testing Infrastructure**
```mermaid
graph TD
    A["HiGHS Testing Framework"] --> B["Unit/Functional Tests"]
    A --> C["Integration Tests"]
    A --> D["Regression/Instance Tests"]
    
    B --> B1["TestLpModification.cpp"]
    B --> B2["TestOptions.cpp"]
    
    C --> C1["TestLpSolvers.cpp"]
    C --> C2["TestFilereader.cpp"]
    
    D --> D1["check/instances/*.mps"]
    D --> D2["SpecialLps.cpp"]
    
    E["Catch2 Framework"] --> E1["TEST_CASE"]
    E --> E2["REQUIRE"]
    
    B1 -.-> E
    C1 -.-> E
```

### Testing Components

1.  **Model Modification**: `TestLpModification.cpp` ensures that incremental changes to the model (adding/deleting rows/cols) maintain solver integrity [check/TestLpModification.cpp:57-71]().
2.  **Solver Correctness**: `TestLpSolvers.cpp` verifies optimal objectives and primal-dual gaps across different algorithms [check/TestLpSolvers.cpp:9-26]().
3.  **File I/O**: `TestFilereader.cpp` handles edge cases like missing newlines, garbage input, and unsupported file types [check/TestFilereader.cpp:15-66]().
4.  **Special LPs**: The `SpecialLps` class generates specific problem instances to reproduce historical issues (e.g., `issue285` for infeasibility segfaults) [check/TestSpecialLps.cpp:117-131]().
5.  **Option Validation**: `TestOptions.cpp` verifies the robustness of the `HighsOptions` system [check/TestOptions.cpp:92-114]().

For details, see **[Testing Framework](#6.2)**.

Sources: [check/TestLpModification.cpp:57-71](), [check/TestFilereader.cpp:15-60](), [check/TestSpecialLps.cpp:117-131](), [check/TestOptions.cpp:92-114]()

## Development Environment Setup

HiGHS supports multi-threaded execution and specialized resource management.

-   **Parallel Execution**: The solver includes a global scheduler that can be reset via `highs.resetGlobalScheduler(true)` to manage resources between solves [check/TestFilereader.cpp:147](), [check/TestLpSolvers.cpp:28]().
-   **Memory Management**: The `Highs::releaseMemory()` method allows long-running services to shrink internal vectors and free unused capacity, preventing unbounded RSS growth [highs/lp_data/Highs.cpp:85-106]().
-   **Solution Assessment**: Developers can use `Highs::assessPrimalSolution()` to check if a provided solution is valid, integral, and feasible without performing a full solve [check/TestCheckSolution.cpp:112-113]().

For details on contribution guidelines, example programs, and the parallel task executor, see **[Development Environment Setup](#6.3)**.

Sources: [highs/lp_data/Highs.cpp:85-106](), [check/TestFilereader.cpp:147](), [check/TestCheckSolution.cpp:112-113]()

---

