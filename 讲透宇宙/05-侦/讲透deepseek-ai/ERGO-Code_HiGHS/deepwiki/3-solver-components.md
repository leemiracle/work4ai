<!-- source: DeepWiki mcp.deepwiki.com · repo ERGO-Code/HiGHS · page 3 Solver Components · fetched 2026-11-19 -->

# Solver Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [check/TestIis.cpp](check/TestIis.cpp)
- [check/TestMipSolver.cpp](check/TestMipSolver.cpp)
- [check/TestPresolve.cpp](check/TestPresolve.cpp)
- [check/instances/gesa2.mps](check/instances/gesa2.mps)
- [check/instances/issue-2388.lp](check/instances/issue-2388.lp)
- [highs/Highs.h](highs/Highs.h)
- [highs/lp_data/HStruct.h](highs/lp_data/HStruct.h)
- [highs/lp_data/Highs.cpp](highs/lp_data/Highs.cpp)
- [highs/lp_data/HighsIis.cpp](highs/lp_data/HighsIis.cpp)
- [highs/lp_data/HighsIis.h](highs/lp_data/HighsIis.h)
- [highs/lp_data/HighsInterface.cpp](highs/lp_data/HighsInterface.cpp)
- [highs/lp_data/HighsLpSolverObject.h](highs/lp_data/HighsLpSolverObject.h)
- [highs/mip/HighsLpRelaxation.cpp](highs/mip/HighsLpRelaxation.cpp)
- [highs/mip/HighsLpRelaxation.h](highs/mip/HighsLpRelaxation.h)
- [highs/mip/HighsMipSolver.cpp](highs/mip/HighsMipSolver.cpp)
- [highs/mip/HighsMipSolver.h](highs/mip/HighsMipSolver.h)
- [highs/mip/HighsMipSolverData.cpp](highs/mip/HighsMipSolverData.cpp)
- [highs/mip/HighsMipSolverData.h](highs/mip/HighsMipSolverData.h)
- [highs/mip/HighsPrimalHeuristics.cpp](highs/mip/HighsPrimalHeuristics.cpp)
- [highs/presolve/HPresolve.cpp](highs/presolve/HPresolve.cpp)
- [highs/presolve/HPresolve.h](highs/presolve/HPresolve.h)
- [highs/simplex/HApp.h](highs/simplex/HApp.h)
- [highs/simplex/HEkk.cpp](highs/simplex/HEkk.cpp)
- [highs/simplex/HEkk.h](highs/simplex/HEkk.h)
- [highs/simplex/HEkkDebug.cpp](highs/simplex/HEkkDebug.cpp)
- [highs/simplex/HEkkPrimal.cpp](highs/simplex/HEkkPrimal.cpp)
- [highs/simplex/SimplexStruct.h](highs/simplex/SimplexStruct.h)
- [highs/util/HighsLinearSumBounds.cpp](highs/util/HighsLinearSumBounds.cpp)
- [highs/util/HighsLinearSumBounds.h](highs/util/HighsLinearSumBounds.h)

</details>



This document describes the individual solver algorithms and optimization engines within HiGHS. These components implement the core mathematical algorithms for solving linear programming (LP), mixed integer programming (MIP), and quadratic programming (QP) problems.

