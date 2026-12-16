<!-- source: DeepWiki mcp.deepwiki.com · repo ClickHouse/ClickHouse · page 4 Query Processing · fetched 2026-11-19 -->

# Query Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ar/reference/functions/table-functions/null.mdx](docs/ar/reference/functions/table-functions/null.mdx)
- [docs/es/reference/functions/table-functions/null.mdx](docs/es/reference/functions/table-functions/null.mdx)
- [docs/fr/reference/functions/table-functions/null.mdx](docs/fr/reference/functions/table-functions/null.mdx)
- [docs/ja/reference/functions/table-functions/null.mdx](docs/ja/reference/functions/table-functions/null.mdx)
- [docs/ko/reference/functions/table-functions/null.mdx](docs/ko/reference/functions/table-functions/null.mdx)
- [docs/pt-BR/reference/functions/table-functions/null.mdx](docs/pt-BR/reference/functions/table-functions/null.mdx)
- [docs/reference/functions/table-functions/null.mdx](docs/reference/functions/table-functions/null.mdx)
- [docs/ru/reference/functions/table-functions/null.mdx](docs/ru/reference/functions/table-functions/null.mdx)
- [docs/zh/reference/functions/table-functions/null.mdx](docs/zh/reference/functions/table-functions/null.mdx)
- [src/AggregateFunctions/WindowFunction.h](src/AggregateFunctions/WindowFunction.h)
- [src/Analyzer/Resolve/evaluateScalarSubqueryIfNeeded.cpp](src/Analyzer/Resolve/evaluateScalarSubqueryIfNeeded.cpp)
- [src/IO/ConcatReadBuffer.h](src/IO/ConcatReadBuffer.h)
- [src/IO/ConcatReadBufferFromFile.cpp](src/IO/ConcatReadBufferFromFile.cpp)
- [src/IO/ConcatReadBufferFromFile.h](src/IO/ConcatReadBufferFromFile.h)
- [src/Interpreters/Access/InterpreterCreateQuotaQuery.cpp](src/Interpreters/Access/InterpreterCreateQuotaQuery.cpp)
- [src/Interpreters/Access/InterpreterExecuteAsQuery.cpp](src/Interpreters/Access/InterpreterExecuteAsQuery.cpp)
- [src/Interpreters/DuplicateOrderByVisitor.cpp](src/Interpreters/DuplicateOrderByVisitor.cpp)
- [src/Interpreters/DuplicateOrderByVisitor.h](src/Interpreters/DuplicateOrderByVisitor.h)
- [src/Interpreters/ExecuteScalarSubqueriesVisitor.cpp](src/Interpreters/ExecuteScalarSubqueriesVisitor.cpp)
- [src/Interpreters/ExecuteScalarSubqueriesVisitor.h](src/Interpreters/ExecuteScalarSubqueriesVisitor.h)
- [src/Interpreters/GlobalSubqueriesVisitor.h](src/Interpreters/GlobalSubqueriesVisitor.h)
- [src/Interpreters/GroupingSetsRewriterVisitor.cpp](src/Interpreters/GroupingSetsRewriterVisitor.cpp)
- [src/Interpreters/GroupingSetsRewriterVisitor.h](src/Interpreters/GroupingSetsRewriterVisitor.h)
- [src/Interpreters/InJoinSubqueriesPreprocessor.cpp](src/Interpreters/InJoinSubqueriesPreprocessor.cpp)
- [src/Interpreters/InJoinSubqueriesPreprocessor.h](src/Interpreters/InJoinSubqueriesPreprocessor.h)
- [src/Interpreters/InterpreterCreateQuery.cpp](src/Interpreters/InterpreterCreateQuery.cpp)
- [src/Interpreters/InterpreterDescribeQuery.cpp](src/Interpreters/InterpreterDescribeQuery.cpp)
- [src/Interpreters/InterpreterExistsQuery.cpp](src/Interpreters/InterpreterExistsQuery.cpp)
- [src/Interpreters/InterpreterParallelWithQuery.cpp](src/Interpreters/InterpreterParallelWithQuery.cpp)
- [src/Interpreters/InterpreterSelectQuery.cpp](src/Interpreters/InterpreterSelectQuery.cpp)
- [src/Interpreters/InterpreterSelectQuery.h](src/Interpreters/InterpreterSelectQuery.h)
- [src/Interpreters/InterpreterSelectQueryAnalyzer.cpp](src/Interpreters/InterpreterSelectQueryAnalyzer.cpp)
- [src/Interpreters/InterpreterSelectQueryAnalyzer.h](src/Interpreters/InterpreterSelectQueryAnalyzer.h)
- [src/Interpreters/InterpreterSetQuery.cpp](src/Interpreters/InterpreterSetQuery.cpp)
- [src/Interpreters/InterpreterSystemQuery.cpp](src/Interpreters/InterpreterSystemQuery.cpp)
- [src/Interpreters/InterpreterTransactionControlQuery.cpp](src/Interpreters/InterpreterTransactionControlQuery.cpp)
- [src/Interpreters/RedundantFunctionsInOrderByVisitor.h](src/Interpreters/RedundantFunctionsInOrderByVisitor.h)
- [src/Interpreters/RewriteOrderByVisitor.cpp](src/Interpreters/RewriteOrderByVisitor.cpp)
- [src/Interpreters/RewriteOrderByVisitor.hpp](src/Interpreters/RewriteOrderByVisitor.hpp)
- [src/Interpreters/executeQuery.cpp](src/Interpreters/executeQuery.cpp)
- [src/Planner/Planner.cpp](src/Planner/Planner.cpp)
- [src/Processors/FractionalLimitTransform.cpp](src/Processors/FractionalLimitTransform.cpp)
- [src/Processors/FractionalLimitTransform.h](src/Processors/FractionalLimitTransform.h)
- [src/Processors/FractionalOffsetTransform.cpp](src/Processors/FractionalOffsetTransform.cpp)
- [src/Processors/LimitTransform.cpp](src/Processors/LimitTransform.cpp)
- [src/Processors/LimitTransform.h](src/Processors/LimitTransform.h)
- [src/Processors/NegativeLimitTransform.cpp](src/Processors/NegativeLimitTransform.cpp)
- [src/Processors/NegativeLimitTransform.h](src/Processors/NegativeLimitTransform.h)
- [src/Processors/NegativeOffsetTransform.cpp](src/Processors/NegativeOffsetTransform.cpp)
- [src/Processors/OffsetTransform.cpp](src/Processors/OffsetTransform.cpp)
- [src/Processors/PingPongProcessor.cpp](src/Processors/PingPongProcessor.cpp)
- [src/Processors/PingPongProcessor.h](src/Processors/PingPongProcessor.h)
- [src/QueryPipeline/printPipeline.h](src/QueryPipeline/printPipeline.h)
- [src/TableFunctions/TableFunctionNull.cpp](src/TableFunctions/TableFunctionNull.cpp)

