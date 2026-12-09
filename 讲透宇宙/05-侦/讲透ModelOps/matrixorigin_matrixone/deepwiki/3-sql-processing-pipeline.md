<!-- source: DeepWiki mcp.deepwiki.com · repo matrixorigin/matrixone · page 3 SQL Processing Pipeline · fetched 2026-11-28 -->

# SQL Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/frontend/authenticate.go](pkg/frontend/authenticate.go)
- [pkg/frontend/authenticate_test.go](pkg/frontend/authenticate_test.go)
- [pkg/frontend/back_exec.go](pkg/frontend/back_exec.go)
- [pkg/frontend/internal_executor.go](pkg/frontend/internal_executor.go)
- [pkg/frontend/mysql_cmd_executor.go](pkg/frontend/mysql_cmd_executor.go)
- [pkg/frontend/mysql_cmd_executor_test.go](pkg/frontend/mysql_cmd_executor_test.go)
- [pkg/frontend/mysql_protocol.go](pkg/frontend/mysql_protocol.go)
- [pkg/frontend/mysql_protocol_test.go](pkg/frontend/mysql_protocol_test.go)
- [pkg/frontend/protocol.go](pkg/frontend/protocol.go)
- [pkg/frontend/protocol_test.go](pkg/frontend/protocol_test.go)
- [pkg/frontend/routine.go](pkg/frontend/routine.go)
- [pkg/frontend/routine_manager.go](pkg/frontend/routine_manager.go)
- [pkg/frontend/routine_manager_test.go](pkg/frontend/routine_manager_test.go)
- [pkg/frontend/routine_test.go](pkg/frontend/routine_test.go)
- [pkg/frontend/session.go](pkg/frontend/session.go)
- [pkg/frontend/session_test.go](pkg/frontend/session_test.go)
- [pkg/frontend/test/types_mock.go](pkg/frontend/test/types_mock.go)
- [pkg/frontend/txn.go](pkg/frontend/txn.go)
- [pkg/frontend/txn_test.go](pkg/frontend/txn_test.go)
- [pkg/frontend/types.go](pkg/frontend/types.go)
- [pkg/frontend/util.go](pkg/frontend/util.go)
- [pkg/frontend/util_test.go](pkg/frontend/util_test.go)
- [pkg/pb/pipeline/pipeline.pb.go](pkg/pb/pipeline/pipeline.pb.go)
- [pkg/pb/plan/plan.pb.go](pkg/pb/plan/plan.pb.go)
- [pkg/sql/compile/compile.go](pkg/sql/compile/compile.go)
- [pkg/sql/compile/compile_test.go](pkg/sql/compile/compile_test.go)
- [pkg/sql/compile/operator.go](pkg/sql/compile/operator.go)
- [pkg/sql/compile/remoterun.go](pkg/sql/compile/remoterun.go)
- [pkg/sql/compile/remoterunClient.go](pkg/sql/compile/remoterunClient.go)
- [pkg/sql/compile/remoterunServer.go](pkg/sql/compile/remoterunServer.go)
- [pkg/sql/compile/remoterunServer_test.go](pkg/sql/compile/remoterunServer_test.go)
- [pkg/sql/compile/remoterun_test.go](pkg/sql/compile/remoterun_test.go)
- [pkg/sql/compile/scope.go](pkg/sql/compile/scope.go)
- [pkg/sql/compile/scope_test.go](pkg/sql/compile/scope_test.go)
- [pkg/sql/compile/types.go](pkg/sql/compile/types.go)
- [pkg/sql/parsers/dialect/mysql/keywords.go](pkg/sql/parsers/dialect/mysql/keywords.go)
- [pkg/sql/parsers/dialect/mysql/mysql_sql.go](pkg/sql/parsers/dialect/mysql/mysql_sql.go)
- [pkg/sql/parsers/dialect/mysql/mysql_sql.y](pkg/sql/parsers/dialect/mysql/mysql_sql.y)
- [pkg/sql/parsers/dialect/mysql/mysql_sql_test.go](pkg/sql/parsers/dialect/mysql/mysql_sql_test.go)
- [pkg/sql/parsers/tree/alter.go](pkg/sql/parsers/tree/alter.go)
- [pkg/sql/parsers/tree/create.go](pkg/sql/parsers/tree/create.go)
- [pkg/sql/plan/agg_pushdown_pullup.go](pkg/sql/plan/agg_pushdown_pullup.go)
- [pkg/sql/plan/base_binder.go](pkg/sql/plan/base_binder.go)
- [pkg/sql/plan/bind_context.go](pkg/sql/plan/bind_context.go)
- [pkg/sql/plan/build.go](pkg/sql/plan/build.go)
- [pkg/sql/plan/build_test.go](pkg/sql/plan/build_test.go)
- [pkg/sql/plan/deepcopy.go](pkg/sql/plan/deepcopy.go)
- [pkg/sql/plan/join_order.go](pkg/sql/plan/join_order.go)
- [pkg/sql/plan/mock.go](pkg/sql/plan/mock.go)
- [pkg/sql/plan/opt_misc.go](pkg/sql/plan/opt_misc.go)
- [pkg/sql/plan/query_builder.go](pkg/sql/plan/query_builder.go)
- [pkg/sql/plan/query_builder_test.go](pkg/sql/plan/query_builder_test.go)
- [pkg/sql/plan/shuffle.go](pkg/sql/plan/shuffle.go)
- [pkg/sql/plan/shuffle_algo.go](pkg/sql/plan/shuffle_algo.go)
- [pkg/sql/plan/shuffle_test.go](pkg/sql/plan/shuffle_test.go)
- [pkg/sql/plan/stats.go](pkg/sql/plan/stats.go)
- [pkg/sql/plan/types.go](pkg/sql/plan/types.go)
- [pkg/sql/plan/utils.go](pkg/sql/plan/utils.go)
- [proto/pipeline.proto](proto/pipeline.proto)
- [proto/plan.proto](proto/plan.proto)
- [test/distributed/cases/optimizer/pushdown.result](test/distributed/cases/optimizer/pushdown.result)
- [test/distributed/cases/optimizer/pushdown.test](test/distributed/cases/optimizer/pushdown.test)

