<!-- source: DeepWiki mcp.deepwiki.com · repo geldata/gel · page 4 Query Languages · fetched 2026-11-19 -->

# Query Languages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [edb/graphql/compiler.py](edb/graphql/compiler.py)
- [edb/graphql/extension.pyx](edb/graphql/extension.pyx)
- [edb/graphql/translator.py](edb/graphql/translator.py)
- [edb/graphql/types.py](edb/graphql/types.py)
- [edb/pgsql/ast.py](edb/pgsql/ast.py)
- [edb/pgsql/codegen.py](edb/pgsql/codegen.py)
- [edb/pgsql/parser/ast_builder.py](edb/pgsql/parser/ast_builder.py)
- [edb/pgsql/resolver/__init__.py](edb/pgsql/resolver/__init__.py)
- [edb/pgsql/resolver/command.py](edb/pgsql/resolver/command.py)
- [edb/pgsql/resolver/context.py](edb/pgsql/resolver/context.py)
- [edb/pgsql/resolver/dispatch.py](edb/pgsql/resolver/dispatch.py)
- [edb/pgsql/resolver/expr.py](edb/pgsql/resolver/expr.py)
- [edb/pgsql/resolver/range_var.py](edb/pgsql/resolver/range_var.py)
- [edb/pgsql/resolver/relation.py](edb/pgsql/resolver/relation.py)
- [edb/pgsql/resolver/static.py](edb/pgsql/resolver/static.py)
- [edb/server/compiler/sql.py](edb/server/compiler/sql.py)
- [edb/server/protocol/edgeql_ext.pyx](edb/server/protocol/edgeql_ext.pyx)
- [edb/server/protocol/execute.pyi](edb/server/protocol/execute.pyi)
- [edb/server/protocol/system_api.py](edb/server/protocol/system_api.py)
- [edb/testbase/http.py](edb/testbase/http.py)
- [tests/schemas/graphql.esdl](tests/schemas/graphql.esdl)
- [tests/schemas/graphql_other.esdl](tests/schemas/graphql_other.esdl)
- [tests/schemas/graphql_schema.esdl](tests/schemas/graphql_schema.esdl)
- [tests/schemas/graphql_schema_other.esdl](tests/schemas/graphql_schema_other.esdl)
- [tests/schemas/graphql_setup.edgeql](tests/schemas/graphql_setup.edgeql)
- [tests/schemas/movies.esdl](tests/schemas/movies.esdl)
- [tests/test_edgeql_expressions.py](tests/test_edgeql_expressions.py)
- [tests/test_edgeql_functions.py](tests/test_edgeql_functions.py)
- [tests/test_edgeql_select.py](tests/test_edgeql_select.py)
- [tests/test_edgeql_syntax.py](tests/test_edgeql_syntax.py)
- [tests/test_http_auth.py](tests/test_http_auth.py)
- [tests/test_http_edgeql.py](tests/test_http_edgeql.py)
- [tests/test_http_graphql_mutation.py](tests/test_http_graphql_mutation.py)
- [tests/test_http_graphql_query.py](tests/test_http_graphql_query.py)
- [tests/test_http_graphql_schema.py](tests/test_http_graphql_schema.py)
- [tests/test_http_notebook.py](tests/test_http_notebook.py)
- [tests/test_sql_dml.py](tests/test_sql_dml.py)
- [tests/test_sql_parse.py](tests/test_sql_parse.py)
- [tests/test_sql_query.py](tests/test_sql_query.py)

</details>



