<!-- source: DeepWiki mcp.deepwiki.com · repo apache/druid · page 1 Apache Druid Overview · fetched 2026-11-19 -->

# Apache Druid Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/analyze_dependencies_script.sh](.github/scripts/analyze_dependencies_script.sh)
- [.github/scripts/license_checks_script.sh](.github/scripts/license_checks_script.sh)
- [.github/scripts/openrewrite.sh](.github/scripts/openrewrite.sh)
- [.github/scripts/packaging-check.sh](.github/scripts/packaging-check.sh)
- [.github/scripts/static-checks-maven.sh](.github/scripts/static-checks-maven.sh)
- [.github/scripts/strict-compilation.sh](.github/scripts/strict-compilation.sh)
- [.github/scripts/test_balancing_calc](.github/scripts/test_balancing_calc)
- [.github/scripts/web-checks.sh](.github/scripts/web-checks.sh)
- [LICENSE](LICENSE)
- [NOTICE](NOTICE)
- [README.md](README.md)
- [dev/intellij-setup.md](dev/intellij-setup.md)
- [distribution/src/assembly/source-assembly.xml](distribution/src/assembly/source-assembly.xml)
- [docs/api-reference/tasks-api.md](docs/api-reference/tasks-api.md)
- [docs/assets/services-overview.png](docs/assets/services-overview.png)
- [docs/design/architecture.md](docs/design/architecture.md)
- [docs/design/broker.md](docs/design/broker.md)
- [docs/design/coordinator.md](docs/design/coordinator.md)
- [docs/design/historical.md](docs/design/historical.md)
- [docs/design/indexer.md](docs/design/indexer.md)
- [docs/design/middlemanager.md](docs/design/middlemanager.md)
- [docs/design/overlord.md](docs/design/overlord.md)
- [docs/design/peons.md](docs/design/peons.md)
- [docs/design/router.md](docs/design/router.md)
- [docs/development/build.md](docs/development/build.md)
- [docs/querying/caching.md](docs/querying/caching.md)
- [docs/querying/using-caching.md](docs/querying/using-caching.md)
- [extensions-core/s3-extensions/src/main/java/com/fasterxml/jackson/databind/PropertyNamingStrategies.java](extensions-core/s3-extensions/src/main/java/com/fasterxml/jackson/databind/PropertyNamingStrategies.java)
- [indexing-service/pom.xml](indexing-service/pom.xml)
- [licenses/src/CC-BY-SA.txt](licenses/src/CC-BY-SA.txt)
- [licenses/src/porter-stemmer.BSD3](licenses/src/porter-stemmer.BSD3)
- [pom.xml](pom.xml)
- [processing/pom.xml](processing/pom.xml)
- [publications/whitepaper/Makefile](publications/whitepaper/Makefile)
- [publications/whitepaper/druid.bib](publications/whitepaper/druid.bib)
- [publications/whitepaper/druid.pdf](publications/whitepaper/druid.pdf)
- [publications/whitepaper/druid.tex](publications/whitepaper/druid.tex)
- [publications/whitepaper/modii658-yang.bib](publications/whitepaper/modii658-yang.bib)
- [publications/whitepaper/modii658-yang.pdf](publications/whitepaper/modii658-yang.pdf)
- [publications/whitepaper/modii658-yang.tex](publications/whitepaper/modii658-yang.tex)
- [publications/whitepaper/modii658-yang.zip](publications/whitepaper/modii658-yang.zip)
- [publications/whitepaper/sig-alternate-2013.cls](publications/whitepaper/sig-alternate-2013.cls)
- [server/pom.xml](server/pom.xml)
- [server/src/main/java/org/apache/druid/server/coordinator/balancer/CachingCostBalancerStrategy.java](server/src/main/java/org/apache/druid/server/coordinator/balancer/CachingCostBalancerStrategy.java)
- [server/src/main/java/org/apache/druid/server/coordinator/balancer/DiskNormalizedCostBalancerStrategy.java](server/src/main/java/org/apache/druid/server/coordinator/balancer/DiskNormalizedCostBalancerStrategy.java)
- [server/src/main/java/org/apache/druid/server/coordinator/balancer/DiskNormalizedCostBalancerStrategyConfig.java](server/src/main/java/org/apache/druid/server/coordinator/balancer/DiskNormalizedCostBalancerStrategyConfig.java)
- [server/src/main/java/org/apache/druid/server/coordinator/balancer/DiskNormalizedCostBalancerStrategyFactory.java](server/src/main/java/org/apache/druid/server/coordinator/balancer/DiskNormalizedCostBalancerStrategyFactory.java)
- [server/src/test/java/org/apache/druid/server/coordinator/balancer/DiskNormalizedCostBalancerStrategyTest.java](server/src/test/java/org/apache/druid/server/coordinator/balancer/DiskNormalizedCostBalancerStrategyTest.java)
- [services/pom.xml](services/pom.xml)
- [website/README.md](website/README.md)
- [website/docusaurus.config.js](website/docusaurus.config.js)
- [website/package-lock.json](website/package-lock.json)
- [website/package.json](website/package.json)
- [website/script/notify-spellcheck-issues](website/script/notify-spellcheck-issues)
- [website/static/css/custom.css](website/static/css/custom.css)

