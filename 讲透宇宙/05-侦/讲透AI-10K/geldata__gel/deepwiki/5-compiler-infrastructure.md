<!-- source: DeepWiki mcp.deepwiki.com · repo geldata/gel · page 5 Compiler Infrastructure · fetched 2026-11-19 -->

# Compiler Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [edb/edgeql-parser/Cargo.toml](edb/edgeql-parser/Cargo.toml)
- [edb/edgeql-parser/edgeql-parser-derive/Cargo.toml](edb/edgeql-parser/edgeql-parser-derive/Cargo.toml)
- [edb/edgeql-parser/edgeql-parser-python/Cargo.toml](edb/edgeql-parser/edgeql-parser-python/Cargo.toml)
- [edb/edgeql-parser/edgeql-parser-python/src/pynormalize.rs](edb/edgeql-parser/edgeql-parser-python/src/pynormalize.rs)
- [edb/edgeql-parser/src/hash.rs](edb/edgeql-parser/src/hash.rs)
- [edb/edgeql-parser/src/keywords.rs](edb/edgeql-parser/src/keywords.rs)
- [edb/edgeql-parser/src/lib.rs](edb/edgeql-parser/src/lib.rs)
- [edb/edgeql-parser/src/preparser.rs](edb/edgeql-parser/src/preparser.rs)
- [edb/edgeql-parser/src/schema_file.rs](edb/edgeql-parser/src/schema_file.rs)
- [edb/edgeql-parser/src/tokenizer.rs](edb/edgeql-parser/src/tokenizer.rs)
- [edb/edgeql-parser/tests/preparser.rs](edb/edgeql-parser/tests/preparser.rs)
- [edb/edgeql-parser/tests/tokenizer.rs](edb/edgeql-parser/tests/tokenizer.rs)
- [edb/edgeql/compiler/__init__.py](edb/edgeql/compiler/__init__.py)
- [edb/edgeql/compiler/conflicts.py](edb/edgeql/compiler/conflicts.py)
- [edb/edgeql/compiler/context.py](edb/edgeql/compiler/context.py)
- [edb/edgeql/compiler/expr.py](edb/edgeql/compiler/expr.py)
- [edb/edgeql/compiler/func.py](edb/edgeql/compiler/func.py)
- [edb/edgeql/compiler/inference/cardinality.py](edb/edgeql/compiler/inference/cardinality.py)
- [edb/edgeql/compiler/polyres.py](edb/edgeql/compiler/polyres.py)
- [edb/edgeql/compiler/schemactx.py](edb/edgeql/compiler/schemactx.py)
- [edb/edgeql/compiler/setgen.py](edb/edgeql/compiler/setgen.py)
- [edb/edgeql/compiler/stmt.py](edb/edgeql/compiler/stmt.py)
- [edb/edgeql/compiler/stmtctx.py](edb/edgeql/compiler/stmtctx.py)
- [edb/edgeql/compiler/viewgen.py](edb/edgeql/compiler/viewgen.py)
- [edb/edgeql/parser/grammar/keywords.py](edb/edgeql/parser/grammar/keywords.py)
- [edb/edgeql/parser/grammar/statements.py](edb/edgeql/parser/grammar/statements.py)
- [edb/graphql-rewrite/Cargo.toml](edb/graphql-rewrite/Cargo.toml)
- [edb/graphql-rewrite/src/lib.rs](edb/graphql-rewrite/src/lib.rs)
- [edb/ir/ast.py](edb/ir/ast.py)
- [edb/ir/typeutils.py](edb/ir/typeutils.py)
- [edb/ir/utils.py](edb/ir/utils.py)
- [edb/pgsql/compiler/__init__.py](edb/pgsql/compiler/__init__.py)
- [edb/pgsql/compiler/clauses.py](edb/pgsql/compiler/clauses.py)
- [edb/pgsql/compiler/context.py](edb/pgsql/compiler/context.py)
- [edb/pgsql/compiler/dml.py](edb/pgsql/compiler/dml.py)
- [edb/pgsql/compiler/expr.py](edb/pgsql/compiler/expr.py)
- [edb/pgsql/compiler/pathctx.py](edb/pgsql/compiler/pathctx.py)
- [edb/pgsql/compiler/relctx.py](edb/pgsql/compiler/relctx.py)
- [edb/pgsql/compiler/relgen.py](edb/pgsql/compiler/relgen.py)
- [edb/pgsql/compiler/stmt.py](edb/pgsql/compiler/stmt.py)
- [edb/server/compiler/compiler.py](edb/server/compiler/compiler.py)
- [edb/server/compiler/dbstate.py](edb/server/compiler/dbstate.py)
- [edb/server/compiler/status.py](edb/server/compiler/status.py)
- [edb/server/dbview/dbview.pxd](edb/server/dbview/dbview.pxd)
- [edb/server/dbview/dbview.pyx](edb/server/dbview/dbview.pyx)
- [edb/server/pgcon/pgcon.pxd](edb/server/pgcon/pgcon.pxd)
- [edb/server/pgcon/pgcon.pyx](edb/server/pgcon/pgcon.pyx)
- [edb/server/protocol/binary.pxd](edb/server/protocol/binary.pxd)
- [edb/server/protocol/binary.pyx](edb/server/protocol/binary.pyx)
- [edb/server/protocol/execute.pyx](edb/server/protocol/execute.pyx)
- [edb/server/protocol/pg_ext.pxd](edb/server/protocol/pg_ext.pxd)
- [edb/server/protocol/pg_ext.pyx](edb/server/protocol/pg_ext.pyx)
- [tests/schemas/cards_ir_inference.esdl](tests/schemas/cards_ir_inference.esdl)
- [tests/schemas/insert.esdl](tests/schemas/insert.esdl)
- [tests/test_edgeql_delete.py](tests/test_edgeql_delete.py)
- [tests/test_edgeql_insert.py](tests/test_edgeql_insert.py)
- [tests/test_edgeql_ir_card_inference.py](tests/test_edgeql_ir_card_inference.py)
- [tests/test_edgeql_scope.py](tests/test_edgeql_scope.py)
- [tests/test_edgeql_update.py](tests/test_edgeql_update.py)
- [tests/test_indexes.py](tests/test_indexes.py)
- [tests/test_server_proto.py](tests/test_server_proto.py)

