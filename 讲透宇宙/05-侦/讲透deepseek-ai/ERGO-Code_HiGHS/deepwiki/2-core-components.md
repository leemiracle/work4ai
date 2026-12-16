<!-- source: DeepWiki mcp.deepwiki.com · repo ERGO-Code/HiGHS · page 2 Core Components · fetched 2026-11-19 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/HighsRuntimeOptions.h](app/HighsRuntimeOptions.h)
- [app/RunHighs.cpp](app/RunHighs.cpp)
- [check/TestIis.cpp](check/TestIis.cpp)
- [highs/Highs.h](highs/Highs.h)
- [highs/io/HMPSIO.cpp](highs/io/HMPSIO.cpp)
- [highs/io/HMPSIO.h](highs/io/HMPSIO.h)
- [highs/lp_data/HConst.h](highs/lp_data/HConst.h)
- [highs/lp_data/HStruct.h](highs/lp_data/HStruct.h)
- [highs/lp_data/Highs.cpp](highs/lp_data/Highs.cpp)
- [highs/lp_data/HighsIis.cpp](highs/lp_data/HighsIis.cpp)
- [highs/lp_data/HighsIis.h](highs/lp_data/HighsIis.h)
- [highs/lp_data/HighsInfo.cpp](highs/lp_data/HighsInfo.cpp)
- [highs/lp_data/HighsInfo.h](highs/lp_data/HighsInfo.h)
- [highs/lp_data/HighsInterface.cpp](highs/lp_data/HighsInterface.cpp)
- [highs/lp_data/HighsLp.cpp](highs/lp_data/HighsLp.cpp)
- [highs/lp_data/HighsLp.h](highs/lp_data/HighsLp.h)
- [highs/lp_data/HighsLpSolverObject.h](highs/lp_data/HighsLpSolverObject.h)
- [highs/lp_data/HighsLpUtils.cpp](highs/lp_data/HighsLpUtils.cpp)
- [highs/lp_data/HighsLpUtils.h](highs/lp_data/HighsLpUtils.h)
- [highs/lp_data/HighsModelUtils.cpp](highs/lp_data/HighsModelUtils.cpp)
- [highs/lp_data/HighsModelUtils.h](highs/lp_data/HighsModelUtils.h)
- [highs/lp_data/HighsOptions.cpp](highs/lp_data/HighsOptions.cpp)
- [highs/lp_data/HighsOptions.h](highs/lp_data/HighsOptions.h)
- [highs/lp_data/HighsSolution.cpp](highs/lp_data/HighsSolution.cpp)
- [highs/lp_data/HighsSolution.h](highs/lp_data/HighsSolution.h)
- [highs/simplex/HApp.h](highs/simplex/HApp.h)
- [highs/util/HFactorRefactor.cpp](highs/util/HFactorRefactor.cpp)
- [highs/util/HighsSparseMatrix.cpp](highs/util/HighsSparseMatrix.cpp)
- [highs/util/HighsUtils.cpp](highs/util/HighsUtils.cpp)
- [highs/util/HighsUtils.h](highs/util/HighsUtils.h)

</details>



This document covers the fundamental classes and data structures that form the foundation of the HiGHS optimization solver. These core components provide the essential building blocks for representing optimization problems, managing solver configuration, handling solutions, and coordinating the solving process.