This page provides an overview of the query languages supported by EdgeDB. EdgeDB offers multiple interfaces for data access, each with its own syntax and capabilities. The primary query languages are EdgeQL (EdgeDB's native language), GraphQL, and SQL. This page discusses how these languages are implemented, how they relate to each other, and the key features of each.

For information about the EdgeQL language syntax details, see [EdgeQL Syntax and Expressions](#4.1.1). For information about the compiler infrastructure that processes these languages, see [Compiler Infrastructure](#5).

## Query Languages Overview

EdgeDB supports three primary query interfaces:

1. **EdgeQL** - The native query language of EdgeDB, designed specifically for working with the EdgeDB type system and data model.
2. **GraphQL** - A GraphQL interface that maps EdgeDB's schema to GraphQL types and translates GraphQL queries to EdgeQL.
3. **SQL** - A PostgreSQL-compatible SQL interface that allows querying EdgeDB using SQL syntax.

```mermaid
flowchart LR
    subgraph "Query Languages"
        EdgeQL["EdgeQL"]
        GraphQL["GraphQL"]
        SQL["SQL"]
    end
    
    subgraph "Processing Pipeline"
        Parser["Parser"]
        IRGen["IR Generation"]
        PgCompiler["PostgreSQL Compiler"]
    end
    
    EdgeQL --> Parser
    GraphQL --> Translator["GraphQL Translator"]
    Translator --> EdgeQL
    SQL --> SQLResolver["SQL Resolver"]
    SQLResolver --> PgCompiler
    
    Parser --> IRGen
    IRGen --> PgCompiler
    PgCompiler --> PGDB["PostgreSQL Database"]
```

Sources: 
- [edb/graphql/translator.py:184-309](edb/graphql/translator.py:184-309)
- [edb/pgsql/resolver/command.py:19-21](edb/pgsql/resolver/command.py:19-21)
- [edb/pgsql/resolver/expr.py:20-22](edb/pgsql/resolver/expr.py:20-22)

## EdgeQL

EdgeQL is the primary and native query language of EdgeDB. It's designed specifically for the EdgeDB object-relational data model and type system.

### Key Features

- **Path-based navigation**: Access nested properties using dot notation
- **Strong typing**: Rigid type system with explicit casting
- **Set-based operations**: Works with sets of values and objects
- **Comprehensive standard library**: Built-in functions for common operations
- **Composable queries**: Combine queries using WITH blocks

```mermaid
flowchart TD
    subgraph "EdgeQL Query Processing"
        EdgeQLQuery["EdgeQL Query"]
        EdgeQLParser["EdgeQL Parser"]
        AST["Abstract Syntax Tree"]
        IRGenerator["IR Generator"]
        TypeCheck["Type Checking"]
        Inference["Cardinality Inference"]
        IR["Intermediate Representation"]
        PgGen["PostgreSQL Generator"]
        PgSQL["PostgreSQL Query"]
    end
    
    EdgeQLQuery --> EdgeQLParser
    EdgeQLParser --> AST
    AST --> IRGenerator
    IRGenerator --> TypeCheck
    TypeCheck --> Inference
    Inference --> IR
    IR --> PgGen
    PgGen --> PgSQL
```

Sources:
- [tests/test_edgeql_expressions.py:19-118](tests/test_edgeql_expressions.py:19-118)
- [tests/test_edgeql_select.py:36-90](tests/test_edgeql_select.py:36-90)
- [tests/test_edgeql_syntax.py:44-105](tests/test_edgeql_syntax.py:44-105)

### EdgeQL Type System

EdgeQL has a rich type system that includes scalar types, object types, arrays, and tuples. The type system is fundamental to how queries are processed and validated.

#### Scalar Types

EdgeQL supports various scalar types:

| Category | Types |
| --- | --- |
| Numeric | int16, int32, int64, float32, float64, decimal, bigint |
| String | str |
| Boolean | bool |
| Date/Time | datetime, duration, cal::local_date, cal::local_time, cal::local_datetime |
| Other | uuid, json, bytes |

Sources:
- [tests/test_edgeql_expressions.py:47-163](tests/test_edgeql_expressions.py:47-163)
- [edb/graphql/types.py:237-263](edb/graphql/types.py:237-263)

## GraphQL Interface

EdgeDB provides a GraphQL interface that maps EdgeDB's schema to GraphQL types and translates GraphQL queries to EdgeQL for execution.

### Implementation Architecture

```mermaid
flowchart TD
    subgraph "GraphQL Processing"
        GraphQLQuery["GraphQL Query"]
        GQLParser["GraphQL Parser"]
        GQLTranslator["GraphQL Translator"]
        EdgeQLQuery["EdgeQL Query"]
        EdgeQLProcessor["EdgeQL Processor"]
        Results["Query Results"]
    end
    
    GraphQLQuery --> GQLParser
    GQLParser --> GQLTranslator
    GQLTranslator --> EdgeQLQuery
    EdgeQLQuery --> EdgeQLProcessor
    EdgeQLProcessor --> Results
```

Sources:
- [edb/graphql/translator.py:158-306](edb/graphql/translator.py:158-306)
- [tests/test_http_graphql_query.py:31-98](tests/test_http_graphql_query.py:31-98)

### Type Mapping

The GraphQL interface maps EdgeDB types to GraphQL types:

| EdgeDB Type | GraphQL Type |
| --- | --- |
| std::str | String |
| std::int16/int32 | Int |
| std::int64 | Int64 (custom scalar) |
| std::float32/float64 | Float |
| std::decimal | Decimal (custom scalar) |
| std::bool | Boolean |
| std::uuid | ID |
| std::json | JSON (custom scalar) |
| std::datetime | String |
| Object types | GraphQL object types |
| Links | GraphQL fields |

Sources:
- [edb/graphql/types.py:237-263](edb/graphql/types.py:237-263)
- [edb/graphql/types.py:267-276](edb/graphql/types.py:267-276)

### Query Translation Process

The GraphQL translator converts GraphQL queries to EdgeQL:

1. Parse the GraphQL query into an AST
2. Process operations and fragments
3. Translate fields and arguments to EdgeQL syntax
4. Handle filtering, ordering, and pagination
5. Execute the resulting EdgeQL query

Sources:
- [edb/graphql/translator.py:184-307](edb/graphql/translator.py:184-307)
- [tests/test_http_graphql_query.py:34-46](tests/test_http_graphql_query.py:34-46)

## SQL Interface

EdgeDB provides a PostgreSQL-compatible SQL interface that allows querying EdgeDB data using SQL syntax. This interface translates SQL queries to EdgeDB's internal format.

### SQL Resolver Architecture

```mermaid
flowchart TD
    subgraph "SQL Query Processing"
        SQLQuery["SQL Query"]
        SQLParser["SQL Parser"]
        SQLResolver["SQL Resolver"]
        PgAST["PostgreSQL AST"]
        ModifiedPgAST["Modified PG AST"]
        PgSQL["PostgreSQL Query"]
        Execution["Query Execution"]
    end
    
    SQLQuery --> SQLParser
    SQLParser --> PgAST
    PgAST --> SQLResolver
    SQLResolver --> ModifiedPgAST
    ModifiedPgAST --> PgSQL
    PgSQL --> Execution
```

Sources:
- [edb/pgsql/resolver/command.py:19-46](edb/pgsql/resolver/command.py:19-46)
- [edb/pgsql/resolver/expr.py:20-22](edb/pgsql/resolver/expr.py:20-22)
- [edb/pgsql/resolver/relation.py:19-35](edb/pgsql/resolver/relation.py:19-35)

### SQL Features

The SQL interface supports:

- **SELECT queries**: Query data with SQL syntax
- **Table and column references**: Access EdgeDB object types and properties
- **Joins**: Join multiple tables
- **WHERE clauses**: Filter data
- **Aggregations**: Use aggregate functions
- **Ordering and grouping**: ORDER BY and GROUP BY
- **DML statements**: INSERT, UPDATE, DELETE

Sources:
- [tests/test_sql_query.py:111-226](tests/test_sql_query.py:111-226)
- [tests/test_sql_dml.py:32-143](tests/test_sql_dml.py:32-143)

### SQL to EdgeDB Mapping

The SQL interface maps SQL constructs to EdgeDB concepts:

| SQL Construct | EdgeDB Concept |
| --- | --- |
| Table | Object Type |
| Column | Property |
| Foreign Key | Link |
| Row | Object |
| JOIN | Link traversal |

Sources:
- [edb/pgsql/resolver/relation.py:37-54](edb/pgsql/resolver/relation.py:37-54)
- [tests/test_sql_query.py:145-155](tests/test_sql_query.py:145-155)

## Query Processing Pipeline

All query languages in EdgeDB ultimately flow through a unified processing pipeline:

```mermaid
flowchart TD
    subgraph "Client Interfaces"
        EdgeQL["EdgeQL Query"]
        GraphQL["GraphQL Query"]
        SQL["SQL Query"]
    end
    
    subgraph "Query Processing"
        Parsing["Query Parsing"]
        Translation["Query Translation"]
        IR["Intermediate Representation"]
        PgGeneration["PostgreSQL Generation"]
        Execution["Query Execution"]
        Results["Result Serialization"]
    end
    
    EdgeQL --> Parsing
    GraphQL --> Translation
    Translation --> Parsing
    SQL --> Parsing
    
    Parsing --> IR
    IR --> PgGeneration
    PgGeneration --> Execution
    Execution --> Results
    Results --> Client["Client Response"]
```

Sources:
- [edb/graphql/translator.py:184-307](edb/graphql/translator.py:184-307)
- [edb/pgsql/codegen.py:37-82](edb/pgsql/codegen.py:37-82)
- [edb/pgsql/resolver/command.py:146-159](edb/pgsql/resolver/command.py:146-159)

## Inter-language Relationships

The three query languages are related in several ways:

1. **EdgeQL as the foundation**: Both GraphQL and SQL interfaces ultimately translate to EdgeQL or EdgeDB's internal representation.

2. **Shared compiler infrastructure**: All languages use components of the same compiler infrastructure, including type checking and code generation.

3. **Common data model**: All languages access the same underlying data model defined by EdgeDB schemas.

```mermaid
flowchart TD
    subgraph "Client Interfaces"
        EdgeQL["EdgeQL Client"]
        GraphQL["GraphQL Client"]
        SQL["SQL Client"]
    end
    
    subgraph "Language Processing"
        EdgeQLParser["EdgeQL Parser"]
        GraphQLTranslator["GraphQL Translator"]
        SQLResolver["SQL Resolver"]
    end
    
    subgraph "Common Compiler Infrastructure"
        IR["Intermediate Representation"]
        TypeChecker["Type Checker"]
        PgCompiler["PostgreSQL Compiler"]
    end
    
    subgraph "Storage"
        PGDB["PostgreSQL Database"]
    end
    
    EdgeQL --> EdgeQLParser
    GraphQL --> GraphQLTranslator
    GraphQLTranslator --> EdgeQLParser
    SQL --> SQLResolver
    
    EdgeQLParser --> IR
    SQLResolver --> PgCompiler
    
    IR --> TypeChecker
    TypeChecker --> PgCompiler
    PgCompiler --> PGDB
```

Sources:
- [edb/graphql/translator.py:260-306](edb/graphql/translator.py:260-306)
- [edb/pgsql/resolver/command.py:146-159](edb/pgsql/resolver/command.py:146-159)
- [edb/pgsql/resolver/static.py:19-22](edb/pgsql/resolver/static.py:19-22)

## Protocol Support

Each query language is accessible through different protocols:

| Query Language | Protocol Access |
| --- | --- |
| EdgeQL | Binary protocol, HTTP |
| GraphQL | HTTP/GraphQL |
| SQL | PostgreSQL wire protocol |

Sources:
- [edb/server/protocol/edgeql_ext.pyx:1-4](edb/server/protocol/edgeql_ext.pyx:1-4)
- [tests/test_http_edgeql.py:30-33](tests/test_http_edgeql.py:30-33)
- [tests/test_http_graphql_query.py:31-46](tests/test_http_graphql_query.py:31-46)
- [tests/test_sql_query.py:42-44](tests/test_sql_query.py:42-44)

This architecture allows EdgeDB to provide multiple access patterns to the same underlying data, accommodating different developer preferences and integration scenarios while maintaining the integrity and performance advantages of the EdgeDB type system.

---

