<!-- source: DeepWiki mcp.deepwiki.com · repo apache/spark · page 3 Configuration and Deployment · fetched 2026-11-19 -->

# Configuration and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/docker-image-tool.sh](bin/docker-image-tool.sh)
- [common/utils-java/src/main/java/org/apache/spark/internal/LogKeys.java](common/utils-java/src/main/java/org/apache/spark/internal/LogKeys.java)
- [common/utils/src/main/resources/error/error-classes.json](common/utils/src/main/resources/error/error-classes.json)
- [common/utils/src/main/resources/error/error-conditions.json](common/utils/src/main/resources/error/error-conditions.json)
- [core/src/main/scala/org/apache/spark/deploy/SparkSubmit.scala](core/src/main/scala/org/apache/spark/deploy/SparkSubmit.scala)
- [core/src/main/scala/org/apache/spark/deploy/SparkSubmitArguments.scala](core/src/main/scala/org/apache/spark/deploy/SparkSubmitArguments.scala)
- [core/src/main/scala/org/apache/spark/internal/config/package.scala](core/src/main/scala/org/apache/spark/internal/config/package.scala)
- [core/src/main/scala/org/apache/spark/util/CommandLineUtils.scala](core/src/main/scala/org/apache/spark/util/CommandLineUtils.scala)
- [core/src/test/scala/org/apache/spark/deploy/SparkSubmitSuite.scala](core/src/test/scala/org/apache/spark/deploy/SparkSubmitSuite.scala)
- [docs/building-spark.md](docs/building-spark.md)
- [docs/configuration.md](docs/configuration.md)
- [docs/core-migration-guide.md](docs/core-migration-guide.md)
- [docs/running-on-kubernetes.md](docs/running-on-kubernetes.md)
- [docs/sql-data-sources-jdbc.md](docs/sql-data-sources-jdbc.md)
- [docs/sql-error-conditions.md](docs/sql-error-conditions.md)
- [docs/sql-migration-guide.md](docs/sql-migration-guide.md)
- [docs/sql-ref-ansi-compliance.md](docs/sql-ref-ansi-compliance.md)
- [launcher/src/main/java/org/apache/spark/launcher/SparkSubmitOptionParser.java](launcher/src/main/java/org/apache/spark/launcher/SparkSubmitOptionParser.java)
- [resource-managers/kubernetes/core/src/main/scala/org/apache/spark/deploy/k8s/Config.scala](resource-managers/kubernetes/core/src/main/scala/org/apache/spark/deploy/k8s/Config.scala)
- [resource-managers/kubernetes/core/src/main/scala/org/apache/spark/deploy/k8s/Constants.scala](resource-managers/kubernetes/core/src/main/scala/org/apache/spark/deploy/k8s/Constants.scala)
- [resource-managers/kubernetes/core/src/main/scala/org/apache/spark/deploy/k8s/features/BasicDriverFeatureStep.scala](resource-managers/kubernetes/core/src/main/scala/org/apache/spark/deploy/k8s/features/BasicDriverFeatureStep.scala)
- [resource-managers/kubernetes/core/src/main/scala/org/apache/spark/deploy/k8s/features/BasicExecutorFeatureStep.scala](resource-managers/kubernetes/core/src/main/scala/org/apache/spark/deploy/k8s/features/BasicExecutorFeatureStep.scala)
- [resource-managers/kubernetes/core/src/main/scala/org/apache/spark/scheduler/cluster/k8s/AbstractPodsAllocator.scala](resource-managers/kubernetes/core/src/main/scala/org/apache/spark/scheduler/cluster/k8s/AbstractPodsAllocator.scala)
- [resource-managers/kubernetes/core/src/main/scala/org/apache/spark/scheduler/cluster/k8s/ExecutorPVCResizePlugin.scala](resource-managers/kubernetes/core/src/main/scala/org/apache/spark/scheduler/cluster/k8s/ExecutorPVCResizePlugin.scala)
- [resource-managers/kubernetes/core/src/main/scala/org/apache/spark/scheduler/cluster/k8s/KubernetesClusterManager.scala](resource-managers/kubernetes/core/src/main/scala/org/apache/spark/scheduler/cluster/k8s/KubernetesClusterManager.scala)
- [resource-managers/kubernetes/core/src/main/scala/org/apache/spark/scheduler/cluster/k8s/KubernetesClusterSchedulerBackend.scala](resource-managers/kubernetes/core/src/main/scala/org/apache/spark/scheduler/cluster/k8s/KubernetesClusterSchedulerBackend.scala)
- [resource-managers/kubernetes/core/src/test/scala/org/apache/spark/deploy/k8s/Fabric8Aliases.scala](resource-managers/kubernetes/core/src/test/scala/org/apache/spark/deploy/k8s/Fabric8Aliases.scala)
- [resource-managers/kubernetes/core/src/test/scala/org/apache/spark/deploy/k8s/features/BasicDriverFeatureStepSuite.scala](resource-managers/kubernetes/core/src/test/scala/org/apache/spark/deploy/k8s/features/BasicDriverFeatureStepSuite.scala)
- [resource-managers/kubernetes/core/src/test/scala/org/apache/spark/deploy/k8s/features/BasicExecutorFeatureStepSuite.scala](resource-managers/kubernetes/core/src/test/scala/org/apache/spark/deploy/k8s/features/BasicExecutorFeatureStepSuite.scala)
- [resource-managers/kubernetes/core/src/test/scala/org/apache/spark/scheduler/cluster/k8s/ExecutorPVCResizePluginSuite.scala](resource-managers/kubernetes/core/src/test/scala/org/apache/spark/scheduler/cluster/k8s/ExecutorPVCResizePluginSuite.scala)
- [resource-managers/kubernetes/core/src/test/scala/org/apache/spark/scheduler/cluster/k8s/KubernetesClusterManagerSuite.scala](resource-managers/kubernetes/core/src/test/scala/org/apache/spark/scheduler/cluster/k8s/KubernetesClusterManagerSuite.scala)
- [resource-managers/kubernetes/core/src/test/scala/org/apache/spark/scheduler/cluster/k8s/KubernetesClusterSchedulerBackendSuite.scala](resource-managers/kubernetes/core/src/test/scala/org/apache/spark/scheduler/cluster/k8s/KubernetesClusterSchedulerBackendSuite.scala)
- [resource-managers/kubernetes/docker/src/main/dockerfiles/spark/Dockerfile](resource-managers/kubernetes/docker/src/main/dockerfiles/spark/Dockerfile)
- [resource-managers/kubernetes/docker/src/main/dockerfiles/spark/bindings/R/Dockerfile](resource-managers/kubernetes/docker/src/main/dockerfiles/spark/bindings/R/Dockerfile)
- [resource-managers/kubernetes/docker/src/main/dockerfiles/spark/bindings/python/Dockerfile](resource-managers/kubernetes/docker/src/main/dockerfiles/spark/bindings/python/Dockerfile)
- [resource-managers/kubernetes/integration-tests/README.md](resource-managers/kubernetes/integration-tests/README.md)
- [sql/api/src/main/antlr4/org/apache/spark/sql/catalyst/parser/SqlBaseLexer.g4](sql/api/src/main/antlr4/org/apache/spark/sql/catalyst/parser/SqlBaseLexer.g4)
- [sql/api/src/main/antlr4/org/apache/spark/sql/catalyst/parser/SqlBaseParser.g4](sql/api/src/main/antlr4/org/apache/spark/sql/catalyst/parser/SqlBaseParser.g4)
- [sql/api/src/main/scala/org/apache/spark/sql/errors/QueryParsingErrors.scala](sql/api/src/main/scala/org/apache/spark/sql/errors/QueryParsingErrors.scala)
- [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/analysis/Analyzer.scala](sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/analysis/Analyzer.scala)
- [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/analysis/CheckAnalysis.scala](sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/analysis/CheckAnalysis.scala)
- [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/analysis/ResolveAsOfJoin.scala](sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/analysis/ResolveAsOfJoin.scala)
- [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/catalog/GlobalTempViewManager.scala](sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/catalog/GlobalTempViewManager.scala)
- [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/expressions/aggregate/PandasAggregate.scala](sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/expressions/aggregate/PandasAggregate.scala)
- [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/expressions/aggregate/Product.scala](sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/expressions/aggregate/Product.scala)
- [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/expressions/windowExpressions.scala](sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/expressions/windowExpressions.scala)
- [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/optimizer/RewriteAsOfJoin.scala](sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/optimizer/RewriteAsOfJoin.scala)
- [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/parser/AstBuilder.scala](sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/parser/AstBuilder.scala)
- [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/plans/logical/basicLogicalOperators.scala](sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/plans/logical/basicLogicalOperators.scala)
- [sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/plans/logical/v2Commands.scala](sql/catalyst/src/main/scala/org/apache/spark/sql/catalyst/plans/logical/v2Commands.scala)
- [sql/catalyst/src/main/scala/org/apache/spark/sql/errors/QueryCompilationErrors.scala](sql/catalyst/src/main/scala/org/apache/spark/sql/errors/QueryCompilationErrors.scala)
- [sql/catalyst/src/main/scala/org/apache/spark/sql/errors/QueryExecutionErrors.scala](sql/catalyst/src/main/scala/org/apache/spark/sql/errors/QueryExecutionErrors.scala)
- [sql/catalyst/src/main/scala/org/apache/spark/sql/internal/SQLConf.scala](sql/catalyst/src/main/scala/org/apache/spark/sql/internal/SQLConf.scala)
- [sql/catalyst/src/test/scala/org/apache/spark/sql/catalyst/analysis/AnalysisErrorSuite.scala](sql/catalyst/src/test/scala/org/apache/spark/sql/catalyst/analysis/AnalysisErrorSuite.scala)
- [sql/catalyst/src/test/scala/org/apache/spark/sql/catalyst/parser/DDLParserSuite.scala](sql/catalyst/src/test/scala/org/apache/spark/sql/catalyst/parser/DDLParserSuite.scala)
- [sql/catalyst/src/test/scala/org/apache/spark/sql/catalyst/parser/PlanParserSuite.scala](sql/catalyst/src/test/scala/org/apache/spark/sql/catalyst/parser/PlanParserSuite.scala)
- [sql/connect/client/jdbc/src/test/scala/org/apache/spark/sql/connect/client/jdbc/SparkConnectDatabaseMetaDataSuite.scala](sql/connect/client/jdbc/src/test/scala/org/apache/spark/sql/connect/client/jdbc/SparkConnectDatabaseMetaDataSuite.scala)
- [sql/core/src/main/scala/org/apache/spark/sql/catalyst/analysis/ResolveSessionCatalog.scala](sql/core/src/main/scala/org/apache/spark/sql/catalyst/analysis/ResolveSessionCatalog.scala)
- [sql/core/src/main/scala/org/apache/spark/sql/execution/SparkSqlParser.scala](sql/core/src/main/scala/org/apache/spark/sql/execution/SparkSqlParser.scala)
- [sql/core/src/main/scala/org/apache/spark/sql/execution/datasources/v2/DataSourceV2Strategy.scala](sql/core/src/main/scala/org/apache/spark/sql/execution/datasources/v2/DataSourceV2Strategy.scala)
- [sql/core/src/test/resources/sql-tests/analyzer-results/type-coercion-edge-cases.sql.out](sql/core/src/test/resources/sql-tests/analyzer-results/type-coercion-edge-cases.sql.out)
- [sql/core/src/test/resources/sql-tests/results/keywords-enforced.sql.out](sql/core/src/test/resources/sql-tests/results/keywords-enforced.sql.out)
- [sql/core/src/test/resources/sql-tests/results/keywords.sql.out](sql/core/src/test/resources/sql-tests/results/keywords.sql.out)
- [sql/core/src/test/resources/sql-tests/results/nonansi/keywords.sql.out](sql/core/src/test/resources/sql-tests/results/nonansi/keywords.sql.out)
- [sql/core/src/test/resources/sql-tests/results/type-coercion-edge-cases.sql.out](sql/core/src/test/resources/sql-tests/results/type-coercion-edge-cases.sql.out)
- [sql/core/src/test/scala/org/apache/spark/sql/AsOfJoinSQLSuite.scala](sql/core/src/test/scala/org/apache/spark/sql/AsOfJoinSQLSuite.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/connector/DataSourceV2SQLSuite.scala](sql/core/src/test/scala/org/apache/spark/sql/connector/DataSourceV2SQLSuite.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/errors/QueryCompilationErrorsSuite.scala](sql/core/src/test/scala/org/apache/spark/sql/errors/QueryCompilationErrorsSuite.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/errors/QueryExecutionErrorsSuite.scala](sql/core/src/test/scala/org/apache/spark/sql/errors/QueryExecutionErrorsSuite.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/errors/QueryParsingErrorsSuite.scala](sql/core/src/test/scala/org/apache/spark/sql/errors/QueryParsingErrorsSuite.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/execution/GlobalTempViewSuite.scala](sql/core/src/test/scala/org/apache/spark/sql/execution/GlobalTempViewSuite.scala)
- [sql/core/src/test/scala/org/apache/spark/sql/execution/command/PlanResolutionSuite.scala](sql/core/src/test/scala/org/apache/spark/sql/execution/command/PlanResolutionSuite.scala)
- [sql/hive-thriftserver/src/test/scala/org/apache/spark/sql/hive/thriftserver/ThriftServerWithSparkContextSuite.scala](sql/hive-thriftserver/src/test/scala/org/apache/spark/sql/hive/thriftserver/ThriftServerWithSparkContextSuite.scala)

