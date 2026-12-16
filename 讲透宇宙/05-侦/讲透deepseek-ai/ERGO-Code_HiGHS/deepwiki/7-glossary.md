<!-- source: DeepWiki mcp.deepwiki.com · repo ERGO-Code/HiGHS · page 7 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-nuget-package.yml](.github/workflows/build-nuget-package.yml)
- [.github/workflows/test-nuget-macos.yml](.github/workflows/test-nuget-macos.yml)
- [.github/workflows/test-nuget-package.yml](.github/workflows/test-nuget-package.yml)
- [.github/workflows/test-nuget-ubuntu.yml](.github/workflows/test-nuget-ubuntu.yml)
- [.github/workflows/test-nuget-win.yml](.github/workflows/test-nuget-win.yml)
- [FEATURES.md](FEATURES.md)
- [README.md](README.md)
- [Version.txt](Version.txt)
- [app/HighsRuntimeOptions.h](app/HighsRuntimeOptions.h)
- [app/RunHighs.cpp](app/RunHighs.cpp)
- [check/TestCAPI.c](check/TestCAPI.c)
- [check/TestFortranAPI.f90](check/TestFortranAPI.f90)
- [check/TestIis.cpp](check/TestIis.cpp)
- [check/TestIpm.cpp](check/TestIpm.cpp)
- [check/TestMipSolver.cpp](check/TestMipSolver.cpp)
- [check/TestPdlp.cpp](check/TestPdlp.cpp)
- [check/TestPresolve.cpp](check/TestPresolve.cpp)
- [check/instances/gesa2.mps](check/instances/gesa2.mps)
- [check/instances/issue-2388.lp](check/instances/issue-2388.lp)
- [docs/src/guide/further.md](docs/src/guide/further.md)
- [docs/src/interfaces/cpp/library.md](docs/src/interfaces/cpp/library.md)
- [docs/src/interfaces/csharp.md](docs/src/interfaces/csharp.md)
- [docs/src/options/definitions.md](docs/src/options/definitions.md)
- [docs/src/parallel.md](docs/src/parallel.md)
- [docs/src/solvers.md](docs/src/solvers.md)
- [docs/src/terminology.md](docs/src/terminology.md)
- [examples/call_highs_from_c.c](examples/call_highs_from_c.c)
- [examples/call_highs_from_csharp.cs](examples/call_highs_from_csharp.cs)
- [examples/call_highs_from_fortran.f90](examples/call_highs_from_fortran.f90)
- [highs/Highs.h](highs/Highs.h)
- [highs/interfaces/highs_c_api.cpp](highs/interfaces/highs_c_api.cpp)
- [highs/interfaces/highs_c_api.h](highs/interfaces/highs_c_api.h)
- [highs/lp_data/HConst.h](highs/lp_data/HConst.h)
- [highs/lp_data/HStruct.h](highs/lp_data/HStruct.h)
- [highs/lp_data/Highs.cpp](highs/lp_data/Highs.cpp)
- [highs/lp_data/HighsIis.cpp](highs/lp_data/HighsIis.cpp)
- [highs/lp_data/HighsIis.h](highs/lp_data/HighsIis.h)
- [highs/lp_data/HighsInterface.cpp](highs/lp_data/HighsInterface.cpp)
- [highs/lp_data/HighsLpSolverObject.h](highs/lp_data/HighsLpSolverObject.h)
- [highs/lp_data/HighsOptions.cpp](highs/lp_data/HighsOptions.cpp)
- [highs/lp_data/HighsOptions.h](highs/lp_data/HighsOptions.h)
- [highs/mip/HighsLpRelaxation.cpp](highs/mip/HighsLpRelaxation.cpp)
- [highs/mip/HighsLpRelaxation.h](highs/mip/HighsLpRelaxation.h)
- [highs/mip/HighsMipSolver.cpp](highs/mip/HighsMipSolver.cpp)
- [highs/mip/HighsMipSolver.h](highs/mip/HighsMipSolver.h)
- [highs/mip/HighsMipSolverData.cpp](highs/mip/HighsMipSolverData.cpp)
- [highs/mip/HighsMipSolverData.h](highs/mip/HighsMipSolverData.h)
- [highs/mip/HighsPrimalHeuristics.cpp](highs/mip/HighsPrimalHeuristics.cpp)
- [highs/pdlp/cupdlp/cupdlp_defs.h](highs/pdlp/cupdlp/cupdlp_defs.h)
- [highs/pdlp/cupdlp/cupdlp_restart.c](highs/pdlp/cupdlp/cupdlp_restart.c)
- [highs/pdlp/cupdlp/cupdlp_step.c](highs/pdlp/cupdlp/cupdlp_step.c)
- [highs/pdlp/hipdlp/pdhg.cc](highs/pdlp/hipdlp/pdhg.cc)
- [highs/pdlp/hipdlp/pdhg.cu](highs/pdlp/hipdlp/pdhg.cu)
- [highs/pdlp/hipdlp/pdhg.hpp](highs/pdlp/hipdlp/pdhg.hpp)
- [highs/pdlp/hipdlp/pdlp_gpu_debug.hpp](highs/pdlp/hipdlp/pdlp_gpu_debug.hpp)
- [highs/presolve/HPresolve.cpp](highs/presolve/HPresolve.cpp)
- [highs/presolve/HPresolve.h](highs/presolve/HPresolve.h)
- [highs/simplex/HApp.h](highs/simplex/HApp.h)
- [highs/util/HighsLinearSumBounds.cpp](highs/util/HighsLinearSumBounds.cpp)
- [highs/util/HighsLinearSumBounds.h](highs/util/HighsLinearSumBounds.h)
- [meson.build](meson.build)
- [nuget/README.md](nuget/README.md)