</details>



The Compiler Infrastructure in EdgeDB is responsible for transforming EdgeQL queries into executable PostgreSQL queries. This document provides an overview of the compiler's architecture, components, and the compilation process. For information about specific query languages (like EdgeQL), see [Query Languages](#4).

## Overview

EdgeDB's compiler infrastructure transforms EdgeQL (and other supported query languages) into PostgreSQL SQL commands through a multi-stage compilation process. The system uses an intermediate representation (IR) as a bridge between the high-level query languages and the SQL backend. 

```mermaid
flowchart TD
    subgraph "Query Input"
        EdgeQL["EdgeQL Query"]
        GraphQL["GraphQL Query"]
        SQL["SQL Query"]
    end
    
    subgraph "Frontend Compilation"
        Parser["Query Parser"]
        IRGen["IR Generation"]
        TypeCheck["Type Checking"]
        CardInfer["Cardinality Inference"]
    end
    
    subgraph "Backend Compilation"
        PgGen["PostgreSQL Generator"]
        DML["DML Handling"]
        PathCtx["Path Context"]
    end
    
    subgraph "Execution"
        PgSQL["PostgreSQL Query"]
        PgConn["PostgreSQL Connection"]
    end
    
    EdgeQL --> Parser
    GraphQL --> Parser
    SQL --> Parser
    
    Parser --> IRGen
    IRGen --> TypeCheck
    TypeCheck --> CardInfer
    CardInfer --> PgGen
    
    PgGen --> DML
    PgGen --> PathCtx
    DML --> PgSQL
    PathCtx --> PgSQL
    
    PgSQL --> PgConn
```

Sources: [edb/server/compiler/compiler.py:1-982](). [edb/edgeql/compiler/stmt.py:1-141](). [edb/pgsql/compiler/relgen.py:20-69]().

## Compiler Architecture

The compiler architecture consists of several key components organized in a pipeline:

