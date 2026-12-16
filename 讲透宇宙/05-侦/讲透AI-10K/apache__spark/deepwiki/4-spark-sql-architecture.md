<!-- source: DeepWiki mcp.deepwiki.com · repo apache/spark · page 4 Spark SQL Architecture · fetched 2026-11-19 -->

# Spark SQL Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/utils/src/main/resources/error/error-classes.json](common/utils/src/main/resources/error/error-classes.json)
- [common/utils/src/main/resources/error/error-conditions.json](common/utils/src/main/resources/error/error-conditions.json)
- [docs/sql-data-sources-jdbc.md](docs/sql-data-sources-jdbc.md)
- [docs/sql-error-conditions.md](docs/sql-error-conditions.md)
- [docs/sql-migration-guide.md](docs/sql-migration-guide.md)
- [docs/sql-ref-ansi-compliance.md](docs/sql-ref-ansi-compliance.md)
- [sql/api/src/main/antlr4/org/apache/spark/sql/catalyst/parser/SqlBaseLexer.g4](sql/api/src/main/antlr4/org/apache/spark/sql/catalyst/parser/SqlBaseLexer.g4)
- [sql/api/src/main/antlr4/org/apache/spark/sql/catalyst/parser/SqlBaseParser.g4](sql/api/src/main/antlr4/org/apache/spark/sql/catalyst/parser/SqlBaseParser.g4)
- [sql/api/src/main/scala/org/apache/spark/sql/errors/QueryParsingErrors.scala](sql/api/src/main/scala/org/apache/spark/sql/errors/QueryParsingErrors.scala)
- [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/analysis/Analyzer.scala](sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/analysis/Analyzer.scala)
- [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/analysis/CheckAnalysis.scala](sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/analysis/CheckAnalysis.scala)
- [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/analysis/ResolveAsOfJoin.scala](sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/analysis/ResolveAsOfJoin.scala)
- [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/analysis/ResolveUpdateEventTimeWatermarkColumn.scala](sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/analysis/ResolveUpdateEventTimeWatermarkColumn.scala)
- [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/catalog/GlobalTempViewManager.scala](sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/catalog/GlobalTempViewManager.scala)
- [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/expressions/aggregate/PandasAggregate.scala](sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/expressions/aggregate/PandasAggregate.scala)
- [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/expressions/aggregate/Product.scala](sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/expressions/aggregate/Product.scala)
- [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/expressions/windowExpressions.scala](sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/expressions/windowExpressions.scala)
- [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/optimizer/Optimizer.scala](sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/optimizer/Optimizer.scala)
- [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/optimizer/PullUpProjectAliasThroughWindow.scala](sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/optimizer/PullUpProjectAliasThroughWindow.scala)
- [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/optimizer/RewriteAsOfJoin.scala](sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/optimizer/RewriteAsOfJoin.scala)
- [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/parser/AstBuilder.scala](sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/parser/AstBuilder.scala)
- [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/plans/AliasAwareOutputExpression.scala](sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/plans/AliasAwareOutputExpression.scala)
- [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/plans/logical/EventTimeWatermark.scala](sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/plans/logical/EventTimeWatermark.scala)
- [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/plans/logical/basicLogicalOperators.scala](sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/plans/logical/basicLogicalOperators.scala)
- [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/plans/logical/v2Commands.scala](sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/plans/logical/v2Commands.scala)
- [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/rules/RuleIdCollection.scala](sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/rules/RuleIdCollection.scala)
- [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/trees/TreePatterns.scala](sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/trees/TreePatterns.scala)
- [sql/catalyst/src/main/scala/org/apache/spark/sql/errors/QueryCompilationErrors.scala](sql/catalyst/src/main/scala/org/apache/spark/sql/errors/QueryCompilationErrors.scala)
- [sql/catalyst/src/main/scala/org/apache/spark/sql/errors/QueryExecutionErrors.scala](sql/catalyst/src/main/scala/org/apache/spark/sql/errors/QueryExecutionErrors.scala)
- [sql/catalyst/src/main/scala/org/apache/spark/sql/internal/SQLConf.scala](sql/catalyst/src/main/scala/org/apache/spark/sql/internal/SQLConf.scala)
- [sql/catalyst/src/test/scala/org/apache/spark/sql/catalyst/analysis/AnalysisErrorSuite.scala](sql/catalyst/src/test/scala/org/apache/spark/sql/catalyst/analysis/AnalysisErrorSuite.scala)
- [sql/catalyst/src/test/scala/org/apache/spark/sql/catalyst/optimizer/FilterPushdownSuite.scala](sql/catalyst/src/test/scala/org/apache/spark/sql/catalyst/optimizer/FilterPushdownSuite.scala)
- [sql/catalyst/src/test/scala/org/apache/spark/sql/catalyst/optimizer/PullUpProjectAliasThroughWindowSuite.scala](sql/catalyst/src/test/scala/org/apache/spark/sql/catalyst/optimizer/PullUpProjectAliasThroughWindowSuite.scala)
- [sql/catalyst/src/test/scala/org/apache/spark/sql/catalyst/optimizer/RemoveRedundantAliasAndProjectSuite.scala](sql/catalyst/src/test/scala/org/apache/spark/sql/catalyst/optimizer/RemoveRedundantAliasAndProjectSuite.scala)
- [sql/catalyst/src/test/scala/org/apache/spark/sql/catalyst/parser/DDLParserSuite.scala](sql/catalyst/src/test/scala/org/apache/spark/sql/catalyst/parser/DDLParserSuite.scala)
- [sql/catalyst/src/test/scala/org/apache/spark/sql/catalyst/parser/PlanParserSuite.scala](sql/catalyst/src/test/scala/org/apache/spark/sql/catalyst/parser/PlanParserSuite.scala)
- [sql/connect/client/jdbc/src/test/scala/org/apache/spark/sql/connect/client/jdbc/SparkConnectDatabaseMetaDataSuite.scala](sql/connect/client/jdbc/src/test/scala/org/apache/spark/sql/connect/client/jdbc/SparkConnectDatabaseMetaDataSuite.scala)
- [sql/core/src/main/java/org/apache/spark/sql/execution/BufferedRowIterator.java](sql/core/src/main/java/org/apache/spark/sql/execution/BufferedRowIterator.java)
- [sql/core/src/main/scala/org/apache/spark/sql/catalyst/analysis/ResolveSessionCatalog.scala](sql/core/src/main/scala/org/apache/spark/sql/catalyst/analysis/ResolveSessionCatalog.scala)
- [sql/core/src/main/scala/org/apache/spark/sql/execution/AliasAwareOutputExpression.scala](sql/core/src/main/scala/org/apache/spark/sql/execution/AliasAwareOutputExpression.scala)
- [sql/core/src/main/scala/org/apache/spark/sql/execution/SparkSqlParser.scala](sql/core/src/main/scala/org/apache/spark/sql/execution/SparkSqlParser.scala)
- [sql/core/src/main/scala/org/apache/spark/sql/execution/WholeStageCodegenEvaluatorFactory.scala](sql/core/src/main/scala/org/apache/spark/sql/execution/WholeStageCodegenEvaluatorFactory.scala)
- [sql/core/src/main/scala/org/apache/spark/sql/execution/basicPhysicalOperators.scala](sql/core/src/main/scala/org/apache/spark/sql/execution/basicPhysicalOperators.scala)
- [sql/core/src/main/scala/org/apache/spark/sql/execution/datasources/v2/DataSourceV2Strategy.scala](sql/core/src/main/scala/org/apache/spark/sql/execution/datasources/v2/DataSourceV2Strategy.scala)
- [sql/core/src/main/scala/org/apache/spark/sql/execution/joins/BroadcastHashJoinExec.scala](sql/core/src/main/scala/org/apache/spark/sql/execution/joins/BroadcastHashJoinExec.scala)
- [sql/core/src/test/resources/sql-tests/analyzer-results/type-coercion-edge-cases.sql.out](sql/core/src/test/resources/sql-tests/analyzer-results/type-coercion-edge-cases.sql.out)
- [sql/core/src/test/resources/sql-tests/results/keywords-enforced.sql.out](sql/core/src/test/resources/sql-tests/results/keywords-enforced.sql.out)
- [sql/core/src/test/resources/sql-tests/results/keywords.sql.out](sql/core/src/test/resources/sql-tests/results/keywords.sql.out)
- [sql/core/src/test/resources/sql-tests/results/nonansi/keywords.sql.out](sql/core/src/test/resources/sql-tests/results/nonansi/keywords.sql.out)
- [sql/core/src/test/resources/sql-tests/results/type-coercion-edge-cases.sql.out](sql/core/src/test/resources/sql-tests/results/type-coercion-edge-cases.sql.out)
- [sql/core/src/test/scala/org/apache/spark/sql/AsOfJoinSQLSuite.scala](sql/core/src/test/scala/org/apache/spark/sql/AsOfJoinSQLSuite.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/DataFrameSetOperationsSuite.scala](sql/core/src/test/scala/org/apache/spark/sql/DataFrameSetOperationsSuite.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/connector/DataSourceV2SQLSuite.scala](sql/core/src/test/scala/org/apache/spark/sql/connector/DataSourceV2SQLSuite.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/errors/QueryCompilationErrorsSuite.scala](sql/core/src/test/scala/org/apache/spark/sql/errors/QueryCompilationErrorsSuite.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/errors/QueryExecutionErrorsSuite.scala](sql/core/src/test/scala/org/apache/spark/sql/errors/QueryExecutionErrorsSuite.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/errors/QueryParsingErrorsSuite.scala](sql/core/src/test/scala/org/apache/spark/sql/errors/QueryParsingErrorsSuite.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/execution/GlobalTempViewSuite.scala](sql/core/src/test/scala/org/apache/spark/sql/execution/GlobalTempViewSuite.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/execution/ProjectedOrderingAndPartitioningSuite.scala](sql/core/src/test/scala/org/apache/spark/sql/execution/ProjectedOrderingAndPartitioningSuite.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/execution/UnionCodegenSuite.scala](sql/core/src/test/scala/org/apache/spark/sql/execution/UnionCodegenSuite.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/execution/WholeStageCodegenSuite.scala](sql/core/src/test/scala/org/apache/spark/sql/execution/WholeStageCodegenSuite.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/execution/command/PlanResolutionSuite.scala](sql/core/src/test/scala/org/apache/spark/sql/execution/command/PlanResolutionSuite.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/execution/joins/BroadcastJoinSuite.scala](sql/core/src/test/scala/org/apache/spark/sql/execution/joins/BroadcastJoinSuite.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/execution/streaming/WatermarkTrackerSuite.scala](sql/core/src/test/scala/org/apache/spark/sql/execution/streaming/WatermarkTrackerSuite.scala)
- [sql/hive-thriftserver/src/test/scala/org/apache/spark/sql/hive/thriftserver/ThriftServerWithSparkContextSuite.scala](sql/hive-thriftserver/src/test/scala/org/apache/spark/sql/hive/thriftserver/ThriftServerWithSparkContextSuite.scala)