</details>



This glossary defines codebase-specific terms, abbreviations, and domain concepts used within HiGHS. It provides technical details on implementation and links to core classes and data structures.

## Core Optimization Concepts

### HighsLp
The fundamental data structure representing a Linear Programming (LP) model. It stores the objective function, column/row bounds, and the constraint matrix in sparse format.
*   **Implementation:** It includes `num_col_`, `num_row_`, `col_cost_`, and a `HighsSparseMatrix` `a_matrix_` [highs/lp_data/HighsInterface.cpp:26-68]().
*   **Integrality:** For Mixed-Integer Programming (MIP), it uses the `integrality_` vector of `HighsVarType` [highs/lp_data/HighsInterface.cpp:34-50]().

### HighsModel
A container that extends `HighsLp` to include Quadratic Programming (QP) data via a Hessian matrix.
*   **Implementation:** Combines `HighsLp` and `HighsHessian` [highs/lp_data/HighsInterface.cpp:26-27]().
*   **Data Flow:** Passed to the solver and cleared via `Highs::clearModel` [highs/lp_data/Highs.cpp:63-68]().

### IIS (Irreducible Infeasible Subset)
A minimal subset of constraints and variable bounds that is infeasible, but becomes feasible if any one member is removed.
*   **Calculation:** Computed using the `Highs::getIis` method and managed within the `iis_` member of the `Highs` class [highs/lp_data/Highs.cpp:128-129]().

## Solver Components

### HiPO (Highs Interior Point Optimizer)
The primary interior point solver for LP and convex QP problems.
*   **Capabilities:** Handles convex QPs and can now be used from `highspy` [FEATURES.md:29-33]().
*   **Performance:** Features faster handling of free variables and triangular solves [FEATURES.md:34-37]().

### PDLP (Primal-Dual Hybrid Gradient)
A first-order solver suitable for very large-scale linear programming problems, often accelerated via GPU (CUDA).
*   **Implementation:** Core logic in `PDLPSolver` [highs/pdlp/hipdlp/pdhg.cc:37]().
*   **Preprocessing:** Uses a specific `cupdlp` formulation that adds slack variables for bounds [highs/pdlp/hipdlp/pdhg.cc:152-158]().

### HEkk
The name used internally for the Highs Simplex solver (Dual and Primal).
*   **Implementation:** Found in the `simplex` directory [highs/lp_data/Highs.cpp:35]().
*   **Instance Management:** Managed within the `Highs` class via `ekk_instance_` [highs/lp_data/Highs.cpp:74]().

## Presolve and MIP Terms