```mermaid
classDiagram
    class Compiler {
        +state: CompilerState
        +compile(user_schema, global_schema, request)
        +compile_in_tx(state, txid, request)
        +compile_sql(user_schema, global_schema, source)
    }
    
    class CompilerState {
        +std_schema: FlatSchema
        +refl_schema: FlatSchema
        +backend_runtime_params: BackendRuntimeParams
        +config_spec: Spec
    }
    
    class CompileContext {
        +compiler_state: CompilerState
        +state: CompilerConnectionState
        +output_format: OutputFormat
        +expected_cardinality_one: bool
        +protocol_version: ProtocolVersion
    }
    
    class CompilerConnectionState {
        +user_schema: Schema
        +global_schema: Schema
        +modaliases: Map
        +session_config: Map
        +database_config: Map
    }
    
    class EdgeQLCompiler {
        +compile_ast_to_ir(tree, schema)
    }
    
    class PgSQLCompiler {
        +compile_ir_to_sql(ir_tree)
    }
    
    Compiler --> CompilerState
    Compiler --> CompileContext
    CompileContext --> CompilerConnectionState
    Compiler --> EdgeQLCompiler
    Compiler --> PgSQLCompiler
```

Sources: [edb/server/compiler/compiler.py:88-395](). [edb/server/compiler/compiler.py:394-605]().

### Core Components

1. **Compiler** (`edb/server/compiler/compiler.py`): The main entry point that coordinates the compilation process
   - Handles schema and state management
   - Coordinates between EdgeQL/IR and PostgreSQL layers
   - Provides caching and reuse of compiled queries

2. **IR System** (`edb/ir/ast.py`): The intermediate representation that bridges EdgeQL and PostgreSQL
   - Represents the semantic structure of the query
   - Tracks types, cardinality, and other metadata
   - Abstracts away language-specific details

3. **EdgeQL Compiler** (`edb/edgeql/compiler/`): Transforms EdgeQL to IR
   - Handles type inference
   - Performs cardinality analysis
   - Manages scoping rules and namespaces

4. **PostgreSQL Compiler** (`edb/pgsql/compiler/`): Transforms IR to SQL
   - Generates appropriate SQL expressions and relations
   - Handles PostgreSQL-specific optimizations
   - Manages efficient path mapping and joins

Sources: [edb/ir/ast.py:22-105](). [edb/edgeql/compiler/context.py:18-63](). [edb/edgeql/compiler/setgen.py:86-127]().

## Compilation Process

The compilation process follows these major steps:

### 1. Query Receipt and Parsing

When a client sends a query to EdgeDB, it's received by the server's protocol handler. The query is then parsed into an abstract syntax tree (AST).

```mermaid
sequenceDiagram
    participant Client
    participant EdgeConnection as "EdgeConnection (binary.pyx)"
    participant Compiler as "Compiler (compiler.py)"
    participant Parser as "EdgeQL Parser"
    
    Client->>EdgeConnection: Send query
    EdgeConnection->>Compiler: compile_serialized_request()
    Compiler->>Parser: Parse query
    Parser-->>Compiler: EdgeQL AST
```

Sources: [edb/server/protocol/binary.pyx:113-150](). [edb/server/compiler/compiler.py:224-289]().

### 2. EdgeQL to IR Compilation

The EdgeQL AST is compiled into an intermediate representation (IR), which is a structured representation of the query that includes typing and cardinality information.

```mermaid
flowchart TD
    AST["EdgeQL AST"] --> Initialize["Initialize context"]
    Initialize --> CompileStmt["Compile statement"]
    CompileStmt --> GenSet["Generate Sets"]
    GenSet --> TypeInfer["Type inference"]
    TypeInfer --> CardInfer["Cardinality inference"]
    CardInfer --> IR["IR Tree"]
    
    subgraph "Statement Compilation"
        CompileSelect["compile_SelectQuery()"]
        CompileInsert["compile_InsertQuery()"]
        CompileUpdate["compile_UpdateQuery()"]
        CompileDelete["compile_DeleteQuery()"]
    end
    
    CompileStmt --> CompileSelect
    CompileStmt --> CompileInsert
    CompileStmt --> CompileUpdate
    CompileStmt --> CompileDelete
```

Sources: [edb/edgeql/compiler/stmt.py:99-163](). [edb/edgeql/compiler/setgen.py:86-155](). [edb/edgeql/compiler/inference/cardinality.py:40-90]().

### 3. IR to PostgreSQL Compilation

The IR is then compiled into PostgreSQL SQL. This involves generating appropriate SQL relations, joins, and expressions that match the semantics of the original EdgeQL query.