</details>



The SQL Processing Pipeline in MatrixOne is responsible for transforming raw MySQL protocol commands into executable physical plans and returning results to the client. This process spans from initial connection handling in the frontend to distributed execution across multiple Compute Nodes (CN).

## Pipeline Overview

The lifecycle of a SQL query follows a structured path from the MySQL interface through the planning and execution engines:

```mermaid
flowchart TD
    subgraph "Frontend Layer"
        "MySQL_Client" --> "MysqlProtocol"
        "MysqlProtocol" --> "RoutineManager"
        "RoutineManager" --> "Session"
    end

    subgraph "Query Planning (Natural Language to Logic)"
        "Session" --> "parsers.Parse"["parsers.Parse (AST)"]
        "parsers.Parse" --> "QueryBuilder"["plan.QueryBuilder"]
        "QueryBuilder" --> "Optimizer"["plan.Optimize (Rules/Stats)"]
    end

    subgraph "Compilation & Execution (Logic to Code)"
        "Optimizer" --> "Compile"["compile.Compile"]
        "Compile" --> "Scope"["compile.Scope (VM Operators)"]
        "Scope" --> "Pipeline"["vm.pipeline (Execution)"]
    end

    "Pipeline" --> "Storage"["Storage Engine (TAE/S3)"]
```
Sources: [pkg/frontend/mysql_cmd_executor.go:194-212](), [pkg/sql/compile/compile.go:124-154](), [pkg/sql/plan/query_builder.go:74-137]()

## Core Processing Stages