</details>



Query processing in ClickHouse encompasses the complete pipeline from receiving input data or SQL queries to producing formatted output results. This page provides an overview of how queries flow through parsing, analysis, planning, optimization, execution, and result serialization stages.

For detailed information about query plan optimization strategies, see [Query Plan Optimization](#4.1). For comprehensive coverage of data format parsing and serialization, see [Data Formats and Serialization](#4.2). For details on semantic analysis and planning, see [Query Analysis and Planning](#4.3). Execution specifics including aggregation and joins are in [Aggregation and Join Execution](#4.4). DDL and database engine management is covered in [Database and DDL Management](#4.5).

## Purpose and Scope

This document describes:

- The end-to-end query processing pipeline from entry point to execution.  
- How query context and settings control processing behavior.  
- The interaction between query plans, pipeline construction, and the execution graph.  
- The role of format parsers and serializers in the pipeline.  
- Key components involved in query processing, including `ActionsDAG` for expression evaluation and `Aggregator` for hash-table based processing.

All references to code entities use explicit file paths and line ranges for clarity.

## Query Processing Pipeline

The complete query processing pipeline involves several distinct stages. The architecture separates parsing and analysis from logical and physical query planning, optimization, and eventual execution on data sources, culminating in formatted output to clients.

### Query Processing Flow

```mermaid
graph TB
    subgraph "Natural_Language_To_Code_Entity_Space_Parsing"
        NL_ENTRY["Query Entry Point"] --> CODE_EXEC["src/Interpreters/executeQuery.cpp:executeQueryImpl"]
        CODE_EXEC --> NL_PARSE["SQL Parsing"]
        NL_PARSE --> CODE_PARSER["src/Parsers/ParserQuery.h"]
        CODE_PARSER --> CODE_AST["Parsers/IAST / ASTSelectQuery"]
        CODE_AST --> NL_ANALYSIS["Semantic Analysis"]
        NL_ANALYSIS --> CODE_ANALYZER["src/Interpreters/InterpreterSelectQueryAnalyzer.cpp"]
        CODE_ANALYZER --> CODE_PLANNER["src/Planner/Planner.cpp"]
    end
    
    subgraph "Planning & Optimization"
        PLAN["QueryPlan<br/>src/Processors/QueryPlan/QueryPlan.cpp"]
        STEPS["IQueryPlanStep<br/>Filter, Expression, Aggregate, Join Steps"]
        OPT["QueryPlanOptimizations<br/>Optimizations.h"]
    end
    
    subgraph "Execution Pipeline"
        BUILDER["QueryPipelineBuilder<br/>src/QueryPipeline/QueryPipelineBuilder.cpp"]
        PIPELINE["QueryPipeline"]
        GRAPH["ExecutingGraph<br/>ExecutingGraph.cpp"]
        EXECUTOR["PipelineExecutor<br/>src/Processors/Executors/PipelineExecutor.cpp"]
    end
    
    subgraph "Data Handling"
        FORMAT_IN["IInputFormat<br/>src/Formats/FormatFactory.h"]
        FORMAT_OUT["IOutputFormat<br/>src/Formats/FormatFactory.h"]
        DAG["ActionsDAG<br/>src/Interpreters/ExpressionActions.h"]
    end
    
    CODE_PLANNER --> PLAN
    PLAN --> STEPS
    STEPS --> OPT
    OPT --> BUILDER
    
    BUILDER --> PIPELINE
    PIPELINE --> GRAPH
    GRAPH --> EXECUTOR
    
    FORMAT_IN --> CODE_EXEC
    DAG --> STEPS
    EXECUTOR --> FORMAT_OUT
```

- **Parsing:** Queries begin their journey by being parsed into an Abstract Syntax Tree (AST) using parser components (`ParserQuery`) from [src/Interpreters/executeQuery.cpp:65-91]() and [src/Parsers/ParserQuery.h]().
- **Semantic Analysis:** The modern experimental analyzer (`InterpreterSelectQueryAnalyzer`) performs semantic validation and query rewriting, producing a `QueryPlan` via [src/Planner/Planner.cpp:1-50]().
- **Plan Construction:** The `QueryPlan` is a tree of logical steps representing data sources and transformations [src/Processors/QueryPlan/QueryPlan.cpp:29-39]().
- **Optimization:** QueryPlan optimization applies rules such as filter pushdown, join reordering, and read order optimization.
- **Execution Preparation:** Query pipelines are built from the optimized plan and executed using thread pools and executors [src/QueryPipeline/QueryPipelineBuilder.cpp:10-50]().
- **Data Handling:** Input and output formats parse and serialize data blocks; expression evaluation happens via `ActionsDAG` [src/Interpreters/ExpressionActions.h]().

Sources: [src/Interpreters/executeQuery.cpp:65-91](), [src/Processors/QueryPlan/QueryPlan.cpp:29-39](), [src/QueryPipeline/QueryPipelineBuilder.cpp:10-50](), [src/Processors/Executors/PipelineExecutor.cpp:30-50](), [src/Planner/Planner.cpp:1-50]()

### Pipeline Stages Description

- **Query Parsing and AST Construction:** The SQL text is tokenized and parsed into an AST representing the syntactic structure of the query [src/Parsers/ParserSelectQuery.cpp:1-182]().
- **Semantic Analysis and Planning:** Depending on the setting `allow_experimental_analyzer`, an experimental analyzer can be used to build a semantic query tree and create the initial logical plan [src/Interpreters/executeQuery.cpp:70-70](), [src/Planner/Planner.cpp:1-153]().
- **Query Plan Optimization:** The logical plan is optimized by applying rewrite rules and pushdowns [src/Processors/QueryPlan/Optimizations/filterPushDown.cpp:1-171]() [src/Processors/QueryPlan/Optimizations/optimizeReadInOrder.cpp:1-178]().
- **Pipeline Building and Execution:** The optimized `QueryPlan` is converted into a `QueryPipeline`, an executable graph of processors [src/Processors/QueryPlan/QueryPlan.cpp:183-206](), [src/Processors/Executors/PipelineExecutor.cpp:30-50]().
- **Serialization and Data Formats:** Input formats deserialize external data into block streams, and output formats serialize result blocks with highly efficient codecs [src/Formats/FormatFactory.h:20-30](), [src/Interpreters/executeQuery.cpp:59-60]().

Sources: [src/Parsers/ParserSelectQuery.cpp:1-182](), [src/Interpreters/executeQuery.cpp:59-91](), [src/Planner/Planner.cpp:1-153](), [src/Processors/QueryPlan/Optimizations/filterPushDown.cpp:1-171](), [src/Processors/QueryPlan/Optimizations/optimizeReadInOrder.cpp:1-178](), [src/Formats/FormatFactory.h:20-30]()

## Query Plan Construction

The `QueryPlan` encapsulates the entire query logic as a tree of nodes, each representing an operation step such as reading, filtering, aggregating, or joining.

### Plan Building Components

```mermaid
graph TB
    subgraph "Plan Entities"
        QP["QueryPlan<br/>src/Processors/QueryPlan/QueryPlan.cpp"]
        QPN["QueryPlan::Node"]
        IQPS["IQueryPlanStep"]
    end
    
    subgraph "Step Implementations"
        READ["ReadFromMergeTree<br/>src/Processors/QueryPlan/ReadFromMergeTree.h"]
        FILT["FilterStep<br/>src/Processors/QueryPlan/FilterStep.h"]
        EXPR["ExpressionStep<br/>src/Processors/QueryPlan/ExpressionStep.h"]
        AGGS["AggregatingStep<br/>src/Processors/QueryPlan/AggregatingStep.h"]
        JOINS["JoinStep<br/>src/Processors/QueryPlan/JoinStep.h"]
    end
    
    QP -->|"root"| QPN
    QPN -->|"step"| IQPS
    QPN -->|"children"| QPN
    
    IQPS --> READ
    IQPS --> FILT
    IQPS --> EXPR
    IQPS --> AGGS
    IQPS --> JOINS
```

- `QueryPlan` manages the execution order as a tree of nodes (`QueryPlan::Node`) [src/Processors/QueryPlan/QueryPlan.cpp:29-39]().
- Each node contains an `IQueryPlanStep` implementing concrete query operations.
- Leaf steps generally represent data reading (e.g., `ReadFromMergeTree`), while internal steps perform transforms like filtering or joining.

The plan is incrementally built by adding steps and uniting subplans to model complex queries [src/Processors/QueryPlan/QueryPlan.cpp:183-200]().

For more information, see [Query Analysis and Planning](#4.3).

Sources: [src/Processors/QueryPlan/QueryPlan.cpp:29-39](), [src/Processors/QueryPlan/QueryPlan.cpp:183-200]()

## Query Plan Optimization

The query plan undergoes a multi-pass optimization pipeline:

- **Filter Pushdown:** Moving filters closer to data sources, e.g., applying conditions as early as possible to reduce data volume read [src/Processors/QueryPlan/Optimizations/filterPushDown.cpp:1-171]().  
- **Read in Order Optimization:** Exploiting storage ordering to avoid unnecessary sorting operations, enhancing efficiency when queries have `ORDER BY` [src/Processors/QueryPlan/Optimizations/optimizeReadInOrder.cpp:1-178]().  
- **Expression Merging:** Combining redundant computations to reduce CPU overhead.  
- **Join Optimization:** Reordering joins, pruning columns, and applying runtime filters to minimize join input sizes.  
- **Projection Selection:** Choosing precomputed projections automatically when they satisfy query predicates, reducing processing work.  
- **Parallel Replicas Strategy:** Optimizing parallel execution across replicas to speed up distributed queries without data duplication [src/Interpreters/InterpreterSelectQuery.cpp:57-58](), [src/Planner/Planner.cpp:89-90]().  

These optimizations are orchestrated via `QueryPlanOptimizations` modules and applied to the `QueryPlan` tree nodes.

For comprehensive details, see [Query Plan Optimization](#4.1).

Sources: [src/Processors/QueryPlan/Optimizations/filterPushDown.cpp:1-171](), [src/Processors/QueryPlan/Optimizations/optimizeReadInOrder.cpp:1-178](), [src/Interpreters/InterpreterSelectQuery.cpp:57-58](), [src/Planner/Planner.cpp:89-90]()

## Execution and Distributed Coordination

ClickHouse adopts a pull-based execution model, where processors (`IProcessor` instances) form a dataflow graph and exchange data blocks during query execution.

### Distributed Query Components

```mermaid
graph TD
    subgraph "Natural_Language_To_Code_Entity_Space_Execution"
        NL_COORD["Distributed Coordination"] --> CODE_DIST["src/Storages/StorageDistributed.cpp"]
        CODE_DIST --> CODE_PROXY["src/Interpreters/ClusterProxy/executeQuery.cpp"]
        CODE_PROXY --> NL_PROTO["Native Protocol Transmission"]
        NL_PROTO --> CODE_TCP["src/Server/TCPHandler.cpp"]
        CODE_TCP --> CODE_PIPELINE["src/QueryPipeline/QueryPipelineBuilder.cpp"]
        CODE_PIPELINE --> CODE_EXEC_ENGINE["src/Processors/Executors/PipelineExecutor.cpp"]
    end
    
    subgraph "Worker Details"
        PIPE["QueryPipeline"]
        AGGR["Aggregator<br/>src/Interpreters/Aggregator.h"]
    end
    
    CODE_EXEC_ENGINE --> PIPE
    PIPE --> AGGR
```

- The `StorageDistributed` engine orchestrates queries over cluster nodes.  
- `ClusterProxy` decomposes queries and delegates subqueries to remote nodes [src/Interpreters/ClusterProxy/executeQuery.cpp]().  
- Workers communicate with the coordinator via native TCP protocol handlers (`TCPHandler`) [src/Server/TCPHandler.cpp]().  
- Execution pipelines on workers process data streams and perform aggregations or joins [src/Interpreters/Aggregator.h]().  

This architecture supports efficient sharding, replication, and fault tolerance in distributed query execution.

Resource control leverages `ProcessList` to monitor running queries and enforce limits on memory, CPU, and concurrency [src/Interpreters/ProcessList.h](). Aggregations use specialized hash tables supporting two-level aggregation, spilling, and memory-efficient merging for scalable group-by operations.

For execution internals, see [Aggregation and Join Execution](#4.4).

Sources: [src/Interpreters/ClusterProxy/executeQuery.cpp](), [src/QueryPipeline/QueryPipelineBuilder.cpp:10-50](), [src/Processors/Executors/PipelineExecutor.cpp:30-50](), [src/Interpreters/Aggregator.h]()

## Data Formats and Serialization

ClickHouse supports numerous input and output formats, all managed through a unified factory pattern.

- **FormatFactory:** Central registry that maps format names (e.g., `Parquet`, `JSONEachRow`, `Pretty`) to corresponding implementations of `IInputFormat` and `IOutputFormat` [src/Formats/FormatFactory.h:20-30]().
- **Interfaces:** `IInputFormat` and `IOutputFormat` define the methods for reading and writing data streams, supporting text, columnar, and binary serialization [src/Processors/Formats/IOutputFormat.h]().  
- **Schema Inference:** Utilities support inferring data types from input files.  
- **Format Implementations:** Include Parquet, ORC, Arrow, Avro, Pretty formatting, and many others.  
- **Serialization:** The `ISerialization` interface controls conversion between internal column types and external formats.

This modular format architecture allows ClickHouse to integrate with heterogeneous data sources and sinks efficiently.

For details, see [Data Formats and Serialization](#4.2).

Sources: [src/Formats/FormatFactory.h:20-30](), [src/Processors/Formats/IOutputFormat.h]()

## Database and DDL Management

DDL queries (e.g., `CREATE`, `ALTER`, `DROP`) transform metastore state and storage layouts. ClickHouse provides interpreter classes dedicated to these operations.

- **Interpreter Classes:** `InterpreterCreateQuery`, `InterpreterAlterQuery`, `InterpreterDropQuery` translate query ASTs to metadata mutations and physical storage changes [src/Interpreters/InterpreterCreateQuery.cpp:65-76]().  
- **Database Engines:** Various database types exist such as `DatabaseOrdinary`, `DatabaseAtomic`, `DatabaseReplicated`, each implementing specific transactional and replication semantics [src/Interpreters/InterpreterCreateQuery.cpp:90-96]().  
- **Distributed DDL:** Coordination via `DDLWorker` ensures consistent schema changes in replicated and distributed deployments by leveraging Keeper or ZooKeeper [src/Interpreters/DDLWorker.h]().  

These components ensure transactional DDL execution and consistent cluster-wide metadata management.

For further details, see [Database and DDL Management](#4.5).

Sources: [src/Interpreters/InterpreterCreateQuery.cpp:65-96](), [src/Interpreters/DDLWorker.h]()

---

This page provides a high-level overview of the query processing architecture and flow in ClickHouse. To dive deeper into specific subsystems, please refer to the linked child pages for in-depth technical and implementation details.

---

Sources:  
- [src/Interpreters/executeQuery.cpp:20-112]()  
- [src/Processors/QueryPlan/QueryPlan.cpp:29-39, 183-206]()  
- [src/Processors/Executors/PipelineExecutor.cpp:30-50]()  
- [src/Parsers/ParserSelectQuery.cpp:1-182]()  
- [src/Planner/Planner.cpp:1-153]()  
- [src/Processors/QueryPlan/Optimizations/optimizeReadInOrder.cpp:1-178]()  
- [src/Processors/QueryPlan/Optimizations/filterPushDown.cpp:1-171]()  
- [src/Interpreters/InterpreterCreateQuery.cpp:65-96]()  
- [src/Formats/FormatFactory.h:20-30]()

---

