<!-- source: DeepWiki mcp.deepwiki.com · repo Z3Prover/z3 · page 12 Command Context and SMT-LIB Interface · fetched 2026-11-19 -->

# Command Context and SMT-LIB Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/api/api_config_params.cpp](src/api/api_config_params.cpp)
- [src/api/api_parsers.cpp](src/api/api_parsers.cpp)
- [src/cmd_context/basic_cmds.cpp](src/cmd_context/basic_cmds.cpp)
- [src/cmd_context/cmd_context.cpp](src/cmd_context/cmd_context.cpp)
- [src/cmd_context/cmd_context.h](src/cmd_context/cmd_context.h)
- [src/cmd_context/pdecl.cpp](src/cmd_context/pdecl.cpp)
- [src/cmd_context/pdecl.h](src/cmd_context/pdecl.h)
- [src/parsers/smt2/smt2parser.cpp](src/parsers/smt2/smt2parser.cpp)
- [src/sat/sat_big.cpp](src/sat/sat_big.cpp)
- [src/sat/sat_big.h](src/sat/sat_big.h)
- [src/shell/datalog_frontend.cpp](src/shell/datalog_frontend.cpp)
- [src/shell/main.cpp](src/shell/main.cpp)
- [src/shell/opt_frontend.cpp](src/shell/opt_frontend.cpp)
- [src/shell/smtlib_frontend.cpp](src/shell/smtlib_frontend.cpp)
- [src/util/gparams.cpp](src/util/gparams.cpp)
- [src/util/gparams.h](src/util/gparams.h)
- [src/util/params.cpp](src/util/params.cpp)
- [src/util/params.h](src/util/params.h)

</details>



The **Command Context and SMT-LIB Interface** subsystem provides the high-level management for Z3's interactive sessions and its primary textual interface, SMT-LIB 2. This layer bridges the gap between raw logical engines (solvers, tactics) and the user-facing command-line interface or SMT-LIB parser.

## High-Level Architecture

The architecture centers around the `cmd_context` class, which maintains the state of a Z3 session, including declared symbols, sorts, tactics, and the current solver state.

### System Entity Map

The following diagram maps the logical components of the command interface to their primary implementation classes in the codebase.

Title: Command Context and Interface Architecture
```mermaid
graph TD
    subgraph "Interface Layer"
        Shell["z3 Shell (main.cpp)"]
        Parser["smt2::parser (smt2parser.cpp)"]
        API["api_parsers.cpp"]
    end

    subgraph "Session Management"
        CCtx["cmd_context (cmd_context.h)"]
        PMgr["pdecl_manager (pdecl.h)"]
        TMgr["tactic_manager (tactic_manager.h)"]
    end

    subgraph "Execution Engines"
        Solver["solver (solver.h)"]
        Tactic["tactic (tactic.h)"]
        Opt["opt_wrapper (cmd_context.h)"]
    end

    Shell --> Parser
    API --> Parser
    Parser --> CCtx
    CCtx --> PMgr
    CCtx --> TMgr
    CCtx --> Solver
    CCtx --> Tactic
    CCtx --> Opt
    
    CCtx -- "manages" --> FDecls["func_decls (cmd_context.h)"]
    CCtx -- "manages" --> SDecls["psort_decl (pdecl.h)"]
```
Sources: [src/cmd_context/cmd_context.h:199-218](), [src/parsers/smt2/smt2parser.cpp:39-45](), [src/shell/main.cpp:145-167](), [src/api/api_parsers.cpp:39-52]()

## Session Management: `cmd_context`

The `cmd_context` class is the central repository for an interactive session. It tracks:
*   **Declarations**: Functions and sorts defined by the user [src/cmd_context/cmd_context.h:48-70]().
*   **State**: The current check-sat state (SAT, UNSAT, UNKNOWN) [src/cmd_context/cmd_context.h:201-207]().
*   **Output Streams**: Management of regular and diagnostic output via `stream_ref` [src/cmd_context/cmd_context.h:142-156]().
*   **Parametric Declarations**: Support for polymorphic/parametric sorts and functions via the `pdecl` system, which uses `psort_inst_cache` for managing instantiations [src/cmd_context/pdecl.cpp:25-31]().