</details>



## Purpose and Scope

This document provides an overview of the Spark SQL engine architecture, covering the major phases of query processing from SQL parsing through execution. It introduces the Catalyst optimizer framework, the analysis and optimization pipeline, configuration management, and error handling mechanisms.

For detailed information on specific subsystems:
- SQL parsing and AST building: see [SQL Parsing and AST Construction](#4.1)
- Analyzer resolution process: see [Analyzer and Logical Plan Resolution](#4.2)
- Error handling and SQLSTATE: see [Error Handling and SQLSTATE System](#4.3)
- SQL functions and expressions: see [SQL Functions and Expression System](#4.4)
- Type system and collations: see [Type System and String Collations](#4.5)
- Data sources and catalog: see [Data Sources and Catalog](#4.6)
- Physical execution and planning: see [Physical Execution and Query Planning](#4.7)
- Hive integration: see [Hive Integration and Thrift Server](#4.8)
- Advanced features: see [Advanced SQL Features](#4.9)

## Architecture Overview

Spark SQL processes queries through a series of distinct phases, each transforming the query representation from one form to another. The pipeline follows a classic compiler architecture with parsing, analysis, optimization, and execution phases.

### Query Processing Pipeline

The high-level flow from a raw SQL string to an executable RDD-based plan involves the following components:

```mermaid
graph TD
    SQLText["SQL Text"]
    Parser["SparkSqlParser<br/>(ANTLR-based)"]
    UnresolvedPlan["Unresolved Logical Plan"]
    Analyzer["Analyzer<br/>(Rule-based Resolution)"]
    ResolvedPlan["Resolved Logical Plan"]
    Optimizer["Optimizer<br/>(Rule-based Transformations)"]
    OptimizedPlan["Optimized Logical Plan"]
    Planner["SparkPlanner<br/>(Strategy-based)"]
    PhysicalPlan["Physical Plan"]
    Executor["Execution Engine"]
    
    SQLText --> Parser
    Parser --> UnresolvedPlan
    UnresolvedPlan --> Analyzer
    Analyzer --> ResolvedPlan
    ResolvedPlan --> Optimizer
    Optimizer --> OptimizedPlan
    OptimizedPlan --> Planner
    Planner --> PhysicalPlan
    PhysicalPlan --> Executor
    
    SessionCatalog["SessionCatalog"]
    SQLConf["SQLConf"]
    FunctionRegistry["FunctionRegistry"]
    
    Analyzer -.-> SessionCatalog
    Analyzer -.-> SQLConf
    Analyzer -.-> FunctionRegistry
    Optimizer -.-> SQLConf
    Planner -.-> SQLConf
```

Sources: [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/optimizer/Optimizer.scala:51-180](), [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/analysis/Analyzer.scala:80-91]()

## Core Components

### Catalyst Optimizer Framework

Catalyst is the query optimization framework at the heart of Spark SQL. It provides a general framework for representing queries as trees and transforming them through rules. The framework consists of:

- **Tree Representation**: All query plans and expressions are represented as trees using the `TreeNode` abstraction.
- **Rule-Based Transformation**: Both analysis and optimization use `Rule[LogicalPlan]` to transform plans via the `RuleExecutor` [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/optimizer/Optimizer.scala:51-52]().
- **Fixed-Point Execution**: Rules are applied in batches, often until the plan stabilizes (reaches a fixed point) or a maximum iteration limit is reached [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/optimizer/Optimizer.scala:73-76]().

```mermaid
graph TD
    TreeNode["TreeNode[BaseType]"]
    LogicalPlan["LogicalPlan"]
    Expression["Expression"]
    RuleExecutor["RuleExecutor[LogicalPlan]"]
    Rule["Rule[LogicalPlan]"]
    Batch["Batch"]
    
    TreeNode --> LogicalPlan
    TreeNode --> Expression
    RuleExecutor --> Batch
    Batch --> Rule
    
    Analyzer["Analyzer"]
    Optimizer["Optimizer"]
    
    RuleExecutor -.-> Analyzer
    RuleExecutor -.-> Optimizer
```

Sources: [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/optimizer/Optimizer.scala:51-91](), [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/analysis/Analyzer.scala:31-47]()

### SQL Parser

The parser converts SQL text into an unresolved logical plan using an ANTLR4-based grammar defined in `SqlBaseParser.g4` [sql/api/src/main/antlr4/org/apache/spark/sql/catalyst/parser/SqlBaseParser.g4:17-17](). The `AstBuilder` class walks the parse tree and constructs Catalyst logical plan nodes [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/parser/AstBuilder.scala:68-69](). Unresolved plans contain placeholders like `UnresolvedRelation` or `UnresolvedAttribute` that have not yet been validated against the catalog.

For details, see [SQL Parsing and AST Construction](#4.1).

### Analyzer

The `Analyzer` is responsible for resolving all unresolved references in a logical plan [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/analysis/Analyzer.scala:80-89](). It transforms an unresolved plan into a resolved plan by looking up table references in the `SessionCatalog` and matching column references to their sources. It also performs type checking via `CheckAnalysis` [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/analysis/CheckAnalysis.scala:42-42]().

For details, see [Analyzer and Logical Plan Resolution](#4.2).

### Optimizer

The `Optimizer` transforms resolved logical plans into more efficient equivalent plans using rule-based transformations. It organizes rules into batches such as "Operator Optimization" [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/optimizer/Optimizer.scala:165-166]().

Key optimization rules include:
- **Predicate Pushdown**: `PushDownPredicates` [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/optimizer/Optimizer.scala:108-108]().
- **Column Pruning**: `ColumnPruning` [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/optimizer/Optimizer.scala:114-114]().
- **Constant Folding**: `ConstantFolding` [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/optimizer/Optimizer.scala:138-138]().
- **Join Reordering**: `ReorderJoin` [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/optimizer/Optimizer.scala:106-106]().

Sources: [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/optimizer/Optimizer.scala:100-162]()

### Physical Planner

The physical planner converts optimized logical plans into executable physical plans. It uses strategy-based pattern matching to select physical implementations (e.g., choosing between `BroadcastHashJoinExec` or `SortMergeJoinExec`). This phase also handles Adaptive Query Execution (AQE), which can re-optimize the plan during runtime based on actual data statistics.

For details, see [Physical Execution and Query Planning](#4.7).

## Configuration Management

Spark SQL behavior is heavily influenced by `SQLConf`, which manages runtime configurations [sql/catalyst/src/main/scala/org/apache/spark/sql/internal/SQLConf.scala:65-65]().

| Feature | Configuration Key | Default |
| :--- | :--- | :--- |
| Optimizer Iterations | `spark.sql.optimizer.maxIterations` | 100 [sql/catalyst/src/main/scala/org/apache/spark/sql/internal/SQLConf.scala:73-76]() |
| ANSI Compliance | `spark.sql.ansi.enabled` | Variable [docs/sql-ref-ansi-compliance.md]() |
| ASOF Join | `spark.sql.join.asofJoin.enabled` | `false` [docs/sql-migration-guide.md:27-27]() |

Sources: [sql/catalyst/src/main/scala/org/apache/spark/sql/internal/SQLConf.scala:65-160](), [docs/sql-migration-guide.md:25-43]()

## Error Handling

Spark SQL uses a structured error system where error messages and `SQLSTATE` codes are defined in `error-conditions.json` [common/utils/src/main/resources/error/error-conditions.json:1-1]().

- **QueryCompilationErrors**: Grouped error messages for exceptions thrown during query analysis and command execution [sql/catalyst/src/main/scala/org/apache/spark/sql/errors/QueryCompilationErrors.scala:53-53]().
- **QueryExecutionErrors**: Grouped error messages for exceptions thrown during runtime execution [sql/catalyst/src/main/scala/org/apache/spark/sql/errors/QueryExecutionErrors.scala:65-65]().

For details, see [Error Handling and SQLSTATE System](#4.3).

## Key Abstractions

### LogicalPlan and Expressions

- **LogicalPlan**: The base class for query operators (e.g., `Project`, `Filter`, `Join`). V2 commands for DDL/DML are implemented as specific logical plans [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/plans/logical/v2Commands.scala:100-104]().
- **Expression**: The base class for scalar computations within plans (e.g., arithmetic, functions).

### Data Sources V2

The `DataSourceV2` API provides a modernized interface for integrating external storage systems, supporting features like schema evolution and partition pushdown [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/plans/logical/v2Commands.scala:63-63]().

For details, see [Data Sources and Catalog](#4.6).

Sources: [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/plans/logical/v2Commands.scala:63-147](), [sql/core/src/test/scala/org/apache/spark/sql/connector/DataSourceV2SQLSuite.scala:64-96]()

---