```mermaid
flowchart TD
    IR["IR Tree"] --> InitCtx["Initialize SQL context"]
    InitCtx --> GenTop["Generate top-level query"]
    GenTop --> GenRels["Generate relations"]
    GenRels --> GenPaths["Generate paths"]
    GenPaths --> GenJoins["Generate joins"]
    GenJoins --> GenExprs["Generate expressions"]
    GenExprs --> SQL["SQL Query"]
    
    subgraph "Relation Generation"
        GetSetRvar["get_set_rvar()"]
        ProcessSet["process_set_as_*()"]
        GenDML["gen_dml_cte()"]
    end
    
    GenRels --> GetSetRvar
    GetSetRvar --> ProcessSet
    ProcessSet --> GenDML
```

Sources: [edb/pgsql/compiler/relgen.py:158-265](). [edb/pgsql/compiler/dml.py:82-180]().

### 4. Query Execution and Result Processing

The generated SQL is executed against PostgreSQL, and the results are processed and returned to the client.

```mermaid
sequenceDiagram
    participant CompCtx as "Compiler"
    participant PGCon as "PGConnection"
    participant PG as "PostgreSQL"
    participant Client
    
    CompCtx->>PGCon: Execute SQL
    PGCon->>PG: Send query
    PG-->>PGCon: Return results
    PGCon-->>CompCtx: Process results
    CompCtx-->>Client: Serialize & return
```

Sources: [edb/server/protocol/execute.pyx:1-50](). [edb/server/pgcon/pgcon.pyx:121-200]().

## Key Abstractions and Data Structures

### IR Set and Path IDs

Sets are the fundamental unit in EdgeDB's IR. A `Set` represents a collection of values, and each has a unique `PathId` that identifies it within a query.

```mermaid
classDiagram
    class Set {
        +path_id: PathId
        +typeref: TypeRef
        +expr: Expr
    }
    
    class PathId {
        +name_hint: str
        +target_type: TypeRef
        +is_objtype_path(): bool
    }
    
    class TypeRef {
        +id: UUID
        +name_hint: Name
        +is_scalar: bool
        +is_view: bool
    }
    
    Set --> PathId
    Set --> TypeRef
```

Sources: [edb/ir/ast.py:100-120](). [edb/ir/ast.py:120-200]().

### Compiler Context

The compiler context tracks the state of compilation, including schema information, aliases, and scope.

```mermaid
classDiagram
    class CompilerContext {
        +env: Environment
        +path_scope: ScopeTreeNode
        +anchors: Dict
        +view_sets: Dict
        +path_id_namespace: Namespace
    }
    
    class Environment {
        +schema: Schema
        +options: Options
        +aliases: Aliases
        +set_types: Dict
    }
    
    class ScopeTreeNode {
        +path_id: PathId
        +optional: bool
        +fenced: bool
        +children: List
    }
    
    CompilerContext --> Environment
    CompilerContext --> ScopeTreeNode
```

Sources: [edb/edgeql/compiler/context.py:63-120](). [edb/edgeql/compiler/stmtctx.py:74-110]().

### PostgreSQL Query Generation

The PostgreSQL compiler transforms IR into SQL by generating appropriate relations and joins.

```mermaid
classDiagram
    class SetRVar {
        +rvar: PathRangeVar
        +path_id: PathId
        +aspects: List[PathAspect]
    }
    
    class PathRangeVar {
        +relation: Relation
        +query: Query
        +alias: Alias
    }
    
    class OptionalRel {
        +scope_rel: SelectStmt
        +target_rel: SelectStmt
        +emptyrel: SelectStmt
        +unionrel: SelectStmt
    }
    
    SetRVar --> PathRangeVar
```

Sources: [edb/pgsql/compiler/relgen.py:71-105](). [edb/pgsql/compiler/relctx.py:61-139]().

## Key Compiler Modules

### Server Compiler

- **Compiler** (`edb/server/compiler/compiler.py`): Coordinates the compilation process
- **DBState** (`edb/server/compiler/dbstate.py`): Manages database state for compilation
- **Enums** (`edb/server/compiler/enums.py`): Defines enumerations used throughout the compiler

Sources: [edb/server/compiler/compiler.py:20-60]().

### EdgeQL Compiler