### Command Execution Flow

Title: SMT-LIB Command Execution
```mermaid
sequenceDiagram
    participant S as smt2::scanner
    participant P as smt2::parser
    participant C as cmd_context
    participant CMD as cmd (basic_cmds.cpp)
    participant SOL as solver

    P->>S: scan next token
    P->>P: identify command (e.g., "check-sat")
    P->>C: find_cmd("check-sat")
    C-->>P: return check_sat_cmd object
    P->>CMD: prepare(C)
    P->>CMD: execute(C)
    CMD->>SOL: check_sat()
    SOL-->>CMD: lbool result
    CMD->>C: set_status(result)
```
Sources: [src/parsers/smt2/smt2parser.cpp:40-45](), [src/cmd_context/cmd_context.cpp:53-54](), [src/cmd_context/basic_cmds.cpp:112-122]()

## SMT-LIB 2 Parser and Commands

Z3 implements the SMT-LIB 2.6 standard through a dedicated parser and a command-plugin architecture.

*   **Parser**: The `smt2::parser` handles S-expressions and maps them to Z3 internal `cmd` objects. It maintains an environment `m_env` for local bindings like `let` and `match` [src/parsers/smt2/smt2parser.cpp:39-53]().
*   **Basic Commands**: Implements standard SMT-LIB commands like `(assert ...)`, `(check-sat)`, and `(get-model)`. For example, `get_model_cmd` retrieves the model from the current solver or optimization context [src/cmd_context/basic_cmds.cpp:100-126]().
*   **Parametric Sorts**: The `psort` class hierarchy (e.g., `psort_app`, `psort_var`) handles sort templates that can be instantiated with concrete sorts [src/cmd_context/pdecl.cpp:163-190]().

For details on the command implementation and the parametric declaration system, see [Command Context and SMT-LIB 2 Parser](#12.1).

## Shell Frontends and External Input

The Z3 executable (`z3`) supports multiple frontends beyond SMT-LIB 2, determined by command-line flags or file extensions [src/shell/main.cpp:47-52]().

| Frontend | Flag | Implementation | Purpose |
| :--- | :--- | :--- | :--- |
| SMT-LIB 2 | `-smt2` | `smtlib_frontend.cpp` | Standard SMT solving and script execution [src/shell/smtlib_frontend.cpp:157-192]() |
| Datalog | `-dl` | `datalog_frontend.cpp` | Fixedpoint and Horn clause solving |
| DIMACS | `-dimacs` | `dimacs_frontend.cpp` | Direct SAT solving for CNF files |
| Optimization | `-lp` / `-opb` / `-wcnf` | `opt_frontend.cpp` | MaxSMT and Objective optimization using `opt::context` [src/shell/opt_frontend.cpp:92-109]() |

For details on the shell entry point and specific frontend implementations, see [Shell Frontends and DIMACS Support](#12.2).

## Global Parameters and Configuration

Z3 uses a centralized parameter management system that interacts heavily with the command context.
*   **Global Parameters**: `gparams` manages settings that affect all modules, such as `timeout` or `model` [src/util/gparams.cpp:44-73]().
*   **Normalization**: Parameter names are normalized (e.g., converting `:` or `-` to `_`) to ensure consistency across the API and SMT-LIB interface [src/util/params.cpp:27-43]().
*   **Description**: `param_descrs` provides metadata and default values for parameters, used to generate help messages [src/util/params.cpp:51-71]().

Sources: [src/shell/main.cpp:145-182](), [src/util/gparams.cpp:44-73](), [src/cmd_context/cmd_context.h:211-216](), [src/util/params.cpp:27-49]()

---