### HPresolve
The component responsible for reducing model size before solving by removing redundant constraints and variables.
*   **Implementation:** The `HPresolve` class [highs/presolve/HPresolve.cpp:45]().
*   **Reductions:** Includes singleton row/column removal, bound propagation, and substitution [highs/presolve/HPresolve.cpp:128-135]().

### Probing
A technique used in MIP presolve where variables are temporarily fixed to their bounds to derive implications and tighter bounds.
*   **Implementation:** Tracked in `HPresolve` using `numProbes` and `probingContingent` [highs/presolve/HPresolve.cpp:153-158]().

### Solution Source
A classification of where a MIP solution originated (e.g., heuristics, branching, or external).
*   **Implementation:** Defined via constants like `kSolutionSourceHeuristic` or `kSolutionSourceBranching` and converted to strings in `HighsMipSolverData::solutionSourceToString` [highs/mip/HighsMipSolverData.cpp:87-162]().

## Mapping: Natural Language to Code Entity

The following diagram bridges conceptual solver operations to the specific C++ entities that implement them.

**System Entity Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["ModelDefinition"]
        B["OptimizationRun"]
        C["PresolveLogic"]
        D["MIPHeuristics"]
    end

    subgraph "CodeEntitySpace"
        A --> LP["HighsLp (lp_data/HighsLp.h)"]
        A --> MODEL["HighsModel (lp_data/HighsModel.h)"]
        B --> RUN["Highs::run() (lp_data/Highs.cpp)"]
        B --> MIP["HighsMipSolver (mip/HighsMipSolver.cpp)"]
        C --> PRE["HPresolve (presolve/HPresolve.cpp)"]
        D --> HEUR["HighsPrimalHeuristics (mip/HighsPrimalHeuristics.cpp)"]
    end
```
Sources: [highs/lp_data/Highs.cpp:139-140](), [highs/mip/HighsMipSolver.cpp:95-107](), [highs/presolve/HPresolve.cpp:45-72](), [highs/mip/HighsMipSolverData.cpp:22-31]().

## Data Flow and Solver State

The diagram below illustrates the flow of data from model input through presolve into the core solvers.

**Optimization Data Flow**
```mermaid
graph LR
    Input["Highs::readModel"] --> HighsClass["HighsInstance"]
    HighsClass --> Presolve["HPresolve::okSetInput"]
    Presolve --> ReducedModel["PresolvedModel"]
    
    ReducedModel --> Simplex["HEkk (Simplex)"]
    ReducedModel --> IPM["IpxWrapper (Interior Point)"]
    ReducedModel --> PDLP["PDLPSolver (First-order)"]
    
    Simplex --> Solution["HighsSolution"]
    IPM --> Solution
    PDLP --> Solution
```
Sources: [highs/lp_data/Highs.cpp:58-75](), [highs/presolve/HPresolve.cpp:70-75](), [highs/lp_data/Highs.cpp:114-140](), [highs/lp_data/Highs.cpp:24-35]().

## Technical Abbreviations

| Abbreviation | Full Term | Description | Relevant File |
| :--- | :--- | :--- | :--- |
| **CSC** | Compressed Sparse Column | Standard matrix storage format for LP columns. | [highs/presolve/HPresolve.cpp:110-112]() |
| **CSR** | Compressed Sparse Row | Matrix storage format used for row-wise operations. | [highs/presolve/HPresolve.cpp:106-108]() |
| **KKT** | Karush-Kuhn-Tucker | Conditions for optimality in mathematical programming. | [highs/lp_data/Highs.cpp:28]() |
| **MPS** | Mathematical Programming System | Standard file format for defining optimization models. | [app/RunHighs.cpp:76-78]() |
| **PDHG** | Primal-Dual Hybrid Gradient | The underlying algorithm for the PDLP solver. | [highs/pdlp/hipdlp/pdhg.cc:11]() |
| **IIS** | Irreducible Infeasible Subset | Minimal subset of constraints causing infeasibility. | [highs/lp_data/Highs.cpp:128]() |

Sources: [highs/presolve/HPresolve.cpp:106-112](), [highs/lp_data/Highs.cpp:28](), [app/RunHighs.cpp:76-78](), [highs/pdlp/hipdlp/pdhg.cc:11](), [highs/lp_data/Highs.cpp:128]().