</details>



## Purpose and Scope

This page provides an overview of Spark's configuration system and deployment mechanisms. Spark applications require configuration to specify resource requirements, execution parameters, and cluster connectivity. The deployment system translates these configurations into running processes across different cluster managers (YARN, Kubernetes, Standalone).

**Key Components Covered:**

- **Configuration System**: How Spark manages application properties through `SparkConf` and `SQLConf`, including precedence rules and the `ConfigBuilder` pattern.
- **Deployment Gateway**: How `SparkSubmit` launches applications on different cluster managers.
- **Resource Allocation**: How cluster managers like Kubernetes or YARN allocate executors based on configuration and resource profiles.

**Detailed Documentation:**

- Configuration details (SparkConf, SQLConf, precedence): See [Configuration System (SparkConf and SQLConf)](#3.1)
- Cluster deployment and resource management: See [Resource Management and Cluster Deployment](#3.2)
- Monitoring and Web UI: See [Monitoring, History Server, and Web UI](#3.3)

---

## Configuration Architecture Overview

The configuration system bridges user-provided parameters to internal engine settings. Spark utilizes a hierarchical configuration model where general settings are handled by `SparkConf`, while SQL-specific execution parameters are managed via `SQLConf`.

### Natural Language to Code Entity Mapping: Configuration Flow

The following diagram maps the conceptual configuration flow to the specific classes and methods responsible for processing them.

```mermaid
graph TD
    subgraph "Entry Point Space"
        UserApp["User Application Code"]
        CLI["spark-submit CLI"]
    end

    subgraph "Processing Space (Code Entities)"
        SparkSubmitArgs["org.apache.spark.deploy.SparkSubmitArguments"]
        SparkConf["org.apache.spark.SparkConf"]
        SQLConf["org.apache.spark.sql.internal.SQLConf"]
        ConfigBuilder["org.apache.spark.internal.config.ConfigBuilder"]
    end

    subgraph "External Sources"
        PropsFile["spark-defaults.conf"]
        EnvVars["Environment Variables"]
    end

    UserApp --> |"new SparkConf()"| SparkConf
    CLI --> |"parse()"| SparkSubmitArgs
    SparkSubmitArgs --> |"mergeDefaultSparkProperties()"| PropsFile
    SparkSubmitArgs --> |"loadEnvironmentArguments()"| EnvVars
    SparkSubmitArgs --> |"toSparkConf()"| SparkConf
    
    SparkConf --> |"SQL-specific settings"| SQLConf
    ConfigBuilder --> |"defines entries for"| SparkConf
    ConfigBuilder --> |"defines entries for"| SQLConf
```

**Sources:** [core/src/main/scala/org/apache/spark/SparkConf.scala:18-50](), [sql/catalyst/src/main/scala/org/apache/spark/sql/internal/SQLConf.scala:65-139](), [core/src/main/scala/org/apache/spark/deploy/SparkSubmitArguments.scala:35-90]()

---

## SparkConf and SQLConf

`SparkConf` is the primary container for Spark Core settings, while `SQLConf` manages the runtime configuration for the Catalyst optimizer and SQL execution engine.

### Configuration Entry Definitions
Configurations are defined using `ConfigBuilder` in `org.apache.spark.internal.config` for Core and `SQLConf` for SQL.

| Component | Class/Location | Role |
|-----------|----------------|------|
| **SparkConf** | `org.apache.spark.SparkConf` | Global application settings (memory, cores, networking). |
| **SQLConf** | `org.apache.spark.sql.internal.SQLConf` | Query-specific settings (AQE, join strategies, ANSI mode). |
| **StaticSQLConf** | `org.apache.spark.sql.internal.StaticSQLConf` | Settings that cannot be changed after the SparkSession is started. |

**Sources:** [core/src/main/scala/org/apache/spark/SparkConf.scala:58-60](), [sql/catalyst/src/main/scala/org/apache/spark/sql/internal/SQLConf.scala:65-139](), [sql/catalyst/src/main/scala/org/apache/spark/sql/internal/SQLConf.scala:155-160]()

---

## Cluster Deployment Mechanisms

Spark supports multiple cluster managers, each with its own allocation logic. The `SparkSubmit` class serves as the main entry point for launching applications.

### Kubernetes Deployment Flow
On Kubernetes, Spark uses a native scheduler backend. The `KubernetesClusterSchedulerBackend` coordinates with the `ExecutorPodsAllocator` to manage pod lifecycles.

```mermaid
graph TD
    subgraph "Driver Process (Code Entities)"
        Backend["KubernetesClusterSchedulerBackend"]
        Allocator["ExecutorPodsAllocator"]
        SnapStore["ExecutorPodsSnapshotsStore"]
    end

    subgraph "Kubernetes Infrastructure"
        APIServer["K8s API Server"]
        Pods["Executor Pods"]
    end

    Backend --> |"requestTotalExecutors()"| Allocator
    Allocator --> |"onNewSnapshots()"| SnapStore
    Allocator --> |"createPods()"| APIServer
    APIServer --> |"Watch Events"| SnapStore
    APIServer --> |"Spawns"| Pods
```

**Sources:** [resource-managers/kubernetes/core/src/main/scala/org/apache/spark/scheduler/cluster/k8s/KubernetesClusterSchedulerBackend.scala:45-100](), [resource-managers/kubernetes/core/src/main/scala/org/apache/spark/scheduler/cluster/k8s/ExecutorPodsAllocator.scala:41-149](), [docs/running-on-kubernetes.md:68-82]()

### Deployment Modes
Spark applications can be deployed in two modes, affecting where the Driver process resides:

1.  **Client Mode**: The driver runs in the process that launched `spark-submit`.
2.  **Cluster Mode**: The driver is launched as a sub-process or container within the cluster manager (e.g., a YARN ApplicationMaster or a K8s Pod).

**Sources:** [core/src/main/scala/org/apache/spark/deploy/SparkSubmit.scala:45-90](), [docs/running-on-kubernetes.md:68-75]()

---

## Resource Management and Profiles

Spark allows fine-grained resource requests (CPUs, Memory, GPUs) via `ResourceProfile`. This allows different stages of a job to request different hardware resources.

### Common Resource Configurations

| Property | Default | Source |
|----------|---------|--------|
| `spark.executor.memory` | `1g` | [core/src/main/scala/org/apache/spark/internal/config/package.scala:404-410]() |
| `spark.executor.cores` | `1` | [core/src/main/scala/org/apache/spark/internal/config/package.scala:435-440]() |
| `spark.driver.memory` | `1g` | [core/src/main/scala/org/apache/spark/internal/config/package.scala:120-125]() |
| `spark.dynamicAllocation.enabled` | `false` | [core/src/main/scala/org/apache/spark/internal/config/package.scala:600-605]() |

**Sources:** [core/src/main/scala/org/apache/spark/internal/config/package.scala:40-600](), [resource-managers/kubernetes/core/src/main/scala/org/apache/spark/deploy/k8s/Config.scala:30-50]()

---

## Error Handling in Configuration

Spark uses a structured error system for configuration and parsing errors. The `QueryCompilationErrors` and `QueryExecutionErrors` objects provide methods to throw specific `SparkThrowable` exceptions based on `error-conditions.json`.

**Example Configuration Errors:**
- `ARITHMETIC_OVERFLOW`: Triggered when ANSI mode is enabled and an operation overflows.
- `CAST_OVERFLOW`: Triggered during invalid type casting in SQL.

**Sources:** [common/utils/src/main/resources/error/error-conditions.json:129-134](), [sql/catalyst/src/main/scala/org/apache/spark/sql/errors/QueryExecutionErrors.scala:79-89]()

---

## Summary of Configuration Precedence

Spark merges configurations in the following order (highest priority first):
1.  **Programmatic**: Properties set directly on `SparkConf` in the application code.
2.  **CLI Flags**: Arguments passed to `spark-submit` (e.g., `--conf`, `--executor-memory`).
3.  **Properties File**: Properties loaded via `--properties-file`.
4.  **Defaults**: Values found in `spark-defaults.conf`.
5.  **Environment Variables**: OS-level variables like `SPARK_EXECUTOR_MEMORY`.

**Sources:** [core/src/main/scala/org/apache/spark/SparkConf.scala:60-100](), [docs/running-on-kubernetes.md:110-120]()

---