</details>



## Purpose and Scope

This document provides a high-level introduction to Apache Druid, its architecture, and core capabilities. It covers what Druid is, its distributed service-oriented design, and how the major components work together to enable real-time analytics at scale. For detailed information about specific subsystems, see:
- Core architecture details: [Core Architecture](#1.1)
- Project structure and build system: [Project Structure](#1.2)

## What is Apache Druid

Apache Druid is a high-performance, distributed, column-oriented analytics database designed for fast queries and high-concurrency workloads [README.md:51-53](). Druid excels at sub-second queries on event streams and time-series data, making it suitable for user-facing analytics applications, operational dashboards, and exploratory analysis of large datasets [publications/whitepaper/druid.tex:65-72]().

Druid is designed for workflows where fast queries and fast data ingestion matter [README.md:53-54](). It powers applications requiring low-latency aggregations and filters over streaming and batch data [README.md:66-67]().

**Sources:** [README.md:51-57](), [publications/whitepaper/druid.tex:65-72]()

## Core Capabilities

| Capability | Description |
|------------|-------------|
| **Real-time Ingestion** | Stream data from Kafka, Kinesis, or other sources with sub-second data visibility [README.md:66-67]() |
| **SQL & Native Queries** | Full SQL support via Apache Calcite, plus native JSON query API for programmatic access [README.md:77-78]() |
| **Columnar Storage** | Data stored in compressed, column-oriented segments optimized for analytical queries [publications/whitepaper/druid.tex:67-68]() |
| **Horizontal Scalability** | Scale compute and storage independently by adding more servers to each tier [publications/whitepaper/druid.tex:67-68]() |
| **High Availability** | No single point of failure; automatic failover for all service types [publications/whitepaper/druid.tex:77-78]() |
| **Web Console** | Built-in UI for loading data, managing segments, and issuing queries [README.md:60-61]() |

**Sources:** [README.md:53-82](), [publications/whitepaper/druid.tex:67-72](), [publications/whitepaper/druid.pdf:35-37]()

## Architecture Overview

Druid follows a service-oriented architecture where different process types handle query routing, coordination, ingestion, and data serving independently [publications/whitepaper/druid.tex:134-136](). This design enables horizontal scalability and operational flexibility.

Title: Druid Service Architecture with Code Entry Points
```mermaid
graph TB
    subgraph "External_Systems"
        Client["Client Applications"]
        DeepStorage["Deep Storage<br/>(S3/HDFS/etc)"]
        MetadataDB["Metadata DB<br/>(MySQL/PostgreSQL)"]
        ZK["ZooKeeper<br/>org.apache.zookeeper.ZooKeeper"]
        StreamSource["Streaming Sources<br/>(Kafka/Kinesis)"]
    end

    subgraph "Druid_Services"
        Router["Router<br/>org.apache.druid.cli.Main"]
        Broker["Broker<br/>org.apache.druid.cli.CliBroker"]
        Coordinator["Coordinator<br/>org.apache.druid.cli.CliCoordinator"]
        Overlord["Overlord<br/>org.apache.druid.cli.CliOverlord"]
        Historical["Historical<br/>org.apache.druid.cli.CliHistorical"]
        MiddleManager["MiddleManager<br/>org.apache.druid.cli.CliMiddleManager"]
    end

    Client --> Router
    Router --> Broker
    Broker --> Historical
    Broker --> MiddleManager
    
    Coordinator --> Historical
    Coordinator --> MetadataDB
    
    Overlord --> MiddleManager
    Overlord --> MetadataDB
    
    Historical --> DeepStorage
    MiddleManager --> DeepStorage
    
    StreamSource --> MiddleManager
    
    Router -.-> ZK
    Broker -.-> ZK
    Coordinator -.-> ZK
    Overlord -.-> ZK
    Historical -.-> ZK
    MiddleManager -.-> ZK
```

The architecture consists of several primary service types, each implemented as a separate process started via `org.apache.druid.cli.Main` with different command-line arguments [dev/intellij-setup.md:95-96]().

**Sources:** [publications/whitepaper/druid.tex:134-136](), [dev/intellij-setup.md:95-147](), [server/pom.xml:58-60]()

## Service Types

### Router
The Router provides a unified API gateway in front of Brokers, Overlords, and Coordinators. It routes requests to the appropriate service and also hosts the web console [README.md:60-61]().

**Main Class:** `org.apache.druid.cli.Main` [dev/intellij-setup.md:95]()

### Broker
Brokers receive queries from external clients and forward those queries to Data servers [publications/whitepaper/druid.pdf:63-65](). When Brokers receive results from subqueries, they merge them and return them to the caller. Druid SQL planning also occurs on the Broker using Apache Calcite [NOTICE:10-12]().

**Main Class:** `org.apache.druid.cli.CliBroker` [dev/intellij-setup.md:144]()

### Historical
Historical services handle storage and querying on historical data [publications/whitepaper/druid.pdf:42-44](). They download segments from deep storage and respond to queries about these segments.

**Main Class:** `org.apache.druid.cli.CliHistorical` [dev/intellij-setup.md:95]() (referenced via `Main` with historical argument)

### Coordinator
The Coordinator manages data availability on the cluster [publications/whitepaper/druid.pdf:84-86](). It is responsible for assigning segments to specific servers and ensuring they are balanced across Historicals.

**Main Class:** `org.apache.druid.cli.CliCoordinator` [dev/intellij-setup.md:76]()

### Overlord
The Overlord controls the assignment of data ingestion workloads [dev/intellij-setup.md:76](). It is responsible for assigning ingestion tasks to Middle Managers and coordinating segment publishing.

**Main Class:** `org.apache.druid.cli.CliOverlord` [dev/intellij-setup.md:76]()

### MiddleManager / Indexer
Middle Managers handle ingestion of new data [dev/intellij-setup.md:77](). They spawn **Peons**, which are separate JVM processes responsible for executing a single task [dev/intellij-setup.md:77-78]().

**Sources:** [publications/whitepaper/druid.pdf:42-86](), [dev/intellij-setup.md:72-147](), [NOTICE:10-12]()

## Data Model

### Segments
Druid stores data in immutable units called segments. Each segment contains a time column, dimensions for filtering/grouping, and metrics for aggregation [publications/whitepaper/druid.tex:67-72](). Segments use columnar storage and bitmap indexes for high performance [publications/whitepaper/druid.tex:70-71]().

### Deep Storage
Deep storage (e.g., S3, HDFS) is the authoritative repository for data segments [dev/intellij-setup.md:68](). Historical nodes download segments from here to serve queries.

### Metadata Storage
A relational database (like MySQL, PostgreSQL, or Derby) stores metadata about segments, tasks, and cluster configurations [dev/intellij-setup.md:52-55]().

**Sources:** [publications/whitepaper/druid.tex:65-72](), [dev/intellij-setup.md:52-55](), [dev/intellij-setup.md:68]()

## Query Processing

Druid supports two query languages: Druid SQL and native queries [README.md:77-78]().

Title: SQL to Native Query Path
```mermaid
graph LR
    SQL["SQL Query"] --> Broker["Broker<br/>org.apache.druid.cli.CliBroker"]
    Broker --> Calcite["Apache Calcite<br/>org.apache.calcite.tools.Planner"]
    Calcite --> Native["Native Query JSON"]
    Native --> Execution["Historical/Peon Execution"]
```

Druid translates SQL queries into its native query language before execution. This process is heavily reliant on Apache Calcite [NOTICE:10-12]().

**Sources:** [README.md:77-78](), [NOTICE:10-12](), [dev/intellij-setup.md:144]()

## Ingestion System

Druid supports both streaming and batch ingestion [README.md:66-67]().

### Streaming Ingestion
Druid can ingest data from streaming sources like Kafka and Kinesis [README.md:64-66](). Streaming data is immediately queryable upon arrival.

### Batch Ingestion
Batch ingestion can be performed using native tasks or Hadoop-based ingestion [indexing-service/pom.xml:152-154]().

**Sources:** [README.md:62-78](), [indexing-service/pom.xml:152-162]()

## Coordination and Service Discovery

Druid uses ZooKeeper for service discovery, leader election, and coordination [dev/intellij-setup.md:57-58](). Services announce their presence in ZK, and the Broker uses this information to route queries.

**Sources:** [dev/intellij-setup.md:57-58](), [server/pom.xml:58-60]()

## Project Structure

The Druid codebase is a Maven-based project [pom.xml:21-33](). It includes core modules for processing, server logic, and indexing, along with an extensive extension system [processing/pom.xml:25-27]().

For details, see [Project Structure](#1.2).

**Sources:** [pom.xml:21-33](), [processing/pom.xml:25-27](), [server/pom.xml:24-26]()

---