For details about specific sub-topics, see the following child pages:
- [The Highs Class](#2.1) — Main API interface and optimization pipeline.
- [LP Data Structures](#2.2) — `HighsLp`, `HighsModel`, and sparse matrix formats.
- [Options and Configuration System](#2.3) — `HighsOptions` and parameter management.
- [Model Input/Output](#2.4) — File format support and logging.

## Overview of Core Architecture

The HiGHS core is built around several key components that work together to provide a complete optimization solving framework. The architecture centers on the `Highs` class, which aggregates model data (`HighsModel`), configuration (`HighsOptions`), and solution results.

**Core Component Architecture**
```mermaid
graph TD
    Highs["Highs Class<br/>(Highs.h)"]
    HighsLp["HighsLp<br/>(HighsLp.h)"]
    HighsOptions["HighsOptions<br/>(HighsOptions.h)"]
    HighsSolution["HighsSolution<br/>(HStruct.h)"]
    HighsInfo["HighsInfo<br/>(HighsInfo.h)"]
    HighsBasis["HighsBasis<br/>(HStruct.h)"]
    HighsModel["HighsModel<br/>(HighsModel.h)"]
    
    Highs --> ["model_ : HighsModel"]
    Highs --> ["options_ : HighsOptions"]
    Highs --> ["solution_ : HighsSolution"]
    Highs --> ["info_ : HighsInfo"]
    Highs --> ["basis_ : HighsBasis"]
    HighsModel --> ["lp_ : HighsLp"]
    
    subgraph "Matrix Representation"
        HighsMatrix["HighsSparseMatrix<br/>(HighsSparseMatrix.h)"]
        HighsHessian["HighsHessian<br/>(HighsHessian.h)"]
    end
    
    HighsLp --> ["a_matrix_ : HighsSparseMatrix"]
    HighsModel --> ["hessian_ : HighsHessian"]
    
    subgraph "Status Management"
        HighsStatus["HighsStatus<br/>(HighsStatus.h)"]
        HighsModelStatus["HighsModelStatus<br/>(HConst.h)"]
    end
    
    Highs --> HighsStatus
    Highs --> HighsModelStatus
```
Sources: [highs/Highs.h:43-45](), [highs/lp_data/Highs.cpp:52-76](), [highs/lp_data/HConst.h:201-220](), [highs/lp_data/HStruct.h:20-86]()

## The Highs Class

The `Highs` class is the primary entry point for the library. It encapsulates the optimization pipeline, including presolve, solver selection, and postsolve. It manages the "incumbent" model and provides methods to modify it incrementally.

**Key Responsibilities:**
- **Model Loading**: Methods like `passModel()` [highs/Highs.h:118-151]() and `readModel()` [highs/Highs.h:217-217]().
- **Solver Execution**: The `run()` method triggers the optimization process [highs/Highs.h:234-234]().
- **IIS Computation**: Finding Irreducible Inconsistent Subsets for infeasible models via `getIis()` [highs/lp_data/HighsIis.cpp:157-160]().
- **State Management**: Clearing solver data via `clearSolver()` [highs/lp_data/Highs.cpp:70-76]() and releasing heap memory with `releaseMemory()` [highs/lp_data/Highs.cpp:85-138]().

For details, see [The Highs Class](#2.1).

**Core Highs Class Interface**
```mermaid
graph TD
    User["User Application"]
    HighsClass["Highs Class<br/>(Highs.cpp)"]
    
    subgraph "Model Operations"
        ReadModel["readModel()"]
        PassModel["passModel()"]
        ClearModel["clearModel()"]
    end
    
    subgraph "Solver Control"
        Run["run()"]
        GetIis["getIis()"]
        ReleaseMem["releaseMemory()"]
    end
    
    subgraph "Options Management"
        SetOption["setOptionValue()"]
        ReadOptions["readOptions()"]
    end
    
    subgraph "Solution Access"
        GetSolution["getSolution()"]
        GetInfo["getInfo()"]
        GetStatus["getModelStatus()"]
    end
    
    User --> HighsClass
    HighsClass --> ReadModel
    HighsClass --> PassModel
    HighsClass --> Run
    HighsClass --> SetOption
    HighsClass --> GetSolution
```
Sources: [highs/Highs.h:79-234](), [highs/lp_data/Highs.cpp:52-181]()

## Problem Data Structures

HiGHS uses specialized structures to represent mathematical programs. The `HighsLp` structure handles linear components, while `HighsModel` extends this to include quadratic terms and multiple objectives.

- **HighsLp**: Stores the linear objective, variable bounds, and the constraint matrix `a_matrix_` [highs/lp_data/HighsInterface.cpp:26-67]().
- **HighsHessian**: Stores quadratic objective terms, supporting `kTriangular` and `kSquare` formats [highs/lp_data/HighsInterface.cpp:68-87](), [highs/lp_data/HConst.h:136-136]().
- **Matrix Formats**: Supports `kColwise` (CSC) and `kRowwise` (CSR) through the `HighsSparseMatrix` class [highs/lp_data/HConst.h:134-134]().
- **Solution & Basis**: `HighsSolution` holds primal/dual values [highs/lp_data/HStruct.h:20-35](), while `HighsBasis` stores the status of variables (e.g., `kBasic`, `kLower`) [highs/lp_data/HStruct.h:60-86]().

For details, see [LP Data Structures](#2.2).

Sources: [highs/lp_data/HighsInterface.cpp:25-126](), [highs/lp_data/HConst.h:101-136](), [highs/lp_data/HStruct.h:20-86]()

## Configuration System

The `HighsOptions` system manages parameters using a record-based hierarchy. Each option is represented by an internal record which includes default values and validation logic.

**Option Management:**
- **Accessors**: Options are modified via `setOptionValue()` overloads for `bool`, `int`, `double`, and `string` [highs/lp_data/Highs.cpp:140-180]().
- **Persistence**: Options can be loaded from files using `readOptions()` [highs/lp_data/Highs.cpp:181-193]().
- **Record Types**: The system uses `OptionRecordBool`, `OptionRecordInt`, `OptionRecordDouble`, and `OptionRecordString` to store and validate values [highs/lp_data/HighsOptions.h:47-125]().

For details, see [Options and Configuration System](#2.3).

Sources: [highs/lp_data/Highs.cpp:140-193](), [highs/lp_data/HighsOptions.h:47-125](), [highs/lp_data/HConst.h:109-109]()

## Model Input/Output

HiGHS provides robust I/O for standard optimization file formats and a flexible logging system.

- **File Formats**: Native support for MPS and LP files via the `Filereader` architecture [highs/lp_data/Highs.cpp:21-23]().
- **Logging**: Controlled by `HighsLogOptions`. System supports different levels: `kInfo`, `kDetailed`, `kVerbose`, `kWarning`, and `kError` [highs/lp_data/HConst.h:47-47]().
- **IIS Reporting**: Specialized reporting for Irreducible Inconsistent Subsets, including iteration progress and final status via `HighsIis::reportFinal()` [highs/lp_data/HighsIis.cpp:116-131]().
- **Model Stats**: High-level summaries of model dimensions and types (LP, MIP, QP, etc.) are reported via `reportModelStats()` [highs/lp_data/HighsInterface.cpp:25-126]().

For details, see [Model Input/Output](#2.4).

Sources: [highs/lp_data/Highs.cpp:181-193](), [highs/lp_data/HighsIis.cpp:116-131](), [highs/lp_data/HighsInterface.cpp:25-126]()

---