For information about the main `Highs` class interface and model data structures, see [Core Components](#2). For details about language interfaces and APIs, see [Interfaces and APIs](#4).

## Overview

HiGHS provides multiple solver components that can be selected based on problem type and performance requirements. The solver components are organized into distinct categories for different problem types and solution approaches.

### Solver Architecture

```mermaid
graph TB
    subgraph "User Interface"
        HIGHS["Highs Class (Highs.h)"]
        API["HighsInterface.cpp"]
    end
    
    subgraph "Solver Selection"
        SOLVE_LP["solveLp (HighsSolve.cpp)"]
        MIP_CORE["HighsMipSolver (HighsMipSolver.cpp)"]
    end
    
    subgraph "Linear Programming Solvers"
        SIMPLEX["HEkk (HEkk.h)"]
        IPM["IpxWrapper (IpxWrapper.h)"]
        PDLP["solveLpHiPdlp (HiPdlpWrapper.h)"]
    end
    
    subgraph "Mixed Integer Programming"
        MIP_DATA["HighsMipSolverData"]
        HEURISTICS["HighsPrimalHeuristics"]
        SEARCH["HighsSearch.h"]
    end
    
    subgraph "Preprocessing"
        PRESOLVE["HPresolve (HPresolve.cpp)"]
        IIS["HighsIis (HighsIis.cpp)"]
    end
    
    subgraph "Linear Algebra"
        HFACTOR["HFactor (HFactor.h)"]
    end
    
    HIGHS --> SOLVE_LP
    HIGHS --> MIP_CORE
    
    SOLVE_LP --> SIMPLEX
    SOLVE_LP --> IPM
    SOLVE_LP --> PDLP
    
    MIP_CORE --> MIP_DATA
    MIP_DATA --> HEURISTICS
    MIP_DATA --> PRESOLVE
    
    HIGHS --> PRESOLVE
    HIGHS --> IIS
    
    SIMPLEX --> HFACTOR
```
Sources: [highs/lp_data/HighsSolve.cpp:19-35](), [highs/lp_data/Highs.cpp:52-76](), [highs/mip/HighsMipSolver.cpp:31-70](), [highs/presolve/HPresolve.cpp:70-96]()

## Linear Programming Solvers

HiGHS provides three main LP solver engines: `simplex`, `ipm`, and `pdlp`. For detailed information, see [Linear Programming Solvers](#3.1).

### Simplex Solvers
The simplex method is implemented via the `HEkk` class, which handles the dual and primal simplex algorithms.
- **Dual Simplex**: The core algorithm (`HEkkDual`) is the default for most LP problems [highs/simplex/HEkk.h:20-50]().
- **Primal Simplex**: Implemented in `HEkkPrimal` [highs/simplex/HEkkPrimal.cpp:1-20]().
- **Basis Operations**: Managed through `HFactor` for LU factorization [highs/lp_data/HStruct.h:43-50]().

### Interior Point Method (IPM)
HiGHS uses the `IPX` solver for its interior point method, wrapped in `IpxWrapper.h`.
- **HiPO**: A parallel factorization-based subsystem for IPM [highs/lp_data/Highs.cpp:24-24]().
- **Crossover**: Typically follows IPM to produce a basic solution [highs/lp_data/HighsSolve.cpp:145-151]().

### PDLP Solver
A first-order primal-dual hybrid gradient method for extremely large-scale problems. For details, see [PDLP First-Order Solver](#3.5).

Sources: [highs/lp_data/HighsSolve.cpp:68-117](), [highs/simplex/HEkk.h:1-100](), [highs/lp_data/HStruct.h:60-86]()

## Mixed Integer Programming Solver

The MIP solver (`HighsMipSolver`) follows a branch-and-cut architecture. For detailed information, see [Mixed Integer Programming Solver](#3.2).

### MIP Solver Components

| Component | Code Entity | Role |
|-----------|-------------|------|
| **Solver Core** | `HighsMipSolver` | Main entry point for MIP solving [highs/mip/HighsMipSolver.cpp:95-170](). |
| **Data Container** | `HighsMipSolverData` | Stores clique tables, implications, and cut pools [highs/mip/HighsMipSolverData.cpp:22-85](). |
| **Heuristics** | `HighsPrimalHeuristics` | Implements sub-MIP solvers and rounding [highs/mip/HighsPrimalHeuristics.cpp:35-81](). |
| **LP Relaxation** | `HighsLpRelaxation` | Manages the sequence of LPs solved at nodes [highs/mip/HighsLpRelaxation.cpp:179-200](). |

Sources: [highs/mip/HighsMipSolver.cpp:107-126](), [highs/mip/HighsMipSolverData.h:1-50](), [highs/mip/HighsPrimalHeuristics.h:1-40]()

## Presolve System

The presolve system reduces problem size and improves numerical properties. For detailed information, see [Presolve System](#3.3).

- **HPresolve Class**: The primary engine for performing reductions [highs/presolve/HPresolve.cpp:70-148]().
- **Reductions**: Removes redundant rows, fixes variables, and performs bound propagation [highs/presolve/HPresolve.h:181-203]().
- **Postsolve**: The `HighsPostsolveStack` reconstructs the solution for the original model [highs/presolve/HPresolve.h:35-35]().
- **MIP Presolve**: Specialized reductions for integer variables, including symmetry detection [highs/mip/HighsMipSolverData.cpp:37-37]().

Sources: [highs/presolve/HPresolve.cpp:1-148](), [highs/presolve/HPresolve.h:37-164]()

## Quadratic Programming Solver

HiGHS supports convex Quadratic Programming (QP). For detailed information, see [Quadratic Programming Solver](#3.6).

- **QPASM**: An active-set method (`a_quass.hpp`) for solving QPs [highs/lp_data/Highs.cpp:33-34]().
- **Hessian Handling**: `HighsHessian` data structures store the quadratic objective terms [highs/Highs.h:154-164]().
- **Validation**: HiGHS reports statistics for QPs and MIQPs during model loading [highs/lp_data/HighsInterface.cpp:54-66]().

Sources: [highs/lp_data/HighsInterface.cpp:54-87](), [highs/Highs.h:154-164]()

## Basis Operations and Linear Algebra

The linear algebra core provides the foundation for Simplex and IPM solvers. For detailed information, see [Basis Operations and Linear Algebra](#3.4).

- **HFactor**: LU factorization and system solving core [highs/lp_data/HStruct.h:43-50]().
- **Basis Management**: `HighsBasis` tracks column and row statuses [highs/lp_data/HStruct.h:60-86]().
- **Scaling**: `HighsScale` manages scaling factors to improve numerical stability [highs/lp_data/HStruct.h:88-96]().

Sources: [highs/lp_data/HStruct.h:43-96](), [highs/lp_data/Highs.cpp:100-102]()

## Irreducible Infeasible Set (IIS)

For infeasible models, HiGHS computes an Irreducible Infeasible Set (IIS).

```mermaid
graph LR
    subgraph "IIS Engine (HighsIis.cpp)"
        IIS_CALL["Highs::getIis()"]
        IIS_STRUCT["HighsIis Struct"]
        IIS_STRAT["iis_strategy"]
    end
    
    subgraph "Output Status"
        IIS_BOUND["kIisBoundStatus"]
        IIS_MODEL["kIisModelStatus"]
    end
    
    IIS_CALL --> IIS_STRUCT
    IIS_STRUCT --> IIS_STRAT
    IIS_STRAT --> IIS_BOUND
    IIS_STRAT --> IIS_MODEL
```

- **Functionality**: Identifies a minimal subset of inconsistent constraints [highs/lp_data/Highs.h:265-270]().
- **Reporting**: Provides search progress and iteration counts [check/TestIis.cpp:18-32]().
- **Strategies**: Options to prioritize rows or columns in the search [check/TestIis.cpp:13-16]().

Sources: [highs/lp_data/HighsIis.h:1-50](), [highs/Highs.h:265-270](), [check/TestIis.cpp:42-165]()

---