- **Statement Compiler** (`edb/edgeql/compiler/stmt.py`): Compiles different statement types
- **Expression Compiler** (`edb/edgeql/compiler/expr.py`): Compiles expressions
- **Set Generation** (`edb/edgeql/compiler/setgen.py`): Generates IR sets
- **View Generation** (`edb/edgeql/compiler/viewgen.py`): Handles shape expressions
- **Inference** (`edb/edgeql/compiler/inference/`): Type and cardinality inference

Sources: [edb/edgeql/compiler/stmt.py:20-45](). [edb/edgeql/compiler/setgen.py:20-40]().

### PostgreSQL Compiler

- **Relation Generation** (`edb/pgsql/compiler/relgen.py`): Generates SQL relations
- **Relation Context** (`edb/pgsql/compiler/relctx.py`): Manages relation context
- **Path Context** (`edb/pgsql/compiler/pathctx.py`): Manages path context
- **DML** (`edb/pgsql/compiler/dml.py`): Handles DML statements

Sources: [edb/pgsql/compiler/relgen.py:20-40](). [edb/pgsql/compiler/dml.py:20-40]().

### IR System

- **AST** (`edb/ir/ast.py`): Defines the IR classes
- **Type Utilities** (`edb/ir/typeutils.py`): Utilities for working with types
- **Utils** (`edb/ir/utils.py`): General IR utilities

Sources: [edb/ir/ast.py:19-40](). [edb/ir/typeutils.py:1-20]().

## Optimizations and Special Features

### Query Caching

EdgeDB uses advanced caching mechanisms to speed up query compilation and execution:

```mermaid
flowchart TD
    Query["EdgeQL Query"] --> Hash["Compute query hash"]
    Hash --> CacheCheck["Check query cache"]
    CacheCheck -- "Cache hit" --> CachedPlan["Use cached plan"]
    CacheCheck -- "Cache miss" --> Compile["Compile query"]
    Compile --> CacheStore["Store in cache"]
    CacheStore --> Plan["PostgreSQL plan"]
    CachedPlan --> Plan
    Plan --> Execute["Execute query"]
```

Sources: [edb/server/dbview/dbview.pyx:143-175](). [edb/server/compiler/compiler.py:224-240]().

### Cardinality Inference

The compiler performs sophisticated cardinality analysis to determine how many results a query will produce:

```mermaid
flowchart TD
    Set["IR Set"] --> InferBase["Infer base cardinality"]
    InferBase --> PropagateUp["Propagate up"]
    PropagateUp --> PropagateDown["Propagate down"]
    PropagateDown --> Finalize["Finalize cardinality"]
    
    subgraph "Cardinality Classes"
        AT_MOST_ONE["AT_MOST_ONE (0 or 1)"]
        ONE["ONE (exactly 1)"]
        AT_LEAST_ONE["AT_LEAST_ONE (1 or more)"]
        MANY["MANY (0 or more)"]
    end
```

Sources: [edb/edgeql/compiler/inference/cardinality.py:40-90](). [edb/edgeql/compiler/inference/cardinality.py:68-85]().

### SQL Statement Generation

For DML statements (INSERT, UPDATE, DELETE), the compiler generates sophisticated CTE-based SQL:

```mermaid
flowchart TD
    DMLStmt["DML IR Statement"] --> InitDML["Initialize DML statement"]
    InitDML --> GenDMLMap["Generate DML map for types"]
    GenDMLMap --> UnionDML["Union DML relations"]
    UnionDML --> WrapDML["Wrap final query"]
    
    subgraph "DML Generation"
        GenInsert["Generate INSERT"]
        GenUpdate["Generate UPDATE"]
        GenDelete["Generate DELETE"]
    end
    
    GenDMLMap --> GenInsert
    GenDMLMap --> GenUpdate
    GenDMLMap --> GenDelete
```

Sources: [edb/pgsql/compiler/dml.py:82-180](). [edb/pgsql/compiler/dml.py:240-360]().

## Conclusion

EdgeDB's compiler infrastructure transforms high-level EdgeQL queries into optimized PostgreSQL queries through a sophisticated compilation pipeline. The system uses an intermediate representation (IR) to bridge the semantic gap between EdgeQL and SQL, allowing for powerful optimizations and type safety. The compiler infrastructure is a key component that enables EdgeDB to provide its powerful and expressive query language while leveraging PostgreSQL's robust storage engine.

---