### 1. MySQL Protocol and Frontend Layer
The frontend acts as the entry point for all client interactions. It manages the MySQL wire protocol, authenticates users, and maintains session state. The `RoutineManager` dispatches commands to the `MysqlCmdExecutor`, which orchestrates the query lifecycle.
*   **Key Entities**: `RoutineManager`, `MysqlProtocol`, `Session`, `TxnHandler`.
*   **Details**: For connection handling and session management, see [MySQL Protocol and Frontend Layer](#3.1).

Sources: [pkg/frontend/session.go:137-180](), [pkg/frontend/authenticate.go:77-94]()

### 2. Query Planning and Optimization
MatrixOne converts the Abstract Syntax Tree (AST) into a logical plan using the `QueryBuilder`. This stage involves binding identifiers to catalog objects and applying cost-based or rule-based optimizations.
*   **Optimization**: Includes join reordering, predicate pushdown, and shuffle strategy selection based on `TableStatsInfo`.
*   **Details**: For plan building and optimization rules, see [Query Planning and Optimization](#3.2).

Sources: [pkg/sql/plan/query_builder.go:138-170](), [pkg/sql/plan/stats.go:180-196]()

### 3. Query Compilation and Execution
The `Compile` struct transforms the optimized logical plan into a tree of `Scope` objects. Each scope contains a `vm.Operator` pipeline (e.g., `TableScan`, `HashJoin`, `Group`). MatrixOne supports distributed execution where a coordinator CN dispatches sub-scopes to worker CNs.
*   **Execution Models**: Supports TP (Single CN), AP_ONECN, and AP_MULTICN.
*   **Details**: For VM operators and distributed execution, see [Query Compilation and Execution](#3.3).

Sources: [pkg/sql/compile/compile.go:133-154](), [pkg/sql/compile/scope.go:65-98](), [pkg/sql/compile/operator.go:145-154]()

### 4. Expression Binding and Evaluation
Expressions (arithmetic, logical, functions) are bound from the AST to a plan-time representation and evaluated at runtime using the colexec framework. MatrixOne uses a vectorized expression evaluation system.
*   **Details**: For the function registry and runtime evaluation, see [Expression Binding and Evaluation](#3.4).

Sources: [pkg/sql/plan/utils.go:53-78](), [pkg/sql/plan/base_binder.go]()

### 5. DML and DDL Processing
Data Manipulation (INSERT/UPDATE/DELETE) and Data Definition (CREATE/ALTER/DROP) follow specialized paths. DML involves constraint checking and writing to the `disttae` workspace, while DDL manages the system catalog.
*   **Details**: See [DML Statement Processing](#3.5) and [DDL Statement Processing](#3.6).

Sources: [pkg/frontend/mysql_cmd_executor.go:96-128](), [pkg/sql/parsers/dialect/mysql/mysql_sql.y:85-128]()

## System Entity Mapping

The following diagram maps the logical SQL processing stages to the primary Go structs and interfaces responsible for them.

```mermaid
classDiagram
    class Frontend {
        <<Service>>
        RoutineManager
        Session
        MysqlCmdExecutor
    }
    class Planner {
        <<Package plan>>
        QueryBuilder
        BindContext
        Optimizer
    }
    class Compiler {
        <<Package compile>>
        Compile
        Scope
    }
    class Executor {
        <<Package vm>>
        Operator
        Process
    }

    Frontend ..> Planner : "1. tree.Statement (AST)"
    Planner ..> Compiler : "2. plan.Plan"
    Compiler ..> Executor : "3. vm.Operator Tree"
```
Sources: [pkg/frontend/mysql_cmd_executor.go:194-212](), [pkg/sql/compile/compile.go:124-154](), [pkg/sql/plan/query_builder.go:138-170](), [pkg/vm/process/process.go]()

## Execution Type Determination
MatrixOne dynamically chooses an execution strategy based on estimated cost and query characteristics:
*   **TP**: Low-latency, single-row or small-range lookups.
*   **AP_ONECN**: Analytical queries that fit within a single node's resources.
*   **AP_MULTICN**: Large-scale analytical queries requiring distributed parallel processing and data shuffling.

Sources: [pkg/sql/plan/stats.go:102-108](), [pkg/sql/compile/compile.go:110-117]()

---

