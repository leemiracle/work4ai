# Page: Apache Druid Overview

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

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.idea/README.md](.idea/README.md)
- [.idea/inspectionProfiles/Druid.xml](.idea/inspectionProfiles/Druid.xml)
- [.idea/inspectionProfiles/profiles_settings.xml](.idea/inspectionProfiles/profiles_settings.xml)
- [.idea/xml-schemas/assembly-2.0.0.xsd](.idea/xml-schemas/assembly-2.0.0.xsd)
- [.idea/xml-schemas/svg11.dtd](.idea/xml-schemas/svg11.dtd)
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
- [docs/development/extensions-core/simple-client-sslcontext.md](docs/development/extensions-core/simple-client-sslcontext.md)
- [docs/operations/tls-support.md](docs/operations/tls-support.md)
- [docs/querying/caching.md](docs/querying/caching.md)
- [docs/querying/using-caching.md](docs/querying/using-caching.md)
- [extensions-core/druid-basic-security/src/main/java/org/apache/druid/security/basic/CommonCacheNotifier.java](extensions-core/druid-basic-security/src/main/java/org/apache/druid/security/basic/CommonCacheNotifier.java)
- [extensions-core/druid-kerberos/src/main/java/org/apache/druid/security/kerberos/KerberosHttpClient.java](extensions-core/druid-kerberos/src/main/java/org/apache/druid/security/kerberos/KerberosHttpClient.java)
- [indexing-service/pom.xml](indexing-service/pom.xml)
- [pom.xml](pom.xml)
- [processing/pom.xml](processing/pom.xml)
- [server/pom.xml](server/pom.xml)
- [server/src/main/java/org/apache/druid/curator/discovery/DiscoveryModule.java](server/src/main/java/org/apache/druid/curator/discovery/DiscoveryModule.java)
- [server/src/main/java/org/apache/druid/guice/DefaultServerHolderModule.java](server/src/main/java/org/apache/druid/guice/DefaultServerHolderModule.java)
- [server/src/main/java/org/apache/druid/segment/realtime/ChatHandlerResource.java](server/src/main/java/org/apache/druid/segment/realtime/ChatHandlerResource.java)
- [server/src/main/java/org/apache/druid/server/ServiceAnnouncementState.java](server/src/main/java/org/apache/druid/server/ServiceAnnouncementState.java)
- [server/src/main/java/org/apache/druid/server/StatusResource.java](server/src/main/java/org/apache/druid/server/StatusResource.java)
- [server/src/main/java/org/apache/druid/server/coordinator/balancer/CachingCostBalancerStrategy.java](server/src/main/java/org/apache/druid/server/coordinator/balancer/CachingCostBalancerStrategy.java)
- [server/src/main/java/org/apache/druid/server/coordinator/balancer/DiskNormalizedCostBalancerStrategy.java](server/src/main/java/org/apache/druid/server/coordinator/balancer/DiskNormalizedCostBalancerStrategy.java)
- [server/src/main/java/org/apache/druid/server/coordinator/balancer/DiskNormalizedCostBalancerStrategyConfig.java](server/src/main/java/org/apache/druid/server/coordinator/balancer/DiskNormalizedCostBalancerStrategyConfig.java)
- [server/src/main/java/org/apache/druid/server/coordinator/balancer/DiskNormalizedCostBalancerStrategyFactory.java](server/src/main/java/org/apache/druid/server/coordinator/balancer/DiskNormalizedCostBalancerStrategyFactory.java)
- [server/src/main/java/org/apache/druid/server/initialization/ServerConfig.java](server/src/main/java/org/apache/druid/server/initialization/ServerConfig.java)
- [server/src/main/java/org/apache/druid/server/initialization/TLSServerConfig.java](server/src/main/java/org/apache/druid/server/initialization/TLSServerConfig.java)
- [server/src/main/java/org/apache/druid/server/initialization/jetty/CliIndexerServerModule.java](server/src/main/java/org/apache/druid/server/initialization/jetty/CliIndexerServerModule.java)
- [server/src/main/java/org/apache/druid/server/initialization/jetty/JettyServerInitUtils.java](server/src/main/java/org/apache/druid/server/initialization/jetty/JettyServerInitUtils.java)
- [server/src/main/java/org/apache/druid/server/initialization/jetty/JettyServerModule.java](server/src/main/java/org/apache/druid/server/initialization/jetty/JettyServerModule.java)
- [server/src/main/java/org/apache/druid/server/initialization/jetty/StandardResponseHeaderFilterHolder.java](server/src/main/java/org/apache/druid/server/initialization/jetty/StandardResponseHeaderFilterHolder.java)
- [server/src/main/java/org/apache/druid/server/metrics/MonitorsConfig.java](server/src/main/java/org/apache/druid/server/metrics/MonitorsConfig.java)
- [server/src/main/java/org/apache/druid/server/security/CustomCheckX509TrustManager.java](server/src/main/java/org/apache/druid/server/security/CustomCheckX509TrustManager.java)
- [server/src/test/java/org/apache/druid/guice/DefaultServerHolderModuleTest.java](server/src/test/java/org/apache/druid/guice/DefaultServerHolderModuleTest.java)
- [server/src/test/java/org/apache/druid/initialization/ServerConfigTest.java](server/src/test/java/org/apache/druid/initialization/ServerConfigTest.java)
- [server/src/test/java/org/apache/druid/server/ServiceAnnouncementStateTest.java](server/src/test/java/org/apache/druid/server/ServiceAnnouncementStateTest.java)
- [server/src/test/java/org/apache/druid/server/StatusResourceTest.java](server/src/test/java/org/apache/druid/server/StatusResourceTest.java)
- [server/src/test/java/org/apache/druid/server/coordinator/balancer/DiskNormalizedCostBalancerStrategyTest.java](server/src/test/java/org/apache/druid/server/coordinator/balancer/DiskNormalizedCostBalancerStrategyTest.java)
- [server/src/test/java/org/apache/druid/server/initialization/JettyCertRenewTest.java](server/src/test/java/org/apache/druid/server/initialization/JettyCertRenewTest.java)
- [server/src/test/java/org/apache/druid/server/initialization/JettyTest.java](server/src/test/java/org/apache/druid/server/initialization/JettyTest.java)
- [server/src/test/java/org/apache/druid/server/initialization/JettyWithResponseFilterEnabledTest.java](server/src/test/java/org/apache/druid/server/initialization/JettyWithResponseFilterEnabledTest.java)
- [server/src/test/java/org/apache/druid/server/initialization/jetty/JettyServerModuleTest.java](server/src/test/java/org/apache/druid/server/initialization/jetty/JettyServerModuleTest.java)
- [server/src/test/resources/server-new.jks](server/src/test/resources/server-new.jks)
- [server/src/test/resources/truststore-new.jks](server/src/test/resources/truststore-new.jks)
- [services/pom.xml](services/pom.xml)
- [services/src/main/java/org/apache/druid/cli/CliBroker.java](services/src/main/java/org/apache/druid/cli/CliBroker.java)
- [services/src/main/java/org/apache/druid/cli/CliHistorical.java](services/src/main/java/org/apache/druid/cli/CliHistorical.java)
- [services/src/main/java/org/apache/druid/cli/CliIndexer.java](services/src/main/java/org/apache/druid/cli/CliIndexer.java)
- [services/src/main/java/org/apache/druid/cli/CliMiddleManager.java](services/src/main/java/org/apache/druid/cli/CliMiddleManager.java)
- [services/src/main/java/org/apache/druid/cli/CliOverlord.java](services/src/main/java/org/apache/druid/cli/CliOverlord.java)
- [services/src/main/java/org/apache/druid/cli/CliPeon.java](services/src/main/java/org/apache/druid/cli/CliPeon.java)
- [services/src/main/java/org/apache/druid/cli/CliRouter.java](services/src/main/java/org/apache/druid/cli/CliRouter.java)
- [services/src/main/java/org/apache/druid/cli/CoordinatorJettyServerInitializer.java](services/src/main/java/org/apache/druid/cli/CoordinatorJettyServerInitializer.java)
- [services/src/main/java/org/apache/druid/cli/MiddleManagerJettyServerInitializer.java](services/src/main/java/org/apache/druid/cli/MiddleManagerJettyServerInitializer.java)
- [services/src/main/java/org/apache/druid/cli/QueryJettyServerInitializer.java](services/src/main/java/org/apache/druid/cli/QueryJettyServerInitializer.java)
- [services/src/main/java/org/apache/druid/cli/RouterJettyServerInitializer.java](services/src/main/java/org/apache/druid/cli/RouterJettyServerInitializer.java)
- [services/src/main/java/org/apache/druid/cli/ServerRunnable.java](services/src/main/java/org/apache/druid/cli/ServerRunnable.java)

</details>



## Purpose and Scope

This document describes Apache Druid's service-oriented architecture, including the roles and responsibilities of each service type, how they communicate, and how they coordinate to provide a distributed analytics database. This architecture is designed to be cloud-friendly, horizontally scalable, and fault-tolerant [docs/design/architecture.md:26-26]().

## Service-Oriented Architecture Overview

Druid operates as a cluster of specialized services. These services are often organized into three server types for deployment: **Master**, **Query**, and **Data** [docs/design/architecture.md:52-52]().

### Service Type Diagram (Code Entities)

This diagram maps the logical service names to their corresponding entry-point classes and CLI commands defined in the `druid-services` module.

```mermaid
graph TB
    subgraph "Query_Server"
        Router["Router<br/>org.apache.druid.cli.CliRouter"]
        Broker["Broker<br/>org.apache.druid.cli.CliBroker"]
    end
    
    subgraph "Data_Server"
        Historical["Historical<br/>org.apache.druid.cli.CliHistorical"]
        MiddleManager["MiddleManager<br/>org.apache.druid.cli.CliMiddleManager"]
        Indexer["Indexer<br/>org.apache.druid.cli.CliIndexer"]
        Peon["Peon<br/>org.apache.druid.cli.CliPeon"]
    end
    
    subgraph "Master_Server"
        Coordinator["Coordinator<br/>org.apache.druid.cli.CliCoordinator"]
        Overlord["Overlord<br/>org.apache.druid.cli.CliOverlord"]
    end
    
    Router --> Broker
    Broker --> Historical
    Broker --> Peon
    Broker --> Indexer
    
    Overlord --> MiddleManager
    Overlord --> Indexer
    MiddleManager --> Peon
```

**Sources:** [docs/design/architecture.md:34-45](), [services/src/main/java/org/apache/druid/cli/CliBroker.java:103-107](), [services/src/main/java/org/apache/druid/cli/CliOverlord.java:74-81](), [services/src/main/java/org/apache/druid/cli/CliHistorical.java:75-79](), [services/src/main/java/org/apache/druid/cli/CliIndexer.java:98-102](), [services/src/main/java/org/apache/druid/cli/CliPeon.java:24-27]()

## Master Services

Master servers manage data ingestion and availability. They divide operations between Coordinator and Overlord services [docs/design/architecture.md:54-58]().

### Coordinator

The Coordinator service manages data availability by watching over Historical services [docs/design/architecture.md:60-62]().
- **Responsibilities:** Assigning segments to Historicals, balancing segment distribution, and ensuring segments are well-balanced across Historicals [docs/design/architecture.md:62-62]().
- **Implementation:** Leverages `MetadataSegmentView` for segment tracking and uses `druid.coordinator.asOverlord.enabled` to optionally run Overlord duties within the same process [docs/design/architecture.md:125-126]().

### Overlord

The Overlord service is the controller of data ingestion into Druid [docs/design/architecture.md:64-66]().
- **Responsibilities:** Accepting ingestion tasks, assigning them to Middle Managers or Indexers, and coordinating segment publishing [docs/design/architecture.md:66-66]().
- **Implementation:** Uses `TaskMaster` to manage task lifecycle [services/src/main/java/org/apache/druid/cli/CliOverlord.java:80-80]() and provides endpoints via `OverlordResource` [services/src/main/java/org/apache/druid/cli/CliOverlord.java:105-105]().

**Sources:** [docs/design/architecture.md:54-66](), [services/src/main/java/org/apache/druid/cli/CliOverlord.java:74-110]()

## Query Services

Query servers provide the endpoints that users and client applications interact with, routing queries to Data servers [docs/design/architecture.md:68-72]().

### Broker

The Broker receives queries from external clients and forwards them to Data servers [docs/design/architecture.md:74-76]().
- **Query Distribution:** Uses `CachingClusteredClient` to distribute subqueries and merge results [services/src/main/java/org/apache/druid/cli/CliBroker.java:142-142]().
- **Implementation:** Maintains a timeline of segments via `BrokerServerView` [services/src/main/java/org/apache/druid/cli/CliBroker.java:143-143](). It exposes the query API through `BrokerQueryResource` [services/src/main/java/org/apache/druid/cli/CliBroker.java:73-73]().

### Router

The Router provides a unified API gateway and hosts the Druid web console [docs/design/architecture.md:78-82]().
- **Routing:** Routes requests to Brokers, Coordinators, and Overlords [docs/design/architecture.md:41-41]().
- **Implementation:** Configured via `CliRouter` and initialized with `RouterJettyServerInitializer`.

**Sources:** [docs/design/architecture.md:68-82](), [services/src/main/java/org/apache/druid/cli/CliBroker.java:141-160](), [services/src/main/java/org/apache/druid/cli/CliRouter.java:19-20]()

## Data Services

Data servers execute ingestion jobs and store queryable data [docs/design/architecture.md:84-88]().

### Historical

Historical services handle storage and querying on immutable data segments [docs/design/architecture.md:90-92]().
- **Data Flow:** Downloads segments from deep storage and responds to queries [docs/design/architecture.md:92-92]().
- **Implementation:** Managed via `CliHistorical`, it uses local storage locations defined in `druid.segmentCache.locations`.

### MiddleManager and Peon

MiddleManagers handle the ingestion of new data [docs/design/architecture.md:94-97]().
- **Execution Model:** The MiddleManager forks a separate JVM process called a **Peon** for each task [docs/design/architecture.md:99-101]().
- **Isolation:** Peons run a single task to provide process-level isolation [docs/design/architecture.md:101-101]().

### Indexer (Experimental)

The Indexer is an alternative to the MiddleManager/Peon system [docs/design/architecture.md:103-106]().
- **Execution Model:** Runs tasks as individual threads within a single JVM process [docs/design/architecture.md:106-106]().
- **Implementation:** Uses `ThreadingTaskRunner` to manage task execution [services/src/main/java/org/apache/druid/cli/CliIndexer.java:156-156]().

**Sources:** [docs/design/architecture.md:84-106](), [services/src/main/java/org/apache/druid/cli/CliIndexer.java:128-165](), [services/src/main/java/org/apache/druid/cli/CliPeon.java:85-87]()

## Communication and Data Flow

Druid services communicate via HTTP and use ZooKeeper for coordination.

### Query Data Flow (Code Entity Space)

This diagram illustrates how a query flows through the internal code components.

```mermaid
graph LR
    Client["Client Request<br/>POST /druid/v2/sql"]
    
    subgraph "Broker_Process"
        SqlResource["SqlResource<br/>(Jersey Endpoint)"]
        ClusteredClient["CachingClusteredClient<br/>(Query Distribution)"]
        TimelineView["BrokerServerView<br/>(Segment Timeline)"]
    end
    
    subgraph "Data_Node"
        QueryResource["QueryResource<br/>(Native Query Endpoint)"]
        SegmentManager["SegmentManager<br/>(Data Access)"]
    end
    
    Client --> SqlResource
    SqlResource --> ClusteredClient
    ClusteredClient --> TimelineView
    ClusteredClient -->|Native Query| QueryResource
    QueryResource --> SegmentManager
```

**Sources:** [services/src/main/java/org/apache/druid/cli/CliBroker.java:142-145](), [services/src/main/java/org/apache/druid/cli/CliHistorical.java:121-129](), [docs/design/architecture.md:74-76]()

### Coordination and Metadata

- **Service Discovery:** Druid uses ZooKeeper (via Apache Curator) for service discovery [server/pom.xml:82-84]().
- **Metadata Storage:** authoritative metadata about segments and tasks is stored in an external RDBMS (e.g., MySQL, PostgreSQL) [services/src/main/java/org/apache/druid/cli/CliOverlord.java:79-79]().
- **HTTP Transport:** Services use Jetty for HTTP endpoints [server/src/main/java/org/apache/druid/server/initialization/jetty/JettyServerModule.java:143-160]().

### Communication Protocols

| Source Service | Target Service | Purpose | Protocol |
| :--- | :--- | :--- | :--- |
| Broker | Historical / Peon | Sub-query execution | HTTP/JSON or Smile [server/src/main/java/org/apache/druid/server/initialization/jetty/JettyServerModule.java:171-175]() |
| Overlord | MiddleManager | Task assignment | HTTP [docs/design/overlord.md]() |
| MiddleManager | Peon | Process Management | Local Process Fork [docs/design/architecture.md:99-101]() |
| Coordinator | Historical | Segment load/drop | ZooKeeper / HTTP [docs/design/coordinator.md]() |

**Sources:** [docs/design/architecture.md:26-30](), [server/src/main/java/org/apache/druid/server/initialization/jetty/JettyServerModule.java:107-139](), [services/src/main/java/org/apache/druid/cli/CliOverlord.java:74-84]()

---

# Page: Project Structure

# Project Structure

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
- [benchmarks/pom.xml](benchmarks/pom.xml)
- [cloud/aws-common/pom.xml](cloud/aws-common/pom.xml)
- [cloud/gcp-common/pom.xml](cloud/gcp-common/pom.xml)
- [dev/intellij-setup.md](dev/intellij-setup.md)
- [distribution/pom.xml](distribution/pom.xml)
- [distribution/src/assembly/source-assembly.xml](distribution/src/assembly/source-assembly.xml)
- [docs/api-reference/tasks-api.md](docs/api-reference/tasks-api.md)
- [docs/development/build.md](docs/development/build.md)
- [extensions-contrib/ambari-metrics-emitter/pom.xml](extensions-contrib/ambari-metrics-emitter/pom.xml)
- [extensions-contrib/cassandra-storage/pom.xml](extensions-contrib/cassandra-storage/pom.xml)
- [extensions-contrib/cloudfiles-extensions/pom.xml](extensions-contrib/cloudfiles-extensions/pom.xml)
- [extensions-contrib/distinctcount/pom.xml](extensions-contrib/distinctcount/pom.xml)
- [extensions-contrib/graphite-emitter/pom.xml](extensions-contrib/graphite-emitter/pom.xml)
- [extensions-contrib/influx-extensions/pom.xml](extensions-contrib/influx-extensions/pom.xml)
- [extensions-contrib/kafka-emitter/pom.xml](extensions-contrib/kafka-emitter/pom.xml)
- [extensions-contrib/moving-average-query/pom.xml](extensions-contrib/moving-average-query/pom.xml)
- [extensions-contrib/statsd-emitter/pom.xml](extensions-contrib/statsd-emitter/pom.xml)
- [extensions-contrib/tdigestsketch/pom.xml](extensions-contrib/tdigestsketch/pom.xml)
- [extensions-contrib/thrift-extensions/pom.xml](extensions-contrib/thrift-extensions/pom.xml)
- [extensions-core/avro-extensions/pom.xml](extensions-core/avro-extensions/pom.xml)
- [extensions-core/datasketches/pom.xml](extensions-core/datasketches/pom.xml)
- [extensions-core/druid-bloom-filter/pom.xml](extensions-core/druid-bloom-filter/pom.xml)
- [extensions-core/druid-kerberos/pom.xml](extensions-core/druid-kerberos/pom.xml)
- [extensions-core/ec2-extensions/pom.xml](extensions-core/ec2-extensions/pom.xml)
- [extensions-core/google-extensions/pom.xml](extensions-core/google-extensions/pom.xml)
- [extensions-core/hdfs-storage/pom.xml](extensions-core/hdfs-storage/pom.xml)
- [extensions-core/histogram/pom.xml](extensions-core/histogram/pom.xml)
- [extensions-core/kafka-extraction-namespace/pom.xml](extensions-core/kafka-extraction-namespace/pom.xml)
- [extensions-core/kafka-indexing-service/pom.xml](extensions-core/kafka-indexing-service/pom.xml)
- [extensions-core/kinesis-indexing-service/pom.xml](extensions-core/kinesis-indexing-service/pom.xml)
- [extensions-core/lookups-cached-global/pom.xml](extensions-core/lookups-cached-global/pom.xml)
- [extensions-core/lookups-cached-single/pom.xml](extensions-core/lookups-cached-single/pom.xml)
- [extensions-core/mysql-metadata-storage/pom.xml](extensions-core/mysql-metadata-storage/pom.xml)
- [extensions-core/postgresql-metadata-storage/pom.xml](extensions-core/postgresql-metadata-storage/pom.xml)
- [extensions-core/protobuf-extensions/pom.xml](extensions-core/protobuf-extensions/pom.xml)
- [extensions-core/s3-extensions/pom.xml](extensions-core/s3-extensions/pom.xml)
- [extensions-core/s3-extensions/src/main/java/com/fasterxml/jackson/databind/PropertyNamingStrategies.java](extensions-core/s3-extensions/src/main/java/com/fasterxml/jackson/databind/PropertyNamingStrategies.java)
- [indexing-service/pom.xml](indexing-service/pom.xml)
- [licenses/src/CC-BY-SA.txt](licenses/src/CC-BY-SA.txt)
- [licenses/src/porter-stemmer.BSD3](licenses/src/porter-stemmer.BSD3)
- [pom.xml](pom.xml)
- [processing/pom.xml](processing/pom.xml)
- [server/pom.xml](server/pom.xml)
- [services/pom.xml](services/pom.xml)
- [sql/pom.xml](sql/pom.xml)
- [website/README.md](website/README.md)
- [website/docusaurus.config.js](website/docusaurus.config.js)
- [website/package-lock.json](website/package-lock.json)
- [website/package.json](website/package.json)
- [website/script/notify-spellcheck-issues](website/script/notify-spellcheck-issues)
- [website/static/css/custom.css](website/static/css/custom.css)

</details>



This document explains the organization of the Apache Druid codebase, including its Maven-based module structure, extension architecture, and build organization.

## Module Organization

Apache Druid is structured as a multi-module Maven project. The codebase is organized into core processing logic, server-side components, indexing services, and a pluggable extension system.

```mermaid
flowchart TB
    subgraph "Apache Druid Project Root"
        subgraph "Core Modules" 
            processing["processing<br/>(Core Segment Logic)"]
            server["server<br/>(Distributed Coordination)"]
            indexing-service["indexing-service<br/>(Task Management)"]
            sql["sql<br/>(Calcite Integration)"]
            services["services<br/>(Main Entry Points)"]
            msq["multi-stage-query<br/>(MSQ Engine)"]
        end
        
        subgraph "Cloud & Common"
            aws["aws-common"]
            gcp["gcp-common"]
        end
        
        subgraph "Extensions Architecture"
            core-ext["extensions-core<br/>(Supported)"]
            contrib-ext["extensions-contrib<br/>(Community)"]
        end
        
        subgraph "UI & Distribution"
            web-console["web-console<br/>(React UI)"]
            distribution["distribution<br/>(Final Packaging)"]
        end

        processing --> server
        server --> indexing-service
        server --> sql
        processing --> sql
        server --> services
        sql --> services
        indexing-service --> services
        msq --> services
    end
```

Sources: [pom.xml:184-268](), [services/pom.xml:33-65]()

## Core Modules

The core functionality is partitioned to separate data format handling from distributed system concerns.

| Module | Description | Implementation Detail |
|--------|-------------|-----------------------|
| `processing` | The foundation of Druid. Understands segments, query execution, and data structures. | Defines `Segment`, `QueryRunner`, and core aggregators. [processing/pom.xml:25-27]() |
| `server` | Implements distributed coordination, HTTP endpoints, and cluster state management. | Handles ZooKeeper coordination via Curator. [server/pom.xml:24-26]() |
| `indexing-service` | Orchestrates ingestion tasks, supervisors (Kafka/Kinesis), and middle managers. | Contains the `Task` and `TaskRunner` logic. [indexing-service/pom.xml:25-27]() |
| `sql` | Integrates Apache Calcite to provide a SQL interface over Druid's native queries. | Translates SQL to native JSON queries. [services/pom.xml:56-59]() |
| `services` | Provides the `Main` classes and lifecycle management for individual Druid processes. | Wraps core modules into runnable services. [services/pom.xml:23-25]() |
| `multi-stage-query` | The engine for SQL-based ingestion and complex, multi-stage transformations. | Implements the MSQ task engine. [services/pom.xml:61-64]() |

Sources: [processing/pom.xml:25-27](), [server/pom.xml:24-26](), [indexing-service/pom.xml:25-27](), [services/pom.xml:33-65]()

### Data Flow and Dependency Hierarchy

The following diagram maps high-level system components to their respective code entities and module boundaries.

```mermaid
flowchart TD
    subgraph "services module"
        Main["DruidDefaultMain.java"]
    end

    subgraph "sql module"
        Planner["DruidPlanner.java"]
        SqlEngine["SqlEngine.java"]
    end

    subgraph "server module"
        Discovery["CuratorServiceAnnouncer.java"]
        Coord["DruidCoordinator.java"]
        Jetty["JettyServerModule.java"]
    end

    subgraph "processing module"
        Storage["Segment.java"]
        Query["QueryRunner.java"]
        Buffer["ByteBuffer"]
    end

    Main --> Planner
    Planner --> SqlEngine
    SqlEngine --> Query
    Query --> Storage
    Storage --> Buffer
    Main --> Jetty
    Jetty --> Discovery
    Discovery --> Coord
```

Sources: [services/pom.xml:33-65](), [server/pom.xml:34-113](), [processing/pom.xml:43-110]()

## Extensions Architecture

Druid utilizes a dynamic extension system to support various deep storage backends, metadata stores, and ingestion sources without bloating the core modules.

- **extensions-core**: Officially maintained and tested extensions. Examples include `druid-kafka-indexing-service` for streaming ingestion and `druid-s3-extensions` for deep storage. [extensions-core/kafka-indexing-service/pom.xml:25-27](), [extensions-core/s3-extensions/pom.xml:25-27]()
- **extensions-contrib**: Community-contributed modules that provide integrations with external systems like StatsD or InfluxDB. [pom.xml:228-262]()

### Extension Loading Mechanism
Extensions are loaded at runtime based on the `druid.extensions.loadList` configuration. The `distribution` module is responsible for bundling these extensions into the final artifact, ensuring all necessary JARs are included in the `extensions/` directory of the binary. [distribution/pom.xml:36-48]()

Sources: [distribution/pom.xml:36-48](), [pom.xml:197-262](), [extensions-core/kafka-indexing-service/pom.xml:25-27]()

## Web Console

The `web-console` is a standalone React application located within the Druid repository. It provides the primary management interface for the cluster, interacting with Druid services via REST APIs.

```mermaid
flowchart LR
    subgraph "Web Console (React/TS)"
        Router["react-router"]
        State["Zustand Store"]
        View["LoadDataView.tsx"]
        Sampler["sampler.ts"]
    end

    subgraph "Druid Cluster"
        Overlord["Overlord API"]
        Coordinator["Coordinator API"]
    end

    View --> Sampler
    Sampler -- "POST /druid/indexer/v1/sampler" --> Overlord
    View --> State
    State -- "GET /druid/coordinator/v1/metadata" --> Coordinator
```

Sources: [distribution/pom.xml:44-47](), [web-console/package.json:54-97]()

## Build Organization

Druid is built using Maven with a focus on strict dependency management and license compliance.

- **Java Version**: The project targets Java 21 as the primary runtime and compilation version. [pom.xml:73-74]()
- **Dependency Management**: Centralized in the root `pom.xml` using `<dependencyManagement>` to avoid version conflicts across the many sub-modules. [pom.xml:72-171]()
- **License Compliance**: The build process includes automated tools to ensure all dependencies comply with Apache Software Foundation policies. The `distribution` module runs scripts to generate the binary license and notice files. [distribution/pom.xml:144-165]()
- **Vulnerability Scanning**: Uses the OWASP Dependency Check plugin during the build to identify and report known security vulnerabilities in third-party libraries. [distribution/pom.xml:108-113]()

Sources: [pom.xml:72-171](), [distribution/pom.xml:117-165](), [pom.xml:73-74]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api-reference/sql-api.md](docs/api-reference/sql-api.md)
- [docs/api-reference/sql-jdbc.md](docs/api-reference/sql-jdbc.md)
- [docs/assets/tutorial-query-deepstorage-retention-rule.png](docs/assets/tutorial-query-deepstorage-retention-rule.png)
- [docs/design/deep-storage.md](docs/design/deep-storage.md)
- [docs/design/zookeeper.md](docs/design/zookeeper.md)
- [docs/development/extensions-core/kubernetes.md](docs/development/extensions-core/kubernetes.md)
- [docs/development/extensions-core/test-stats.md](docs/development/extensions-core/test-stats.md)
- [docs/ingestion/partitioning.md](docs/ingestion/partitioning.md)
- [docs/ingestion/rollup.md](docs/ingestion/rollup.md)
- [docs/multi-stage-query/concepts.md](docs/multi-stage-query/concepts.md)
- [docs/multi-stage-query/examples.md](docs/multi-stage-query/examples.md)
- [docs/multi-stage-query/index.md](docs/multi-stage-query/index.md)
- [docs/multi-stage-query/known-issues.md](docs/multi-stage-query/known-issues.md)
- [docs/multi-stage-query/reference.md](docs/multi-stage-query/reference.md)
- [docs/operations/durable-storage.md](docs/operations/durable-storage.md)
- [docs/querying/projections.md](docs/querying/projections.md)
- [docs/querying/query-from-deep-storage.md](docs/querying/query-from-deep-storage.md)
- [docs/tutorials/tutorial-query-deep-storage.md](docs/tutorials/tutorial-query-deep-storage.md)
- [extensions-core/kubernetes-extensions/src/main/java/org/apache/druid/k8s/discovery/DefaultK8sApiClient.java](extensions-core/kubernetes-extensions/src/main/java/org/apache/druid/k8s/discovery/DefaultK8sApiClient.java)
- [extensions-core/kubernetes-extensions/src/main/java/org/apache/druid/k8s/discovery/K8sDruidNodeAnnouncer.java](extensions-core/kubernetes-extensions/src/main/java/org/apache/druid/k8s/discovery/K8sDruidNodeAnnouncer.java)
- [extensions-core/kubernetes-extensions/src/main/java/org/apache/druid/k8s/discovery/K8sDruidNodeDiscoveryProvider.java](extensions-core/kubernetes-extensions/src/main/java/org/apache/druid/k8s/discovery/K8sDruidNodeDiscoveryProvider.java)
- [extensions-core/kubernetes-extensions/src/main/java/org/apache/druid/k8s/discovery/WatchResult.java](extensions-core/kubernetes-extensions/src/main/java/org/apache/druid/k8s/discovery/WatchResult.java)
- [extensions-core/kubernetes-extensions/src/test/java/org/apache/druid/k8s/discovery/DefaultK8sApiClientTest.java](extensions-core/kubernetes-extensions/src/test/java/org/apache/druid/k8s/discovery/DefaultK8sApiClientTest.java)
- [extensions-core/kubernetes-extensions/src/test/java/org/apache/druid/k8s/discovery/K8sAnnouncerAndDiscoveryIntTest.java](extensions-core/kubernetes-extensions/src/test/java/org/apache/druid/k8s/discovery/K8sAnnouncerAndDiscoveryIntTest.java)
- [extensions-core/kubernetes-extensions/src/test/java/org/apache/druid/k8s/discovery/K8sDiscoveryConfigTest.java](extensions-core/kubernetes-extensions/src/test/java/org/apache/druid/k8s/discovery/K8sDiscoveryConfigTest.java)
- [extensions-core/kubernetes-extensions/src/test/java/org/apache/druid/k8s/discovery/K8sDruidLeaderElectionIntTest.java](extensions-core/kubernetes-extensions/src/test/java/org/apache/druid/k8s/discovery/K8sDruidLeaderElectionIntTest.java)
- [extensions-core/kubernetes-extensions/src/test/java/org/apache/druid/k8s/discovery/K8sDruidLeaderSelectorTest.java](extensions-core/kubernetes-extensions/src/test/java/org/apache/druid/k8s/discovery/K8sDruidLeaderSelectorTest.java)
- [extensions-core/kubernetes-extensions/src/test/java/org/apache/druid/k8s/discovery/K8sDruidNodeAnnouncerTest.java](extensions-core/kubernetes-extensions/src/test/java/org/apache/druid/k8s/discovery/K8sDruidNodeAnnouncerTest.java)
- [extensions-core/kubernetes-extensions/src/test/java/org/apache/druid/k8s/discovery/K8sDruidNodeDiscoveryProviderTest.java](extensions-core/kubernetes-extensions/src/test/java/org/apache/druid/k8s/discovery/K8sDruidNodeDiscoveryProviderTest.java)
- [extensions-core/kubernetes-overlord-extensions/src/main/java/org/apache/druid/k8s/overlord/KubernetesAndWorkerTaskRunner.java](extensions-core/kubernetes-overlord-extensions/src/main/java/org/apache/druid/k8s/overlord/KubernetesAndWorkerTaskRunner.java)
- [extensions-core/kubernetes-overlord-extensions/src/test/java/org/apache/druid/k8s/overlord/KubernetesAndWorkerTaskRunnerFactoryTest.java](extensions-core/kubernetes-overlord-extensions/src/test/java/org/apache/druid/k8s/overlord/KubernetesAndWorkerTaskRunnerFactoryTest.java)
- [extensions-core/kubernetes-overlord-extensions/src/test/java/org/apache/druid/k8s/overlord/KubernetesAndWorkerTaskRunnerTest.java](extensions-core/kubernetes-overlord-extensions/src/test/java/org/apache/druid/k8s/overlord/KubernetesAndWorkerTaskRunnerTest.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/actions/LocalTaskActionClient.java](indexing-service/src/main/java/org/apache/druid/indexing/common/actions/LocalTaskActionClient.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/actions/SegmentAllocateRequest.java](indexing-service/src/main/java/org/apache/druid/indexing/common/actions/SegmentAllocateRequest.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/actions/SegmentAllocateResult.java](indexing-service/src/main/java/org/apache/druid/indexing/common/actions/SegmentAllocateResult.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/actions/SegmentAllocationQueue.java](indexing-service/src/main/java/org/apache/druid/indexing/common/actions/SegmentAllocationQueue.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/actions/TaskAction.java](indexing-service/src/main/java/org/apache/druid/indexing/common/actions/TaskAction.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/actions/TaskActionToolbox.java](indexing-service/src/main/java/org/apache/druid/indexing/common/actions/TaskActionToolbox.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskLockbox.java](indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskLockbox.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/overlord/config/TaskLockConfig.java](indexing-service/src/main/java/org/apache/druid/indexing/overlord/config/TaskLockConfig.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/actions/LocalTaskActionClientTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/actions/LocalTaskActionClientTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/actions/SegmentAllocateActionTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/actions/SegmentAllocateActionTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/actions/SegmentAllocationQueueTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/actions/SegmentAllocationQueueTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/actions/SegmentTransactionalInsertActionTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/actions/SegmentTransactionalInsertActionTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/actions/TaskActionTestKit.java](indexing-service/src/test/java/org/apache/druid/indexing/common/actions/TaskActionTestKit.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/actions/TaskActionToolboxTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/actions/TaskActionToolboxTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/task/concurrent/ConcurrentReplaceAndAppendTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/task/concurrent/ConcurrentReplaceAndAppendTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/seekablestream/TestSeekableStreamDataSourceMetadata.java](indexing-service/src/test/java/org/apache/druid/indexing/seekablestream/TestSeekableStreamDataSourceMetadata.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/test/TestIndexerMetadataStorageCoordinator.java](indexing-service/src/test/java/org/apache/druid/indexing/test/TestIndexerMetadataStorageCoordinator.java)
- [processing/src/main/java/org/apache/druid/guice/StartupInjectorBuilder.java](processing/src/main/java/org/apache/druid/guice/StartupInjectorBuilder.java)
- [processing/src/main/java/org/apache/druid/java/util/common/lifecycle/Lifecycle.java](processing/src/main/java/org/apache/druid/java/util/common/lifecycle/Lifecycle.java)
- [processing/src/test/java/org/apache/druid/error/DruidExceptionMatcher.java](processing/src/test/java/org/apache/druid/error/DruidExceptionMatcher.java)
- [processing/src/test/java/org/apache/druid/guice/StartupInjectorBuilderTest.java](processing/src/test/java/org/apache/druid/guice/StartupInjectorBuilderTest.java)
- [server/src/main/java/org/apache/druid/curator/discovery/CuratorDruidNodeDiscoveryProvider.java](server/src/main/java/org/apache/druid/curator/discovery/CuratorDruidNodeDiscoveryProvider.java)
- [server/src/main/java/org/apache/druid/discovery/BaseNodeRoleWatcher.java](server/src/main/java/org/apache/druid/discovery/BaseNodeRoleWatcher.java)
- [server/src/main/java/org/apache/druid/guice/AnnouncerModule.java](server/src/main/java/org/apache/druid/guice/AnnouncerModule.java)
- [server/src/main/java/org/apache/druid/indexing/overlord/IndexerMetadataStorageCoordinator.java](server/src/main/java/org/apache/druid/indexing/overlord/IndexerMetadataStorageCoordinator.java)
- [server/src/main/java/org/apache/druid/indexing/overlord/ObjectMetadata.java](server/src/main/java/org/apache/druid/indexing/overlord/ObjectMetadata.java)
- [server/src/main/java/org/apache/druid/metadata/IndexerSQLMetadataStorageCoordinator.java](server/src/main/java/org/apache/druid/metadata/IndexerSQLMetadataStorageCoordinator.java)
- [server/src/main/java/org/apache/druid/metadata/SegmentsMetadataManager.java](server/src/main/java/org/apache/druid/metadata/SegmentsMetadataManager.java)
- [server/src/main/java/org/apache/druid/metadata/SqlSegmentsMetadataManager.java](server/src/main/java/org/apache/druid/metadata/SqlSegmentsMetadataManager.java)
- [server/src/main/java/org/apache/druid/metadata/SqlSegmentsMetadataQuery.java](server/src/main/java/org/apache/druid/metadata/SqlSegmentsMetadataQuery.java)
- [server/src/main/java/org/apache/druid/server/coordination/BatchDataSegmentAnnouncer.java](server/src/main/java/org/apache/druid/server/coordination/BatchDataSegmentAnnouncer.java)
- [server/src/main/java/org/apache/druid/server/http/DataSourcesResource.java](server/src/main/java/org/apache/druid/server/http/DataSourcesResource.java)
- [server/src/test/java/org/apache/druid/discovery/BaseNodeRoleWatcherTest.java](server/src/test/java/org/apache/druid/discovery/BaseNodeRoleWatcherTest.java)
- [server/src/test/java/org/apache/druid/metadata/IndexerSQLMetadataStorageCoordinatorTest.java](server/src/test/java/org/apache/druid/metadata/IndexerSQLMetadataStorageCoordinatorTest.java)
- [server/src/test/java/org/apache/druid/metadata/SqlSegmentsMetadataManagerTest.java](server/src/test/java/org/apache/druid/metadata/SqlSegmentsMetadataManagerTest.java)
- [server/src/test/java/org/apache/druid/server/coordination/coordination/BatchDataSegmentAnnouncerTest.java](server/src/test/java/org/apache/druid/server/coordination/coordination/BatchDataSegmentAnnouncerTest.java)
- [server/src/test/java/org/apache/druid/server/coordinator/simulate/TestSegmentsMetadataManager.java](server/src/test/java/org/apache/druid/server/coordinator/simulate/TestSegmentsMetadataManager.java)
- [server/src/test/java/org/apache/druid/server/http/DataSourcesResourceTest.java](server/src/test/java/org/apache/druid/server/http/DataSourcesResourceTest.java)

</details>



This page details the fundamental infrastructure components that enable Druid's distributed operation. These components handle metadata management, service coordination, and cluster-wide synchronization. For information about Druid's service architecture, see [Core Architecture](#1.1). For data ingestion details, see [Data Ingestion](#3).

## Core Infrastructure Overview

Druid's distributed architecture relies on several fundamental infrastructure components that provide metadata management, coordination, and service discovery. The following diagram shows how these core components interact:

**Core Component Interactions**

```mermaid
graph TB
    subgraph "Services"
        ["Coordinator"]
        ["Overlord"]
        ["Broker"]
        ["Historical"]
    end
    
    subgraph "Metadata Management"
        IndexerSQLMetadataStorageCoordinator["IndexerSQLMetadataStorageCoordinator"]
        SqlSegmentsMetadataManager["SqlSegmentsMetadataManager"]
        MetadataDB[("Metadata DB<br/>MySQL/PostgreSQL")]
    end
    
    subgraph "Coordination"
        TaskLockbox["TaskLockbox"]
        GlobalTaskLockbox["GlobalTaskLockbox"]
    end
    
    subgraph "Service Discovery"
        ZooKeeper[("ZooKeeper")]
        DruidNodeDiscovery["DruidNodeDiscovery"]
    end
    
    ["Coordinator"] --> SqlSegmentsMetadataManager
    ["Overlord"] --> IndexerSQLMetadataStorageCoordinator
    ["Overlord"] --> GlobalTaskLockbox
    GlobalTaskLockbox --> TaskLockbox
    
    IndexerSQLMetadataStorageCoordinator --> MetadataDB
    SqlSegmentsMetadataManager --> MetadataDB
    TaskLockbox --> MetadataDB
    
    ["Coordinator"] --> ZooKeeper
    ["Overlord"] --> ZooKeeper
    ["Broker"] --> ZooKeeper
    ["Historical"] --> ZooKeeper
    
    DruidNodeDiscovery --> ZooKeeper
    ["Broker"] --> DruidNodeDiscovery
```

Sources:
- [server/src/main/java/org/apache/druid/metadata/IndexerSQLMetadataStorageCoordinator.java:102-140]()
- [server/src/main/java/org/apache/druid/metadata/SqlSegmentsMetadataManager.java:72-152]()
- [indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskLockbox.java:88-129]()

## Metadata Storage

The metadata storage is a relational database (MySQL, PostgreSQL, or Derby) that stores critical cluster state including segment metadata, task information, and configuration data. 

The `SQLMetadataConnector` provides the base abstraction for interacting with these databases, handling table creation and transactions. Concrete implementations like `DerbyConnector` handle vendor-specific SQL dialects and table initialization [server/src/main/java/org/apache/druid/metadata/IndexerSQLMetadataStorageCoordinator.java:142-152]().

### IndexerSQLMetadataStorageCoordinator

The `IndexerSQLMetadataStorageCoordinator` is the primary class used by the Overlord to manage segment lifecycle and metadata updates during ingestion [server/src/main/java/org/apache/druid/metadata/IndexerSQLMetadataStorageCoordinator.java:102-103](). It implements the `IndexerMetadataStorageCoordinator` interface [server/src/main/java/org/apache/druid/indexing/overlord/IndexerMetadataStorageCoordinator.java:48-49]().

**Segment Publishing Operations**

```mermaid
graph TB
    Task["Ingestion Task"]
    ISMC["IndexerSQLMetadataStorageCoordinator"]
    TxnFactory["SegmentMetadataTransactionFactory"]
    Transaction["SegmentMetadataTransaction"]
    MetadataDB[("Metadata DB")]
    
    Task -->|"commitSegments()"| ISMC
    
    ISMC -->|"inReadOnlyTransaction()"| ISMC
    ISMC -->|"create transaction"| TxnFactory
    TxnFactory -->|"returns"| Transaction
    Transaction -->|"insertSegments()"| MetadataDB
```

**Key Operations:**
- **Segment Retrieval**: Fetching used/unused segments via `retrieveUsedSegmentsForIntervals` or `retrieveUnusedSegmentsForInterval` [server/src/main/java/org/apache/druid/metadata/IndexerSQLMetadataStorageCoordinator.java:174-210]().
- **Segment Commitment**: Persisting new segments to the metadata store via `commitSegments` [server/src/main/java/org/apache/druid/metadata/IndexerSQLMetadataStorageCoordinator.java:323-334]().
- **Pending Segments**: Managing the `druid_pendingSegments` table for active ingestion tasks, including segment allocation [server/src/main/java/org/apache/druid/metadata/IndexerSQLMetadataStorageCoordinator.java:146-151]().

For details on segment lifecycle and SQL-backed coordination, see [Metadata Storage and Coordination](#2.1).

### SqlSegmentsMetadataManager

The `SqlSegmentsMetadataManager` is used primarily by the Coordinator to maintain an up-to-date view of all segments in the cluster [server/src/main/java/org/apache/druid/metadata/SqlSegmentsMetadataManager.java:72-152](). It periodically polls the metadata database to refresh its internal `DataSourcesSnapshot` [server/src/main/java/org/apache/druid/metadata/SqlSegmentsMetadataManager.java:152-155]().

**Polling Architecture**

```mermaid
graph TB
    subgraph "SqlSegmentsMetadataManager"
        PollScheduler["PeriodicDatabasePoll"]
        OnDemandPoll["OnDemandDatabasePoll"]
        Snapshot["DataSourcesSnapshot"]
    end
    
    MetadataDB[("Metadata DB<br/>segments table")]
    Query["SqlSegmentsMetadataQuery"]
    
    PollScheduler --> Query
    OnDemandPoll --> Query
    Query -->|"SELECT * FROM segments"| MetadataDB
    MetadataDB --> Snapshot
```

Sources:
- [server/src/main/java/org/apache/druid/metadata/SqlSegmentsMetadataManager.java:84-110]()
- [server/src/main/java/org/apache/druid/metadata/SqlSegmentsMetadataQuery.java:84-150]()

## Task Locking and Concurrency Control

The `TaskLockbox` manages locks for ingestion tasks to ensure that multiple tasks do not overwrite the same data intervals or segments simultaneously [indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskLockbox.java:74-87]().

### Lockbox Mechanics

The lockbox maintains the state of `TaskLock` objects for each datasource. It supports different `LockGranularity` levels, such as `TIME_CHUNK` or `SEGMENT` [indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskLockbox.java:31-35](). Higher priority tasks can revoke locks of lower priority tasks [indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskLockbox.java:86-87]().

**Lock Acquisition Flow**

```mermaid
sequenceDiagram
    participant Task
    participant TLB as TaskLockbox
    participant Storage as TaskStorage
    participant DB as Metadata DB
    
    Task->>TLB: tryLock(interval, type)
    TLB->>TLB: Check activeTasks set
    TLB->>TLB: Validate priority/conflicts
    TLB->>Storage: Persist Lock
    TLB-->>Task: Lock Acquired
```

Sources:
- [indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskLockbox.java:88-110]()
- [indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskLockbox.java:161-180]()

## Service Discovery and Coordination

Druid uses ZooKeeper as its primary coordination service for discovery, leader election, and segment announcement.

### Service Discovery
Each Druid node announces its presence in ZooKeeper. Other nodes use `DruidNodeDiscovery` to find peers and route queries or management commands.

### Leader Election
Services like the Coordinator and Overlord use ZooKeeper recipes (via Apache Curator) to elect a leader. Only the leader performs active management duties, such as segment balancing or task scheduling.

### Segment Announcement
Historical nodes announce the segments they are currently serving by creating ephemeral znodes in ZooKeeper. Brokers watch these paths to maintain a routing table for queries.

For detailed ZooKeeper path structures and discovery logic, see [Service Discovery and ZooKeeper](#2.2).

## Core Data Structures

| Class | Description | Location |
|-------|-------------|----------|
| `DataSegment` | Represents a single unit of data in Druid, including its interval, version, and storage location. | [server/src/main/java/org/apache/druid/timeline/DataSegment.java]() |
| `SegmentId` | A unique identifier for a segment (DataSource + Interval + Version + Partition). | [server/src/main/java/org/apache/druid/timeline/SegmentId.java]() |
| `DataSourcesSnapshot` | An immutable point-in-time view of all segments in the cluster. | [server/src/main/java/org/apache/druid/client/DataSourcesSnapshot.java]() |
| `TaskLock` | Represents a claim by an ingestion task on a specific interval or segment. | [indexing-service/src/main/java/org/apache/druid/indexing/common/TaskLock.java]() |

Sources:
- [server/src/main/java/org/apache/druid/metadata/SqlSegmentsMetadataManager.java:152-155]()
- [indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskLockbox.java:33-35]()

---

# Page: Metadata Storage and Coordination

# Metadata Storage and Coordination

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [embedded-tests/src/test/java/org/apache/druid/testing/embedded/docker/IngestionDockerTest.java](embedded-tests/src/test/java/org/apache/druid/testing/embedded/docker/IngestionDockerTest.java)
- [embedded-tests/src/test/java/org/apache/druid/testing/embedded/k8s/K3sClusterWithOperatorResource.java](embedded-tests/src/test/java/org/apache/druid/testing/embedded/k8s/K3sClusterWithOperatorResource.java)
- [embedded-tests/src/test/java/org/apache/druid/testing/embedded/k8s/K3sDruidService.java](embedded-tests/src/test/java/org/apache/druid/testing/embedded/k8s/K3sDruidService.java)
- [embedded-tests/src/test/java/org/apache/druid/testing/embedded/k8s/KubernetesClusterDockerTest.java](embedded-tests/src/test/java/org/apache/druid/testing/embedded/k8s/KubernetesClusterDockerTest.java)
- [embedded-tests/src/test/java/org/apache/druid/testing/embedded/schema/CentralizedSchemaMetadataQueryDisabledTest.java](embedded-tests/src/test/java/org/apache/druid/testing/embedded/schema/CentralizedSchemaMetadataQueryDisabledTest.java)
- [embedded-tests/src/test/java/org/apache/druid/testing/embedded/schema/CentralizedSchemaPublishFailureTest.java](embedded-tests/src/test/java/org/apache/druid/testing/embedded/schema/CentralizedSchemaPublishFailureTest.java)
- [embedded-tests/src/test/resources/manifests/druid-operator-namespace.yaml](embedded-tests/src/test/resources/manifests/druid-operator-namespace.yaml)
- [embedded-tests/src/test/resources/manifests/druid-operator-rbac.yaml](embedded-tests/src/test/resources/manifests/druid-operator-rbac.yaml)
- [embedded-tests/src/test/resources/manifests/druid-service-with-operator.yaml](embedded-tests/src/test/resources/manifests/druid-service-with-operator.yaml)
- [extensions-contrib/sqlserver-metadata-storage/src/main/java/org/apache/druid/metadata/storage/sqlserver/SQLServerConnector.java](extensions-contrib/sqlserver-metadata-storage/src/main/java/org/apache/druid/metadata/storage/sqlserver/SQLServerConnector.java)
- [extensions-contrib/sqlserver-metadata-storage/src/test/java/org/apache/druid/metadata/storage/sqlserver/SQLServerConnectorTest.java](extensions-contrib/sqlserver-metadata-storage/src/test/java/org/apache/druid/metadata/storage/sqlserver/SQLServerConnectorTest.java)
- [extensions-core/mysql-metadata-storage/src/main/java/org/apache/druid/metadata/storage/mysql/MySQLConnector.java](extensions-core/mysql-metadata-storage/src/main/java/org/apache/druid/metadata/storage/mysql/MySQLConnector.java)
- [extensions-core/mysql-metadata-storage/src/main/java/org/apache/druid/metadata/storage/mysql/MySQLConnectorDriverConfig.java](extensions-core/mysql-metadata-storage/src/main/java/org/apache/druid/metadata/storage/mysql/MySQLConnectorDriverConfig.java)
- [extensions-core/mysql-metadata-storage/src/test/java/org/apache/druid/metadata/storage/mysql/MySQLConnectorDriverConfigTest.java](extensions-core/mysql-metadata-storage/src/test/java/org/apache/druid/metadata/storage/mysql/MySQLConnectorDriverConfigTest.java)
- [extensions-core/mysql-metadata-storage/src/test/java/org/apache/druid/metadata/storage/mysql/MySQLConnectorTest.java](extensions-core/mysql-metadata-storage/src/test/java/org/apache/druid/metadata/storage/mysql/MySQLConnectorTest.java)
- [extensions-core/postgresql-metadata-storage/src/main/java/org/apache/druid/metadata/storage/postgresql/PostgreSQLConnector.java](extensions-core/postgresql-metadata-storage/src/main/java/org/apache/druid/metadata/storage/postgresql/PostgreSQLConnector.java)
- [extensions-core/postgresql-metadata-storage/src/main/java/org/apache/druid/metadata/storage/postgresql/PostgreSQLMetadataStorageModule.java](extensions-core/postgresql-metadata-storage/src/main/java/org/apache/druid/metadata/storage/postgresql/PostgreSQLMetadataStorageModule.java)
- [extensions-core/postgresql-metadata-storage/src/main/java/org/apache/druid/metadata/storage/postgresql/PostgreSQLTablesConfig.java](extensions-core/postgresql-metadata-storage/src/main/java/org/apache/druid/metadata/storage/postgresql/PostgreSQLTablesConfig.java)
- [extensions-core/postgresql-metadata-storage/src/test/java/org/apache/druid/metadata/storage/postgresql/PostgreSQLConnectorTest.java](extensions-core/postgresql-metadata-storage/src/test/java/org/apache/druid/metadata/storage/postgresql/PostgreSQLConnectorTest.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/actions/LocalTaskActionClient.java](indexing-service/src/main/java/org/apache/druid/indexing/common/actions/LocalTaskActionClient.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/actions/SegmentAllocateRequest.java](indexing-service/src/main/java/org/apache/druid/indexing/common/actions/SegmentAllocateRequest.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/actions/SegmentAllocateResult.java](indexing-service/src/main/java/org/apache/druid/indexing/common/actions/SegmentAllocateResult.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/actions/SegmentAllocationQueue.java](indexing-service/src/main/java/org/apache/druid/indexing/common/actions/SegmentAllocationQueue.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/actions/TaskAction.java](indexing-service/src/main/java/org/apache/druid/indexing/common/actions/TaskAction.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/actions/TaskActionToolbox.java](indexing-service/src/main/java/org/apache/druid/indexing/common/actions/TaskActionToolbox.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskLockbox.java](indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskLockbox.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/overlord/config/TaskLockConfig.java](indexing-service/src/main/java/org/apache/druid/indexing/overlord/config/TaskLockConfig.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/actions/LocalTaskActionClientTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/actions/LocalTaskActionClientTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/actions/SegmentAllocateActionTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/actions/SegmentAllocateActionTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/actions/SegmentAllocationQueueTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/actions/SegmentAllocationQueueTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/actions/SegmentTransactionalInsertActionTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/actions/SegmentTransactionalInsertActionTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/actions/TaskActionTestKit.java](indexing-service/src/test/java/org/apache/druid/indexing/common/actions/TaskActionTestKit.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/actions/TaskActionToolboxTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/actions/TaskActionToolboxTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/task/concurrent/ConcurrentReplaceAndAppendTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/task/concurrent/ConcurrentReplaceAndAppendTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/seekablestream/TestSeekableStreamDataSourceMetadata.java](indexing-service/src/test/java/org/apache/druid/indexing/seekablestream/TestSeekableStreamDataSourceMetadata.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/test/TestIndexerMetadataStorageCoordinator.java](indexing-service/src/test/java/org/apache/druid/indexing/test/TestIndexerMetadataStorageCoordinator.java)
- [processing/src/test/java/org/apache/druid/error/DruidExceptionMatcher.java](processing/src/test/java/org/apache/druid/error/DruidExceptionMatcher.java)
- [server/src/main/java/org/apache/druid/indexing/overlord/IndexerMetadataStorageCoordinator.java](server/src/main/java/org/apache/druid/indexing/overlord/IndexerMetadataStorageCoordinator.java)
- [server/src/main/java/org/apache/druid/indexing/overlord/ObjectMetadata.java](server/src/main/java/org/apache/druid/indexing/overlord/ObjectMetadata.java)
- [server/src/main/java/org/apache/druid/metadata/IndexerSQLMetadataStorageCoordinator.java](server/src/main/java/org/apache/druid/metadata/IndexerSQLMetadataStorageCoordinator.java)
- [server/src/main/java/org/apache/druid/metadata/SQLMetadataConnector.java](server/src/main/java/org/apache/druid/metadata/SQLMetadataConnector.java)
- [server/src/main/java/org/apache/druid/metadata/SegmentsMetadataManager.java](server/src/main/java/org/apache/druid/metadata/SegmentsMetadataManager.java)
- [server/src/main/java/org/apache/druid/metadata/SqlSegmentsMetadataManager.java](server/src/main/java/org/apache/druid/metadata/SqlSegmentsMetadataManager.java)
- [server/src/main/java/org/apache/druid/metadata/SqlSegmentsMetadataQuery.java](server/src/main/java/org/apache/druid/metadata/SqlSegmentsMetadataQuery.java)
- [server/src/main/java/org/apache/druid/metadata/storage/derby/DerbyConnector.java](server/src/main/java/org/apache/druid/metadata/storage/derby/DerbyConnector.java)
- [server/src/main/java/org/apache/druid/segment/metadata/AbstractSegmentMetadataCache.java](server/src/main/java/org/apache/druid/segment/metadata/AbstractSegmentMetadataCache.java)
- [server/src/main/java/org/apache/druid/segment/metadata/CoordinatorSegmentMetadataCache.java](server/src/main/java/org/apache/druid/segment/metadata/CoordinatorSegmentMetadataCache.java)
- [server/src/main/java/org/apache/druid/segment/metadata/Metric.java](server/src/main/java/org/apache/druid/segment/metadata/Metric.java)
- [server/src/main/java/org/apache/druid/server/http/DataSourcesResource.java](server/src/main/java/org/apache/druid/server/http/DataSourcesResource.java)
- [server/src/test/java/org/apache/druid/metadata/IndexerSQLMetadataStorageCoordinatorTest.java](server/src/test/java/org/apache/druid/metadata/IndexerSQLMetadataStorageCoordinatorTest.java)
- [server/src/test/java/org/apache/druid/metadata/SQLMetadataConnectorTest.java](server/src/test/java/org/apache/druid/metadata/SQLMetadataConnectorTest.java)
- [server/src/test/java/org/apache/druid/metadata/SqlSegmentsMetadataManagerTest.java](server/src/test/java/org/apache/druid/metadata/SqlSegmentsMetadataManagerTest.java)
- [server/src/test/java/org/apache/druid/metadata/TestDerbyConnector.java](server/src/test/java/org/apache/druid/metadata/TestDerbyConnector.java)
- [server/src/test/java/org/apache/druid/segment/metadata/CoordinatorSegmentDataCacheConcurrencyTest.java](server/src/test/java/org/apache/druid/segment/metadata/CoordinatorSegmentDataCacheConcurrencyTest.java)
- [server/src/test/java/org/apache/druid/segment/metadata/CoordinatorSegmentMetadataCacheTest.java](server/src/test/java/org/apache/druid/segment/metadata/CoordinatorSegmentMetadataCacheTest.java)
- [server/src/test/java/org/apache/druid/server/coordinator/simulate/TestSegmentsMetadataManager.java](server/src/test/java/org/apache/druid/server/coordinator/simulate/TestSegmentsMetadataManager.java)
- [server/src/test/java/org/apache/druid/server/http/DataSourcesResourceTest.java](server/src/test/java/org/apache/druid/server/http/DataSourcesResourceTest.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/schema/BrokerSegmentMetadataCache.java](sql/src/main/java/org/apache/druid/sql/calcite/schema/BrokerSegmentMetadataCache.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/schema/BrokerSegmentMetadataCacheTest.java](sql/src/test/java/org/apache/druid/sql/calcite/schema/BrokerSegmentMetadataCacheTest.java)

</details>



Druid's metadata storage subsystem tracks all segments, tasks, locks, and datasource metadata in a relational database. This page explains the core components that manage metadata transactions, segment lifecycle tracking, and concurrency control through locking mechanisms.

## Overview

The metadata storage layer provides persistent storage for:

1.  **Segment metadata**: Location, size, partition information for all segments.
2.  **Pending segments**: Segments allocated but not yet published.
3.  **Task metadata**: Task status, payloads, and logs.
4.  **Task locks**: Interval and segment locks for concurrency control.
5.  **Datasource metadata**: Streaming offsets and checkpoints.
6.  **Rules**: Retention and distribution policies.

The primary implementation is backed by a relational database (MySQL, PostgreSQL, or Derby) accessed through the Overlord and Coordinator services.

## Metadata Database Tables

Druid uses several tables in the metadata store. These are initialized by the `SQLMetadataConnector` during the `IndexerSQLMetadataStorageCoordinator` start lifecycle [server/src/main/java/org/apache/druid/metadata/IndexerSQLMetadataStorageCoordinator.java:142-153]().

| Table | Purpose | Key Columns |
| :--- | :--- | :--- |
| `druid_segments` | Published segment metadata | `id`, `dataSource`, `start`, `end`, `version`, `used`, `payload` |
| `druid_pendingSegments` | Allocated but unpublished segments | `id`, `dataSource`, `sequence_name`, `created_date` |
| `druid_tasks` | Task metadata and status | `id`, `datasource`, `status`, `payload` |
| `druid_tasklocks` | Active task locks | `id`, `task_id`, `lock_payload` |
| `druid_dataSource` | Streaming metadata (Kafka offsets, etc.) | `dataSource`, `commit_metadata_payload` |
| `druid_segment_schemas` | Fingerprints for centralized schema | `schema_fingerprint`, `payload` |

Sources:
- [server/src/main/java/org/apache/druid/metadata/IndexerSQLMetadataStorageCoordinator.java:142-153]()
- [server/src/main/java/org/apache/druid/metadata/SQLMetadataConnector.java:70-150]()

**Metadata Storage Architecture**

```mermaid
graph TB
    subgraph "Ingestion Services"
        Tasks["Index Tasks<br/>(Peons)"]
        Overlord["Overlord"]
    end

    subgraph "Metadata Coordination Layer"
        ISMC["IndexerSQLMetadataStorageCoordinator"]
        TLB["TaskLockbox"]
        SMTF["SegmentMetadataTransactionFactory"]
    end

    subgraph "Query & Management"
        SSMMQ["SqlSegmentsMetadataQuery"]
        SSMM["SqlSegmentsMetadataManager"]
    end

    subgraph "Metadata Store"
        druidSegments[("druid_segments")]
        druidPending[("druid_pendingSegments")]
        druidTasks[("druid_tasks")]
        druidTasklocks[("druid_tasklocks")]
        druidDataSource[("druid_dataSource")]
    end

    Tasks -->|"commitSegments"| ISMC
    Tasks -->|"allocatePendingSegments"| ISMC
    Overlord --> TLB
    Tasks --> TLB

    ISMC --> SMTF
    SMTF --> druidSegments
    SMTF --> druidPending
    
    TLB --> druidTasklocks
    TLB --> ISMC

    SSMM -->|"poll()"| SSMMQ
    SSMMQ --> druidSegments
    
    ISMC --> druidDataSource
```

Sources:
- [server/src/main/java/org/apache/druid/metadata/IndexerSQLMetadataStorageCoordinator.java:102-140]()
- [indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskLockbox.java:88-129]()
- [server/src/main/java/org/apache/druid/metadata/SqlSegmentsMetadataManager.java:72-155]()

## IndexerSQLMetadataStorageCoordinator

The `IndexerSQLMetadataStorageCoordinator` handles all transactional metadata operations for the indexing service [server/src/main/java/org/apache/druid/metadata/IndexerSQLMetadataStorageCoordinator.java:102-103]().

### Key Responsibilities

**Segment Publishing**
*   `commitSegments()`: Atomically publishes segments and updates the `druid_segments` table while removing corresponding `druid_pendingSegments` [server/src/main/java/org/apache/druid/metadata/IndexerSQLMetadataStorageCoordinator.java:404-425]().
*   Handles conflict detection to ensure no two tasks publish overlapping segments for the same version unless intended (e.g., appending).

**Segment Allocation**
*   `allocatePendingSegments()`: Reserves segment IDs for tasks before they start persisting data [server/src/main/java/org/apache/druid/metadata/IndexerSQLMetadataStorageCoordinator.java:608-615]().
*   Uses a `sequence_name` to ensure idempotency; if a task requests an allocation for the same sequence twice, it receives the same ID [server/src/main/java/org/apache/druid/metadata/IndexerSQLMetadataStorageCoordinator.java:680-700]().

**Segment Lifecycle**
*   `markSegmentsAsUnused()`: Sets the `used` flag to false in the database, making them eligible for cleanup by a Kill Task [server/src/main/java/org/apache/druid/metadata/IndexerSQLMetadataStorageCoordinator.java:1288-1300]().

### Transaction Isolation
The coordinator uses `SegmentMetadataTransaction` to wrap database operations, ensuring that segment publication and pending segment removal happen in a single atomic block [server/src/main/java/org/apache/druid/metadata/IndexerSQLMetadataStorageCoordinator.java:427-468]().

Sources:
- [server/src/main/java/org/apache/druid/metadata/IndexerSQLMetadataStorageCoordinator.java:404-468]()
- [server/src/main/java/org/apache/druid/metadata/IndexerSQLMetadataStorageCoordinator.java:608-751]()

## TaskLockbox

The `TaskLockbox` maintains the state of task locks for a single datasource, preventing conflicting tasks from writing to the same interval or segments simultaneously [indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskLockbox.java:88-105]().

### Lock Types and Granularity
Druid supports two granularities of locking defined in `LockGranularity` [indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskLockbox.java:31]():
1.  **TIME_CHUNK**: Locks an entire time interval (e.g., an hour or day).
2.  **SEGMENT**: Locks specific segment IDs, allowing multiple tasks to append to the same time interval if they work on different segments.

### Lock Preemption
Locks have priorities. A higher-priority task can revoke a lock held by a lower-priority task [indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskLockbox.java:86-87](). The `TaskLockbox` maintains a `running` map of `TaskLockPosse` (a combination of task and lock) to track active assignments [indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskLockbox.java:96]().

**Lock Acquisition Flow**

```mermaid
sequenceDiagram
    participant Task as Indexing Task
    participant TLB as TaskLockbox
    participant DB as druid_tasklocks

    Task->>TLB: tryLock(Task, Interval)
    TLB->>TLB: Check Conflicts (Priority/Overlap)
    alt No Conflicts
        TLB->>DB: INSERT lock record
        TLB-->>Task: Lock Granted (Version assigned)
    else Conflict with Higher Priority
        TLB-->>Task: Lock Denied
    else Conflict with Lower Priority
        TLB->>TLB: Revoke Lower Priority Lock
        TLB->>DB: UPDATE lock records
        TLB-->>Task: Lock Granted
    end
```

Sources:
- [indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskLockbox.java:88-129]()
- [indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskLockbox.java:899-1053]()

## Metadata Synchronization

### Coordinator Polling
The `SqlSegmentsMetadataManager` periodically polls the `druid_segments` table to build a `DataSourcesSnapshot` [server/src/main/java/org/apache/druid/metadata/SqlSegmentsMetadataManager.java:72-111](). This snapshot is used by the Coordinator to make balancing and loading decisions.

*   **Periodic Poll**: Controlled by `exec` (ScheduledExecutorService) [server/src/main/java/org/apache/druid/metadata/SqlSegmentsMetadataManager.java:82-94]().
*   **On-Demand Poll**: Triggered when a service needs the absolute latest state (e.g., via a REST API call) [server/src/main/java/org/apache/druid/metadata/SqlSegmentsMetadataManager.java:101-111]().

### SqlSegmentsMetadataQuery
The `SqlSegmentsMetadataQuery` class provides a high-level API for querying the segments table, including filtering by intervals and "used" status [server/src/main/java/org/apache/druid/metadata/SqlSegmentsMetadataQuery.java:84-111](). It is scoped to a single database `Handle` and is intended for short-lived operations [server/src/main/java/org/apache/druid/metadata/SqlSegmentsMetadataQuery.java:80-83]().

Sources:
- [server/src/main/java/org/apache/druid/metadata/SqlSegmentsMetadataManager.java:72-155]()
- [server/src/main/java/org/apache/druid/metadata/SqlSegmentsMetadataQuery.java:150-179]()

## Segment Metadata Cache

Druid services like the Broker use an `AbstractSegmentMetadataCache` to store schema information about segments [server/src/main/java/org/apache/druid/segment/metadata/AbstractSegmentMetadataCache.java:115-116]().

*   **Refresh Mechanism**: The cache periodically executes `refresh()` to fetch updated schema information from data nodes or the metadata store [server/src/main/java/org/apache/druid/segment/metadata/AbstractSegmentMetadataCache.java:90-101]().
*   **Merging**: When multiple segments exist for a datasource, the cache merges their `RowSignature` to provide a unified view of the table schema [server/src/main/java/org/apache/druid/segment/metadata/AbstractSegmentMetadataCache.java:126-127]().

Sources:
- [server/src/main/java/org/apache/druid/segment/metadata/AbstractSegmentMetadataCache.java:90-116]()

## Summary Table: Metadata Coordination Components

| Component | Class Name | Role |
| :--- | :--- | :--- |
| **Transaction Coordinator** | `IndexerSQLMetadataStorageCoordinator` | Manages SQL transactions for publishing and allocating segments. |
| **Lock Manager** | `TaskLockbox` | Tracks and grants task locks for intervals/segments. |
| **Segment Manager** | `SqlSegmentsMetadataManager` | Polls the database to provide a snapshot of used segments to the cluster. |
| **Query Helper** | `SqlSegmentsMetadataQuery` | Encapsulates complex SQL queries against the `druid_segments` table. |
| **Schema Cache** | `AbstractSegmentMetadataCache` | Caches column types and signatures for query planning. |

Sources:
- [server/src/main/java/org/apache/druid/metadata/IndexerSQLMetadataStorageCoordinator.java:102]()
- [indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskLockbox.java:88]()
- [server/src/main/java/org/apache/druid/metadata/SqlSegmentsMetadataManager.java:72]()
- [server/src/main/java/org/apache/druid/metadata/SqlSegmentsMetadataQuery.java:84]()
- [server/src/main/java/org/apache/druid/segment/metadata/AbstractSegmentMetadataCache.java:115]()

---

# Page: Service Discovery and ZooKeeper

# Service Discovery and ZooKeeper

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api-reference/sql-api.md](docs/api-reference/sql-api.md)
- [docs/api-reference/sql-jdbc.md](docs/api-reference/sql-jdbc.md)
- [docs/assets/tutorial-query-deepstorage-retention-rule.png](docs/assets/tutorial-query-deepstorage-retention-rule.png)
- [docs/design/deep-storage.md](docs/design/deep-storage.md)
- [docs/design/zookeeper.md](docs/design/zookeeper.md)
- [docs/development/extensions-core/kubernetes.md](docs/development/extensions-core/kubernetes.md)
- [docs/development/extensions-core/test-stats.md](docs/development/extensions-core/test-stats.md)
- [docs/ingestion/partitioning.md](docs/ingestion/partitioning.md)
- [docs/ingestion/rollup.md](docs/ingestion/rollup.md)
- [docs/multi-stage-query/concepts.md](docs/multi-stage-query/concepts.md)
- [docs/multi-stage-query/examples.md](docs/multi-stage-query/examples.md)
- [docs/multi-stage-query/index.md](docs/multi-stage-query/index.md)
- [docs/multi-stage-query/known-issues.md](docs/multi-stage-query/known-issues.md)
- [docs/multi-stage-query/reference.md](docs/multi-stage-query/reference.md)
- [docs/operations/durable-storage.md](docs/operations/durable-storage.md)
- [docs/querying/projections.md](docs/querying/projections.md)
- [docs/querying/query-from-deep-storage.md](docs/querying/query-from-deep-storage.md)
- [docs/tutorials/tutorial-query-deep-storage.md](docs/tutorials/tutorial-query-deep-storage.md)
- [extensions-core/kubernetes-extensions/src/main/java/org/apache/druid/k8s/discovery/DefaultK8sApiClient.java](extensions-core/kubernetes-extensions/src/main/java/org/apache/druid/k8s/discovery/DefaultK8sApiClient.java)
- [extensions-core/kubernetes-extensions/src/main/java/org/apache/druid/k8s/discovery/K8sDruidNodeAnnouncer.java](extensions-core/kubernetes-extensions/src/main/java/org/apache/druid/k8s/discovery/K8sDruidNodeAnnouncer.java)
- [extensions-core/kubernetes-extensions/src/main/java/org/apache/druid/k8s/discovery/K8sDruidNodeDiscoveryProvider.java](extensions-core/kubernetes-extensions/src/main/java/org/apache/druid/k8s/discovery/K8sDruidNodeDiscoveryProvider.java)
- [extensions-core/kubernetes-extensions/src/main/java/org/apache/druid/k8s/discovery/WatchResult.java](extensions-core/kubernetes-extensions/src/main/java/org/apache/druid/k8s/discovery/WatchResult.java)
- [extensions-core/kubernetes-extensions/src/test/java/org/apache/druid/k8s/discovery/DefaultK8sApiClientTest.java](extensions-core/kubernetes-extensions/src/test/java/org/apache/druid/k8s/discovery/DefaultK8sApiClientTest.java)
- [extensions-core/kubernetes-extensions/src/test/java/org/apache/druid/k8s/discovery/K8sAnnouncerAndDiscoveryIntTest.java](extensions-core/kubernetes-extensions/src/test/java/org/apache/druid/k8s/discovery/K8sAnnouncerAndDiscoveryIntTest.java)
- [extensions-core/kubernetes-extensions/src/test/java/org/apache/druid/k8s/discovery/K8sDiscoveryConfigTest.java](extensions-core/kubernetes-extensions/src/test/java/org/apache/druid/k8s/discovery/K8sDiscoveryConfigTest.java)
- [extensions-core/kubernetes-extensions/src/test/java/org/apache/druid/k8s/discovery/K8sDruidLeaderElectionIntTest.java](extensions-core/kubernetes-extensions/src/test/java/org/apache/druid/k8s/discovery/K8sDruidLeaderElectionIntTest.java)
- [extensions-core/kubernetes-extensions/src/test/java/org/apache/druid/k8s/discovery/K8sDruidLeaderSelectorTest.java](extensions-core/kubernetes-extensions/src/test/java/org/apache/druid/k8s/discovery/K8sDruidLeaderSelectorTest.java)
- [extensions-core/kubernetes-extensions/src/test/java/org/apache/druid/k8s/discovery/K8sDruidNodeAnnouncerTest.java](extensions-core/kubernetes-extensions/src/test/java/org/apache/druid/k8s/discovery/K8sDruidNodeAnnouncerTest.java)
- [extensions-core/kubernetes-extensions/src/test/java/org/apache/druid/k8s/discovery/K8sDruidNodeDiscoveryProviderTest.java](extensions-core/kubernetes-extensions/src/test/java/org/apache/druid/k8s/discovery/K8sDruidNodeDiscoveryProviderTest.java)
- [extensions-core/kubernetes-overlord-extensions/src/main/java/org/apache/druid/k8s/overlord/KubernetesAndWorkerTaskRunner.java](extensions-core/kubernetes-overlord-extensions/src/main/java/org/apache/druid/k8s/overlord/KubernetesAndWorkerTaskRunner.java)
- [extensions-core/kubernetes-overlord-extensions/src/test/java/org/apache/druid/k8s/overlord/KubernetesAndWorkerTaskRunnerFactoryTest.java](extensions-core/kubernetes-overlord-extensions/src/test/java/org/apache/druid/k8s/overlord/KubernetesAndWorkerTaskRunnerFactoryTest.java)
- [extensions-core/kubernetes-overlord-extensions/src/test/java/org/apache/druid/k8s/overlord/KubernetesAndWorkerTaskRunnerTest.java](extensions-core/kubernetes-overlord-extensions/src/test/java/org/apache/druid/k8s/overlord/KubernetesAndWorkerTaskRunnerTest.java)
- [indexing-service/pom.xml](indexing-service/pom.xml)
- [pom.xml](pom.xml)
- [processing/pom.xml](processing/pom.xml)
- [processing/src/main/java/org/apache/druid/guice/StartupInjectorBuilder.java](processing/src/main/java/org/apache/druid/guice/StartupInjectorBuilder.java)
- [processing/src/main/java/org/apache/druid/java/util/common/lifecycle/Lifecycle.java](processing/src/main/java/org/apache/druid/java/util/common/lifecycle/Lifecycle.java)
- [processing/src/test/java/org/apache/druid/guice/StartupInjectorBuilderTest.java](processing/src/test/java/org/apache/druid/guice/StartupInjectorBuilderTest.java)
- [server/pom.xml](server/pom.xml)
- [server/src/main/java/org/apache/druid/curator/discovery/CuratorDruidNodeDiscoveryProvider.java](server/src/main/java/org/apache/druid/curator/discovery/CuratorDruidNodeDiscoveryProvider.java)
- [server/src/main/java/org/apache/druid/discovery/BaseNodeRoleWatcher.java](server/src/main/java/org/apache/druid/discovery/BaseNodeRoleWatcher.java)
- [server/src/main/java/org/apache/druid/guice/AnnouncerModule.java](server/src/main/java/org/apache/druid/guice/AnnouncerModule.java)
- [server/src/main/java/org/apache/druid/server/coordination/BatchDataSegmentAnnouncer.java](server/src/main/java/org/apache/druid/server/coordination/BatchDataSegmentAnnouncer.java)
- [server/src/test/java/org/apache/druid/discovery/BaseNodeRoleWatcherTest.java](server/src/test/java/org/apache/druid/discovery/BaseNodeRoleWatcherTest.java)
- [server/src/test/java/org/apache/druid/server/coordination/coordination/BatchDataSegmentAnnouncerTest.java](server/src/test/java/org/apache/druid/server/coordination/coordination/BatchDataSegmentAnnouncerTest.java)
- [services/pom.xml](services/pom.xml)

</details>



This document describes how Apache Druid uses ZooKeeper for service discovery, leader election, and segment availability tracking across the distributed cluster. It also covers the alternative Kubernetes-based discovery mechanism. For information about metadata storage and segment coordination, see [Metadata Storage and Coordination](2.1). For details about overall cluster architecture, see [Core Architecture](1.1).

## Purpose and Overview

Druid services must discover each other dynamically as nodes join and leave the cluster. While ZooKeeper is the traditional coordination service, Druid also supports a Kubernetes-native discovery implementation. These systems enable:

- **Service Discovery**: Services announce their presence and discover other services via `DruidNodeDiscovery`.
- **Leader Election**: Coordinator and Overlord elect active leaders to manage cluster state.
- **Segment Announcement**: Historical and realtime nodes publish segment availability to Brokers.
- **Liveness Monitoring**: Detecting node failures through ephemeral nodes (ZooKeeper) or Pod readiness (Kubernetes).

According to [docs/design/zookeeper.md:32-40](), the operations that happen over ZooKeeper include Coordinator and Overlord leader election, as well as service announcement and discovery. Note that segment loading and Overlord-to-MiddleManager task management have transitioned to HTTP-based communication.

## Service Discovery Architecture

### DruidNodeDiscoveryProvider

The `DruidNodeDiscoveryProvider` is the primary abstraction for finding nodes in the cluster. It provides access to `DruidNodeDiscovery` instances for specific roles.

```mermaid
graph TB
    DNDP["DruidNodeDiscoveryProvider<br/>(abstract class)"]
    
    CuratorDiscovery["CuratorDruidNodeDiscoveryProvider<br/>(ZooKeeper Implementation)"]
    K8sDiscovery["K8sDruidNodeDiscoveryProvider<br/>(Kubernetes Implementation)"]
    
    DND["DruidNodeDiscovery<br/>(interface)"]
    BaseWatcher["BaseNodeRoleWatcher<br/>(Common Logic)"]
    
    DNDP --> CuratorDiscovery
    DNDP --> K8sDiscovery
    
    CuratorDiscovery --> DND
    K8sDiscovery --> DND
    
    DND --> BaseWatcher
    
    BaseWatcher -->|"childAdded(DiscoveryDruidNode)"| Nodes["Internal Node Map"]
    BaseWatcher -->|"registerListener(Listener)"| Listeners["Registered Listeners"]
```
**Service Discovery Provider Hierarchy**

The `BaseNodeRoleWatcher` class [server/src/main/java/org/apache/druid/discovery/BaseNodeRoleWatcher.java:50-51]() manages the common logic of maintaining a thread-safe map of discovered nodes [server/src/main/java/org/apache/druid/discovery/BaseNodeRoleWatcher.java:60-61]() and notifying registered listeners [server/src/main/java/org/apache/druid/discovery/BaseNodeRoleWatcher.java:107-109]().

Sources:
- [server/src/main/java/org/apache/druid/discovery/BaseNodeRoleWatcher.java:50-130]()
- [server/src/main/java/org/apache/druid/discovery/BaseNodeRoleWatcher.java:149-174]()

### Discovery Flow (ZooKeeper)

When using ZooKeeper, Druid utilizes Apache Curator for path watching.

1. **Announcement**: A service (e.g., Historical) starts up and announces a `DruidNode` record (host, port, role) under the internal-discovery path [docs/design/zookeeper.md:58-61]().
2. **Path Structure**: Nodes are registered under `${druid.zk.paths.base}/internal-discovery/${nodeRole}/${druid.host}` [docs/design/zookeeper.md:63-64]().
3. **Synchronization**: Brokers and Coordinators use these paths to find Historicals and Indexers. They then poll each discovered service's HTTP `/druid-internal/v1/segments` endpoint to get its current set of served segments [docs/design/zookeeper.md:66-67]().
4. **Watcher Logic**: When a node is added or removed, `BaseNodeRoleWatcher.childAdded` [server/src/main/java/org/apache/druid/discovery/BaseNodeRoleWatcher.java:131-132]() or `childRemoved` [server/src/main/java/org/apache/druid/discovery/BaseNodeRoleWatcher.java:176-177]() is called, triggering listener callbacks.

## Kubernetes-Based Discovery (Experimental)

Druid can operate without ZooKeeper by using the Kubernetes API server for discovery and leader election.

### Mechanism
- **Announcements**: Druid processes add labels and annotations to their own Pod spec.
- **Readiness**: Discovery is tied to Kubernetes Pod readiness. A node is only discoverable if its containers are reporting as "ready".
- **Watching**: The `K8sDruidNodeDiscoveryProvider` uses the Kubernetes `Watch` API to monitor Pods with specific labels.

Sources:
- [extensions-core/kubernetes-extensions/src/main/java/org/apache/druid/k8s/discovery/K8sDruidNodeDiscoveryProvider.java:51-134]()

## Leader Election

Leader election ensures that only one instance of the Coordinator or Overlord is active at a time.

### ZooKeeper Implementation
Druid uses the Curator `LeaderLatch` recipe for leader election [docs/design/zookeeper.md:44-45]().
- **Coordinator Path**: `${druid.zk.paths.coordinatorPath}/_COORDINATOR` [docs/design/zookeeper.md:47-48]().
- **Overlord Path**: `${druid.zk.paths.overlordPath}/_OVERLORD` [docs/design/zookeeper.md:55-56]().

### Kubernetes Implementation
Uses Kubernetes `Leases`. Candidates attempt to acquire a lease. The extension provides properties to tune wait durations and renewal deadlines.

## Segment Announcement and Liveness

Segment availability is announced so Brokers know where to route queries.

### Status Endpoints
Druid nodes expose a `/status/ready` endpoint.
- It returns `200 OK` if the service has finished initialization and announced itself.
- It returns `503 Service Unavailable` during startup or graceful shutdown.

### Lifecycle Stages
Druid uses a `Lifecycle` manager to coordinate the order of startup and shutdown.
- **Stage.SERVER**: Starts the Jetty server.
- **Stage.ANNOUNCEMENTS**: The final stage where the node announces its presence to the cluster. This ensures the server is ready to handle traffic before it is discoverable.

## Service Initialization and Jetty

Each Druid service (Broker, Coordinator, etc.) initializes a Jetty server. The `JettyServerModule` provides the base configuration.

```mermaid
graph TD
    JSM["JettyServerModule"]
    KJS["CoordinatorJettyServerInitializer"]
    QJS["QueryJettyServerInitializer<br/>(Broker/Historical)"]
    
    StatusRes["StatusResource<br/>(/status/ready)"]
    AuthFilter["Authentication Filters"]
    GuiceFilter["GuiceFilter"]
    
    JSM -->|"provides"| StatusRes
    KJS -->|"adds"| AuthFilter
    QJS -->|"adds"| GuiceFilter
```
**Jetty Initialization and Core Filters**

Specific initializers add service-specific filters and servlets. They also define unsecured paths such as `/status/health` and `/status/ready` to allow health checks without authentication.

## ZooKeeper Path Structure (Reference)

When ZooKeeper is enabled, Druid organizes data into the following configurable hierarchy:

| Path | Description | Default |
|------|-------------|---------|
| `druid.zk.paths.base` | Root namespace | `/druid` [docs/design/zookeeper.md:63]() |
| `druid.zk.paths.coordinatorPath` | Coordinator leader election | `${druid.zk.paths.base}/coordinator` [docs/design/zookeeper.md:47]() |
| `druid.zk.paths.overlordPath` | Overlord leader election | `${druid.zk.paths.base}/overlord` [docs/design/zookeeper.md:55]() |
| `internal-discovery` | Node discovery path | `${druid.zk.paths.base}/internal-discovery` [docs/design/zookeeper.md:63]() |

Sources:
- [docs/design/zookeeper.md:42-67]()
- [pom.xml:135-135]() (Specifies ZooKeeper version 3.8.6)
- [pom.xml:77-77]() (Specifies Curator version 5.8.0)

---

# Page: Data Ingestion

# Data Ingestion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/configuration/index.md](docs/configuration/index.md)
- [docs/development/extensions-core/avro.md](docs/development/extensions-core/avro.md)
- [docs/development/extensions-core/google.md](docs/development/extensions-core/google.md)
- [docs/development/extensions-core/hdfs.md](docs/development/extensions-core/hdfs.md)
- [docs/development/extensions-core/orc.md](docs/development/extensions-core/orc.md)
- [docs/ingestion/data-formats.md](docs/ingestion/data-formats.md)
- [docs/ingestion/hadoop.md](docs/ingestion/hadoop.md)
- [docs/ingestion/index.md](docs/ingestion/index.md)
- [docs/ingestion/ingestion-spec.md](docs/ingestion/ingestion-spec.md)
- [docs/ingestion/native-batch.md](docs/ingestion/native-batch.md)
- [docs/ingestion/schema-design.md](docs/ingestion/schema-design.md)
- [docs/ingestion/tasks.md](docs/ingestion/tasks.md)
- [docs/operations/basic-cluster-tuning.md](docs/operations/basic-cluster-tuning.md)
- [docs/operations/clean-metadata-store.md](docs/operations/clean-metadata-store.md)
- [docs/operations/metrics.md](docs/operations/metrics.md)
- [docs/querying/aggregations.md](docs/querying/aggregations.md)
- [docs/querying/dimensionspecs.md](docs/querying/dimensionspecs.md)
- [docs/querying/filters.md](docs/querying/filters.md)
- [docs/querying/nested-columns.md](docs/querying/nested-columns.md)
- [docs/release-info/migr-ansi-sql-null.md](docs/release-info/migr-ansi-sql-null.md)
- [docs/release-info/migr-mvd-array.md](docs/release-info/migr-mvd-array.md)
- [docs/release-info/migration-guide.md](docs/release-info/migration-guide.md)
- [docs/tutorials/tutorial-kerberos-hadoop.md](docs/tutorials/tutorial-kerberos-hadoop.md)
- [docs/tutorials/tutorial-sql-null.md](docs/tutorials/tutorial-sql-null.md)
- [embedded-tests/src/test/java/org/apache/druid/testing/embedded/compact/CompactionTaskTest.java](embedded-tests/src/test/java/org/apache/druid/testing/embedded/compact/CompactionTaskTest.java)
- [extensions-core/avro-extensions/src/main/java/org/apache/druid/data/input/avro/SchemaRegistryBasedAvroBytesDecoder.java](extensions-core/avro-extensions/src/main/java/org/apache/druid/data/input/avro/SchemaRegistryBasedAvroBytesDecoder.java)
- [extensions-core/avro-extensions/src/test/java/org/apache/druid/data/input/avro/AvroOCFReaderTest.java](extensions-core/avro-extensions/src/test/java/org/apache/druid/data/input/avro/AvroOCFReaderTest.java)
- [extensions-core/avro-extensions/src/test/java/org/apache/druid/data/input/avro/SchemaRegistryBasedAvroBytesDecoderTest.java](extensions-core/avro-extensions/src/test/java/org/apache/druid/data/input/avro/SchemaRegistryBasedAvroBytesDecoderTest.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/TaskToolbox.java](indexing-service/src/main/java/org/apache/druid/indexing/common/TaskToolbox.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/TaskToolboxFactory.java](indexing-service/src/main/java/org/apache/druid/indexing/common/TaskToolboxFactory.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskMaster.java](indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskMaster.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskQueue.java](indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskQueue.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/overlord/config/TaskQueueConfig.java](indexing-service/src/main/java/org/apache/druid/indexing/overlord/config/TaskQueueConfig.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/worker/WorkerTaskManager.java](indexing-service/src/main/java/org/apache/druid/indexing/worker/WorkerTaskManager.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/TaskToolboxTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/TaskToolboxTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/overlord/SingleTaskBackgroundRunnerTest.java](indexing-service/src/test/java/org/apache/druid/indexing/overlord/SingleTaskBackgroundRunnerTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/overlord/TaskLifecycleTest.java](indexing-service/src/test/java/org/apache/druid/indexing/overlord/TaskLifecycleTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/overlord/TaskLockConfigTest.java](indexing-service/src/test/java/org/apache/druid/indexing/overlord/TaskLockConfigTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/overlord/TaskQueueConcurrencyTest.java](indexing-service/src/test/java/org/apache/druid/indexing/overlord/TaskQueueConcurrencyTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/overlord/TaskQueueScaleTest.java](indexing-service/src/test/java/org/apache/druid/indexing/overlord/TaskQueueScaleTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/overlord/TaskQueueTest.java](indexing-service/src/test/java/org/apache/druid/indexing/overlord/TaskQueueTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/overlord/TestTaskToolboxFactory.java](indexing-service/src/test/java/org/apache/druid/indexing/overlord/TestTaskToolboxFactory.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/overlord/http/OverlordTest.java](indexing-service/src/test/java/org/apache/druid/indexing/overlord/http/OverlordTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/seekablestream/SeekableStreamIndexTaskTestBase.java](indexing-service/src/test/java/org/apache/druid/indexing/seekablestream/SeekableStreamIndexTaskTestBase.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/worker/WorkerTaskManagerTest.java](indexing-service/src/test/java/org/apache/druid/indexing/worker/WorkerTaskManagerTest.java)
- [processing/src/main/java/org/apache/druid/query/aggregation/ExpressionLambdaAggregator.java](processing/src/main/java/org/apache/druid/query/aggregation/ExpressionLambdaAggregator.java)
- [processing/src/main/java/org/apache/druid/query/aggregation/ExpressionLambdaAggregatorFactory.java](processing/src/main/java/org/apache/druid/query/aggregation/ExpressionLambdaAggregatorFactory.java)
- [processing/src/main/java/org/apache/druid/query/aggregation/ExpressionLambdaBufferAggregator.java](processing/src/main/java/org/apache/druid/query/aggregation/ExpressionLambdaBufferAggregator.java)
- [processing/src/main/java/org/apache/druid/utils/CollectionUtils.java](processing/src/main/java/org/apache/druid/utils/CollectionUtils.java)
- [processing/src/test/java/org/apache/druid/query/aggregation/ExpressionLambdaAggregationTest.java](processing/src/test/java/org/apache/druid/query/aggregation/ExpressionLambdaAggregationTest.java)
- [processing/src/test/java/org/apache/druid/query/aggregation/ExpressionLambdaAggregatorFactoryTest.java](processing/src/test/java/org/apache/druid/query/aggregation/ExpressionLambdaAggregatorFactoryTest.java)
- [processing/src/test/java/org/apache/druid/utils/CollectionUtilsTest.java](processing/src/test/java/org/apache/druid/utils/CollectionUtilsTest.java)
- [server/src/main/java/org/apache/druid/server/coordinator/duty/KillUnusedSegments.java](server/src/main/java/org/apache/druid/server/coordinator/duty/KillUnusedSegments.java)
- [server/src/test/java/org/apache/druid/server/coordinator/DruidCoordinatorConfigTest.java](server/src/test/java/org/apache/druid/server/coordinator/DruidCoordinatorConfigTest.java)
- [server/src/test/java/org/apache/druid/server/coordinator/duty/KillUnusedSegmentsTest.java](server/src/test/java/org/apache/druid/server/coordinator/duty/KillUnusedSegmentsTest.java)
- [website/.spelling](website/.spelling)
- [website/sidebars.json](website/sidebars.json)

</details>



This document provides an overview of all data ingestion mechanisms in Apache Druid. It covers the three primary ingestion paths (batch, streaming, and SQL-based), the core components that orchestrate ingestion, and how tasks are executed and coordinated across the cluster.

For detailed information about specific ingestion topics, see:
- Task management and concurrency control: [Task Management and Locking](#3.1)
- Native batch ingestion details: [Batch Ingestion](#3.2)
- Kafka and Kinesis streaming: [Streaming Ingestion](#3.3)
- SQL INSERT/REPLACE operations: [Multi-Stage Query (MSQ) Ingestion](#3.4)
- Automatic and manual segment optimization: [Segment Compaction and Data Management](#3.5)

## Ingestion Architecture Overview

Druid's ingestion system is built around a service-oriented architecture where the Overlord service manages indexing tasks. These tasks are executed on MiddleManager (which spawns Peon processes) or Indexer services. The `TaskQueue` acts as the interface between task producers and the `TaskRunner` [indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskQueue.java:100-104]().

**Diagram: Ingestion Service Architecture**

```mermaid
graph TB
    subgraph "Ingestion Control Plane"
        Overlord["OverlordResource"]
        TaskMaster["TaskMaster"]
        TaskQueue["TaskQueue"]
        TaskStorage["TaskStorage<br/>(MetadataTaskStorage)"]
    end
    
    subgraph "Task Execution Plane"
        TaskRunner["TaskRunner<br/>(HttpRemoteTaskRunner)"]
        MiddleManager["MiddleManager"]
        Peon["Peon Process<br/>(Task Execution)"]
        Indexer["Indexer Service"]
    end
    
    subgraph "Streaming Supervision"
        SupervisorManager["SupervisorManager"]
        SeekableStreamSupervisor["SeekableStreamSupervisor"]
    end
    
    subgraph "Coordination"
        TaskLockbox["GlobalTaskLockbox"]
        MetadataCoord["IndexerMetadataStorageCoordinator"]
    end
    
    Overlord --> TaskMaster
    TaskMaster --> TaskQueue
    TaskMaster --> TaskRunner
    TaskQueue --> TaskStorage
    TaskRunner --> MiddleManager
    MiddleManager --> Peon
    TaskQueue --> Indexer
    
    SupervisorManager --> SeekableStreamSupervisor
    SeekableStreamSupervisor --> TaskQueue
    
    Peon --> TaskLockbox
    Peon --> MetadataCoord
```

Sources:
- [indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskQueue.java:108-133]()
- [indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskMaster.java:42-63]()
- [docs/configuration/index.md:53-54]()

## Ingestion Paths

Druid supports three primary ingestion paths. All ingestion methods use ingestion tasks to load data, though they differ in how those tasks are triggered and managed [docs/ingestion/ingestion-spec.md:27-28]().

### Batch Ingestion
Native batch ingestion uses a one-time task, typically `index_parallel` (Parallel Task) or `index` [docs/ingestion/native-batch.md:30-33](). It reads from `inputSource` (e.g., S3, HDFS, Local) defined in the `ioConfig` and creates segments based on the `dataSchema` [docs/ingestion/ingestion-spec.md:29-36](). Parallel tasks orchestrate worker tasks to process portions of data concurrently [docs/ingestion/native-batch.md:55-58]().

### Streaming Ingestion
Streaming ingestion is controlled by a continuously-running supervisor (e.g., `KafkaSupervisor`) [docs/ingestion/index.md:53-54](). It manages a set of `SeekableStreamIndexTask` instances which read directly from systems like Apache Kafka or Amazon Kinesis [docs/ingestion/index.md:56-59](). These tasks provide exactly-once guarantees and allow querying of real-time arriving data [docs/ingestion/index.md:61-61]().

### SQL-based Ingestion (MSQ)
SQL-based ingestion uses the Multi-Stage Query (MSQ) engine to execute `INSERT` or `REPLACE` statements [docs/ingestion/index.md:68-71](). It uses a `query_controller` task to manage `query_worker` subtasks [docs/ingestion/index.md:70-72](). This method supports range partitioning via `CLUSTERED BY` and always produces perfect rollup [docs/ingestion/index.md:79-80]().

## Core Components

### TaskMaster and TaskQueue
The `TaskMaster` encapsulates the state of the Overlord leader, providing access to the `TaskRunner`, `TaskQueue`, and `SupervisorManager` [indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskQueue.java:124-130](). The `TaskQueue` manages the submission of `Task` objects and coordinates their lifecycle with persistence in `TaskStorage` [indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskQueue.java:100-107]().

### Ingestion Spec
Other than SQL-based ingestion, all methods require an _ingestion spec_ [docs/ingestion/ingestion-spec.md:27-28]().

| Component | Description | Key Classes/Fields |
|:---|:---|:---|
| **dataSchema** | Configures datasource, timestamp, dimensions, and metrics. | `DataSchema`, `TimestampSpec`, `DimensionsSpec` |
| **ioConfig** | Defines how to connect to the source and parse data. | `InputSource`, `InputFormat` |
| **tuningConfig** | Controls performance and resource parameters. | `IndexTuningConfig`, `MaxNumConcurrentSubTasks` |

Sources:
- [docs/ingestion/ingestion-spec.md:29-36]()
- [docs/ingestion/native-batch.md:67-68]()

### Data Handling and Formats
Druid supports various data formats including JSON, CSV, TSV, Parquet, and Orc [docs/ingestion/data-formats.md:26-29](). The `inputFormat` in `ioConfig` specifies how to parse records, including flattening nested JSON via `flattenSpec` [docs/ingestion/data-formats.md:82-89]().

**Diagram: Data Processing Pipeline**

```mermaid
graph LR
    Input["Input Data"]
    Parser["InputFormat<br/>(JSON, CSV, Parquet)"]
    TSpec["TimestampSpec<br/>(__time)"]
    DimIndexer["DimensionIndexer<br/>(Dictionary Encoding)"]
    Appenderator["Appenderator<br/>(In-memory Buffer)"]
    Segment["DataSegment<br/>(Deep Storage)"]

    Input --> Parser
    Parser --> TSpec
    TSpec --> DimIndexer
    DimIndexer --> Appenderator
    Appenderator --> Segment
```

Sources:
- [docs/ingestion/ingestion-spec.md:168-172]()
- [docs/ingestion/data-formats.md:78-82]()
- [indexing-service/src/test/java/org/apache/druid/indexing/overlord/TaskLifecycleTest.java:124-126]()

## Concurrency and Locking
Druid uses a locking mechanism to prevent conflicting tasks from modifying the same datasource and interval simultaneously. The `TaskLockbox` manages these locks [indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskQueue.java:129-129](). Tasks check if they are "ready" by attempting to acquire necessary locks (e.g., `TimeChunkLock`) before execution [indexing-service/src/test/java/org/apache/druid/indexing/overlord/TaskQueueTest.java:149-157]().

| Feature | Description |
|:---|:---|
| **TaskLockbox** | Global registry of locks held by active tasks. |
| **Concurrent Append/Replace** | Allows adding data while simultaneously overwriting existing intervals. |
| **Tombstones** | Generated for `REPLACE` operations to indicate deleted data in specific intervals. |

Sources:
- [indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskQueue.java:123-130]()
- [docs/ingestion/native-batch.md:102-108]()

## Monitoring and Management
Tasks emit metrics essential for monitoring ingestion performance, such as `ingest/events/processed` and `ingest/rows/output` [docs/operations/metrics.md:26-38](). Detailed task reports including `ingestionStatsAndErrors` are available via the Overlord API for both running and completed tasks [docs/ingestion/tasks.md:47-56]().

Sources:
- [docs/operations/metrics.md:26-38]()
- [docs/ingestion/tasks.md:176-180]()

---

# Page: Task Management and Locking

# Task Management and Locking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [indexing-service/src/main/java/org/apache/druid/indexing/common/TaskToolbox.java](indexing-service/src/main/java/org/apache/druid/indexing/common/TaskToolbox.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/TaskToolboxFactory.java](indexing-service/src/main/java/org/apache/druid/indexing/common/TaskToolboxFactory.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/actions/LocalTaskActionClient.java](indexing-service/src/main/java/org/apache/druid/indexing/common/actions/LocalTaskActionClient.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/actions/LockReleaseAction.java](indexing-service/src/main/java/org/apache/druid/indexing/common/actions/LockReleaseAction.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/actions/MarkSegmentsAsUnusedAction.java](indexing-service/src/main/java/org/apache/druid/indexing/common/actions/MarkSegmentsAsUnusedAction.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/actions/RetrieveUnusedSegmentsAction.java](indexing-service/src/main/java/org/apache/druid/indexing/common/actions/RetrieveUnusedSegmentsAction.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/actions/RetrieveUsedSegmentsAction.java](indexing-service/src/main/java/org/apache/druid/indexing/common/actions/RetrieveUsedSegmentsAction.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/actions/SegmentAllocateRequest.java](indexing-service/src/main/java/org/apache/druid/indexing/common/actions/SegmentAllocateRequest.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/actions/SegmentAllocateResult.java](indexing-service/src/main/java/org/apache/druid/indexing/common/actions/SegmentAllocateResult.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/actions/SegmentAllocationQueue.java](indexing-service/src/main/java/org/apache/druid/indexing/common/actions/SegmentAllocationQueue.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/actions/SegmentMetadataUpdateAction.java](indexing-service/src/main/java/org/apache/druid/indexing/common/actions/SegmentMetadataUpdateAction.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/actions/SegmentNukeAction.java](indexing-service/src/main/java/org/apache/druid/indexing/common/actions/SegmentNukeAction.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/actions/SegmentTransactionalInsertAction.java](indexing-service/src/main/java/org/apache/druid/indexing/common/actions/SegmentTransactionalInsertAction.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/actions/TaskAction.java](indexing-service/src/main/java/org/apache/druid/indexing/common/actions/TaskAction.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/actions/TaskActionToolbox.java](indexing-service/src/main/java/org/apache/druid/indexing/common/actions/TaskActionToolbox.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/actions/TimeChunkLockAcquireAction.java](indexing-service/src/main/java/org/apache/druid/indexing/common/actions/TimeChunkLockAcquireAction.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/actions/TimeChunkLockTryAcquireAction.java](indexing-service/src/main/java/org/apache/druid/indexing/common/actions/TimeChunkLockTryAcquireAction.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/actions/UpdateLocationAction.java](indexing-service/src/main/java/org/apache/druid/indexing/common/actions/UpdateLocationAction.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/actions/UpdateStatusAction.java](indexing-service/src/main/java/org/apache/druid/indexing/common/actions/UpdateStatusAction.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/task/AbstractTask.java](indexing-service/src/main/java/org/apache/druid/indexing/common/task/AbstractTask.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/overlord/HeapMemoryTaskStorage.java](indexing-service/src/main/java/org/apache/druid/indexing/overlord/HeapMemoryTaskStorage.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/overlord/MetadataTaskStorage.java](indexing-service/src/main/java/org/apache/druid/indexing/overlord/MetadataTaskStorage.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskLockbox.java](indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskLockbox.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskMaster.java](indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskMaster.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskQueryTool.java](indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskQueryTool.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskQueue.java](indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskQueue.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskStorage.java](indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskStorage.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/overlord/config/TaskLockConfig.java](indexing-service/src/main/java/org/apache/druid/indexing/overlord/config/TaskLockConfig.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/overlord/config/TaskQueueConfig.java](indexing-service/src/main/java/org/apache/druid/indexing/overlord/config/TaskQueueConfig.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/overlord/http/OverlordResource.java](indexing-service/src/main/java/org/apache/druid/indexing/overlord/http/OverlordResource.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/SequenceMetadata.java](indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/SequenceMetadata.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/worker/WorkerTaskManager.java](indexing-service/src/main/java/org/apache/druid/indexing/worker/WorkerTaskManager.java)
- [indexing-service/src/main/java/org/apache/druid/metadata/MetadataStorageActionHandler.java](indexing-service/src/main/java/org/apache/druid/metadata/MetadataStorageActionHandler.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/TaskToolboxTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/TaskToolboxTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/actions/LocalTaskActionClientTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/actions/LocalTaskActionClientTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/actions/SegmentAllocateActionTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/actions/SegmentAllocateActionTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/actions/SegmentAllocationQueueTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/actions/SegmentAllocationQueueTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/actions/SegmentTransactionalInsertActionTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/actions/SegmentTransactionalInsertActionTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/actions/TaskActionTestKit.java](indexing-service/src/test/java/org/apache/druid/indexing/common/actions/TaskActionTestKit.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/actions/TaskActionToolboxTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/actions/TaskActionToolboxTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/actions/UpdateLocationActionTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/actions/UpdateLocationActionTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/actions/UpdateStatusActionTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/actions/UpdateStatusActionTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/task/AbstractTaskTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/task/AbstractTaskTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/task/concurrent/ConcurrentReplaceAndAppendTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/task/concurrent/ConcurrentReplaceAndAppendTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/overlord/SingleTaskBackgroundRunnerTest.java](indexing-service/src/test/java/org/apache/druid/indexing/overlord/SingleTaskBackgroundRunnerTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/overlord/TaskLifecycleTest.java](indexing-service/src/test/java/org/apache/druid/indexing/overlord/TaskLifecycleTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/overlord/TaskLockConfigTest.java](indexing-service/src/test/java/org/apache/druid/indexing/overlord/TaskLockConfigTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/overlord/TaskQueueConcurrencyTest.java](indexing-service/src/test/java/org/apache/druid/indexing/overlord/TaskQueueConcurrencyTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/overlord/TaskQueueScaleTest.java](indexing-service/src/test/java/org/apache/druid/indexing/overlord/TaskQueueScaleTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/overlord/TaskQueueTest.java](indexing-service/src/test/java/org/apache/druid/indexing/overlord/TaskQueueTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/overlord/TestTaskToolboxFactory.java](indexing-service/src/test/java/org/apache/druid/indexing/overlord/TestTaskToolboxFactory.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/overlord/http/OverlordResourceTest.java](indexing-service/src/test/java/org/apache/druid/indexing/overlord/http/OverlordResourceTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/overlord/http/OverlordTest.java](indexing-service/src/test/java/org/apache/druid/indexing/overlord/http/OverlordTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/seekablestream/SeekableStreamIndexTaskTestBase.java](indexing-service/src/test/java/org/apache/druid/indexing/seekablestream/SeekableStreamIndexTaskTestBase.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/seekablestream/TestSeekableStreamDataSourceMetadata.java](indexing-service/src/test/java/org/apache/druid/indexing/seekablestream/TestSeekableStreamDataSourceMetadata.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/test/TestIndexerMetadataStorageCoordinator.java](indexing-service/src/test/java/org/apache/druid/indexing/test/TestIndexerMetadataStorageCoordinator.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/worker/WorkerTaskManagerTest.java](indexing-service/src/test/java/org/apache/druid/indexing/worker/WorkerTaskManagerTest.java)
- [multi-stage-query/src/main/java/org/apache/druid/msq/indexing/cleaner/DurableStorageCleaner.java](multi-stage-query/src/main/java/org/apache/druid/msq/indexing/cleaner/DurableStorageCleaner.java)
- [multi-stage-query/src/main/java/org/apache/druid/msq/indexing/cleaner/DurableStorageCleanerConfig.java](multi-stage-query/src/main/java/org/apache/druid/msq/indexing/cleaner/DurableStorageCleanerConfig.java)
- [multi-stage-query/src/test/java/org/apache/druid/msq/indexing/DurableStorageCleanerTest.java](multi-stage-query/src/test/java/org/apache/druid/msq/indexing/DurableStorageCleanerTest.java)
- [processing/src/main/java/org/apache/druid/frame/util/DurableStorageUtils.java](processing/src/main/java/org/apache/druid/frame/util/DurableStorageUtils.java)
- [processing/src/main/java/org/apache/druid/utils/CollectionUtils.java](processing/src/main/java/org/apache/druid/utils/CollectionUtils.java)
- [processing/src/test/java/org/apache/druid/error/DruidExceptionMatcher.java](processing/src/test/java/org/apache/druid/error/DruidExceptionMatcher.java)
- [processing/src/test/java/org/apache/druid/frame/util/DurableStorageUtilsTest.java](processing/src/test/java/org/apache/druid/frame/util/DurableStorageUtilsTest.java)
- [processing/src/test/java/org/apache/druid/utils/CollectionUtilsTest.java](processing/src/test/java/org/apache/druid/utils/CollectionUtilsTest.java)
- [server/src/main/java/org/apache/druid/indexing/overlord/IndexerMetadataStorageCoordinator.java](server/src/main/java/org/apache/druid/indexing/overlord/IndexerMetadataStorageCoordinator.java)
- [server/src/main/java/org/apache/druid/indexing/overlord/ObjectMetadata.java](server/src/main/java/org/apache/druid/indexing/overlord/ObjectMetadata.java)
- [server/src/main/java/org/apache/druid/metadata/IndexerSQLMetadataStorageCoordinator.java](server/src/main/java/org/apache/druid/metadata/IndexerSQLMetadataStorageCoordinator.java)
- [server/src/main/java/org/apache/druid/metadata/SegmentsMetadataManager.java](server/src/main/java/org/apache/druid/metadata/SegmentsMetadataManager.java)
- [server/src/main/java/org/apache/druid/metadata/SqlSegmentsMetadataManager.java](server/src/main/java/org/apache/druid/metadata/SqlSegmentsMetadataManager.java)
- [server/src/main/java/org/apache/druid/metadata/SqlSegmentsMetadataQuery.java](server/src/main/java/org/apache/druid/metadata/SqlSegmentsMetadataQuery.java)
- [server/src/main/java/org/apache/druid/segment/realtime/appenderator/TransactionalSegmentPublisher.java](server/src/main/java/org/apache/druid/segment/realtime/appenderator/TransactionalSegmentPublisher.java)
- [server/src/main/java/org/apache/druid/server/http/DataSourcesResource.java](server/src/main/java/org/apache/druid/server/http/DataSourcesResource.java)
- [server/src/test/java/org/apache/druid/metadata/IndexerSQLMetadataStorageCoordinatorTest.java](server/src/test/java/org/apache/druid/metadata/IndexerSQLMetadataStorageCoordinatorTest.java)
- [server/src/test/java/org/apache/druid/metadata/SqlSegmentsMetadataManagerTest.java](server/src/test/java/org/apache/druid/metadata/SqlSegmentsMetadataManagerTest.java)
- [server/src/test/java/org/apache/druid/segment/realtime/appenderator/TransactionalSegmentPublisherTest.java](server/src/test/java/org/apache/druid/segment/realtime/appenderator/TransactionalSegmentPublisherTest.java)
- [server/src/test/java/org/apache/druid/server/coordinator/simulate/TestSegmentsMetadataManager.java](server/src/test/java/org/apache/druid/server/coordinator/simulate/TestSegmentsMetadataManager.java)
- [server/src/test/java/org/apache/druid/server/http/DataSourcesResourceTest.java](server/src/test/java/org/apache/druid/server/http/DataSourcesResourceTest.java)

</details>



## Purpose and Scope

This document describes Druid's task locking and concurrency control mechanisms during data ingestion. It covers how the `TaskLockbox` manages locks on time intervals or individual segments, how segment IDs are allocated with version strings, and how concurrent operations (APPEND and REPLACE) are coordinated through the metadata store.

For information about the overall task execution framework and task types, see [Batch Ingestion](#3.2) and [Streaming Ingestion](#3.3). For multi-stage query (MSQ) task management, see [Multi-Stage Query (MSQ) Ingestion](#3.4).

---

## Task Lifecycle and Locking

Tasks are the fundamental unit of work in Druid's ingestion system. Each task must acquire locks before it can allocate segment IDs or publish segments. The locking system ensures that:
- Multiple tasks can safely ingest data concurrently without conflicts
- Tasks with higher priority can preempt lower priority tasks
- Version strings are consistently assigned to segments
- Concurrent APPEND and REPLACE operations can coexist

### Task Interface

Every task implements the `Task` interface and has the following key properties:
- **Task ID**: Unique identifier
- **Datasource**: The datasource being ingested into
- **Group ID**: Groups related tasks (typically all tasks from one supervisor)
- **Priority**: Used for lock conflict resolution
- **Context**: Additional metadata and configuration

**Sources:** [indexing-service/src/main/java/org/apache/druid/indexing/common/task/Task.java:1-50](), [indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskQueue.java:100-104]()

---

## TaskLockbox Architecture

The `TaskLockbox` class maintains the state of task locks for a single datasource. Each datasource has its own `TaskLockbox` instance managed by the `GlobalTaskLockbox`.

### TaskLockbox Structure

Title: TaskLockbox Internal State and Coordination
```mermaid
graph TB
    TaskLockbox["TaskLockbox<br/>(per datasource)"]
    
    subgraph "Lock State"
        RunningMap["running:<br/>NavigableMap&lt;DateTime, SortedMap&lt;Interval, List&lt;TaskLockPosse&gt;&gt;&gt;"]
        ActiveTasks["activeTasks:<br/>Set&lt;String&gt;<br/>(task IDs that can acquire locks)"]
        AllocatorMap["activeAllocatorIdToTaskIds:<br/>Map&lt;String, Set&lt;String&gt;&gt;"]
    end
    
    subgraph "Lock Hierarchy"
        StartTime["StartTime<br/>(DateTime)"]
        Interval["Interval<br/>(start/end)"]
        TaskLockPosse["TaskLockPosse<br/>(groups tasks with same lock)"]
        TaskLock["TaskLock<br/>(TimeChunkLock or SegmentLock)"]
        TaskIds["TaskIds<br/>(multiple tasks can share lock)"]
    end
    
    TaskLockbox --> RunningMap
    TaskLockbox --> ActiveTasks
    TaskLockbox --> AllocatorMap
    
    RunningMap --> StartTime
    StartTime --> Interval
    Interval --> TaskLockPosse
    TaskLockPosse --> TaskLock
    TaskLockPosse --> TaskIds
    
    TaskStorage["TaskStorage<br/>(MetadataTaskStorage or HeapMemoryTaskStorage)"]
    MetadataCoordinator["IndexerMetadataStorageCoordinator<br/>(IndexerSQLMetadataStorageCoordinator)"]
    
    TaskLockbox --> TaskStorage
    TaskLockbox --> MetadataCoordinator
```

The `running` map uses a nested structure to efficiently find locks by start time and interval:
1. **Outer map (DateTime → SortedMap)**: Keyed by interval start time for efficient range queries.
2. **Middle map (Interval → List)**: Keyed by the full interval.
3. **Inner list (TaskLockPosse)**: Multiple shared locks can exist for the same interval.

**Sources:** [indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskLockbox.java:90-129](), [indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskStorage.java:1-100]()

### Lock Types and Granularities

Druid supports two **lock granularities** (defined in `LockGranularity`):

| Granularity | Description | Use Case |
|-------------|-------------|----------|
| `TIME_CHUNK` | Locks an entire time interval (e.g., a day) | Batch ingestion, compaction |
| `SEGMENT` | Locks a specific segment by partition ID | Streaming ingestion with perfect rollup |

And four **lock types** (defined in `TaskLockType`):

| Lock Type | Exclusivity | Description |
|-----------|-------------|-------------|
| `SHARED` | Multiple tasks can hold | Used for appending segments without conflicts |
| `EXCLUSIVE` | Only one task group | Traditional exclusive lock, prevents any other locks |
| `REPLACE` | Special replace lock | Used by REPLACE operations, generates tombstones |
| `APPEND` | Append-only lock | Used for tasks appending under a REPLACE lock |

**Sources:** [indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskLockbox.java:74-87](), [indexing-service/src/main/java/org/apache/druid/indexing/common/TaskLockType.java:20-50](), [indexing-service/src/main/java/org/apache/druid/indexing/common/LockGranularity.java:20-30]()

### Lock Acquisition Flow

Title: tryLock() Execution Flow
```mermaid
graph TB
    Start["TaskActionClient calls<br/>tryLock()"]
    CheckActive["Check activeTasks.contains(taskId)"]
    CheckCompatible["Check isLockCompatible()"]
    CheckPriority["Check task priority vs existing"]
    
    RevokeExisting["revokeLock() for lower priority"]
    CreatePosse["createOrFindLockPosse()"]
    AssignVersion["Assign version string"]
    PersistLock["taskStorage.addLock()"]
    ReturnLock["Return TaskLock"]
    
    Fail["Return null<br/>(acquisition failed)"]
    
    Start --> CheckActive
    CheckActive -->|No| Fail
    CheckActive -->|Yes| CheckCompatible
    CheckCompatible -->|No| CheckPriority
    CheckCompatible -->|Yes| CreatePosse
    CheckPriority -->|No| Fail
    CheckPriority -->|Yes| RevokeExisting
    RevokeExisting --> CreatePosse
    CreatePosse --> AssignVersion
    AssignVersion --> PersistLock
    PersistLock --> ReturnLock
```

Key methods involved:
- `tryLock()`: Main entry point for lock acquisition. [indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskLockbox.java:344-400]()
- `createOrFindLockPosse()`: Creates a new lock or finds existing compatible one. [indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskLockbox.java:900-950]()
- `isLockCompatible()`: Checks if locks can coexist based on `TaskLockType`. [indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskLockbox.java:1100-1150]()
- `revokeLock()`: Removes locks of lower priority tasks to allow preemption. [indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskLockbox.java:650-700]()

---

## Segment Allocation and Versioning

When a task needs to create a new segment, it must allocate a segment ID through the `IndexerMetadataStorageCoordinator`. This process assigns a unique segment ID with a version string derived from the task's lock.

### Segment Allocation Process

Title: Segment Allocation via TaskAction
```mermaid
graph TB
    Task["Task.run()"]
    Action["SegmentAllocateAction"]
    Lockbox["TaskLockbox.allocatePendingSegment()"]
    SQLCoord["IndexerSQLMetadataStorageCoordinator<br/>.allocatePendingSegments()"]
    
    subgraph "SQL Operations"
        SelectPending["SELECT FROM druid_pendingSegments"]
        InsertPending["INSERT INTO druid_pendingSegments"]
    end
    
    Task --> Action
    Action --> Lockbox
    Lockbox --> SQLCoord
    SQLCoord --> SelectPending
    SelectPending --> InsertPending
```

### Version Assignment

Version strings are assigned when locks are first acquired:
- For `TIME_CHUNK` locks: Version is typically the current timestamp (ISO-8601 format).
- For `SEGMENT` locks: Version matches the existing segment being locked.
- Versions must be consistent within a lock group for atomicity.

**Sources:** [indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskLockbox.java:600-700](), [server/src/main/java/org/apache/druid/metadata/IndexerSQLMetadataStorageCoordinator.java:608-750]()

### Pending Segments Table

Pending segments are temporary metadata records stored in the `druid_pendingSegments` table. These are managed by `IndexerSQLMetadataStorageCoordinator` during the allocation phase.

**Sources:** [server/src/main/java/org/apache/druid/metadata/IndexerSQLMetadataStorageCoordinator.java:146-152](), [server/src/main/java/org/apache/druid/metadata/IndexerSQLMetadataStorageCoordinator.java:608-850]()

---

## Segment Publishing Operations

Once segments are built, tasks publish them to the metadata store via the `IndexerMetadataStorageCoordinator`.

### Publishing Methods

**commitSegments**
- Simple append operation without additional metadata checks. [server/src/main/java/org/apache/druid/metadata/IndexerSQLMetadataStorageCoordinator.java:230-250]()

**commitSegmentsAndMetadata**
- Appends segments with metadata transaction (e.g., Kafka offsets). [server/src/main/java/org/apache/druid/metadata/IndexerSQLMetadataStorageCoordinator.java:315-350]()

**commitReplaceSegments**
- Used by REPLACE operations. This method is responsible for generating tombstones for intervals where no data was produced and upgrading pending segments from concurrent APPEND tasks. [server/src/main/java/org/apache/druid/metadata/IndexerSQLMetadataStorageCoordinator.java:428-500]()

**commitAppendSegments**
- Used when appending under a concurrent REPLACE lock. [server/src/main/java/org/apache/druid/metadata/IndexerSQLMetadataStorageCoordinator.java:550-600]()

---

## Concurrent Operations: APPEND and REPLACE

Druid supports concurrent APPEND and REPLACE operations through segment upgrading and the `druid_upgradeSegments` table.

### Segment Upgrade Mechanism

When a REPLACE task commits segments, it searches for pending segments from APPEND tasks that overlap the replaced interval. It upgrades these pending segments to the new version created by the REPLACE operation.

Title: Segment Upgrade Logic in commitReplaceSegments
```mermaid
graph TB
    CommitReplace["commitReplaceSegments()"]
    FindPending["findPendingSegmentsOverlapping()"]
    Upgrade["upgradePendingSegments()"]
    InsertUpgrade["INSERT INTO druid_upgradeSegments"]
    
    CommitReplace --> FindPending
    FindPending --> Upgrade
    Upgrade --> InsertUpgrade
```

**Sources:** [server/src/main/java/org/apache/druid/metadata/IndexerSQLMetadataStorageCoordinator.java:471-527](), [server/src/test/java/org/apache/druid/metadata/IndexerSQLMetadataStorageCoordinatorTest.java:240-410]()

---

## Lock Revocation and Priority

Tasks with higher priority can revoke locks held by lower priority tasks. This is critical for ensuring that high-priority batch jobs or compaction tasks can proceed even if the cluster is busy with lower-priority tasks.

### Revocation Process

1. **Detection**: Higher priority task attempts to acquire a lock via `tryLock()`.
2. **Revocation**: `TaskLockbox.revokeLock()` marks the existing conflicting lock as revoked.
3. **Notification**: The revoked lock remains in the `TaskLockbox` memory but is marked `revoked=true`.
4. **Task Response**: Tasks are expected to check their lock status periodically and exit if their lock has been revoked.

**Sources:** [indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskLockbox.java:650-750]()

---

## State Synchronization and Recovery

### Startup Synchronization

When the Overlord starts or leadership changes, the `TaskQueue` and `TaskLockbox` sync from storage to restore the cluster's indexing state.

Title: TaskMaster Leadership Transition
```mermaid
graph TB
    TaskMaster["TaskMaster.becomeLeader()"]
    TaskQueue["TaskQueue.start()"]
    GlobalLockbox["GlobalTaskLockbox.syncFromStorage()"]
    TaskStorage["TaskStorage.getActiveTasks()"]
    
    TaskMaster --> TaskQueue
    TaskQueue --> GlobalLockbox
    GlobalLockbox --> TaskStorage
```

**Sources:** [indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskQueue.java:220-280](), [indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskLockbox.java:161-267]()

---

## Key Classes and Interfaces

| Class | Purpose | Location |
|-------|---------|----------|
| `TaskLockbox` | Maintains task lock state for a single datasource | [indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskLockbox.java:88-100]() |
| `TaskQueue` | Manages the submission and FIFO delivery of tasks to the TaskRunner | [indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskQueue.java:108-120]() |
| `IndexerSQLMetadataStorageCoordinator` | Handles segment metadata, pending segments, and publishing | [server/src/main/java/org/apache/druid/metadata/IndexerSQLMetadataStorageCoordinator.java:102-120]() |
| `TaskLock` | Represents a granted lock on an interval or segment | [indexing-service/src/main/java/org/apache/druid/indexing/common/TaskLock.java:1-50]() |
| `OverlordResource` | REST API for task submission and status queries | [indexing-service/src/main/java/org/apache/druid/indexing/overlord/http/OverlordResource.java:108-120]() |

**Sources:** File paths listed in the table above.

---

# Page: Batch Ingestion

# Batch Ingestion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/configuration/index.md](docs/configuration/index.md)
- [docs/development/extensions-core/avro.md](docs/development/extensions-core/avro.md)
- [docs/development/extensions-core/google.md](docs/development/extensions-core/google.md)
- [docs/development/extensions-core/hdfs.md](docs/development/extensions-core/hdfs.md)
- [docs/development/extensions-core/orc.md](docs/development/extensions-core/orc.md)
- [docs/ingestion/data-formats.md](docs/ingestion/data-formats.md)
- [docs/ingestion/hadoop.md](docs/ingestion/hadoop.md)
- [docs/ingestion/index.md](docs/ingestion/index.md)
- [docs/ingestion/ingestion-spec.md](docs/ingestion/ingestion-spec.md)
- [docs/ingestion/native-batch.md](docs/ingestion/native-batch.md)
- [docs/ingestion/schema-design.md](docs/ingestion/schema-design.md)
- [docs/ingestion/tasks.md](docs/ingestion/tasks.md)
- [docs/operations/basic-cluster-tuning.md](docs/operations/basic-cluster-tuning.md)
- [docs/operations/clean-metadata-store.md](docs/operations/clean-metadata-store.md)
- [docs/operations/metrics.md](docs/operations/metrics.md)
- [docs/querying/aggregations.md](docs/querying/aggregations.md)
- [docs/querying/dimensionspecs.md](docs/querying/dimensionspecs.md)
- [docs/querying/filters.md](docs/querying/filters.md)
- [docs/querying/nested-columns.md](docs/querying/nested-columns.md)
- [docs/release-info/migr-ansi-sql-null.md](docs/release-info/migr-ansi-sql-null.md)
- [docs/release-info/migr-mvd-array.md](docs/release-info/migr-mvd-array.md)
- [docs/release-info/migration-guide.md](docs/release-info/migration-guide.md)
- [docs/tutorials/tutorial-kerberos-hadoop.md](docs/tutorials/tutorial-kerberos-hadoop.md)
- [docs/tutorials/tutorial-sql-null.md](docs/tutorials/tutorial-sql-null.md)
- [embedded-tests/src/test/java/org/apache/druid/testing/embedded/compact/CompactionTaskTest.java](embedded-tests/src/test/java/org/apache/druid/testing/embedded/compact/CompactionTaskTest.java)
- [extensions-core/avro-extensions/src/main/java/org/apache/druid/data/input/avro/SchemaRegistryBasedAvroBytesDecoder.java](extensions-core/avro-extensions/src/main/java/org/apache/druid/data/input/avro/SchemaRegistryBasedAvroBytesDecoder.java)
- [extensions-core/avro-extensions/src/test/java/org/apache/druid/data/input/avro/AvroOCFReaderTest.java](extensions-core/avro-extensions/src/test/java/org/apache/druid/data/input/avro/AvroOCFReaderTest.java)
- [extensions-core/avro-extensions/src/test/java/org/apache/druid/data/input/avro/SchemaRegistryBasedAvroBytesDecoderTest.java](extensions-core/avro-extensions/src/test/java/org/apache/druid/data/input/avro/SchemaRegistryBasedAvroBytesDecoderTest.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/TaskStorageDirTracker.java](indexing-service/src/main/java/org/apache/druid/indexing/common/TaskStorageDirTracker.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/task/AbstractBatchIndexTask.java](indexing-service/src/main/java/org/apache/druid/indexing/common/task/AbstractBatchIndexTask.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/task/CompactionTask.java](indexing-service/src/main/java/org/apache/druid/indexing/common/task/CompactionTask.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/task/IndexTask.java](indexing-service/src/main/java/org/apache/druid/indexing/common/task/IndexTask.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/task/batch/parallel/ParallelIndexSupervisorTask.java](indexing-service/src/main/java/org/apache/druid/indexing/common/task/batch/parallel/ParallelIndexSupervisorTask.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/task/batch/parallel/ParallelIndexTuningConfig.java](indexing-service/src/main/java/org/apache/druid/indexing/common/task/batch/parallel/ParallelIndexTuningConfig.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/task/batch/parallel/PartialSegmentGenerateTask.java](indexing-service/src/main/java/org/apache/druid/indexing/common/task/batch/parallel/PartialSegmentGenerateTask.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/task/batch/parallel/SinglePhaseSubTask.java](indexing-service/src/main/java/org/apache/druid/indexing/common/task/batch/parallel/SinglePhaseSubTask.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/overlord/BaseRestorableTaskRunner.java](indexing-service/src/main/java/org/apache/druid/indexing/overlord/BaseRestorableTaskRunner.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/overlord/ForkingTaskRunner.java](indexing-service/src/main/java/org/apache/druid/indexing/overlord/ForkingTaskRunner.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/overlord/ForkingTaskRunnerFactory.java](indexing-service/src/main/java/org/apache/druid/indexing/overlord/ForkingTaskRunnerFactory.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/overlord/SingleTaskBackgroundRunner.java](indexing-service/src/main/java/org/apache/druid/indexing/overlord/SingleTaskBackgroundRunner.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskRunner.java](indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskRunner.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/TaskStorageDirTrackerTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/TaskStorageDirTrackerTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/task/CompactionTaskParallelRunTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/task/CompactionTaskParallelRunTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/task/CompactionTaskTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/task/CompactionTaskTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/task/IndexTaskTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/task/IndexTaskTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/task/IngestionTestBase.java](indexing-service/src/test/java/org/apache/druid/indexing/common/task/IngestionTestBase.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/task/TaskSerdeTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/task/TaskSerdeTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/AbstractMultiPhaseParallelIndexingTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/AbstractMultiPhaseParallelIndexingTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/AbstractParallelIndexSupervisorTaskTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/AbstractParallelIndexSupervisorTaskTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/HashPartitionMultiPhaseParallelIndexingTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/HashPartitionMultiPhaseParallelIndexingTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/MultiPhaseParallelIndexingRowStatsTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/MultiPhaseParallelIndexingRowStatsTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/ParallelIndexSupervisorTaskKillTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/ParallelIndexSupervisorTaskKillTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/ParallelIndexSupervisorTaskResourceTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/ParallelIndexSupervisorTaskResourceTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/ParallelIndexSupervisorTaskSerdeTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/ParallelIndexSupervisorTaskSerdeTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/ParallelIndexSupervisorTaskTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/ParallelIndexSupervisorTaskTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/ParallelIndexTuningConfigTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/ParallelIndexTuningConfigTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/RangePartitionMultiPhaseParallelIndexingTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/RangePartitionMultiPhaseParallelIndexingTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/SinglePhaseParallelIndexingTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/SinglePhaseParallelIndexingTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/overlord/ForkingTaskRunnerTest.java](indexing-service/src/test/java/org/apache/druid/indexing/overlord/ForkingTaskRunnerTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/overlord/TestTaskRunner.java](indexing-service/src/test/java/org/apache/druid/indexing/overlord/TestTaskRunner.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/overlord/ThreadingTaskRunnerTest.java](indexing-service/src/test/java/org/apache/druid/indexing/overlord/ThreadingTaskRunnerTest.java)
- [licenses/bin/oshi.MIT](licenses/bin/oshi.MIT)
- [processing/src/main/java/org/apache/druid/java/util/metrics/NoopOshiSysMonitor.java](processing/src/main/java/org/apache/druid/java/util/metrics/NoopOshiSysMonitor.java)
- [processing/src/main/java/org/apache/druid/java/util/metrics/OshiSysMonitor.java](processing/src/main/java/org/apache/druid/java/util/metrics/OshiSysMonitor.java)
- [processing/src/main/java/org/apache/druid/java/util/metrics/OshiSysMonitorConfig.java](processing/src/main/java/org/apache/druid/java/util/metrics/OshiSysMonitorConfig.java)
- [processing/src/main/java/org/apache/druid/java/util/metrics/SysMonitor.java](processing/src/main/java/org/apache/druid/java/util/metrics/SysMonitor.java)
- [processing/src/main/java/org/apache/druid/query/aggregation/ExpressionLambdaAggregator.java](processing/src/main/java/org/apache/druid/query/aggregation/ExpressionLambdaAggregator.java)
- [processing/src/main/java/org/apache/druid/query/aggregation/ExpressionLambdaAggregatorFactory.java](processing/src/main/java/org/apache/druid/query/aggregation/ExpressionLambdaAggregatorFactory.java)
- [processing/src/main/java/org/apache/druid/query/aggregation/ExpressionLambdaBufferAggregator.java](processing/src/main/java/org/apache/druid/query/aggregation/ExpressionLambdaBufferAggregator.java)
- [processing/src/test/java/org/apache/druid/java/util/metrics/NoopOshiSysMonitorTest.java](processing/src/test/java/org/apache/druid/java/util/metrics/NoopOshiSysMonitorTest.java)
- [processing/src/test/java/org/apache/druid/java/util/metrics/OshiSysMonitorTest.java](processing/src/test/java/org/apache/druid/java/util/metrics/OshiSysMonitorTest.java)
- [processing/src/test/java/org/apache/druid/query/aggregation/ExpressionLambdaAggregationTest.java](processing/src/test/java/org/apache/druid/query/aggregation/ExpressionLambdaAggregationTest.java)
- [processing/src/test/java/org/apache/druid/query/aggregation/ExpressionLambdaAggregatorFactoryTest.java](processing/src/test/java/org/apache/druid/query/aggregation/ExpressionLambdaAggregatorFactoryTest.java)
- [server/src/main/java/org/apache/druid/server/coordinator/duty/KillUnusedSegments.java](server/src/main/java/org/apache/druid/server/coordinator/duty/KillUnusedSegments.java)
- [server/src/main/java/org/apache/druid/server/metrics/MetricsModule.java](server/src/main/java/org/apache/druid/server/metrics/MetricsModule.java)
- [server/src/test/java/org/apache/druid/server/coordinator/DruidCoordinatorConfigTest.java](server/src/test/java/org/apache/druid/server/coordinator/DruidCoordinatorConfigTest.java)
- [server/src/test/java/org/apache/druid/server/coordinator/duty/KillUnusedSegmentsTest.java](server/src/test/java/org/apache/druid/server/coordinator/duty/KillUnusedSegmentsTest.java)
- [server/src/test/java/org/apache/druid/server/metrics/MetricsModuleTest.java](server/src/test/java/org/apache/druid/server/metrics/MetricsModuleTest.java)
- [website/.spelling](website/.spelling)
- [website/sidebars.json](website/sidebars.json)

</details>



Batch ingestion in Apache Druid is the process of loading data from static sources in discrete jobs. This page explains the JSON-based native batch ingestion mechanisms, including the architecture of parallel indexing, configuration specifications, and the internal task lifecycle.

## Overview of Batch Ingestion

Batch ingestion transforms static files into Druid segments. The system supports two primary task types for native batch:
*   **Parallel task indexing (`index_parallel`)**: A supervisor task orchestrates multiple worker tasks to process data in parallel. This is the recommended method for production [docs/ingestion/native-batch.md:31-32]().
*   **Simple task indexing (`index`)**: A single-threaded task suitable for small datasets or development [docs/ingestion/native-batch.md:33-33]().

### Data Flow and Code Entity Mapping

The following diagram maps the logical flow of a batch job to the core Java classes responsible for execution.

Title: Batch Ingestion Execution Flow
```mermaid
flowchart TB
    subgraph "Submission Space"
        JSON["Ingestion Spec (JSON)"] -- "POST /druid/indexer/v1/task" --> Overlord["Overlord Service"]
    end

    subgraph "Supervisor Space (MiddleManager/Indexer)"
        Supervisor["ParallelIndexSupervisorTask"]
        Runner["ParallelIndexTaskRunner"]
    end

    subgraph "Worker Space"
        Worker["SubTask (e.g., SinglePhaseSubTask)"]
        Appenderator["BatchAppenderatorDriver"]
        Merger["IndexMergerV9"]
    end

    subgraph "Storage Space"
        DeepStorage["Deep Storage (S3/HDFS)"]
        Metadata["Metadata Store (MySQL/PostgreSQL)"]
    end

    Overlord -- "Spawns" --> Supervisor
    Supervisor -- "Uses" --> Runner
    Runner -- "Submits Worker Tasks" --> Overlord
    Overlord -- "Runs" --> Worker
    Worker -- "Uses" --> Appenderator
    Appenderator -- "Uses" --> Merger
    Merger -- "Uploads" --> DeepStorage
    Worker -- "Reports Status" --> Supervisor
    Supervisor -- "Publishes" --> Metadata
```

Sources: [indexing-service/src/main/java/org/apache/druid/indexing/common/task/batch/parallel/ParallelIndexSupervisorTask.java:137-140](), [indexing-service/src/main/java/org/apache/druid/indexing/common/task/IndexTask.java:88-91](), [docs/ingestion/native-batch.md:55-60]()

## Parallel Indexing Architecture

The `index_parallel` task type implements a supervisor-worker pattern. The `ParallelIndexSupervisorTask` acts as a controller that manages the lifecycle of worker subtasks [indexing-service/src/main/java/org/apache/druid/indexing/common/task/batch/parallel/ParallelIndexSupervisorTask.java:131-136]().

### Supervisor Lifecycle
1.  **Split Phase**: The supervisor uses an `InputSource` (e.g., `S3InputSource`) to determine how to split data into portions [docs/ingestion/native-batch.md:55-56]().
2.  **Worker Dispatch**: It submits worker tasks to the Overlord. The number of concurrent workers is capped by `maxNumConcurrentSubTasks` in the `tuningConfig` [docs/ingestion/native-batch.md:93-94]().
3.  **Monitoring**: The supervisor periodically polls the Overlord for subtask status via the `OverlordClient` [indexing-service/src/main/java/org/apache/druid/indexing/common/task/batch/parallel/ParallelIndexSupervisorTask.java:71-72]().
4.  **Publishing**: Once all worker tasks successfully process their portions, the supervisor reports the resulting segment list and performs a transactional publish to the metadata store [docs/ingestion/native-batch.md:58-60]().

### Partitioning Strategies

The behavior of parallel indexing depends on the `partitionsSpec` defined in the `tuningConfig` [docs/ingestion/native-batch.md:62-62]().

| Partition Type | Class | Description | Rollup Type |
| :--- | :--- | :--- | :--- |
| **Dynamic** | `DynamicPartitionsSpec` | Segments are created based on row counts as data is read. | Best-effort |
| **Hashed** | `HashedPartitionsSpec` | Data is shuffled and partitioned based on a hash of dimensions. | Perfect Rollup |
| **Range** | `DimensionRangePartitionsSpec` | Data is shuffled and partitioned based on value ranges of dimensions. | Perfect Rollup |

Sources: [indexing-service/src/main/java/org/apache/druid/indexing/common/task/IndexTask.java:44-46](), [docs/ingestion/native-batch.md:323-330](), [indexing-service/src/main/java/org/apache/druid/indexing/common/task/batch/parallel/ParallelIndexSupervisorTask.java:42-44]()

## Ingestion Specification Reference

A native batch ingestion spec consists of three main components: `dataSchema`, `ioConfig`, and `tuningConfig` [docs/ingestion/ingestion-spec.md:29-36]().

### `dataSchema`
Defines the structure and schema of the data to be ingested [docs/ingestion/ingestion-spec.md:106-112]().
*   **`timestampSpec`**: Identifies the primary time column (stored as `__time`). Supported formats include `iso`, `posix`, `millis`, and `auto` [docs/ingestion/ingestion-spec.md:178-179]().
*   **`dimensionsSpec`**: Defines the set of columns to be stored as dimensions [docs/ingestion/ingestion-spec.md:123-129]().
*   **`metricsSpec`**: Defines aggregators (e.g., `count`, `doubleSum`) used during rollup [docs/ingestion/ingestion-spec.md:130-134]().
*   **`granularitySpec`**: Controls `segmentGranularity` (time chunk size for segments) and `queryGranularity` [docs/ingestion/ingestion-spec.md:135-141]().

### `ioConfig`
Configures the connection to the source system and data parsing [docs/ingestion/ingestion-spec.md:33-34]().
*   **`inputSource`**: The location of the data (e.g., `local`, `s3`, `google`, `hdfs`) [docs/ingestion/ingestion-spec.md:72-76]().
*   **`inputFormat`**: The format of the data (e.g., `json`, `csv`, `parquet`, `avro`). Supports `flattenSpec` for nested data [docs/ingestion/ingestion-spec.md:77-85]().
*   **`appendToExisting`**: If true, the task appends new segments. If false (default), it replaces existing data in the intervals [docs/ingestion/native-batch.md:98-99]().

### `tuningConfig`
Controls performance, resource allocation, and indexing behavior [docs/ingestion/ingestion-spec.md:35-36]().
*   **`maxRowsInMemory`**: Maximum rows to accumulate in memory before persisting to local disk [docs/ingestion/native-batch.md:256-256]().
*   **`maxNumConcurrentSubTasks`**: Limits the number of concurrent worker tasks for `index_parallel` [docs/ingestion/native-batch.md:93-94]().

Sources: [docs/ingestion/ingestion-spec.md:29-92](), [docs/ingestion/native-batch.md:134-216]()

## Internal Implementation Details

### The Abstract Batch Index Task Hierarchy
Both `IndexTask` and `ParallelIndexSupervisorTask` extend `AbstractBatchIndexTask`, which provides shared logic for segment allocation, locking, and task reports [indexing-service/src/main/java/org/apache/druid/indexing/common/task/AbstractBatchIndexTask.java:115-116]().

Title: Batch Task Class Hierarchy
```mermaid
classDiagram
    class Task {
        <<interface>>
        +getType()
        +run(TaskToolbox)
    }
    class AbstractTask {
        +getId()
        +getDataSource()
    }
    class AbstractBatchIndexTask {
        +determineLockGranularityAndTryLock()
        +findInputSegments()
    }
    class IndexTask {
        +runTask(TaskToolbox)
    }
    class ParallelIndexSupervisorTask {
        +createRunner()
    }
    class CompactionTask {
        +run(TaskToolbox)
    }

    Task <|.. AbstractTask
    AbstractTask <|-- AbstractBatchIndexTask
    AbstractBatchIndexTask <|-- IndexTask
    AbstractBatchIndexTask <|-- ParallelIndexSupervisorTask
    AbstractBatchIndexTask <|-- CompactionTask
```

Sources: [indexing-service/src/main/java/org/apache/druid/indexing/common/task/AbstractBatchIndexTask.java:115-116](), [indexing-service/src/main/java/org/apache/druid/indexing/common/task/IndexTask.java:130-130](), [indexing-service/src/main/java/org/apache/druid/indexing/common/task/batch/parallel/ParallelIndexSupervisorTask.java:137-138](), [indexing-service/src/main/java/org/apache/druid/indexing/common/task/CompactionTask.java:143-143]()

### Compaction as a Batch Task
`CompactionTask` is a specialized batch task used to optimize segment storage by merging or re-partitioning existing segments [indexing-service/src/main/java/org/apache/druid/indexing/common/task/CompactionTask.java:143-149](). It acts as a wrapper that can generate and execute `IndexTask` or `ParallelIndexSupervisorTask` sub-instances depending on the input size and configuration [indexing-service/src/main/java/org/apache/druid/indexing/common/task/CompactionTask.java:149-150]().

### Handling Replace Operations and Tombstones
When performing a `REPLACE` operation (where `appendToExisting` is false), Druid must ensure that any intervals in the `granularitySpec` that no longer have data are cleared. This is achieved using "tombstones" — special segment markers that shadow older data [docs/ingestion/native-batch.md:102-104](). The `TombstoneHelper` class is utilized by indexing tasks to identify these intervals and generate the appropriate markers [indexing-service/src/main/java/org/apache/druid/indexing/common/task/IndexTask.java:53-53]().

Sources: [indexing-service/src/main/java/org/apache/druid/indexing/common/task/CompactionTask.java:143-150](), [indexing-service/src/main/java/org/apache/druid/indexing/common/task/IndexTask.java:53-53](), [docs/ingestion/native-batch.md:102-108]()

---

# Page: Streaming Ingestion

# Streaming Ingestion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/src/test/java/org/apache/druid/benchmark/ProtobufInputFormatBenchmark.java](benchmarks/src/test/java/org/apache/druid/benchmark/ProtobufInputFormatBenchmark.java)
- [docs/api-reference/supervisor-api.md](docs/api-reference/supervisor-api.md)
- [docs/ingestion/kafka-ingestion.md](docs/ingestion/kafka-ingestion.md)
- [docs/ingestion/kinesis-ingestion.md](docs/ingestion/kinesis-ingestion.md)
- [docs/ingestion/supervisor.md](docs/ingestion/supervisor.md)
- [embedded-tests/src/test/java/org/apache/druid/testing/embedded/indexing/autoscaler/CostBasedAutoScalerIntegrationTest.java](embedded-tests/src/test/java/org/apache/druid/testing/embedded/indexing/autoscaler/CostBasedAutoScalerIntegrationTest.java)
- [extensions-contrib/rabbit-stream-indexing-service/src/main/java/org/apache/druid/indexing/rabbitstream/RabbitStreamIndexTask.java](extensions-contrib/rabbit-stream-indexing-service/src/main/java/org/apache/druid/indexing/rabbitstream/RabbitStreamIndexTask.java)
- [extensions-core/kafka-extraction-namespace/src/main/java/org/apache/druid/query/lookup/KafkaLookupExtractorFactory.java](extensions-core/kafka-extraction-namespace/src/main/java/org/apache/druid/query/lookup/KafkaLookupExtractorFactory.java)
- [extensions-core/kafka-extraction-namespace/src/test/java/org/apache/druid/query/lookup/TestKafkaExtractionCluster.java](extensions-core/kafka-extraction-namespace/src/test/java/org/apache/druid/query/lookup/TestKafkaExtractionCluster.java)
- [extensions-core/kafka-indexing-service/src/main/java/org/apache/druid/data/input/kafkainput/KafkaInputFormat.java](extensions-core/kafka-indexing-service/src/main/java/org/apache/druid/data/input/kafkainput/KafkaInputFormat.java)
- [extensions-core/kafka-indexing-service/src/main/java/org/apache/druid/data/input/kafkainput/KafkaInputReader.java](extensions-core/kafka-indexing-service/src/main/java/org/apache/druid/data/input/kafkainput/KafkaInputReader.java)
- [extensions-core/kafka-indexing-service/src/main/java/org/apache/druid/indexing/kafka/KafkaConsumerConfigs.java](extensions-core/kafka-indexing-service/src/main/java/org/apache/druid/indexing/kafka/KafkaConsumerConfigs.java)
- [extensions-core/kafka-indexing-service/src/main/java/org/apache/druid/indexing/kafka/KafkaIndexTask.java](extensions-core/kafka-indexing-service/src/main/java/org/apache/druid/indexing/kafka/KafkaIndexTask.java)
- [extensions-core/kafka-indexing-service/src/main/java/org/apache/druid/indexing/kafka/KafkaIndexTaskModule.java](extensions-core/kafka-indexing-service/src/main/java/org/apache/druid/indexing/kafka/KafkaIndexTaskModule.java)
- [extensions-core/kafka-indexing-service/src/main/java/org/apache/druid/indexing/kafka/KafkaRecordSupplier.java](extensions-core/kafka-indexing-service/src/main/java/org/apache/druid/indexing/kafka/KafkaRecordSupplier.java)
- [extensions-core/kafka-indexing-service/src/main/java/org/apache/druid/indexing/kafka/KafkaSamplerSpec.java](extensions-core/kafka-indexing-service/src/main/java/org/apache/druid/indexing/kafka/KafkaSamplerSpec.java)
- [extensions-core/kafka-indexing-service/src/main/java/org/apache/druid/indexing/kafka/supervisor/KafkaSupervisor.java](extensions-core/kafka-indexing-service/src/main/java/org/apache/druid/indexing/kafka/supervisor/KafkaSupervisor.java)
- [extensions-core/kafka-indexing-service/src/main/java/org/apache/druid/indexing/kafka/supervisor/KafkaSupervisorIOConfig.java](extensions-core/kafka-indexing-service/src/main/java/org/apache/druid/indexing/kafka/supervisor/KafkaSupervisorIOConfig.java)
- [extensions-core/kafka-indexing-service/src/main/java/org/apache/druid/indexing/kafka/supervisor/KafkaSupervisorSpec.java](extensions-core/kafka-indexing-service/src/main/java/org/apache/druid/indexing/kafka/supervisor/KafkaSupervisorSpec.java)
- [extensions-core/kafka-indexing-service/src/main/java/org/apache/druid/indexing/kafka/supervisor/KafkaSupervisorTuningConfig.java](extensions-core/kafka-indexing-service/src/main/java/org/apache/druid/indexing/kafka/supervisor/KafkaSupervisorTuningConfig.java)
- [extensions-core/kafka-indexing-service/src/test/java/org/apache/druid/data/input/kafkainput/KafkaInputFormatTest.java](extensions-core/kafka-indexing-service/src/test/java/org/apache/druid/data/input/kafkainput/KafkaInputFormatTest.java)
- [extensions-core/kafka-indexing-service/src/test/java/org/apache/druid/data/input/kafkainput/KafkaStringHeaderFormatTest.java](extensions-core/kafka-indexing-service/src/test/java/org/apache/druid/data/input/kafkainput/KafkaStringHeaderFormatTest.java)
- [extensions-core/kafka-indexing-service/src/test/java/org/apache/druid/indexing/kafka/KafkaIndexTaskTest.java](extensions-core/kafka-indexing-service/src/test/java/org/apache/druid/indexing/kafka/KafkaIndexTaskTest.java)
- [extensions-core/kafka-indexing-service/src/test/java/org/apache/druid/indexing/kafka/KafkaIndexTaskTuningConfigTest.java](extensions-core/kafka-indexing-service/src/test/java/org/apache/druid/indexing/kafka/KafkaIndexTaskTuningConfigTest.java)
- [extensions-core/kafka-indexing-service/src/test/java/org/apache/druid/indexing/kafka/KafkaRecordSupplierTest.java](extensions-core/kafka-indexing-service/src/test/java/org/apache/druid/indexing/kafka/KafkaRecordSupplierTest.java)
- [extensions-core/kafka-indexing-service/src/test/java/org/apache/druid/indexing/kafka/KafkaSamplerSpecTest.java](extensions-core/kafka-indexing-service/src/test/java/org/apache/druid/indexing/kafka/KafkaSamplerSpecTest.java)
- [extensions-core/kafka-indexing-service/src/test/java/org/apache/druid/indexing/kafka/simulate/KafkaResource.java](extensions-core/kafka-indexing-service/src/test/java/org/apache/druid/indexing/kafka/simulate/KafkaResource.java)
- [extensions-core/kafka-indexing-service/src/test/java/org/apache/druid/indexing/kafka/supervisor/KafkaSupervisorIOConfigTest.java](extensions-core/kafka-indexing-service/src/test/java/org/apache/druid/indexing/kafka/supervisor/KafkaSupervisorIOConfigTest.java)
- [extensions-core/kafka-indexing-service/src/test/java/org/apache/druid/indexing/kafka/supervisor/KafkaSupervisorSpecTest.java](extensions-core/kafka-indexing-service/src/test/java/org/apache/druid/indexing/kafka/supervisor/KafkaSupervisorSpecTest.java)
- [extensions-core/kafka-indexing-service/src/test/java/org/apache/druid/indexing/kafka/supervisor/KafkaSupervisorTest.java](extensions-core/kafka-indexing-service/src/test/java/org/apache/druid/indexing/kafka/supervisor/KafkaSupervisorTest.java)
- [extensions-core/kafka-indexing-service/src/test/java/org/apache/druid/indexing/kafka/supervisor/KafkaSupervisorTuningConfigTest.java](extensions-core/kafka-indexing-service/src/test/java/org/apache/druid/indexing/kafka/supervisor/KafkaSupervisorTuningConfigTest.java)
- [extensions-core/kinesis-indexing-service/src/main/java/org/apache/druid/indexing/kinesis/KinesisIndexTask.java](extensions-core/kinesis-indexing-service/src/main/java/org/apache/druid/indexing/kinesis/KinesisIndexTask.java)
- [extensions-core/kinesis-indexing-service/src/main/java/org/apache/druid/indexing/kinesis/KinesisIndexTaskRunner.java](extensions-core/kinesis-indexing-service/src/main/java/org/apache/druid/indexing/kinesis/KinesisIndexTaskRunner.java)
- [extensions-core/kinesis-indexing-service/src/main/java/org/apache/druid/indexing/kinesis/KinesisIndexingServiceModule.java](extensions-core/kinesis-indexing-service/src/main/java/org/apache/druid/indexing/kinesis/KinesisIndexingServiceModule.java)
- [extensions-core/kinesis-indexing-service/src/main/java/org/apache/druid/indexing/kinesis/KinesisRecordSupplier.java](extensions-core/kinesis-indexing-service/src/main/java/org/apache/druid/indexing/kinesis/KinesisRecordSupplier.java)
- [extensions-core/kinesis-indexing-service/src/main/java/org/apache/druid/indexing/kinesis/KinesisSamplerSpec.java](extensions-core/kinesis-indexing-service/src/main/java/org/apache/druid/indexing/kinesis/KinesisSamplerSpec.java)
- [extensions-core/kinesis-indexing-service/src/main/java/org/apache/druid/indexing/kinesis/supervisor/KinesisSupervisor.java](extensions-core/kinesis-indexing-service/src/main/java/org/apache/druid/indexing/kinesis/supervisor/KinesisSupervisor.java)
- [extensions-core/kinesis-indexing-service/src/main/java/org/apache/druid/indexing/kinesis/supervisor/KinesisSupervisorIOConfig.java](extensions-core/kinesis-indexing-service/src/main/java/org/apache/druid/indexing/kinesis/supervisor/KinesisSupervisorIOConfig.java)
- [extensions-core/kinesis-indexing-service/src/main/java/org/apache/druid/indexing/kinesis/supervisor/KinesisSupervisorSpec.java](extensions-core/kinesis-indexing-service/src/main/java/org/apache/druid/indexing/kinesis/supervisor/KinesisSupervisorSpec.java)
- [extensions-core/kinesis-indexing-service/src/main/java/org/apache/druid/indexing/kinesis/supervisor/KinesisSupervisorTuningConfig.java](extensions-core/kinesis-indexing-service/src/main/java/org/apache/druid/indexing/kinesis/supervisor/KinesisSupervisorTuningConfig.java)
- [extensions-core/kinesis-indexing-service/src/test/java/org/apache/druid/indexing/kinesis/KinesisIndexTaskSerdeTest.java](extensions-core/kinesis-indexing-service/src/test/java/org/apache/druid/indexing/kinesis/KinesisIndexTaskSerdeTest.java)
- [extensions-core/kinesis-indexing-service/src/test/java/org/apache/druid/indexing/kinesis/KinesisIndexTaskTest.java](extensions-core/kinesis-indexing-service/src/test/java/org/apache/druid/indexing/kinesis/KinesisIndexTaskTest.java)
- [extensions-core/kinesis-indexing-service/src/test/java/org/apache/druid/indexing/kinesis/KinesisIndexTaskTuningConfigTest.java](extensions-core/kinesis-indexing-service/src/test/java/org/apache/druid/indexing/kinesis/KinesisIndexTaskTuningConfigTest.java)
- [extensions-core/kinesis-indexing-service/src/test/java/org/apache/druid/indexing/kinesis/KinesisRecordSupplierTest.java](extensions-core/kinesis-indexing-service/src/test/java/org/apache/druid/indexing/kinesis/KinesisRecordSupplierTest.java)
- [extensions-core/kinesis-indexing-service/src/test/java/org/apache/druid/indexing/kinesis/KinesisSamplerSpecTest.java](extensions-core/kinesis-indexing-service/src/test/java/org/apache/druid/indexing/kinesis/KinesisSamplerSpecTest.java)
- [extensions-core/kinesis-indexing-service/src/test/java/org/apache/druid/indexing/kinesis/supervisor/KinesisSupervisorTest.java](extensions-core/kinesis-indexing-service/src/test/java/org/apache/druid/indexing/kinesis/supervisor/KinesisSupervisorTest.java)
- [extensions-core/kinesis-indexing-service/src/test/java/org/apache/druid/indexing/kinesis/supervisor/KinesisSupervisorTuningConfigTest.java](extensions-core/kinesis-indexing-service/src/test/java/org/apache/druid/indexing/kinesis/supervisor/KinesisSupervisorTuningConfigTest.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/overlord/supervisor/SupervisorManager.java](indexing-service/src/main/java/org/apache/druid/indexing/overlord/supervisor/SupervisorManager.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/overlord/supervisor/SupervisorResource.java](indexing-service/src/main/java/org/apache/druid/indexing/overlord/supervisor/SupervisorResource.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/SeekableStreamIndexTask.java](indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/SeekableStreamIndexTask.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/SeekableStreamIndexTaskRunner.java](indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/SeekableStreamIndexTaskRunner.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/SettableByteEntityReader.java](indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/SettableByteEntityReader.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/common/RecordSupplier.java](indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/common/RecordSupplier.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/supervisor/SeekableStreamSupervisor.java](indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/supervisor/SeekableStreamSupervisor.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/supervisor/SeekableStreamSupervisorIOConfig.java](indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/supervisor/SeekableStreamSupervisorIOConfig.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/supervisor/SeekableStreamSupervisorSpec.java](indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/supervisor/SeekableStreamSupervisorSpec.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/supervisor/SeekableStreamSupervisorTuningConfig.java](indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/supervisor/SeekableStreamSupervisorTuningConfig.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/supervisor/autoscaler/AutoScalerConfig.java](indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/supervisor/autoscaler/AutoScalerConfig.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/supervisor/autoscaler/CostBasedAutoScaler.java](indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/supervisor/autoscaler/CostBasedAutoScaler.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/supervisor/autoscaler/CostBasedAutoScalerConfig.java](indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/supervisor/autoscaler/CostBasedAutoScalerConfig.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/supervisor/autoscaler/CostResult.java](indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/supervisor/autoscaler/CostResult.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/supervisor/autoscaler/LagBasedAutoScaler.java](indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/supervisor/autoscaler/LagBasedAutoScaler.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/supervisor/autoscaler/LagBasedAutoScalerConfig.java](indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/supervisor/autoscaler/LagBasedAutoScalerConfig.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/supervisor/autoscaler/WeightedCostFunction.java](indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/supervisor/autoscaler/WeightedCostFunction.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/TestUtils.java](indexing-service/src/test/java/org/apache/druid/indexing/common/TestUtils.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/overlord/http/security/OverlordSecurityResourceFilterTest.java](indexing-service/src/test/java/org/apache/druid/indexing/overlord/http/security/OverlordSecurityResourceFilterTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/overlord/supervisor/SupervisorManagerTest.java](indexing-service/src/test/java/org/apache/druid/indexing/overlord/supervisor/SupervisorManagerTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/overlord/supervisor/SupervisorResourceTest.java](indexing-service/src/test/java/org/apache/druid/indexing/overlord/supervisor/SupervisorResourceTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/overlord/supervisor/autoscaler/LagBasedAutoScalerConfigTest.java](indexing-service/src/test/java/org/apache/druid/indexing/overlord/supervisor/autoscaler/LagBasedAutoScalerConfigTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/seekablestream/SeekableStreamIndexTaskRunnerAuthTest.java](indexing-service/src/test/java/org/apache/druid/indexing/seekablestream/SeekableStreamIndexTaskRunnerAuthTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/seekablestream/supervisor/SeekableStreamSupervisorIOConfigTest.java](indexing-service/src/test/java/org/apache/druid/indexing/seekablestream/supervisor/SeekableStreamSupervisorIOConfigTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/seekablestream/supervisor/SeekableStreamSupervisorScaleDuringTaskRolloverTest.java](indexing-service/src/test/java/org/apache/druid/indexing/seekablestream/supervisor/SeekableStreamSupervisorScaleDuringTaskRolloverTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/seekablestream/supervisor/SeekableStreamSupervisorSpecTest.java](indexing-service/src/test/java/org/apache/druid/indexing/seekablestream/supervisor/SeekableStreamSupervisorSpecTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/seekablestream/supervisor/SeekableStreamSupervisorStateTest.java](indexing-service/src/test/java/org/apache/druid/indexing/seekablestream/supervisor/SeekableStreamSupervisorStateTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/seekablestream/supervisor/SeekableStreamSupervisorTestBase.java](indexing-service/src/test/java/org/apache/druid/indexing/seekablestream/supervisor/SeekableStreamSupervisorTestBase.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/seekablestream/supervisor/autoscaler/CostBasedAutoScalerConfigTest.java](indexing-service/src/test/java/org/apache/druid/indexing/seekablestream/supervisor/autoscaler/CostBasedAutoScalerConfigTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/seekablestream/supervisor/autoscaler/CostBasedAutoScalerMockTest.java](indexing-service/src/test/java/org/apache/druid/indexing/seekablestream/supervisor/autoscaler/CostBasedAutoScalerMockTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/seekablestream/supervisor/autoscaler/CostBasedAutoScalerTest.java](indexing-service/src/test/java/org/apache/druid/indexing/seekablestream/supervisor/autoscaler/CostBasedAutoScalerTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/seekablestream/supervisor/autoscaler/LagBasedAutoScalerTest.java](indexing-service/src/test/java/org/apache/druid/indexing/seekablestream/supervisor/autoscaler/LagBasedAutoScalerTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/seekablestream/supervisor/autoscaler/WeightedCostFunctionTest.java](indexing-service/src/test/java/org/apache/druid/indexing/seekablestream/supervisor/autoscaler/WeightedCostFunctionTest.java)
- [processing/src/main/java/org/apache/druid/data/input/impl/DelimitedInputFormat.java](processing/src/main/java/org/apache/druid/data/input/impl/DelimitedInputFormat.java)
- [processing/src/main/java/org/apache/druid/data/input/impl/MapInputRowParser.java](processing/src/main/java/org/apache/druid/data/input/impl/MapInputRowParser.java)
- [processing/src/main/java/org/apache/druid/segment/incremental/IncrementalIndexSchema.java](processing/src/main/java/org/apache/druid/segment/incremental/IncrementalIndexSchema.java)
- [processing/src/main/java/org/apache/druid/segment/transform/TransformSpec.java](processing/src/main/java/org/apache/druid/segment/transform/TransformSpec.java)
- [server/src/main/java/org/apache/druid/indexing/overlord/supervisor/NoopSupervisorSpec.java](server/src/main/java/org/apache/druid/indexing/overlord/supervisor/NoopSupervisorSpec.java)
- [server/src/main/java/org/apache/druid/indexing/overlord/supervisor/Supervisor.java](server/src/main/java/org/apache/druid/indexing/overlord/supervisor/Supervisor.java)
- [server/src/main/java/org/apache/druid/indexing/overlord/supervisor/SupervisorSpec.java](server/src/main/java/org/apache/druid/indexing/overlord/supervisor/SupervisorSpec.java)
- [server/src/main/java/org/apache/druid/indexing/overlord/supervisor/autoscaler/SupervisorTaskAutoScaler.java](server/src/main/java/org/apache/druid/indexing/overlord/supervisor/autoscaler/SupervisorTaskAutoScaler.java)
- [server/src/test/java/org/apache/druid/indexing/NoopSupervisorSpecTest.java](server/src/test/java/org/apache/druid/indexing/NoopSupervisorSpecTest.java)

</details>



This page covers the architecture and configuration of Druid's streaming ingestion system, which allows real-time consumption and indexing of data from supported streaming sources like Apache Kafka and Amazon Kinesis.

## Overview

Streaming ingestion enables continuous data ingestion from real-time event streams with minimal latency. It follows a supervisor-task architecture where:

1.  **Supervisors** are long-running processes that manage and coordinate indexing tasks.
2.  **Indexing Tasks** consume data from assigned stream partitions and build segments.
3.  **Record Suppliers** handle the low-level communication with streaming sources.

The streaming ingestion system is designed to be fault-tolerant, scalable, and efficient, ensuring high availability and data consistency.

### System Components Flow

The following diagram maps the high-level data flow to specific code entities within the Druid streaming architecture.

```mermaid
flowchart TB
    subgraph "Control Plane (Overlord)"
        SM["SupervisorManager"] -- "manages" --> SSS["SeekableStreamSupervisor"]
        SSS -- "uses" --> AS["SupervisorTaskAutoScaler"]
    end
    
    subgraph "Data Plane (Indexing Service / Peon)"
        SSS -- "spawns" --> SSIT["SeekableStreamIndexTask"]
        SSIT -- "uses" --> SSITR["SeekableStreamIndexTaskRunner"]
        SSITR -- "polls" --> RS["RecordSupplier"]
        SSITR -- "persists via" --> APP["Appenderator"]
    end

    subgraph "External Streams"
        RS -- "KafkaRecordSupplier" --> Kafka[("Apache Kafka")]
        RS -- "KinesisRecordSupplier" --> Kinesis[("Amazon Kinesis")]
    end
```

Sources: [indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/supervisor/SeekableStreamSupervisor.java:141-160](), [indexing-service/src/main/java/org/apache/druid/indexing/overlord/supervisor/SupervisorManager.java:65-73](), [indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/SeekableStreamIndexTaskRunner.java:146-148](), [indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/SeekableStreamIndexTask.java:42-58]()

## Supervisor Architecture

The supervisor is the core component of streaming ingestion, responsible for managing tasks and ensuring all stream partitions are being consumed. Druid implements a common abstract supervisor class called `SeekableStreamSupervisor` with specialized implementations for each supported streaming source:

*   `KafkaSupervisor` for Apache Kafka.
*   `KinesisSupervisor` for Amazon Kinesis.

```mermaid
classDiagram
    class Supervisor {
        <<interface>>
        +start()
        +stop()
        +getState()
    }
    class SeekableStreamSupervisor {
        +runInternal()
        +checkpoint()
        +discoverTasks()
        +updatePartitionsConfig()
        #setupRecordSupplier()*
    }
    class KafkaSupervisor {
        +setupRecordSupplier()
        +getTaskGroupIdForPartition()
    }
    class KinesisSupervisor {
        +setupRecordSupplier()
        +getTaskGroupIdForPartition()
    }
    Supervisor <|-- SeekableStreamSupervisor
    SeekableStreamSupervisor <|-- KafkaSupervisor
    SeekableStreamSupervisor <|-- KinesisSupervisor
```

The supervisor performs several key functions:

1.  **Task Management**: Creates, monitors, and replaces indexing tasks via `discoverTasks()` and `createNewTasks()` [indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/supervisor/SeekableStreamSupervisor.java:141-150]().
2.  **Partition Assignment**: Distributes stream partitions across tasks using `getTaskGroupIdForPartition()` [extensions-core/kafka-indexing-service/src/main/java/org/apache/druid/indexing/kafka/supervisor/KafkaSupervisor.java:145-153]().
3.  **Sequence Tracking**: Maintains consumption progress via `SeekableStreamDataSourceMetadata` [indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/SeekableStreamDataSourceMetadata.java:1-30]().
4.  **Checkpointing**: Coordinates the handoff of segments by setting end offsets for tasks [indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/supervisor/SeekableStreamSupervisor.java:702-757]().

Sources: [indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/supervisor/SeekableStreamSupervisor.java:141-160](), [extensions-core/kafka-indexing-service/src/main/java/org/apache/druid/indexing/kafka/supervisor/KafkaSupervisor.java:90-110](), [extensions-core/kinesis-indexing-service/src/main/java/org/apache/druid/indexing/kinesis/supervisor/KinesisSupervisor.java:56-70]()

## Task Organization and Partition Management

The supervisor organizes indexing tasks into "task groups" for fault tolerance and efficient partition management.

*   **Task Groups**: A group of tasks processing the same set of partitions.
*   **Replicas**: Redundant tasks within a group that provide high availability. If one task fails, another in the group continues reading the same data [docs/ingestion/supervisor.md:59-59]().
*   **Task Duration**: The length of time (`taskDuration`) before tasks stop reading and begin publishing segments [docs/ingestion/supervisor.md:60-60]().

The assignment of partitions to task groups is handled by the `getTaskGroupIdForPartition` method. For Kafka, this typically involves a modulo operation on the partition ID or topic hash to distribute partitions across the `taskCount` [extensions-core/kafka-indexing-service/src/main/java/org/apache/druid/indexing/kafka/supervisor/KafkaSupervisor.java:145-153]().

Sources: [indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/supervisor/SeekableStreamSupervisor.java:182-259](), [docs/ingestion/supervisor.md:58-67]()

## Indexing Tasks and Runners

`SeekableStreamIndexTask` is the physical unit of work. It uses a `SeekableStreamIndexTaskRunner` to execute the ingestion logic.

```mermaid
sequenceDiagram
    participant S as SeekableStreamSupervisor
    participant T as SeekableStreamIndexTask
    participant R as SeekableStreamIndexTaskRunner
    participant App as StreamAppenderator
    
    S->>T: Start Task
    T->>R: run()
    loop Reading Phase
        R->>R: poll() via RecordSupplier
        R->>App: add(InputRow)
        alt Checkpoint Reached
            R->>S: Checkpoint(offsets)
        end
    end
    R->>App: push() Segments to Deep Storage
    R->>S: Signal Completion
```

The `SeekableStreamIndexTaskRunner` maintains an internal `Status` (NOT_STARTED, STARTING, READING, PAUSED, PUBLISHING) [indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/SeekableStreamIndexTaskRunner.java:154-162](). It uses an `Appenderator` (specifically `StreamAppenderator`) to manage the lifecycle of segments, including indexing, persisting to local disk, and pushing to deep storage [indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/SeekableStreamIndexTaskRunner.java:89-93]().

Sources: [indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/SeekableStreamIndexTaskRunner.java:146-178](), [indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/SeekableStreamIndexTask.java:42-58]()

## Auto-Scaling

Druid supports dynamic scaling of ingestion tasks through two main strategies implemented in the `SupervisorTaskAutoScaler` interface [indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/supervisor/autoscaler/CostBasedAutoScaler.java:60-60]().

### 1. Lag-Based Auto-Scaling
Adjusts `taskCount` based on the aggregate lag of partitions. If lag exceeds a threshold, it scales out; if lag is below a threshold, it scales in [indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/supervisor/autoscaler/LagBasedAutoScaler.java:1-50]().

### 2. Cost-Based Auto-Scaling
Implemented in `CostBasedAutoScaler`, this strategy uses a `WeightedCostFunction` combining:
*   **Lag Recovery Time**: The time required to process existing lag given current processing rates.
*   **Idleness Cost**: The cost of maintaining idle tasks when the stream rate is low.

The `CostBasedAutoScaler` computes an optimal task count by evaluating candidate "partitions-per-task" (PPT) values and selecting the one that minimizes the total weighted cost [indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/supervisor/autoscaler/CostBasedAutoScaler.java:48-60]().

| Metric / Function | Code Entity |
| :--- | :--- |
| Lag Cost Metric | `LAG_COST_METRIC` [indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/supervisor/autoscaler/CostBasedAutoScaler.java:64-64]() |
| Idle Cost Metric | `IDLE_COST_METRIC` [indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/supervisor/autoscaler/CostBasedAutoScaler.java:65-65]() |
| Optimal Count Logic | `computeOptimalTaskCount` [indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/supervisor/autoscaler/CostBasedAutoScaler.java:171-171]() |

Sources: [indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/supervisor/autoscaler/CostBasedAutoScaler.java:48-111](), [indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/supervisor/autoscaler/WeightedCostFunction.java:1-40]()

## Checkpointing and Data Integrity

Checkpointing ensures exactly-once semantics and fault tolerance by persisting progress to metadata storage.

1.  **Checkpoint Generation**: The supervisor periodically triggers checkpoints via `checkpoint()` [indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/supervisor/SeekableStreamSupervisor.java:702-710]().
2.  **Metadata Persistence**: Tasks communicate their current offsets which are stored in Druid's metadata storage via `CheckPointDataSourceMetadataAction` [indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/SeekableStreamIndexTaskRunner.java:64-64]().
3.  **Handoff**: Once a segment is pushed to deep storage and the metadata is updated, the supervisor coordinates the "handoff" where Historical nodes take over serving the data.

Sources: [indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/supervisor/SeekableStreamSupervisor.java:702-757](), [indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/SeekableStreamIndexTaskRunner.java:565-584]()

---

# Page: Multi-Stage Query (MSQ) Ingestion

# Multi-Stage Query (MSQ) Ingestion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api-reference/sql-api.md](docs/api-reference/sql-api.md)
- [docs/api-reference/sql-jdbc.md](docs/api-reference/sql-jdbc.md)
- [docs/assets/tutorial-query-deepstorage-retention-rule.png](docs/assets/tutorial-query-deepstorage-retention-rule.png)
- [docs/design/deep-storage.md](docs/design/deep-storage.md)
- [docs/design/zookeeper.md](docs/design/zookeeper.md)
- [docs/development/extensions-core/test-stats.md](docs/development/extensions-core/test-stats.md)
- [docs/ingestion/partitioning.md](docs/ingestion/partitioning.md)
- [docs/ingestion/rollup.md](docs/ingestion/rollup.md)
- [docs/multi-stage-query/concepts.md](docs/multi-stage-query/concepts.md)
- [docs/multi-stage-query/examples.md](docs/multi-stage-query/examples.md)
- [docs/multi-stage-query/index.md](docs/multi-stage-query/index.md)
- [docs/multi-stage-query/known-issues.md](docs/multi-stage-query/known-issues.md)
- [docs/multi-stage-query/reference.md](docs/multi-stage-query/reference.md)
- [docs/operations/durable-storage.md](docs/operations/durable-storage.md)
- [docs/querying/projections.md](docs/querying/projections.md)
- [docs/querying/query-from-deep-storage.md](docs/querying/query-from-deep-storage.md)
- [docs/querying/sql-translation.md](docs/querying/sql-translation.md)
- [docs/tutorials/tutorial-query-deep-storage.md](docs/tutorials/tutorial-query-deep-storage.md)
- [embedded-tests/src/test/java/org/apache/druid/testing/embedded/msq/EmbeddedDartReportApiTest.java](embedded-tests/src/test/java/org/apache/druid/testing/embedded/msq/EmbeddedDartReportApiTest.java)
- [licenses/bin/core-js.MIT](licenses/bin/core-js.MIT)
- [licenses/bin/tslib.0BSD](licenses/bin/tslib.0BSD)
- [multi-stage-query/src/main/java/org/apache/druid/msq/dart/controller/ControllerMessageListener.java](multi-stage-query/src/main/java/org/apache/druid/msq/dart/controller/ControllerMessageListener.java)
- [multi-stage-query/src/main/java/org/apache/druid/msq/dart/controller/ControllerThreadPool.java](multi-stage-query/src/main/java/org/apache/druid/msq/dart/controller/ControllerThreadPool.java)
- [multi-stage-query/src/main/java/org/apache/druid/msq/dart/controller/DartControllerContext.java](multi-stage-query/src/main/java/org/apache/druid/msq/dart/controller/DartControllerContext.java)
- [multi-stage-query/src/main/java/org/apache/druid/msq/dart/controller/DartControllerRegistry.java](multi-stage-query/src/main/java/org/apache/druid/msq/dart/controller/DartControllerRegistry.java)
- [multi-stage-query/src/main/java/org/apache/druid/msq/dart/controller/QueryInfoAndReport.java](multi-stage-query/src/main/java/org/apache/druid/msq/dart/controller/QueryInfoAndReport.java)
- [multi-stage-query/src/main/java/org/apache/druid/msq/dart/controller/http/DartQueryInfo.java](multi-stage-query/src/main/java/org/apache/druid/msq/dart/controller/http/DartQueryInfo.java)
- [multi-stage-query/src/main/java/org/apache/druid/msq/dart/controller/sql/DartQueryMaker.java](multi-stage-query/src/main/java/org/apache/druid/msq/dart/controller/sql/DartQueryMaker.java)
- [multi-stage-query/src/main/java/org/apache/druid/msq/dart/controller/sql/DartSqlClient.java](multi-stage-query/src/main/java/org/apache/druid/msq/dart/controller/sql/DartSqlClient.java)
- [multi-stage-query/src/main/java/org/apache/druid/msq/dart/controller/sql/DartSqlClientImpl.java](multi-stage-query/src/main/java/org/apache/druid/msq/dart/controller/sql/DartSqlClientImpl.java)
- [multi-stage-query/src/main/java/org/apache/druid/msq/dart/controller/sql/DartSqlEngine.java](multi-stage-query/src/main/java/org/apache/druid/msq/dart/controller/sql/DartSqlEngine.java)
- [multi-stage-query/src/main/java/org/apache/druid/msq/dart/controller/sql/PrePlannedDartQueryMaker.java](multi-stage-query/src/main/java/org/apache/druid/msq/dart/controller/sql/PrePlannedDartQueryMaker.java)
- [multi-stage-query/src/main/java/org/apache/druid/msq/dart/guice/DartControllerModule.java](multi-stage-query/src/main/java/org/apache/druid/msq/dart/guice/DartControllerModule.java)
- [multi-stage-query/src/main/java/org/apache/druid/msq/dart/worker/DartWorkerContext.java](multi-stage-query/src/main/java/org/apache/druid/msq/dart/worker/DartWorkerContext.java)
- [multi-stage-query/src/main/java/org/apache/druid/msq/exec/ControllerContext.java](multi-stage-query/src/main/java/org/apache/druid/msq/exec/ControllerContext.java)
- [multi-stage-query/src/main/java/org/apache/druid/msq/exec/ControllerImpl.java](multi-stage-query/src/main/java/org/apache/druid/msq/exec/ControllerImpl.java)
- [multi-stage-query/src/main/java/org/apache/druid/msq/exec/Limits.java](multi-stage-query/src/main/java/org/apache/druid/msq/exec/Limits.java)
- [multi-stage-query/src/main/java/org/apache/druid/msq/exec/QueryValidator.java](multi-stage-query/src/main/java/org/apache/druid/msq/exec/QueryValidator.java)
- [multi-stage-query/src/main/java/org/apache/druid/msq/exec/WorkerContext.java](multi-stage-query/src/main/java/org/apache/druid/msq/exec/WorkerContext.java)
- [multi-stage-query/src/main/java/org/apache/druid/msq/exec/WorkerImpl.java](multi-stage-query/src/main/java/org/apache/druid/msq/exec/WorkerImpl.java)
- [multi-stage-query/src/main/java/org/apache/druid/msq/guice/MSQBinders.java](multi-stage-query/src/main/java/org/apache/druid/msq/guice/MSQBinders.java)
- [multi-stage-query/src/main/java/org/apache/druid/msq/indexing/IndexerControllerContext.java](multi-stage-query/src/main/java/org/apache/druid/msq/indexing/IndexerControllerContext.java)
- [multi-stage-query/src/main/java/org/apache/druid/msq/indexing/IndexerWorkerContext.java](multi-stage-query/src/main/java/org/apache/druid/msq/indexing/IndexerWorkerContext.java)
- [multi-stage-query/src/main/java/org/apache/druid/msq/indexing/MSQControllerTask.java](multi-stage-query/src/main/java/org/apache/druid/msq/indexing/MSQControllerTask.java)
- [multi-stage-query/src/main/java/org/apache/druid/msq/indexing/error/TooManyInputFilesFault.java](multi-stage-query/src/main/java/org/apache/druid/msq/indexing/error/TooManyInputFilesFault.java)
- [multi-stage-query/src/main/java/org/apache/druid/msq/indexing/error/TooManyPartitionsFault.java](multi-stage-query/src/main/java/org/apache/druid/msq/indexing/error/TooManyPartitionsFault.java)
- [multi-stage-query/src/main/java/org/apache/druid/msq/kernel/StageDefinition.java](multi-stage-query/src/main/java/org/apache/druid/msq/kernel/StageDefinition.java)
- [multi-stage-query/src/main/java/org/apache/druid/msq/kernel/WorkerAssignmentStrategy.java](multi-stage-query/src/main/java/org/apache/druid/msq/kernel/WorkerAssignmentStrategy.java)
- [multi-stage-query/src/main/java/org/apache/druid/msq/kernel/controller/ControllerQueryKernel.java](multi-stage-query/src/main/java/org/apache/druid/msq/kernel/controller/ControllerQueryKernel.java)
- [multi-stage-query/src/main/java/org/apache/druid/msq/kernel/controller/WorkerInputs.java](multi-stage-query/src/main/java/org/apache/druid/msq/kernel/controller/WorkerInputs.java)
- [multi-stage-query/src/main/java/org/apache/druid/msq/sql/MSQTaskQueryMaker.java](multi-stage-query/src/main/java/org/apache/druid/msq/sql/MSQTaskQueryMaker.java)
- [multi-stage-query/src/main/java/org/apache/druid/msq/sql/MSQTaskSqlEngine.java](multi-stage-query/src/main/java/org/apache/druid/msq/sql/MSQTaskSqlEngine.java)
- [multi-stage-query/src/main/java/org/apache/druid/msq/util/MultiStageQueryContext.java](multi-stage-query/src/main/java/org/apache/druid/msq/util/MultiStageQueryContext.java)
- [multi-stage-query/src/test/java/org/apache/druid/msq/dart/controller/DartControllerRegistryTest.java](multi-stage-query/src/test/java/org/apache/druid/msq/dart/controller/DartControllerRegistryTest.java)
- [multi-stage-query/src/test/java/org/apache/druid/msq/dart/controller/http/DartQueryInfoTest.java](multi-stage-query/src/test/java/org/apache/druid/msq/dart/controller/http/DartQueryInfoTest.java)
- [multi-stage-query/src/test/java/org/apache/druid/msq/dart/controller/http/DartSqlResourceTest.java](multi-stage-query/src/test/java/org/apache/druid/msq/dart/controller/http/DartSqlResourceTest.java)
- [multi-stage-query/src/test/java/org/apache/druid/msq/dart/controller/sql/DartSqlClientImplTest.java](multi-stage-query/src/test/java/org/apache/druid/msq/dart/controller/sql/DartSqlClientImplTest.java)
- [multi-stage-query/src/test/java/org/apache/druid/msq/exec/MSQFaultsTest.java](multi-stage-query/src/test/java/org/apache/druid/msq/exec/MSQFaultsTest.java)
- [multi-stage-query/src/test/java/org/apache/druid/msq/exec/QueryValidatorTest.java](multi-stage-query/src/test/java/org/apache/druid/msq/exec/QueryValidatorTest.java)
- [multi-stage-query/src/test/java/org/apache/druid/msq/kernel/controller/WorkerInputsTest.java](multi-stage-query/src/test/java/org/apache/druid/msq/kernel/controller/WorkerInputsTest.java)
- [multi-stage-query/src/test/java/org/apache/druid/msq/sql/MSQTaskQueryMakerTest.java](multi-stage-query/src/test/java/org/apache/druid/msq/sql/MSQTaskQueryMakerTest.java)
- [multi-stage-query/src/test/java/org/apache/druid/msq/test/MSQTestBase.java](multi-stage-query/src/test/java/org/apache/druid/msq/test/MSQTestBase.java)
- [multi-stage-query/src/test/java/org/apache/druid/msq/test/MSQTestControllerContext.java](multi-stage-query/src/test/java/org/apache/druid/msq/test/MSQTestControllerContext.java)
- [multi-stage-query/src/test/java/org/apache/druid/msq/test/MSQTestOverlordServiceClient.java](multi-stage-query/src/test/java/org/apache/druid/msq/test/MSQTestOverlordServiceClient.java)
- [multi-stage-query/src/test/java/org/apache/druid/msq/test/MSQTestWorkerClient.java](multi-stage-query/src/test/java/org/apache/druid/msq/test/MSQTestWorkerClient.java)
- [multi-stage-query/src/test/java/org/apache/druid/msq/test/MSQTestWorkerContext.java](multi-stage-query/src/test/java/org/apache/druid/msq/test/MSQTestWorkerContext.java)
- [multi-stage-query/src/test/java/org/apache/druid/msq/test/TestDartControllerContextFactoryImpl.java](multi-stage-query/src/test/java/org/apache/druid/msq/test/TestDartControllerContextFactoryImpl.java)
- [multi-stage-query/src/test/java/org/apache/druid/msq/util/MultiStageQueryContextTest.java](multi-stage-query/src/test/java/org/apache/druid/msq/util/MultiStageQueryContextTest.java)
- [processing/src/main/java/org/apache/druid/data/input/impl/HttpEntity.java](processing/src/main/java/org/apache/druid/data/input/impl/HttpEntity.java)
- [processing/src/main/java/org/apache/druid/data/input/impl/HttpInputSource.java](processing/src/main/java/org/apache/druid/data/input/impl/HttpInputSource.java)
- [processing/src/main/java/org/apache/druid/data/input/impl/HttpInputSourceConfig.java](processing/src/main/java/org/apache/druid/data/input/impl/HttpInputSourceConfig.java)
- [processing/src/main/java/org/apache/druid/data/input/impl/InputEntityIteratingReader.java](processing/src/main/java/org/apache/druid/data/input/impl/InputEntityIteratingReader.java)
- [processing/src/main/java/org/apache/druid/guice/StartupInjectorBuilder.java](processing/src/main/java/org/apache/druid/guice/StartupInjectorBuilder.java)
- [processing/src/main/java/org/apache/druid/java/util/common/parsers/CloseableIterator.java](processing/src/main/java/org/apache/druid/java/util/common/parsers/CloseableIterator.java)
- [processing/src/test/java/org/apache/druid/data/input/impl/HttpEntityTest.java](processing/src/test/java/org/apache/druid/data/input/impl/HttpEntityTest.java)
- [processing/src/test/java/org/apache/druid/data/input/impl/HttpInputSourceConfigTest.java](processing/src/test/java/org/apache/druid/data/input/impl/HttpInputSourceConfigTest.java)
- [processing/src/test/java/org/apache/druid/data/input/impl/HttpInputSourceTest.java](processing/src/test/java/org/apache/druid/data/input/impl/HttpInputSourceTest.java)
- [processing/src/test/java/org/apache/druid/data/input/impl/InputEntityIteratingReaderTest.java](processing/src/test/java/org/apache/druid/data/input/impl/InputEntityIteratingReaderTest.java)
- [processing/src/test/java/org/apache/druid/guice/StartupInjectorBuilderTest.java](processing/src/test/java/org/apache/druid/guice/StartupInjectorBuilderTest.java)
- [processing/src/test/java/org/apache/druid/java/util/common/parsers/CloseableIteratorTest.java](processing/src/test/java/org/apache/druid/java/util/common/parsers/CloseableIteratorTest.java)
- [server/src/main/java/org/apache/druid/catalog/model/table/HttpInputSourceDefn.java](server/src/main/java/org/apache/druid/catalog/model/table/HttpInputSourceDefn.java)
- [server/src/main/java/org/apache/druid/guice/AnnouncerModule.java](server/src/main/java/org/apache/druid/guice/AnnouncerModule.java)
- [server/src/main/java/org/apache/druid/server/coordination/BatchDataSegmentAnnouncer.java](server/src/main/java/org/apache/druid/server/coordination/BatchDataSegmentAnnouncer.java)
- [server/src/test/java/org/apache/druid/catalog/model/table/ExternalTableTest.java](server/src/test/java/org/apache/druid/catalog/model/table/ExternalTableTest.java)
- [server/src/test/java/org/apache/druid/server/coordination/coordination/BatchDataSegmentAnnouncerTest.java](server/src/test/java/org/apache/druid/server/coordination/coordination/BatchDataSegmentAnnouncerTest.java)
- [sql/src/main/codegen/config.fmpp](sql/src/main/codegen/config.fmpp)
- [sql/src/main/codegen/includes/common.ftl](sql/src/main/codegen/includes/common.ftl)
- [sql/src/main/codegen/includes/explain.ftl](sql/src/main/codegen/includes/explain.ftl)
- [sql/src/main/codegen/includes/replace.ftl](sql/src/main/codegen/includes/replace.ftl)
- [sql/src/main/java/org/apache/druid/sql/calcite/parser/DruidSqlIngest.java](sql/src/main/java/org/apache/druid/sql/calcite/parser/DruidSqlIngest.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/parser/DruidSqlInsert.java](sql/src/main/java/org/apache/druid/sql/calcite/parser/DruidSqlInsert.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/parser/DruidSqlParserUtils.java](sql/src/main/java/org/apache/druid/sql/calcite/parser/DruidSqlParserUtils.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/parser/DruidSqlReplace.java](sql/src/main/java/org/apache/druid/sql/calcite/parser/DruidSqlReplace.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/planner/DruidPlanner.java](sql/src/main/java/org/apache/druid/sql/calcite/planner/DruidPlanner.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/planner/IngestHandler.java](sql/src/main/java/org/apache/druid/sql/calcite/planner/IngestHandler.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/planner/QueryHandler.java](sql/src/main/java/org/apache/druid/sql/calcite/planner/QueryHandler.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/run/SqlEngine.java](sql/src/main/java/org/apache/druid/sql/calcite/run/SqlEngine.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/CalciteInsertDmlTest.java](sql/src/test/java/org/apache/druid/sql/calcite/CalciteInsertDmlTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/CalciteReplaceDmlTest.java](sql/src/test/java/org/apache/druid/sql/calcite/CalciteReplaceDmlTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/IngestTableFunctionTest.java](sql/src/test/java/org/apache/druid/sql/calcite/IngestTableFunctionTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/parser/DruidSqlParserUtilsTest.java](sql/src/test/java/org/apache/druid/sql/calcite/parser/DruidSqlParserUtilsTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/parser/DruidSqlUnparseTest.java](sql/src/test/java/org/apache/druid/sql/calcite/parser/DruidSqlUnparseTest.java)
- [sql/src/test/resources/calcite/expected/ingest/httpExtern-logicalPlan.txt](sql/src/test/resources/calcite/expected/ingest/httpExtern-logicalPlan.txt)
- [web-console/.editorconfig](web-console/.editorconfig)
- [web-console/script/druid](web-console/script/druid)
- [web-console/src/druid-models/dart/dart-query-entry.ts](web-console/src/druid-models/dart/dart-query-entry.ts)
- [web-console/src/views/workbench-view/current-dart-panel/current-dart-panel.tsx](web-console/src/views/workbench-view/current-dart-panel/current-dart-panel.tsx)
- [web-console/src/views/workbench-view/execution-details-pane-loader/execution-details-pane-loader.tsx](web-console/src/views/workbench-view/execution-details-pane-loader/execution-details-pane-loader.tsx)

</details>



## Purpose and Scope

This document describes Multi-Stage Query (MSQ) ingestion, which enables SQL-based data loading into Druid using `INSERT` and `REPLACE` statements. MSQ ingestion provides a SQL interface for batch data ingestion, contrasting with native batch ingestion which uses JSON ingestion specifications. This page covers the MSQ execution engine, the `EXTERN` table function, tombstone generation for `REPLACE` operations, and the DART (Druid Async Real-Time) query engine for interactive analytics.

## Overview

MSQ ingestion executes SQL `INSERT` and `REPLACE` statements as distributed tasks, processing data through multiple stages. Unlike native batch ingestion which uses JSON ingestion specifications, MSQ uses standard SQL syntax with the `EXTERN` table function to read external data sources [docs/multi-stage-query/reference.md:31-39]().

The MSQ task engine is implemented as a `SqlEngine` that supports ingestion operations [sql/src/main/java/org/apache/druid/sql/calcite/run/SqlEngine.java:28-40](). It differs from the native SQL engine (`NativeSqlEngine`) by enabling features like `CAN_INSERT`, `CAN_REPLACE`, and `READ_EXTERNAL_DATA` [sql/src/main/java/org/apache/druid/sql/calcite/run/EngineFeature.java:28-136]().

**Sources:**
- [docs/multi-stage-query/reference.md:1-40]()
- [sql/src/main/java/org/apache/druid/sql/calcite/run/EngineFeature.java:28-136]()
- [multi-stage-query/src/main/java/org/apache/druid/msq/dart/controller/sql/DartSqlEngine.java:141-168]()

## SQL Ingestion Statements

### INSERT Statement

The `INSERT` statement adds new data to a datasource. Data is loaded according to column names, not positionally, so `AS` aliases must be used in the `SELECT` clause to ensure correct column mapping [docs/multi-stage-query/reference.md:229-235]().

```sql
INSERT INTO <table name>
< SELECT query >
PARTITIONED BY <time frame>
[ CLUSTERED BY <column list> ]
```

**Components:**
1. Optional context parameters to control execution behavior [docs/multi-stage-query/reference.md:117-126]().
2. `INSERT INTO <dataSource>` clause specifying the target datasource [sql/src/main/java/org/apache/druid/sql/calcite/parser/DruidSqlInsert.java:51-60]().
3. `SELECT` query defining the data to insert, often using `EXTERN` to read external data [docs/multi-stage-query/reference.md:40-45]().
4. `PARTITIONED BY` clause for time-based partitioning (required) [docs/multi-stage-query/reference.md:304-306]().
5. Optional `CLUSTERED BY` clause for secondary partitioning and sorting [docs/multi-stage-query/reference.md:364-368]().

**Sources:**
- [docs/multi-stage-query/reference.md:229-255]()
- [sql/src/main/java/org/apache/druid/sql/calcite/parser/DruidSqlInsert.java:38-60]()

### REPLACE Statement

The `REPLACE` statement supports two modes: replacing all data or replacing specific time ranges [docs/multi-stage-query/reference.md:257-260]().

**Replace All Data:**
```sql
REPLACE INTO <target table>
OVERWRITE ALL
< SELECT query >
PARTITIONED BY <time granularity>
[ CLUSTERED BY <column list> ]
```

**Replace Specific Time Ranges:**
```sql
REPLACE INTO <target table>
OVERWRITE WHERE __time >= TIMESTAMP '<lower bound>' AND __time < TIMESTAMP '<upper bound>'
< SELECT query >
PARTITIONED BY <time granularity>
[ CLUSTERED BY <column list> ]
```

The `OVERWRITE WHERE` clause determines which time segments are replaced. Conditions are based on the `__time` column and can use `AND`, `OR`, and `NOT` operators with timestamp comparisons [docs/multi-stage-query/reference.md:278-295]().

**Sources:**
- [docs/multi-stage-query/reference.md:257-302]()
- [sql/src/main/java/org/apache/druid/sql/calcite/parser/DruidSqlReplace.java:39-60]()

### Partitioning and Clustering

**PARTITIONED BY** is required for all `INSERT` and `REPLACE` operations. Supported granularities include `HOUR`, `DAY`, `MONTH`, `YEAR`, or `ALL` to disable time partitioning [docs/multi-stage-query/reference.md:304-328]().

**CLUSTERED BY** is optional and controls secondary partitioning within time chunks and sorting within segments [docs/multi-stage-query/reference.md:364-370](). Druid implicitly prepends `__time` to the clustering columns unless `forceSegmentSortByTime` context parameter is set to `false` [docs/multi-stage-query/reference.md:374-378]().

**Sources:**
- [docs/multi-stage-query/reference.md:304-378]()

## EXTERN Function for External Data

The `EXTERN` function reads external data sources using Druid's native input source and input format specifications [docs/multi-stage-query/concepts.md:45-49]().

**Variation 1 - JSON Schema:**
```sql
SELECT <column>
FROM TABLE(
  EXTERN(
    '<Druid input source>',
    '<Druid input format>',
    '<row signature>'
  )
)
```

**Variation 2 - SQL Schema:**
```sql
SELECT <column>
FROM TABLE(
  EXTERN(
    inputSource => '<Druid input source>',
    inputFormat => '<Druid input format>'
  )) (<columns>)
```

The function components are:
1. **Input source**: JSON-encoded string specifying any Druid input source (S3, HTTP, local files, etc.) [docs/multi-stage-query/reference.md:63]().
2. **Input format**: JSON-encoded string specifying any Druid input format (JSON, CSV, TSV, etc.) [docs/multi-stage-query/reference.md:64]().
3. **Row signature**: Column definitions either as JSON array or SQL column list [docs/multi-stage-query/reference.md:65-67]().

The `EXTERN` function can also export query results to external destinations (S3, Google Cloud Storage, or local storage) when used with `INSERT INTO EXTERN(...) AS CSV` [docs/multi-stage-query/reference.md:89-114]().

**Sources:**
- [docs/multi-stage-query/reference.md:40-227]()
- [docs/multi-stage-query/concepts.md:45-58]()

## MSQ Execution Architecture

The MSQ task engine executes SQL statements as batch tasks in the indexing service. Each query occupies at least two task slots: one controller task and at least one worker task [docs/multi-stage-query/concepts.md:30-31]().

### MSQ Task Execution Flow

```mermaid
graph TB
    subgraph "QuerySubmission"
        SQLClient["SQL Client"]
        Broker["Broker"]
        SqlEngine["SqlEngine (MSQ Engine)"]
    end
    
    subgraph "TaskCoordination"
        Overlord["Overlord"]
        ControllerTask["MSQControllerTask"]
        ControllerImpl["ControllerImpl"]
    end
    
    subgraph "WorkerExecution"
        MSQWorker1["MSQWorkerTask 1"]
        MSQWorker2["MSQWorkerTask 2"]
        WorkerImpl["WorkerImpl"]
    end
    
    subgraph "DataProcessing"
        StageProcessor["StageProcessor"]
        FrameProcessor["FrameProcessorExecutor"]
    end
    
    subgraph "StorageAndMetadata"
        TaskLockbox["TaskLockbox"]
        MetadataStorage["IndexerSQLMetadataStorageCoordinator"]
        DeepStorage["Deep Storage"]
    end
    
    SQLClient --> Broker
    Broker --> SqlEngine
    SqlEngine --> Overlord
    Overlord --> ControllerTask
    
    ControllerTask --> ControllerImpl
    ControllerImpl --> MSQWorker1
    ControllerImpl --> MSQWorker2
    
    MSQWorker1 --> WorkerImpl
    MSQWorker2 --> WorkerImpl
    
    WorkerImpl --> StageProcessor
    StageProcessor --> FrameProcessor
    
    ControllerImpl --> TaskLockbox
    TaskLockbox --> MetadataStorage
    WorkerImpl --> DeepStorage
```

**Sources:**
- [docs/multi-stage-query/concepts.md:28-38]()
- [multi-stage-query/src/main/java/org/apache/druid/msq/exec/ControllerImpl.java:20-132]()
- [multi-stage-query/src/main/java/org/apache/druid/msq/indexing/MSQControllerTask.java:102-110]()

## DART (Druid Async Real-Time) Query Engine

DART is a query engine built on the MSQ architecture designed for interactive, high-performance analytics [web-console/script/druid:73-75](). Unlike the standard MSQ task engine which runs as batch tasks, DART operates in an asynchronous mode suitable for real-time interactive queries.

### DART Architecture and Components

The DART engine uses `DartSqlEngine` and `DartQueryMaker` to interface with the Druid SQL planner [multi-stage-query/src/main/java/org/apache/druid/msq/dart/controller/sql/DartSqlEngine.java:81-120](). It leverages the same multi-stage kernel as MSQ but optimized for lower latency and interactive response times.

```mermaid
graph TD
    subgraph "SQLPlanningSpace"
        DruidPlanner["DruidPlanner"]
        DartSqlEngine["DartSqlEngine"]
        DartQueryMaker["DartQueryMaker"]
    end

    subgraph "ExecutionSpace"
        DartControllerRegistry["DartControllerRegistry"]
        ControllerThreadPool["ControllerThreadPool"]
        DartControllerContext["DartControllerContext"]
    end

    DruidPlanner -->|"uses"| DartSqlEngine
    DartSqlEngine -->|"creates"| DartQueryMaker
    DartQueryMaker -->|"registers with"| DartControllerRegistry
    DartControllerRegistry -->|"executes on"| ControllerThreadPool
    ControllerThreadPool -->|"manages"| DartControllerContext
```

**Key DART Features:**
- **Asynchronous Execution**: Queries are submitted and results are fetched asynchronously [multi-stage-query/src/main/java/org/apache/druid/msq/dart/controller/sql/DartSqlEngine.java:141-168]().
- **Enhanced SQL Support**: Supports advanced features like `WINDOW_FUNCTIONS` and `UNNEST` [multi-stage-query/src/main/java/org/apache/druid/msq/dart/controller/sql/DartSqlEngine.java:154-162]().
- **Resource Management**: Uses `DartControllerRegistry` and dedicated thread pools to manage concurrent query execution [multi-stage-query/src/main/java/org/apache/druid/msq/dart/guice/DartControllerModule.java:40-60]().

**Sources:**
- [multi-stage-query/src/main/java/org/apache/druid/msq/dart/controller/sql/DartSqlEngine.java:81-120]()
- [multi-stage-query/src/main/java/org/apache/druid/msq/dart/controller/sql/DartSqlEngine.java:141-168]()
- [web-console/script/druid:73-75]()

## Tombstone Generation for REPLACE Operations

When a `REPLACE` operation overwrites a time range where no new data is produced, Druid generates "tombstone" segments [multi-stage-query/src/main/java/org/apache/druid/msq/exec/ControllerImpl.java:83-84](). These segments are metadata-only markers that indicate the time range is now empty, effectively hiding any pre-existing data in that range.

### Tombstone Generation Logic

The `TombstoneHelper` class calculates the intervals that require tombstones by comparing the `OVERWRITE WHERE` intervals with the intervals where new data was produced [multi-stage-query/src/main/java/org/apache/druid/msq/exec/ControllerImpl.java:83-84]().

```mermaid
graph LR
    A["OVERWRITE_WHERE_Intervals"] --> D["TombstoneHelper"]
    B["Produced_Data_Intervals"] --> D
    C["Existing_Used_Segments"] --> D
    D --> E["Tombstone_Segments"]
```

**Tombstone Computation:**
1. Identify the full interval specified in the `OVERWRITE` clause [docs/multi-stage-query/reference.md:278-285]().
2. Identify intervals where new segments were actually created during the MSQ task [multi-stage-query/src/main/java/org/apache/druid/msq/exec/ControllerImpl.java:73-76]().
3. Generate `DataSegment` objects with `TombstoneShardSpec` for the gaps where old data existed but no new data was written [multi-stage-query/src/main/java/org/apache/druid/msq/exec/ControllerImpl.java:83-84]().

**Sources:**
- [multi-stage-query/src/main/java/org/apache/druid/msq/exec/ControllerImpl.java:73-84]()
- [docs/multi-stage-query/reference.md:278-285]()

## Context Parameters and Tuning

MSQ behavior is tuned via the `QueryContext`. Key parameters include:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `maxNumTasks` | Maximum total tasks (controller + workers) [docs/multi-stage-query/reference.md:383](). | 2 |
| `taskAssignment` | Strategy for assigning workers: `max`, `auto`, or `manual` [docs/multi-stage-query/reference.md:392](). | `max` |
| `durableShuffleStorage` | Use intermediate storage (S3/GCS/Azure) for shuffles [docs/multi-stage-query/reference.md:403](). | `false` |
| `faultTolerance` | Enable worker retries on failure [docs/multi-stage-query/reference.md:408](). | `false` |
| `selectDestination` | Destination for SELECT results: `taskReport` or `durableStorage` [docs/multi-stage-query/reference.md:414](). | `taskReport` |

**Sources:**
- [multi-stage-query/src/main/java/org/apache/druid/msq/util/MultiStageQueryContext.java:113-144]()
- [docs/multi-stage-query/reference.md:381-418]()

## Comparison with Native Batch Ingestion

| Feature | MSQ (SQL-based) | Native Batch |
|---------|-----------------|--------------|
| **Syntax** | SQL (`INSERT`/`REPLACE`) [docs/multi-stage-query/reference.md:31]() | JSON Spec |
| **Engine** | Multi-stage Query Kernel [docs/multi-stage-query/concepts.md:30]() | MapReduce-like Indexer |
| **Transformations** | Full SQL Support [docs/multi-stage-query/concepts.md:67]() | Limited `transformSpec` |
| **External Data** | `EXTERN` function [docs/multi-stage-query/concepts.md:47]() | `inputSource` |
| **Joins** | Supported (Broadcast/Sort-Merge) [sql/src/test/java/org/apache/druid/sql/calcite/CalciteInsertDmlTest.java:137-160]() | Not supported during ingestion |
| **Scalability** | Distributed Workers [docs/multi-stage-query/concepts.md:31]() | Distributed Index Tasks |

**Sources:**
- [docs/multi-stage-query/concepts.md:28-107]()
- [docs/multi-stage-query/reference.md:1-40]()
- [sql/src/test/java/org/apache/druid/sql/calcite/CalciteInsertDmlTest.java:137-160]()

---

# Page: Segment Compaction and Data Management

# Segment Compaction and Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/src/test/java/org/apache/druid/server/coordinator/NewestSegmentFirstPolicyBenchmark.java](benchmarks/src/test/java/org/apache/druid/server/coordinator/NewestSegmentFirstPolicyBenchmark.java)
- [docs/api-reference/automatic-compaction-api.md](docs/api-reference/automatic-compaction-api.md)
- [docs/data-management/automatic-compaction.md](docs/data-management/automatic-compaction.md)
- [docs/data-management/cascading-reindexing.md](docs/data-management/cascading-reindexing.md)
- [docs/data-management/compaction.md](docs/data-management/compaction.md)
- [docs/data-management/delete.md](docs/data-management/delete.md)
- [docs/design/storage.md](docs/design/storage.md)
- [docs/querying/granularities.md](docs/querying/granularities.md)
- [embedded-tests/src/test/java/org/apache/druid/testing/embedded/compact/AutoCompactionTest.java](embedded-tests/src/test/java/org/apache/druid/testing/embedded/compact/AutoCompactionTest.java)
- [embedded-tests/src/test/java/org/apache/druid/testing/embedded/compact/AutoCompactionUpgradeTest.java](embedded-tests/src/test/java/org/apache/druid/testing/embedded/compact/AutoCompactionUpgradeTest.java)
- [embedded-tests/src/test/java/org/apache/druid/testing/embedded/compact/CompactionResourceTestClient.java](embedded-tests/src/test/java/org/apache/druid/testing/embedded/compact/CompactionResourceTestClient.java)
- [embedded-tests/src/test/java/org/apache/druid/testing/embedded/compact/CompactionSupervisorTest.java](embedded-tests/src/test/java/org/apache/druid/testing/embedded/compact/CompactionSupervisorTest.java)
- [embedded-tests/src/test/java/org/apache/druid/testing/embedded/indexing/KafkaClusterMetricsTest.java](embedded-tests/src/test/java/org/apache/druid/testing/embedded/indexing/KafkaClusterMetricsTest.java)
- [embedded-tests/src/test/java/org/apache/druid/testing/embedded/server/OverlordClientTest.java](embedded-tests/src/test/java/org/apache/druid/testing/embedded/server/OverlordClientTest.java)
- [extensions-core/druid-catalog/src/test/java/org/apache/druid/catalog/compact/CatalogCompactionTest.java](extensions-core/druid-catalog/src/test/java/org/apache/druid/catalog/compact/CatalogCompactionTest.java)
- [extensions-core/kubernetes-overlord-extensions/src/test/java/org/apache/druid/k8s/overlord/common/K8sTaskIdTest.java](extensions-core/kubernetes-overlord-extensions/src/test/java/org/apache/druid/k8s/overlord/common/K8sTaskIdTest.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/LockGranularity.java](indexing-service/src/main/java/org/apache/druid/indexing/common/LockGranularity.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/task/AbstractBatchIndexTask.java](indexing-service/src/main/java/org/apache/druid/indexing/common/task/AbstractBatchIndexTask.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/task/CompactionTask.java](indexing-service/src/main/java/org/apache/druid/indexing/common/task/CompactionTask.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/task/IndexTask.java](indexing-service/src/main/java/org/apache/druid/indexing/common/task/IndexTask.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/task/KillUnusedSegmentsTask.java](indexing-service/src/main/java/org/apache/druid/indexing/common/task/KillUnusedSegmentsTask.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/task/Tasks.java](indexing-service/src/main/java/org/apache/druid/indexing/common/task/Tasks.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/task/batch/parallel/ParallelIndexSupervisorTask.java](indexing-service/src/main/java/org/apache/druid/indexing/common/task/batch/parallel/ParallelIndexSupervisorTask.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/task/batch/parallel/ParallelIndexTuningConfig.java](indexing-service/src/main/java/org/apache/druid/indexing/common/task/batch/parallel/ParallelIndexTuningConfig.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/task/batch/parallel/PartialSegmentGenerateTask.java](indexing-service/src/main/java/org/apache/druid/indexing/common/task/batch/parallel/PartialSegmentGenerateTask.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/task/batch/parallel/SinglePhaseSubTask.java](indexing-service/src/main/java/org/apache/druid/indexing/common/task/batch/parallel/SinglePhaseSubTask.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/compact/CascadingReindexingTemplate.java](indexing-service/src/main/java/org/apache/druid/indexing/compact/CascadingReindexingTemplate.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/compact/CompactionConfigBasedJobTemplate.java](indexing-service/src/main/java/org/apache/druid/indexing/compact/CompactionConfigBasedJobTemplate.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/compact/CompactionJobQueue.java](indexing-service/src/main/java/org/apache/druid/indexing/compact/CompactionJobQueue.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/compact/CompactionSupervisor.java](indexing-service/src/main/java/org/apache/druid/indexing/compact/CompactionSupervisor.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/compact/CompactionSupervisorSpec.java](indexing-service/src/main/java/org/apache/druid/indexing/compact/CompactionSupervisorSpec.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/compact/LocalOverlordClient.java](indexing-service/src/main/java/org/apache/druid/indexing/compact/LocalOverlordClient.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/compact/OverlordCompactionScheduler.java](indexing-service/src/main/java/org/apache/druid/indexing/compact/OverlordCompactionScheduler.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/compact/ReindexingConfigBuilder.java](indexing-service/src/main/java/org/apache/druid/indexing/compact/ReindexingConfigBuilder.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/compact/ReindexingDeletionRuleOptimizer.java](indexing-service/src/main/java/org/apache/druid/indexing/compact/ReindexingDeletionRuleOptimizer.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/overlord/http/OverlordCompactionResource.java](indexing-service/src/main/java/org/apache/druid/indexing/overlord/http/OverlordCompactionResource.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/task/ClientCompactionTaskQuerySerdeTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/task/ClientCompactionTaskQuerySerdeTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/task/ClientKillUnusedSegmentsTaskQuerySerdeTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/task/ClientKillUnusedSegmentsTaskQuerySerdeTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/task/CompactionTaskParallelRunTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/task/CompactionTaskParallelRunTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/task/CompactionTaskTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/task/CompactionTaskTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/task/IndexTaskTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/task/IndexTaskTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/task/IngestionTestBase.java](indexing-service/src/test/java/org/apache/druid/indexing/common/task/IngestionTestBase.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/task/KillUnusedSegmentsTaskTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/task/KillUnusedSegmentsTaskTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/task/TaskSerdeTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/task/TaskSerdeTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/AbstractMultiPhaseParallelIndexingTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/AbstractMultiPhaseParallelIndexingTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/AbstractParallelIndexSupervisorTaskTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/AbstractParallelIndexSupervisorTaskTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/HashPartitionMultiPhaseParallelIndexingTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/HashPartitionMultiPhaseParallelIndexingTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/MultiPhaseParallelIndexingRowStatsTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/MultiPhaseParallelIndexingRowStatsTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/ParallelIndexSupervisorTaskKillTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/ParallelIndexSupervisorTaskKillTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/ParallelIndexSupervisorTaskResourceTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/ParallelIndexSupervisorTaskResourceTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/ParallelIndexSupervisorTaskSerdeTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/ParallelIndexSupervisorTaskSerdeTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/ParallelIndexSupervisorTaskTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/ParallelIndexSupervisorTaskTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/ParallelIndexTuningConfigTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/ParallelIndexTuningConfigTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/RangePartitionMultiPhaseParallelIndexingTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/RangePartitionMultiPhaseParallelIndexingTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/SinglePhaseParallelIndexingTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/SinglePhaseParallelIndexingTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/compact/CascadingReindexingTemplateTest.java](indexing-service/src/test/java/org/apache/druid/indexing/compact/CascadingReindexingTemplateTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/compact/CompactionSupervisorSpecTest.java](indexing-service/src/test/java/org/apache/druid/indexing/compact/CompactionSupervisorSpecTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/compact/OverlordCompactionSchedulerTest.java](indexing-service/src/test/java/org/apache/druid/indexing/compact/OverlordCompactionSchedulerTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/compact/ReindexingConfigBuilderTest.java](indexing-service/src/test/java/org/apache/druid/indexing/compact/ReindexingConfigBuilderTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/compact/ReindexingDeletionRuleOptimizerTest.java](indexing-service/src/test/java/org/apache/druid/indexing/compact/ReindexingDeletionRuleOptimizerTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/overlord/http/OverlordCompactionResourceTest.java](indexing-service/src/test/java/org/apache/druid/indexing/overlord/http/OverlordCompactionResourceTest.java)
- [processing/src/main/java/org/apache/druid/timeline/partition/NumberedOverwriteShardSpec.java](processing/src/main/java/org/apache/druid/timeline/partition/NumberedOverwriteShardSpec.java)
- [server/src/main/java/org/apache/druid/client/indexing/ClientKillUnusedSegmentsTaskQuery.java](server/src/main/java/org/apache/druid/client/indexing/ClientKillUnusedSegmentsTaskQuery.java)
- [server/src/main/java/org/apache/druid/rpc/indexing/OverlordClient.java](server/src/main/java/org/apache/druid/rpc/indexing/OverlordClient.java)
- [server/src/main/java/org/apache/druid/rpc/indexing/OverlordClientImpl.java](server/src/main/java/org/apache/druid/rpc/indexing/OverlordClientImpl.java)
- [server/src/main/java/org/apache/druid/server/compaction/BaseCandidateSearchPolicy.java](server/src/main/java/org/apache/druid/server/compaction/BaseCandidateSearchPolicy.java)
- [server/src/main/java/org/apache/druid/server/compaction/CompactionCandidate.java](server/src/main/java/org/apache/druid/server/compaction/CompactionCandidate.java)
- [server/src/main/java/org/apache/druid/server/compaction/CompactionCandidateSearchPolicy.java](server/src/main/java/org/apache/druid/server/compaction/CompactionCandidateSearchPolicy.java)
- [server/src/main/java/org/apache/druid/server/compaction/CompactionProgressResponse.java](server/src/main/java/org/apache/druid/server/compaction/CompactionProgressResponse.java)
- [server/src/main/java/org/apache/druid/server/compaction/CompactionRunSimulator.java](server/src/main/java/org/apache/druid/server/compaction/CompactionRunSimulator.java)
- [server/src/main/java/org/apache/druid/server/compaction/CompactionStatistics.java](server/src/main/java/org/apache/druid/server/compaction/CompactionStatistics.java)
- [server/src/main/java/org/apache/druid/server/compaction/CompactionStatus.java](server/src/main/java/org/apache/druid/server/compaction/CompactionStatus.java)
- [server/src/main/java/org/apache/druid/server/compaction/CompactionStatusResponse.java](server/src/main/java/org/apache/druid/server/compaction/CompactionStatusResponse.java)
- [server/src/main/java/org/apache/druid/server/compaction/CompactionStatusTracker.java](server/src/main/java/org/apache/druid/server/compaction/CompactionStatusTracker.java)
- [server/src/main/java/org/apache/druid/server/compaction/ComposingReindexingRuleProvider.java](server/src/main/java/org/apache/druid/server/compaction/ComposingReindexingRuleProvider.java)
- [server/src/main/java/org/apache/druid/server/compaction/DataSourceCompactibleSegmentIterator.java](server/src/main/java/org/apache/druid/server/compaction/DataSourceCompactibleSegmentIterator.java)
- [server/src/main/java/org/apache/druid/server/compaction/FixedIntervalOrderPolicy.java](server/src/main/java/org/apache/druid/server/compaction/FixedIntervalOrderPolicy.java)
- [server/src/main/java/org/apache/druid/server/compaction/InlineReindexingRuleProvider.java](server/src/main/java/org/apache/druid/server/compaction/InlineReindexingRuleProvider.java)
- [server/src/main/java/org/apache/druid/server/compaction/MostFragmentedIntervalFirstPolicy.java](server/src/main/java/org/apache/druid/server/compaction/MostFragmentedIntervalFirstPolicy.java)
- [server/src/main/java/org/apache/druid/server/compaction/ReindexingRuleProvider.java](server/src/main/java/org/apache/druid/server/compaction/ReindexingRuleProvider.java)
- [server/src/main/java/org/apache/druid/server/coordinator/AutoCompactionSnapshot.java](server/src/main/java/org/apache/druid/server/coordinator/AutoCompactionSnapshot.java)
- [server/src/main/java/org/apache/druid/server/coordinator/CatalogDataSourceCompactionConfig.java](server/src/main/java/org/apache/druid/server/coordinator/CatalogDataSourceCompactionConfig.java)
- [server/src/main/java/org/apache/druid/server/coordinator/DataSourceCompactionConfig.java](server/src/main/java/org/apache/druid/server/coordinator/DataSourceCompactionConfig.java)
- [server/src/main/java/org/apache/druid/server/coordinator/DruidCluster.java](server/src/main/java/org/apache/druid/server/coordinator/DruidCluster.java)
- [server/src/main/java/org/apache/druid/server/coordinator/DruidCoordinator.java](server/src/main/java/org/apache/druid/server/coordinator/DruidCoordinator.java)
- [server/src/main/java/org/apache/druid/server/coordinator/InlineSchemaDataSourceCompactionConfig.java](server/src/main/java/org/apache/druid/server/coordinator/InlineSchemaDataSourceCompactionConfig.java)
- [server/src/main/java/org/apache/druid/server/coordinator/balancer/CostBalancerStrategy.java](server/src/main/java/org/apache/druid/server/coordinator/balancer/CostBalancerStrategy.java)
- [server/src/main/java/org/apache/druid/server/coordinator/balancer/SegmentToMoveCalculator.java](server/src/main/java/org/apache/druid/server/coordinator/balancer/SegmentToMoveCalculator.java)
- [server/src/main/java/org/apache/druid/server/coordinator/duty/CompactSegments.java](server/src/main/java/org/apache/druid/server/coordinator/duty/CompactSegments.java)
- [server/src/main/java/org/apache/druid/server/coordinator/duty/MarkOvershadowedSegmentsAsUnused.java](server/src/main/java/org/apache/druid/server/coordinator/duty/MarkOvershadowedSegmentsAsUnused.java)
- [server/src/main/java/org/apache/druid/server/coordinator/duty/RunRules.java](server/src/main/java/org/apache/druid/server/coordinator/duty/RunRules.java)
- [server/src/main/java/org/apache/druid/server/coordinator/duty/UnloadUnusedSegments.java](server/src/main/java/org/apache/druid/server/coordinator/duty/UnloadUnusedSegments.java)
- [server/src/main/java/org/apache/druid/server/coordinator/loading/LoadQueueTaskMaster.java](server/src/main/java/org/apache/druid/server/coordinator/loading/LoadQueueTaskMaster.java)
- [server/src/main/java/org/apache/druid/server/coordinator/loading/SegmentReplicaCount.java](server/src/main/java/org/apache/druid/server/coordinator/loading/SegmentReplicaCount.java)
- [server/src/main/java/org/apache/druid/server/http/CoordinatorCompactionResource.java](server/src/main/java/org/apache/druid/server/http/CoordinatorCompactionResource.java)
- [server/src/test/java/org/apache/druid/client/indexing/ClientKillUnusedSegmentsTaskQueryTest.java](server/src/test/java/org/apache/druid/client/indexing/ClientKillUnusedSegmentsTaskQueryTest.java)
- [server/src/test/java/org/apache/druid/rpc/indexing/OverlordClientImplTest.java](server/src/test/java/org/apache/druid/rpc/indexing/OverlordClientImplTest.java)
- [server/src/test/java/org/apache/druid/server/compaction/CompactionRunSimulatorTest.java](server/src/test/java/org/apache/druid/server/compaction/CompactionRunSimulatorTest.java)
- [server/src/test/java/org/apache/druid/server/compaction/CompactionStatusTrackerTest.java](server/src/test/java/org/apache/druid/server/compaction/CompactionStatusTrackerTest.java)
- [server/src/test/java/org/apache/druid/server/compaction/ComposingReindexingRuleProviderTest.java](server/src/test/java/org/apache/druid/server/compaction/ComposingReindexingRuleProviderTest.java)
- [server/src/test/java/org/apache/druid/server/compaction/InlineReindexingRuleProviderTest.java](server/src/test/java/org/apache/druid/server/compaction/InlineReindexingRuleProviderTest.java)
- [server/src/test/java/org/apache/druid/server/compaction/MostFragmentedIntervalFirstPolicyTest.java](server/src/test/java/org/apache/druid/server/compaction/MostFragmentedIntervalFirstPolicyTest.java)
- [server/src/test/java/org/apache/druid/server/coordinator/AutoCompactionSnapshotTest.java](server/src/test/java/org/apache/druid/server/coordinator/AutoCompactionSnapshotTest.java)
- [server/src/test/java/org/apache/druid/server/coordinator/DruidCoordinatorTest.java](server/src/test/java/org/apache/druid/server/coordinator/DruidCoordinatorTest.java)
- [server/src/test/java/org/apache/druid/server/coordinator/balancer/SegmentToMoveCalculatorTest.java](server/src/test/java/org/apache/druid/server/coordinator/balancer/SegmentToMoveCalculatorTest.java)
- [server/src/test/java/org/apache/druid/server/coordinator/duty/CompactSegmentsTest.java](server/src/test/java/org/apache/druid/server/coordinator/duty/CompactSegmentsTest.java)
- [server/src/test/java/org/apache/druid/server/coordinator/loading/RoundRobinServerSelectorTest.java](server/src/test/java/org/apache/druid/server/coordinator/loading/RoundRobinServerSelectorTest.java)
- [server/src/test/java/org/apache/druid/server/coordinator/simulate/BalancingStrategiesTest.java](server/src/test/java/org/apache/druid/server/coordinator/simulate/BalancingStrategiesTest.java)
- [server/src/test/java/org/apache/druid/server/coordinator/simulate/CoordinatorSimulation.java](server/src/test/java/org/apache/druid/server/coordinator/simulate/CoordinatorSimulation.java)
- [server/src/test/java/org/apache/druid/server/coordinator/simulate/CoordinatorSimulationBaseTest.java](server/src/test/java/org/apache/druid/server/coordinator/simulate/CoordinatorSimulationBaseTest.java)
- [server/src/test/java/org/apache/druid/server/coordinator/simulate/CoordinatorSimulationBuilder.java](server/src/test/java/org/apache/druid/server/coordinator/simulate/CoordinatorSimulationBuilder.java)
- [server/src/test/java/org/apache/druid/server/coordinator/simulate/MarkSegmentsAsUnusedTest.java](server/src/test/java/org/apache/druid/server/coordinator/simulate/MarkSegmentsAsUnusedTest.java)
- [server/src/test/java/org/apache/druid/server/coordinator/simulate/SegmentBalancingTest.java](server/src/test/java/org/apache/druid/server/coordinator/simulate/SegmentBalancingTest.java)
- [server/src/test/java/org/apache/druid/server/coordinator/simulate/SegmentLoadingTest.java](server/src/test/java/org/apache/druid/server/coordinator/simulate/SegmentLoadingTest.java)
- [server/src/test/java/org/apache/druid/server/coordinator/simulate/TestServerInventoryView.java](server/src/test/java/org/apache/druid/server/coordinator/simulate/TestServerInventoryView.java)
- [server/src/test/java/org/apache/druid/server/http/CoordinatorCompactionResourceTest.java](server/src/test/java/org/apache/druid/server/http/CoordinatorCompactionResourceTest.java)
- [services/src/main/java/org/apache/druid/cli/CliCoordinator.java](services/src/main/java/org/apache/druid/cli/CliCoordinator.java)

</details>



Segment compaction in Apache Druid is a specialized ingestion process that reads existing segments from a datasource and rewrites them into new segments, typically to optimize segment size, adjust partitioning, or apply data lifecycle changes like rollups and coarsening [docs/data-management/automatic-compaction.md:25-30](). This page details the architectural components, task execution flows, and management duties that govern both automatic and manual compaction.

## Compaction Architecture

Druid supports two primary mechanisms for orchestrating automatic compaction: **Coordinator Duties** and **Compaction Supervisors** on the Overlord [docs/data-management/automatic-compaction.md:31-35]().

### 1. Coordinator-Based Compaction
The `DruidCoordinator` runs a recurring duty called `CompactSegments` [server/src/main/java/org/apache/druid/server/coordinator/duty/CompactSegments.java:79-80](). This duty identifies segments that do not match the configured target state (e.g., segments that are too small or have incorrect granularity) and submits `CompactionTask` objects to the Overlord [server/src/main/java/org/apache/druid/server/coordinator/duty/CompactSegments.java:142-147]().

### 2. Overlord-Based Compaction (Supervisors)
The recommended approach uses the `autocompact` supervisor type on the Overlord [docs/data-management/automatic-compaction.md:89-91](). It provides better reactivity by submitting tasks as soon as compaction slots become available and supports advanced features like the MSQ (Multi-Stage Query) engine for compaction [docs/data-management/automatic-compaction.md:93-97](). The `OverlordCompactionScheduler` manages the lifecycle of these supervisors [indexing-service/src/main/java/org/apache/druid/indexing/compact/OverlordCompactionScheduler.java]().

### System Component Interaction

The following diagram illustrates the flow of a compaction request from the Coordinator to the Indexing service.

**Title: Compaction Orchestration Flow**
```mermaid
graph TD
    subgraph "Coordinator (Leader)"
        A["DruidCoordinator"] -- "executes" --> B["CompactSegments (Duty)"]
        B -- "polls" --> C["CompactionStatusTracker"]
        B -- "finds candidates" --> D["CompactionSegmentIterator"]
    end

    subgraph "Overlord"
        E["OverlordClient"] -- "receives" --> F["CompactionTask (POST /druid/indexer/v1/task)"]
        F -- "allocates" --> G["CompactionSlotManager"]
    end

    subgraph "Indexing Service"
        H["CompactionTask"] -- "spawns" --> I["ParallelIndexSupervisorTask"]
        I -- "runs" --> J["IndexTask (Subtasks)"]
    end

    D -- "submitTask()" --> E
```
Sources: [server/src/main/java/org/apache/druid/server/coordinator/DruidCoordinator.java:67-71](), [server/src/main/java/org/apache/druid/server/coordinator/duty/CompactSegments.java:168-175](), [indexing-service/src/main/java/org/apache/druid/indexing/common/task/CompactionTask.java:143-146]()

---

## The CompactionTask

The `CompactionTask` is the primary unit of work for merging segments. It extends `AbstractBatchIndexTask` and acts as a wrapper that can launch multiple `IndexTask` instances to perform the actual data processing [indexing-service/src/main/java/org/apache/druid/indexing/common/task/CompactionTask.java:143-149]().

### Key Functions and Lifecycle
- **Segment Discovery**: The task identifies segments to compact using a `SegmentProvider`, which can fetch segments by interval or specific segment IDs [indexing-service/src/main/java/org/apache/druid/indexing/common/task/CompactionTask.java:710-720]().
- **Tuning Configuration**: It uses `ParallelIndexTuningConfig` to manage resource allocation, such as the number of concurrent subtasks (`maxNumConcurrentSubTasks`) [indexing-service/src/main/java/org/apache/druid/indexing/common/task/CompactionTask.java:62-63]().
- **Data Flow**: It reads from `DruidInputSource` (which reads existing segments) and writes back to the same datasource [indexing-service/src/main/java/org/apache/druid/indexing/common/task/CompactionTask.java:79-80]().
- **Upgrading Segments**: During execution, it may use `MarkSegmentToUpgradeAction` to handle versioning transitions [indexing-service/src/main/java/org/apache/druid/indexing/common/task/CompactionTask.java:58-60]().

### Code Entity Mapping
| Code Entity | Role |
| :--- | :--- |
| `CompactionTask` | Top-level task submitted to Overlord [indexing-service/src/main/java/org/apache/druid/indexing/common/task/CompactionTask.java:143]() |
| `ClientCompactionTaskQuery` | The JSON-serializable request object for compaction [indexing-service/src/main/java/org/apache/druid/indexing/common/task/CompactionTask.java:139-141]() |
| `NativeCompactionRunner` | Logic for executing compaction using Druid's native batch engine [indexing-service/src/main/java/org/apache/druid/indexing/common/task/CompactionTask.java:74]() |
| `ParallelIndexSupervisorTask` | Orchestrates parallel subtasks if `maxNumConcurrentSubTasks` > 1 [indexing-service/src/main/java/org/apache/druid/indexing/common/task/batch/parallel/ParallelIndexSupervisorTask.java:137-140]() |

---

## Auto-Compaction Policies and Search

The `CompactSegments` duty uses a `CompactionSegmentIterator` to prioritize which segments need compaction first [server/src/main/java/org/apache/druid/server/coordinator/duty/CompactSegments.java:51-52]().

### Search Policies
1. **NewestSegmentFirstPolicy**: Prioritizes the most recent data for compaction [server/src/main/java/org/apache/druid/server/compaction/NewestSegmentFirstPolicy.java]().
2. **MostFragmentedIntervalFirstPolicy**: Prioritizes intervals with the highest number of small segments to maximize the impact on query performance [server/src/main/java/org/apache/druid/server/compaction/MostFragmentedIntervalFirstPolicy.java]().

### Compaction State Tracking
To avoid redundant compaction, the system stores a "fingerprint" of the indexing state. The `CompactionStatusTracker` monitors the `CompactionStatus` of various datasource intervals [server/src/main/java/org/apache/druid/server/compaction/CompactionStatusTracker.java](). If the current segments in an interval already match the target `DataSourceCompactionConfig`, they are skipped [server/src/main/java/org/apache/druid/server/coordinator/duty/CompactSegments.java:155-160]().

**Title: Compaction Decision Logic**
```mermaid
flowchart TD
    node_start["DruidCoordinator Duty Loop"] --> node_duty["CompactSegments.run()"]
    node_duty --> node_config["Fetch DruidCompactionConfig"]
    node_config --> node_iter["PriorityBasedCompactionSegmentIterator.next()"]
    node_iter --> node_check["CompactionStatusTracker.checkStatus()"]
    node_check -- "Already Compacted" --> node_skip["Skip Interval"]
    node_check -- "Needs Compaction" --> node_submit["Submit CompactionTask to Overlord"]
    node_submit --> node_slots["Overlord: Check CompactionSlotManager"]
```
Sources: [server/src/main/java/org/apache/druid/server/coordinator/duty/CompactSegments.java:124-140](), [server/src/main/java/org/apache/druid/server/compaction/CompactionStatusTracker.java](), [server/src/main/java/org/apache/druid/server/compaction/PriorityBasedCompactionSegmentIterator.java:57]()

---

## Cascading Reindexing

Cascading reindexing allows for complex data lifecycle management by applying a sequence of reindexing rules as data ages [docs/data-management/automatic-compaction.md:86-88](). This is implemented via the `CascadingReindexingTemplate` [indexing-service/src/main/java/org/apache/druid/indexing/compact/CascadingReindexingTemplate.java]().

**Key capabilities:**
- **Granularity Coarsening**: Transitioning data from `HOUR` to `DAY` granularity as it moves out of a "hot" window [indexing-service/src/main/java/org/apache/druid/indexing/compact/CascadingReindexingTemplate.java]().
- **Data Deletion**: Dropping specific columns or rows based on age using `ReindexingDeletionRule` [embedded-tests/src/test/java/org/apache/druid/testing/embedded/compact/CompactionSupervisorTest.java:74]().
- **Partitioning Changes**: Moving from `dynamic` partitioning to `hashed` or `range` partitioning for older, stable data [embedded-tests/src/test/java/org/apache/druid/testing/embedded/compact/CompactionSupervisorTest.java:76]().

---

## Segment Deletion Workflows

Data management also includes the permanent removal of segments that are no longer needed. This is handled by a separate set of Coordinator duties.

### 1. Mark Unused
Segments are first marked as "unused" in the metadata store.
- **MarkOvershadowedSegmentsAsUnused**: Identifies segments that have been replaced by newer versions (e.g., after a successful compaction) and marks them as unused [server/src/main/java/org/apache/druid/server/coordinator/DruidCoordinator.java:82]().
- **MarkEternityTombstonesAsUnused**: Cleans up tombstones that cover infinite time ranges [server/src/main/java/org/apache/druid/server/coordinator/DruidCoordinator.java:81]().

### 2. Kill Tasks
Once marked unused, segments are physically deleted from deep storage and metadata via `KillUnusedSegments` [server/src/main/java/org/apache/druid/server/coordinator/duty/KillUnusedSegments.java](). This duty submits a `KillUnusedSegmentsTask` to the Overlord [indexing-service/src/main/java/org/apache/druid/indexing/common/task/KillUnusedSegmentsTask.java]().

| Duty Class | Function |
| :--- | :--- |
| `KillUnusedSegments` | Coordinator duty that finds unused segments and triggers deletion [server/src/main/java/org/apache/druid/server/coordinator/duty/KillUnusedSegments.java]() |
| `KillUnusedSegmentsTask` | Indexing task that performs the actual deletion from deep storage [indexing-service/src/main/java/org/apache/druid/indexing/common/task/KillUnusedSegmentsTask.java]() |
| `KillStalePendingSegments` | Cleans up entries in the `pendingSegments` table for tasks that never completed [server/src/main/java/org/apache/druid/server/coordinator/duty/KillStalePendingSegments.java:77]() |

Sources: [server/src/main/java/org/apache/druid/server/coordinator/DruidCoordinator.java:73-86](), [indexing-service/src/main/java/org/apache/druid/indexing/common/task/KillUnusedSegmentsTask.java:45-50]()

---

# Page: Query System

# Query System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/src/test/java/org/apache/druid/benchmark/SinkQuerySegmentWalkerBenchmark.java](benchmarks/src/test/java/org/apache/druid/benchmark/SinkQuerySegmentWalkerBenchmark.java)
- [benchmarks/src/test/java/org/apache/druid/benchmark/query/CachingClusteredClientBenchmark.java](benchmarks/src/test/java/org/apache/druid/benchmark/query/CachingClusteredClientBenchmark.java)
- [docs/api-reference/dynamic-configuration-api.md](docs/api-reference/dynamic-configuration-api.md)
- [docs/querying/datasource.md](docs/querying/datasource.md)
- [docs/querying/query-context-reference.md](docs/querying/query-context-reference.md)
- [docs/querying/query-context.md](docs/querying/query-context.md)
- [docs/querying/sql.md](docs/querying/sql.md)
- [docs/tutorials/tutorial-unnest-arrays.md](docs/tutorials/tutorial-unnest-arrays.md)
- [embedded-tests/src/test/java/org/apache/druid/testing/embedded/server/EmbeddedBrokerDynamicConfigTest.java](embedded-tests/src/test/java/org/apache/druid/testing/embedded/server/EmbeddedBrokerDynamicConfigTest.java)
- [extensions-contrib/moving-average-query/src/test/java/org/apache/druid/query/movingaverage/MovingAverageQueryTest.java](extensions-contrib/moving-average-query/src/test/java/org/apache/druid/query/movingaverage/MovingAverageQueryTest.java)
- [processing/src/main/java/org/apache/druid/query/BaseQuery.java](processing/src/main/java/org/apache/druid/query/BaseQuery.java)
- [processing/src/main/java/org/apache/druid/query/Query.java](processing/src/main/java/org/apache/druid/query/Query.java)
- [processing/src/main/java/org/apache/druid/query/QueryContext.java](processing/src/main/java/org/apache/druid/query/QueryContext.java)
- [processing/src/main/java/org/apache/druid/query/QueryContexts.java](processing/src/main/java/org/apache/druid/query/QueryContexts.java)
- [processing/src/main/java/org/apache/druid/query/search/SearchQuery.java](processing/src/main/java/org/apache/druid/query/search/SearchQuery.java)
- [processing/src/main/java/org/apache/druid/query/select/SelectQuery.java](processing/src/main/java/org/apache/druid/query/select/SelectQuery.java)
- [processing/src/main/java/org/apache/druid/query/spec/SpecificSegmentQueryRunner.java](processing/src/main/java/org/apache/druid/query/spec/SpecificSegmentQueryRunner.java)
- [processing/src/test/java/org/apache/druid/query/QueryContextTest.java](processing/src/test/java/org/apache/druid/query/QueryContextTest.java)
- [processing/src/test/java/org/apache/druid/query/QueryContextsTest.java](processing/src/test/java/org/apache/druid/query/QueryContextsTest.java)
- [processing/src/test/java/org/apache/druid/query/spec/SpecificSegmentQueryRunnerTest.java](processing/src/test/java/org/apache/druid/query/spec/SpecificSegmentQueryRunnerTest.java)
- [server/src/main/java/org/apache/druid/client/CachingClusteredClient.java](server/src/main/java/org/apache/druid/client/CachingClusteredClient.java)
- [server/src/main/java/org/apache/druid/server/BrokerQueryResource.java](server/src/main/java/org/apache/druid/server/BrokerQueryResource.java)
- [server/src/main/java/org/apache/druid/server/ClientQuerySegmentWalker.java](server/src/main/java/org/apache/druid/server/ClientQuerySegmentWalker.java)
- [server/src/main/java/org/apache/druid/server/DefaultQueryBlocklistRule.java](server/src/main/java/org/apache/druid/server/DefaultQueryBlocklistRule.java)
- [server/src/main/java/org/apache/druid/server/QueryBlocklistRule.java](server/src/main/java/org/apache/druid/server/QueryBlocklistRule.java)
- [server/src/main/java/org/apache/druid/server/QueryLifecycle.java](server/src/main/java/org/apache/druid/server/QueryLifecycle.java)
- [server/src/main/java/org/apache/druid/server/QueryLifecycleFactory.java](server/src/main/java/org/apache/druid/server/QueryLifecycleFactory.java)
- [server/src/main/java/org/apache/druid/server/QueryResource.java](server/src/main/java/org/apache/druid/server/QueryResource.java)
- [server/src/main/java/org/apache/druid/server/QueryResourceQueryResultPusherFactory.java](server/src/main/java/org/apache/druid/server/QueryResourceQueryResultPusherFactory.java)
- [server/src/main/java/org/apache/druid/server/QueryResultPusher.java](server/src/main/java/org/apache/druid/server/QueryResultPusher.java)
- [server/src/main/java/org/apache/druid/server/QueryScheduler.java](server/src/main/java/org/apache/druid/server/QueryScheduler.java)
- [server/src/main/java/org/apache/druid/server/QuerySchedulerConfig.java](server/src/main/java/org/apache/druid/server/QuerySchedulerConfig.java)
- [server/src/main/java/org/apache/druid/server/QuerySchedulerProvider.java](server/src/main/java/org/apache/druid/server/QuerySchedulerProvider.java)
- [server/src/main/java/org/apache/druid/server/ResourceIOReaderWriterFactory.java](server/src/main/java/org/apache/druid/server/ResourceIOReaderWriterFactory.java)
- [server/src/main/java/org/apache/druid/server/broker/BrokerDynamicConfig.java](server/src/main/java/org/apache/druid/server/broker/BrokerDynamicConfig.java)
- [server/src/main/java/org/apache/druid/server/broker/PerSegmentTimeoutConfig.java](server/src/main/java/org/apache/druid/server/broker/PerSegmentTimeoutConfig.java)
- [server/src/test/java/org/apache/druid/client/CachingClusteredClientFunctionalityTest.java](server/src/test/java/org/apache/druid/client/CachingClusteredClientFunctionalityTest.java)
- [server/src/test/java/org/apache/druid/client/CachingClusteredClientPerfTest.java](server/src/test/java/org/apache/druid/client/CachingClusteredClientPerfTest.java)
- [server/src/test/java/org/apache/druid/client/CachingClusteredClientTest.java](server/src/test/java/org/apache/druid/client/CachingClusteredClientTest.java)
- [server/src/test/java/org/apache/druid/server/ClientQuerySegmentWalkerTest.java](server/src/test/java/org/apache/druid/server/ClientQuerySegmentWalkerTest.java)
- [server/src/test/java/org/apache/druid/server/PerSegmentTimeoutInjectionTest.java](server/src/test/java/org/apache/druid/server/PerSegmentTimeoutInjectionTest.java)
- [server/src/test/java/org/apache/druid/server/QueryBlocklistRuleTest.java](server/src/test/java/org/apache/druid/server/QueryBlocklistRuleTest.java)
- [server/src/test/java/org/apache/druid/server/QueryLifecycleTest.java](server/src/test/java/org/apache/druid/server/QueryLifecycleTest.java)
- [server/src/test/java/org/apache/druid/server/QueryResourceTest.java](server/src/test/java/org/apache/druid/server/QueryResourceTest.java)
- [server/src/test/java/org/apache/druid/server/QueryResultPusherTest.java](server/src/test/java/org/apache/druid/server/QueryResultPusherTest.java)
- [server/src/test/java/org/apache/druid/server/QuerySchedulerTest.java](server/src/test/java/org/apache/druid/server/QuerySchedulerTest.java)
- [server/src/test/java/org/apache/druid/server/QueryStackTests.java](server/src/test/java/org/apache/druid/server/QueryStackTests.java)
- [server/src/test/java/org/apache/druid/server/broker/BrokerDynamicConfigTest.java](server/src/test/java/org/apache/druid/server/broker/BrokerDynamicConfigTest.java)
- [server/src/test/java/org/apache/druid/server/broker/PerSegmentTimeoutConfigTest.java](server/src/test/java/org/apache/druid/server/broker/PerSegmentTimeoutConfigTest.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/expression/DruidLiteral.java](sql/src/main/java/org/apache/druid/sql/calcite/expression/DruidLiteral.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/expression/Expressions.java](sql/src/main/java/org/apache/druid/sql/calcite/expression/Expressions.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/expression/builtin/ScalarInArrayOperatorConversion.java](sql/src/main/java/org/apache/druid/sql/calcite/expression/builtin/ScalarInArrayOperatorConversion.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/expression/builtin/TimeArithmeticOperatorConversion.java](sql/src/main/java/org/apache/druid/sql/calcite/expression/builtin/TimeArithmeticOperatorConversion.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/planner/Calcites.java](sql/src/main/java/org/apache/druid/sql/calcite/planner/Calcites.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/planner/DruidOperatorTable.java](sql/src/main/java/org/apache/druid/sql/calcite/planner/DruidOperatorTable.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/planner/PlannerConfig.java](sql/src/main/java/org/apache/druid/sql/calcite/planner/PlannerConfig.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidCorrelateUnnestRel.java](sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidCorrelateUnnestRel.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidJoinQueryRel.java](sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidJoinQueryRel.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidOuterQueryRel.java](sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidOuterQueryRel.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidQuery.java](sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidQuery.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidQueryRel.java](sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidQueryRel.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidRel.java](sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidRel.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidUnionDataSourceRel.java](sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidUnionDataSourceRel.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidUnionRel.java](sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidUnionRel.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/rel/PartialDruidQuery.java](sql/src/main/java/org/apache/druid/sql/calcite/rel/PartialDruidQuery.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/rule/DruidJoinRule.java](sql/src/main/java/org/apache/druid/sql/calcite/rule/DruidJoinRule.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/rule/DruidRules.java](sql/src/main/java/org/apache/druid/sql/calcite/rule/DruidRules.java)
- [sql/src/main/java/org/apache/druid/sql/http/SqlResource.java](sql/src/main/java/org/apache/druid/sql/http/SqlResource.java)
- [sql/src/main/java/org/apache/druid/sql/http/SqlResourceQueryResultPusher.java](sql/src/main/java/org/apache/druid/sql/http/SqlResourceQueryResultPusher.java)
- [sql/src/main/java/org/apache/druid/sql/http/SqlResourceQueryResultPusherFactory.java](sql/src/main/java/org/apache/druid/sql/http/SqlResourceQueryResultPusherFactory.java)
- [sql/src/test/java/org/apache/druid/sql/avatica/DruidAvaticaHandlerTest.java](sql/src/test/java/org/apache/druid/sql/avatica/DruidAvaticaHandlerTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/BaseCalciteQueryTest.java](sql/src/test/java/org/apache/druid/sql/calcite/BaseCalciteQueryTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/CalciteArraysQueryTest.java](sql/src/test/java/org/apache/druid/sql/calcite/CalciteArraysQueryTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/CalciteJoinQueryTest.java](sql/src/test/java/org/apache/druid/sql/calcite/CalciteJoinQueryTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/CalciteQueryTest.java](sql/src/test/java/org/apache/druid/sql/calcite/CalciteQueryTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/CalciteSelectQueryTest.java](sql/src/test/java/org/apache/druid/sql/calcite/CalciteSelectQueryTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/expression/DruidExpressionTest.java](sql/src/test/java/org/apache/druid/sql/calcite/expression/DruidExpressionTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/expression/ExpressionsTest.java](sql/src/test/java/org/apache/druid/sql/calcite/expression/ExpressionsTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/planner/CalcitesTest.java](sql/src/test/java/org/apache/druid/sql/calcite/planner/CalcitesTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/rule/DruidJoinRuleTest.java](sql/src/test/java/org/apache/druid/sql/calcite/rule/DruidJoinRuleTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/util/CalciteTests.java](sql/src/test/java/org/apache/druid/sql/calcite/util/CalciteTests.java)
- [sql/src/test/java/org/apache/druid/sql/http/SqlResourceTest.java](sql/src/test/java/org/apache/druid/sql/http/SqlResourceTest.java)
- [web-console/src/dialogs/broker-dynamic-config-dialog/broker-dynamic-config-completions.ts](web-console/src/dialogs/broker-dynamic-config-dialog/broker-dynamic-config-completions.ts)
- [web-console/src/dialogs/edit-context-dialog/query-context-completions.ts](web-console/src/dialogs/edit-context-dialog/query-context-completions.ts)
- [web-console/src/druid-models/broker-dynamic-config/broker-dynamic-config.tsx](web-console/src/druid-models/broker-dynamic-config/broker-dynamic-config.tsx)

</details>



The Query System is the set of components responsible for parsing, planning, and executing analytic queries in Druid. It supports two primary interfaces: **Druid SQL** (powered by Apache Calcite) and **Native JSON Queries**. Both paths converge into a unified execution pipeline that distributes work across the cluster.

## Query Lifecycle and Orchestration

The lifecycle of a query is managed by the `QueryLifecycle` class, which ensures a query progresses through initialization, authorization, execution, and logging in a strict order [[server/src/main/java/org/apache/druid/server/QueryLifecycle.java:77-85]]().

### Query Execution Flow
The following diagram bridges the high-level request path to the specific code entities responsible for processing.

```mermaid
graph TD
    subgraph "Entry Points"
        QR["QueryResource (Native)"]
        SR["SqlResource (SQL)"]
        AH["DruidAvaticaHandler (JDBC)"]
    end

    subgraph "Orchestration & Planning"
        QL["QueryLifecycle"]
        DP["DruidPlanner"]
        QS["QueryScheduler"]
    end

    subgraph "Execution & Distribution"
        CQSW["ClientQuerySegmentWalker"]
        CCC["CachingClusteredClient"]
        LQSW["LocalQuerySegmentWalker"]
    end

    QR -- "JSON Query" --> QL
    SR -- "SQL String" --> DP
    AH -- "JDBC/Avatica" --> DP
    DP -- "DruidQuery" --> QL
    QL -- "Priority/Laning" --> QS
    QS -- "run()" --> CQSW
    CQSW -- "Remote Segments" --> CCC
    CQSW -- "Local/Global" --> LQSW
```

- **`QueryResource`**: The REST endpoint for native JSON queries at `/druid/v2/` [[server/src/main/java/org/apache/druid/server/QueryResource.java:69-70]]().
- **`SqlResource`**: The REST endpoint for SQL queries at `/druid/v2/sql/` [[sql/src/main/java/org/apache/druid/sql/http/SqlResource.java:1-50]]().
- **`DruidAvaticaHandler`**: Implements the Avatica-based JDBC implementation for Druid SQL [[sql/src/test/java/org/apache/druid/sql/avatica/DruidAvaticaHandlerTest.java:147-150]]().
- **`QueryScheduler`**: Handles query prioritization, laning (resource isolation), and cancellation [[server/src/main/java/org/apache/druid/server/QueryScheduler.java:1-100]]().
- **`ClientQuerySegmentWalker`**: The primary query handler on the Broker. It decides whether to run a query on the cluster, locally, or to inline subqueries [[server/src/main/java/org/apache/druid/server/ClientQuerySegmentWalker.java:91-99]]().

Sources: `QueryLifecycle.java`, `QueryResource.java`, `SqlResource.java`, `DruidAvaticaHandlerTest.java`, `ClientQuerySegmentWalker.java`

## Query Context and Configuration

Query behavior is heavily influenced by the **Query Context**, a map of key-value pairs that provide fine-grained control over execution [[processing/src/main/java/org/apache/druid/query/QueryContexts.java:42-43]]().

| Parameter | Key Constant | Description |
|:---|:---|:---|
| **Priority** | `PRIORITY_KEY` | Sets query priority for the `QueryScheduler` [[processing/src/main/java/org/apache/druid/query/QueryContexts.java:45]](). |
| **Timeout** | `TIMEOUT_KEY` | Total query execution timeout [[processing/src/main/java/org/apache/druid/query/QueryContexts.java:47]](). |
| **Vectorize** | `VECTORIZE_KEY` | Enables vectorized execution for supported engines [[processing/src/main/java/org/apache/druid/query/QueryContexts.java:56]](). |
| **Subquery Limit**| `MAX_SUBQUERY_ROWS_KEY` | Guardrail for subquery result sizes [[processing/src/main/java/org/apache/druid/query/QueryContexts.java:59]](). |
| **Parallel Merge**| `BROKER_PARALLEL_MERGE_KEY` | Enables multi-threaded result merging on the Broker [[processing/src/main/java/org/apache/druid/query/QueryContexts.java:52]](). |
| **SQL Time Zone** | `sqlTimeZone` | Configures the time zone for SQL planning and analysis [[docs/querying/query-context.md:73]](). |

For a full guide on using these, see the [Query Context Reference](docs/querying/query-context.md).

Sources: `QueryContexts.java`, `query-context.md`

## Sub-System Details

The Query System is divided into several specialized functional areas:

### [SQL Query Processing](#4.1)
Druid integrates **Apache Calcite** to provide a SQL layer [[docs/querying/sql.md:31-33]](). The `DruidPlanner` translates SQL into a `DruidQuery` object, which encapsulates the native query and its output signature [[sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidQuery.java:126-155]](). The `DruidOperatorTable` maps SQL operators to Druid-specific implementations [[sql/src/main/java/org/apache/druid/sql/calcite/planner/DruidOperatorTable.java:21-30]]().
For details, see [SQL Query Processing](#4.1).

### [System Schema and Metadata Tables](#4.2)
Druid exposes cluster state (segments, tasks, servers) through the `sys` schema [[sql/src/test/java/org/apache/druid/sql/calcite/util/CalciteTests.java:91]](). This allows users to query operational metadata using standard SQL from the `INFORMATION_SCHEMA` or `sys` schemas [[docs/querying/sql.md:84-85]]().
For details, see [System Schema and Metadata Tables](#4.2).

### [Native Query Types](#4.3)
Native queries are JSON-based and map directly to Druid's internal execution engines. Key types include:
- **GroupByQuery**: General purpose multi-dimensional grouping [[sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidQuery.java:68]]().
- **ScanQuery**: Streaming retrieval of raw rows [[sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidQuery.java:80]]().
- **TimeseriesQuery**: Optimized time-bucketed aggregations [[sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidQuery.java:83]]().
- **TopNQuery**: Approximate ordered results for high-cardinality dimensions [[sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidQuery.java:88]]().
For details, see [Native Query Types](#4.3).

### [Segment Storage and Loading](#4.4)
Queries execute against **Segments**. This sub-system manages how segments are fetched from deep storage and cached on nodes. The `TimelineServerView` is used to track segment availability across the cluster [[server/src/main/java/org/apache/druid/client/CachingClusteredClient.java:116-120]]().
For details, see [Segment Storage and Loading](#4.4).

### [Expressions, Functions, and Filters](#4.5)
The query system supports a rich set of scalar functions and filters. `DruidExpression` represents the logic for these transformations [[sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidQuery.java:97]](). Support includes array functions [[sql/src/test/java/org/apache/druid/sql/calcite/CalciteArraysQueryTest.java:125-130]]() and complex join conditions [[sql/src/test/java/org/apache/druid/sql/calcite/CalciteJoinQueryTest.java:133-136]]().
For details, see [Expressions, Functions, and Filters](#4.5).

## Result Merging and Distribution

The `CachingClusteredClient` is responsible for fanning out queries to the relevant data nodes (Historicals and Realtime tasks). Results are merged back on the Broker, potentially using a `ForkJoinPool` for parallel merging if `enableParallelMerge` is enabled in the query context [[processing/src/main/java/org/apache/druid/query/QueryContexts.java:52]]().

### Distribution Component Mapping
```mermaid
graph LR
    subgraph "Broker"
        CCC["CachingClusteredClient"]
        PM["ParallelMerge (Optional)"]
    end

    subgraph "Data Nodes"
        HIST["Historical Node"]
        RT["Real-time Task"]
    end

    CCC -- "QueryRequest" --> HIST
    CCC -- "QueryRequest" --> RT
    HIST -- "Result Frames" --> PM
    RT -- "Result Frames" --> PM
    PM -- "Final Result" --> User
```

Sources: `CachingClusteredClient.java`, `QueryContexts.java`, `DruidQuery.java`

---

# Page: SQL Query Processing

# SQL Query Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/querying/datasource.md](docs/querying/datasource.md)
- [docs/querying/sql-translation.md](docs/querying/sql-translation.md)
- [docs/querying/sql.md](docs/querying/sql.md)
- [docs/tutorials/tutorial-unnest-arrays.md](docs/tutorials/tutorial-unnest-arrays.md)
- [processing/src/main/java/org/apache/druid/data/input/impl/HttpEntity.java](processing/src/main/java/org/apache/druid/data/input/impl/HttpEntity.java)
- [processing/src/main/java/org/apache/druid/data/input/impl/HttpInputSource.java](processing/src/main/java/org/apache/druid/data/input/impl/HttpInputSource.java)
- [processing/src/main/java/org/apache/druid/data/input/impl/HttpInputSourceConfig.java](processing/src/main/java/org/apache/druid/data/input/impl/HttpInputSourceConfig.java)
- [processing/src/main/java/org/apache/druid/data/input/impl/InputEntityIteratingReader.java](processing/src/main/java/org/apache/druid/data/input/impl/InputEntityIteratingReader.java)
- [processing/src/main/java/org/apache/druid/java/util/common/parsers/CloseableIterator.java](processing/src/main/java/org/apache/druid/java/util/common/parsers/CloseableIterator.java)
- [processing/src/main/java/org/apache/druid/metadata/DefaultPasswordProvider.java](processing/src/main/java/org/apache/druid/metadata/DefaultPasswordProvider.java)
- [processing/src/main/java/org/apache/druid/query/DefaultQueryConfig.java](processing/src/main/java/org/apache/druid/query/DefaultQueryConfig.java)
- [processing/src/main/java/org/apache/druid/query/operator/window/WindowFrame.java](processing/src/main/java/org/apache/druid/query/operator/window/WindowFrame.java)
- [processing/src/main/java/org/apache/druid/query/operator/window/WindowFramedAggregateProcessor.java](processing/src/main/java/org/apache/druid/query/operator/window/WindowFramedAggregateProcessor.java)
- [processing/src/main/java/org/apache/druid/query/rowsandcols/semantic/DefaultFramedOnHeapAggregatable.java](processing/src/main/java/org/apache/druid/query/rowsandcols/semantic/DefaultFramedOnHeapAggregatable.java)
- [processing/src/test/java/org/apache/druid/data/input/impl/HttpEntityTest.java](processing/src/test/java/org/apache/druid/data/input/impl/HttpEntityTest.java)
- [processing/src/test/java/org/apache/druid/data/input/impl/HttpInputSourceConfigTest.java](processing/src/test/java/org/apache/druid/data/input/impl/HttpInputSourceConfigTest.java)
- [processing/src/test/java/org/apache/druid/data/input/impl/HttpInputSourceTest.java](processing/src/test/java/org/apache/druid/data/input/impl/HttpInputSourceTest.java)
- [processing/src/test/java/org/apache/druid/data/input/impl/InputEntityIteratingReaderTest.java](processing/src/test/java/org/apache/druid/data/input/impl/InputEntityIteratingReaderTest.java)
- [processing/src/test/java/org/apache/druid/java/util/common/parsers/CloseableIteratorTest.java](processing/src/test/java/org/apache/druid/java/util/common/parsers/CloseableIteratorTest.java)
- [processing/src/test/java/org/apache/druid/query/operator/window/WindowFramedAggregateProcessorTest.java](processing/src/test/java/org/apache/druid/query/operator/window/WindowFramedAggregateProcessorTest.java)
- [processing/src/test/java/org/apache/druid/query/rowsandcols/semantic/FramedOnHeapAggregatableTest.java](processing/src/test/java/org/apache/druid/query/rowsandcols/semantic/FramedOnHeapAggregatableTest.java)
- [server/src/main/java/org/apache/druid/catalog/model/table/HttpInputSourceDefn.java](server/src/main/java/org/apache/druid/catalog/model/table/HttpInputSourceDefn.java)
- [server/src/test/java/org/apache/druid/catalog/model/table/ExternalTableTest.java](server/src/test/java/org/apache/druid/catalog/model/table/ExternalTableTest.java)
- [sql/src/main/codegen/config.fmpp](sql/src/main/codegen/config.fmpp)
- [sql/src/main/codegen/includes/common.ftl](sql/src/main/codegen/includes/common.ftl)
- [sql/src/main/codegen/includes/explain.ftl](sql/src/main/codegen/includes/explain.ftl)
- [sql/src/main/codegen/includes/replace.ftl](sql/src/main/codegen/includes/replace.ftl)
- [sql/src/main/java/org/apache/druid/sql/AbstractStatement.java](sql/src/main/java/org/apache/druid/sql/AbstractStatement.java)
- [sql/src/main/java/org/apache/druid/sql/DirectStatement.java](sql/src/main/java/org/apache/druid/sql/DirectStatement.java)
- [sql/src/main/java/org/apache/druid/sql/HttpStatement.java](sql/src/main/java/org/apache/druid/sql/HttpStatement.java)
- [sql/src/main/java/org/apache/druid/sql/PreparedStatement.java](sql/src/main/java/org/apache/druid/sql/PreparedStatement.java)
- [sql/src/main/java/org/apache/druid/sql/SqlToolbox.java](sql/src/main/java/org/apache/druid/sql/SqlToolbox.java)
- [sql/src/main/java/org/apache/druid/sql/avatica/AbstractDruidJdbcStatement.java](sql/src/main/java/org/apache/druid/sql/avatica/AbstractDruidJdbcStatement.java)
- [sql/src/main/java/org/apache/druid/sql/avatica/DruidConnection.java](sql/src/main/java/org/apache/druid/sql/avatica/DruidConnection.java)
- [sql/src/main/java/org/apache/druid/sql/avatica/DruidJdbcPreparedStatement.java](sql/src/main/java/org/apache/druid/sql/avatica/DruidJdbcPreparedStatement.java)
- [sql/src/main/java/org/apache/druid/sql/avatica/DruidJdbcResultSet.java](sql/src/main/java/org/apache/druid/sql/avatica/DruidJdbcResultSet.java)
- [sql/src/main/java/org/apache/druid/sql/avatica/DruidJdbcStatement.java](sql/src/main/java/org/apache/druid/sql/avatica/DruidJdbcStatement.java)
- [sql/src/main/java/org/apache/druid/sql/avatica/DruidMeta.java](sql/src/main/java/org/apache/druid/sql/avatica/DruidMeta.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/aggregation/builtin/AvgSqlAggregator.java](sql/src/main/java/org/apache/druid/sql/calcite/aggregation/builtin/AvgSqlAggregator.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/aggregation/builtin/CountSqlAggregator.java](sql/src/main/java/org/apache/druid/sql/calcite/aggregation/builtin/CountSqlAggregator.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/aggregation/builtin/MaxSqlAggregator.java](sql/src/main/java/org/apache/druid/sql/calcite/aggregation/builtin/MaxSqlAggregator.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/aggregation/builtin/MinSqlAggregator.java](sql/src/main/java/org/apache/druid/sql/calcite/aggregation/builtin/MinSqlAggregator.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/aggregation/builtin/SimpleSqlAggregator.java](sql/src/main/java/org/apache/druid/sql/calcite/aggregation/builtin/SimpleSqlAggregator.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/aggregation/builtin/SumSqlAggregator.java](sql/src/main/java/org/apache/druid/sql/calcite/aggregation/builtin/SumSqlAggregator.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/expression/BinaryOperatorConversion.java](sql/src/main/java/org/apache/druid/sql/calcite/expression/BinaryOperatorConversion.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/expression/DruidExpression.java](sql/src/main/java/org/apache/druid/sql/calcite/expression/DruidExpression.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/expression/DruidLiteral.java](sql/src/main/java/org/apache/druid/sql/calcite/expression/DruidLiteral.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/expression/Expressions.java](sql/src/main/java/org/apache/druid/sql/calcite/expression/Expressions.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/expression/OperatorConversions.java](sql/src/main/java/org/apache/druid/sql/calcite/expression/OperatorConversions.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/expression/builtin/ArrayContainsOperatorConversion.java](sql/src/main/java/org/apache/druid/sql/calcite/expression/builtin/ArrayContainsOperatorConversion.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/expression/builtin/ArrayOverlapOperatorConversion.java](sql/src/main/java/org/apache/druid/sql/calcite/expression/builtin/ArrayOverlapOperatorConversion.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/expression/builtin/BaseExpressionDimFilterOperatorConversion.java](sql/src/main/java/org/apache/druid/sql/calcite/expression/builtin/BaseExpressionDimFilterOperatorConversion.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/expression/builtin/MultiValueStringOperatorConversions.java](sql/src/main/java/org/apache/druid/sql/calcite/expression/builtin/MultiValueStringOperatorConversions.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/expression/builtin/ScalarInArrayOperatorConversion.java](sql/src/main/java/org/apache/druid/sql/calcite/expression/builtin/ScalarInArrayOperatorConversion.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/expression/builtin/StrposOperatorConversion.java](sql/src/main/java/org/apache/druid/sql/calcite/expression/builtin/StrposOperatorConversion.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/expression/builtin/TimeArithmeticOperatorConversion.java](sql/src/main/java/org/apache/druid/sql/calcite/expression/builtin/TimeArithmeticOperatorConversion.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/external/ExternalTableScanRule.java](sql/src/main/java/org/apache/druid/sql/calcite/external/ExternalTableScanRule.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/parser/DruidSqlIngest.java](sql/src/main/java/org/apache/druid/sql/calcite/parser/DruidSqlIngest.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/parser/DruidSqlInsert.java](sql/src/main/java/org/apache/druid/sql/calcite/parser/DruidSqlInsert.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/parser/DruidSqlParserUtils.java](sql/src/main/java/org/apache/druid/sql/calcite/parser/DruidSqlParserUtils.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/parser/DruidSqlReplace.java](sql/src/main/java/org/apache/druid/sql/calcite/parser/DruidSqlReplace.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/planner/CalcitePlannerModule.java](sql/src/main/java/org/apache/druid/sql/calcite/planner/CalcitePlannerModule.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/planner/CalciteRulesManager.java](sql/src/main/java/org/apache/druid/sql/calcite/planner/CalciteRulesManager.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/planner/Calcites.java](sql/src/main/java/org/apache/druid/sql/calcite/planner/Calcites.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/planner/DruidOperatorTable.java](sql/src/main/java/org/apache/druid/sql/calcite/planner/DruidOperatorTable.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/planner/DruidPlanner.java](sql/src/main/java/org/apache/druid/sql/calcite/planner/DruidPlanner.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/planner/DruidRexExecutor.java](sql/src/main/java/org/apache/druid/sql/calcite/planner/DruidRexExecutor.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/planner/DruidSqlValidator.java](sql/src/main/java/org/apache/druid/sql/calcite/planner/DruidSqlValidator.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/planner/IngestHandler.java](sql/src/main/java/org/apache/druid/sql/calcite/planner/IngestHandler.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/planner/PlannerConfig.java](sql/src/main/java/org/apache/druid/sql/calcite/planner/PlannerConfig.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/planner/PlannerContext.java](sql/src/main/java/org/apache/druid/sql/calcite/planner/PlannerContext.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/planner/PlannerFactory.java](sql/src/main/java/org/apache/druid/sql/calcite/planner/PlannerFactory.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/planner/PlannerResult.java](sql/src/main/java/org/apache/druid/sql/calcite/planner/PlannerResult.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/planner/QueryHandler.java](sql/src/main/java/org/apache/druid/sql/calcite/planner/QueryHandler.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidCorrelateUnnestRel.java](sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidCorrelateUnnestRel.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidJoinQueryRel.java](sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidJoinQueryRel.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidOuterQueryRel.java](sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidOuterQueryRel.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidQuery.java](sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidQuery.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidQueryRel.java](sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidQueryRel.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidRel.java](sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidRel.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidUnionDataSourceRel.java](sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidUnionDataSourceRel.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidUnionRel.java](sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidUnionRel.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/rel/PartialDruidQuery.java](sql/src/main/java/org/apache/druid/sql/calcite/rel/PartialDruidQuery.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/rel/VirtualColumnRegistry.java](sql/src/main/java/org/apache/druid/sql/calcite/rel/VirtualColumnRegistry.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/rel/Windowing.java](sql/src/main/java/org/apache/druid/sql/calcite/rel/Windowing.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/rule/DruidJoinRule.java](sql/src/main/java/org/apache/druid/sql/calcite/rule/DruidJoinRule.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/rule/DruidRules.java](sql/src/main/java/org/apache/druid/sql/calcite/rule/DruidRules.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/rule/FixIncorrectInExpansionTypes.java](sql/src/main/java/org/apache/druid/sql/calcite/rule/FixIncorrectInExpansionTypes.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/view/DruidViewMacro.java](sql/src/main/java/org/apache/druid/sql/calcite/view/DruidViewMacro.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/view/NoopViewManager.java](sql/src/main/java/org/apache/druid/sql/calcite/view/NoopViewManager.java)
- [sql/src/main/java/org/apache/druid/sql/guice/SqlModule.java](sql/src/main/java/org/apache/druid/sql/guice/SqlModule.java)
- [sql/src/main/java/org/apache/druid/sql/http/SqlResource.java](sql/src/main/java/org/apache/druid/sql/http/SqlResource.java)
- [sql/src/test/java/org/apache/druid/sql/SqlStatementTest.java](sql/src/test/java/org/apache/druid/sql/SqlStatementTest.java)
- [sql/src/test/java/org/apache/druid/sql/avatica/DruidAvaticaHandlerTest.java](sql/src/test/java/org/apache/druid/sql/avatica/DruidAvaticaHandlerTest.java)
- [sql/src/test/java/org/apache/druid/sql/avatica/DruidStatementTest.java](sql/src/test/java/org/apache/druid/sql/avatica/DruidStatementTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/BaseCalciteQueryTest.java](sql/src/test/java/org/apache/druid/sql/calcite/BaseCalciteQueryTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/CalciteArraysQueryTest.java](sql/src/test/java/org/apache/druid/sql/calcite/CalciteArraysQueryTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/CalciteExplainQueryTest.java](sql/src/test/java/org/apache/druid/sql/calcite/CalciteExplainQueryTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/CalciteInsertDmlTest.java](sql/src/test/java/org/apache/druid/sql/calcite/CalciteInsertDmlTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/CalciteJoinQueryTest.java](sql/src/test/java/org/apache/druid/sql/calcite/CalciteJoinQueryTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/CalciteMultiValueStringQueryTest.java](sql/src/test/java/org/apache/druid/sql/calcite/CalciteMultiValueStringQueryTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/CalciteParameterQueryTest.java](sql/src/test/java/org/apache/druid/sql/calcite/CalciteParameterQueryTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/CalciteQueryTest.java](sql/src/test/java/org/apache/druid/sql/calcite/CalciteQueryTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/CalciteReplaceDmlTest.java](sql/src/test/java/org/apache/druid/sql/calcite/CalciteReplaceDmlTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/CalciteSelectQueryTest.java](sql/src/test/java/org/apache/druid/sql/calcite/CalciteSelectQueryTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/CalciteSubqueryTest.java](sql/src/test/java/org/apache/druid/sql/calcite/CalciteSubqueryTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/CalciteSysQueryTest.java](sql/src/test/java/org/apache/druid/sql/calcite/CalciteSysQueryTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/CalciteWindowQueryTest.java](sql/src/test/java/org/apache/druid/sql/calcite/CalciteWindowQueryTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/DecoupledExtension.java](sql/src/test/java/org/apache/druid/sql/calcite/DecoupledExtension.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/DecoupledPlanningCalciteArraysQueryTest.java](sql/src/test/java/org/apache/druid/sql/calcite/DecoupledPlanningCalciteArraysQueryTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/DecoupledPlanningCalciteCorrelatedQueryTest.java](sql/src/test/java/org/apache/druid/sql/calcite/DecoupledPlanningCalciteCorrelatedQueryTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/DecoupledPlanningCalciteJoinQueryTest.java](sql/src/test/java/org/apache/druid/sql/calcite/DecoupledPlanningCalciteJoinQueryTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/DecoupledPlanningCalciteNestedDataQueryTest.java](sql/src/test/java/org/apache/druid/sql/calcite/DecoupledPlanningCalciteNestedDataQueryTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/DecoupledPlanningCalciteQueryTest.java](sql/src/test/java/org/apache/druid/sql/calcite/DecoupledPlanningCalciteQueryTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/DecoupledPlanningCalciteUnionQueryTest.java](sql/src/test/java/org/apache/druid/sql/calcite/DecoupledPlanningCalciteUnionQueryTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/DrillWindowQueryTest.java](sql/src/test/java/org/apache/druid/sql/calcite/DrillWindowQueryTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/IngestTableFunctionTest.java](sql/src/test/java/org/apache/druid/sql/calcite/IngestTableFunctionTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/NotYetSupported.java](sql/src/test/java/org/apache/druid/sql/calcite/NotYetSupported.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/expression/DruidExpressionTest.java](sql/src/test/java/org/apache/druid/sql/calcite/expression/DruidExpressionTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/expression/ExpressionTestHelper.java](sql/src/test/java/org/apache/druid/sql/calcite/expression/ExpressionTestHelper.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/expression/ExpressionsTest.java](sql/src/test/java/org/apache/druid/sql/calcite/expression/ExpressionsTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/expression/OperatorConversionsTest.java](sql/src/test/java/org/apache/druid/sql/calcite/expression/OperatorConversionsTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/external/ExternalTableScanRuleTest.java](sql/src/test/java/org/apache/druid/sql/calcite/external/ExternalTableScanRuleTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/parser/DruidSqlParserUtilsTest.java](sql/src/test/java/org/apache/druid/sql/calcite/parser/DruidSqlParserUtilsTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/parser/DruidSqlUnparseTest.java](sql/src/test/java/org/apache/druid/sql/calcite/parser/DruidSqlUnparseTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/planner/CalcitePlannerModuleTest.java](sql/src/test/java/org/apache/druid/sql/calcite/planner/CalcitePlannerModuleTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/planner/CalcitesTest.java](sql/src/test/java/org/apache/druid/sql/calcite/planner/CalcitesTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/planner/DruidOperatorTableTest.java](sql/src/test/java/org/apache/druid/sql/calcite/planner/DruidOperatorTableTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/planner/DruidRexExecutorTest.java](sql/src/test/java/org/apache/druid/sql/calcite/planner/DruidRexExecutorTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/rule/DruidJoinRuleTest.java](sql/src/test/java/org/apache/druid/sql/calcite/rule/DruidJoinRuleTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/schema/InformationSchemaTest.java](sql/src/test/java/org/apache/druid/sql/calcite/schema/InformationSchemaTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/util/CalciteTests.java](sql/src/test/java/org/apache/druid/sql/calcite/util/CalciteTests.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/util/QueryFrameworkUtils.java](sql/src/test/java/org/apache/druid/sql/calcite/util/QueryFrameworkUtils.java)
- [sql/src/test/java/org/apache/druid/sql/guice/SqlModuleTest.java](sql/src/test/java/org/apache/druid/sql/guice/SqlModuleTest.java)
- [sql/src/test/java/org/apache/druid/sql/http/SqlHttpModuleTest.java](sql/src/test/java/org/apache/druid/sql/http/SqlHttpModuleTest.java)
- [sql/src/test/java/org/apache/druid/sql/http/SqlResourceTest.java](sql/src/test/java/org/apache/druid/sql/http/SqlResourceTest.java)
- [sql/src/test/quidem/org.apache.druid.quidem.SqlQuidemTest/decoupled.iq](sql/src/test/quidem/org.apache.druid.quidem.SqlQuidemTest/decoupled.iq)
- [sql/src/test/quidem/org.apache.druid.quidem.SqlQuidemTest/mv_filter.iq](sql/src/test/quidem/org.apache.druid.quidem.SqlQuidemTest/mv_filter.iq)
- [sql/src/test/resources/calcite/expected/ingest/httpExtern-logicalPlan.txt](sql/src/test/resources/calcite/expected/ingest/httpExtern-logicalPlan.txt)
- [sql/src/test/resources/calcite/tests/window/simpleSum.sqlTest](sql/src/test/resources/calcite/tests/window/simpleSum.sqlTest)
- [sql/src/test/resources/calcite/tests/window/wikipediaAggregationsMultipleOrdering.sqlTest](sql/src/test/resources/calcite/tests/window/wikipediaAggregationsMultipleOrdering.sqlTest)
- [sql/src/test/resources/calcite/tests/window/wikipediaCumulativeOrdered.sqlTest](sql/src/test/resources/calcite/tests/window/wikipediaCumulativeOrdered.sqlTest)
- [sql/src/test/resources/calcite/tests/window/wikipediaFinalComputedAggregation.sqlTest](sql/src/test/resources/calcite/tests/window/wikipediaFinalComputedAggregation.sqlTest)
- [sql/src/test/resources/calcite/tests/window/wikipediaFramedAggregations.sqlTest](sql/src/test/resources/calcite/tests/window/wikipediaFramedAggregations.sqlTest)
- [sql/src/test/resources/calcite/tests/window/wikipediaScanWindow.sqlTest](sql/src/test/resources/calcite/tests/window/wikipediaScanWindow.sqlTest)
- [sql/src/test/resources/calcite/tests/window/wikipediaSimplePartition.sqlTest](sql/src/test/resources/calcite/tests/window/wikipediaSimplePartition.sqlTest)
- [sql/src/test/resources/calcite/tests/window/wikipediaSimplePartitionInitialSort.sqlTest](sql/src/test/resources/calcite/tests/window/wikipediaSimplePartitionInitialSort.sqlTest)
- [sql/src/test/resources/calcite/tests/window/windowed_long_null.sqlTest](sql/src/test/resources/calcite/tests/window/windowed_long_null.sqlTest)

</details>



This document explains how Apache Druid processes SQL queries internally, from parsing to planning to execution. It details the translation of SQL to Druid's native query language via Apache Calcite integration, focusing on the key components involved in this process.

## SQL Query Processing Overview

Apache Druid provides a SQL interface by translating SQL queries into Druid's native query language. This translation happens through a multi-step process involving parsing, planning, optimization, and execution.

```mermaid
flowchart TB
    subgraph "SQL Query Processing Flow"
        SQLQuery["SQL Query String"] --> Parser["SQL Parser (Calcite)"]
        Parser --> LogicalPlan["Logical Relational Plan"]
        LogicalPlan --> Optimizer["Query Optimizer (Calcite + Druid Rules)"]
        Optimizer --> PhysicalPlan["Physical Plan (DruidRel)"]
        PhysicalPlan --> TranslationToDruid["DruidQuery.toDruidQuery()"]
        TranslationToDruid --> NativeQuery["Native Druid Query (Scan, GroupBy, etc.)"]
        NativeQuery --> Execution["Query Execution Engine"]
        Execution --> Results["Query Results"]
    end
```

Sources: [sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidQuery.java:127-168](), [sql/src/main/java/org/apache/druid/sql/calcite/planner/DruidOperatorTable.java:144-154](), [sql/src/main/java/org/apache/druid/sql/calcite/expression/Expressions.java:83-127]()

## Key Components

The SQL processing system consists of several key components that bridge the gap between Calcite's relational algebra and Druid's native capabilities.

### Query Lifecycle Management

The `DruidPlanner` orchestrates the lifecycle of a query through several states: `START`, `VALIDATED`, `PREPARED`, and `PLANNED` [sql/src/main/java/org/apache/druid/sql/calcite/planner/DruidPlanner.java:61-64]().

```mermaid
flowchart TB
    subgraph "SQL Component Interaction"
        SqlResource["SqlResource"]
        SqlEngine["SqlEngine (NativeSqlEngine/MSQEngine)"]
        DruidPlanner["DruidPlanner"]
        PlannerContext["PlannerContext"]
        DruidOperatorTable["DruidOperatorTable"]
        DruidSqlValidator["DruidSqlValidator"]
        
        SqlResource -- "executes" --> SqlEngine
        SqlEngine -- "uses" --> DruidPlanner
        DruidPlanner -- "manages" --> PlannerContext
        DruidPlanner -- "validates with" --> DruidSqlValidator
        DruidSqlValidator -- "looks up" --> DruidOperatorTable
    end
```

Sources: [sql/src/main/java/org/apache/druid/sql/http/SqlResource.java:75-109](), [sql/src/main/java/org/apache/druid/sql/calcite/planner/DruidPlanner.java:59-137](), [sql/src/main/java/org/apache/druid/sql/calcite/planner/DruidOperatorTable.java:144-181](), [sql/src/main/java/org/apache/druid/sql/calcite/planner/DruidSqlValidator.java:1-50]()

### SqlEngine and SqlResource

`SqlResource` is the entry point for SQL queries over HTTP [sql/src/main/java/org/apache/druid/sql/http/SqlResource.java:132-138](). It uses an implementation of the `SqlEngine` interface to plan and execute queries. The `NativeSqlEngine` is the standard engine for interactive queries [sql/src/main/java/org/apache/druid/sql/calcite/run/NativeSqlEngine.java:1-50](), while the Multi-Stage Query (MSQ) engine is used for ingestion and long-running tasks.

Sources: [sql/src/main/java/org/apache/druid/sql/http/SqlResource.java:88-109](), [sql/src/test/java/org/apache/druid/sql/http/SqlResourceTest.java:103-103]()

### PlannerContext and PlannerConfig

`PlannerContext` holds state for a single query's planning lifecycle [sql/src/main/java/org/apache/druid/sql/calcite/planner/PlannerContext.java:1-50](), including the `PlannerConfig` which governs behavior like:

- `useApproximateCountDistinct`: Whether to use HLL for `COUNT(DISTINCT x)` [sql/src/test/java/org/apache/druid/sql/calcite/BaseCalciteQueryTest.java:149-150]().
- `maxTopNLimit`: Threshold for using the specialized TopN query engine [sql/src/test/java/org/apache/druid/sql/calcite/BaseCalciteQueryTest.java:146-147]().
- `sqlTimeZone`: The timezone for time-related functions [sql/src/test/java/org/apache/druid/sql/calcite/BaseCalciteQueryTest.java:153-157]().

Sources: [sql/src/main/java/org/apache/druid/sql/calcite/planner/PlannerConfig.java:32-144](), [sql/src/test/java/org/apache/druid/sql/calcite/BaseCalciteQueryTest.java:141-160]()

### DruidOperatorTable

`DruidOperatorTable` maps SQL operators to Druid-specific logic [sql/src/main/java/org/apache/druid/sql/calcite/planner/DruidOperatorTable.java:20-30](). It includes standard SQL operators and specialized Druid functions like `TIME_FLOOR` or `APPROX_COUNT_DISTINCT`. Conversions are handled by classes implementing `SqlOperatorConversion` [sql/src/main/java/org/apache/druid/sql/calcite/planner/DruidOperatorTable.java:53-59]().

Sources: [sql/src/main/java/org/apache/druid/sql/calcite/planner/DruidOperatorTable.java:144-181]()

## Expression Translation

Translating Calcite `RexNode` expressions to Druid native expressions is handled by `Expressions.java` [sql/src/main/java/org/apache/druid/sql/calcite/expression/Expressions.java:1-50]().

```mermaid
flowchart LR
    subgraph "Expression Translation Path"
        RexNode["Calcite RexNode"] --> |"toDruidExpression()"| DruidExpr["DruidExpression"]
        DruidExpr --> |"Result A"| VirtualCol["ExpressionVirtualColumn"]
        DruidExpr --> |"Result B"| NativeFilter["DimFilter (ExpressionDimFilter)"]
        DruidExpr --> |"Result C"| PostAgg["PostAggregator (ExpressionPostAggregator)"]
    end
```

Sources: [sql/src/main/java/org/apache/druid/sql/calcite/expression/Expressions.java:149-165](), [sql/src/main/java/org/apache/druid/sql/calcite/expression/Expressions.java:217-256]()

Key translation logic:
- **Simple References**: Translated to direct column access via `RexInputRef` [sql/src/main/java/org/apache/druid/sql/calcite/expression/Expressions.java:124-136]().
- **Function Calls**: Mapped via `SqlOperatorConversion` implementations found in `org.apache.druid.sql.calcite.expression.builtin` [sql/src/main/java/org/apache/druid/sql/calcite/planner/DruidOperatorTable.java:60-108]().
- **Literals**: Converted to Druid constants using `RexLiteral` [sql/src/main/java/org/apache/druid/sql/calcite/expression/Expressions.java:27-30]().

Sources: [sql/src/main/java/org/apache/druid/sql/calcite/expression/Expressions.java:83-165](), [sql/src/test/java/org/apache/druid/sql/calcite/expression/ExpressionsTest.java:92-117]()

## From Partial Query to DruidRel

The bridge between Calcite's relational nodes and Druid's native query is built through `DruidRel` implementations.

1. **PartialDruidQuery**: A state machine that tracks the "stages" of a Druid query as Calcite rules match relational operators (Filter, Project, Aggregate, etc.) [sql/src/main/java/org/apache/druid/sql/calcite/rel/PartialDruidQuery.java:61-97]().
2. **DruidQuery**: The final object that produces a native `Query` object [sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidQuery.java:127-153]().

### Building a DruidQuery

The `DruidQuery` constructor orchestrates the final translation by processing filters, projections, and groupings [sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidQuery.java:159-173]().

```mermaid
flowchart TB
    subgraph "DruidQuery.fromPartialQuery() Flow"
        PQ["PartialDruidQuery"] --> VC["Create VirtualColumnRegistry"]
        VC --> FIL["Translate WHERE Filter"]
        FIL --> PROJ["Translate SELECT Projections"]
        PROJ --> GRP["Translate GROUP BY & Aggregations"]
        GRP --> SORT["Translate ORDER BY & Limits"]
        SORT --> WIN["Translate Window Functions"]
        WIN --> DQ["Final DruidQuery Object"]
    end
```

Sources: [sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidQuery.java:202-316]()

## Query Translation Mapping

Druid translates SQL queries into specific native types based on the plan:

| SQL Structure | Native Query Type | Class Reference |
| :--- | :--- | :--- |
| `SELECT ...` (No Agg) | `Scan` | `ScanQuery` [sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidQuery.java:801-831]() |
| `GROUP BY FLOOR(__time...)` | `Timeseries` | `TimeseriesQuery` [sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidQuery.java:833-858]() |
| `GROUP BY dim LIMIT N` | `TopN` | `TopNQuery` [sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidQuery.java:860-911]() |
| `GROUP BY ...` (General) | `GroupBy` | `GroupByQuery` [sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidQuery.java:913-1001]() |
| `OVER (...)` | `Window` | `WindowOperatorQuery` [sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidQuery.java:77-78]() |

Sources: [sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidQuery.java:616-1001](), [sql/src/test/java/org/apache/druid/sql/calcite/CalciteQueryTest.java:157-484]()

## Join and Subquery Processing

### Join Processing
`DruidJoinRule` converts Calcite `Join` nodes into `DruidJoinQueryRel` [sql/src/main/java/org/apache/druid/sql/calcite/rule/DruidJoinRule.java:61-63](). Druid supports several join algorithms, primarily broadcast hash joins.

- **JoinDataSource**: The native representation of a join [sql/src/main/java/org/apache/druid/query/JoinDataSource.java:42-43]().
- **JoinType**: Druid supports `INNER`, `LEFT`, and `CROSS` joins [sql/src/main/java/org/apache/druid/segment/join/JoinType.java:1-30]().
- **Join Condition**: Translated into Druid expressions or equality filters [sql/src/test/java/org/apache/druid/sql/calcite/CalciteJoinQueryTest.java:141-150]().

Sources: [sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidJoinQueryRel.java:74-141](), [sql/src/main/java/org/apache/druid/sql/calcite/rule/DruidJoinRule.java:61-176]()

### Subqueries
Subqueries are handled via `DruidOuterQueryRel` [sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidOuterQueryRel.java:1-30](). If a query cannot be "fused" into a single Druid native query, it is wrapped as a `QueryDataSource`, which executes the inner query and treats its results as a table for the outer query [sql/src/main/java/org/apache/druid/query/QueryDataSource.java:1-30]().

Sources: [sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidOuterQueryRel.java:48-92](), [sql/src/test/java/org/apache/druid/sql/calcite/CalciteSubqueryTest.java:1-50]()

## Advanced SQL Features

### Multi-Value String Handling
Druid's unique multi-value string columns require special handling during `GROUP BY`. By default, Druid unnests these values (implicit join). This behavior is controlled via `enableMultiValueUnnesting` in the query context [sql/src/test/java/org/apache/druid/sql/calcite/CalciteMultiValueStringQueryTest.java:73-74]().

Sources: [sql/src/test/java/org/apache/druid/sql/calcite/CalciteMultiValueStringQueryTest.java:69-111]()

### Window Functions
Window functions are processed using the `Windowing` class [sql/src/main/java/org/apache/druid/sql/calcite/rel/Windowing.java:1-30]() and `WindowOperatorQuery`. Calcite's `RexOver` expressions are translated into a sequence of operators that perform partitioning, sorting, and framing [sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidQuery.java:151-152]().

Sources: [sql/src/main/java/org/apache/druid/sql/calcite/rel/Windowing.java:1-50](), [sql/src/test/java/org/apache/druid/sql/calcite/DrillWindowQueryTest.java:82-94]()

### Array and UNNEST
SQL `UNNEST` is translated via `DruidCorrelateUnnestRel` into a native `UnnestDataSource` [sql/src/main/java/org/apache/druid/query/UnnestDataSource.java:41-41](). This allows Druid to expand array elements into individual rows for processing [sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidQuery.java:59-59]().

Sources: [sql/src/test/java/org/apache/druid/sql/calcite/CalciteArraysQueryTest.java:148-165](), [sql/src/main/java/org/apache/druid/query/UnnestDataSource.java:41-41]()

---

# Page: System Schema and Metadata Tables

# System Schema and Metadata Tables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/src/test/java/org/apache/druid/benchmark/DruidSchemaInternRowSignatureBenchmark.java](benchmarks/src/test/java/org/apache/druid/benchmark/DruidSchemaInternRowSignatureBenchmark.java)
- [docs/querying/sql-metadata-tables.md](docs/querying/sql-metadata-tables.md)
- [embedded-tests/src/test/java/org/apache/druid/testing/embedded/compact/CompactionTestBase.java](embedded-tests/src/test/java/org/apache/druid/testing/embedded/compact/CompactionTestBase.java)
- [embedded-tests/src/test/java/org/apache/druid/testing/embedded/schema/SystemServerPropertiesTableTest.java](embedded-tests/src/test/java/org/apache/druid/testing/embedded/schema/SystemServerPropertiesTableTest.java)
- [embedded-tests/src/test/java/org/apache/druid/testing/embedded/server/HighAvailabilityTest.java](embedded-tests/src/test/java/org/apache/druid/testing/embedded/server/HighAvailabilityTest.java)
- [processing/src/main/java/org/apache/druid/java/util/common/concurrent/ScheduledExecutors.java](processing/src/main/java/org/apache/druid/java/util/common/concurrent/ScheduledExecutors.java)
- [processing/src/test/java/org/apache/druid/java/util/common/concurrent/ScheduledExecutorsTest.java](processing/src/test/java/org/apache/druid/java/util/common/concurrent/ScheduledExecutorsTest.java)
- [server/src/main/java/org/apache/druid/server/BuildInfo.java](server/src/main/java/org/apache/druid/server/BuildInfo.java)
- [server/src/main/java/org/apache/druid/server/DruidNode.java](server/src/main/java/org/apache/druid/server/DruidNode.java)
- [server/src/main/java/org/apache/druid/server/emitter/EmitterModule.java](server/src/main/java/org/apache/druid/server/emitter/EmitterModule.java)
- [server/src/main/java/org/apache/druid/server/http/MetadataResource.java](server/src/main/java/org/apache/druid/server/http/MetadataResource.java)
- [server/src/test/java/org/apache/druid/server/BuildInfoTest.java](server/src/test/java/org/apache/druid/server/BuildInfoTest.java)
- [server/src/test/java/org/apache/druid/server/emitter/EmitterModuleTest.java](server/src/test/java/org/apache/druid/server/emitter/EmitterModuleTest.java)
- [server/src/test/java/org/apache/druid/server/http/MetadataResourceTest.java](server/src/test/java/org/apache/druid/server/http/MetadataResourceTest.java)
- [services/src/test/java/org/apache/druid/testing/embedded/EmbeddedBroker.java](services/src/test/java/org/apache/druid/testing/embedded/EmbeddedBroker.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/schema/BrokerSegmentMetadataCacheConfig.java](sql/src/main/java/org/apache/druid/sql/calcite/schema/BrokerSegmentMetadataCacheConfig.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/schema/DruidSchema.java](sql/src/main/java/org/apache/druid/sql/calcite/schema/DruidSchema.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/schema/DruidSchemaManager.java](sql/src/main/java/org/apache/druid/sql/calcite/schema/DruidSchemaManager.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/schema/MetadataSegmentView.java](sql/src/main/java/org/apache/druid/sql/calcite/schema/MetadataSegmentView.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/schema/NoopDruidSchemaManager.java](sql/src/main/java/org/apache/druid/sql/calcite/schema/NoopDruidSchemaManager.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/schema/SystemSchema.java](sql/src/main/java/org/apache/druid/sql/calcite/schema/SystemSchema.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/schema/SystemServerPropertiesTable.java](sql/src/main/java/org/apache/druid/sql/calcite/schema/SystemServerPropertiesTable.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/schema/BrokerSegmentMetadataCacheConfigTest.java](sql/src/test/java/org/apache/druid/sql/calcite/schema/BrokerSegmentMetadataCacheConfigTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/schema/DruidCalciteSchemaModuleTest.java](sql/src/test/java/org/apache/druid/sql/calcite/schema/DruidCalciteSchemaModuleTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/schema/DruidSchemaNoDataInitTest.java](sql/src/test/java/org/apache/druid/sql/calcite/schema/DruidSchemaNoDataInitTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/schema/MetadataSegmentViewTest.java](sql/src/test/java/org/apache/druid/sql/calcite/schema/MetadataSegmentViewTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/schema/SystemSchemaTest.java](sql/src/test/java/org/apache/druid/sql/calcite/schema/SystemSchemaTest.java)
- [web-console/src/components/fancy-numeric-input/fancy-numeric-input.tsx](web-console/src/components/fancy-numeric-input/fancy-numeric-input.tsx)
- [web-console/src/components/table-filterable-cell/table-filterable-cell.tsx](web-console/src/components/table-filterable-cell/table-filterable-cell.tsx)
- [web-console/src/dialogs/kill-datasource-dialog/kill-datasource-dialog.tsx](web-console/src/dialogs/kill-datasource-dialog/kill-datasource-dialog.tsx)
- [web-console/src/react-table/react-table-extra.scss](web-console/src/react-table/react-table-extra.scss)
- [web-console/src/react-table/react-table-inputs.tsx](web-console/src/react-table/react-table-inputs.tsx)
- [web-console/src/react-table/react-table-pagination/react-table-pagination.tsx](web-console/src/react-table/react-table-pagination/react-table-pagination.tsx)
- [web-console/src/views/datasources-view/datasources-view.tsx](web-console/src/views/datasources-view/datasources-view.tsx)
- [web-console/src/views/lookups-view/__snapshots__/lookups-view.spec.tsx.snap](web-console/src/views/lookups-view/__snapshots__/lookups-view.spec.tsx.snap)
- [web-console/src/views/lookups-view/lookups-view.tsx](web-console/src/views/lookups-view/lookups-view.tsx)
- [web-console/src/views/segments-view/__snapshots__/segments-view.spec.tsx.snap](web-console/src/views/segments-view/__snapshots__/segments-view.spec.tsx.snap)
- [web-console/src/views/segments-view/segments-view.tsx](web-console/src/views/segments-view/segments-view.tsx)
- [web-console/src/views/services-view/__snapshots__/services-view.spec.tsx.snap](web-console/src/views/services-view/__snapshots__/services-view.spec.tsx.snap)
- [web-console/src/views/services-view/services-view.scss](web-console/src/views/services-view/services-view.scss)
- [web-console/src/views/services-view/services-view.tsx](web-console/src/views/services-view/services-view.tsx)
- [web-console/src/views/supervisors-view/__snapshots__/supervisors-view.spec.tsx.snap](web-console/src/views/supervisors-view/__snapshots__/supervisors-view.spec.tsx.snap)
- [web-console/src/views/supervisors-view/supervisors-view.tsx](web-console/src/views/supervisors-view/supervisors-view.tsx)
- [web-console/src/views/tasks-view/__snapshots__/tasks-view.spec.tsx.snap](web-console/src/views/tasks-view/__snapshots__/tasks-view.spec.tsx.snap)
- [web-console/src/views/tasks-view/tasks-view.tsx](web-console/src/views/tasks-view/tasks-view.tsx)

</details>



This document describes the `SystemSchema` implementation in Druid, which exposes system metadata tables under the `sys` schema. These tables provide operational visibility into the Druid cluster, including information about segments, servers, tasks, and supervisors. The system schema is primarily used for monitoring and operational queries. For information about SQL query processing, see [SQL Query Processing](#4.1).

## SystemSchema Overview

The `SystemSchema` class extends Calcite's `AbstractSchema` to provide system metadata tables. It is instantiated with references to various Druid services and uses them to populate table data at query time.

**SystemSchema Architecture**

```mermaid
graph TB
    subgraph "SystemSchema Class [sql/src/main/java/org/apache/druid/sql/calcite/schema/SystemSchema.java]"
        SystemSchema["SystemSchema"]
        SegmentsTable["SegmentsTable"]
        ServersTable["ServersTable"]
        ServerSegmentsTable["ServerSegmentsTable"]
        TasksTable["TasksTable"]
        SupervisorsTable["SupervisorsTable"]
        QueriesTable["QueriesTable"]
    end
    
    subgraph "Data Sources"
        DruidSchema["DruidSchema<br/>(segment metadata)"]
        MetadataSegmentView["MetadataSegmentView<br/>(coordinator segments)"]
        TimelineServerView["TimelineServerView<br/>(server announcements)"]
        FilteredServerInventoryView["FilteredServerInventoryView<br/>(server inventory)"]
        OverlordClient["OverlordClient<br/>(task API)"]
        CoordinatorClient["CoordinatorClient<br/>(coordinator API)"]
        DruidNodeDiscoveryProvider["DruidNodeDiscoveryProvider<br/>(service discovery)"]
        SqlEngineRegistry["SqlEngineRegistry<br/>(running queries)"]
    end
    
    SystemSchema --> SegmentsTable
    SystemSchema --> ServersTable
    SystemSchema --> ServerSegmentsTable
    SystemSchema --> TasksTable
    SystemSchema --> SupervisorsTable
    SystemSchema --> QueriesTable
    
    SegmentsTable --> DruidSchema
    SegmentsTable --> MetadataSegmentView
    ServersTable --> DruidNodeDiscoveryProvider
    ServersTable --> FilteredServerInventoryView
    ServersTable --> OverlordClient
    ServersTable --> CoordinatorClient
    ServerSegmentsTable --> TimelineServerView
    TasksTable --> OverlordClient
    SupervisorsTable --> OverlordClient
    QueriesTable --> SqlEngineRegistry
```

The `SystemSchema` constructor injects dependencies for all required services and creates table instances that query these services on demand:

```java
public SystemSchema(
    final DruidSchema druidSchema,
    final MetadataSegmentView metadataView,
    final TimelineServerView serverView,
    final FilteredServerInventoryView serverInventoryView,
    final AuthorizerMapper authorizerMapper,
    final CoordinatorClient coordinatorClient,
    final OverlordClient overlordClient,
    final DruidNodeDiscoveryProvider druidNodeDiscoveryProvider,
    final SqlEngineRegistry sqlEngineRegistry,
    final ObjectMapper jsonMapper,
    @EscalatedClient final HttpClient httpClient
)
```

Sources:
- [sql/src/main/java/org/apache/druid/sql/calcite/schema/SystemSchema.java:246-267]()
- [sql/src/main/java/org/apache/druid/sql/calcite/schema/SystemSchema.java:104-111]()

## System Tables

The `SystemSchema` exposes primary system tables used for cluster orchestration monitoring:

| Table Name | Implementation Class | Purpose |
|------------|---------------------|---------|
| `sys.segments` | `SegmentsTable` | Information about all segments (published, available, realtime) |
| `sys.servers` | `ServersTable` | Information about all Druid services in the cluster |
| `sys.server_segments` | `ServerSegmentsTable` | Maps which segments are served by which servers |
| `sys.tasks` | `TasksTable` | Information about ingestion tasks |
| `sys.supervisors` | `SupervisorsTable` | Information about streaming supervisors |
| `sys.queries` | `QueriesTable` | Information about currently running SQL queries |

Each table implements Calcite's table interfaces (such as `ScannableTable` or `ProjectableFilterableTable`) to integrate with SQL query processing.

Sources:
- [sql/src/main/java/org/apache/druid/sql/calcite/schema/SystemSchema.java:106-111]()
- [sql/src/main/java/org/apache/druid/sql/calcite/schema/SystemSchema.java:269-275]()

## sys.segments Table

The `SegmentsTable` provides comprehensive information about all segments in the cluster. It combines data from the `MetadataSegmentView` (Coordinator state) and the `BrokerSegmentMetadataCache`.

**SegmentsTable Data Flow**

```mermaid
graph TB
    SegmentsTable["SegmentsTable.scan()"]
    
    subgraph "Data Sources"
        MetadataSegmentView["MetadataSegmentView [sql/src/main/java/org/apache/druid/sql/calcite/schema/MetadataSegmentView.java]"]
        BrokerSegmentMetadataCache["BrokerSegmentMetadataCache [sql/src/main/java/org/apache/druid/sql/calcite/schema/BrokerSegmentMetadataCache.java]"]
    end
    
    subgraph "Processing Logic"
        PublishedSegments["Published Segments Iterator"]
        AvailableSegments["Available Segments Iterator"]
        Authorization["AuthorizationUtils.filterAuthorizedResources()"]
        RowProjection["Row Projection"]
    end
    
    SegmentsTable --> MetadataSegmentView
    SegmentsTable --> BrokerSegmentMetadataCache
    
    MetadataSegmentView --> PublishedSegments
    BrokerSegmentMetadataCache --> AvailableSegments
    
    PublishedSegments --> Authorization
    AvailableSegments --> Authorization
    Authorization --> RowProjection
    RowProjection --> Results["Query Results"]
```

### Segments Table Schema

The `SEGMENTS_SIGNATURE` defines the table structure:

| Column | Type | Description |
|--------|------|-------------|
| `segment_id` | VARCHAR | Unique segment identifier |
| `datasource` | VARCHAR | Datasource name |
| `start` | VARCHAR | Interval start time (ISO 8601) |
| `end` | VARCHAR | Interval end time (ISO 8601) |
| `size` | BIGINT | Segment size in bytes |
| `version` | VARCHAR | Segment version (timestamp of creation) |
| `partition_num` | BIGINT | Partition number within interval |
| `num_replicas` | BIGINT | Number of replicas currently serving |
| `num_rows` | BIGINT | Row count in segment |
| `is_active` | BIGINT | 1 if segment is active (published and not overshadowed, or realtime) |
| `is_published` | BIGINT | 1 if published to metadata store |
| `is_available` | BIGINT | 1 if currently being served |
| `is_realtime` | BIGINT | 1 if only served by realtime tasks |
| `is_overshadowed` | BIGINT | 1 if overshadowed by other published segments |
| `shard_spec` | VARCHAR | JSON-serialized ShardSpec |
| `dimensions` | VARCHAR | JSON-serialized dimension list |
| `metrics` | VARCHAR | JSON-serialized metric list |
| `projections` | VARCHAR | JSON-serialized projection list |
| `last_compaction_state` | VARCHAR | JSON-serialized compaction state |
| `replication_factor` | BIGINT | Required replicas per load rules (-1 if unknown) |

Sources:
- [sql/src/main/java/org/apache/druid/sql/calcite/schema/SystemSchema.java:139-161]()
- [sql/src/main/java/org/apache/druid/sql/calcite/schema/SystemSchema.java:278-430]()
- [docs/querying/sql-metadata-tables.md:142-167]()

## sys.servers Table

The `ServersTable` provides information about all Druid services discovered in the cluster via `DruidNodeDiscoveryProvider`.

### Servers Table Schema

The `SERVERS_SIGNATURE` defines the table structure:

| Column | Type | Description |
|--------|------|-------------|
| `server` | VARCHAR | Server identifier (host:port) |
| `host` | VARCHAR | Hostname |
| `plaintext_port` | BIGINT | Plaintext port (-1 if none) |
| `tls_port` | BIGINT | TLS port (-1 if none) |
| `server_type` | VARCHAR | Service type (coordinator, overlord, broker, historical, etc.) |
| `tier` | VARCHAR | Tier (for data servers) |
| `curr_size` | BIGINT | Current data size (for data servers) |
| `max_size` | BIGINT | Maximum data size (for data servers) |
| `is_leader` | BIGINT | 1 if leader (for coordinator/overlord) |
| `start_time` | VARCHAR | Service start time |
| `version` | VARCHAR | Druid version |
| `labels` | VARCHAR | JSON-serialized labels map |
| `available_processors` | BIGINT | Number of available processors |
| `total_memory` | BIGINT | Total memory in bytes |

### Implementation Details

The `ServersTable` implements `ScannableTable`. The `scan()` method:

1. Discovers all Druid nodes via `DruidNodeDiscoveryProvider` [sql/src/main/java/org/apache/druid/sql/calcite/schema/SystemSchema.java:541-543]().
2. For Historical/Broker nodes, retrieves additional information from `FilteredServerInventoryView` [sql/src/main/java/org/apache/druid/sql/calcite/schema/SystemSchema.java:567-568]().
3. For Coordinator/Overlord nodes, determines leadership by querying their respective leader APIs via `HttpClient` [sql/src/main/java/org/apache/druid/sql/calcite/schema/SystemSchema.java:551-565]().
4. Applies authorization checks to ensure users can only see servers they have permission to view [sql/src/main/java/org/apache/druid/sql/calcite/schema/SystemSchema.java:544-548]().

Sources:
- [sql/src/main/java/org/apache/druid/sql/calcite/schema/SystemSchema.java:181-197]()
- [sql/src/main/java/org/apache/druid/sql/calcite/schema/SystemSchema.java:525-637]()

## sys.tasks Table

The `TasksTable` provides information about ingestion tasks by querying the Overlord.

### Implementation Details

The `TasksTable` implements `ScannableTable`. The `scan()` method:

1. Queries the Overlord via `OverlordClient.taskStatuses()` to retrieve task information [sql/src/main/java/org/apache/druid/sql/calcite/schema/SystemSchema.java:893-896]().
2. Applies authorization filters using `AuthorizationUtils.filterAuthorizedResources()` [sql/src/main/java/org/apache/druid/sql/calcite/schema/SystemSchema.java:902-906]().
3. Extracts task details from `TaskStatusPlus` objects returned by the Overlord [sql/src/main/java/org/apache/druid/sql/calcite/schema/SystemSchema.java:911-925]().

Sources:
- [sql/src/main/java/org/apache/druid/sql/calcite/schema/SystemSchema.java:205-221]()
- [sql/src/main/java/org/apache/druid/sql/calcite/schema/SystemSchema.java:876-976]()

## sys.supervisors Table

The `SupervisorsTable` provides information about streaming supervisors.

### Implementation Details

The `SupervisorsTable` implements `ScannableTable`. The `scan()` method:

1. Queries the Overlord via `OverlordClient.supervisorStatuses()` [sql/src/main/java/org/apache/druid/sql/calcite/schema/SystemSchema.java:995-998]().
2. Applies authorization filters [sql/src/main/java/org/apache/druid/sql/calcite/schema/SystemSchema.java:1003-1007]().
3. Extracts supervisor metadata from `SupervisorStatus` objects [sql/src/main/java/org/apache/druid/sql/calcite/schema/SystemSchema.java:1010-1015]().

Sources:
- [sql/src/main/java/org/apache/druid/sql/calcite/schema/SystemSchema.java:223-231]()
- [sql/src/main/java/org/apache/druid/sql/calcite/schema/SystemSchema.java:978-1041]()

## Web Console Integration

The Druid Web Console uses these system tables extensively to populate its operational views.

**Web Console to System Schema Mapping**

```mermaid
graph LR
    subgraph "Web Console Views"
        ServicesView["ServicesView [web-console/src/views/services-view/services-view.tsx]"]
        SegmentsView["SegmentsView [web-console/src/views/segments-view/segments-view.tsx]"]
        TasksView["TasksView [web-console/src/views/tasks-view/tasks-view.tsx]"]
        DatasourcesView["DatasourcesView [web-console/src/views/datasources-view/datasources-view.tsx]"]
    end
    
    subgraph "SQL Queries"
        QueryServers["SELECT * FROM sys.servers"]
        QuerySegments["SELECT * FROM sys.segments"]
        QueryTasks["SELECT * FROM sys.tasks"]
        QueryDS["SELECT datasource, SUM(size) FROM sys.segments GROUP BY 1"]
    end
    
    ServicesView --> QueryServers
    SegmentsView --> QuerySegments
    TasksView --> QueryTasks
    DatasourcesView --> QueryDS
```

Sources:
- [web-console/src/views/services-view/services-view.tsx:151-168]()
- [web-console/src/views/segments-view/segments-view.tsx:210-229]()
- [web-console/src/views/datasources-view/datasources-view.tsx:172-194]()

---

# Page: Native Query Types

# Native Query Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/collect_jvm_diagnostics](.github/scripts/collect_jvm_diagnostics)
- [benchmarks/src/test/java/org/apache/druid/benchmark/SinkQuerySegmentWalkerBenchmark.java](benchmarks/src/test/java/org/apache/druid/benchmark/SinkQuerySegmentWalkerBenchmark.java)
- [benchmarks/src/test/java/org/apache/druid/benchmark/query/CachingClusteredClientBenchmark.java](benchmarks/src/test/java/org/apache/druid/benchmark/query/CachingClusteredClientBenchmark.java)
- [codestyle/spotbugs-exclude.xml](codestyle/spotbugs-exclude.xml)
- [docs/querying/groupbyquery.md](docs/querying/groupbyquery.md)
- [docs/querying/query-context-reference.md](docs/querying/query-context-reference.md)
- [docs/querying/query-context.md](docs/querying/query-context.md)
- [docs/querying/timeseriesquery.md](docs/querying/timeseriesquery.md)
- [docs/querying/topnquery.md](docs/querying/topnquery.md)
- [extensions-contrib/moving-average-query/src/test/java/org/apache/druid/query/movingaverage/MovingAverageQueryTest.java](extensions-contrib/moving-average-query/src/test/java/org/apache/druid/query/movingaverage/MovingAverageQueryTest.java)
- [multi-stage-query/src/main/java/org/apache/druid/msq/querykit/BaseLeafFrameProcessor.java](multi-stage-query/src/main/java/org/apache/druid/msq/querykit/BaseLeafFrameProcessor.java)
- [multi-stage-query/src/main/java/org/apache/druid/msq/querykit/groupby/GroupByPreShuffleFrameProcessor.java](multi-stage-query/src/main/java/org/apache/druid/msq/querykit/groupby/GroupByPreShuffleFrameProcessor.java)
- [multi-stage-query/src/main/java/org/apache/druid/msq/querykit/scan/ScanQueryFrameProcessor.java](multi-stage-query/src/main/java/org/apache/druid/msq/querykit/scan/ScanQueryFrameProcessor.java)
- [multi-stage-query/src/test/java/org/apache/druid/msq/querykit/scan/ScanQueryFrameProcessorTest.java](multi-stage-query/src/test/java/org/apache/druid/msq/querykit/scan/ScanQueryFrameProcessorTest.java)
- [processing/src/main/java/org/apache/druid/query/BaseQuery.java](processing/src/main/java/org/apache/druid/query/BaseQuery.java)
- [processing/src/main/java/org/apache/druid/query/CacheStrategy.java](processing/src/main/java/org/apache/druid/query/CacheStrategy.java)
- [processing/src/main/java/org/apache/druid/query/Druids.java](processing/src/main/java/org/apache/druid/query/Druids.java)
- [processing/src/main/java/org/apache/druid/query/PerSegmentQueryOptimizationContext.java](processing/src/main/java/org/apache/druid/query/PerSegmentQueryOptimizationContext.java)
- [processing/src/main/java/org/apache/druid/query/Query.java](processing/src/main/java/org/apache/druid/query/Query.java)
- [processing/src/main/java/org/apache/druid/query/QueryContext.java](processing/src/main/java/org/apache/druid/query/QueryContext.java)
- [processing/src/main/java/org/apache/druid/query/QueryContexts.java](processing/src/main/java/org/apache/druid/query/QueryContexts.java)
- [processing/src/main/java/org/apache/druid/query/QueryToolChest.java](processing/src/main/java/org/apache/druid/query/QueryToolChest.java)
- [processing/src/main/java/org/apache/druid/query/SinkQueryRunners.java](processing/src/main/java/org/apache/druid/query/SinkQueryRunners.java)
- [processing/src/main/java/org/apache/druid/query/aggregation/FilteredAggregatorFactory.java](processing/src/main/java/org/apache/druid/query/aggregation/FilteredAggregatorFactory.java)
- [processing/src/main/java/org/apache/druid/query/aggregation/NullableNumericAggregatorFactory.java](processing/src/main/java/org/apache/druid/query/aggregation/NullableNumericAggregatorFactory.java)
- [processing/src/main/java/org/apache/druid/query/aggregation/SimpleDoubleAggregatorFactory.java](processing/src/main/java/org/apache/druid/query/aggregation/SimpleDoubleAggregatorFactory.java)
- [processing/src/main/java/org/apache/druid/query/aggregation/SimpleFloatAggregatorFactory.java](processing/src/main/java/org/apache/druid/query/aggregation/SimpleFloatAggregatorFactory.java)
- [processing/src/main/java/org/apache/druid/query/aggregation/SimpleLongAggregatorFactory.java](processing/src/main/java/org/apache/druid/query/aggregation/SimpleLongAggregatorFactory.java)
- [processing/src/main/java/org/apache/druid/query/context/ResponseContext.java](processing/src/main/java/org/apache/druid/query/context/ResponseContext.java)
- [processing/src/main/java/org/apache/druid/query/groupby/GroupByQuery.java](processing/src/main/java/org/apache/druid/query/groupby/GroupByQuery.java)
- [processing/src/main/java/org/apache/druid/query/groupby/GroupByQueryConfig.java](processing/src/main/java/org/apache/druid/query/groupby/GroupByQueryConfig.java)
- [processing/src/main/java/org/apache/druid/query/groupby/GroupByQueryQueryToolChest.java](processing/src/main/java/org/apache/druid/query/groupby/GroupByQueryQueryToolChest.java)
- [processing/src/main/java/org/apache/druid/query/groupby/GroupByResourcesReservationPool.java](processing/src/main/java/org/apache/druid/query/groupby/GroupByResourcesReservationPool.java)
- [processing/src/main/java/org/apache/druid/query/groupby/GroupingEngine.java](processing/src/main/java/org/apache/druid/query/groupby/GroupingEngine.java)
- [processing/src/main/java/org/apache/druid/query/groupby/epinephelinae/ConcurrentGrouper.java](processing/src/main/java/org/apache/druid/query/groupby/epinephelinae/ConcurrentGrouper.java)
- [processing/src/main/java/org/apache/druid/query/groupby/epinephelinae/GroupByMergingQueryRunner.java](processing/src/main/java/org/apache/druid/query/groupby/epinephelinae/GroupByMergingQueryRunner.java)
- [processing/src/main/java/org/apache/druid/query/groupby/epinephelinae/GroupByRowProcessor.java](processing/src/main/java/org/apache/druid/query/groupby/epinephelinae/GroupByRowProcessor.java)
- [processing/src/main/java/org/apache/druid/query/groupby/epinephelinae/LimitedTemporaryStorage.java](processing/src/main/java/org/apache/druid/query/groupby/epinephelinae/LimitedTemporaryStorage.java)
- [processing/src/main/java/org/apache/druid/query/groupby/epinephelinae/RowBasedGrouperHelper.java](processing/src/main/java/org/apache/druid/query/groupby/epinephelinae/RowBasedGrouperHelper.java)
- [processing/src/main/java/org/apache/druid/query/groupby/epinephelinae/SpillOutputStream.java](processing/src/main/java/org/apache/druid/query/groupby/epinephelinae/SpillOutputStream.java)
- [processing/src/main/java/org/apache/druid/query/groupby/epinephelinae/SpillingGrouper.java](processing/src/main/java/org/apache/druid/query/groupby/epinephelinae/SpillingGrouper.java)
- [processing/src/main/java/org/apache/druid/query/groupby/epinephelinae/TemporaryStorageFileLimitException.java](processing/src/main/java/org/apache/druid/query/groupby/epinephelinae/TemporaryStorageFileLimitException.java)
- [processing/src/main/java/org/apache/druid/query/groupby/orderby/DefaultLimitSpec.java](processing/src/main/java/org/apache/druid/query/groupby/orderby/DefaultLimitSpec.java)
- [processing/src/main/java/org/apache/druid/query/metadata/metadata/SegmentAnalysis.java](processing/src/main/java/org/apache/druid/query/metadata/metadata/SegmentAnalysis.java)
- [processing/src/main/java/org/apache/druid/query/scan/ScanQuery.java](processing/src/main/java/org/apache/druid/query/scan/ScanQuery.java)
- [processing/src/main/java/org/apache/druid/query/scan/ScanQueryEngine.java](processing/src/main/java/org/apache/druid/query/scan/ScanQueryEngine.java)
- [processing/src/main/java/org/apache/druid/query/scan/ScanQueryLimitRowIterator.java](processing/src/main/java/org/apache/druid/query/scan/ScanQueryLimitRowIterator.java)
- [processing/src/main/java/org/apache/druid/query/scan/ScanQueryQueryToolChest.java](processing/src/main/java/org/apache/druid/query/scan/ScanQueryQueryToolChest.java)
- [processing/src/main/java/org/apache/druid/query/scan/ScanQueryRunnerFactory.java](processing/src/main/java/org/apache/druid/query/scan/ScanQueryRunnerFactory.java)
- [processing/src/main/java/org/apache/druid/query/scan/ScanResultValue.java](processing/src/main/java/org/apache/druid/query/scan/ScanResultValue.java)
- [processing/src/main/java/org/apache/druid/query/scan/ScanResultValueTimestampComparator.java](processing/src/main/java/org/apache/druid/query/scan/ScanResultValueTimestampComparator.java)
- [processing/src/main/java/org/apache/druid/query/search/SearchQuery.java](processing/src/main/java/org/apache/druid/query/search/SearchQuery.java)
- [processing/src/main/java/org/apache/druid/query/search/SearchQueryQueryToolChest.java](processing/src/main/java/org/apache/druid/query/search/SearchQueryQueryToolChest.java)
- [processing/src/main/java/org/apache/druid/query/select/SelectQuery.java](processing/src/main/java/org/apache/druid/query/select/SelectQuery.java)
- [processing/src/main/java/org/apache/druid/query/spec/SpecificSegmentQueryRunner.java](processing/src/main/java/org/apache/druid/query/spec/SpecificSegmentQueryRunner.java)
- [processing/src/main/java/org/apache/druid/query/timeboundary/TimeBoundaryQueryQueryToolChest.java](processing/src/main/java/org/apache/druid/query/timeboundary/TimeBoundaryQueryQueryToolChest.java)
- [processing/src/main/java/org/apache/druid/query/timeseries/TimeseriesQuery.java](processing/src/main/java/org/apache/druid/query/timeseries/TimeseriesQuery.java)
- [processing/src/main/java/org/apache/druid/query/timeseries/TimeseriesQueryQueryToolChest.java](processing/src/main/java/org/apache/druid/query/timeseries/TimeseriesQueryQueryToolChest.java)
- [processing/src/main/java/org/apache/druid/query/topn/BaseTopNAlgorithm.java](processing/src/main/java/org/apache/druid/query/topn/BaseTopNAlgorithm.java)
- [processing/src/main/java/org/apache/druid/query/topn/HeapBasedTopNAlgorithm.java](processing/src/main/java/org/apache/druid/query/topn/HeapBasedTopNAlgorithm.java)
- [processing/src/main/java/org/apache/druid/query/topn/PooledTopNAlgorithm.java](processing/src/main/java/org/apache/druid/query/topn/PooledTopNAlgorithm.java)
- [processing/src/main/java/org/apache/druid/query/topn/TimeExtractionTopNAlgorithm.java](processing/src/main/java/org/apache/druid/query/topn/TimeExtractionTopNAlgorithm.java)
- [processing/src/main/java/org/apache/druid/query/topn/TopNQuery.java](processing/src/main/java/org/apache/druid/query/topn/TopNQuery.java)
- [processing/src/main/java/org/apache/druid/query/topn/TopNQueryConfig.java](processing/src/main/java/org/apache/druid/query/topn/TopNQueryConfig.java)
- [processing/src/main/java/org/apache/druid/query/topn/TopNQueryEngine.java](processing/src/main/java/org/apache/druid/query/topn/TopNQueryEngine.java)
- [processing/src/main/java/org/apache/druid/query/topn/TopNQueryQueryToolChest.java](processing/src/main/java/org/apache/druid/query/topn/TopNQueryQueryToolChest.java)
- [processing/src/main/java/org/apache/druid/query/topn/types/NullableNumericTopNColumnAggregatesProcessor.java](processing/src/main/java/org/apache/druid/query/topn/types/NullableNumericTopNColumnAggregatesProcessor.java)
- [processing/src/main/java/org/apache/druid/query/topn/types/StringTopNColumnAggregatesProcessor.java](processing/src/main/java/org/apache/druid/query/topn/types/StringTopNColumnAggregatesProcessor.java)
- [processing/src/main/java/org/apache/druid/query/topn/types/TopNColumnAggregatesProcessorFactory.java](processing/src/main/java/org/apache/druid/query/topn/types/TopNColumnAggregatesProcessorFactory.java)
- [processing/src/main/java/org/apache/druid/segment/AsyncCursorHolder.java](processing/src/main/java/org/apache/druid/segment/AsyncCursorHolder.java)
- [processing/src/main/java/org/apache/druid/segment/CursorFactory.java](processing/src/main/java/org/apache/druid/segment/CursorFactory.java)
- [processing/src/main/java/org/apache/druid/segment/loading/TombstoneSegmentizerFactory.java](processing/src/main/java/org/apache/druid/segment/loading/TombstoneSegmentizerFactory.java)
- [processing/src/test/java/org/apache/druid/query/QueryContextTest.java](processing/src/test/java/org/apache/druid/query/QueryContextTest.java)
- [processing/src/test/java/org/apache/druid/query/QueryContextsTest.java](processing/src/test/java/org/apache/druid/query/QueryContextsTest.java)
- [processing/src/test/java/org/apache/druid/query/aggregation/DoubleSumAggregatorTest.java](processing/src/test/java/org/apache/druid/query/aggregation/DoubleSumAggregatorTest.java)
- [processing/src/test/java/org/apache/druid/query/aggregation/FilteredAggregatorFactoryTest.java](processing/src/test/java/org/apache/druid/query/aggregation/FilteredAggregatorFactoryTest.java)
- [processing/src/test/java/org/apache/druid/query/aggregation/firstlast/first/StringFirstBufferAggregatorTest.java](processing/src/test/java/org/apache/druid/query/aggregation/firstlast/first/StringFirstBufferAggregatorTest.java)
- [processing/src/test/java/org/apache/druid/query/aggregation/firstlast/last/StringLastBufferAggregatorTest.java](processing/src/test/java/org/apache/druid/query/aggregation/firstlast/last/StringLastBufferAggregatorTest.java)
- [processing/src/test/java/org/apache/druid/query/context/ResponseContextTest.java](processing/src/test/java/org/apache/druid/query/context/ResponseContextTest.java)
- [processing/src/test/java/org/apache/druid/query/groupby/GroupByQueryConfigTest.java](processing/src/test/java/org/apache/druid/query/groupby/GroupByQueryConfigTest.java)
- [processing/src/test/java/org/apache/druid/query/groupby/GroupByQueryQueryToolChestTest.java](processing/src/test/java/org/apache/druid/query/groupby/GroupByQueryQueryToolChestTest.java)
- [processing/src/test/java/org/apache/druid/query/groupby/GroupByQueryRunnerTest.java](processing/src/test/java/org/apache/druid/query/groupby/GroupByQueryRunnerTest.java)
- [processing/src/test/java/org/apache/druid/query/groupby/GroupByQueryTest.java](processing/src/test/java/org/apache/druid/query/groupby/GroupByQueryTest.java)
- [processing/src/test/java/org/apache/druid/query/groupby/GroupByResourcesReservationPoolTest.java](processing/src/test/java/org/apache/druid/query/groupby/GroupByResourcesReservationPoolTest.java)
- [processing/src/test/java/org/apache/druid/query/groupby/GroupByTimeseriesQueryRunnerTest.java](processing/src/test/java/org/apache/druid/query/groupby/GroupByTimeseriesQueryRunnerTest.java)
- [processing/src/test/java/org/apache/druid/query/groupby/epinephelinae/ConcurrentGrouperTest.java](processing/src/test/java/org/apache/druid/query/groupby/epinephelinae/ConcurrentGrouperTest.java)
- [processing/src/test/java/org/apache/druid/query/groupby/epinephelinae/SpillOutputStreamTest.java](processing/src/test/java/org/apache/druid/query/groupby/epinephelinae/SpillOutputStreamTest.java)
- [processing/src/test/java/org/apache/druid/query/groupby/epinephelinae/SpillingGrouperTest.java](processing/src/test/java/org/apache/druid/query/groupby/epinephelinae/SpillingGrouperTest.java)
- [processing/src/test/java/org/apache/druid/query/groupby/orderby/DefaultLimitSpecTest.java](processing/src/test/java/org/apache/druid/query/groupby/orderby/DefaultLimitSpecTest.java)
- [processing/src/test/java/org/apache/druid/query/scan/MultiSegmentScanQueryTest.java](processing/src/test/java/org/apache/druid/query/scan/MultiSegmentScanQueryTest.java)
- [processing/src/test/java/org/apache/druid/query/scan/ScanQueryRunnerFactoryTest.java](processing/src/test/java/org/apache/druid/query/scan/ScanQueryRunnerFactoryTest.java)
- [processing/src/test/java/org/apache/druid/query/scan/ScanQueryRunnerTest.java](processing/src/test/java/org/apache/druid/query/scan/ScanQueryRunnerTest.java)
- [processing/src/test/java/org/apache/druid/query/scan/ScanQuerySpecTest.java](processing/src/test/java/org/apache/druid/query/scan/ScanQuerySpecTest.java)
- [processing/src/test/java/org/apache/druid/query/scan/ScanQueryTest.java](processing/src/test/java/org/apache/druid/query/scan/ScanQueryTest.java)
- [processing/src/test/java/org/apache/druid/query/scan/ScanResultValueTest.java](processing/src/test/java/org/apache/druid/query/scan/ScanResultValueTest.java)
- [processing/src/test/java/org/apache/druid/query/scan/ScanResultValueTimestampComparatorTest.java](processing/src/test/java/org/apache/druid/query/scan/ScanResultValueTimestampComparatorTest.java)
- [processing/src/test/java/org/apache/druid/query/spec/SpecificSegmentQueryRunnerTest.java](processing/src/test/java/org/apache/druid/query/spec/SpecificSegmentQueryRunnerTest.java)
- [processing/src/test/java/org/apache/druid/query/timeseries/TimeseriesQueryQueryToolChestTest.java](processing/src/test/java/org/apache/druid/query/timeseries/TimeseriesQueryQueryToolChestTest.java)
- [processing/src/test/java/org/apache/druid/query/timeseries/TimeseriesQueryRunnerTest.java](processing/src/test/java/org/apache/druid/query/timeseries/TimeseriesQueryRunnerTest.java)
- [processing/src/test/java/org/apache/druid/query/timeseries/TimeseriesQueryTest.java](processing/src/test/java/org/apache/druid/query/timeseries/TimeseriesQueryTest.java)
- [processing/src/test/java/org/apache/druid/query/topn/TopNQueryEngineTest.java](processing/src/test/java/org/apache/druid/query/topn/TopNQueryEngineTest.java)
- [processing/src/test/java/org/apache/druid/query/topn/TopNQueryQueryToolChestTest.java](processing/src/test/java/org/apache/druid/query/topn/TopNQueryQueryToolChestTest.java)
- [processing/src/test/java/org/apache/druid/query/topn/TopNQueryRunnerTest.java](processing/src/test/java/org/apache/druid/query/topn/TopNQueryRunnerTest.java)
- [processing/src/test/java/org/apache/druid/query/topn/TopNQueryTest.java](processing/src/test/java/org/apache/druid/query/topn/TopNQueryTest.java)
- [processing/src/test/java/org/apache/druid/segment/AsyncCursorHolderTest.java](processing/src/test/java/org/apache/druid/segment/AsyncCursorHolderTest.java)
- [processing/src/test/java/org/apache/druid/segment/loading/TombstoneSegmentizerFactoryTest.java](processing/src/test/java/org/apache/druid/segment/loading/TombstoneSegmentizerFactoryTest.java)
- [server/src/main/java/org/apache/druid/client/CacheUtil.java](server/src/main/java/org/apache/druid/client/CacheUtil.java)
- [server/src/main/java/org/apache/druid/client/CachingClusteredClient.java](server/src/main/java/org/apache/druid/client/CachingClusteredClient.java)
- [server/src/main/java/org/apache/druid/server/ClientQuerySegmentWalker.java](server/src/main/java/org/apache/druid/server/ClientQuerySegmentWalker.java)
- [server/src/main/java/org/apache/druid/server/QueryScheduler.java](server/src/main/java/org/apache/druid/server/QueryScheduler.java)
- [server/src/main/java/org/apache/druid/server/QuerySchedulerConfig.java](server/src/main/java/org/apache/druid/server/QuerySchedulerConfig.java)
- [server/src/main/java/org/apache/druid/server/QuerySchedulerProvider.java](server/src/main/java/org/apache/druid/server/QuerySchedulerProvider.java)
- [server/src/main/java/org/apache/druid/server/SetAndVerifyContextQueryRunner.java](server/src/main/java/org/apache/druid/server/SetAndVerifyContextQueryRunner.java)
- [server/src/main/java/org/apache/druid/server/security/AnonymousAuthenticator.java](server/src/main/java/org/apache/druid/server/security/AnonymousAuthenticator.java)
- [server/src/test/java/org/apache/druid/client/CacheUtilTest.java](server/src/test/java/org/apache/druid/client/CacheUtilTest.java)
- [server/src/test/java/org/apache/druid/client/CachingClusteredClientFunctionalityTest.java](server/src/test/java/org/apache/druid/client/CachingClusteredClientFunctionalityTest.java)
- [server/src/test/java/org/apache/druid/client/CachingClusteredClientPerfTest.java](server/src/test/java/org/apache/druid/client/CachingClusteredClientPerfTest.java)
- [server/src/test/java/org/apache/druid/client/CachingClusteredClientTest.java](server/src/test/java/org/apache/druid/client/CachingClusteredClientTest.java)
- [server/src/test/java/org/apache/druid/server/ClientQuerySegmentWalkerTest.java](server/src/test/java/org/apache/druid/server/ClientQuerySegmentWalkerTest.java)
- [server/src/test/java/org/apache/druid/server/QuerySchedulerTest.java](server/src/test/java/org/apache/druid/server/QuerySchedulerTest.java)
- [server/src/test/java/org/apache/druid/server/QueryStackTests.java](server/src/test/java/org/apache/druid/server/QueryStackTests.java)
- [server/src/test/java/org/apache/druid/server/SetAndVerifyContextQueryRunnerTest.java](server/src/test/java/org/apache/druid/server/SetAndVerifyContextQueryRunnerTest.java)
- [server/src/test/java/org/apache/druid/server/SpecificSegmentsQuerySegmentWalker.java](server/src/test/java/org/apache/druid/server/SpecificSegmentsQuerySegmentWalker.java)
- [sql/src/test/java/org/apache/druid/quidem/DruidAvaticaTestDriver.java](sql/src/test/java/org/apache/druid/quidem/DruidAvaticaTestDriver.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/QueryTestRunner.java](sql/src/test/java/org/apache/druid/sql/calcite/QueryTestRunner.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/SqlTestFrameworkConfig.java](sql/src/test/java/org/apache/druid/sql/calcite/SqlTestFrameworkConfig.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/SqlTestFrameworkConfigTest.java](sql/src/test/java/org/apache/druid/sql/calcite/SqlTestFrameworkConfigTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/util/SqlTestFramework.java](sql/src/test/java/org/apache/druid/sql/calcite/util/SqlTestFramework.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/util/TestDataBuilder.java](sql/src/test/java/org/apache/druid/sql/calcite/util/TestDataBuilder.java)
- [sql/src/test/quidem/org.apache.druid.sql.calcite.DecoupledPlanningCalciteJoinQueryTest/testExactTopNOnInnerJoinWithLimit.iq](sql/src/test/quidem/org.apache.druid.sql.calcite.DecoupledPlanningCalciteJoinQueryTest/testExactTopNOnInnerJoinWithLimit.iq)
- [web-console/src/dialogs/edit-context-dialog/query-context-completions.ts](web-console/src/dialogs/edit-context-dialog/query-context-completions.ts)

</details>



This document describes Druid's native query types, which are the JSON-based queries that execute directly on Druid data nodes. Native queries are the fundamental query language of Druid and can be submitted via the JSON Querying API or generated automatically when SQL queries are translated by the [SQL Query Processing](4.1) layer.

## Native Query Architecture

Native queries are JSON objects submitted to Broker nodes, which parse them into internal query objects and distribute execution to Historical and realtime nodes. Each query type is optimized for specific query patterns and produces different internal execution strategies.

### Code-to-System Mapping: Query Execution
The following diagram maps the logical flow of a query to the specific Java classes and interfaces responsible for execution in the Druid codebase.

```mermaid
graph TB
    Client["Query Client"]
    Broker["Broker (ClientQuerySegmentWalker)"]
    
    subgraph "Query Types (org.apache.druid.query)"
        Timeseries["TimeseriesQuery"]
        TopN["TopNQuery"]
        GroupBy["GroupByQuery"]
        Scan["ScanQuery"]
    end
    
    subgraph "Execution Engines"
        GroupByEngine["GroupingEngine"]
        TopNEngine["TopNQueryEngine"]
        ScanEngine["ScanQueryEngine"]
    end
    
    subgraph "Data Access (org.apache.druid.segment)"
        Cursor["Cursor"]
        StorageAdapter["StorageAdapter"]
        Aggregator["AggregatorFactory"]
    end
    
    Client -- "POST /druid/v2" --> Broker
    Broker -- "walk()" --> Timeseries
    Broker -- "walk()" --> TopN
    Broker -- "walk()" --> GroupBy
    Broker -- "walk()" --> Scan
    
    GroupBy -- "process()" --> GroupByEngine
    TopN -- "query()" --> TopNEngine
    Scan -- "process()" --> ScanEngine
    
    GroupByEngine -- "makeCursors()" --> Cursor
    TopNEngine -- "makeCursors()" --> Cursor
    ScanEngine -- "makeCursors()" --> Cursor
    
    Cursor -- "getRow()" --> StorageAdapter
    Aggregator -- "aggregate()" --> Cursor
```
**Sources:** [server/src/main/java/org/apache/druid/server/ClientQuerySegmentWalker.java:100-151](), [processing/src/main/java/org/apache/druid/query/groupby/GroupingEngine.java:95-146](), [processing/src/main/java/org/apache/druid/query/scan/ScanQueryRunnerFactory.java:34-45](), [processing/src/main/java/org/apache/druid/query/topn/TopNQueryEngine.java:36-50]()

## Core Aggregation Query Types

### Timeseries Query
Timeseries queries aggregate data over time intervals without grouping by dimensions. They are the fastest aggregation query type because they avoid dimension dictionary lookups and grouping overhead.

*   **Key Class:** `org.apache.druid.query.timeseries.TimeseriesQuery` [processing/src/main/java/org/apache/druid/query/timeseries/TimeseriesQuery.java:35-50]()
*   **ToolChest:** `TimeseriesQueryQueryToolChest` [processing/src/main/java/org/apache/druid/query/timeseries/TimeseriesQueryQueryToolChest.java:44-60]()
*   **Behavior:** Supports `grandTotal` and `skipEmptyBuckets`. When granularity is `ALL` and the result is empty, it can return a default value (e.g., 0 for counts) to be SQL-compliant.

### TopN Query
TopN queries return the top N dimension values sorted by a metric. They are optimized for single-dimension queries with `ORDER BY` and `LIMIT` clauses, using specialized data structures like priority queues to maintain only the top N values during processing.

*   **Key Class:** `org.apache.druid.query.topn.TopNQuery` [processing/src/main/java/org/apache/druid/query/topn/TopNQuery.java:45-60]()
*   **Thresholds:** Controlled by `minTopNThreshold` in the query context [processing/src/main/java/org/apache/druid/query/QueryContexts.java:99-99]().
*   **Algorithm:** Can use a "pooled" algorithm for multi-pass execution when memory is constrained by high cardinality and many aggregators [processing/src/main/java/org/apache/druid/query/QueryContexts.java:102-107]().

### GroupBy Query
GroupBy queries group data by one or more dimensions. This is the most flexible aggregation query type, supporting complex features like `HAVING` clauses and multi-value dimensions.

*   **Implementation:** Handled by the `GroupingEngine` [processing/src/main/java/org/apache/druid/query/groupby/GroupingEngine.java:45-60]().
*   **Strategies:** 
    *   **v2 (Default):** Uses off-heap buffers and can spill to disk using `SpillingGrouper` [processing/src/main/java/org/apache/druid/query/groupby/epinephelinae/SpillingGrouper.java:40-60]().
    *   **Vectorized:** Optimized for batch processing, controlled by the `vectorize` context parameter [processing/src/main/java/org/apache/druid/query/groupby/GroupByQueryConfig.java:145-147]().
*   **Subtotals:** Supports `subtotalsSpec` to compute multiple groupings (e.g., ROLLUP) in a single pass [docs/querying/groupbyquery.md:145-165](), [processing/src/main/java/org/apache/druid/query/groupby/GroupByQuery.java:123-124]().

### Scan Query
Scan queries return raw data rows without aggregation.

*   **Key Class:** `org.apache.druid.query.scan.ScanQuery` [processing/src/main/java/org/apache/druid/query/scan/ScanQuery.java:55-70]()
*   **Result Formats:** Supports `list`, `compactedList`, and `frame`.
*   **Limits:** Uses `ScanRowsLimitJsonIncludeFilter` to handle serialization of row limits [codestyle/spotbugs-exclude.xml:50-50]().

## Query Context Parameters

The `QueryContext` (and helper `QueryContexts`) manages execution flags passed in the JSON request [processing/src/main/java/org/apache/druid/query/QueryContext.java:60-66]().

| Key | Description | File Reference |
| :--- | :--- | :--- |
| `priority` | Integer value for query prioritization. | [processing/src/main/java/org/apache/druid/query/QueryContexts.java:45-45]() |
| `timeout` | Query timeout in milliseconds. | [processing/src/main/java/org/apache/druid/query/QueryContexts.java:47-47]() |
| `vectorize` | Whether to use vectorized execution path. | [processing/src/main/java/org/apache/druid/query/QueryContexts.java:56-56]() |
| `finalize` | Whether to finalize partial results (e.g., HLL sketches). | [processing/src/main/java/org/apache/druid/query/QueryContexts.java:44-44]() |
| `enableParallelMerge` | Enables parallel merging on the Broker. | [processing/src/main/java/org/apache/druid/query/QueryContexts.java:52-52]() |
| `maxSubqueryRows` | Guardrail for subquery result size. | [processing/src/main/java/org/apache/druid/query/QueryContexts.java:59-59]() |

**Sources:** [processing/src/main/java/org/apache/druid/query/QueryContexts.java:41-100](), [docs/querying/query-context.md:30-43]()

## Execution Flow on Historical and Realtime Nodes

Native queries follow a scatter-gather pattern. The Broker identifies segments, and data nodes execute the query logic.

### Broker Logic: ClientQuerySegmentWalker
The `ClientQuerySegmentWalker` is the primary entry point on the Broker. It decides whether to run queries on the cluster via `CachingClusteredClient` or locally if data is available (e.g., inline datasources) [server/src/main/java/org/apache/druid/server/ClientQuerySegmentWalker.java:100-121]().

### Data Node Logic: QueryRunner
Each query type has a `QueryRunnerFactory`. On Historical nodes, the `mergeResults` method in the `QueryToolChest` is used to combine results from multiple segments [processing/src/main/java/org/apache/druid/query/groupby/GroupByQueryQueryToolChest.java:149-166]().

### GroupBy v2 Off-heap Execution
For GroupBy, Druid uses a `Grouper` interface to manage aggregation tables. If the hash table exceeds the merge buffer size, it uses `SpillingGrouper` to write sorted batches to temporary disk storage [processing/src/main/java/org/apache/druid/query/groupby/epinephelinae/RowBasedGrouperHelper.java:140-160]().

```mermaid
graph LR
    subgraph "GroupBy v2 Pipeline"
        Input["Segment Rows"]
        Buffer["Merge Buffer (Off-heap)"]
        Hash["Hash Table"]
        Spill["Disk (Temporary Storage)"]
        Merge["Merge Results"]
    end
    
    Input --> Hash
    Hash -- "In-memory" --> Buffer
    Hash -- "If Buffer Full" --> Spill
    Buffer --> Merge
    Spill --> Merge
```
**Sources:** [processing/src/main/java/org/apache/druid/query/groupby/epinephelinae/RowBasedGrouperHelper.java:128-157](), [processing/src/main/java/org/apache/druid/query/groupby/GroupByQueryConfig.java:95-106]()

## Multi-value Dimensions
When grouping on multi-value dimensions (MVDs), Druid generates one result row per value in the MVD. This can lead to more result rows than input rows [docs/querying/groupbyquery.md:136-143](). If a query encounters an unexpected MVD where it expects a single value, it throws `UnexpectedMultiValueDimensionException` [processing/src/test/java/org/apache/druid/query/groupby/GroupByQueryRunnerTest.java:118-118]().

## Specialized Aggregations
Native queries support various `AggregatorFactory` implementations:
*   **Exact:** `count`, `longSum`, `doubleSum`, `longMin`, `longMax` [processing/src/test/java/org/apache/druid/query/groupby/GroupByQueryRunnerTest.java:70-79]().
*   **Approximate:** `hyperUnique` (HLL), `cardinality` [processing/src/test/java/org/apache/druid/query/groupby/GroupByQueryRunnerTest.java:80-84]().
*   **First/Last:** `longFirst`, `longLast`, etc., which track values based on a time column [processing/src/test/java/org/apache/druid/query/groupby/GroupByQueryRunnerTest.java:81-82]().

**Sources:** [processing/src/test/java/org/apache/druid/query/groupby/GroupByQueryRunnerTest.java:69-90](), [processing/src/main/java/org/apache/druid/query/aggregation/FilteredAggregatorFactory.java:38-45]()

---

# Page: Segment Storage and Loading

# Segment Storage and Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/src/test/java/org/apache/druid/benchmark/indexing/metrics/SegmentGenerationMetricsBenchmark.java](benchmarks/src/test/java/org/apache/druid/benchmark/indexing/metrics/SegmentGenerationMetricsBenchmark.java)
- [embedded-tests/src/test/java/org/apache/druid/testing/embedded/indexing/StreamIndexTestBase.java](embedded-tests/src/test/java/org/apache/druid/testing/embedded/indexing/StreamIndexTestBase.java)
- [embedded-tests/src/test/java/org/apache/druid/testing/embedded/kinesis/KinesisDataFormatsTest.java](embedded-tests/src/test/java/org/apache/druid/testing/embedded/kinesis/KinesisDataFormatsTest.java)
- [embedded-tests/src/test/java/org/apache/druid/testing/embedded/query/QueryVirtualStorageTest.java](embedded-tests/src/test/java/org/apache/druid/testing/embedded/query/QueryVirtualStorageTest.java)
- [extensions-contrib/rabbit-stream-indexing-service/src/main/java/org/apache/druid/indexing/rabbitstream/RabbitStreamIndexTaskRunner.java](extensions-contrib/rabbit-stream-indexing-service/src/main/java/org/apache/druid/indexing/rabbitstream/RabbitStreamIndexTaskRunner.java)
- [extensions-contrib/rabbit-stream-indexing-service/src/main/java/org/apache/druid/indexing/rabbitstream/supervisor/RabbitStreamSupervisor.java](extensions-contrib/rabbit-stream-indexing-service/src/main/java/org/apache/druid/indexing/rabbitstream/supervisor/RabbitStreamSupervisor.java)
- [extensions-contrib/rabbit-stream-indexing-service/src/main/java/org/apache/druid/indexing/rabbitstream/supervisor/RabbitStreamSupervisorIOConfig.java](extensions-contrib/rabbit-stream-indexing-service/src/main/java/org/apache/druid/indexing/rabbitstream/supervisor/RabbitStreamSupervisorIOConfig.java)
- [extensions-contrib/rabbit-stream-indexing-service/src/test/java/org/apache/druid/indexing/rabbitstream/supervisor/RabbitStreamSupervisorTest.java](extensions-contrib/rabbit-stream-indexing-service/src/test/java/org/apache/druid/indexing/rabbitstream/supervisor/RabbitStreamSupervisorTest.java)
- [extensions-core/kafka-indexing-service/src/main/java/org/apache/druid/indexing/kafka/KafkaIndexTaskRunner.java](extensions-core/kafka-indexing-service/src/main/java/org/apache/druid/indexing/kafka/KafkaIndexTaskRunner.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/seekablestream/SeekableStreamIndexTaskRunnerTest.java](indexing-service/src/test/java/org/apache/druid/indexing/seekablestream/SeekableStreamIndexTaskRunnerTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/seekablestream/SeekableStreamSamplerSpecTest.java](indexing-service/src/test/java/org/apache/druid/indexing/seekablestream/SeekableStreamSamplerSpecTest.java)
- [processing/src/main/java/org/apache/druid/query/ChainedExecutionQueryRunner.java](processing/src/main/java/org/apache/druid/query/ChainedExecutionQueryRunner.java)
- [processing/src/main/java/org/apache/druid/query/DataSegmentAndDescriptor.java](processing/src/main/java/org/apache/druid/query/DataSegmentAndDescriptor.java)
- [processing/src/main/java/org/apache/druid/query/DirectQueryProcessingPool.java](processing/src/main/java/org/apache/druid/query/DirectQueryProcessingPool.java)
- [processing/src/main/java/org/apache/druid/query/ForwardingQueryProcessingPool.java](processing/src/main/java/org/apache/druid/query/ForwardingQueryProcessingPool.java)
- [processing/src/main/java/org/apache/druid/query/MetricsEmittingQueryProcessingPool.java](processing/src/main/java/org/apache/druid/query/MetricsEmittingQueryProcessingPool.java)
- [processing/src/main/java/org/apache/druid/query/QueryCapacityExceededException.java](processing/src/main/java/org/apache/druid/query/QueryCapacityExceededException.java)
- [processing/src/main/java/org/apache/druid/query/QueryInterruptedException.java](processing/src/main/java/org/apache/druid/query/QueryInterruptedException.java)
- [processing/src/main/java/org/apache/druid/query/QueryProcessingPool.java](processing/src/main/java/org/apache/druid/query/QueryProcessingPool.java)
- [processing/src/main/java/org/apache/druid/query/ResourceLimitExceededException.java](processing/src/main/java/org/apache/druid/query/ResourceLimitExceededException.java)
- [processing/src/main/java/org/apache/druid/query/metadata/SegmentMetadataQueryRunnerFactory.java](processing/src/main/java/org/apache/druid/query/metadata/SegmentMetadataQueryRunnerFactory.java)
- [processing/src/main/java/org/apache/druid/segment/loading/AcquireSegmentAction.java](processing/src/main/java/org/apache/druid/segment/loading/AcquireSegmentAction.java)
- [processing/src/test/java/org/apache/druid/query/ChainedExecutionQueryRunnerTest.java](processing/src/test/java/org/apache/druid/query/ChainedExecutionQueryRunnerTest.java)
- [processing/src/test/java/org/apache/druid/query/MetricsEmittingQueryProcessingPoolTest.java](processing/src/test/java/org/apache/druid/query/MetricsEmittingQueryProcessingPoolTest.java)
- [processing/src/test/java/org/apache/druid/query/QueryInterruptedExceptionTest.java](processing/src/test/java/org/apache/druid/query/QueryInterruptedExceptionTest.java)
- [server/src/main/java/org/apache/druid/client/DirectDruidClient.java](server/src/main/java/org/apache/druid/client/DirectDruidClient.java)
- [server/src/main/java/org/apache/druid/client/DirectDruidClientFactory.java](server/src/main/java/org/apache/druid/client/DirectDruidClientFactory.java)
- [server/src/main/java/org/apache/druid/client/JsonParserIterator.java](server/src/main/java/org/apache/druid/client/JsonParserIterator.java)
- [server/src/main/java/org/apache/druid/indexing/overlord/SegmentPublishResult.java](server/src/main/java/org/apache/druid/indexing/overlord/SegmentPublishResult.java)
- [server/src/main/java/org/apache/druid/query/RetryQueryRunner.java](server/src/main/java/org/apache/druid/query/RetryQueryRunner.java)
- [server/src/main/java/org/apache/druid/segment/loading/SegmentCacheEntryIdentifier.java](server/src/main/java/org/apache/druid/segment/loading/SegmentCacheEntryIdentifier.java)
- [server/src/main/java/org/apache/druid/segment/loading/SegmentCacheManager.java](server/src/main/java/org/apache/druid/segment/loading/SegmentCacheManager.java)
- [server/src/main/java/org/apache/druid/segment/loading/SegmentLoaderConfig.java](server/src/main/java/org/apache/druid/segment/loading/SegmentLoaderConfig.java)
- [server/src/main/java/org/apache/druid/segment/loading/SegmentLocalCacheManager.java](server/src/main/java/org/apache/druid/segment/loading/SegmentLocalCacheManager.java)
- [server/src/main/java/org/apache/druid/segment/loading/StorageLocation.java](server/src/main/java/org/apache/druid/segment/loading/StorageLocation.java)
- [server/src/main/java/org/apache/druid/segment/loading/StorageLocationStats.java](server/src/main/java/org/apache/druid/segment/loading/StorageLocationStats.java)
- [server/src/main/java/org/apache/druid/segment/loading/VirtualStorageLocationStats.java](server/src/main/java/org/apache/druid/segment/loading/VirtualStorageLocationStats.java)
- [server/src/main/java/org/apache/druid/segment/realtime/SegmentGenerationMetrics.java](server/src/main/java/org/apache/druid/segment/realtime/SegmentGenerationMetrics.java)
- [server/src/main/java/org/apache/druid/segment/realtime/appenderator/BaseAppenderatorDriver.java](server/src/main/java/org/apache/druid/segment/realtime/appenderator/BaseAppenderatorDriver.java)
- [server/src/main/java/org/apache/druid/segment/realtime/appenderator/BatchAppenderator.java](server/src/main/java/org/apache/druid/segment/realtime/appenderator/BatchAppenderator.java)
- [server/src/main/java/org/apache/druid/segment/realtime/appenderator/BatchAppenderatorDriver.java](server/src/main/java/org/apache/druid/segment/realtime/appenderator/BatchAppenderatorDriver.java)
- [server/src/main/java/org/apache/druid/segment/realtime/appenderator/SegmentsAndCommitMetadata.java](server/src/main/java/org/apache/druid/segment/realtime/appenderator/SegmentsAndCommitMetadata.java)
- [server/src/main/java/org/apache/druid/segment/realtime/appenderator/SinkQuerySegmentWalker.java](server/src/main/java/org/apache/druid/segment/realtime/appenderator/SinkQuerySegmentWalker.java)
- [server/src/main/java/org/apache/druid/segment/realtime/appenderator/StreamAppenderator.java](server/src/main/java/org/apache/druid/segment/realtime/appenderator/StreamAppenderator.java)
- [server/src/main/java/org/apache/druid/segment/realtime/appenderator/StreamAppenderatorDriver.java](server/src/main/java/org/apache/druid/segment/realtime/appenderator/StreamAppenderatorDriver.java)
- [server/src/main/java/org/apache/druid/segment/realtime/sink/Sink.java](server/src/main/java/org/apache/druid/segment/realtime/sink/Sink.java)
- [server/src/main/java/org/apache/druid/server/LocalQuerySegmentWalker.java](server/src/main/java/org/apache/druid/server/LocalQuerySegmentWalker.java)
- [server/src/main/java/org/apache/druid/server/SegmentManager.java](server/src/main/java/org/apache/druid/server/SegmentManager.java)
- [server/src/main/java/org/apache/druid/server/ServerManager.java](server/src/main/java/org/apache/druid/server/ServerManager.java)
- [server/src/main/java/org/apache/druid/server/coordination/SegmentLoadDropHandler.java](server/src/main/java/org/apache/druid/server/coordination/SegmentLoadDropHandler.java)
- [server/src/main/java/org/apache/druid/server/metrics/StorageMonitor.java](server/src/main/java/org/apache/druid/server/metrics/StorageMonitor.java)
- [server/src/test/java/org/apache/druid/client/DirectDruidClientTest.java](server/src/test/java/org/apache/druid/client/DirectDruidClientTest.java)
- [server/src/test/java/org/apache/druid/client/JsonParserIteratorTest.java](server/src/test/java/org/apache/druid/client/JsonParserIteratorTest.java)
- [server/src/test/java/org/apache/druid/client/QueuedTestHttpClient.java](server/src/test/java/org/apache/druid/client/QueuedTestHttpClient.java)
- [server/src/test/java/org/apache/druid/client/SimpleServerView.java](server/src/test/java/org/apache/druid/client/SimpleServerView.java)
- [server/src/test/java/org/apache/druid/client/TestHttpClient.java](server/src/test/java/org/apache/druid/client/TestHttpClient.java)
- [server/src/test/java/org/apache/druid/query/QueryRunnerBasedOnClusteredClientTestBase.java](server/src/test/java/org/apache/druid/query/QueryRunnerBasedOnClusteredClientTestBase.java)
- [server/src/test/java/org/apache/druid/query/RetryQueryRunnerTest.java](server/src/test/java/org/apache/druid/query/RetryQueryRunnerTest.java)
- [server/src/test/java/org/apache/druid/segment/loading/NoopSegmentCacheManager.java](server/src/test/java/org/apache/druid/segment/loading/NoopSegmentCacheManager.java)
- [server/src/test/java/org/apache/druid/segment/loading/SegmentLoaderConfigTest.java](server/src/test/java/org/apache/druid/segment/loading/SegmentLoaderConfigTest.java)
- [server/src/test/java/org/apache/druid/segment/loading/SegmentLocalCacheManagerConcurrencyTest.java](server/src/test/java/org/apache/druid/segment/loading/SegmentLocalCacheManagerConcurrencyTest.java)
- [server/src/test/java/org/apache/druid/segment/loading/SegmentLocalCacheManagerTest.java](server/src/test/java/org/apache/druid/segment/loading/SegmentLocalCacheManagerTest.java)
- [server/src/test/java/org/apache/druid/segment/loading/StorageLocationTest.java](server/src/test/java/org/apache/druid/segment/loading/StorageLocationTest.java)
- [server/src/test/java/org/apache/druid/segment/realtime/SegmentGenerationMetricsTest.java](server/src/test/java/org/apache/druid/segment/realtime/SegmentGenerationMetricsTest.java)
- [server/src/test/java/org/apache/druid/segment/realtime/appenderator/BatchAppenderatorDriverTest.java](server/src/test/java/org/apache/druid/segment/realtime/appenderator/BatchAppenderatorDriverTest.java)
- [server/src/test/java/org/apache/druid/segment/realtime/appenderator/BatchAppenderatorTest.java](server/src/test/java/org/apache/druid/segment/realtime/appenderator/BatchAppenderatorTest.java)
- [server/src/test/java/org/apache/druid/segment/realtime/appenderator/SegmentsAndCommitMetadataTest.java](server/src/test/java/org/apache/druid/segment/realtime/appenderator/SegmentsAndCommitMetadataTest.java)
- [server/src/test/java/org/apache/druid/segment/realtime/appenderator/StreamAppenderatorDriverFailTest.java](server/src/test/java/org/apache/druid/segment/realtime/appenderator/StreamAppenderatorDriverFailTest.java)
- [server/src/test/java/org/apache/druid/segment/realtime/appenderator/StreamAppenderatorDriverTest.java](server/src/test/java/org/apache/druid/segment/realtime/appenderator/StreamAppenderatorDriverTest.java)
- [server/src/test/java/org/apache/druid/segment/realtime/appenderator/StreamAppenderatorTest.java](server/src/test/java/org/apache/druid/segment/realtime/appenderator/StreamAppenderatorTest.java)
- [server/src/test/java/org/apache/druid/segment/realtime/appenderator/StreamAppenderatorTester.java](server/src/test/java/org/apache/druid/segment/realtime/appenderator/StreamAppenderatorTester.java)
- [server/src/test/java/org/apache/druid/server/SegmentManagerTest.java](server/src/test/java/org/apache/druid/server/SegmentManagerTest.java)
- [server/src/test/java/org/apache/druid/server/TestClusterQuerySegmentWalker.java](server/src/test/java/org/apache/druid/server/TestClusterQuerySegmentWalker.java)
- [server/src/test/java/org/apache/druid/server/coordination/SegmentLoadDropHandlerTest.java](server/src/test/java/org/apache/druid/server/coordination/SegmentLoadDropHandlerTest.java)
- [server/src/test/java/org/apache/druid/server/coordination/ServerManagerTest.java](server/src/test/java/org/apache/druid/server/coordination/ServerManagerTest.java)
- [server/src/test/java/org/apache/druid/server/coordinator/simulate/BlockingExecutorService.java](server/src/test/java/org/apache/druid/server/coordinator/simulate/BlockingExecutorService.java)
- [server/src/test/java/org/apache/druid/test/utils/TestSegmentCacheManager.java](server/src/test/java/org/apache/druid/test/utils/TestSegmentCacheManager.java)
- [services/src/test/java/org/apache/druid/cli/CliPeonTest.java](services/src/test/java/org/apache/druid/cli/CliPeonTest.java)

</details>



Segment storage and loading is the process by which Apache Druid moves data from deep storage to Historical nodes, manages local disk caches, and transitions data from real-time ingestion tasks to permanent storage. This lifecycle ensures that segments are highly available for queries while optimizing for local disk performance and memory usage.

## Segment Lifecycle and Storage Architecture

Segments exist in two primary states: "Remote" in deep storage (e.g., S3, HDFS) and "Local" on Historical nodes. The `SegmentCacheManager` is the primary interface for managing this lifecycle on a data-serving node [server/src/main/java/org/apache/druid/segment/loading/SegmentCacheManager.java:23-45]().

### Component Interaction Diagram

The following diagram illustrates how various code entities interact to move a segment from deep storage into a queryable state on a Historical node.

**Diagram: Segment Loading Data Flow**
```mermaid
graph TD
    subgraph "DeepStorage"
        DS["DataSegment (Remote Files)"]
    end

    subgraph "HistoricalNode"
        SLDH["SegmentLoadDropHandler"]
        SM["SegmentManager"]
        SLCM["SegmentLocalCacheManager"]
        Loc["StorageLocation (Local Disk)"]
        IndexIO["IndexIO"]
        
        SLDH -- "loadSegment(DataSegment)" --> SM
        SM -- "loadSegment(DataSegment)" --> SLCM
        SLCM -- "reserve(CacheEntry)" --> Loc
        SLCM -- "pull segment files" --> Loc
        SLCM -- "load(File, ObjectMapper)" --> IndexIO
        IndexIO -- "mmap" --> Seg["Segment Object (In-Memory)"]
    end

    DS -. "Download" .-> SLCM
```
Sources: [server/src/main/java/org/apache/druid/server/coordination/SegmentLoadDropHandler.java:146-180](), [server/src/main/java/org/apache/druid/server/SegmentManager.java:165-170](), [server/src/main/java/org/apache/druid/segment/loading/SegmentLocalCacheManager.java:75-120](), [server/src/main/java/org/apache/druid/segment/loading/StorageLocation.java:49-55]()

## SegmentLocalCacheManager

The `SegmentLocalCacheManager` is the core implementation of `SegmentCacheManager` used by Historical nodes to manage local segment files [server/src/main/java/org/apache/druid/segment/loading/SegmentLocalCacheManager.java:75](). It handles the concurrency of loading multiple segments and ensures that disk space is respected.

### Key Responsibilities
- **Concurrency Control**: Uses `ReferenceCountingLock` stored in `segmentLocks` to ensure that multiple threads do not attempt to load or drop the same segment simultaneously [server/src/main/java/org/apache/druid/segment/loading/SegmentLocalCacheManager.java:90-112]().
- **Location Selection**: Employs a `StorageLocationSelectorStrategy` (e.g., `LeastBytesUsedStorageLocationSelectorStrategy`) to distribute segments across multiple configured disk paths [server/src/main/java/org/apache/druid/segment/loading/SegmentLocalCacheManager.java:134-143]().
- **Bootstrap Loading**: On startup, it calls `getCachedSegments()` to scan configured locations and identify segments already present on disk [server/src/main/java/org/apache/druid/segment/loading/SegmentLocalCacheManager.java:189-190]().
- **On-Demand Loading**: Supports loading segments during query execution using `virtualStorageLoadOnDemandExec` when virtual storage is enabled [server/src/main/java/org/apache/druid/segment/loading/SegmentLocalCacheManager.java:118-124]().

Sources: [server/src/main/java/org/apache/druid/segment/loading/SegmentLocalCacheManager.java:84-143](), [server/src/test/java/org/apache/druid/segment/loading/SegmentLocalCacheManagerTest.java:148-156]()

## StorageLocation and Cache Management

A `StorageLocation` represents a specific directory on local disk where segments are stored [server/src/main/java/org/apache/druid/segment/loading/StorageLocation.java:94-98](). It manages disk space via two modes:

| Mode | Description |
| :--- | :--- |
| **Static Reservation** | Space is reserved indefinitely until the segment is explicitly dropped. Tracked in `staticCacheEntries` [server/src/main/java/org/apache/druid/segment/loading/StorageLocation.java:49-52](). |
| **Weak Reservation** | Space is managed via an eviction algorithm based on **SIEVE**. If disk space is needed, `reclaim(long)` unmounts and deletes weak entries [server/src/main/java/org/apache/druid/segment/loading/StorageLocation.java:53-68](). |

### Virtual Storage Mode
Druid supports a "Virtual Storage" mode where segments are loaded on-demand during query execution rather than eagerly on bootstrap [server/src/main/java/org/apache/druid/segment/loading/SegmentLocalCacheManager.java:145-165](). 
- **Ephemeral Entries**: If `isVirtualStorageEphemeral` is true, entries are unmounted immediately when query holds are released [server/src/main/java/org/apache/druid/segment/loading/StorageLocation.java:84-88]().
- **SIEVE Eviction**: Uses a `hand` pointer in a doubly linked list of `WeakCacheEntry` to find eviction candidates [server/src/main/java/org/apache/druid/segment/loading/StorageLocation.java:65-82]().

Sources: [server/src/main/java/org/apache/druid/segment/loading/StorageLocation.java:44-115](), [embedded-tests/src/test/java/org/apache/druid/testing/embedded/query/QueryVirtualStorageTest.java:87-101]()

## Segment Handoff

Handoff is the process where a real-time ingestion task (running on a MiddleManager or Indexer) finishes a segment, pushes it to deep storage, and signals the Coordinator to load it onto Historical nodes.

**Diagram: Handoff and Discovery**
```mermaid
sequenceDiagram
    participant App as StreamAppenderator
    participant DS as DeepStorage
    participant Meta as MetadataStore
    participant Coord as Coordinator
    participant Hist as Historical

    App->>App: "persistAll()" (Local Disk)
    App->>DS: "push()" (Upload Segment)
    App->>Meta: "announceSegment()" (Update Metadata)
    Coord->>Meta: "poll()" (Discover New Segment)
    Coord->>Hist: "addSegment" (ZNode/HTTP Instruction)
    Hist->>DS: "pull()" (Download to Local Cache)
    Hist->>Hist: "announceSegment()" (Zk Announcement)
```

### Appenderator Role
The `BaseAppenderatorDriver` and its subclasses (`StreamAppenderatorDriver`, `BatchAppenderatorDriver`) drive the `Appenderator` to index data and manage handoff [server/src/main/java/org/apache/druid/segment/realtime/appenderator/BaseAppenderatorDriver.java:85-86]().
- **Segment State**: Segments transition from `APPENDING` to `BOOTSTRAPPING`, `PUSHING`, and finally `PUBLISHING` [server/src/main/java/org/apache/druid/segment/realtime/appenderator/BaseAppenderatorDriver.java:47]().
- **SinkQuerySegmentWalker**: Handles queries against real-time segments (Sinks) that have not yet been handed off to Historical nodes [server/src/main/java/org/apache/druid/segment/realtime/appenderator/SinkQuerySegmentWalker.java:97-120]().

Sources: [server/src/main/java/org/apache/druid/segment/realtime/appenderator/BaseAppenderatorDriver.java:70-126](), [server/src/main/java/org/apache/druid/segment/realtime/appenderator/SinkQuerySegmentWalker.java:151-165](), [server/src/main/java/org/apache/druid/server/coordination/SegmentLoadDropHandler.java:146-180]()

## Query-Time Segment Acquisition

When a query arrives, the `SegmentManager` is responsible for providing access to the necessary segments [server/src/main/java/org/apache/druid/server/SegmentManager.java:67-71]().

1.  **`getSegmentsBundle`**: Partitions requested segments into `cachedSegments` (already on disk), `loadableSegments` (can be pulled on-demand via `acquireSegment`), or `missingSegments` [server/src/main/java/org/apache/druid/server/SegmentManager.java:147-158]().
2.  **`acquireSegment`**: Increments the reference count of a segment to ensure it is not dropped while a query is running [server/src/main/java/org/apache/druid/server/SegmentManager.java:188-195]().
3.  **SegmentLoadDropHandler**: Manages the physical loading/dropping tasks, using `SegmentDropLatch` to prevent race conditions between a drop request and a concurrent load request for the same segment [server/src/main/java/org/apache/druid/server/coordination/SegmentLoadDropHandler.java:72-75, 159-163]().

Sources: [server/src/main/java/org/apache/druid/server/SegmentManager.java:133-160](), [server/src/main/java/org/apache/druid/server/coordination/SegmentLoadDropHandler.java:146-170](), [server/src/main/java/org/apache/druid/server/SegmentManager.java:188-210]()

---

# Page: Expressions, Functions, and Filters

# Expressions, Functions, and Filters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/src/test/java/org/apache/druid/benchmark/FilterPartitionBenchmark.java](benchmarks/src/test/java/org/apache/druid/benchmark/FilterPartitionBenchmark.java)
- [benchmarks/src/test/java/org/apache/druid/benchmark/JoinAndLookupBenchmark.java](benchmarks/src/test/java/org/apache/druid/benchmark/JoinAndLookupBenchmark.java)
- [docs/design/segments.md](docs/design/segments.md)
- [docs/development/extensions-contrib/compressed-big-decimal.md](docs/development/extensions-contrib/compressed-big-decimal.md)
- [docs/development/extensions-core/bloom-filter.md](docs/development/extensions-core/bloom-filter.md)
- [docs/querying/math-expr.md](docs/querying/math-expr.md)
- [docs/querying/sql-aggregations.md](docs/querying/sql-aggregations.md)
- [docs/querying/sql-array-functions.md](docs/querying/sql-array-functions.md)
- [docs/querying/sql-data-types.md](docs/querying/sql-data-types.md)
- [docs/querying/sql-functions.md](docs/querying/sql-functions.md)
- [docs/querying/sql-json-functions.md](docs/querying/sql-json-functions.md)
- [docs/querying/sql-multivalue-string-functions.md](docs/querying/sql-multivalue-string-functions.md)
- [docs/querying/sql-scalar.md](docs/querying/sql-scalar.md)
- [embedded-tests/src/test/java/org/apache/druid/testing/embedded/msq/MultiStageQueryTest.java](embedded-tests/src/test/java/org/apache/druid/testing/embedded/msq/MultiStageQueryTest.java)
- [multi-stage-query/src/main/java/org/apache/druid/msq/indexing/destination/SegmentGenerationStageSpec.java](multi-stage-query/src/main/java/org/apache/druid/msq/indexing/destination/SegmentGenerationStageSpec.java)
- [multi-stage-query/src/test/java/org/apache/druid/msq/exec/MSQComplexGroupByTest.java](multi-stage-query/src/test/java/org/apache/druid/msq/exec/MSQComplexGroupByTest.java)
- [processing/src/main/java/org/apache/druid/data/input/Rows.java](processing/src/main/java/org/apache/druid/data/input/Rows.java)
- [processing/src/main/java/org/apache/druid/guice/ExpressionModule.java](processing/src/main/java/org/apache/druid/guice/ExpressionModule.java)
- [processing/src/main/java/org/apache/druid/math/expr/ApplyFunction.java](processing/src/main/java/org/apache/druid/math/expr/ApplyFunction.java)
- [processing/src/main/java/org/apache/druid/math/expr/BinaryEvalOpExprBase.java](processing/src/main/java/org/apache/druid/math/expr/BinaryEvalOpExprBase.java)
- [processing/src/main/java/org/apache/druid/math/expr/BinaryLogicalOperatorExpr.java](processing/src/main/java/org/apache/druid/math/expr/BinaryLogicalOperatorExpr.java)
- [processing/src/main/java/org/apache/druid/math/expr/BinaryMathOperatorExpr.java](processing/src/main/java/org/apache/druid/math/expr/BinaryMathOperatorExpr.java)
- [processing/src/main/java/org/apache/druid/math/expr/BuiltInExprMacros.java](processing/src/main/java/org/apache/druid/math/expr/BuiltInExprMacros.java)
- [processing/src/main/java/org/apache/druid/math/expr/Expr.java](processing/src/main/java/org/apache/druid/math/expr/Expr.java)
- [processing/src/main/java/org/apache/druid/math/expr/ExprEval.java](processing/src/main/java/org/apache/druid/math/expr/ExprEval.java)
- [processing/src/main/java/org/apache/druid/math/expr/ExprMacroTable.java](processing/src/main/java/org/apache/druid/math/expr/ExprMacroTable.java)
- [processing/src/main/java/org/apache/druid/math/expr/ExpressionProcessing.java](processing/src/main/java/org/apache/druid/math/expr/ExpressionProcessing.java)
- [processing/src/main/java/org/apache/druid/math/expr/ExpressionProcessingConfig.java](processing/src/main/java/org/apache/druid/math/expr/ExpressionProcessingConfig.java)
- [processing/src/main/java/org/apache/druid/math/expr/ExpressionTypeConversion.java](processing/src/main/java/org/apache/druid/math/expr/ExpressionTypeConversion.java)
- [processing/src/main/java/org/apache/druid/math/expr/Function.java](processing/src/main/java/org/apache/druid/math/expr/Function.java)
- [processing/src/main/java/org/apache/druid/math/expr/FunctionalExpr.java](processing/src/main/java/org/apache/druid/math/expr/FunctionalExpr.java)
- [processing/src/main/java/org/apache/druid/math/expr/Parser.java](processing/src/main/java/org/apache/druid/math/expr/Parser.java)
- [processing/src/main/java/org/apache/druid/math/expr/UnaryOperatorExpr.java](processing/src/main/java/org/apache/druid/math/expr/UnaryOperatorExpr.java)
- [processing/src/main/java/org/apache/druid/math/expr/vector/ExprEvalDoubleVector.java](processing/src/main/java/org/apache/druid/math/expr/vector/ExprEvalDoubleVector.java)
- [processing/src/main/java/org/apache/druid/math/expr/vector/ExprEvalLongVector.java](processing/src/main/java/org/apache/druid/math/expr/vector/ExprEvalLongVector.java)
- [processing/src/main/java/org/apache/druid/math/expr/vector/ExprEvalObjectVector.java](processing/src/main/java/org/apache/druid/math/expr/vector/ExprEvalObjectVector.java)
- [processing/src/main/java/org/apache/druid/math/expr/vector/ExprEvalVector.java](processing/src/main/java/org/apache/druid/math/expr/vector/ExprEvalVector.java)
- [processing/src/main/java/org/apache/druid/math/expr/vector/FallbackVectorProcessor.java](processing/src/main/java/org/apache/druid/math/expr/vector/FallbackVectorProcessor.java)
- [processing/src/main/java/org/apache/druid/math/expr/vector/IfDoubleVectorProcessor.java](processing/src/main/java/org/apache/druid/math/expr/vector/IfDoubleVectorProcessor.java)
- [processing/src/main/java/org/apache/druid/math/expr/vector/IfFunctionVectorProcessor.java](processing/src/main/java/org/apache/druid/math/expr/vector/IfFunctionVectorProcessor.java)
- [processing/src/main/java/org/apache/druid/math/expr/vector/IfLongVectorProcessor.java](processing/src/main/java/org/apache/druid/math/expr/vector/IfLongVectorProcessor.java)
- [processing/src/main/java/org/apache/druid/math/expr/vector/IfObjectVectorProcessor.java](processing/src/main/java/org/apache/druid/math/expr/vector/IfObjectVectorProcessor.java)
- [processing/src/main/java/org/apache/druid/math/expr/vector/VectorComparisonProcessors.java](processing/src/main/java/org/apache/druid/math/expr/vector/VectorComparisonProcessors.java)
- [processing/src/main/java/org/apache/druid/math/expr/vector/VectorConditionalProcessors.java](processing/src/main/java/org/apache/druid/math/expr/vector/VectorConditionalProcessors.java)
- [processing/src/main/java/org/apache/druid/math/expr/vector/VectorMathProcessors.java](processing/src/main/java/org/apache/druid/math/expr/vector/VectorMathProcessors.java)
- [processing/src/main/java/org/apache/druid/query/aggregation/post/ExpressionPostAggregator.java](processing/src/main/java/org/apache/druid/query/aggregation/post/ExpressionPostAggregator.java)
- [processing/src/main/java/org/apache/druid/query/expression/NestedDataExpressions.java](processing/src/main/java/org/apache/druid/query/expression/NestedDataExpressions.java)
- [processing/src/main/java/org/apache/druid/query/filter/EqualityFilter.java](processing/src/main/java/org/apache/druid/query/filter/EqualityFilter.java)
- [processing/src/main/java/org/apache/druid/query/filter/ExpressionDimFilter.java](processing/src/main/java/org/apache/druid/query/filter/ExpressionDimFilter.java)
- [processing/src/main/java/org/apache/druid/query/filter/FilterSegmentPruner.java](processing/src/main/java/org/apache/druid/query/filter/FilterSegmentPruner.java)
- [processing/src/main/java/org/apache/druid/query/filter/RangeFilter.java](processing/src/main/java/org/apache/druid/query/filter/RangeFilter.java)
- [processing/src/main/java/org/apache/druid/query/filter/TypedInFilter.java](processing/src/main/java/org/apache/druid/query/filter/TypedInFilter.java)
- [processing/src/main/java/org/apache/druid/query/planning/PreJoinableClause.java](processing/src/main/java/org/apache/druid/query/planning/PreJoinableClause.java)
- [processing/src/main/java/org/apache/druid/query/rowsandcols/concrete/ColumnHolderRACColumn.java](processing/src/main/java/org/apache/druid/query/rowsandcols/concrete/ColumnHolderRACColumn.java)
- [processing/src/main/java/org/apache/druid/segment/AutoTypeColumnIndexer.java](processing/src/main/java/org/apache/druid/segment/AutoTypeColumnIndexer.java)
- [processing/src/main/java/org/apache/druid/segment/AutoTypeColumnMerger.java](processing/src/main/java/org/apache/druid/segment/AutoTypeColumnMerger.java)
- [processing/src/main/java/org/apache/druid/segment/VirtualColumn.java](processing/src/main/java/org/apache/druid/segment/VirtualColumn.java)
- [processing/src/main/java/org/apache/druid/segment/VirtualColumns.java](processing/src/main/java/org/apache/druid/segment/VirtualColumns.java)
- [processing/src/main/java/org/apache/druid/segment/column/ColumnTypeFactory.java](processing/src/main/java/org/apache/druid/segment/column/ColumnTypeFactory.java)
- [processing/src/main/java/org/apache/druid/segment/column/TypeStrategies.java](processing/src/main/java/org/apache/druid/segment/column/TypeStrategies.java)
- [processing/src/main/java/org/apache/druid/segment/column/Types.java](processing/src/main/java/org/apache/druid/segment/column/Types.java)
- [processing/src/main/java/org/apache/druid/segment/data/AtomicIntegerReadableOffset.java](processing/src/main/java/org/apache/druid/segment/data/AtomicIntegerReadableOffset.java)
- [processing/src/main/java/org/apache/druid/segment/data/FixedIndexedWriter.java](processing/src/main/java/org/apache/druid/segment/data/FixedIndexedWriter.java)
- [processing/src/main/java/org/apache/druid/segment/filter/ExpressionFilter.java](processing/src/main/java/org/apache/druid/segment/filter/ExpressionFilter.java)
- [processing/src/main/java/org/apache/druid/segment/filter/Filters.java](processing/src/main/java/org/apache/druid/segment/filter/Filters.java)
- [processing/src/main/java/org/apache/druid/segment/filter/cnf/CNFFilterExplosionException.java](processing/src/main/java/org/apache/druid/segment/filter/cnf/CNFFilterExplosionException.java)
- [processing/src/main/java/org/apache/druid/segment/filter/cnf/CalciteCnfHelper.java](processing/src/main/java/org/apache/druid/segment/filter/cnf/CalciteCnfHelper.java)
- [processing/src/main/java/org/apache/druid/segment/filter/cnf/HiveCnfHelper.java](processing/src/main/java/org/apache/druid/segment/filter/cnf/HiveCnfHelper.java)
- [processing/src/main/java/org/apache/druid/segment/incremental/IncrementalIndexAdapter.java](processing/src/main/java/org/apache/druid/segment/incremental/IncrementalIndexAdapter.java)
- [processing/src/main/java/org/apache/druid/segment/index/AllFalseBitmapColumnIndex.java](processing/src/main/java/org/apache/druid/segment/index/AllFalseBitmapColumnIndex.java)
- [processing/src/main/java/org/apache/druid/segment/index/IndexedUtf8ValueIndexes.java](processing/src/main/java/org/apache/druid/segment/index/IndexedUtf8ValueIndexes.java)
- [processing/src/main/java/org/apache/druid/segment/index/semantic/ArrayElementIndexes.java](processing/src/main/java/org/apache/druid/segment/index/semantic/ArrayElementIndexes.java)
- [processing/src/main/java/org/apache/druid/segment/index/semantic/ValueIndexes.java](processing/src/main/java/org/apache/druid/segment/index/semantic/ValueIndexes.java)
- [processing/src/main/java/org/apache/druid/segment/join/HashJoinSegment.java](processing/src/main/java/org/apache/druid/segment/join/HashJoinSegment.java)
- [processing/src/main/java/org/apache/druid/segment/join/filter/JoinFilterAnalyzer.java](processing/src/main/java/org/apache/druid/segment/join/filter/JoinFilterAnalyzer.java)
- [processing/src/main/java/org/apache/druid/segment/join/filter/JoinFilterPreAnalysis.java](processing/src/main/java/org/apache/druid/segment/join/filter/JoinFilterPreAnalysis.java)
- [processing/src/main/java/org/apache/druid/segment/join/filter/JoinFilterPreAnalysisKey.java](processing/src/main/java/org/apache/druid/segment/join/filter/JoinFilterPreAnalysisKey.java)
- [processing/src/main/java/org/apache/druid/segment/join/filter/JoinableClauses.java](processing/src/main/java/org/apache/druid/segment/join/filter/JoinableClauses.java)
- [processing/src/main/java/org/apache/druid/segment/nested/CompressedNestedDataComplexColumn.java](processing/src/main/java/org/apache/druid/segment/nested/CompressedNestedDataComplexColumn.java)
- [processing/src/main/java/org/apache/druid/segment/nested/FieldTypeInfo.java](processing/src/main/java/org/apache/druid/segment/nested/FieldTypeInfo.java)
- [processing/src/main/java/org/apache/druid/segment/nested/NestedDataColumnSerializer.java](processing/src/main/java/org/apache/druid/segment/nested/NestedDataColumnSerializer.java)
- [processing/src/main/java/org/apache/druid/segment/nested/NestedDataColumnSupplier.java](processing/src/main/java/org/apache/druid/segment/nested/NestedDataColumnSupplier.java)
- [processing/src/main/java/org/apache/druid/segment/nested/NestedDataColumnSupplierV4.java](processing/src/main/java/org/apache/druid/segment/nested/NestedDataColumnSupplierV4.java)
- [processing/src/main/java/org/apache/druid/segment/nested/NestedDataColumnV3.java](processing/src/main/java/org/apache/druid/segment/nested/NestedDataColumnV3.java)
- [processing/src/main/java/org/apache/druid/segment/nested/NestedDataColumnV4.java](processing/src/main/java/org/apache/druid/segment/nested/NestedDataColumnV4.java)
- [processing/src/main/java/org/apache/druid/segment/nested/NestedDataColumnV5.java](processing/src/main/java/org/apache/druid/segment/nested/NestedDataColumnV5.java)
- [processing/src/main/java/org/apache/druid/segment/nested/NestedDataComplexColumn.java](processing/src/main/java/org/apache/druid/segment/nested/NestedDataComplexColumn.java)
- [processing/src/main/java/org/apache/druid/segment/nested/NestedDataComplexTypeSerde.java](processing/src/main/java/org/apache/druid/segment/nested/NestedDataComplexTypeSerde.java)
- [processing/src/main/java/org/apache/druid/segment/nested/NestedFieldDictionaryEncodedColumn.java](processing/src/main/java/org/apache/druid/segment/nested/NestedFieldDictionaryEncodedColumn.java)
- [processing/src/main/java/org/apache/druid/segment/nested/NestedPathArrayElement.java](processing/src/main/java/org/apache/druid/segment/nested/NestedPathArrayElement.java)
- [processing/src/main/java/org/apache/druid/segment/nested/NestedPathFinder.java](processing/src/main/java/org/apache/druid/segment/nested/NestedPathFinder.java)
- [processing/src/main/java/org/apache/druid/segment/nested/ObjectStorageEncoding.java](processing/src/main/java/org/apache/druid/segment/nested/ObjectStorageEncoding.java)
- [processing/src/main/java/org/apache/druid/segment/nested/StructuredData.java](processing/src/main/java/org/apache/druid/segment/nested/StructuredData.java)
- [processing/src/main/java/org/apache/druid/segment/nested/StructuredDataBuilder.java](processing/src/main/java/org/apache/druid/segment/nested/StructuredDataBuilder.java)
- [processing/src/main/java/org/apache/druid/segment/nested/VariantColumn.java](processing/src/main/java/org/apache/druid/segment/nested/VariantColumn.java)
- [processing/src/main/java/org/apache/druid/segment/transform/ExpressionTransform.java](processing/src/main/java/org/apache/druid/segment/transform/ExpressionTransform.java)
- [processing/src/main/java/org/apache/druid/segment/virtual/ExpressionPlan.java](processing/src/main/java/org/apache/druid/segment/virtual/ExpressionPlan.java)
- [processing/src/main/java/org/apache/druid/segment/virtual/ExpressionPlanner.java](processing/src/main/java/org/apache/druid/segment/virtual/ExpressionPlanner.java)
- [processing/src/main/java/org/apache/druid/segment/virtual/ExpressionSelectors.java](processing/src/main/java/org/apache/druid/segment/virtual/ExpressionSelectors.java)
- [processing/src/main/java/org/apache/druid/segment/virtual/ExpressionVirtualColumn.java](processing/src/main/java/org/apache/druid/segment/virtual/ExpressionVirtualColumn.java)
- [processing/src/main/java/org/apache/druid/segment/virtual/NestedFieldVirtualColumn.java](processing/src/main/java/org/apache/druid/segment/virtual/NestedFieldVirtualColumn.java)
- [processing/src/main/java/org/apache/druid/segment/virtual/NestedMergeVirtualColumn.java](processing/src/main/java/org/apache/druid/segment/virtual/NestedMergeVirtualColumn.java)
- [processing/src/main/java/org/apache/druid/segment/virtual/NestedObjectVirtualColumn.java](processing/src/main/java/org/apache/druid/segment/virtual/NestedObjectVirtualColumn.java)
- [processing/src/main/java/org/apache/druid/segment/virtual/PrefixFilteredVirtualColumn.java](processing/src/main/java/org/apache/druid/segment/virtual/PrefixFilteredVirtualColumn.java)
- [processing/src/main/java/org/apache/druid/segment/virtual/RegexFilteredVirtualColumn.java](processing/src/main/java/org/apache/druid/segment/virtual/RegexFilteredVirtualColumn.java)
- [processing/src/main/java/org/apache/druid/segment/virtual/VirtualColumnCacheHelper.java](processing/src/main/java/org/apache/druid/segment/virtual/VirtualColumnCacheHelper.java)
- [processing/src/main/java/org/apache/druid/timeline/DataSegment.java](processing/src/main/java/org/apache/druid/timeline/DataSegment.java)
- [processing/src/main/java/org/apache/druid/timeline/partition/BaseDimensionRangeShardSpec.java](processing/src/main/java/org/apache/druid/timeline/partition/BaseDimensionRangeShardSpec.java)
- [processing/src/main/java/org/apache/druid/timeline/partition/ShardSpec.java](processing/src/main/java/org/apache/druid/timeline/partition/ShardSpec.java)
- [processing/src/test/java/org/apache/druid/data/input/impl/RowsTest.java](processing/src/test/java/org/apache/druid/data/input/impl/RowsTest.java)
- [processing/src/test/java/org/apache/druid/math/expr/EvalTest.java](processing/src/test/java/org/apache/druid/math/expr/EvalTest.java)
- [processing/src/test/java/org/apache/druid/math/expr/ExprEvalTest.java](processing/src/test/java/org/apache/druid/math/expr/ExprEvalTest.java)
- [processing/src/test/java/org/apache/druid/math/expr/ExprTest.java](processing/src/test/java/org/apache/druid/math/expr/ExprTest.java)
- [processing/src/test/java/org/apache/druid/math/expr/FunctionTest.java](processing/src/test/java/org/apache/druid/math/expr/FunctionTest.java)
- [processing/src/test/java/org/apache/druid/math/expr/OutputTypeTest.java](processing/src/test/java/org/apache/druid/math/expr/OutputTypeTest.java)
- [processing/src/test/java/org/apache/druid/math/expr/VectorExprResultConsistencyTest.java](processing/src/test/java/org/apache/druid/math/expr/VectorExprResultConsistencyTest.java)
- [processing/src/test/java/org/apache/druid/query/MultiValuedDimensionTest.java](processing/src/test/java/org/apache/druid/query/MultiValuedDimensionTest.java)
- [processing/src/test/java/org/apache/druid/query/NestedDataTestUtils.java](processing/src/test/java/org/apache/druid/query/NestedDataTestUtils.java)
- [processing/src/test/java/org/apache/druid/query/expression/NestedDataExpressionsTest.java](processing/src/test/java/org/apache/druid/query/expression/NestedDataExpressionsTest.java)
- [processing/src/test/java/org/apache/druid/query/expression/TestExprMacroTable.java](processing/src/test/java/org/apache/druid/query/expression/TestExprMacroTable.java)
- [processing/src/test/java/org/apache/druid/query/filter/FilterSegmentPrunerTest.java](processing/src/test/java/org/apache/druid/query/filter/FilterSegmentPrunerTest.java)
- [processing/src/test/java/org/apache/druid/query/groupby/NestedDataGroupByQueryTest.java](processing/src/test/java/org/apache/druid/query/groupby/NestedDataGroupByQueryTest.java)
- [processing/src/test/java/org/apache/druid/query/groupby/NestedGroupByArrayQueryTest.java](processing/src/test/java/org/apache/druid/query/groupby/NestedGroupByArrayQueryTest.java)
- [processing/src/test/java/org/apache/druid/query/planning/PreJoinableClauseTest.java](processing/src/test/java/org/apache/druid/query/planning/PreJoinableClauseTest.java)
- [processing/src/test/java/org/apache/druid/query/scan/NestedDataScanQueryTest.java](processing/src/test/java/org/apache/druid/query/scan/NestedDataScanQueryTest.java)
- [processing/src/test/java/org/apache/druid/query/timeseries/NestedDataTimeseriesQueryTest.java](processing/src/test/java/org/apache/druid/query/timeseries/NestedDataTimeseriesQueryTest.java)
- [processing/src/test/java/org/apache/druid/segment/AutoTypeColumnIndexerTest.java](processing/src/test/java/org/apache/druid/segment/AutoTypeColumnIndexerTest.java)
- [processing/src/test/java/org/apache/druid/segment/VirtualColumnsTest.java](processing/src/test/java/org/apache/druid/segment/VirtualColumnsTest.java)
- [processing/src/test/java/org/apache/druid/segment/column/TypeStrategiesTest.java](processing/src/test/java/org/apache/druid/segment/column/TypeStrategiesTest.java)
- [processing/src/test/java/org/apache/druid/segment/filter/ArrayContainsElementFilterTests.java](processing/src/test/java/org/apache/druid/segment/filter/ArrayContainsElementFilterTests.java)
- [processing/src/test/java/org/apache/druid/segment/filter/BaseFilterTest.java](processing/src/test/java/org/apache/druid/segment/filter/BaseFilterTest.java)
- [processing/src/test/java/org/apache/druid/segment/filter/EqualityFilterTests.java](processing/src/test/java/org/apache/druid/segment/filter/EqualityFilterTests.java)
- [processing/src/test/java/org/apache/druid/segment/filter/ExpressionFilterTest.java](processing/src/test/java/org/apache/druid/segment/filter/ExpressionFilterTest.java)
- [processing/src/test/java/org/apache/druid/segment/filter/FilterCnfConversionTest.java](processing/src/test/java/org/apache/druid/segment/filter/FilterCnfConversionTest.java)
- [processing/src/test/java/org/apache/druid/segment/filter/FilterPartitionTest.java](processing/src/test/java/org/apache/druid/segment/filter/FilterPartitionTest.java)
- [processing/src/test/java/org/apache/druid/segment/filter/InFilterTests.java](processing/src/test/java/org/apache/druid/segment/filter/InFilterTests.java)
- [processing/src/test/java/org/apache/druid/segment/filter/RangeFilterTests.java](processing/src/test/java/org/apache/druid/segment/filter/RangeFilterTests.java)
- [processing/src/test/java/org/apache/druid/segment/join/HashJoinSegmentTest.java](processing/src/test/java/org/apache/druid/segment/join/HashJoinSegmentTest.java)
- [processing/src/test/java/org/apache/druid/segment/join/JoinFilterAnalyzerTest.java](processing/src/test/java/org/apache/druid/segment/join/JoinFilterAnalyzerTest.java)
- [processing/src/test/java/org/apache/druid/segment/nested/NestedDataColumnSupplierEmptyFieldsBugTest.java](processing/src/test/java/org/apache/druid/segment/nested/NestedDataColumnSupplierEmptyFieldsBugTest.java)
- [processing/src/test/java/org/apache/druid/segment/nested/NestedDataColumnSupplierFieldDictionaryFixupTest.java](processing/src/test/java/org/apache/druid/segment/nested/NestedDataColumnSupplierFieldDictionaryFixupTest.java)
- [processing/src/test/java/org/apache/druid/segment/nested/NestedDataColumnSupplierTest.java](processing/src/test/java/org/apache/druid/segment/nested/NestedDataColumnSupplierTest.java)
- [processing/src/test/java/org/apache/druid/segment/nested/NestedDataColumnSupplierV4Test.java](processing/src/test/java/org/apache/druid/segment/nested/NestedDataColumnSupplierV4Test.java)
- [processing/src/test/java/org/apache/druid/segment/nested/NestedFieldColumnSelectorsTest.java](processing/src/test/java/org/apache/druid/segment/nested/NestedFieldColumnSelectorsTest.java)
- [processing/src/test/java/org/apache/druid/segment/nested/NestedFieldTypeInfoTest.java](processing/src/test/java/org/apache/druid/segment/nested/NestedFieldTypeInfoTest.java)
- [processing/src/test/java/org/apache/druid/segment/nested/NestedPathFinderTest.java](processing/src/test/java/org/apache/druid/segment/nested/NestedPathFinderTest.java)
- [processing/src/test/java/org/apache/druid/segment/nested/StructuredDataTest.java](processing/src/test/java/org/apache/druid/segment/nested/StructuredDataTest.java)
- [processing/src/test/java/org/apache/druid/segment/transform/TransformerTest.java](processing/src/test/java/org/apache/druid/segment/transform/TransformerTest.java)
- [processing/src/test/java/org/apache/druid/segment/virtual/ExpressionPlannerTest.java](processing/src/test/java/org/apache/druid/segment/virtual/ExpressionPlannerTest.java)
- [processing/src/test/java/org/apache/druid/segment/virtual/ExpressionSelectorsTest.java](processing/src/test/java/org/apache/druid/segment/virtual/ExpressionSelectorsTest.java)
- [processing/src/test/java/org/apache/druid/segment/virtual/ExpressionVirtualColumnTest.java](processing/src/test/java/org/apache/druid/segment/virtual/ExpressionVirtualColumnTest.java)
- [processing/src/test/java/org/apache/druid/segment/virtual/NestedFieldVirtualColumnTest.java](processing/src/test/java/org/apache/druid/segment/virtual/NestedFieldVirtualColumnTest.java)
- [processing/src/test/java/org/apache/druid/segment/virtual/NestedMergeVirtualColumnTest.java](processing/src/test/java/org/apache/druid/segment/virtual/NestedMergeVirtualColumnTest.java)
- [processing/src/test/java/org/apache/druid/segment/virtual/PrefixFilteredVirtualColumnTest.java](processing/src/test/java/org/apache/druid/segment/virtual/PrefixFilteredVirtualColumnTest.java)
- [processing/src/test/java/org/apache/druid/segment/virtual/RegexFilteredVirtualColumnTest.java](processing/src/test/java/org/apache/druid/segment/virtual/RegexFilteredVirtualColumnTest.java)
- [processing/src/test/resources/nested-all-types-test-data.json](processing/src/test/resources/nested-all-types-test-data.json)
- [processing/src/test/resources/nested-array-test-data.json](processing/src/test/resources/nested-array-test-data.json)
- [server/src/test/java/org/apache/druid/segment/metadata/TestCoordinatorServerView.java](server/src/test/java/org/apache/druid/segment/metadata/TestCoordinatorServerView.java)
- [server/src/test/java/org/apache/druid/server/coordinator/CostBalancerStrategyBenchmark.java](server/src/test/java/org/apache/druid/server/coordinator/CostBalancerStrategyBenchmark.java)
- [server/src/test/java/org/apache/druid/server/coordinator/CreateDataSegments.java](server/src/test/java/org/apache/druid/server/coordinator/CreateDataSegments.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/aggregation/builtin/EarliestLatestAnySqlAggregator.java](sql/src/main/java/org/apache/druid/sql/calcite/aggregation/builtin/EarliestLatestAnySqlAggregator.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/aggregation/builtin/EarliestLatestBySqlAggregator.java](sql/src/main/java/org/apache/druid/sql/calcite/aggregation/builtin/EarliestLatestBySqlAggregator.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/expression/builtin/NestedDataOperatorConversions.java](sql/src/main/java/org/apache/druid/sql/calcite/expression/builtin/NestedDataOperatorConversions.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/CalciteNestedDataQueryTest.java](sql/src/test/java/org/apache/druid/sql/calcite/CalciteNestedDataQueryTest.java)

</details>



Apache Druid provides a robust expression language and a comprehensive set of functions and filters to enable complex analytical queries. These components bridge the gap between high-level SQL/Native queries and the underlying segment data storage.

## 1. Expression Language (math.expr)

Druid uses a custom expression language, often referred to as `math.expr`, for calculating values at query time. This language supports mathematical operations, string manipulation, and logical branching.

### Core Interfaces and Evaluation
The expression system is built around the `Expr` interface [processing/src/main/java/org/apache/druid/math/expr/Expr.java:61-62](). Expressions are parsed into an Abstract Syntax Tree (AST) where each node is an immutable `Expr` implementation.

- **`ExprEval`**: Encapsulates the result of an expression evaluation, handling type-specific logic for `LONG`, `DOUBLE`, `STRING`, `ARRAY`, and `COMPLEX` types [processing/src/main/java/org/apache/druid/math/expr/Expr.java:159]().
- **`ObjectBinding`**: Provides the context for evaluation, mapping identifiers (column names) to actual values [processing/src/main/java/org/apache/druid/math/expr/Expr.java:159]().
- **`Function`**: A base interface for all built-in expression functions (e.g., `concat`, `abs`, `case_simple`) [processing/src/main/java/org/apache/druid/math/expr/Function.java:75-76]().

### Vectorization
To optimize performance, many expressions support "vectorized" evaluation. Instead of processing rows one-by-one, the engine processes batches of values using `ExprVectorProcessor` [processing/src/main/java/org/apache/druid/math/expr/Expr.java:29](). The `canVectorize` method determines if an expression can be executed in this mode based on the input types and the specific function implementation [processing/src/main/java/org/apache/druid/math/expr/Function.java:148-151]().

**Data Flow: Expression Evaluation**
```mermaid
graph TD
    subgraph "QueryEngine"
    A["SQL/NativeQuery"] --> B["Parser.parse()"]
    B --> C["ExprAST"]
    end

    subgraph "Execution"
    C --> D{"canVectorize?"}
    D -- "Yes" --> E["ExprVectorProcessor"]
    D -- "No" --> F["Expr.eval(ObjectBinding)"]
    E --> G["BatchResult(Vector)"]
    F --> H["SingleResult(ExprEval)"]
    end
```
Sources: [processing/src/main/java/org/apache/druid/math/expr/Expr.java:57-182](), [processing/src/main/java/org/apache/druid/math/expr/Function.java:75-167]()

---

## 2. SQL Functions and Operators

Druid SQL functions are translated into native Druid expressions or aggregations during the planning phase.

### Scalar Functions
Scalar functions operate on individual values. Druid supports standard SQL numeric, string, and date/time functions [docs/querying/sql-scalar.md:39-40]().
- **Numeric**: `ABS`, `CEIL`, `EXP`, `POWER`, `SQRT`, `MOD`, etc. [docs/querying/sql-scalar.md:48-85]().
- **String**: `CONCAT`, `LENGTH`, `LOOKUP`, `REGEXP_EXTRACT`, `SUBSTR`, etc. [docs/querying/sql-scalar.md:92-105]().

### Aggregation Functions
Aggregations summarize data across multiple rows. Key functions include:
- **`ANY_VALUE`**: Returns any value from the specified expression [docs/querying/sql-functions.md:170-174]().
- **`APPROX_COUNT_DISTINCT`**: Uses algorithms like HyperLogLog to estimate unique counts [docs/querying/sql-functions.md:204-208]().
- **`EARLIEST`/`LATEST`**: Finds the value associated with the minimum or maximum timestamp [sql/src/main/java/org/apache/druid/sql/calcite/aggregation/builtin/EarliestLatestAnySqlAggregator.java:38]().

Sources: [docs/querying/sql-functions.md:31-38](), [docs/querying/sql-scalar.md:42-105]()

---

## 3. Multi-Value Strings and Arrays

Druid handles multi-value string (MVD) dimensions and standard SQL arrays.

- **Multi-Value Strings**: Reported as `VARCHAR` in SQL but can contain multiple values per row [docs/querying/sql-data-types.md:91-94](). Standard string functions applied to an MVD operate on each value individually [docs/querying/sql-data-types.md:113-115]().
- **Array Functions**: Functions like `ARRAY_TO_MV` or `MV_TO_ARRAY` allow conversion between these types [docs/querying/sql-functions.md:109]().
- **UNNEST**: The `UNNEST` operator is used to expand arrays or MVDs into multiple rows for joining or filtering [docs/querying/sql-data-types.md:82-84]().

Sources: [docs/querying/sql-data-types.md:80-106](), [docs/querying/sql-functions.md:89-114]()

---

## 4. Nested Data Expressions

Druid supports complex JSON data through the `COMPLEX<json>` type (internal name `NESTED_DATA`) [docs/querying/sql-data-types.md:41]().

### Path Extraction
Special functions allow navigating nested structures:
- **`JSON_VALUE`**: Extracts a scalar value from a JSON object using JSONPath or jq syntax [processing/src/main/java/org/apache/druid/segment/virtual/NestedFieldVirtualColumn.java:103-105]().
- **`JSON_QUERY`**: Extracts a complex object or array from a JSON structure [sql/src/main/java/org/apache/druid/sql/calcite/expression/builtin/NestedDataOperatorConversions.java:177-179]().
- **`json_paths`**: Returns all paths present in a nested column [sql/src/main/java/org/apache/druid/sql/calcite/expression/builtin/NestedDataOperatorConversions.java:100-103]().

### Optimized Virtual Columns
Nested data is often accessed via `NestedFieldVirtualColumn`. This class optimizes access by creating direct selectors into the nested fields stored within segments [processing/src/main/java/org/apache/druid/segment/virtual/NestedFieldVirtualColumn.java:99-102]().

**System Mapping: Nested Data Logic**
```mermaid
graph LR
    subgraph "SQLSpace"
    SQL_F["JSON_VALUE(col, '$.a.b')"]
    end

    subgraph "TranslationLayer"
    CONV["NestedDataOperatorConversions"]
    end

    subgraph "CodeEntitySpace"
    VC["NestedFieldVirtualColumn"]
    ND["NestedDataComplexColumn"]
    PATH["NestedPathFinder"]
    end

    SQL_F --> CONV
    CONV --> VC
    VC --> PATH
    VC --> ND
```
Sources: [sql/src/main/java/org/apache/druid/sql/calcite/expression/builtin/NestedDataOperatorConversions.java:177-182](), [processing/src/main/java/org/apache/druid/segment/virtual/NestedFieldVirtualColumn.java:117-136]()

---

## 5. Filter Types and Implementation

Filters restrict the rows processed during a query. Druid employs several filter implementations optimized for different data types and indices.

### Core Filter Classes
- **`EqualityFilter`**: Matches rows where a column equals a specific value [sql/src/test/java/org/apache/druid/sql/calcite/CalciteNestedDataQueryTest.java:51]().
- **`ExpressionFilter`**: Evaluates a `math.expr` for every row to determine a match [processing/src/main/java/org/apache/druid/segment/filter/ExpressionFilter.java:36]().
- **`ArrayContainsElementFilter`**: Specifically for checking if an array contains a value [sql/src/test/java/org/apache/druid/sql/calcite/CalciteNestedDataQueryTest.java:50]().
- **`NullFilter`**: Matches rows with null values [processing/src/test/java/org/apache/druid/query/scan/NestedDataScanQueryTest.java:42]().

### Filter Evaluation Flow
Filters utilize `BitmapColumnIndex` when available to prune rows without scanning. If an index is not available, the engine falls back to a `ValueMatcher` that scans the column data [processing/src/main/java/org/apache/druid/math/expr/Function.java:177-182]().

**Filter Implementation Mapping**
```mermaid
graph TD
    subgraph "FilterInterface"
    F["Filter(JavaInterface)"]
    end

    subgraph "ImplementationClasses"
    EF["ExpressionFilter"]
    EQF["EqualityFilter"]
    AF["ArrayContainsElementFilter"]
    end

    subgraph "EvaluationMechanics"
    BM["BitmapColumnIndex(Index-based)"]
    VM["ValueMatcher(Scan-based)"]
    end

    F --> EF
    F --> EQF
    F --> AF
    EF --> VM
    EQF --> BM
    EQF --> VM
```
Sources: [processing/src/test/java/org/apache/druid/segment/filter/BaseFilterTest.java:61-66](), [processing/src/main/java/org/apache/druid/math/expr/Expr.java:31-41]()

---

## 6. Virtual Columns

Virtual columns are "computed" columns that don't exist in physical storage but are calculated on-the-fly.
- **`ExpressionVirtualColumn`**: Wraps a `math.expr` to present it as a column [processing/src/main/java/org/apache/druid/segment/virtual/ExpressionVirtualColumn.java:42]().
- **`NestedFieldVirtualColumn`**: Specialized for extracting sub-fields from JSON [processing/src/main/java/org/apache/druid/segment/virtual/NestedFieldVirtualColumn.java:117]().

Virtual columns are managed by the `VirtualColumns` class, which handles dependency tracking and ensures no circular references exist between expressions [processing/src/main/java/org/apache/druid/segment/VirtualColumns.java:66-164]().

### Selector Generation
The `ExpressionSelectors` utility class is responsible for creating `ColumnValueSelector` instances for expressions. It can generate optimized selectors for single-input scalar expressions, including LRU caching for string and long inputs [processing/src/main/java/org/apache/druid/segment/virtual/ExpressionSelectors.java:142-163]().

Sources: [processing/src/main/java/org/apache/druid/segment/VirtualColumns.java:82-129](), [processing/src/main/java/org/apache/druid/segment/virtual/NestedFieldVirtualColumn.java:117-136](), [processing/src/main/java/org/apache/druid/segment/virtual/ExpressionSelectors.java:69-173]()

---

# Page: Web Console

# Web Console

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/src/test/java/org/apache/druid/benchmark/DruidSchemaInternRowSignatureBenchmark.java](benchmarks/src/test/java/org/apache/druid/benchmark/DruidSchemaInternRowSignatureBenchmark.java)
- [distribution/bin/check-licenses.py](distribution/bin/check-licenses.py)
- [docs/querying/sql-metadata-tables.md](docs/querying/sql-metadata-tables.md)
- [embedded-tests/src/test/java/org/apache/druid/testing/embedded/schema/SystemServerPropertiesTableTest.java](embedded-tests/src/test/java/org/apache/druid/testing/embedded/schema/SystemServerPropertiesTableTest.java)
- [extensions-contrib/druid-ranger-security/pom.xml](extensions-contrib/druid-ranger-security/pom.xml)
- [extensions-core/druid-pac4j/pom.xml](extensions-core/druid-pac4j/pom.xml)
- [extensions-core/kubernetes-extensions/pom.xml](extensions-core/kubernetes-extensions/pom.xml)
- [extensions-core/orc-extensions/pom.xml](extensions-core/orc-extensions/pom.xml)
- [extensions-core/parquet-extensions/pom.xml](extensions-core/parquet-extensions/pom.xml)
- [licenses.yaml](licenses.yaml)
- [owasp-dependency-check-suppressions.xml](owasp-dependency-check-suppressions.xml)
- [server/src/main/java/org/apache/druid/server/BuildInfo.java](server/src/main/java/org/apache/druid/server/BuildInfo.java)
- [server/src/main/java/org/apache/druid/server/DruidNode.java](server/src/main/java/org/apache/druid/server/DruidNode.java)
- [server/src/main/java/org/apache/druid/server/emitter/EmitterModule.java](server/src/main/java/org/apache/druid/server/emitter/EmitterModule.java)
- [server/src/test/java/org/apache/druid/server/BuildInfoTest.java](server/src/test/java/org/apache/druid/server/BuildInfoTest.java)
- [server/src/test/java/org/apache/druid/server/emitter/EmitterModuleTest.java](server/src/test/java/org/apache/druid/server/emitter/EmitterModuleTest.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/schema/DruidSchema.java](sql/src/main/java/org/apache/druid/sql/calcite/schema/DruidSchema.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/schema/DruidSchemaManager.java](sql/src/main/java/org/apache/druid/sql/calcite/schema/DruidSchemaManager.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/schema/NoopDruidSchemaManager.java](sql/src/main/java/org/apache/druid/sql/calcite/schema/NoopDruidSchemaManager.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/schema/SystemSchema.java](sql/src/main/java/org/apache/druid/sql/calcite/schema/SystemSchema.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/schema/SystemServerPropertiesTable.java](sql/src/main/java/org/apache/druid/sql/calcite/schema/SystemServerPropertiesTable.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/schema/DruidCalciteSchemaModuleTest.java](sql/src/test/java/org/apache/druid/sql/calcite/schema/DruidCalciteSchemaModuleTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/schema/DruidSchemaNoDataInitTest.java](sql/src/test/java/org/apache/druid/sql/calcite/schema/DruidSchemaNoDataInitTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/schema/SystemSchemaTest.java](sql/src/test/java/org/apache/druid/sql/calcite/schema/SystemSchemaTest.java)
- [web-console/package-lock.json](web-console/package-lock.json)
- [web-console/package.json](web-console/package.json)
- [web-console/pom.xml](web-console/pom.xml)
- [web-console/src/components/array-input/array-input.tsx](web-console/src/components/array-input/array-input.tsx)
- [web-console/src/components/auto-form/__snapshots__/auto-form.spec.tsx.snap](web-console/src/components/auto-form/__snapshots__/auto-form.spec.tsx.snap)
- [web-console/src/components/auto-form/auto-form.spec.tsx](web-console/src/components/auto-form/auto-form.spec.tsx)
- [web-console/src/components/auto-form/auto-form.tsx](web-console/src/components/auto-form/auto-form.tsx)
- [web-console/src/components/fancy-numeric-input/fancy-numeric-input.tsx](web-console/src/components/fancy-numeric-input/fancy-numeric-input.tsx)
- [web-console/src/components/header-bar/__snapshots__/header-bar.spec.tsx.snap](web-console/src/components/header-bar/__snapshots__/header-bar.spec.tsx.snap)
- [web-console/src/components/header-bar/header-bar.tsx](web-console/src/components/header-bar/header-bar.tsx)
- [web-console/src/components/table-filterable-cell/table-filterable-cell.tsx](web-console/src/components/table-filterable-cell/table-filterable-cell.tsx)
- [web-console/src/console-application.tsx](web-console/src/console-application.tsx)
- [web-console/src/dialogs/about-dialog/__snapshots__/about-dialog.spec.tsx.snap](web-console/src/dialogs/about-dialog/__snapshots__/about-dialog.spec.tsx.snap)
- [web-console/src/dialogs/about-dialog/about-dialog.tsx](web-console/src/dialogs/about-dialog/about-dialog.tsx)
- [web-console/src/dialogs/doctor-dialog/doctor-checks.tsx](web-console/src/dialogs/doctor-dialog/doctor-checks.tsx)
- [web-console/src/dialogs/kill-datasource-dialog/kill-datasource-dialog.tsx](web-console/src/dialogs/kill-datasource-dialog/kill-datasource-dialog.tsx)
- [web-console/src/dialogs/numeric-input-dialog/numeric-input-dialog.tsx](web-console/src/dialogs/numeric-input-dialog/numeric-input-dialog.tsx)
- [web-console/src/druid-models/dimension-spec/dimension-spec.ts](web-console/src/druid-models/dimension-spec/dimension-spec.ts)
- [web-console/src/druid-models/external-config/external-config.ts](web-console/src/druid-models/external-config/external-config.ts)
- [web-console/src/druid-models/flatten-spec/flatten-spec.spec.ts](web-console/src/druid-models/flatten-spec/flatten-spec.spec.ts)
- [web-console/src/druid-models/flatten-spec/flatten-spec.tsx](web-console/src/druid-models/flatten-spec/flatten-spec.tsx)
- [web-console/src/druid-models/ingestion-spec/ingestion-spec.spec.ts](web-console/src/druid-models/ingestion-spec/ingestion-spec.spec.ts)
- [web-console/src/druid-models/ingestion-spec/ingestion-spec.tsx](web-console/src/druid-models/ingestion-spec/ingestion-spec.tsx)
- [web-console/src/druid-models/input-source/input-source.tsx](web-console/src/druid-models/input-source/input-source.tsx)
- [web-console/src/druid-models/query-context/query-context.tsx](web-console/src/druid-models/query-context/query-context.tsx)
- [web-console/src/druid-models/time/time.ts](web-console/src/druid-models/time/time.ts)
- [web-console/src/druid-models/timestamp-spec/timestamp-spec.tsx](web-console/src/druid-models/timestamp-spec/timestamp-spec.tsx)
- [web-console/src/druid-models/workbench-query/workbench-query.spec.ts](web-console/src/druid-models/workbench-query/workbench-query.spec.ts)
- [web-console/src/druid-models/workbench-query/workbench-query.ts](web-console/src/druid-models/workbench-query/workbench-query.ts)
- [web-console/src/helpers/__snapshots__/spec-conversion.spec.ts.snap](web-console/src/helpers/__snapshots__/spec-conversion.spec.ts.snap)
- [web-console/src/helpers/spec-conversion.spec.ts](web-console/src/helpers/spec-conversion.spec.ts)
- [web-console/src/helpers/spec-conversion.ts](web-console/src/helpers/spec-conversion.ts)
- [web-console/src/react-table/react-table-extra.scss](web-console/src/react-table/react-table-extra.scss)
- [web-console/src/react-table/react-table-inputs.tsx](web-console/src/react-table/react-table-inputs.tsx)
- [web-console/src/react-table/react-table-pagination/react-table-pagination.tsx](web-console/src/react-table/react-table-pagination/react-table-pagination.tsx)
- [web-console/src/utils/general.spec.ts](web-console/src/utils/general.spec.ts)
- [web-console/src/utils/general.tsx](web-console/src/utils/general.tsx)
- [web-console/src/utils/local-storage-keys.tsx](web-console/src/utils/local-storage-keys.tsx)
- [web-console/src/utils/sampler.ts](web-console/src/utils/sampler.ts)
- [web-console/src/utils/types.ts](web-console/src/utils/types.ts)
- [web-console/src/utils/utils.spec.ts](web-console/src/utils/utils.spec.ts)
- [web-console/src/views/datasources-view/datasources-view.tsx](web-console/src/views/datasources-view/datasources-view.tsx)
- [web-console/src/views/load-data-view/__snapshots__/load-data-view.spec.tsx.snap](web-console/src/views/load-data-view/__snapshots__/load-data-view.spec.tsx.snap)
- [web-console/src/views/load-data-view/load-data-view.scss](web-console/src/views/load-data-view/load-data-view.scss)
- [web-console/src/views/load-data-view/load-data-view.tsx](web-console/src/views/load-data-view/load-data-view.tsx)
- [web-console/src/views/lookups-view/__snapshots__/lookups-view.spec.tsx.snap](web-console/src/views/lookups-view/__snapshots__/lookups-view.spec.tsx.snap)
- [web-console/src/views/lookups-view/lookups-view.tsx](web-console/src/views/lookups-view/lookups-view.tsx)
- [web-console/src/views/segments-view/__snapshots__/segments-view.spec.tsx.snap](web-console/src/views/segments-view/__snapshots__/segments-view.spec.tsx.snap)
- [web-console/src/views/segments-view/segments-view.tsx](web-console/src/views/segments-view/segments-view.tsx)
- [web-console/src/views/services-view/__snapshots__/services-view.spec.tsx.snap](web-console/src/views/services-view/__snapshots__/services-view.spec.tsx.snap)
- [web-console/src/views/services-view/services-view.scss](web-console/src/views/services-view/services-view.scss)
- [web-console/src/views/services-view/services-view.tsx](web-console/src/views/services-view/services-view.tsx)
- [web-console/src/views/sql-data-loader-view/schema-step/schema-step.tsx](web-console/src/views/sql-data-loader-view/schema-step/schema-step.tsx)
- [web-console/src/views/sql-data-loader-view/sql-data-loader-view.tsx](web-console/src/views/sql-data-loader-view/sql-data-loader-view.tsx)
- [web-console/src/views/supervisors-view/__snapshots__/supervisors-view.spec.tsx.snap](web-console/src/views/supervisors-view/__snapshots__/supervisors-view.spec.tsx.snap)
- [web-console/src/views/supervisors-view/supervisors-view.tsx](web-console/src/views/supervisors-view/supervisors-view.tsx)
- [web-console/src/views/tasks-view/__snapshots__/tasks-view.spec.tsx.snap](web-console/src/views/tasks-view/__snapshots__/tasks-view.spec.tsx.snap)
- [web-console/src/views/tasks-view/tasks-view.tsx](web-console/src/views/tasks-view/tasks-view.tsx)
- [web-console/src/views/workbench-view/connect-external-data-dialog/connect-external-data-dialog.tsx](web-console/src/views/workbench-view/connect-external-data-dialog/connect-external-data-dialog.tsx)
- [web-console/src/views/workbench-view/input-format-step/input-format-step.tsx](web-console/src/views/workbench-view/input-format-step/input-format-step.tsx)
- [web-console/src/views/workbench-view/input-source-step/input-source-info.tsx](web-console/src/views/workbench-view/input-source-step/input-source-info.tsx)
- [web-console/src/views/workbench-view/max-tasks-button/__snapshots__/max-tasks-button.spec.tsx.snap](web-console/src/views/workbench-view/max-tasks-button/__snapshots__/max-tasks-button.spec.tsx.snap)
- [web-console/src/views/workbench-view/max-tasks-button/max-tasks-button.tsx](web-console/src/views/workbench-view/max-tasks-button/max-tasks-button.tsx)
- [web-console/src/views/workbench-view/query-tab/query-tab.tsx](web-console/src/views/workbench-view/query-tab/query-tab.tsx)
- [web-console/src/views/workbench-view/run-panel/__snapshots__/run-panel.spec.tsx.snap](web-console/src/views/workbench-view/run-panel/__snapshots__/run-panel.spec.tsx.snap)
- [web-console/src/views/workbench-view/run-panel/run-panel.spec.tsx](web-console/src/views/workbench-view/run-panel/run-panel.spec.tsx)
- [web-console/src/views/workbench-view/run-panel/run-panel.tsx](web-console/src/views/workbench-view/run-panel/run-panel.tsx)
- [web-console/src/views/workbench-view/workbench-view.tsx](web-console/src/views/workbench-view/workbench-view.tsx)
- [web-console/unified-console.html](web-console/unified-console.html)

</details>



The Web Console is Apache Druid's primary user interface, providing a React-based browser GUI for data ingestion, SQL querying, and cluster management. It communicates with Druid services (Coordinator, Overlord, Broker) via REST APIs to expose operational state and provide interactive tools for data exploration.

## Architecture Overview

The Web Console is a single-page application (SPA) built using **React**, **BlueprintJS** for UI components, and **TypeScript** [web-console/package.json:54-97](). It is typically served by the Druid Router or Coordinator/Overlord services [web-console/src/console-application.tsx:100-111]().

### UI to Code Mapping
The following diagram bridges the high-level UI views to their primary implementation components and underlying Druid models.

```mermaid
graph TB
    subgraph "Browser (React SPA)"
        App["ConsoleApplication"]
        
        subgraph "Functional Views"
            LDV["LoadDataView"]
            WBV["WorkbenchView"]
            SV["ServicesView"]
            SegV["SegmentsView"]
        end
    end

    subgraph "Core Models & Components"
        ISpec["IngestionSpec"]
        AF["AutoForm"]
        QM["QueryManager"]
        SS["SystemSchema (SQL)"]
    end

    App --> LDV
    App --> WBV
    App --> SV
    
    LDV --> AF
    LDV --> ISpec
    
    SV --> QM
    SegV --> QM
    
    QM -- "REST /druid/v2/sql" --> SS
```
Sources: [web-console/src/console-application.tsx:38-50](), [web-console/src/views/load-data-view/load-data-view.tsx:48-75](), [web-console/src/druid-models/ingestion-spec/ingestion-spec.tsx:78-94]()

## Core UI Components

### AutoForm
The `AutoForm` component is a central architectural piece that dynamically generates complex configuration UIs from a `Field` definition array [web-console/src/druid-models/ingestion-spec/ingestion-spec.tsx:24-25](). It handles various input types including strings, numbers, booleans, and nested JSON objects, ensuring that the resulting configuration matches Druid's expected JSON structure.

### Sampler System
The `sampler.ts` utility facilitates live data previews. It sends partial ingestion specs to the Druid `Sampler` API to fetch and parse small data batches, allowing the UI to show the user how their configuration (like `flattenSpec` or `transformSpec`) affects the raw data in real-time [web-console/src/views/load-data-view/load-data-view.tsx:178-189]().

## Functional Views

### Data Loading Wizard
The `LoadDataView` manages the multi-step ingestion process [web-console/src/views/load-data-view/load-data-view.tsx:192-220](). It guides users through selecting an `InputSource` (e.g., S3, Kafka), defining an `InputFormat` (e.g., JSON, CSV), and configuring a `DataSchema` (dimensions, metrics, and timestamps) [web-console/src/druid-models/ingestion-spec/ingestion-spec.tsx:90-94]().

For details, see [Data Loading Wizard](#5.1).

| Ingestion Category | IngestionComboType | Implementation File |
| :--- | :--- | :--- |
| **Streaming** | `kafka`, `kinesis` | [web-console/src/druid-models/ingestion-spec/ingestion-spec.tsx:142-145]() |
| **Batch (Classic)** | `index_parallel:local`, `index_parallel:s3` | [web-console/src/druid-models/ingestion-spec/ingestion-spec.tsx:147-158]() |
| **Reindex** | `index_parallel:druid` | [web-console/src/druid-models/ingestion-spec/ingestion-spec.tsx:153-153]() |

### Operational Views
The console provides specialized views for monitoring cluster health by querying the Druid **System Schema** [sql/src/main/java/org/apache/druid/sql/calcite/schema/SystemSchema.java:104-111](). Components like `ServicesView` and `SegmentsView` use a `QueryManager` to execute SQL against tables like `sys.servers` and `sys.segments` [web-console/src/views/services-view/services-view.tsx:69-71](), [web-console/src/views/segments-view/segments-view.tsx:74-76]().

For details, see [Operational Views](#5.2).

### Query Workbench and Explore
The **Workbench** is the primary environment for SQL authoring. It supports:
* **SQL Querying**: Direct execution of queries against the Broker.
* **MSQ (Multi-Stage Query)**: Visualizing ingestion tasks that use the MSQ engine, including stage-by-stage progress.
* **Explore View**: A drag-and-drop interface for interactive data visualization without writing SQL.

For details, see [Query Workbench and Explore View](#5.3).

## Development and Project Structure

The Web Console is a sub-project within the Druid repository located at `/web-console`. It uses `npm` for dependency management and `webpack` for bundling [web-console/package.json:12-38]().

### Key Directories
* **`src/druid-models`**: TypeScript interfaces and logic for Druid-specific objects like `IngestionSpec` [web-console/src/druid-models/ingestion-spec/ingestion-spec.tsx:78-88]().
* **`src/views`**: Main page-level components such as `LoadDataView`, `WorkbenchView`, and `ServicesView` [web-console/src/console-application.tsx:38-50]().
* **`src/utils`**: Helper functions for API communication (via `Api` singleton) and data manipulation [web-console/src/utils/general.tsx:1-100]().

### Capabilities Detection
On startup, the console performs capability detection to determine which features (SQL, MSQ, specific extensions) are available in the cluster [web-console/src/console-application.tsx:127-143](). This prevents the UI from showing options that the backend does not support.

Sources: [web-console/package.json:1-166](), [web-console/src/console-application.tsx:127-143](), [web-console/src/views/services-view/services-view.tsx:82-124](), [sql/src/main/java/org/apache/druid/sql/calcite/schema/SystemSchema.java:104-111]()

---

# Page: Data Loading Wizard

# Data Loading Wizard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [distribution/bin/check-licenses.py](distribution/bin/check-licenses.py)
- [docs/ingestion/data-formats.md](docs/ingestion/data-formats.md)
- [docs/ingestion/ingestion-spec.md](docs/ingestion/ingestion-spec.md)
- [docs/ingestion/schema-design.md](docs/ingestion/schema-design.md)
- [docs/querying/aggregations.md](docs/querying/aggregations.md)
- [docs/querying/dimensionspecs.md](docs/querying/dimensionspecs.md)
- [docs/querying/filters.md](docs/querying/filters.md)
- [docs/querying/nested-columns.md](docs/querying/nested-columns.md)
- [embedded-tests/src/test/java/org/apache/druid/testing/embedded/compact/CompactionTaskTest.java](embedded-tests/src/test/java/org/apache/druid/testing/embedded/compact/CompactionTaskTest.java)
- [extensions-contrib/druid-ranger-security/pom.xml](extensions-contrib/druid-ranger-security/pom.xml)
- [extensions-core/avro-extensions/src/main/java/org/apache/druid/data/input/avro/SchemaRegistryBasedAvroBytesDecoder.java](extensions-core/avro-extensions/src/main/java/org/apache/druid/data/input/avro/SchemaRegistryBasedAvroBytesDecoder.java)
- [extensions-core/avro-extensions/src/test/java/org/apache/druid/data/input/avro/SchemaRegistryBasedAvroBytesDecoderTest.java](extensions-core/avro-extensions/src/test/java/org/apache/druid/data/input/avro/SchemaRegistryBasedAvroBytesDecoderTest.java)
- [extensions-core/druid-pac4j/pom.xml](extensions-core/druid-pac4j/pom.xml)
- [extensions-core/kubernetes-extensions/pom.xml](extensions-core/kubernetes-extensions/pom.xml)
- [extensions-core/orc-extensions/pom.xml](extensions-core/orc-extensions/pom.xml)
- [extensions-core/parquet-extensions/pom.xml](extensions-core/parquet-extensions/pom.xml)
- [licenses.yaml](licenses.yaml)
- [owasp-dependency-check-suppressions.xml](owasp-dependency-check-suppressions.xml)
- [processing/src/main/java/org/apache/druid/query/aggregation/ExpressionLambdaAggregator.java](processing/src/main/java/org/apache/druid/query/aggregation/ExpressionLambdaAggregator.java)
- [processing/src/main/java/org/apache/druid/query/aggregation/ExpressionLambdaAggregatorFactory.java](processing/src/main/java/org/apache/druid/query/aggregation/ExpressionLambdaAggregatorFactory.java)
- [processing/src/main/java/org/apache/druid/query/aggregation/ExpressionLambdaBufferAggregator.java](processing/src/main/java/org/apache/druid/query/aggregation/ExpressionLambdaBufferAggregator.java)
- [processing/src/test/java/org/apache/druid/query/aggregation/ExpressionLambdaAggregationTest.java](processing/src/test/java/org/apache/druid/query/aggregation/ExpressionLambdaAggregationTest.java)
- [processing/src/test/java/org/apache/druid/query/aggregation/ExpressionLambdaAggregatorFactoryTest.java](processing/src/test/java/org/apache/druid/query/aggregation/ExpressionLambdaAggregatorFactoryTest.java)
- [web-console/package-lock.json](web-console/package-lock.json)
- [web-console/package.json](web-console/package.json)
- [web-console/pom.xml](web-console/pom.xml)
- [web-console/src/components/array-input/array-input.tsx](web-console/src/components/array-input/array-input.tsx)
- [web-console/src/components/auto-form/__snapshots__/auto-form.spec.tsx.snap](web-console/src/components/auto-form/__snapshots__/auto-form.spec.tsx.snap)
- [web-console/src/components/auto-form/auto-form.spec.tsx](web-console/src/components/auto-form/auto-form.spec.tsx)
- [web-console/src/components/auto-form/auto-form.tsx](web-console/src/components/auto-form/auto-form.tsx)
- [web-console/src/console-application.tsx](web-console/src/console-application.tsx)
- [web-console/src/dialogs/doctor-dialog/doctor-checks.tsx](web-console/src/dialogs/doctor-dialog/doctor-checks.tsx)
- [web-console/src/druid-models/external-config/external-config.ts](web-console/src/druid-models/external-config/external-config.ts)
- [web-console/src/druid-models/flatten-spec/flatten-spec.spec.ts](web-console/src/druid-models/flatten-spec/flatten-spec.spec.ts)
- [web-console/src/druid-models/flatten-spec/flatten-spec.tsx](web-console/src/druid-models/flatten-spec/flatten-spec.tsx)
- [web-console/src/druid-models/ingestion-spec/ingestion-spec.spec.ts](web-console/src/druid-models/ingestion-spec/ingestion-spec.spec.ts)
- [web-console/src/druid-models/ingestion-spec/ingestion-spec.tsx](web-console/src/druid-models/ingestion-spec/ingestion-spec.tsx)
- [web-console/src/druid-models/input-source/input-source.tsx](web-console/src/druid-models/input-source/input-source.tsx)
- [web-console/src/utils/general.spec.ts](web-console/src/utils/general.spec.ts)
- [web-console/src/utils/general.tsx](web-console/src/utils/general.tsx)
- [web-console/src/utils/sampler.ts](web-console/src/utils/sampler.ts)
- [web-console/src/utils/types.ts](web-console/src/utils/types.ts)
- [web-console/src/utils/utils.spec.ts](web-console/src/utils/utils.spec.ts)
- [web-console/src/views/load-data-view/__snapshots__/load-data-view.spec.tsx.snap](web-console/src/views/load-data-view/__snapshots__/load-data-view.spec.tsx.snap)
- [web-console/src/views/load-data-view/load-data-view.scss](web-console/src/views/load-data-view/load-data-view.scss)
- [web-console/src/views/load-data-view/load-data-view.tsx](web-console/src/views/load-data-view/load-data-view.tsx)
- [web-console/src/views/sql-data-loader-view/sql-data-loader-view.tsx](web-console/src/views/sql-data-loader-view/sql-data-loader-view.tsx)
- [web-console/src/views/workbench-view/connect-external-data-dialog/connect-external-data-dialog.tsx](web-console/src/views/workbench-view/connect-external-data-dialog/connect-external-data-dialog.tsx)
- [web-console/src/views/workbench-view/input-format-step/input-format-step.tsx](web-console/src/views/workbench-view/input-format-step/input-format-step.tsx)
- [web-console/src/views/workbench-view/input-source-step/input-source-info.tsx](web-console/src/views/workbench-view/input-source-step/input-source-info.tsx)
- [web-console/unified-console.html](web-console/unified-console.html)

</details>



## Purpose and Scope

The Data Loading Wizard is an interactive, multi-step user interface in the Druid web console that guides users through the process of creating ingestion specifications for batch and streaming data ingestion. It provides a visual workflow that samples data at each configuration stage, allowing users to see the effects of their choices before submitting the ingestion task.

**Sources:** [web-console/src/views/load-data-view/load-data-view.tsx:1-100]()

## Wizard Step Flow

The Data Loading Wizard consists of 12 distinct steps organized into 4 logical sections that progressively build an ingestion specification:

```mermaid
graph LR
    "welcome"[Welcome Step] --> "connect"[Connect Step]
    "connect" --> "parser"[Parser Step]
    "parser" --> "timestamp"[Timestamp Step]
    "timestamp" --> "transform"[Transform Step]
    "transform" --> "filter"[Filter Step]
    "filter" --> "schema"[Schema Step]
    "schema" --> "partition"[Partition Step]
    "partition" --> "tuning"[Tuning Step]
    "tuning" --> "publish"[Publish Step]
    "publish" --> "spec"[Spec Step]
    "spec" --> "loading"[Loading Step]
```

**Sources:** [web-console/src/views/load-data-view/load-data-view.tsx:334-386]()

## Step Navigation and Organization

Steps are organized into four sections, each represented in the navigation bar:

| Section | Steps | Purpose |
|---------|-------|---------|
| Connect and parse raw data | `welcome`, `connect`, `parser` | Select data source and configure input format |
| Transform data and configure schema | `timestamp`, `transform`, `filter`, `schema` | Define time handling, transformations, and data model |
| Tune parameters | `partition`, `tuning`, `publish` | Configure partitioning, performance, and publication settings |
| Verify and submit | `spec` | Review final JSON spec and submit |

The `LoadDataView` component maintains which steps are enabled based on the current state of the ingestion spec using the `isStepEnabled()` method.

**Sources:** [web-console/src/views/load-data-view/load-data-view.tsx:363-371](), [web-console/src/views/load-data-view/load-data-view.tsx:559-592]()

## Component Architecture

```mermaid
graph TB
    "LoadDataView"["LoadDataView Component"]
    
    subgraph "Step Rendering Functions"
        "renderWelcomeStep"["renderWelcomeStep()"]
        "renderConnectStep"["renderConnectStep()"]
        "renderParserStep"["renderParserStep()"]
        "renderTimestampStep"["renderTimestampStep()"]
        "renderTransformStep"["renderTransformStep()"]
        "renderFilterStep"["renderFilterStep()"]
        "renderSchemaStep"["renderSchemaStep()"]
        "renderPartitionStep"["renderPartitionStep()"]
        "renderTuningStep"["renderTuningStep()"]
        "renderPublishStep"["renderPublishStep()"]
        "renderSpecStep"["renderSpecStep()"]
    end
    
    subgraph "UI Components"
        "AutoForm"["AutoForm Component"]
        "ParseDataTable"["ParseDataTable Component"]
        "ParseTimeTable"["ParseTimeTable Component"]
        "FilterTable"["FilterTable Component"]
        "SchemaTable"["SchemaTable Component"]
        "FormEditor"["FormEditor Component"]
    end
    
    subgraph "State Management"
        "LoadDataViewState"["LoadDataViewState Interface"]
        "LocalStorage"["LocalStorage Persistence"]
        "CacheRows"["CacheRows Interface"]
    end
    
    subgraph "Sampling Logic"
        "SamplerAPI"["/druid/indexer/v1/sampler"]
        "SampleFunctions"["sampleForConnect()<br/>sampleForParser()<br/>sampleForTimestamp()<br/>sampleForTransform()<br/>sampleForFilter()<br/>sampleForSchema()"]
    end
    
    "LoadDataView" --> "renderWelcomeStep"
    "LoadDataView" --> "renderConnectStep"
    "LoadDataView" --> "renderParserStep"
    "LoadDataView" --> "renderTimestampStep"
    "LoadDataView" --> "renderTransformStep"
    "LoadDataView" --> "renderFilterStep"
    "LoadDataView" --> "renderSchemaStep"
    "LoadDataView" --> "renderPartitionStep"
    "LoadDataView" --> "renderTuningStep"
    "LoadDataView" --> "renderPublishStep"
    "LoadDataView" --> "renderSpecStep"
    
    "renderConnectStep" --> "AutoForm"
    "renderParserStep" --> "AutoForm"
    "renderParserStep" --> "ParseDataTable"
    "renderTimestampStep" --> "ParseTimeTable"
    "renderTransformStep" --> "AutoForm"
    "renderFilterStep" --> "FilterTable"
    "renderSchemaStep" --> "SchemaTable"
    "renderSpecStep" --> "FormEditor"
    
    "LoadDataView" --> "LoadDataViewState"
    "LoadDataViewState" --> "LocalStorage"
    "LoadDataViewState" --> "CacheRows"
    
    "LoadDataView" --> "SampleFunctions"
    "SampleFunctions" --> "SamplerAPI"
    "SamplerAPI" --> "CacheRows"
```

**Sources:** [web-console/src/views/load-data-view/load-data-view.tsx:468-519](), [web-console/src/views/load-data-view/load-data-view.tsx:737-783](), [web-console/src/utils/sampler.ts:13-45]()

## Step Implementations

### Welcome Step

The welcome step displays ingestion source tiles for users to select their data source type. It renders `IngestionCard` components for each supported source type.

```mermaid
graph TB
    "WelcomeStep"["Welcome Step"]
    
    subgraph "Batch Sources"
        "S3"["Amazon S3"]
        "Azure"["Azure Storage"]
        "Google"["Google Cloud"]
        "Delta"["Delta Lake"]
        "HDFS"["HDFS"]
        "HTTP"["HTTP"]
        "Local"["Local Disk"]
        "Inline"["Inline Data"]
        "DruidSource"["Druid Reindex"]
    end
    
    subgraph "Streaming Sources"
        "Kafka"["Apache Kafka"]
        "Kinesis"["Amazon Kinesis"]
        "EventHubs"["Azure Event Hubs"]
    end
    
    subgraph "Other"
        "Example"["Example Data"]
        "Other"["Other/Custom"]
    end
    
    "WelcomeStep" --> "S3"
    "WelcomeStep" --> "Azure"
    "WelcomeStep" --> "Google"
    "WelcomeStep" --> "Delta"
    "WelcomeStep" --> "HDFS"
    "WelcomeStep" --> "HTTP"
    "WelcomeStep" --> "Local"
    "WelcomeStep" --> "Inline"
    "WelcomeStep" --> "DruidSource"
    "WelcomeStep" --> "Kafka"
    "WelcomeStep" --> "Kinesis"
    "WelcomeStep" --> "EventHubs"
    "WelcomeStep" --> "Example"
    "WelcomeStep" --> "Other"
    
    "S3" --> "ModuleCheck"["getRequiredModule() Check"]
    "Kafka" --> "ModuleCheck"
```

The `renderIngestionCard()` method checks if required Druid extensions are loaded by calling `getProxyOverlordModules()` and comparing against `getRequiredModule()`.

**Sources:** [web-console/src/views/load-data-view/load-data-view.tsx:894-940](), [web-console/src/views/load-data-view/load-data-view.tsx:856-892](), [web-console/src/druid-models/ingestion-spec/ingestion-spec.tsx:242-271]()

### Connect Step

The connect step configures the `IoConfig` portion of the ingestion spec, defining how Druid should connect to the data source. It uses `AutoForm` with `getIoConfigFormFields()` to dynamically render appropriate configuration fields based on the selected source type.

**Sources:** [web-console/src/views/load-data-view/load-data-view.tsx:1230-1310](), [web-console/src/druid-models/ingestion-spec/ingestion-spec.tsx:615-1077]()

### Parser Step

The parser step configures the `InputFormat` to define how raw data should be parsed. It samples data using `sampleForParser()` and displays results in `ParseDataTable`. Users can configure format-specific options like CSV delimiters, JSON flattening, or Parquet settings.

**Sources:** [web-console/src/views/load-data-view/load-data-view.tsx:1312-1453](), [web-console/src/utils/sampler.ts:351-384]()

### Timestamp Step

The timestamp step configures the `TimestampSpec`, defining the primary time column. The wizard attempts to auto-detect timestamp formats using `chooseByBestTimestamp()` and `possibleDruidFormatForValues()`. Users can select from detected formats or manually specify column and format.

```mermaid
graph TB
    "TimestampStep"["Timestamp Step"]
    "Sample"["sampleForTimestamp()"]
    "Detect"["possibleDruidFormatForValues()"]
    
    subgraph "Timestamp Options"
        "Column"["column-based"]
        "Expression"["expression-based"]
        "None"["constant-based"]
    end
    
    "TimestampStep" --> "Sample"
    "Sample" --> "Detect"
    "Detect" --> "Column"
    "Detect" --> "Expression"
    "Detect" --> "None"
    
    "Column" --> "ParseTimeTable"["ParseTimeTable Preview"]
```

The implementation uses a two-phase sampling approach: first sampling columns with `CONSTANT_TIMESTAMP_SPEC`, then sampling with the actual `timestampSpec` to show the parsed time values.

**Sources:** [web-console/src/views/load-data-view/load-data-view.tsx:1455-1555](), [web-console/src/utils/sampler.ts:386-466](), [web-console/src/views/load-data-view/load-data-view.tsx:299-317]()

### Transform Step

The transform step allows users to define `Transform` expressions to create derived columns or modify existing ones. It uses `TransformTable` for editing transforms and re-samples data with `sampleForTransform()` to show the results of transformations.

**Sources:** [web-console/src/views/load-data-view/load-data-view.tsx:1557-1688](), [web-console/src/utils/sampler.ts:468-538]()

### Filter Step

The filter step configures row-level filters in the `TransformSpec`. Users can build filters using `FilterTable` and see filtered results via `sampleForFilter()`. The wizard supports all Druid filter types defined in `KNOWN_FILTER_TYPES`.

**Sources:** [web-console/src/views/load-data-view/load-data-view.tsx:1690-1800](), [web-console/src/utils/sampler.ts:540-607]()

### Schema Step

The schema step is where users configure the `DimensionsSpec` and `MetricsSpec`. The wizard supports three schema modes defined in `SchemaMode`:

| Mode | Description |
|------|-------------|
| `fixed` | Explicitly defined dimensions and metrics |
| `string-only-discovery` | Auto-discover all columns as strings |
| `type-aware-discovery` | Auto-discover with type detection |

The step uses `SchemaTable` to display and edit dimension/metric configurations. It samples with `sampleForSchema()` to show the final data representation with rollup if enabled via `getRollup()`.

**Sources:** [web-console/src/views/load-data-view/load-data-view.tsx:1802-2102](), [web-console/src/druid-models/ingestion-spec/ingestion-spec.tsx:300-363](), [web-console/src/utils/sampler.ts:609-643]()

### Partition Step

The partition step configures how data is partitioned within time chunks via the `PartitionsSpec` in `TuningConfig`. It uses `getPrimaryPartitionRelatedFormFields()` and `getSecondaryPartitionRelatedFormFields()` to show appropriate options.

**Sources:** [web-console/src/views/load-data-view/load-data-view.tsx:2104-2200](), [web-console/src/druid-models/ingestion-spec/ingestion-spec.tsx:1822-1987]()

### Tuning Step

The tuning step configures performance-related settings in `TuningConfig` using `getTuningFormFields()`. Settings include max rows per segment, indexing parallelism, and various performance thresholds.

**Sources:** [web-console/src/views/load-data-view/load-data-view.tsx:2202-2260](), [web-console/src/druid-models/ingestion-spec/ingestion-spec.tsx:1989-2148]()

### Publish Step

The publish step configures final publication settings including the datasource name, segment granularity, and append/overwrite behavior. It uses `getIoConfigTuningFormFields()` for configuration.

**Sources:** [web-console/src/views/load-data-view/load-data-view.tsx:2262-2344](), [web-console/src/druid-models/ingestion-spec/ingestion-spec.tsx:1078-1150]()

### Spec Step

The spec step displays the complete ingestion specification as JSON using `FormEditor`. Users can review and make final manual edits before submission. The spec is validated using `getIssueWithSpec()`.

**Sources:** [web-console/src/views/load-data-view/load-data-view.tsx:2346-2481](), [web-console/src/druid-models/ingestion-spec/ingestion-spec.tsx:273-287]()

## Data Sampling System

The wizard relies heavily on the sampler API to provide live previews at each step. The sampling flow follows this pattern:

```mermaid
sequenceDiagram
    participant UI as LoadDataView
    participant Cache as CacheRows
    participant Sampler as Sampler Functions
    participant API as /druid/indexer/v1/sampler
    
    UI->>Sampler: Call sampleForX(spec, cacheRows)
    
    alt First Sample (no cache)
        Sampler->>API: POST SampleSpec
        API-->>Sampler: SampleResponse
        Sampler->>Cache: Extract rows via getCacheRowsFromSampleResponse()
    else Subsequent Sample (with cache)
        Sampler->>Sampler: applyCache(spec, cacheRows)
        Note over Sampler: Convert to inline source
        Sampler->>API: POST cached SampleSpec
        API-->>Sampler: SampleResponse
    end
    
    Sampler-->>UI: Return SampleResponse
    UI->>UI: Update preview tables
```

The `CacheRows` mechanism is key to performance. After the initial sample at the connect step, `getCacheRowsFromSampleResponse()` extracts raw data. Subsequent steps use `applyCache()` to convert the spec to use an inline input source with this cached data, avoiding expensive re-sampling from the original source.

**Sources:** [web-console/src/utils/sampler.ts:137-172](), [web-console/src/utils/sampler.ts:188-205](), [web-console/src/utils/sampler.ts:265-349]()

## AutoForm Dynamic Configuration

The wizard extensively uses the `AutoForm` component to generate dynamic configuration forms. `AutoForm` accepts a `Field<T>[]` array that defines form fields with conditional visibility and validation:

```mermaid
graph TB
    "AutoForm"["AutoForm Component"]
    
    subgraph "Field Definition"
        "Field"["Field Interface"]
        "Name"["field.name"]
        "Type"["field.type"]
        "Defined"["field.defined() callback"]
        "Required"["field.required"]
    end
    
    subgraph "Rendering Logic"
        "renderFieldInput"["renderFieldInput()"]
        "NumberInput"["renderNumberInput()"]
        "StringInput"["renderStringInput()"]
        "BooleanInput"["renderBooleanInput()"]
    end
    
    "AutoForm" --> "Field"
    "Field" --> "Name"
    "Field" --> "Type"
    "Field" --> "Defined"
    
    "AutoForm" --> "renderFieldInput"
    "renderFieldInput" --> "NumberInput"
    "renderFieldInput" --> "StringInput"
    "renderFieldInput" --> "BooleanInput"
```

The `defined` function evaluates dynamically based on the current model state, showing/hiding fields appropriately.

**Sources:** [web-console/src/components/auto-form/auto-form.tsx:46-87](), [web-console/src/components/auto-form/auto-form.tsx:484-509](), [web-console/src/components/auto-form/auto-form.tsx:569-584]()

## State Management

The `LoadDataView` maintains state in `LoadDataViewState`:

| State Property | Purpose |
|----------------|---------|
| `step` | Current wizard step |
| `spec` | Current ingestion specification |
| `cacheRows` | Cached sample data |
| `inputQueryState` | Query state for connect step sampling |

The spec is persisted to `LocalStorage` after every update via `localStorageSetJson()` using keys from `LocalStorageKeys`.

**Sources:** [web-console/src/views/load-data-view/load-data-view.tsx:404-466](), [web-console/src/views/load-data-view/load-data-view.tsx:469-473](), [web-console/src/views/load-data-view/load-data-view.tsx:617-650]()

## Spec Transformation Pipeline

The wizard applies several transformations to the ingestion spec as it progresses:

```mermaid
graph LR
    "Input"["Raw Spec"] --> "Normalize"["normalizeSpec()"]
    "Normalize" --> "Upgrade"["upgradeSpec()"]
    "Upgrade" --> "Clean"["cleanSpec()"]
    "Clean" --> "Fill"["fillDataSourceNameIfNeeded()"]
    "Fill" --> "Validate"["getIssueWithSpec()"]
    "Validate" --> "Output"["Final Spec"]
```

Key transformation functions:

- `normalizeSpec()`: Ensures spec structure has proper nesting and types set in all locations
- `upgradeSpec()`: Converts old-style specs to new format (inputSource/inputFormat)
- `cleanSpec()`: Removes server-added fields like `groupId` and `resource`
- `getIssueWithSpec()`: Validates required fields are present

**Sources:** [web-console/src/druid-models/ingestion-spec/ingestion-spec.tsx:474-493](), [web-console/src/druid-models/ingestion-spec/ingestion-spec.tsx:529-575](), [web-console/src/druid-models/ingestion-spec/ingestion-spec.tsx:500-527](), [web-console/src/druid-models/ingestion-spec/ingestion-spec.tsx:273-287]()

## Submission Flow

When the user submits from the spec step:

```mermaid
graph TB
    "Submit"["Submit Click"]
    "Validate"["getIssueWithSpec()"]
    
    subgraph "Submission Logic"
        "Streaming"["isStreamingSpec()?"]
        "SupervisorAPI"["/druid/indexer/v1/supervisor"]
        "TaskAPI"["/druid/indexer/v1/task"]
    end
    
    "Submit" --> "Validate"
    "Validate" --> "Streaming"
    "Streaming" -->|Yes| "SupervisorAPI"
    "Streaming" -->|No| "TaskAPI"
```

For streaming specs (Kafka/Kinesis), the spec is posted to `/druid/indexer/v1/supervisor`. For batch specs, it's posted to `/druid/indexer/v1/task`.

**Sources:** [web-console/src/views/load-data-view/load-data-view.tsx:2483-2554](), [web-console/src/druid-models/ingestion-spec/ingestion-spec.tsx:396-398]()

---

# Page: Operational Views

# Operational Views

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/src/test/java/org/apache/druid/benchmark/DruidSchemaInternRowSignatureBenchmark.java](benchmarks/src/test/java/org/apache/druid/benchmark/DruidSchemaInternRowSignatureBenchmark.java)
- [docs/querying/sql-metadata-tables.md](docs/querying/sql-metadata-tables.md)
- [embedded-tests/src/test/java/org/apache/druid/testing/embedded/schema/SystemServerPropertiesTableTest.java](embedded-tests/src/test/java/org/apache/druid/testing/embedded/schema/SystemServerPropertiesTableTest.java)
- [server/src/main/java/org/apache/druid/server/BuildInfo.java](server/src/main/java/org/apache/druid/server/BuildInfo.java)
- [server/src/main/java/org/apache/druid/server/DruidNode.java](server/src/main/java/org/apache/druid/server/DruidNode.java)
- [server/src/main/java/org/apache/druid/server/coordinator/duty/BalanceSegments.java](server/src/main/java/org/apache/druid/server/coordinator/duty/BalanceSegments.java)
- [server/src/main/java/org/apache/druid/server/emitter/EmitterModule.java](server/src/main/java/org/apache/druid/server/emitter/EmitterModule.java)
- [server/src/test/java/org/apache/druid/server/BuildInfoTest.java](server/src/test/java/org/apache/druid/server/BuildInfoTest.java)
- [server/src/test/java/org/apache/druid/server/emitter/EmitterModuleTest.java](server/src/test/java/org/apache/druid/server/emitter/EmitterModuleTest.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/schema/DruidSchema.java](sql/src/main/java/org/apache/druid/sql/calcite/schema/DruidSchema.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/schema/DruidSchemaManager.java](sql/src/main/java/org/apache/druid/sql/calcite/schema/DruidSchemaManager.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/schema/NoopDruidSchemaManager.java](sql/src/main/java/org/apache/druid/sql/calcite/schema/NoopDruidSchemaManager.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/schema/SystemSchema.java](sql/src/main/java/org/apache/druid/sql/calcite/schema/SystemSchema.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/schema/SystemServerPropertiesTable.java](sql/src/main/java/org/apache/druid/sql/calcite/schema/SystemServerPropertiesTable.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/schema/DruidCalciteSchemaModuleTest.java](sql/src/test/java/org/apache/druid/sql/calcite/schema/DruidCalciteSchemaModuleTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/schema/DruidSchemaNoDataInitTest.java](sql/src/test/java/org/apache/druid/sql/calcite/schema/DruidSchemaNoDataInitTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/schema/SystemSchemaTest.java](sql/src/test/java/org/apache/druid/sql/calcite/schema/SystemSchemaTest.java)
- [web-console/src/bootstrap/react-table-defaults.tsx](web-console/src/bootstrap/react-table-defaults.tsx)
- [web-console/src/components/action-cell/action-cell.spec.tsx](web-console/src/components/action-cell/action-cell.spec.tsx)
- [web-console/src/components/fancy-numeric-input/fancy-numeric-input.tsx](web-console/src/components/fancy-numeric-input/fancy-numeric-input.tsx)
- [web-console/src/components/refresh-button/refresh-button.tsx](web-console/src/components/refresh-button/refresh-button.tsx)
- [web-console/src/components/rule-editor/__snapshots__/rule-editor.spec.tsx.snap](web-console/src/components/rule-editor/__snapshots__/rule-editor.spec.tsx.snap)
- [web-console/src/components/rule-editor/rule-editor.scss](web-console/src/components/rule-editor/rule-editor.scss)
- [web-console/src/components/rule-editor/rule-editor.spec.tsx](web-console/src/components/rule-editor/rule-editor.spec.tsx)
- [web-console/src/components/rule-editor/rule-editor.tsx](web-console/src/components/rule-editor/rule-editor.tsx)
- [web-console/src/components/segment-timeline/segment-timeline.spec.tsx](web-console/src/components/segment-timeline/segment-timeline.spec.tsx)
- [web-console/src/components/segment-timeline/segment-timeline.tsx](web-console/src/components/segment-timeline/segment-timeline.tsx)
- [web-console/src/components/table-filterable-cell/table-filterable-cell.tsx](web-console/src/components/table-filterable-cell/table-filterable-cell.tsx)
- [web-console/src/components/timed-button/__snapshots__/timed-button.spec.tsx.snap](web-console/src/components/timed-button/__snapshots__/timed-button.spec.tsx.snap)
- [web-console/src/components/timed-button/timed-button.spec.tsx](web-console/src/components/timed-button/timed-button.spec.tsx)
- [web-console/src/components/timed-button/timed-button.tsx](web-console/src/components/timed-button/timed-button.tsx)
- [web-console/src/dialogs/coordinator-dynamic-config-dialog/__snapshots__/coordinator-dynamic-config-dialog.spec.tsx.snap](web-console/src/dialogs/coordinator-dynamic-config-dialog/__snapshots__/coordinator-dynamic-config-dialog.spec.tsx.snap)
- [web-console/src/dialogs/coordinator-dynamic-config-dialog/coordinator-dynamic-config-dialog.tsx](web-console/src/dialogs/coordinator-dynamic-config-dialog/coordinator-dynamic-config-dialog.tsx)
- [web-console/src/dialogs/kill-datasource-dialog/kill-datasource-dialog.tsx](web-console/src/dialogs/kill-datasource-dialog/kill-datasource-dialog.tsx)
- [web-console/src/dialogs/overlord-dynamic-config-dialog/__snapshots__/overload-dynamic-config-dialog.spec.tsx.snap](web-console/src/dialogs/overlord-dynamic-config-dialog/__snapshots__/overload-dynamic-config-dialog.spec.tsx.snap)
- [web-console/src/dialogs/overlord-dynamic-config-dialog/overlord-dynamic-config-dialog.tsx](web-console/src/dialogs/overlord-dynamic-config-dialog/overlord-dynamic-config-dialog.tsx)
- [web-console/src/dialogs/retention-dialog/__snapshots__/retention-dialog.spec.tsx.snap](web-console/src/dialogs/retention-dialog/__snapshots__/retention-dialog.spec.tsx.snap)
- [web-console/src/dialogs/retention-dialog/retention-dialog.scss](web-console/src/dialogs/retention-dialog/retention-dialog.scss)
- [web-console/src/dialogs/retention-dialog/retention-dialog.spec.tsx](web-console/src/dialogs/retention-dialog/retention-dialog.spec.tsx)
- [web-console/src/dialogs/retention-dialog/retention-dialog.tsx](web-console/src/dialogs/retention-dialog/retention-dialog.tsx)
- [web-console/src/react-table/react-table-extra.scss](web-console/src/react-table/react-table-extra.scss)
- [web-console/src/react-table/react-table-inputs.tsx](web-console/src/react-table/react-table-inputs.tsx)
- [web-console/src/react-table/react-table-pagination/react-table-pagination.tsx](web-console/src/react-table/react-table-pagination/react-table-pagination.tsx)
- [web-console/src/views/datasources-view/datasources-view.tsx](web-console/src/views/datasources-view/datasources-view.tsx)
- [web-console/src/views/lookups-view/__snapshots__/lookups-view.spec.tsx.snap](web-console/src/views/lookups-view/__snapshots__/lookups-view.spec.tsx.snap)
- [web-console/src/views/lookups-view/lookups-view.tsx](web-console/src/views/lookups-view/lookups-view.tsx)
- [web-console/src/views/segments-view/__snapshots__/segments-view.spec.tsx.snap](web-console/src/views/segments-view/__snapshots__/segments-view.spec.tsx.snap)
- [web-console/src/views/segments-view/segments-view.tsx](web-console/src/views/segments-view/segments-view.tsx)
- [web-console/src/views/services-view/__snapshots__/services-view.spec.tsx.snap](web-console/src/views/services-view/__snapshots__/services-view.spec.tsx.snap)
- [web-console/src/views/services-view/services-view.scss](web-console/src/views/services-view/services-view.scss)
- [web-console/src/views/services-view/services-view.tsx](web-console/src/views/services-view/services-view.tsx)
- [web-console/src/views/supervisors-view/__snapshots__/supervisors-view.spec.tsx.snap](web-console/src/views/supervisors-view/__snapshots__/supervisors-view.spec.tsx.snap)
- [web-console/src/views/supervisors-view/supervisors-view.tsx](web-console/src/views/supervisors-view/supervisors-view.tsx)
- [web-console/src/views/tasks-view/__snapshots__/tasks-view.spec.tsx.snap](web-console/src/views/tasks-view/__snapshots__/tasks-view.spec.tsx.snap)
- [web-console/src/views/tasks-view/tasks-view.tsx](web-console/src/views/tasks-view/tasks-view.tsx)

</details>



This document describes the web console's operational monitoring views, which provide visibility into the running Druid cluster. These views query the System Schema tables to display real-time information about segments, services, supervisors, tasks, datasources, and lookups.

## Overview

The operational views are React-based monitoring interfaces that query Druid's `sys.*` schema tables to display cluster state. Each view supports filtering, sorting, pagination, and provides action menus for cluster management operations.

### View Hierarchy

```mermaid
graph TB
    Console["Web Console"]
    
    subgraph "Operational Views"
        SegmentsView["SegmentsView"]
        ServicesView["ServicesView"]
        SupervisorsView["SupervisorsView"]
        TasksView["TasksView"]
        DatasourcesView["DatasourcesView"]
        LookupsView["LookupsView"]
    end
    
    subgraph "System Schema Tables"
        SysSegments["sys.segments"]
        SysServers["sys.servers"]
        SysSupervisors["sys.supervisors"]
        SysTasks["sys.tasks"]
    end
    
    subgraph "APIs"
        CoordinatorAPI["Coordinator API"]
        OverlordAPI["Overlord API"]
    end
    
    Console --> SegmentsView
    Console --> ServicesView
    Console --> SupervisorsView
    Console --> TasksView
    Console --> DatasourcesView
    Console --> LookupsView
    
    SegmentsView --> SysSegments
    ServicesView --> SysServers
    SupervisorsView --> SysSupervisors
    TasksView --> SysTasks
    
    SegmentsView --> CoordinatorAPI
    ServicesView --> CoordinatorAPI
    DatasourcesView --> CoordinatorAPI
    SupervisorsView --> OverlordAPI
    TasksView --> OverlordAPI
    LookupsView --> CoordinatorAPI
```

**Sources:**
- [web-console/src/views/segments-view/segments-view.tsx:1-50]()
- [web-console/src/views/services-view/services-view.tsx:1-50]()
- [web-console/src/views/supervisors-view/supervisors-view.tsx:1-50]()
- [web-console/src/views/datasources-view/datasources-view.tsx:1-50]()

## System Schema Integration

The operational views primarily query the `SystemSchema` implementation on the Broker, which exposes several key tables: `segments`, `servers`, `server_segments`, `tasks`, `supervisors`, and `queries`.

### SystemSchema Table Structure

```mermaid
graph LR
    subgraph "SystemSchema Class"
        SegmentsTable["SegmentsTable"]
        ServersTable["ServersTable"]
        TasksTable["TasksTable"]
        SupervisorsTable["SupervisorsTable"]
        QueriesTable["QueriesTable"]
    end
    
    subgraph "Data Sources"
        MetadataSegmentView["MetadataSegmentView"]
        TimelineServerView["TimelineServerView"]
        OverlordClient["OverlordClient"]
        DruidNodeDiscovery["DruidNodeDiscoveryProvider"]
        SqlEngineRegistry["SqlEngineRegistry"]
    end
    
    SegmentsTable --> MetadataSegmentView
    SegmentsTable --> TimelineServerView
    ServersTable --> DruidNodeDiscovery
    ServersTable --> TimelineServerView
    TasksTable --> OverlordClient
    SupervisorsTable --> OverlordClient
    QueriesTable --> SqlEngineRegistry
```

**Sources:**
- [sql/src/main/java/org/apache/druid/sql/calcite/schema/SystemSchema.java:104-111]()
- [sql/src/main/java/org/apache/druid/sql/calcite/schema/SystemSchema.java:278-519]()

### Signature Definitions

The `SystemSchema` class defines row signatures for each table to allow Apache Calcite to plan queries against them:

| Table | Key Columns | Row Signature Source |
|-------|-------------|----------------------|
| `sys.segments` | `segment_id`, `datasource`, `start`, `end`, `size`, `is_published`, `is_available`, `is_overshadowed` | [sql/src/main/java/org/apache/druid/sql/calcite/schema/SystemSchema.java:139-161]() |
| `sys.servers` | `server`, `host`, `server_type`, `tier`, `curr_size`, `max_size` | [sql/src/main/java/org/apache/druid/sql/calcite/schema/SystemSchema.java:174-190]() |
| `sys.tasks` | `task_id`, `datasource`, `status`, `created_time`, `duration`, `error_msg` | [sql/src/main/java/org/apache/druid/sql/calcite/schema/SystemSchema.java:198-214]() |
| `sys.supervisors` | `supervisor_id`, `datasource`, `state`, `detailed_state`, `type`, `suspended` | [sql/src/main/java/org/apache/druid/sql/calcite/schema/SystemSchema.java:216-227]() |

**Sources:**
- [sql/src/main/java/org/apache/druid/sql/calcite/schema/SystemSchema.java:139-227]()
- [docs/querying/sql-metadata-tables.md:142-230]()

## Common UI Architecture

All operational views share a common architecture built around several key patterns:

### QueryManager Pattern

Each view instantiates a `QueryManager` instance to handle asynchronous data fetching. This class manages the transition between `INIT`, `LOADING`, `DATA`, and `ERROR` states.

```mermaid
graph TB
    View["View Component"]
    QueryManager["QueryManager<Query,Result>"]
    QueryState["QueryState<Result>"]
    
    View -->|"runQuery()"| QueryManager
    QueryManager -->|"processQuery()"| Backend["Backend APIs / SQL"]
    Backend -->|"Result"| QueryManager
    QueryManager -->|"onStateChange()"| QueryState
    QueryState -->|"setState()"| View
```

**Sources:**
- [web-console/src/views/segments-view/segments-view.tsx:287-350]()
- [web-console/src/views/services-view/services-view.tsx:291-350]()
- [web-console/src/views/lookups-view/lookups-view.tsx:126-163]()

### TableFilters System

The `TableFilters` class manages filter state. Filters are often converted into SQL `WHERE` clauses using utility functions like `segmentFiltersToExpression`. This function handles special logic for date formatting and boolean conversion (Druid SQL uses 0/1 for booleans in system tables).

**Sources:**
- [web-console/src/views/segments-view/segments-view.tsx:158-202]()
- [sql/src/main/java/org/apache/druid/sql/calcite/schema/SystemSchema.java:131-137]()

## Segments View

The `SegmentsView` displays all segments in the cluster with detailed metadata.

### SQL Query Construction
The view constructs dynamic SQL queries based on the visible columns and filters. It uses a Common Table Expression (CTE) to fetch the base segment data from `sys.segments`.

**Sources:**
- [web-console/src/views/segments-view/segments-view.tsx:262-285]()
- [web-console/src/views/segments-view/segments-view.tsx:158-202]()

### Segment Timeline
The view includes a `SegmentTimeline` component that visualizes segment distribution over time. It queries `sys.segments` for interval starts and ends, filtering out overshadowed segments.

**Sources:**
- [web-console/src/components/segment-timeline/segment-timeline.tsx:123-166]()

## Services View

The `ServicesView` displays all Druid services discovered in the cluster. It aggregates data from `sys.servers` and auxiliary APIs.

### Service Sorting
Services are sorted by a priority list defined in the `ServiceResultRow` processing logic to ensure critical nodes like Coordinators and Overlords appear first.

**Sources:**
- [web-console/src/views/services-view/services-view.tsx:151-169]()
- [web-console/src/views/services-view/services-view.tsx:249-279]()

### Auxiliary Information
The view fetches additional data not available in the system schema:
- **Load Queue Info**: Fetched via `CoordinatorClient` logic to show segments pending load/drop.
- **Worker Info**: Fetched from Overlord APIs to show MiddleManager capacity.

**Sources:**
- [web-console/src/views/services-view/services-view.tsx:185-191]()
- [web-console/src/views/services-view/services-view.tsx:325-380]()

## Supervisors View

The `SupervisorsView` manages streaming ingestion supervisors (Kafka/Kinesis).

### Multi-API Integration
The view combines data from multiple sources:
1. `sys.supervisors` table for configuration and base state.
2. Supervisor Status API for task health and detailed errors.
3. Supervisor Stats API for throughput metrics (1m, 5m, 15m rates).

**Sources:**
- [web-console/src/views/supervisors-view/supervisors-view.tsx:110-121]()
- [web-console/src/views/supervisors-view/supervisors-view.tsx:291-386]()

## Datasources View

The `DatasourcesView` provides a high-level overview of datasources. It relies heavily on SQL aggregations over the `sys.segments` table to calculate metrics like total data size and row counts.

### Metrics Calculation
The view calculates "Segment Granularity" by analyzing the alignment of segment intervals across all segments in a datasource using `minute_aligned_segments`, `hour_aligned_segments`, etc.

**Sources:**
- [web-console/src/views/datasources-view/datasources-view.tsx:172-194]()
- [web-console/src/views/datasources-view/datasources-view.tsx:222-230]()

## Lookups View

The `LookupsView` manages lookup tables. It primarily uses the Coordinator's specialized lookup APIs (`/druid/coordinator/v1/lookups/config`) rather than the system schema to allow for editing and initialization.

**Sources:**
- [web-console/src/views/lookups-view/lookups-view.tsx:126-163]()

## Capability-Based Rendering

All views adapt their columns and available actions based on the `Capabilities` of the cluster.

| Mode | Behavior |
|------|----------|
| `full` | Uses SQL for all metadata; all columns enabled. |
| `no-sql` | Falls back to native JSON APIs; reduced column set. |
| `no-proxy` | Limited to information available without Overlord/Coordinator proxying. |

**Sources:**
- [web-console/src/views/segments-view/segments-view.tsx:86-144]()
- [web-console/src/views/services-view/services-view.tsx:81-123]()
- [web-console/src/views/datasources-view/datasources-view.tsx:101-143]()

---

# Page: Query Workbench and Explore View

# Query Workbench and Explore View

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [licenses/bin/core-js.MIT](licenses/bin/core-js.MIT)
- [licenses/bin/tslib.0BSD](licenses/bin/tslib.0BSD)
- [multi-stage-query/src/main/java/org/apache/druid/msq/dart/controller/DartWorkerManager.java](multi-stage-query/src/main/java/org/apache/druid/msq/dart/controller/DartWorkerManager.java)
- [multi-stage-query/src/main/java/org/apache/druid/msq/dart/controller/sql/DartSqlClient.java](multi-stage-query/src/main/java/org/apache/druid/msq/dart/controller/sql/DartSqlClient.java)
- [multi-stage-query/src/main/java/org/apache/druid/msq/dart/controller/sql/DartSqlClientImpl.java](multi-stage-query/src/main/java/org/apache/druid/msq/dart/controller/sql/DartSqlClientImpl.java)
- [multi-stage-query/src/main/java/org/apache/druid/msq/exec/WorkerStats.java](multi-stage-query/src/main/java/org/apache/druid/msq/exec/WorkerStats.java)
- [multi-stage-query/src/main/java/org/apache/druid/msq/indexing/MSQWorkerTaskLauncher.java](multi-stage-query/src/main/java/org/apache/druid/msq/indexing/MSQWorkerTaskLauncher.java)
- [multi-stage-query/src/test/java/org/apache/druid/msq/dart/controller/DartWorkerManagerTest.java](multi-stage-query/src/test/java/org/apache/druid/msq/dart/controller/DartWorkerManagerTest.java)
- [server/src/main/java/org/apache/druid/server/AsyncManagementForwardingServlet.java](server/src/main/java/org/apache/druid/server/AsyncManagementForwardingServlet.java)
- [server/src/main/java/org/apache/druid/server/JettyUtils.java](server/src/main/java/org/apache/druid/server/JettyUtils.java)
- [server/src/main/java/org/apache/druid/server/initialization/jetty/JettyBindings.java](server/src/main/java/org/apache/druid/server/initialization/jetty/JettyBindings.java)
- [server/src/test/java/org/apache/druid/server/AsyncManagementForwardingServletTest.java](server/src/test/java/org/apache/druid/server/AsyncManagementForwardingServletTest.java)
- [server/src/test/java/org/apache/druid/server/JettyUtilsTest.java](server/src/test/java/org/apache/druid/server/JettyUtilsTest.java)
- [server/src/test/java/org/apache/druid/server/initialization/BaseJettyTest.java](server/src/test/java/org/apache/druid/server/initialization/BaseJettyTest.java)
- [server/src/test/java/org/apache/druid/server/initialization/JettyQosTest.java](server/src/test/java/org/apache/druid/server/initialization/JettyQosTest.java)
- [server/src/test/java/org/apache/druid/server/initialization/jetty/StandardResponseHeaderFilterHolderTest.java](server/src/test/java/org/apache/druid/server/initialization/jetty/StandardResponseHeaderFilterHolderTest.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/run/SqlEngine.java](sql/src/main/java/org/apache/druid/sql/calcite/run/SqlEngine.java)
- [web-console/.editorconfig](web-console/.editorconfig)
- [web-console/.gitignore](web-console/.gitignore)
- [web-console/script/build](web-console/script/build)
- [web-console/script/build-sql-docs](web-console/script/build-sql-docs)
- [web-console/script/clean](web-console/script/clean)
- [web-console/script/create-sql-docs.mjs](web-console/script/create-sql-docs.mjs)
- [web-console/script/druid](web-console/script/druid)
- [web-console/script/sql-doc-files.txt](web-console/script/sql-doc-files.txt)
- [web-console/src/ace-completions/make-doc-html.ts](web-console/src/ace-completions/make-doc-html.ts)
- [web-console/src/ace-completions/sql-completions.ts](web-console/src/ace-completions/sql-completions.ts)
- [web-console/src/ace-modes/dsql.ts](web-console/src/ace-modes/dsql.ts)
- [web-console/src/ace-modes/hjson.ts](web-console/src/ace-modes/hjson.ts)
- [web-console/src/bootstrap/ace.ts](web-console/src/bootstrap/ace.ts)
- [web-console/src/components/header-bar/__snapshots__/header-bar.spec.tsx.snap](web-console/src/components/header-bar/__snapshots__/header-bar.spec.tsx.snap)
- [web-console/src/components/header-bar/header-bar.tsx](web-console/src/components/header-bar/header-bar.tsx)
- [web-console/src/contexts/sql-functions-context.tsx](web-console/src/contexts/sql-functions-context.tsx)
- [web-console/src/dialogs/about-dialog/__snapshots__/about-dialog.spec.tsx.snap](web-console/src/dialogs/about-dialog/__snapshots__/about-dialog.spec.tsx.snap)
- [web-console/src/dialogs/about-dialog/about-dialog.tsx](web-console/src/dialogs/about-dialog/about-dialog.tsx)
- [web-console/src/dialogs/numeric-input-dialog/numeric-input-dialog.tsx](web-console/src/dialogs/numeric-input-dialog/numeric-input-dialog.tsx)
- [web-console/src/druid-models/dart/dart-query-entry.mock.ts](web-console/src/druid-models/dart/dart-query-entry.mock.ts)
- [web-console/src/druid-models/dart/dart-query-entry.ts](web-console/src/druid-models/dart/dart-query-entry.ts)
- [web-console/src/druid-models/dimension-spec/dimension-spec.ts](web-console/src/druid-models/dimension-spec/dimension-spec.ts)
- [web-console/src/druid-models/druid-engine/druid-engine.ts](web-console/src/druid-models/druid-engine/druid-engine.ts)
- [web-console/src/druid-models/execution/execution-ingest-complete.mock.ts](web-console/src/druid-models/execution/execution-ingest-complete.mock.ts)
- [web-console/src/druid-models/execution/execution-ingest-error.mock.ts](web-console/src/druid-models/execution/execution-ingest-error.mock.ts)
- [web-console/src/druid-models/execution/execution.spec.ts](web-console/src/druid-models/execution/execution.spec.ts)
- [web-console/src/druid-models/execution/execution.ts](web-console/src/druid-models/execution/execution.ts)
- [web-console/src/druid-models/query-context/query-context.tsx](web-console/src/druid-models/query-context/query-context.tsx)
- [web-console/src/druid-models/stages/stages.mock.ts](web-console/src/druid-models/stages/stages.mock.ts)
- [web-console/src/druid-models/stages/stages.spec.ts](web-console/src/druid-models/stages/stages.spec.ts)
- [web-console/src/druid-models/stages/stages.ts](web-console/src/druid-models/stages/stages.ts)
- [web-console/src/druid-models/task/task.ts](web-console/src/druid-models/task/task.ts)
- [web-console/src/druid-models/time/time.ts](web-console/src/druid-models/time/time.ts)
- [web-console/src/druid-models/timestamp-spec/timestamp-spec.tsx](web-console/src/druid-models/timestamp-spec/timestamp-spec.tsx)
- [web-console/src/druid-models/workbench-query/workbench-query.spec.ts](web-console/src/druid-models/workbench-query/workbench-query.spec.ts)
- [web-console/src/druid-models/workbench-query/workbench-query.ts](web-console/src/druid-models/workbench-query/workbench-query.ts)
- [web-console/src/helpers/__snapshots__/spec-conversion.spec.ts.snap](web-console/src/helpers/__snapshots__/spec-conversion.spec.ts.snap)
- [web-console/src/helpers/capabilities.ts](web-console/src/helpers/capabilities.ts)
- [web-console/src/helpers/execution/sql-task-execution.ts](web-console/src/helpers/execution/sql-task-execution.ts)
- [web-console/src/helpers/spec-conversion.spec.ts](web-console/src/helpers/spec-conversion.spec.ts)
- [web-console/src/helpers/spec-conversion.ts](web-console/src/helpers/spec-conversion.ts)
- [web-console/src/links.ts](web-console/src/links.ts)
- [web-console/src/utils/druid-query.spec.ts](web-console/src/utils/druid-query.spec.ts)
- [web-console/src/utils/druid-query.ts](web-console/src/utils/druid-query.ts)
- [web-console/src/utils/local-storage-keys.tsx](web-console/src/utils/local-storage-keys.tsx)
- [web-console/src/views/explore-view/components/control-pane/expression-menu.tsx](web-console/src/views/explore-view/components/control-pane/expression-menu.tsx)
- [web-console/src/views/explore-view/components/resource-pane/measure-dialog/measure-dialog.tsx](web-console/src/views/explore-view/components/resource-pane/measure-dialog/measure-dialog.tsx)
- [web-console/src/views/explore-view/components/sql-input/sql-input.tsx](web-console/src/views/explore-view/components/sql-input/sql-input.tsx)
- [web-console/src/views/sql-data-loader-view/schema-step/schema-step.tsx](web-console/src/views/sql-data-loader-view/schema-step/schema-step.tsx)
- [web-console/src/views/workbench-view/current-dart-panel/current-dart-panel.tsx](web-console/src/views/workbench-view/current-dart-panel/current-dart-panel.tsx)
- [web-console/src/views/workbench-view/execution-details-pane-loader/execution-details-pane-loader.tsx](web-console/src/views/workbench-view/execution-details-pane-loader/execution-details-pane-loader.tsx)
- [web-console/src/views/workbench-view/execution-details-pane/__snapshots__/execution-details-pane.spec.tsx.snap](web-console/src/views/workbench-view/execution-details-pane/__snapshots__/execution-details-pane.spec.tsx.snap)
- [web-console/src/views/workbench-view/execution-details-pane/execution-details-pane.tsx](web-console/src/views/workbench-view/execution-details-pane/execution-details-pane.tsx)
- [web-console/src/views/workbench-view/execution-error-pane/__snapshots__/execution-error-pane.spec.tsx.snap](web-console/src/views/workbench-view/execution-error-pane/__snapshots__/execution-error-pane.spec.tsx.snap)
- [web-console/src/views/workbench-view/execution-error-pane/execution-error-pane.scss](web-console/src/views/workbench-view/execution-error-pane/execution-error-pane.scss)
- [web-console/src/views/workbench-view/execution-error-pane/execution-error-pane.tsx](web-console/src/views/workbench-view/execution-error-pane/execution-error-pane.tsx)
- [web-console/src/views/workbench-view/execution-progress-bar-pane/__snapshots__/execution-progress-bar-pane.spec.tsx.snap](web-console/src/views/workbench-view/execution-progress-bar-pane/__snapshots__/execution-progress-bar-pane.spec.tsx.snap)
- [web-console/src/views/workbench-view/execution-progress-bar-pane/execution-progress-bar-pane.tsx](web-console/src/views/workbench-view/execution-progress-bar-pane/execution-progress-bar-pane.tsx)
- [web-console/src/views/workbench-view/execution-stages-pane/__snapshots__/execution-stages-pane.spec.tsx.snap](web-console/src/views/workbench-view/execution-stages-pane/__snapshots__/execution-stages-pane.spec.tsx.snap)
- [web-console/src/views/workbench-view/execution-stages-pane/execution-stages-pane.scss](web-console/src/views/workbench-view/execution-stages-pane/execution-stages-pane.scss)
- [web-console/src/views/workbench-view/execution-stages-pane/execution-stages-pane.tsx](web-console/src/views/workbench-view/execution-stages-pane/execution-stages-pane.tsx)
- [web-console/src/views/workbench-view/explain-dialog/__snapshots__/explain-dialog.spec.tsx.snap](web-console/src/views/workbench-view/explain-dialog/__snapshots__/explain-dialog.spec.tsx.snap)
- [web-console/src/views/workbench-view/explain-dialog/explain-dialog.spec.tsx](web-console/src/views/workbench-view/explain-dialog/explain-dialog.spec.tsx)
- [web-console/src/views/workbench-view/explain-dialog/explain-dialog.tsx](web-console/src/views/workbench-view/explain-dialog/explain-dialog.tsx)
- [web-console/src/views/workbench-view/flexible-query-input/__snapshots__/flexible-query-input.spec.tsx.snap](web-console/src/views/workbench-view/flexible-query-input/__snapshots__/flexible-query-input.spec.tsx.snap)
- [web-console/src/views/workbench-view/flexible-query-input/flexible-query-input.spec.tsx](web-console/src/views/workbench-view/flexible-query-input/flexible-query-input.spec.tsx)
- [web-console/src/views/workbench-view/flexible-query-input/flexible-query-input.tsx](web-console/src/views/workbench-view/flexible-query-input/flexible-query-input.tsx)
- [web-console/src/views/workbench-view/ingest-success-pane/__snapshots__/ingest-success-pane.spec.tsx.snap](web-console/src/views/workbench-view/ingest-success-pane/__snapshots__/ingest-success-pane.spec.tsx.snap)
- [web-console/src/views/workbench-view/ingest-success-pane/ingest-success-pane.tsx](web-console/src/views/workbench-view/ingest-success-pane/ingest-success-pane.tsx)
- [web-console/src/views/workbench-view/max-tasks-button/__snapshots__/max-tasks-button.spec.tsx.snap](web-console/src/views/workbench-view/max-tasks-button/__snapshots__/max-tasks-button.spec.tsx.snap)
- [web-console/src/views/workbench-view/max-tasks-button/max-tasks-button.tsx](web-console/src/views/workbench-view/max-tasks-button/max-tasks-button.tsx)
- [web-console/src/views/workbench-view/query-tab/query-tab.tsx](web-console/src/views/workbench-view/query-tab/query-tab.tsx)
- [web-console/src/views/workbench-view/run-panel/__snapshots__/run-panel.spec.tsx.snap](web-console/src/views/workbench-view/run-panel/__snapshots__/run-panel.spec.tsx.snap)
- [web-console/src/views/workbench-view/run-panel/run-panel.spec.tsx](web-console/src/views/workbench-view/run-panel/run-panel.spec.tsx)
- [web-console/src/views/workbench-view/run-panel/run-panel.tsx](web-console/src/views/workbench-view/run-panel/run-panel.tsx)
- [web-console/src/views/workbench-view/workbench-history-dialog/workbench-history-dialog.tsx](web-console/src/views/workbench-view/workbench-history-dialog/workbench-history-dialog.tsx)
- [web-console/src/views/workbench-view/workbench-view.tsx](web-console/src/views/workbench-view/workbench-view.tsx)
- [web-console/tsconfig.json](web-console/tsconfig.json)

</details>



The Query Workbench and Explore View provide the primary interfaces for users to interact with Druid data. The **Workbench** is a sophisticated IDE-like environment for authoring SQL and native queries, specifically optimized for the Multi-Stage Query (MSQ) engine and DART (Druid Async Real-Time) queries. The **Explore View** provides a high-level, interactive visualization layer for data discovery.

## Query Workbench Architecture

The Workbench is implemented as a multi-tabbed interface where each tab maintains its own state, including the query string, context, and execution results. State is persisted in browser local storage using keys such as `workbench-queries` [web-console/src/utils/local-storage-keys.tsx:51]().

### Core Data Structures
- `WorkbenchQuery`: A wrapper class that manages the query string, query context, parameters, and the engine selection [web-console/src/druid-models/workbench-query/workbench-query.ts:70-81](). It includes logic to detect if a task engine (MSQ) is required based on the presence of `EXTERN` or `INSERT/REPLACE` statements [web-console/src/druid-models/workbench-query/workbench-query.ts:221-223]().
- `Execution`: Represents a running or completed query. It encapsulates the status (`RUNNING`, `FAILED`, `SUCCESS`), start time, duration, and engine-specific metadata like MSQ stages or DART status [web-console/src/druid-models/execution/execution.ts:175-196]().

### Workbench Component Flow
The `WorkbenchView` component manages the global state of all tabs and coordinates with various side panels like the `ColumnTree` for schema browsing and the `RecentQueryTaskPanel` for tracking MSQ tasks [web-console/src/views/workbench-view/workbench-view.tsx:74-85]().

Title: Workbench Component and Data Flow
```mermaid
graph TD
    subgraph "WorkbenchView [web-console/src/views/workbench-view/workbench-view.tsx]"
        A["TabEntry Management"] --> B["QueryTab"]
        C["RecentQueryTaskPanel"] -.-> A
        D["CurrentDartPanel"] -.-> A
    end

    subgraph "QueryTab [web-console/src/views/workbench-view/query-tab/query-tab.tsx]"
        B --> E["FlexibleQueryInput (Ace Editor)"]
        B --> F["RunPanel"]
        B --> G["Results/Progress Area"]
    end

    subgraph "Execution Flow"
        F --> H["handleRun()"]
        H --> I["submitTaskQuery()"]
        I --> J["executionBackgroundStatusCheck()"]
    end

    G --> K["ResultTablePane"]
    G --> L["ExecutionStagesPane"]
```
Sources: [web-console/src/views/workbench-view/workbench-view.tsx:172-200](), [web-console/src/views/workbench-view/query-tab/query-tab.tsx:101-123](), [web-console/src/views/workbench-view/query-tab/query-tab.tsx:30-33]().

## Query Execution Engines

The Workbench supports several execution paths via the `DruidEngine` type:
1.  **native**: Direct JSON-based native queries.
2.  **sql-native**: Standard SQL queries executed via the Broker.
3.  **sql-msq-task**: SQL-based ingestion or heavy queries executed as multi-stage controller/worker tasks.
4.  **sql-msq-dart**: The DART engine for interactive, low-latency async queries [web-console/src/views/workbench-view/run-panel/run-panel.tsx:85-103]().

The `RunPanel` component allows users to configure engine-specific parameters such as `maxNumTasks`, `joinAlgorithm` (Broadcast vs Sort-merge), and `durableShuffleStorage` [web-console/src/views/workbench-view/run-panel/run-panel.tsx:110-125]().

## MSQ Execution Stages Pane

When running queries via `sql-msq-task`, the Workbench displays a detailed breakdown of the execution stages. This is powered by the `ExecutionStagesPane`.

### Stage Definitions and Counters
MSQ queries are decomposed into stages, each represented by a `StageDefinition` [web-console/src/druid-models/stages/stages.ts:82-113](). Progress is tracked using `StageWorkerCounter`, which monitor:
- **Channel Counters**: Tracking `rows`, `bytes`, `frames`, and `files` for input, output, and shuffle channels [web-console/src/druid-models/stages/stages.ts:173-186]().
- **Sort Progress**: Tracking merging levels and batches for shuffle operations [web-console/src/druid-models/stages/stages.ts:201-209]().
- **Segment Generation**: Progress for `rowsMerged` and `rowsPushed` during ingestion [web-console/src/druid-models/stages/stages.ts:237-243]().

### UI Implementation
The `ExecutionStagesPane` renders a graph-like view of these stages, showing the flow of data from inputs (Tables, Stages, or External sources) to outputs [web-console/src/views/workbench-view/execution-stages-pane/execution-stages-pane.tsx:116-145](). It calculates row rates and summarizes input sources using utility functions like `summarizeInputSource` [web-console/src/views/workbench-view/execution-stages-pane/execution-stages-pane.tsx:188-198]().

Title: MSQ Stage Data Model Association
```mermaid
classDiagram
    class Execution {
        +DruidEngine engine
        +ExecutionStatus status
        +Stages stages
        +ExecutionError error
    }
    class Stages {
        +StageDefinition[] stages
        +getRateFromStage()
        +getTotalInputForStage()
    }
    class StageDefinition {
        +number stageNumber
        +string phase
        +StageInput[] input
    }
    class StageWorkerCounter {
        +ChannelCounter input
        +ChannelCounter output
        +SortProgressCounter sortProgress
        +SegmentGenerationProgressCounter segmentGenerationProgress
    }
    Execution --> Stages
    Stages --> StageDefinition
    StageDefinition ..> StageWorkerCounter : metrics via task reports
```
Sources: [web-console/src/druid-models/execution/execution.ts:175-196](), [web-console/src/druid-models/stages/stages.ts:82-113](), [web-console/src/druid-models/stages/stages.ts:142-151]().

## DART Query Panel

DART (Druid Async Real-Time) provides an async query execution mode for interactive analytics. The Workbench includes a `CurrentDartPanel` to monitor these queries [web-console/src/views/workbench-view/current-dart-panel/current-dart-panel.tsx]().

Key features include:
- **Async Monitoring**: Tracking queries that run outside the standard synchronous request-response cycle.
- **Context Management**: Max retained report counts and durations are configurable via system properties like `druid.msq.dart.controller.maxRetainedReportCount` [web-console/script/druid:73-75]().
- **Worker Management**: DART queries leverage a specialized engine type `sql-msq-dart` which allows for limited inline results [web-console/src/views/workbench-view/run-panel/run-panel.tsx:97-98]().

## Explore View

The `ExploreView` is an experimental interactive visualization layer accessible via the "More" menu in the header bar [web-console/src/components/header-bar/header-bar.tsx:129-137]().

- **State Management**: Explore state is maintained in local storage under `explore-state` [web-console/src/utils/local-storage-keys.tsx:62]().
- **Capabilities**: Access to the Explore view requires SQL capabilities [web-console/src/components/header-bar/header-bar.tsx:133]().
- **Functionality**: While the Workbench focuses on explicit SQL authoring, the Explore view provides a visual abstraction for building queries, often used for rapid data profiling and dashboard-like exploration.

Sources: [web-console/src/components/header-bar/header-bar.tsx:129-137](), [web-console/src/utils/local-storage-keys.tsx:62-63]().

---

# Page: Development and Operations

# Development and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/feature.md](.github/ISSUE_TEMPLATE/feature.md)
- [.github/ISSUE_TEMPLATE/other.md](.github/ISSUE_TEMPLATE/other.md)
- [.github/ISSUE_TEMPLATE/problem_report.md](.github/ISSUE_TEMPLATE/problem_report.md)
- [.github/ISSUE_TEMPLATE/proposal.md](.github/ISSUE_TEMPLATE/proposal.md)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/scripts/analyze_dependencies_script.sh](.github/scripts/analyze_dependencies_script.sh)
- [.github/scripts/create-jacoco-coverage-report.sh](.github/scripts/create-jacoco-coverage-report.sh)
- [.github/scripts/license_checks_script.sh](.github/scripts/license_checks_script.sh)
- [.github/scripts/openrewrite.sh](.github/scripts/openrewrite.sh)
- [.github/scripts/packaging-check.sh](.github/scripts/packaging-check.sh)
- [.github/scripts/static-checks-maven.sh](.github/scripts/static-checks-maven.sh)
- [.github/scripts/strict-compilation.sh](.github/scripts/strict-compilation.sh)
- [.github/scripts/test_balancing_calc](.github/scripts/test_balancing_calc)
- [.github/scripts/validate-dist](.github/scripts/validate-dist)
- [.github/scripts/web-checks.sh](.github/scripts/web-checks.sh)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/cron-job-its.yml](.github/workflows/cron-job-its.yml)
- [.github/workflows/static-checks.yml](.github/workflows/static-checks.yml)
- [.github/workflows/unit-and-integration-tests-unified.yml](.github/workflows/unit-and-integration-tests-unified.yml)
- [.github/workflows/worker.yml](.github/workflows/worker.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [NOTICE](NOTICE)
- [README.md](README.md)
- [dev/code-review/code-coverage.md](dev/code-review/code-coverage.md)
- [dev/code-review/concurrency.md](dev/code-review/concurrency.md)
- [dev/committer-instructions.md](dev/committer-instructions.md)
- [dev/druid_intellij_formatting.xml](dev/druid_intellij_formatting.xml)
- [dev/eclipse.importorder](dev/eclipse.importorder)
- [dev/eclipse_formatting.xml](dev/eclipse_formatting.xml)
- [dev/intellij-images/code_coverage_1.png](dev/intellij-images/code_coverage_1.png)
- [dev/intellij-images/code_coverage_2.png](dev/intellij-images/code_coverage_2.png)
- [dev/intellij-sdk-config.jpg](dev/intellij-sdk-config.jpg)
- [dev/intellij-setup.md](dev/intellij-setup.md)
- [dev/license.md](dev/license.md)
- [dev/style-conventions.md](dev/style-conventions.md)
- [dev/teamcity-images/inspections_change_apply.png](dev/teamcity-images/inspections_change_apply.png)
- [dev/teamcity-images/structural_search_dialog.png](dev/teamcity-images/structural_search_dialog.png)
- [dev/teamcity-images/structural_search_find.png](dev/teamcity-images/structural_search_find.png)
- [dev/teamcity-images/structural_search_inspection.png](dev/teamcity-images/structural_search_inspection.png)
- [dev/teamcity.md](dev/teamcity.md)
- [dev/validate-junit5-usage](dev/validate-junit5-usage)
- [distribution/src/assembly/source-assembly.xml](distribution/src/assembly/source-assembly.xml)
- [docs/api-reference/tasks-api.md](docs/api-reference/tasks-api.md)
- [docs/development/build.md](docs/development/build.md)
- [docs/development/docs-contribute.md](docs/development/docs-contribute.md)
- [docs/development/extensions-contrib/moving-average-query.md](docs/development/extensions-contrib/moving-average-query.md)
- [extensions-contrib/README.md](extensions-contrib/README.md)
- [extensions-contrib/moving-average-query/README.md](extensions-contrib/moving-average-query/README.md)
- [extensions-core/s3-extensions/src/main/java/com/fasterxml/jackson/databind/PropertyNamingStrategies.java](extensions-core/s3-extensions/src/main/java/com/fasterxml/jackson/databind/PropertyNamingStrategies.java)
- [licenses/bin/reactive-streams.MIT0](licenses/bin/reactive-streams.MIT0)
- [licenses/src/CC-BY-SA.txt](licenses/src/CC-BY-SA.txt)
- [licenses/src/porter-stemmer.BSD3](licenses/src/porter-stemmer.BSD3)
- [processing/src/test/java/org/apache/druid/sql/calcite/util/DruidModuleCollection.java](processing/src/test/java/org/apache/druid/sql/calcite/util/DruidModuleCollection.java)
- [server/src/main/java/org/apache/druid/server/NoopQuerySegmentWalker.java](server/src/main/java/org/apache/druid/server/NoopQuerySegmentWalker.java)
- [services/src/test/java/org/apache/druid/testing/embedded/RuntimeInfoModule.java](services/src/test/java/org/apache/druid/testing/embedded/RuntimeInfoModule.java)
- [sql/src/test/java/org/apache/druid/quidem/DruidQuidemTestBase.java](sql/src/test/java/org/apache/druid/quidem/DruidQuidemTestBase.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/util/FakeIndexTaskUtil.java](sql/src/test/java/org/apache/druid/sql/calcite/util/FakeIndexTaskUtil.java)
- [sql/src/test/quidem/sampledataset/rollup-index.json](sql/src/test/quidem/sampledataset/rollup-index.json)
- [website/README.md](website/README.md)
- [website/docusaurus.config.js](website/docusaurus.config.js)
- [website/package-lock.json](website/package-lock.json)
- [website/package.json](website/package.json)
- [website/script/notify-spellcheck-issues](website/script/notify-spellcheck-issues)
- [website/static/css/custom.css](website/static/css/custom.css)

</details>



This document covers the development workflows, build system, testing infrastructure, release procedures, and operational configuration for Apache Druid contributors and operators. It describes the Maven-based build system, the CI/CD pipeline architecture, the Apache Software Foundation release process, and configuration management patterns used across the project.

For information about the core architecture and service components, see [Core Architecture](#1.1). For details about specific ingestion or query systems, see [Data Ingestion](#3) and [Query System](#4).

---

## Build System Overview

Druid uses Maven for its build system, organized as a multi-module project. The build system handles compilation, dependency management, extension loading, license compliance verification, and artifact generation.

### Maven Project Structure

```mermaid
graph TB
    root["druid (parent POM)"]
    
    root --> processing["processing<br/>Core segment handling"]
    root --> server["server<br/>Service infrastructure"]
    root --> indexing_service["indexing-service<br/>Task management"]
    root --> msq["multi-stage-query<br/>MSQ engine"]
    root --> sql["sql<br/>SQL layer"]
    root --> services["services<br/>Executable services"]
    root --> distribution["distribution<br/>Release packaging"]
    root --> web_console["web-console<br/>UI application"]
    
    root --> ext_core["extensions-core/*<br/>Core extensions"]
    root --> ext_contrib["extensions-contrib/*<br/>Community extensions"]
    
    ext_core --> s3_ext["s3-extensions"]
    ext_core --> kafka_ext["kafka-indexing-service"]
    
    services --> lib_deps["All module dependencies"]
    distribution --> services
```

**Sources:** [README.md:43-45](), [dev/intellij-setup.md:66-70]()

### Key Maven Profiles

The build process is controlled by several key Maven profiles:

| Profile | Purpose |
|---------------|---------|
| `-Pdist` | Distribution profile: Generates binary tarballs and pulls in core extensions to `distribution/target/extensions`. |
| `-Pskip-static-checks` | Skips checkstyle and other static analysis to speed up local builds. |
| `-Dweb.console.skip=true` | Skips building the React-based Web Console to save time when focusing on backend changes. |

**Sources:** [dev/intellij-setup.md:66-70](), [.github/workflows/cron-job-its.yml:49-49]()

### License Compliance System

Druid maintains strict license compliance. Contributors must update `licenses.yaml` when adding or updating dependencies to assist in generating `LICENSE` and `NOTICE` files for ASF releases.

**Sources:** [CONTRIBUTING.md:40-42](), [NOTICE:1-5]()

For more details on the build process, see [Build System](#6.1).

---

## Testing Infrastructure

Druid employs a comprehensive testing strategy including unit tests, integration tests (ITs), and static checks via GitHub Actions.

### CI/CD Pipeline

The project uses GitHub Actions for continuous integration. The `unit-and-integration-tests-unified.yml` workflow orchestrates the primary test suites.

| Workflow | Role | File Path |
| :--- | :--- | :--- |
| Static Checks | Runs Checkstyle, packaging checks, and web-console checks. | [.github/workflows/static-checks.yml:16-70]() |
| Unit Tests | Executes Java tests using a matrix of patterns (e.g., `C*`, `N*`). | [.github/workflows/ci.yml:22-36]() |
| Cron Job ITs | Daily security vulnerability scans and long-running integration tests. | [.github/workflows/cron-job-its.yml:16-31]() |

**Sources:** [README.md:26-33](), [.github/workflows/unit-and-integration-tests-unified.yml:16-60]()

### Test Environments

Integration tests often rely on Docker-based services. The CI environment pre-pulls images for Kafka, Postgres, Minio, and others.

**Sources:** [.github/workflows/worker.yml:89-103]()

### Code Coverage

Druid enforces code coverage using JaCoCo. PRs are monitored for coverage regressions via the `reporting-jacoco-coverage-failures` job.

**Sources:** [README.md:20-20](), [dev/intellij-setup.md:38-43](), [.github/workflows/ci.yml:43-52]()

For more details on the testing frameworks, see [Testing Infrastructure](#6.2).

---

## Release Process

As an Apache Software Foundation project, Druid follows a formal release process. Contributors are required to provide release notes for any user-impacting changes, identifying impact on UI, API, configuration, or performance.

**Sources:** [CONTRIBUTING.md:143-168](), [.github/pull_request_template.md:40-47]()

For detailed procedures, see [Release Process](#6.3).

---

## Configuration and Metrics

Druid services are configured through runtime properties and environment variables. The system provides operational visibility via SQL-based system tables (e.g., `sys.segments`, `sys.tasks`) accessible through the Web Console.

**Sources:** [README.md:68-72](), [dev/intellij-setup.md:77-77]()

For detailed configuration parameters, see [Configuration and Metrics](#6.4).

---

## Security

Druid's security framework covers authentication, authorization, and TLS. Development environments can be configured with specific security extensions, such as `openldap` for testing authentication flows.

**Sources:** [.github/workflows/worker.yml:101-101](), [dev/intellij-setup.md:53-56]()

For security configuration details, see [Security](#6.5).

---

## Extensions

Druid's functionality is extended through a plugin architecture. Core extensions are maintained within the main repository under `extensions-core/`, while community plugins reside in `extensions-contrib/`.

**Sources:** [dev/intellij-setup.md:68-69](), [extensions-contrib/README.md:1-5]()

For the full list of extensions and development guides, see [Extensions](#6.6).

---

## Development Environment Setup

Contributors typically use IntelliJ IDEA for development, utilizing provided formatting and checkstyle configurations.

### Debugging Workflow

```mermaid
graph LR
    subgraph "IntelliJ IDEA [Remote Configuration]"
        debug_cfg["Debugger UI"]
    end
    
    subgraph "Druid Process [JVM]"
        jdwp["-agentlib:jdwp=transport=dt_socket"]
        service["org.apache.druid.cli.Main"]
    end
    
    debug_cfg -->|Connects to PORT| jdwp
    jdwp --> service
```

**Key Setup Steps:**
1. **SDK**: Configure the project SDK as `1.8` (alias) to match the project's metadata.
2. **Formatting**: Import `dev/druid_intellij_formatting.xml`.
3. **Remote Debugging**: Enable JDWP in the target Druid process (e.g., `address=5005`) and attach using an IntelliJ "Remote JVM Debug" configuration.
4. **Peon Debugging**: To debug workers, set `druid.indexer.runner.javaOptsArray` to include JDWP settings.

**Sources:** [dev/intellij-setup.md:26-32](), [dev/intellij-setup.md:72-85](), [dev/intellij-setup.md:95-95]()

### Git Workflow

Druid uses a standard GitHub fork-and-pull-request model.

1. Fork `apache/druid` and clone locally.
2. Create a feature branch from `upstream/master`.
3. Before submitting, squash related commits and rebase.
4. Use the `pull_request_template.md` to describe changes, design decisions, and release notes.

**Sources:** [CONTRIBUTING.md:46-115](), [.github/pull_request_template.md:1-72]()

---

# Page: Build System

# Build System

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
- [benchmarks/pom.xml](benchmarks/pom.xml)
- [cloud/aws-common/pom.xml](cloud/aws-common/pom.xml)
- [cloud/gcp-common/pom.xml](cloud/gcp-common/pom.xml)
- [codestyle/druid-forbidden-apis.txt](codestyle/druid-forbidden-apis.txt)
- [codestyle/spotbugs-exclude.xml](codestyle/spotbugs-exclude.xml)
- [dev/intellij-setup.md](dev/intellij-setup.md)
- [distribution/pom.xml](distribution/pom.xml)
- [distribution/src/assembly/source-assembly.xml](distribution/src/assembly/source-assembly.xml)
- [docs/api-reference/tasks-api.md](docs/api-reference/tasks-api.md)
- [docs/development/build.md](docs/development/build.md)
- [extensions-contrib/ambari-metrics-emitter/pom.xml](extensions-contrib/ambari-metrics-emitter/pom.xml)
- [extensions-contrib/cassandra-storage/pom.xml](extensions-contrib/cassandra-storage/pom.xml)
- [extensions-contrib/cloudfiles-extensions/pom.xml](extensions-contrib/cloudfiles-extensions/pom.xml)
- [extensions-contrib/distinctcount/pom.xml](extensions-contrib/distinctcount/pom.xml)
- [extensions-contrib/graphite-emitter/pom.xml](extensions-contrib/graphite-emitter/pom.xml)
- [extensions-contrib/influx-extensions/pom.xml](extensions-contrib/influx-extensions/pom.xml)
- [extensions-contrib/kafka-emitter/pom.xml](extensions-contrib/kafka-emitter/pom.xml)
- [extensions-contrib/moving-average-query/pom.xml](extensions-contrib/moving-average-query/pom.xml)
- [extensions-contrib/statsd-emitter/pom.xml](extensions-contrib/statsd-emitter/pom.xml)
- [extensions-contrib/tdigestsketch/pom.xml](extensions-contrib/tdigestsketch/pom.xml)
- [extensions-contrib/thrift-extensions/pom.xml](extensions-contrib/thrift-extensions/pom.xml)
- [extensions-core/avro-extensions/pom.xml](extensions-core/avro-extensions/pom.xml)
- [extensions-core/datasketches/pom.xml](extensions-core/datasketches/pom.xml)
- [extensions-core/druid-bloom-filter/pom.xml](extensions-core/druid-bloom-filter/pom.xml)
- [extensions-core/druid-kerberos/pom.xml](extensions-core/druid-kerberos/pom.xml)
- [extensions-core/ec2-extensions/pom.xml](extensions-core/ec2-extensions/pom.xml)
- [extensions-core/google-extensions/pom.xml](extensions-core/google-extensions/pom.xml)
- [extensions-core/hdfs-storage/pom.xml](extensions-core/hdfs-storage/pom.xml)
- [extensions-core/hdfs-storage/src/main/java/org/apache/druid/guice/Hdfs.java](extensions-core/hdfs-storage/src/main/java/org/apache/druid/guice/Hdfs.java)
- [extensions-core/hdfs-storage/src/main/java/org/apache/druid/storage/hdfs/HdfsDataSegmentPuller.java](extensions-core/hdfs-storage/src/main/java/org/apache/druid/storage/hdfs/HdfsDataSegmentPuller.java)
- [extensions-core/hdfs-storage/src/main/java/org/apache/druid/storage/hdfs/HdfsDataSegmentPusher.java](extensions-core/hdfs-storage/src/main/java/org/apache/druid/storage/hdfs/HdfsDataSegmentPusher.java)
- [extensions-core/hdfs-storage/src/main/java/org/apache/druid/storage/hdfs/HdfsDataSegmentPusherConfig.java](extensions-core/hdfs-storage/src/main/java/org/apache/druid/storage/hdfs/HdfsDataSegmentPusherConfig.java)
- [extensions-core/hdfs-storage/src/main/java/org/apache/druid/storage/hdfs/HdfsFileTimestampVersionFinder.java](extensions-core/hdfs-storage/src/main/java/org/apache/druid/storage/hdfs/HdfsFileTimestampVersionFinder.java)
- [extensions-core/hdfs-storage/src/main/java/org/apache/druid/storage/hdfs/HdfsStorageAuthentication.java](extensions-core/hdfs-storage/src/main/java/org/apache/druid/storage/hdfs/HdfsStorageAuthentication.java)
- [extensions-core/hdfs-storage/src/main/java/org/apache/druid/storage/hdfs/tasklog/HdfsTaskLogs.java](extensions-core/hdfs-storage/src/main/java/org/apache/druid/storage/hdfs/tasklog/HdfsTaskLogs.java)
- [extensions-core/hdfs-storage/src/test/java/org/apache/druid/indexing/common/tasklogs/HdfsTaskLogsTest.java](extensions-core/hdfs-storage/src/test/java/org/apache/druid/indexing/common/tasklogs/HdfsTaskLogsTest.java)
- [extensions-core/hdfs-storage/src/test/java/org/apache/druid/storage/hdfs/HdfsDataSegmentPusherTest.java](extensions-core/hdfs-storage/src/test/java/org/apache/druid/storage/hdfs/HdfsDataSegmentPusherTest.java)
- [extensions-core/hdfs-storage/src/test/java/org/apache/druid/storage/hdfs/HdfsStorageDruidModuleTest.java](extensions-core/hdfs-storage/src/test/java/org/apache/druid/storage/hdfs/HdfsStorageDruidModuleTest.java)
- [extensions-core/histogram/pom.xml](extensions-core/histogram/pom.xml)
- [extensions-core/kafka-extraction-namespace/pom.xml](extensions-core/kafka-extraction-namespace/pom.xml)
- [extensions-core/kafka-indexing-service/pom.xml](extensions-core/kafka-indexing-service/pom.xml)
- [extensions-core/kinesis-indexing-service/pom.xml](extensions-core/kinesis-indexing-service/pom.xml)
- [extensions-core/kubernetes-overlord-extensions/src/main/java/org/apache/druid/k8s/overlord/KubernetesAndWorkerTaskRunnerConfig.java](extensions-core/kubernetes-overlord-extensions/src/main/java/org/apache/druid/k8s/overlord/KubernetesAndWorkerTaskRunnerConfig.java)
- [extensions-core/kubernetes-overlord-extensions/src/test/java/org/apache/druid/k8s/overlord/KubernetesAndWorkerTaskRunnerConfigTest.java](extensions-core/kubernetes-overlord-extensions/src/test/java/org/apache/druid/k8s/overlord/KubernetesAndWorkerTaskRunnerConfigTest.java)
- [extensions-core/kubernetes-overlord-extensions/src/test/resources/kubernetesAndWorkerTaskRunnerConfig.json](extensions-core/kubernetes-overlord-extensions/src/test/resources/kubernetesAndWorkerTaskRunnerConfig.json)
- [extensions-core/lookups-cached-global/pom.xml](extensions-core/lookups-cached-global/pom.xml)
- [extensions-core/lookups-cached-single/pom.xml](extensions-core/lookups-cached-single/pom.xml)
- [extensions-core/mysql-metadata-storage/pom.xml](extensions-core/mysql-metadata-storage/pom.xml)
- [extensions-core/postgresql-metadata-storage/pom.xml](extensions-core/postgresql-metadata-storage/pom.xml)
- [extensions-core/protobuf-extensions/pom.xml](extensions-core/protobuf-extensions/pom.xml)
- [extensions-core/s3-extensions/pom.xml](extensions-core/s3-extensions/pom.xml)
- [extensions-core/s3-extensions/src/main/java/com/fasterxml/jackson/databind/PropertyNamingStrategies.java](extensions-core/s3-extensions/src/main/java/com/fasterxml/jackson/databind/PropertyNamingStrategies.java)
- [indexing-service/pom.xml](indexing-service/pom.xml)
- [indexing-service/src/main/java/org/apache/druid/guice/IndexingServiceModuleHelper.java](indexing-service/src/main/java/org/apache/druid/guice/IndexingServiceModuleHelper.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/tasklogs/FileTaskLogs.java](indexing-service/src/main/java/org/apache/druid/indexing/common/tasklogs/FileTaskLogs.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/tasklogs/FileTaskLogsTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/tasklogs/FileTaskLogsTest.java)
- [licenses/src/CC-BY-SA.txt](licenses/src/CC-BY-SA.txt)
- [licenses/src/porter-stemmer.BSD3](licenses/src/porter-stemmer.BSD3)
- [pom.xml](pom.xml)
- [processing/pom.xml](processing/pom.xml)
- [processing/src/main/java/org/apache/druid/query/Druids.java](processing/src/main/java/org/apache/druid/query/Druids.java)
- [processing/src/main/java/org/apache/druid/query/SinkQueryRunners.java](processing/src/main/java/org/apache/druid/query/SinkQueryRunners.java)
- [processing/src/main/java/org/apache/druid/query/context/ResponseContext.java](processing/src/main/java/org/apache/druid/query/context/ResponseContext.java)
- [processing/src/main/java/org/apache/druid/query/metadata/metadata/SegmentAnalysis.java](processing/src/main/java/org/apache/druid/query/metadata/metadata/SegmentAnalysis.java)
- [processing/src/main/java/org/apache/druid/query/scan/ScanQuery.java](processing/src/main/java/org/apache/druid/query/scan/ScanQuery.java)
- [processing/src/main/java/org/apache/druid/query/scan/ScanQueryEngine.java](processing/src/main/java/org/apache/druid/query/scan/ScanQueryEngine.java)
- [processing/src/main/java/org/apache/druid/query/scan/ScanQueryLimitRowIterator.java](processing/src/main/java/org/apache/druid/query/scan/ScanQueryLimitRowIterator.java)
- [processing/src/main/java/org/apache/druid/query/scan/ScanQueryRunnerFactory.java](processing/src/main/java/org/apache/druid/query/scan/ScanQueryRunnerFactory.java)
- [processing/src/main/java/org/apache/druid/query/scan/ScanResultValue.java](processing/src/main/java/org/apache/druid/query/scan/ScanResultValue.java)
- [processing/src/main/java/org/apache/druid/query/scan/ScanResultValueTimestampComparator.java](processing/src/main/java/org/apache/druid/query/scan/ScanResultValueTimestampComparator.java)
- [processing/src/main/java/org/apache/druid/segment/loading/TombstoneSegmentizerFactory.java](processing/src/main/java/org/apache/druid/segment/loading/TombstoneSegmentizerFactory.java)
- [processing/src/main/java/org/apache/druid/utils/CompressionUtils.java](processing/src/main/java/org/apache/druid/utils/CompressionUtils.java)
- [processing/src/test/java/org/apache/druid/java/util/common/CompressionUtilsTest.java](processing/src/test/java/org/apache/druid/java/util/common/CompressionUtilsTest.java)
- [processing/src/test/java/org/apache/druid/query/aggregation/firstlast/first/StringFirstBufferAggregatorTest.java](processing/src/test/java/org/apache/druid/query/aggregation/firstlast/first/StringFirstBufferAggregatorTest.java)
- [processing/src/test/java/org/apache/druid/query/aggregation/firstlast/last/StringLastBufferAggregatorTest.java](processing/src/test/java/org/apache/druid/query/aggregation/firstlast/last/StringLastBufferAggregatorTest.java)
- [processing/src/test/java/org/apache/druid/query/context/ResponseContextTest.java](processing/src/test/java/org/apache/druid/query/context/ResponseContextTest.java)
- [processing/src/test/java/org/apache/druid/query/scan/MultiSegmentScanQueryTest.java](processing/src/test/java/org/apache/druid/query/scan/MultiSegmentScanQueryTest.java)
- [processing/src/test/java/org/apache/druid/query/scan/ScanQueryRunnerFactoryTest.java](processing/src/test/java/org/apache/druid/query/scan/ScanQueryRunnerFactoryTest.java)
- [processing/src/test/java/org/apache/druid/query/scan/ScanQueryRunnerTest.java](processing/src/test/java/org/apache/druid/query/scan/ScanQueryRunnerTest.java)
- [processing/src/test/java/org/apache/druid/query/scan/ScanQuerySpecTest.java](processing/src/test/java/org/apache/druid/query/scan/ScanQuerySpecTest.java)
- [processing/src/test/java/org/apache/druid/query/scan/ScanQueryTest.java](processing/src/test/java/org/apache/druid/query/scan/ScanQueryTest.java)
- [processing/src/test/java/org/apache/druid/query/scan/ScanResultValueTest.java](processing/src/test/java/org/apache/druid/query/scan/ScanResultValueTest.java)
- [processing/src/test/java/org/apache/druid/query/scan/ScanResultValueTimestampComparatorTest.java](processing/src/test/java/org/apache/druid/query/scan/ScanResultValueTimestampComparatorTest.java)
- [processing/src/test/java/org/apache/druid/segment/loading/TombstoneSegmentizerFactoryTest.java](processing/src/test/java/org/apache/druid/segment/loading/TombstoneSegmentizerFactoryTest.java)
- [server/pom.xml](server/pom.xml)
- [server/src/main/java/org/apache/druid/server/SetAndVerifyContextQueryRunner.java](server/src/main/java/org/apache/druid/server/SetAndVerifyContextQueryRunner.java)
- [server/src/main/java/org/apache/druid/server/security/AnonymousAuthenticator.java](server/src/main/java/org/apache/druid/server/security/AnonymousAuthenticator.java)
- [server/src/test/java/org/apache/druid/server/SetAndVerifyContextQueryRunnerTest.java](server/src/test/java/org/apache/druid/server/SetAndVerifyContextQueryRunnerTest.java)
- [services/pom.xml](services/pom.xml)
- [sql/pom.xml](sql/pom.xml)
- [website/README.md](website/README.md)
- [website/docusaurus.config.js](website/docusaurus.config.js)
- [website/package-lock.json](website/package-lock.json)
- [website/package.json](website/package.json)
- [website/script/notify-spellcheck-issues](website/script/notify-spellcheck-issues)
- [website/static/css/custom.css](website/static/css/custom.css)

</details>



Apache Druid uses Maven as its primary build system. The project is organized into a multi-module structure that handles dependency management, extension loading, license compliance, and the generation of distribution artifacts.

## Maven Project Structure

The Druid codebase is composed of a parent POM and several functional modules, including core processing, server logic, indexing services, and a wide array of extensions.

### Core Modules and Hierarchy

The following diagram illustrates the relationship between the root POM and the primary functional modules.

```mermaid
graph TD
    root["Root POM (pom.xml)"]
    processing["druid-processing"]
    server["druid-server"]
    sql["druid-sql"]
    indexing["druid-indexing-service"]
    services["druid-services"]
    console["web-console"]
    dist["distribution"]
    
    subgraph "Extensions Space"
        ext_core["extensions-core/"]
        ext_contrib["extensions-contrib/"]
    end
    
    root --> processing
    root --> server
    root --> sql
    root --> indexing
    root --> services
    root --> console
    root --> dist
    root --> ext_core
    root --> ext_contrib

    ext_core --> kafka["druid-kafka-indexing-service"]
    ext_core --> s3["druid-s3-extensions"]
    ext_core --> ds["druid-datasketches"]
    ext_contrib --> thrift["druid-thrift-extensions"]
```

Sources: [pom.xml:30-33](), [processing/pom.xml:25-33](), [server/pom.xml:24-32](), [indexing-service/pom.xml:25-33](), [services/pom.xml:23-31](), [distribution/pom.xml:26-34](), [extensions-core/kafka-indexing-service/pom.xml:24-34](), [extensions-core/avro-extensions/pom.xml:24-34]()

### Key Module Responsibilities

| Module | Description | Key Dependencies |
|:---|:---|:---|
| `druid-processing` | Core segment handling, query engines, and data processing. | `jackson`, `guava`, `guice`, `netty` |
| `druid-server` | Server-side coordination, Jetty lifecycle, and ZooKeeper integration. | `druid-processing`, `curator`, `jetty`, `jersey` |
| `druid-indexing-service` | MiddleManager and Overlord logic for task execution. | `druid-server`, `jdbi`, `datasketches` |
| `druid-services` | Entry points for main Druid processes (Broker, Coordinator, etc.). | `druid-processing`, `druid-server`, `druid-sql` |
| `distribution` | Final assembly of the Druid binary and source tarballs. | `druid-services`, `web-console` |

Sources: [processing/pom.xml:25-27](), [server/pom.xml:34-130](), [indexing-service/pom.xml:35-118](), [services/pom.xml:33-65](), [distribution/pom.xml:36-48]()

## Dependency Management

Druid manages a complex set of dependencies through the root `pom.xml`. It uses properties to centralize versioning for critical libraries such as Jackson, Jetty, and various Apache projects.

### Critical Version Properties
The following versions are defined in the root POM properties:
*   **Java Version**: 21 [pom.xml:73]()
*   **Jackson**: 2.20.2 [pom.xml:108]()
*   **Jetty**: 12.1.8 [pom.xml:106]()
*   **Apache Kafka**: 4.2.0 [pom.xml:78]()
*   **Apache Curator**: 5.8.0 [pom.xml:77]()
*   **Guava**: 32.1.3-jre [pom.xml:102]()

Sources: [pom.xml:72-140]()

### Extension Loading Mechanism
Extensions are modular components that provide additional functionality (e.g., deep storage in S3, Kafka ingestion). The build system facilitates extension loading by:
1.  Defining extensions as standard Maven modules under `extensions-core` or `extensions-contrib`.
2.  Using the `dist` profile in the `distribution` module to pull dependencies for these extensions [distribution/pom.xml:119-122]().
3.  Sharing libraries: `druid-indexing-service` often provides `datasketches-java` and `datasketches-memory` as `provided` dependencies to allow extensions to share the library [indexing-service/pom.xml:152-162]().

## License Compliance Tooling

As an Apache Software Foundation project, Druid enforces strict license compliance. The build system includes automated checks to ensure all bundled dependencies and source files adhere to Apache 2.0 or compatible licenses.

### License Verification Flow

```mermaid
flowchart TD
    source["Source Code & Dependencies"]
    rat["Apache Rat Plugin"]
    owasp["OWASP Dependency Check"]
    license_yaml["licenses.yaml"]
    check_script["generate-binary-license.py"]
    
    source --> rat
    source --> owasp
    license_yaml --> check_script
    
    subgraph "Verification Step"
        rat -- "Checks headers" --> pass1{Pass?}
        owasp -- "Checks CVEs" --> pass2{Pass?}
        check_script -- "Validates binary licenses" --> pass3{Pass?}
    end
    
    pass1 & pass2 & pass3 --> dist["Distribution Artifact"]
```

Sources: [distribution/pom.xml:108-113](), [distribution/pom.xml:150-157]()

### Tooling Details
*   **Apache Rat**: Scans source files for missing license headers.
*   **OWASP Dependency Check**: Scans project dependencies for known vulnerabilities (CVEs). It is explicitly skipped in the `distribution` module to avoid redundant checks during assembly [distribution/pom.xml:108-113]().
*   **generate-binary-license.py**: A Python script used during the `initialize` phase of the `dist` profile to generate the binary license based on `licenses.yaml` [distribution/pom.xml:150-157]().

## Artifact Generation

The `distribution` module is responsible for creating the final artifacts released to users.

### Distribution Build Profiles
*   **dist**: The primary profile for building the binary distribution [distribution/pom.xml:118-122]().
*   **bundle-contrib-exts**: An optional profile that includes community-contributed extensions in the final tarball.

### Build Process Steps
1.  **Initialize**: Runs scripts like `build-textfile-readme.sh` and `generate-binary-license.py` to prepare metadata [distribution/pom.xml:129-157]().
2.  **Prepare Package**: Uses `maven-antrun-plugin` to concatenate `README` and `LABELS` into a `README.BINARY` file [distribution/pom.xml:87-106]().
3.  **Checksumming**: Generates SHA-512 checksums for the generated tarballs using `checksum-maven-plugin` [distribution/pom.xml:57-85]().

Sources: [distribution/pom.xml:55-165]()

## Web Console Build System

The `web-console` is a React application integrated into the Maven build. It is bundled as a dependency of the `distribution` module to be included in the final binary [distribution/pom.xml:42-47]().

### Build Integration
Maven triggers the web console build as part of the standard project lifecycle. The `distribution` module depends on the `web-console` artifact, ensuring it is built and available for packaging into the final `bin.tar.gz`.

Sources: [distribution/pom.xml:42-47]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/scripts/auto-add-milestone.sh](.github/scripts/auto-add-milestone.sh)
- [.github/scripts/backport-pr.sh](.github/scripts/backport-pr.sh)
- [.github/scripts/create-jacoco-coverage-report.sh](.github/scripts/create-jacoco-coverage-report.sh)
- [.github/scripts/validate-dist](.github/scripts/validate-dist)
- [.github/workflows/backport.yml](.github/workflows/backport.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/cron-job-its.yml](.github/workflows/cron-job-its.yml)
- [.github/workflows/docker-tests.yml](.github/workflows/docker-tests.yml)
- [.github/workflows/pr-merged.yml](.github/workflows/pr-merged.yml)
- [.github/workflows/static-checks.yml](.github/workflows/static-checks.yml)
- [.github/workflows/unit-and-integration-tests-unified.yml](.github/workflows/unit-and-integration-tests-unified.yml)
- [.github/workflows/worker.yml](.github/workflows/worker.yml)
- [benchmarks/src/test/java/org/apache/druid/benchmark/query/SqlBaseBenchmark.java](benchmarks/src/test/java/org/apache/druid/benchmark/query/SqlBaseBenchmark.java)
- [benchmarks/src/test/java/org/apache/druid/benchmark/query/SqlBasePlanBenchmark.java](benchmarks/src/test/java/org/apache/druid/benchmark/query/SqlBasePlanBenchmark.java)
- [benchmarks/src/test/java/org/apache/druid/benchmark/query/SqlBaseQueryBenchmark.java](benchmarks/src/test/java/org/apache/druid/benchmark/query/SqlBaseQueryBenchmark.java)
- [benchmarks/src/test/java/org/apache/druid/benchmark/query/SqlBenchmark.java](benchmarks/src/test/java/org/apache/druid/benchmark/query/SqlBenchmark.java)
- [benchmarks/src/test/java/org/apache/druid/benchmark/query/SqlBenchmarkDatasets.java](benchmarks/src/test/java/org/apache/druid/benchmark/query/SqlBenchmarkDatasets.java)
- [benchmarks/src/test/java/org/apache/druid/benchmark/query/SqlComplexMetricsColumnsBenchmark.java](benchmarks/src/test/java/org/apache/druid/benchmark/query/SqlComplexMetricsColumnsBenchmark.java)
- [benchmarks/src/test/java/org/apache/druid/benchmark/query/SqlExpressionBenchmark.java](benchmarks/src/test/java/org/apache/druid/benchmark/query/SqlExpressionBenchmark.java)
- [benchmarks/src/test/java/org/apache/druid/benchmark/query/SqlGroupByBenchmark.java](benchmarks/src/test/java/org/apache/druid/benchmark/query/SqlGroupByBenchmark.java)
- [benchmarks/src/test/java/org/apache/druid/benchmark/query/SqlNestedDataBenchmark.java](benchmarks/src/test/java/org/apache/druid/benchmark/query/SqlNestedDataBenchmark.java)
- [benchmarks/src/test/java/org/apache/druid/benchmark/query/SqlPlanBenchmark.java](benchmarks/src/test/java/org/apache/druid/benchmark/query/SqlPlanBenchmark.java)
- [benchmarks/src/test/java/org/apache/druid/benchmark/query/SqlVsNativeBenchmark.java](benchmarks/src/test/java/org/apache/druid/benchmark/query/SqlVsNativeBenchmark.java)
- [cloud/gcp-common/src/main/java/org/apache/druid/common/gcp/GcpModule.java](cloud/gcp-common/src/main/java/org/apache/druid/common/gcp/GcpModule.java)
- [cloud/gcp-common/src/test/java/org/apache/druid/common/gcp/GcpMockModule.java](cloud/gcp-common/src/test/java/org/apache/druid/common/gcp/GcpMockModule.java)
- [cloud/gcp-common/src/test/java/org/apache/druid/common/gcp/GcpModuleTest.java](cloud/gcp-common/src/test/java/org/apache/druid/common/gcp/GcpModuleTest.java)
- [dev/validate-junit5-usage](dev/validate-junit5-usage)
- [distribution/docker/Dockerfile](distribution/docker/Dockerfile)
- [distribution/docker/Dockerfile.mysql](distribution/docker/Dockerfile.mysql)
- [distribution/docker/README.md](distribution/docker/README.md)
- [distribution/docker/docker-compose.yml](distribution/docker/docker-compose.yml)
- [distribution/docker/druid.sh](distribution/docker/druid.sh)
- [distribution/docker/environment](distribution/docker/environment)
- [distribution/docker/peon.sh](distribution/docker/peon.sh)
- [docs/development/extensions-contrib/iceberg.md](docs/development/extensions-contrib/iceberg.md)
- [docs/ingestion/input-sources.md](docs/ingestion/input-sources.md)
- [docs/tutorials/docker.md](docs/tutorials/docker.md)
- [embedded-tests/pom.xml](embedded-tests/pom.xml)
- [embedded-tests/src/test/java/org/apache/druid/testing/embedded/docker/DruidContainerResource.java](embedded-tests/src/test/java/org/apache/druid/testing/embedded/docker/DruidContainerResource.java)
- [embedded-tests/src/test/java/org/apache/druid/testing/embedded/docker/IngestionBackwardCompatibilityDockerTest.java](embedded-tests/src/test/java/org/apache/druid/testing/embedded/docker/IngestionBackwardCompatibilityDockerTest.java)
- [embedded-tests/src/test/java/org/apache/druid/testing/embedded/iceberg/IcebergRestCatalogIngestionTest.java](embedded-tests/src/test/java/org/apache/druid/testing/embedded/iceberg/IcebergRestCatalogIngestionTest.java)
- [embedded-tests/src/test/java/org/apache/druid/testing/embedded/iceberg/IcebergRestCatalogResource.java](embedded-tests/src/test/java/org/apache/druid/testing/embedded/iceberg/IcebergRestCatalogResource.java)
- [embedded-tests/src/test/java/org/apache/druid/testing/embedded/indexing/IngestionSmokeTest.java](embedded-tests/src/test/java/org/apache/druid/testing/embedded/indexing/IngestionSmokeTest.java)
- [embedded-tests/src/test/java/org/apache/druid/testing/embedded/k8s/BaseKubernetesTaskRunnerDockerTest.java](embedded-tests/src/test/java/org/apache/druid/testing/embedded/k8s/BaseKubernetesTaskRunnerDockerTest.java)
- [embedded-tests/src/test/java/org/apache/druid/testing/embedded/k8s/K3sClusterResource.java](embedded-tests/src/test/java/org/apache/druid/testing/embedded/k8s/K3sClusterResource.java)
- [embedded-tests/src/test/java/org/apache/druid/testing/embedded/k8s/KubernetesPeonJvmConfigDockerTest.java](embedded-tests/src/test/java/org/apache/druid/testing/embedded/k8s/KubernetesPeonJvmConfigDockerTest.java)
- [embedded-tests/src/test/java/org/apache/druid/testing/embedded/k8s/KubernetesTaskRunnerCachingModeDockerTest.java](embedded-tests/src/test/java/org/apache/druid/testing/embedded/k8s/KubernetesTaskRunnerCachingModeDockerTest.java)
- [embedded-tests/src/test/java/org/apache/druid/testing/embedded/k8s/KubernetesTaskRunnerDirectModeDockerTest.java](embedded-tests/src/test/java/org/apache/druid/testing/embedded/k8s/KubernetesTaskRunnerDirectModeDockerTest.java)
- [embedded-tests/src/test/java/org/apache/druid/testing/embedded/minio/S3PerfTest.java](embedded-tests/src/test/java/org/apache/druid/testing/embedded/minio/S3PerfTest.java)
- [embedded-tests/src/test/java/org/apache/druid/testing/embedded/msq/BaseRealtimeQueryTest.java](embedded-tests/src/test/java/org/apache/druid/testing/embedded/msq/BaseRealtimeQueryTest.java)
- [embedded-tests/src/test/java/org/apache/druid/testing/embedded/msq/EmbeddedDurableShuffleStorageTest.java](embedded-tests/src/test/java/org/apache/druid/testing/embedded/msq/EmbeddedDurableShuffleStorageTest.java)
- [embedded-tests/src/test/java/org/apache/druid/testing/embedded/msq/EmbeddedMSQRealtimeQueryTest.java](embedded-tests/src/test/java/org/apache/druid/testing/embedded/msq/EmbeddedMSQRealtimeQueryTest.java)
- [embedded-tests/src/test/java/org/apache/druid/testing/embedded/msq/EmbeddedMSQRealtimeUnnestQueryTest.java](embedded-tests/src/test/java/org/apache/druid/testing/embedded/msq/EmbeddedMSQRealtimeUnnestQueryTest.java)
- [embedded-tests/src/test/java/org/apache/druid/testing/embedded/msq/MSQWorkerFaultToleranceTest.java](embedded-tests/src/test/java/org/apache/druid/testing/embedded/msq/MSQWorkerFaultToleranceTest.java)
- [embedded-tests/src/test/java/org/apache/druid/testing/embedded/server/HttpEmitterEventCollectorTest.java](embedded-tests/src/test/java/org/apache/druid/testing/embedded/server/HttpEmitterEventCollectorTest.java)
- [embedded-tests/src/test/resources/manifests/druid-namespace.yaml](embedded-tests/src/test/resources/manifests/druid-namespace.yaml)
- [embedded-tests/src/test/resources/manifests/druid-service-with-operator-peonjvmconfig.yaml](embedded-tests/src/test/resources/manifests/druid-service-with-operator-peonjvmconfig.yaml)
- [embedded-tests/src/test/resources/manifests/druid-service.yaml](embedded-tests/src/test/resources/manifests/druid-service.yaml)
- [extensions-contrib/aliyun-oss-extensions/src/test/java/org/apache/druid/storage/aliyun/OssStorageDruidModuleTest.java](extensions-contrib/aliyun-oss-extensions/src/test/java/org/apache/druid/storage/aliyun/OssStorageDruidModuleTest.java)
- [extensions-contrib/druid-iceberg-extensions/pom.xml](extensions-contrib/druid-iceberg-extensions/pom.xml)
- [extensions-contrib/druid-iceberg-extensions/src/main/java/org/apache/druid/iceberg/input/IcebergCatalog.java](extensions-contrib/druid-iceberg-extensions/src/main/java/org/apache/druid/iceberg/input/IcebergCatalog.java)
- [extensions-contrib/druid-iceberg-extensions/src/main/java/org/apache/druid/iceberg/input/IcebergInputSource.java](extensions-contrib/druid-iceberg-extensions/src/main/java/org/apache/druid/iceberg/input/IcebergInputSource.java)
- [extensions-contrib/druid-iceberg-extensions/src/main/java/org/apache/druid/iceberg/input/ResidualFilterMode.java](extensions-contrib/druid-iceberg-extensions/src/main/java/org/apache/druid/iceberg/input/ResidualFilterMode.java)
- [extensions-contrib/druid-iceberg-extensions/src/test/java/org/apache/druid/iceberg/input/IcebergInputSourceTest.java](extensions-contrib/druid-iceberg-extensions/src/test/java/org/apache/druid/iceberg/input/IcebergInputSourceTest.java)
- [extensions-contrib/druid-iceberg-extensions/src/test/java/org/apache/druid/iceberg/input/ResidualFilterModeTest.java](extensions-contrib/druid-iceberg-extensions/src/test/java/org/apache/druid/iceberg/input/ResidualFilterModeTest.java)
- [extensions-contrib/opentelemetry-emitter/README.md](extensions-contrib/opentelemetry-emitter/README.md)
- [extensions-core/google-extensions/src/main/java/org/apache/druid/data/input/google/GoogleCloudStorageInputSourceFactory.java](extensions-core/google-extensions/src/main/java/org/apache/druid/data/input/google/GoogleCloudStorageInputSourceFactory.java)
- [extensions-core/google-extensions/src/main/java/org/apache/druid/storage/google/GoogleStorageDruidModule.java](extensions-core/google-extensions/src/main/java/org/apache/druid/storage/google/GoogleStorageDruidModule.java)
- [extensions-core/google-extensions/src/test/java/org/apache/druid/data/input/google/GoogleCloudStorageInputSourceFactoryTest.java](extensions-core/google-extensions/src/test/java/org/apache/druid/data/input/google/GoogleCloudStorageInputSourceFactoryTest.java)
- [extensions-core/google-extensions/src/test/java/org/apache/druid/storage/google/GoogleStorageDruidModuleTest.java](extensions-core/google-extensions/src/test/java/org/apache/druid/storage/google/GoogleStorageDruidModuleTest.java)
- [extensions-core/hdfs-storage/src/main/java/org/apache/druid/inputsource/hdfs/HdfsInputSource.java](extensions-core/hdfs-storage/src/main/java/org/apache/druid/inputsource/hdfs/HdfsInputSource.java)
- [extensions-core/hdfs-storage/src/main/java/org/apache/druid/storage/hdfs/HdfsStorageAvailabilityChecker.java](extensions-core/hdfs-storage/src/main/java/org/apache/druid/storage/hdfs/HdfsStorageAvailabilityChecker.java)
- [extensions-core/hdfs-storage/src/main/java/org/apache/druid/storage/hdfs/HdfsStorageDruidModule.java](extensions-core/hdfs-storage/src/main/java/org/apache/druid/storage/hdfs/HdfsStorageDruidModule.java)
- [extensions-core/hdfs-storage/src/test/java/org/apache/druid/inputsource/hdfs/HdfsInputSourceTest.java](extensions-core/hdfs-storage/src/test/java/org/apache/druid/inputsource/hdfs/HdfsInputSourceTest.java)
- [extensions-core/kafka-indexing-service/src/test/java/org/apache/druid/indexing/kafka/simulate/EmbeddedKafkaSupervisorTest.java](extensions-core/kafka-indexing-service/src/test/java/org/apache/druid/indexing/kafka/simulate/EmbeddedKafkaSupervisorTest.java)
- [extensions-core/kubernetes-overlord-extensions/src/main/java/org/apache/druid/k8s/overlord/common/CachingKubernetesPeonClient.java](extensions-core/kubernetes-overlord-extensions/src/main/java/org/apache/druid/k8s/overlord/common/CachingKubernetesPeonClient.java)
- [extensions-core/kubernetes-overlord-extensions/src/test/java/org/apache/druid/k8s/overlord/PeonShellJvmConfigTest.java](extensions-core/kubernetes-overlord-extensions/src/test/java/org/apache/druid/k8s/overlord/PeonShellJvmConfigTest.java)
- [extensions-core/s3-extensions/src/main/java/org/apache/druid/storage/s3/S3StorageConfig.java](extensions-core/s3-extensions/src/main/java/org/apache/druid/storage/s3/S3StorageConfig.java)
- [extensions-core/s3-extensions/src/main/java/org/apache/druid/storage/s3/S3TransferConfig.java](extensions-core/s3-extensions/src/main/java/org/apache/druid/storage/s3/S3TransferConfig.java)
- [extensions-core/s3-extensions/src/test/java/org/apache/druid/storage/s3/S3StorageDruidModuleTest.java](extensions-core/s3-extensions/src/test/java/org/apache/druid/storage/s3/S3StorageDruidModuleTest.java)
- [extensions-core/simple-client-sslcontext/src/main/java/org/apache/druid/https/SSLContextModule.java](extensions-core/simple-client-sslcontext/src/main/java/org/apache/druid/https/SSLContextModule.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/task/BatchAppenderators.java](indexing-service/src/main/java/org/apache/druid/indexing/common/task/BatchAppenderators.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/overlord/ThreadingTaskRunner.java](indexing-service/src/main/java/org/apache/druid/indexing/overlord/ThreadingTaskRunner.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/task/TestAppenderatorsManager.java](indexing-service/src/test/java/org/apache/druid/indexing/common/task/TestAppenderatorsManager.java)
- [processing/src/main/java/org/apache/druid/math/expr/vector/ExprEvalNumericBindingVector.java](processing/src/main/java/org/apache/druid/math/expr/vector/ExprEvalNumericBindingVector.java)
- [processing/src/main/java/org/apache/druid/math/expr/vector/ExprEvalObjectBindingVector.java](processing/src/main/java/org/apache/druid/math/expr/vector/ExprEvalObjectBindingVector.java)
- [processing/src/main/java/org/apache/druid/math/expr/vector/VectorProcessors.java](processing/src/main/java/org/apache/druid/math/expr/vector/VectorProcessors.java)
- [processing/src/main/java/org/apache/druid/query/http/ClientSqlQuery.java](processing/src/main/java/org/apache/druid/query/http/ClientSqlQuery.java)
- [processing/src/test/java/org/apache/druid/segment/SchemalessIndexTest.java](processing/src/test/java/org/apache/druid/segment/SchemalessIndexTest.java)
- [processing/src/test/java/org/apache/druid/segment/generator/SegmentGenerator.java](processing/src/test/java/org/apache/druid/segment/generator/SegmentGenerator.java)
- [processing/src/test/java/org/apache/druid/sql/calcite/util/DruidModuleCollection.java](processing/src/test/java/org/apache/druid/sql/calcite/util/DruidModuleCollection.java)
- [server/src/main/java/org/apache/druid/indexing/worker/config/WorkerConfig.java](server/src/main/java/org/apache/druid/indexing/worker/config/WorkerConfig.java)
- [server/src/main/java/org/apache/druid/segment/loading/OmniDataSegmentArchiver.java](server/src/main/java/org/apache/druid/segment/loading/OmniDataSegmentArchiver.java)
- [server/src/main/java/org/apache/druid/segment/loading/OmniDataSegmentMover.java](server/src/main/java/org/apache/druid/segment/loading/OmniDataSegmentMover.java)
- [server/src/main/java/org/apache/druid/segment/realtime/appenderator/Appenderators.java](server/src/main/java/org/apache/druid/segment/realtime/appenderator/Appenderators.java)
- [server/src/main/java/org/apache/druid/segment/realtime/appenderator/AppenderatorsManager.java](server/src/main/java/org/apache/druid/segment/realtime/appenderator/AppenderatorsManager.java)
- [server/src/main/java/org/apache/druid/segment/realtime/appenderator/DummyForInjectionAppenderatorsManager.java](server/src/main/java/org/apache/druid/segment/realtime/appenderator/DummyForInjectionAppenderatorsManager.java)
- [server/src/main/java/org/apache/druid/segment/realtime/appenderator/PeonAppenderatorsManager.java](server/src/main/java/org/apache/druid/segment/realtime/appenderator/PeonAppenderatorsManager.java)
- [server/src/main/java/org/apache/druid/segment/realtime/appenderator/UnifiedIndexerAppenderatorsManager.java](server/src/main/java/org/apache/druid/segment/realtime/appenderator/UnifiedIndexerAppenderatorsManager.java)
- [server/src/test/java/org/apache/druid/guice/LocalDataStorageDruidModuleTest.java](server/src/test/java/org/apache/druid/guice/LocalDataStorageDruidModuleTest.java)
- [server/src/test/java/org/apache/druid/segment/loading/OmniDataSegmentArchiverTest.java](server/src/test/java/org/apache/druid/segment/loading/OmniDataSegmentArchiverTest.java)
- [server/src/test/java/org/apache/druid/server/metrics/LatchableEmitterConfig.java](server/src/test/java/org/apache/druid/server/metrics/LatchableEmitterConfig.java)
- [services/src/test/java/org/apache/druid/testing/embedded/EmbeddedClusterApis.java](services/src/test/java/org/apache/druid/testing/embedded/EmbeddedClusterApis.java)
- [services/src/test/java/org/apache/druid/testing/embedded/EmbeddedCoordinator.java](services/src/test/java/org/apache/druid/testing/embedded/EmbeddedCoordinator.java)
- [services/src/test/java/org/apache/druid/testing/embedded/EmbeddedDruidCluster.java](services/src/test/java/org/apache/druid/testing/embedded/EmbeddedDruidCluster.java)
- [services/src/test/java/org/apache/druid/testing/embedded/EmbeddedDruidServer.java](services/src/test/java/org/apache/druid/testing/embedded/EmbeddedDruidServer.java)
- [services/src/test/java/org/apache/druid/testing/embedded/EmbeddedHistorical.java](services/src/test/java/org/apache/druid/testing/embedded/EmbeddedHistorical.java)
- [services/src/test/java/org/apache/druid/testing/embedded/EmbeddedIndexer.java](services/src/test/java/org/apache/druid/testing/embedded/EmbeddedIndexer.java)
- [services/src/test/java/org/apache/druid/testing/embedded/EmbeddedMiddleManager.java](services/src/test/java/org/apache/druid/testing/embedded/EmbeddedMiddleManager.java)
- [services/src/test/java/org/apache/druid/testing/embedded/EmbeddedResource.java](services/src/test/java/org/apache/druid/testing/embedded/EmbeddedResource.java)
- [services/src/test/java/org/apache/druid/testing/embedded/EmbeddedServerLifecycle.java](services/src/test/java/org/apache/druid/testing/embedded/EmbeddedServerLifecycle.java)
- [services/src/test/java/org/apache/druid/testing/embedded/EmbeddedServiceClient.java](services/src/test/java/org/apache/druid/testing/embedded/EmbeddedServiceClient.java)
- [services/src/test/java/org/apache/druid/testing/embedded/RuntimeInfoModule.java](services/src/test/java/org/apache/druid/testing/embedded/RuntimeInfoModule.java)
- [services/src/test/java/org/apache/druid/testing/embedded/junit5/EmbeddedClusterTestBase.java](services/src/test/java/org/apache/druid/testing/embedded/junit5/EmbeddedClusterTestBase.java)
- [sql/src/test/java/org/apache/druid/quidem/DruidQuidemTestBase.java](sql/src/test/java/org/apache/druid/quidem/DruidQuidemTestBase.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/util/FakeIndexTaskUtil.java](sql/src/test/java/org/apache/druid/sql/calcite/util/FakeIndexTaskUtil.java)
- [sql/src/test/quidem/sampledataset/rollup-index.json](sql/src/test/quidem/sampledataset/rollup-index.json)

</details>



Apache Druid's testing infrastructure provides comprehensive validation of code quality through unit tests, integration tests, and continuous integration workflows. This page documents the test frameworks, execution mechanisms, CI/CD pipelines, and code coverage tooling used throughout the codebase.

## Overview

Druid's testing infrastructure consists of multiple layers:

| Layer | Framework | Purpose | Location |
|-------|-----------|---------|----------|
| Unit Tests | JUnit 4/5, Mockito | Test individual classes and methods | `src/test/java` in each module |
| Embedded Tests | JUnit 5, Testcontainers | Unit tests that run an embedded Druid cluster | `embedded-tests/` |
| Integration Tests | TestNG, Docker Compose | End-to-end tests in Docker environment | `integration-tests/` |
| SQL Quidem Tests | Quidem | SQL logic and plan validation | `sql/src/test/java/org/apache/druid/quidem/` |
| CI/CD Pipeline | GitHub Actions | Automated testing and validation | `.github/workflows/` |
| Code Coverage | JaCoCo | Measure test coverage | Configured in POMs |

Sources: [embedded-tests/pom.xml:26-28](), [.github/workflows/unit-and-integration-tests-unified.yml:54-61](), [.github/workflows/ci.yml:43-51]()

## Unit Testing Framework

### JUnit 4 and JUnit 5 Migration

Druid is transitioning from JUnit 4 to JUnit 5. The build system uses the `maven-surefire-plugin` to execute these tests. Modules like `druid-embedded-tests` leverage JUnit 5 features for cluster lifecycle management.

**JUnit 5 Configuration in Maven**

```mermaid
flowchart LR
    subgraph "JUnit_5_Module"
        junit5deps["junit-jupiter-engine<br/>junit-jupiter-api"]
        vintageEngine["junit-vintage-engine<br/>(Runs JUnit 4 tests)"]
        testClasses["Test Classes<br/>@org.junit.jupiter.api.Test"]
    end
    
    subgraph "JUnit_4_Module"
        junit4dep["junit:junit"]
        legacyTests["Test Classes<br/>@org.junit.Test"]
    end
    
    junit5deps --> testClasses
    vintageEngine --> legacyTests
    junit4dep --> legacyTests
```

Sources: [embedded-tests/pom.xml:26-38](), [embedded-tests/src/test/java/org/apache/druid/testing/embedded/indexing/IngestionSmokeTest.java:64-64]()

### Test Execution with Maven Surefire

Unit tests execute via the `maven-surefire-plugin`. Key configuration:

**Surefire Configuration Properties**

```mermaid
graph TD
    subgraph "pom_xml_Root_Configuration"
        skipTests["skipTests=false"]
        rerunCount["surefire.rerunFailingTestsCount=0"]
        jacocoArg["jacocoArgLine"]
    end
    
    subgraph "Maven_Surefire_Plugin"
        argLine["argLine includes jacocoArgLine"]
        rerun["rerunFailingTestsCount"]
    end
    
    jacocoArg --> argLine
    rerunCount --> rerun
```

The `rerunFailingTestsCount` is typically set to 0 in the `embedded-tests` module to ensure strict failure reporting and deterministic CI results.

Sources: [embedded-tests/pom.xml:30-32]()

## Embedded Testing Framework

The `druid-embedded-tests` module provides a mechanism to run a full Druid cluster within a single JVM or using lightweight containers. This is used for complex unit tests that require multiple Druid services.

**Embedded Cluster Architecture**

```mermaid
classDiagram
    class EmbeddedDruidCluster {
        +withZookeeper()
        +addServer(EmbeddedDruidServer)
        +addResource(Resource)
    }
    class EmbeddedDruidServer {
        +String serviceName
    }
    class EmbeddedOverlord {
    }
    class EmbeddedIndexer {
        +setServerMemory(long)
    }
    class IngestionSmokeTest {
        +test_runIndexTask_andKillData()
    }
    
    EmbeddedDruidCluster "1" *-- "many" EmbeddedDruidServer : manages
    EmbeddedOverlord --|> EmbeddedDruidServer
    EmbeddedIndexer --|> EmbeddedDruidServer
    IngestionSmokeTest --|> EmbeddedClusterTestBase
    EmbeddedClusterTestBase ..> EmbeddedDruidCluster : initializes
```

Sources: [embedded-tests/src/test/java/org/apache/druid/testing/embedded/indexing/IngestionSmokeTest.java:77-106](), [services/src/test/java/org/apache/druid/testing/embedded/EmbeddedDruidCluster.java:1-50](), [services/src/test/java/org/apache/druid/testing/embedded/EmbeddedDruidServer.java:1-40]()

### Test Dependencies
The embedded tests pull in major Druid components as test-scoped dependencies to simulate a real cluster environment.

| Dependency | Purpose |
|------------|---------|
| `druid-processing` | Core query engine and segment handling |
| `druid-server` | Service lifecycle and coordination |
| `druid-indexing-service` | Ingestion and task management |
| `druid-sql` | SQL planning and execution |
| `druid-testcontainers` | Orchestrating external dependencies (DB, ZK) |

Sources: [embedded-tests/pom.xml:42-90]()

## Integration Testing with Docker Compose

Integration tests validate Druid's end-to-end behavior in a complete cluster environment using Docker.

### Docker Environment Setup
Druid provides a standard `docker-compose.yml` that defines the service-oriented architecture, including metadata storage (PostgreSQL) and coordination (ZooKeeper).

**Docker Compose Service Mapping**

```mermaid
flowchart TB
    subgraph "External_Dependencies"
        postgres["postgres:17.6<br/>(Metadata)"]
        zookeeper["zookeeper:3.5.10<br/>(Coordination)"]
    end
    
    subgraph "Druid_Services"
        coordinator["coordinator<br/>:8081"]
        broker["broker<br/>:8082"]
        historical["historical<br/>:8083"]
        middlemanager["middlemanager<br/>:8091"]
        router["router<br/>:8888"]
    end
    
    coordinator --> postgres
    coordinator --> zookeeper
    broker --> zookeeper
    historical --> zookeeper
    middlemanager --> zookeeper
```

Sources: [distribution/docker/docker-compose.yml:31-135]()

### Service Initialization
The `druid.sh` script acts as the entrypoint for Docker containers, dynamically configuring the JVM and Druid properties based on environment variables.

**Configuration Flow**

```mermaid
flowchart LR
    env["Environment Variables<br/>(druid_*)"]
    script["druid.sh"]
    runtimeProps["runtime.properties"]
    jvmConfig["jvm.config"]
    
    env --> script
    script -->|setKey| runtimeProps
    script -->|setJavaKey| jvmConfig
```

Sources: [distribution/docker/druid.sh:49-118](), [distribution/docker/druid.sh:162-168]()

## CI/CD Workflows in GitHub Actions

Druid uses GitHub Actions for continuous integration. The workflows are defined in `.github/workflows/`.

### Main CI Workflow Structure

**unit-and-integration-tests-unified.yml** coordinates the primary test suites.

```mermaid
flowchart TB
    subgraph "Trigger_Events"
        push["Push to master"]
        pr["Pull Request"]
    end
    
    subgraph "Job_Hierarchy"
        unitTests["unit-tests<br/>(calls ci.yml)"]
        dockerTests["docker-tests<br/>(calls docker-tests.yml)"]
    end
    
    push --> unitTests
    pr --> unitTests
    unitTests --> dockerTests
```

Sources: [.github/workflows/unit-and-integration-tests-unified.yml:16-61]()

### Unit Test Parallelization
The `ci.yml` workflow parallelizes unit tests across multiple jobs using a pattern-based matrix strategy to optimize execution time.

**Test Splitting Strategy**
- **Patterns**: Tests are split by class name prefixes (e.g., `C*`, `N*`, `D*,H*,L*`).
- **Exclusions**: Quidem SQL tests (`QTest`) are excluded from standard unit test runs to be handled in a separate job.

Sources: [.github/workflows/ci.yml:22-36](), [.github/workflows/ci.yml:53-71]()

### Static Analysis and Security
Static checks run independently to validate code style, licenses, and security vulnerabilities.

| Job | Script / Tool |
|-----|---------------|
| `packaging-check` | `.github/scripts/packaging-check.sh` |
| `static-checks-maven` | `.github/scripts/static-checks-maven.sh` |
| `security_vulnerabilities` | `dependency-check:check` (OWASP) |

Sources: [.github/workflows/static-checks.yml:33-50](), [.github/workflows/cron-job-its.yml:33-65]()

## SQL Quidem Test Framework

Quidem is used for SQL functional testing, allowing developers to define SQL queries and their expected results (including logical plans) in text files.

**Quidem Execution Flow**
1. **Splitting**: Quidem tests are split into shards (e.g., `0/4`, `1/4`) in CI to improve throughput.
2. **Execution**: The `run-separated-tests` job in `ci.yml` executes these shards using `-Dtest=QTest` and `-Dquidem.split`.

Sources: [.github/workflows/ci.yml:53-71](), [sql/src/test/java/org/apache/druid/quidem/DruidQuidemTestBase.java:1-30]()

## Code Coverage with JaCoCo

Druid uses JaCoCo for measuring test coverage and enforcing requirements.

### Coverage Workflow
1. **Execution**: Tests run with the JaCoCo agent, generating execution data.
2. **Aggregation**: Artifacts from all unit test matrix jobs (e.g., `unit-test-reports-jdk25*`) are downloaded for processing.
3. **Reporting**: The `create-jacoco-coverage-report.sh` script merges these files and generates a unified report.

Sources: [.github/workflows/ci.yml:43-51](), [.github/workflows/ci.yml:70-71]()

## Performance Benchmarking

Druid includes a `benchmarks` module for performance regression testing, specifically targeting the SQL layer and expression evaluation.

**Benchmark Categories**
- **SQL Benchmarks**: `SqlBenchmark.java`, `SqlExpressionBenchmark.java`.
- **Nested Data**: `SqlNestedDataBenchmark.java`.
- **Base SQL**: `SqlBaseBenchmark.java`.

Sources: [benchmarks/src/test/java/org/apache/druid/benchmark/query/SqlBenchmark.java:1-30](), [benchmarks/src/test/java/org/apache/druid/benchmark/query/SqlExpressionBenchmark.java:1-30](), [benchmarks/src/test/java/org/apache/druid/benchmark/query/SqlNestedDataBenchmark.java:1-30]()

---

# Page: Release Process

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.backportrc.json](.backportrc.json)
- [benchmarks/src/test/java/org/apache/druid/benchmark/FrontCodedIndexedBenchmark.java](benchmarks/src/test/java/org/apache/druid/benchmark/FrontCodedIndexedBenchmark.java)
- [dev/backport-fail.gif](dev/backport-fail.gif)
- [dev/backport.md](dev/backport.md)
- [distribution/asf-release-process-guide.md](distribution/asf-release-process-guide.md)
- [distribution/bin/build-textfile-readme.sh](distribution/bin/build-textfile-readme.sh)
- [distribution/bin/find-missing-backports.py](distribution/bin/find-missing-backports.py)
- [distribution/bin/generate-binary-license.py](distribution/bin/generate-binary-license.py)
- [distribution/bin/generate-binary-notice.py](distribution/bin/generate-binary-notice.py)
- [distribution/bin/generate-license-dependency-reports.py](distribution/bin/generate-license-dependency-reports.py)
- [distribution/bin/get-milestone-contributors.py](distribution/bin/get-milestone-contributors.py)
- [distribution/bin/get-milestone-prs.py](distribution/bin/get-milestone-prs.py)
- [distribution/bin/jar-notice-lister.py](distribution/bin/jar-notice-lister.py)
- [distribution/bin/make-linkable-release-notes.py](distribution/bin/make-linkable-release-notes.py)
- [distribution/bin/tag-missing-milestones.py](distribution/bin/tag-missing-milestones.py)
- [docs/release-info/migr-front-coded-dict.md](docs/release-info/migr-front-coded-dict.md)
- [docs/release-info/release-notes.md](docs/release-info/release-notes.md)
- [docs/release-info/upgrade-notes.md](docs/release-info/upgrade-notes.md)
- [processing/src/main/java/org/apache/druid/segment/column/StringEncodingStrategies.java](processing/src/main/java/org/apache/druid/segment/column/StringEncodingStrategies.java)
- [processing/src/main/java/org/apache/druid/segment/column/StringEncodingStrategy.java](processing/src/main/java/org/apache/druid/segment/column/StringEncodingStrategy.java)
- [processing/src/main/java/org/apache/druid/segment/data/FixedIndexed.java](processing/src/main/java/org/apache/druid/segment/data/FixedIndexed.java)
- [processing/src/main/java/org/apache/druid/segment/data/FrontCodedIndexed.java](processing/src/main/java/org/apache/druid/segment/data/FrontCodedIndexed.java)
- [processing/src/main/java/org/apache/druid/segment/data/FrontCodedIndexedWriter.java](processing/src/main/java/org/apache/druid/segment/data/FrontCodedIndexedWriter.java)
- [processing/src/main/java/org/apache/druid/segment/data/FrontCodedIntArrayIndexedWriter.java](processing/src/main/java/org/apache/druid/segment/data/FrontCodedIntArrayIndexedWriter.java)
- [processing/src/test/java/org/apache/druid/segment/column/StringEncodingStrategyTest.java](processing/src/test/java/org/apache/druid/segment/column/StringEncodingStrategyTest.java)
- [processing/src/test/java/org/apache/druid/segment/data/FixedIndexedTest.java](processing/src/test/java/org/apache/druid/segment/data/FixedIndexedTest.java)
- [processing/src/test/java/org/apache/druid/segment/data/FrontCodedIndexedTest.java](processing/src/test/java/org/apache/druid/segment/data/FrontCodedIndexedTest.java)
- [processing/src/test/java/org/apache/druid/segment/data/FrontCodedIntArrayIndexedTest.java](processing/src/test/java/org/apache/druid/segment/data/FrontCodedIntArrayIndexedTest.java)

</details>



This document details the release process for Apache Druid following Apache Software Foundation (ASF) guidelines. It covers everything from preparing a release to building release candidates, voting, and final publication.

## Overview

The Apache Druid release process follows the official [Apache Release Policy](https://www.apache.org/legal/release-policy.html) and consists of several phases:

1. Announcing the release intention
2. Preparing the release branch
3. Building and testing release candidates
4. Voting on release candidates
5. Publishing the official release
6. Post-release cleanup and announcements

### Release Workflow
The following diagram illustrates the lifecycle of an Apache Druid release from inception to final publication.

```mermaid
flowchart TD
    A["Announce Release Intention"] --> B["Prepare Release Branch"]
    B --> C["Build Release Candidate"]
    C --> D["Stage Artifacts"]
    D --> E["Vote on Release Candidate"]
    
    E -- "Vote Passes" --> F["Publish Official Release"]
    E -- "Vote Fails" --> C
    
    F --> G["Post-Release Activities"]
    
    subgraph "Pre-Release Phase"
        A
        B
    end
    
    subgraph "Release Candidate Phase"
        C
        D
        E
    end
    
    subgraph "Publication Phase"
        F
        G
    end
```

Sources: [distribution/asf-release-process-guide.md:20-43](), [distribution/asf-release-process-guide.md:429-441]()

## Initial Release Preparation

### Announcing Release Intention
The release manager must first announce the intention to release on the dev mailing list (`dev@druid.apache.org`). This announcement should specify the version, provide a timeline, and highlight critical issues or PRs tagged with the release milestone [distribution/asf-release-process-guide.md:22-25]().

Sources: [distribution/asf-release-process-guide.md:22-25]()

### Creating a Release Branch
A release branch is created off of `master` (for quarterly releases) or a previous release branch (for bug fix releases). The branch name omits the `druid` prefix.

```bash
# For a new release from master
git checkout origin/master
git checkout -b 0.17.0

# For a bug fix release
git checkout origin/0.17.0
git checkout -b 0.17.1
```

Sources: [distribution/asf-release-process-guide.md:26-40]()

### Preparing the Release Branch
Several technical components must be synchronized with the release version:

1.  **Web Console**: 
    - `package.json` and `package-lock.json` must be updated via `npm version <version>` [distribution/asf-release-process-guide.md:45-49]().
    - `unified-console.html` script tags must match the version [distribution/asf-release-process-guide.md:51-55]().
    - `DRUID_DOCS_VERSION` in `web-console/src/links.ts` must be adjusted from `'latest'` to the specific release version [distribution/asf-release-process-guide.md:57-60]().
2.  **Docker**: The `docker-compose.yml` image tags must reflect the release version [distribution/asf-release-process-guide.md:76-84]().
3.  **Redirects**: Relevant redirects must be added to `website/redirects.json` [distribution/asf-release-process-guide.md:123-125]().

Sources: [distribution/asf-release-process-guide.md:42-86](), [distribution/asf-release-process-guide.md:123-125]()

### Release Branch Hygiene
Only bug fixes back-ported from `master` should be added to the release branch [distribution/asf-release-process-guide.md:130-131](). The release manager must monitor:
- CI status on the release branch [distribution/asf-release-process-guide.md:133-135]().
- `Cron Job Unit Tests` via GitHub Actions [distribution/asf-release-process-guide.md:137-138]().
- Missing backports using the `find-missing-backports.py` script [distribution/bin/find-missing-backports.py:1-123]().

Sources: [distribution/asf-release-process-guide.md:128-140](), [distribution/bin/find-missing-backports.py:1-123]()

## Setting Up for Release Candidate Creation

### SVN and GPG Setup
The release manager requires Apache SVN access and a GPG key configured according to ASF instructions. The key fingerprint must be added to the Apache ID profile and the project `KEYS` file in the SVN repository [distribution/asf-release-process-guide.md:143-186]().

Sources: [distribution/asf-release-process-guide.md:143-186]()

### Maven Credentials
Configure `~/.m2/settings.xml` with encrypted Apache credentials for `apache.snapshots.https` and `apache.releases.https` servers to allow artifact deployment [distribution/asf-release-process-guide.md:184-205]().

Sources: [distribution/asf-release-process-guide.md:184-205]()

## LICENSE and NOTICE Handling

Druid maintains complex `LICENSE` and `NOTICE` files due to the large number of bundled dependencies in binary distributions.

### Dependency Management Tools
The project uses Python scripts to automate the generation of binary-specific legal files from a central `licenses.yaml` registry.

| Tool | Purpose | File Path |
| :--- | :--- | :--- |
| `generate-binary-license.py` | Generates `LICENSE.BINARY` from `licenses.yaml` | [distribution/bin/generate-binary-license.py:1-172]() |
| `generate-binary-notice.py` | Generates `NOTICE.BINARY` by combining source notice with dependency notices | [distribution/bin/generate-binary-notice.py:1-92]() |
| `generate-license-dependency-reports.py` | Generates HTML reports for dependencies using Maven | [distribution/bin/generate-license-dependency-reports.py:25-46]() |

Sources: [distribution/bin/generate-binary-license.py:134-166](), [distribution/bin/generate-binary-notice.py:54-74](), [distribution/bin/generate-license-dependency-reports.py:25-46]()

## Release Candidate (RC) Creation

### RC Generation Flow
This diagram bridges the high-level release steps to the specific scripts and Maven commands used in the process.

```mermaid
flowchart TD
    subgraph "Branch Preparation"
        S1["find-missing-backports.py"]
        S2["tag-missing-milestones.py"]
    end

    subgraph "Artifact Building"
        M1["mvn release:prepare"]
        M2["mvn install -Papache-release,dist,rat"]
    end

    subgraph "Legal & Verification"
        L1["generate-binary-license.py"]
        L2["generate-binary-notice.py"]
        V1["gpg --verify"]
        V2["shasum -a512"]
    end

    S1 --> S2 --> M1 --> M2
    M2 --> L1 --> L2 --> V1 --> V2
```

### Building Artifacts
1.  **Tagging**: Use `mvn release:prepare` with `-Dtag=druid-<version>-rc<number>` [distribution/asf-release-process-guide.md:293-305]().
2.  **Compilation**: Run `mvn clean install -Papache-release,dist,rat` to generate the source and binary tarballs [distribution/asf-release-process-guide.md:322-324]().
3.  **Signing**: Artifacts (`.tar.gz`) must be accompanied by `.asc` (PGP signature) and `.sha512` (checksum) files [distribution/asf-release-process-guide.md:330-345]().

Sources: [distribution/asf-release-process-guide.md:293-355](), [distribution/bin/find-missing-backports.py:1-123](), [distribution/bin/tag-missing-milestones.py:23-60]()

### Staging
-   **SVN**: Upload artifacts to `https://dist.apache.org/repos/dist/dev/druid/` [distribution/asf-release-process-guide.md:357-371]().
-   **Maven**: Deploy to the Nexus staging repository via `mvn release:perform` [distribution/asf-release-process-guide.md:414-427]().
-   **Docs**: Stage the website by running the `do_all_things.py` script in the `druid-website-src` repo [distribution/asf-release-process-guide.md:373-412]().

Sources: [distribution/asf-release-process-guide.md:357-427]()

## Voting and Publication

### Voting Procedure
Votes occur on `dev@druid.apache.org` and must remain open for at least 72 hours. At least three +1 votes from PMC members are required for a release to pass [distribution/asf-release-process-guide.md:429-509]().

Sources: [distribution/asf-release-process-guide.md:429-509]()

### Final Publication
Once the vote passes:
1.  **Git**: Create the final version tag (e.g., `druid-0.17.0`) from the successful RC tag [distribution/asf-release-process-guide.md:606-613]().
2.  **SVN**: Move artifacts from `dev` to `release` area using `svn mv` [distribution/asf-release-process-guide.md:622-632]().
3.  **Nexus**: "Release" the staged Maven repository to Maven Central [distribution/asf-release-process-guide.md:634-641]().
4.  **Docker**: Build and push the official image to Docker Hub [distribution/asf-release-process-guide.md:684-686]().

Sources: [distribution/asf-release-process-guide.md:606-693]()

## Upgrade and Migration Notes
Every release must include `upgrade-notes.md` and `release-notes.md` to inform users of changes:
-   **Breaking Changes**: e.g., Hadoop-based ingestion removed in 37.0.0 [docs/release-info/upgrade-notes.md:35-37]().
-   **Defaults**: e.g., Segment metadata cache on by default in 37.0.0 [docs/release-info/upgrade-notes.md:41-43]().
-   **Technical Migrations**: e.g., Java 11 support removed in 35.0.0 [docs/release-info/upgrade-notes.md:155-157]().
-   **Internal Formats**: Changes to segment formats like `FrontCodedIndexed` (e.g., defaulting to V1) [docs/release-info/upgrade-notes.md:119-121](), [processing/src/main/java/org/apache/druid/segment/data/FrontCodedIndexed.java:79-82]().

Sources: [docs/release-info/upgrade-notes.md:1-160](), [docs/release-info/release-notes.md:27-54](), [processing/src/main/java/org/apache/druid/segment/data/FrontCodedIndexed.java:79-95]()

---

# Page: Configuration and Metrics

# Configuration and Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/configuration/index.md](docs/configuration/index.md)
- [docs/design/extensions-contrib/dropwizard.md](docs/design/extensions-contrib/dropwizard.md)
- [docs/development/extensions-contrib/prometheus.md](docs/development/extensions-contrib/prometheus.md)
- [docs/development/extensions-core/avro.md](docs/development/extensions-core/avro.md)
- [docs/development/extensions-core/google.md](docs/development/extensions-core/google.md)
- [docs/development/extensions-core/hdfs.md](docs/development/extensions-core/hdfs.md)
- [docs/development/extensions-core/orc.md](docs/development/extensions-core/orc.md)
- [docs/ingestion/hadoop.md](docs/ingestion/hadoop.md)
- [docs/ingestion/index.md](docs/ingestion/index.md)
- [docs/ingestion/native-batch.md](docs/ingestion/native-batch.md)
- [docs/ingestion/tasks.md](docs/ingestion/tasks.md)
- [docs/operations/basic-cluster-tuning.md](docs/operations/basic-cluster-tuning.md)
- [docs/operations/clean-metadata-store.md](docs/operations/clean-metadata-store.md)
- [docs/operations/metrics.md](docs/operations/metrics.md)
- [docs/release-info/migr-ansi-sql-null.md](docs/release-info/migr-ansi-sql-null.md)
- [docs/release-info/migr-mvd-array.md](docs/release-info/migr-mvd-array.md)
- [docs/release-info/migration-guide.md](docs/release-info/migration-guide.md)
- [docs/tutorials/tutorial-kerberos-hadoop.md](docs/tutorials/tutorial-kerberos-hadoop.md)
- [docs/tutorials/tutorial-sql-null.md](docs/tutorials/tutorial-sql-null.md)
- [embedded-tests/src/test/java/org/apache/druid/testing/embedded/query/JdbcQueryTest.java](embedded-tests/src/test/java/org/apache/druid/testing/embedded/query/JdbcQueryTest.java)
- [extensions-contrib/ambari-metrics-emitter/src/main/resources/defaultWhiteListMap.json](extensions-contrib/ambari-metrics-emitter/src/main/resources/defaultWhiteListMap.json)
- [extensions-contrib/ambari-metrics-emitter/src/test/java/org/apache/druid/emitter/ambari/metrics/WhiteListBasedDruidToTimelineEventConverterTest.java](extensions-contrib/ambari-metrics-emitter/src/test/java/org/apache/druid/emitter/ambari/metrics/WhiteListBasedDruidToTimelineEventConverterTest.java)
- [extensions-contrib/dropwizard-emitter/src/main/resources/defaultMetricDimensions.json](extensions-contrib/dropwizard-emitter/src/main/resources/defaultMetricDimensions.json)
- [extensions-contrib/graphite-emitter/src/main/resources/defaultWhiteListMap.json](extensions-contrib/graphite-emitter/src/main/resources/defaultWhiteListMap.json)
- [extensions-contrib/graphite-emitter/src/test/java/org/apache/druid/emitter/graphite/WhiteListBasedConverterTest.java](extensions-contrib/graphite-emitter/src/test/java/org/apache/druid/emitter/graphite/WhiteListBasedConverterTest.java)
- [extensions-contrib/opentsdb-emitter/src/main/resources/defaultMetrics.json](extensions-contrib/opentsdb-emitter/src/main/resources/defaultMetrics.json)
- [extensions-contrib/prometheus-emitter/src/main/java/org/apache/druid/emitter/prometheus/DimensionsAndCollector.java](extensions-contrib/prometheus-emitter/src/main/java/org/apache/druid/emitter/prometheus/DimensionsAndCollector.java)
- [extensions-contrib/prometheus-emitter/src/main/java/org/apache/druid/emitter/prometheus/Metrics.java](extensions-contrib/prometheus-emitter/src/main/java/org/apache/druid/emitter/prometheus/Metrics.java)
- [extensions-contrib/prometheus-emitter/src/main/java/org/apache/druid/emitter/prometheus/PrometheusEmitter.java](extensions-contrib/prometheus-emitter/src/main/java/org/apache/druid/emitter/prometheus/PrometheusEmitter.java)
- [extensions-contrib/prometheus-emitter/src/main/java/org/apache/druid/emitter/prometheus/PrometheusEmitterConfig.java](extensions-contrib/prometheus-emitter/src/main/java/org/apache/druid/emitter/prometheus/PrometheusEmitterConfig.java)
- [extensions-contrib/prometheus-emitter/src/main/java/org/apache/druid/emitter/prometheus/PrometheusEmitterModule.java](extensions-contrib/prometheus-emitter/src/main/java/org/apache/druid/emitter/prometheus/PrometheusEmitterModule.java)
- [extensions-contrib/prometheus-emitter/src/main/resources/META-INF/services/org.apache.druid.initialization.DruidModule](extensions-contrib/prometheus-emitter/src/main/resources/META-INF/services/org.apache.druid.initialization.DruidModule)
- [extensions-contrib/prometheus-emitter/src/main/resources/defaultMetrics.json](extensions-contrib/prometheus-emitter/src/main/resources/defaultMetrics.json)
- [extensions-contrib/prometheus-emitter/src/test/java/org/apache/druid/emitter/prometheus/MetricsTest.java](extensions-contrib/prometheus-emitter/src/test/java/org/apache/druid/emitter/prometheus/MetricsTest.java)
- [extensions-contrib/prometheus-emitter/src/test/java/org/apache/druid/emitter/prometheus/PrometheusEmitterConfigTest.java](extensions-contrib/prometheus-emitter/src/test/java/org/apache/druid/emitter/prometheus/PrometheusEmitterConfigTest.java)
- [extensions-contrib/prometheus-emitter/src/test/java/org/apache/druid/emitter/prometheus/PrometheusEmitterTest.java](extensions-contrib/prometheus-emitter/src/test/java/org/apache/druid/emitter/prometheus/PrometheusEmitterTest.java)
- [extensions-contrib/prometheus-emitter/src/test/resources/defaultInvalidMetricsTest.json](extensions-contrib/prometheus-emitter/src/test/resources/defaultInvalidMetricsTest.json)
- [extensions-contrib/prometheus-emitter/src/test/resources/defaultMetricsTest.json](extensions-contrib/prometheus-emitter/src/test/resources/defaultMetricsTest.json)
- [extensions-contrib/statsd-emitter/src/main/resources/defaultMetricDimensions.json](extensions-contrib/statsd-emitter/src/main/resources/defaultMetricDimensions.json)
- [extensions-core/avro-extensions/src/test/java/org/apache/druid/data/input/avro/AvroOCFReaderTest.java](extensions-core/avro-extensions/src/test/java/org/apache/druid/data/input/avro/AvroOCFReaderTest.java)
- [extensions-core/druid-bloom-filter/src/test/java/org/apache/druid/query/filter/BloomKFilterTest.java](extensions-core/druid-bloom-filter/src/test/java/org/apache/druid/query/filter/BloomKFilterTest.java)
- [extensions-core/druid-catalog/src/main/java/org/apache/druid/catalog/CatalogException.java](extensions-core/druid-catalog/src/main/java/org/apache/druid/catalog/CatalogException.java)
- [extensions-core/kafka-indexing-service/src/main/java/org/apache/druid/indexing/kafka/KafkaConsumerMetric.java](extensions-core/kafka-indexing-service/src/main/java/org/apache/druid/indexing/kafka/KafkaConsumerMetric.java)
- [extensions-core/kafka-indexing-service/src/main/java/org/apache/druid/indexing/kafka/KafkaConsumerMonitor.java](extensions-core/kafka-indexing-service/src/main/java/org/apache/druid/indexing/kafka/KafkaConsumerMonitor.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/TaskStorageDirTracker.java](indexing-service/src/main/java/org/apache/druid/indexing/common/TaskStorageDirTracker.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/overlord/BaseRestorableTaskRunner.java](indexing-service/src/main/java/org/apache/druid/indexing/overlord/BaseRestorableTaskRunner.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/overlord/ForkingTaskRunner.java](indexing-service/src/main/java/org/apache/druid/indexing/overlord/ForkingTaskRunner.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/overlord/ForkingTaskRunnerFactory.java](indexing-service/src/main/java/org/apache/druid/indexing/overlord/ForkingTaskRunnerFactory.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/overlord/SingleTaskBackgroundRunner.java](indexing-service/src/main/java/org/apache/druid/indexing/overlord/SingleTaskBackgroundRunner.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskRunner.java](indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskRunner.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/TaskStorageDirTrackerTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/TaskStorageDirTrackerTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/overlord/ForkingTaskRunnerTest.java](indexing-service/src/test/java/org/apache/druid/indexing/overlord/ForkingTaskRunnerTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/overlord/TestTaskRunner.java](indexing-service/src/test/java/org/apache/druid/indexing/overlord/TestTaskRunner.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/overlord/ThreadingTaskRunnerTest.java](indexing-service/src/test/java/org/apache/druid/indexing/overlord/ThreadingTaskRunnerTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/seekablestream/SeekableStreamAppenderatorConfigTest.java](indexing-service/src/test/java/org/apache/druid/indexing/seekablestream/SeekableStreamAppenderatorConfigTest.java)
- [licenses/bin/oshi.MIT](licenses/bin/oshi.MIT)
- [processing/src/main/java/org/apache/druid/collections/DefaultBlockingPool.java](processing/src/main/java/org/apache/druid/collections/DefaultBlockingPool.java)
- [processing/src/main/java/org/apache/druid/java/util/emitter/core/Emitters.java](processing/src/main/java/org/apache/druid/java/util/emitter/core/Emitters.java)
- [processing/src/main/java/org/apache/druid/java/util/emitter/core/LoggingEmitter.java](processing/src/main/java/org/apache/druid/java/util/emitter/core/LoggingEmitter.java)
- [processing/src/main/java/org/apache/druid/java/util/emitter/core/LoggingEmitterConfig.java](processing/src/main/java/org/apache/druid/java/util/emitter/core/LoggingEmitterConfig.java)
- [processing/src/main/java/org/apache/druid/java/util/metrics/NoopOshiSysMonitor.java](processing/src/main/java/org/apache/druid/java/util/metrics/NoopOshiSysMonitor.java)
- [processing/src/main/java/org/apache/druid/java/util/metrics/OshiSysMonitor.java](processing/src/main/java/org/apache/druid/java/util/metrics/OshiSysMonitor.java)
- [processing/src/main/java/org/apache/druid/java/util/metrics/OshiSysMonitorConfig.java](processing/src/main/java/org/apache/druid/java/util/metrics/OshiSysMonitorConfig.java)
- [processing/src/main/java/org/apache/druid/java/util/metrics/SysMonitor.java](processing/src/main/java/org/apache/druid/java/util/metrics/SysMonitor.java)
- [processing/src/main/java/org/apache/druid/query/DruidProcessingConfig.java](processing/src/main/java/org/apache/druid/query/DruidProcessingConfig.java)
- [processing/src/main/java/org/apache/druid/query/NoopQueryProcessingPool.java](processing/src/main/java/org/apache/druid/query/NoopQueryProcessingPool.java)
- [processing/src/main/java/org/apache/druid/query/PrioritizedExecutorService.java](processing/src/main/java/org/apache/druid/query/PrioritizedExecutorService.java)
- [processing/src/main/resources/loggingEmitterAllowedMetrics.json](processing/src/main/resources/loggingEmitterAllowedMetrics.json)
- [processing/src/test/java/org/apache/druid/collections/BlockingPoolTest.java](processing/src/test/java/org/apache/druid/collections/BlockingPoolTest.java)
- [processing/src/test/java/org/apache/druid/java/util/emitter/core/LoggingEmitterConfigTest.java](processing/src/test/java/org/apache/druid/java/util/emitter/core/LoggingEmitterConfigTest.java)
- [processing/src/test/java/org/apache/druid/java/util/emitter/core/LoggingEmitterTest.java](processing/src/test/java/org/apache/druid/java/util/emitter/core/LoggingEmitterTest.java)
- [processing/src/test/java/org/apache/druid/java/util/metrics/NoopOshiSysMonitorTest.java](processing/src/test/java/org/apache/druid/java/util/metrics/NoopOshiSysMonitorTest.java)
- [processing/src/test/java/org/apache/druid/java/util/metrics/OshiSysMonitorTest.java](processing/src/test/java/org/apache/druid/java/util/metrics/OshiSysMonitorTest.java)
- [processing/src/test/java/org/apache/druid/query/DruidProcessingConfigTest.java](processing/src/test/java/org/apache/druid/query/DruidProcessingConfigTest.java)
- [processing/src/test/java/org/apache/druid/query/PrioritizedExecutorServiceTest.java](processing/src/test/java/org/apache/druid/query/PrioritizedExecutorServiceTest.java)
- [processing/src/test/resources/loggingEmitterAllowedMetrics.json](processing/src/test/resources/loggingEmitterAllowedMetrics.json)
- [server/src/main/java/org/apache/druid/catalog/model/table/TableBuilder.java](server/src/main/java/org/apache/druid/catalog/model/table/TableBuilder.java)
- [server/src/main/java/org/apache/druid/guice/BrokerProcessingModule.java](server/src/main/java/org/apache/druid/guice/BrokerProcessingModule.java)
- [server/src/main/java/org/apache/druid/guice/DruidProcessingModule.java](server/src/main/java/org/apache/druid/guice/DruidProcessingModule.java)
- [server/src/main/java/org/apache/druid/guice/RouterProcessingModule.java](server/src/main/java/org/apache/druid/guice/RouterProcessingModule.java)
- [server/src/main/java/org/apache/druid/guice/StorageNodeModule.java](server/src/main/java/org/apache/druid/guice/StorageNodeModule.java)
- [server/src/main/java/org/apache/druid/server/coordinator/duty/KillUnusedSegments.java](server/src/main/java/org/apache/druid/server/coordinator/duty/KillUnusedSegments.java)
- [server/src/main/java/org/apache/druid/server/metrics/IndexerTaskCountStatsProvider.java](server/src/main/java/org/apache/druid/server/metrics/IndexerTaskCountStatsProvider.java)
- [server/src/main/java/org/apache/druid/server/metrics/MetricsModule.java](server/src/main/java/org/apache/druid/server/metrics/MetricsModule.java)
- [server/src/main/java/org/apache/druid/server/metrics/WorkerTaskCountStatsMonitor.java](server/src/main/java/org/apache/druid/server/metrics/WorkerTaskCountStatsMonitor.java)
- [server/src/test/java/org/apache/druid/guice/BrokerProcessingModuleTest.java](server/src/test/java/org/apache/druid/guice/BrokerProcessingModuleTest.java)
- [server/src/test/java/org/apache/druid/guice/DruidProcessingModuleTest.java](server/src/test/java/org/apache/druid/guice/DruidProcessingModuleTest.java)
- [server/src/test/java/org/apache/druid/server/coordinator/DruidCoordinatorConfigTest.java](server/src/test/java/org/apache/druid/server/coordinator/DruidCoordinatorConfigTest.java)
- [server/src/test/java/org/apache/druid/server/coordinator/duty/KillUnusedSegmentsTest.java](server/src/test/java/org/apache/druid/server/coordinator/duty/KillUnusedSegmentsTest.java)
- [server/src/test/java/org/apache/druid/server/metrics/MetricsModuleTest.java](server/src/test/java/org/apache/druid/server/metrics/MetricsModuleTest.java)
- [server/src/test/java/org/apache/druid/server/metrics/WorkerTaskCountStatsMonitorTest.java](server/src/test/java/org/apache/druid/server/metrics/WorkerTaskCountStatsMonitorTest.java)
- [website/.spelling](website/.spelling)
- [website/sidebars.json](website/sidebars.json)

</details>



This page provides a technical deep dive into Apache Druid's configuration system and metrics infrastructure. It covers the mechanisms for property interpolation, dynamic runtime tuning via the Coordinator, and the telemetry framework used for cluster monitoring.

## 1. Configuration System Architecture

Druid employs a hierarchical configuration system that combines static file-based properties with runtime environment interpolation.

### 1.1 Configuration File Organization
The standard deployment organizes configurations by service type to allow independent scaling and tuning of JVM parameters.

```sh
conf/druid:
_common/              # Shared properties (metadata store, ZK, extensions)
broker/               # Query routing and result merging configs
coordinator/          # Segment management and balancing configs
historical/           # Data storage and processing configs
middleManager/        # Ingestion task orchestration configs
overlord/             # Task scheduling and locking configs
```
Sources: [docs/configuration/index.md:29-55]()

### 1.2 Configuration Interpolation
Druid allows values to be dynamically injected from environment variables, system properties, or external files using a recursive syntax.

| Source | Syntax | Example |
| :--- | :--- | :--- |
| **Environment** | `${env:VAR}` | `druid.metadata.storage.type=${env:METADATA_TYPE:-mysql}` |
| **System** | `${sys:PROP}` | `druid.processing.tmpDir=${sys:java.io.tmpdir}` |
| **File** | `${file:UTF-8:PATH}` | `druid.segmentCache.locations=${file:UTF-8:/etc/druid/cache.json}` |

Sources: [docs/configuration/index.md:63-84]()

## 2. Metrics and Telemetry

Druid uses a "Monitor and Emitter" pattern to generate and export telemetry. Metrics are essential for tracking query latency, ingestion lag, and resource utilization.

### 2.1 Metric Structure and Flow
All metrics emitted by Druid services share a common set of fields to facilitate aggregation in downstream systems like Prometheus or StatsD.

**Common Metric Fields:**
* `timestamp`: Time of event creation.
* `metric`: The unique name of the metric (e.g., `query/time`).
* `service`: The Druid service name (e.g., `druid/historical`).
* `host`: The hostname of the emitting node.
* `version`: The Druid version of the service.
* `buildRevision`: The git commit of the build.
* `value`: The numeric measurement.

Sources: [docs/operations/metrics.md:28-38]()

### 2.2 Metrics Implementation Diagram
The following diagram illustrates how the `ServiceMetricEvent` is constructed and dispatched through the `Emitter` interface.

```mermaid
graph TD
    subgraph "Code Entity Space"
        SME["ServiceMetricEvent.Builder"]
        EM["Emitter Interface"]
        PROM["PrometheusEmitter"]
        LOG["LoggingEmitter"]
        MON["Monitor (e.g., WorkerTaskCountStatsMonitor)"]
        MM["MetricsModule"]
    end

    subgraph "Natural Language Space"
        "Metric Collection"
        "Metric Emission"
    end

    MM -- "configures" --> MON
    MON -- "collects" --> SME
    SME -- "build()" --> Event["Event Object"]
    Event -- "emit(Event)" --> EM
    EM -- "Implementation" --> PROM
    EM -- "Implementation" --> LOG
    PROM -- "exports to" --> P_SCRAPE["/metrics endpoint"]
    LOG -- "writes to" --> L4J["log4j2.xml"]

    style SME stroke-dasharray: 5 5
```
Sources: [server/src/main/java/org/apache/druid/server/metrics/MetricsModule.java:50-100](), [server/src/main/java/org/apache/druid/server/metrics/WorkerTaskCountStatsMonitor.java:35-60](), [docs/operations/metrics.md:25-43](), [processing/src/main/java/org/apache/druid/java/util/emitter/core/LoggingEmitter.java:35-50]()

### 2.3 Key Operational Metrics
| Metric | Description | Dimensions |
| :--- | :--- | :--- |
| `query/time` | Milliseconds to complete a query | `dataSource`, `type`, `interval`, `hasFilters`, `id` |
| `sqlQuery/time` | Milliseconds to complete a SQL query | `id`, `nativeQueryIds`, `dataSource`, `engine` |
| `ingest/kafka/lag` | Total lag for Kafka ingestion | `dataSource`, `stream` |
| `task/run/time` | Time taken for an ingestion task to run | `dataSource`, `taskType` |
| `worker/taskSlot/idle/count` | Number of idle task slots on a worker | `category`, `workerVersion` |

Sources: [docs/operations/metrics.md:50-100](), [extensions-contrib/statsd-emitter/src/main/resources/defaultMetricDimensions.json:2-91](), [extensions-contrib/prometheus-emitter/src/main/resources/defaultMetrics.json:2-15]()

## 3. Dynamic Configuration

Druid allows certain cluster-wide parameters to be modified without restarting services via the `CoordinatorDynamicConfig`.

### 3.1 Coordinator Dynamic Parameters
The `CoordinatorDynamicConfig` class manages parameters that influence segment balancing, loading speed, and automated cleanup.

```mermaid
classDiagram
    class CoordinatorDynamicConfig {
        +boolean smartSegmentLoading
        +int maxSegmentsToMove
        +int maxSegmentsInNodeLoadingQueue
        +int replicationThrottleLimit
        +double killTaskSlotRatio
        +boolean pauseCoordination
    }
    class KillUnusedSegments {
        <<CoordinatorDuty>>
        +run()
    }
    CoordinatorDynamicConfig --> KillUnusedSegments : "Informs cleanup logic"
```
Sources: [server/src/main/java/org/apache/druid/server/coordinator/duty/KillUnusedSegments.java:75-120](), [server/src/test/java/org/apache/druid/server/coordinator/duty/KillUnusedSegmentsTest.java:135-140]()

### 3.2 Automated Segment Cleanup (Kill Tasks)
The `KillUnusedSegments` duty uses dynamic configuration to submit tasks that permanently delete segments marked as `unused` in the metadata store.

* **`killTaskSlotRatio`**: Determines what percentage of total worker slots can be used for cleanup tasks (e.g., `1.0` in test scenarios).
* **`maxSegmentsToKill`**: Limits the number of segments processed in a single run to avoid overwhelming the Overlord.
* **`bufferPeriod`**: The duration to wait before killing a segment after it has been marked as unused.

Sources: [server/src/main/java/org/apache/druid/server/coordinator/duty/KillUnusedSegments.java:75-120](), [server/src/test/java/org/apache/druid/server/coordinator/duty/KillUnusedSegmentsTest.java:129-140]()

## 4. Operational Tuning Parameters

### 4.1 Processing Threads and Buffers
Tuning the processing layer is critical for Historical and Real-time performance.

* **`druid.processing.numThreads`**: Generally set to `(number of cores - 1)`.
* **`druid.processing.buffer.sizeBytes`**: Size of the off-heap direct memory buffer used for intermediate query results (e.g., `500MiB`).
* **`druid.processing.numMergeBuffers`**: Used for parallel merging of results in GroupBy queries.

Sources: [docs/operations/basic-cluster-tuning.md:60-70](), [processing/src/main/java/org/apache/druid/query/DruidProcessingConfig.java:30-80]()

### 4.2 Ingestion Tuning
For batch ingestion, the `index_parallel` task uses a `tuningConfig` to control parallelism and resource usage.

* **`maxNumConcurrentSubTasks`**: Determines the number of worker tasks that run in parallel.
* **`appendToExisting`**: Determines if the task should add to or replace existing segments.
* **`dropExisting`**: If true, replaces all existing segments within the interval with tombstones if no new data exists for them.

Sources: [docs/ingestion/native-batch.md:65-108](), [docs/ingestion/tasks.md:158-164]()

## 5. Metadata and ZooKeeper Configuration

Druid relies on ZooKeeper (ZK) for service discovery and segment announcements.

| Property | Purpose | Implementation Detail |
| :--- | :--- | :--- |
| `druid.zk.service.host` | Connection string | Required for cluster coordination |
| `druid.zk.paths.base` | Root ZNode | Defaults to `/druid` |
| `druid.metadata.storage.type` | Metadata DB type | Typically `mysql` or `postgresql` |

Sources: [docs/configuration/index.md:132-150](), [docs/configuration/index.md:68-82]()

---

# Page: Security

# Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.idea/README.md](.idea/README.md)
- [.idea/inspectionProfiles/Druid.xml](.idea/inspectionProfiles/Druid.xml)
- [.idea/inspectionProfiles/profiles_settings.xml](.idea/inspectionProfiles/profiles_settings.xml)
- [.idea/xml-schemas/assembly-2.0.0.xsd](.idea/xml-schemas/assembly-2.0.0.xsd)
- [.idea/xml-schemas/svg11.dtd](.idea/xml-schemas/svg11.dtd)
- [docs/assets/security-model-1.png](docs/assets/security-model-1.png)
- [docs/assets/security-model-2.png](docs/assets/security-model-2.png)
- [docs/development/extensions-core/druid-basic-security.md](docs/development/extensions-core/druid-basic-security.md)
- [docs/development/extensions-core/simple-client-sslcontext.md](docs/development/extensions-core/simple-client-sslcontext.md)
- [docs/operations/auth-ldap.md](docs/operations/auth-ldap.md)
- [docs/operations/auth.md](docs/operations/auth.md)
- [docs/operations/password-provider.md](docs/operations/password-provider.md)
- [docs/operations/security-overview.md](docs/operations/security-overview.md)
- [docs/operations/security-user-auth.md](docs/operations/security-user-auth.md)
- [docs/operations/tls-support.md](docs/operations/tls-support.md)
- [extensions-core/druid-basic-security/src/main/java/org/apache/druid/security/basic/BasicAuthDBConfig.java](extensions-core/druid-basic-security/src/main/java/org/apache/druid/security/basic/BasicAuthDBConfig.java)
- [extensions-core/druid-basic-security/src/main/java/org/apache/druid/security/basic/BasicAuthLDAPConfig.java](extensions-core/druid-basic-security/src/main/java/org/apache/druid/security/basic/BasicAuthLDAPConfig.java)
- [extensions-core/druid-basic-security/src/main/java/org/apache/druid/security/basic/BasicAuthSSLConfig.java](extensions-core/druid-basic-security/src/main/java/org/apache/druid/security/basic/BasicAuthSSLConfig.java)
- [extensions-core/druid-basic-security/src/main/java/org/apache/druid/security/basic/BasicAuthUtils.java](extensions-core/druid-basic-security/src/main/java/org/apache/druid/security/basic/BasicAuthUtils.java)
- [extensions-core/druid-basic-security/src/main/java/org/apache/druid/security/basic/BasicSecurityAuthenticationException.java](extensions-core/druid-basic-security/src/main/java/org/apache/druid/security/basic/BasicSecurityAuthenticationException.java)
- [extensions-core/druid-basic-security/src/main/java/org/apache/druid/security/basic/BasicSecurityDruidModule.java](extensions-core/druid-basic-security/src/main/java/org/apache/druid/security/basic/BasicSecurityDruidModule.java)
- [extensions-core/druid-basic-security/src/main/java/org/apache/druid/security/basic/BasicSecuritySSLSocketFactory.java](extensions-core/druid-basic-security/src/main/java/org/apache/druid/security/basic/BasicSecuritySSLSocketFactory.java)
- [extensions-core/druid-basic-security/src/main/java/org/apache/druid/security/basic/CommonCacheNotifier.java](extensions-core/druid-basic-security/src/main/java/org/apache/druid/security/basic/CommonCacheNotifier.java)
- [extensions-core/druid-basic-security/src/main/java/org/apache/druid/security/basic/authentication/BasicHTTPAuthenticator.java](extensions-core/druid-basic-security/src/main/java/org/apache/druid/security/basic/authentication/BasicHTTPAuthenticator.java)
- [extensions-core/druid-basic-security/src/main/java/org/apache/druid/security/basic/authentication/BasicHTTPEscalator.java](extensions-core/druid-basic-security/src/main/java/org/apache/druid/security/basic/authentication/BasicHTTPEscalator.java)
- [extensions-core/druid-basic-security/src/main/java/org/apache/druid/security/basic/authentication/LdapUserPrincipal.java](extensions-core/druid-basic-security/src/main/java/org/apache/druid/security/basic/authentication/LdapUserPrincipal.java)
- [extensions-core/druid-basic-security/src/main/java/org/apache/druid/security/basic/authentication/db/cache/CoordinatorPollingBasicAuthenticatorCacheManager.java](extensions-core/druid-basic-security/src/main/java/org/apache/druid/security/basic/authentication/db/cache/CoordinatorPollingBasicAuthenticatorCacheManager.java)
- [extensions-core/druid-basic-security/src/main/java/org/apache/druid/security/basic/authentication/db/updater/CoordinatorBasicAuthenticatorMetadataStorageUpdater.java](extensions-core/druid-basic-security/src/main/java/org/apache/druid/security/basic/authentication/db/updater/CoordinatorBasicAuthenticatorMetadataStorageUpdater.java)
- [extensions-core/druid-basic-security/src/main/java/org/apache/druid/security/basic/authentication/entity/BasicAuthenticatorCredentials.java](extensions-core/druid-basic-security/src/main/java/org/apache/druid/security/basic/authentication/entity/BasicAuthenticatorCredentials.java)
- [extensions-core/druid-basic-security/src/main/java/org/apache/druid/security/basic/authentication/validator/LDAPCredentialsValidator.java](extensions-core/druid-basic-security/src/main/java/org/apache/druid/security/basic/authentication/validator/LDAPCredentialsValidator.java)
- [extensions-core/druid-basic-security/src/main/java/org/apache/druid/security/basic/authentication/validator/MetadataStoreCredentialsValidator.java](extensions-core/druid-basic-security/src/main/java/org/apache/druid/security/basic/authentication/validator/MetadataStoreCredentialsValidator.java)
- [extensions-core/druid-basic-security/src/main/java/org/apache/druid/security/basic/authentication/validator/PasswordHashGenerator.java](extensions-core/druid-basic-security/src/main/java/org/apache/druid/security/basic/authentication/validator/PasswordHashGenerator.java)
- [extensions-core/druid-basic-security/src/main/java/org/apache/druid/security/basic/authorization/ReadOnlyAuthorizer.java](extensions-core/druid-basic-security/src/main/java/org/apache/druid/security/basic/authorization/ReadOnlyAuthorizer.java)
- [extensions-core/druid-basic-security/src/main/java/org/apache/druid/security/basic/authorization/db/cache/CoordinatorPollingBasicAuthorizerCacheManager.java](extensions-core/druid-basic-security/src/main/java/org/apache/druid/security/basic/authorization/db/cache/CoordinatorPollingBasicAuthorizerCacheManager.java)
- [extensions-core/druid-basic-security/src/main/java/org/apache/druid/security/basic/authorization/db/updater/CoordinatorBasicAuthorizerMetadataStorageUpdater.java](extensions-core/druid-basic-security/src/main/java/org/apache/druid/security/basic/authorization/db/updater/CoordinatorBasicAuthorizerMetadataStorageUpdater.java)
- [extensions-core/druid-basic-security/src/test/java/org/apache/druid/security/BasicAuthUtilsTest.java](extensions-core/druid-basic-security/src/test/java/org/apache/druid/security/BasicAuthUtilsTest.java)
- [extensions-core/druid-basic-security/src/test/java/org/apache/druid/security/authentication/BasicHTTPAuthenticatorTest.java](extensions-core/druid-basic-security/src/test/java/org/apache/druid/security/authentication/BasicHTTPAuthenticatorTest.java)
- [extensions-core/druid-basic-security/src/test/java/org/apache/druid/security/authentication/CoordinatorBasicAuthenticatorMetadataStorageUpdaterTest.java](extensions-core/druid-basic-security/src/test/java/org/apache/druid/security/authentication/CoordinatorBasicAuthenticatorMetadataStorageUpdaterTest.java)
- [extensions-core/druid-basic-security/src/test/java/org/apache/druid/security/authentication/CoordinatorBasicAuthenticatorResourceTest.java](extensions-core/druid-basic-security/src/test/java/org/apache/druid/security/authentication/CoordinatorBasicAuthenticatorResourceTest.java)
- [extensions-core/druid-basic-security/src/test/java/org/apache/druid/security/authentication/validator/LDAPCredentialsValidatorTest.java](extensions-core/druid-basic-security/src/test/java/org/apache/druid/security/authentication/validator/LDAPCredentialsValidatorTest.java)
- [extensions-core/druid-basic-security/src/test/java/org/apache/druid/security/authorization/ReadOnlyAuthorizerTest.java](extensions-core/druid-basic-security/src/test/java/org/apache/druid/security/authorization/ReadOnlyAuthorizerTest.java)
- [extensions-core/druid-basic-security/src/test/java/org/apache/druid/security/basic/authentication/LdapUserPrincipalTest.java](extensions-core/druid-basic-security/src/test/java/org/apache/druid/security/basic/authentication/LdapUserPrincipalTest.java)
- [extensions-core/druid-basic-security/src/test/java/org/apache/druid/security/basic/authentication/db/cache/CoordinatorPollingBasicAuthenticatorCacheManagerTest.java](extensions-core/druid-basic-security/src/test/java/org/apache/druid/security/basic/authentication/db/cache/CoordinatorPollingBasicAuthenticatorCacheManagerTest.java)
- [extensions-core/druid-basic-security/src/test/java/org/apache/druid/security/basic/authentication/validator/MetadataStoreCredentialsValidatorTest.java](extensions-core/druid-basic-security/src/test/java/org/apache/druid/security/basic/authentication/validator/MetadataStoreCredentialsValidatorTest.java)
- [extensions-core/druid-basic-security/src/test/java/org/apache/druid/security/basic/authentication/validator/PasswordHashGeneratorTest.java](extensions-core/druid-basic-security/src/test/java/org/apache/druid/security/basic/authentication/validator/PasswordHashGeneratorTest.java)
- [extensions-core/druid-basic-security/src/test/java/org/apache/druid/security/basic/authorization/db/cache/CoordinatorPollingBasicAuthorizerCacheManagerTest.java](extensions-core/druid-basic-security/src/test/java/org/apache/druid/security/basic/authorization/db/cache/CoordinatorPollingBasicAuthorizerCacheManagerTest.java)
- [extensions-core/druid-kerberos/src/main/java/org/apache/druid/security/kerberos/KerberosHttpClient.java](extensions-core/druid-kerberos/src/main/java/org/apache/druid/security/kerberos/KerberosHttpClient.java)
- [extensions-core/histogram/src/main/java/org/apache/druid/query/aggregation/histogram/ApproximateHistogram.java](extensions-core/histogram/src/main/java/org/apache/druid/query/aggregation/histogram/ApproximateHistogram.java)
- [licenses/src/esapi.BSD3](licenses/src/esapi.BSD3)
- [processing/src/main/java/org/apache/druid/query/aggregation/Histogram.java](processing/src/main/java/org/apache/druid/query/aggregation/Histogram.java)
- [processing/src/main/java/org/apache/druid/query/extraction/BucketExtractionFn.java](processing/src/main/java/org/apache/druid/query/extraction/BucketExtractionFn.java)
- [processing/src/main/java/org/apache/druid/segment/incremental/SpatialDimensionRowTransformer.java](processing/src/main/java/org/apache/druid/segment/incremental/SpatialDimensionRowTransformer.java)
- [server/src/main/java/org/apache/druid/guice/DefaultServerHolderModule.java](server/src/main/java/org/apache/druid/guice/DefaultServerHolderModule.java)
- [server/src/main/java/org/apache/druid/rpc/guice/ServiceClientModule.java](server/src/main/java/org/apache/druid/rpc/guice/ServiceClientModule.java)
- [server/src/main/java/org/apache/druid/segment/realtime/ChatHandlerResource.java](server/src/main/java/org/apache/druid/segment/realtime/ChatHandlerResource.java)
- [server/src/main/java/org/apache/druid/server/initialization/ServerConfig.java](server/src/main/java/org/apache/druid/server/initialization/ServerConfig.java)
- [server/src/main/java/org/apache/druid/server/initialization/TLSServerConfig.java](server/src/main/java/org/apache/druid/server/initialization/TLSServerConfig.java)
- [server/src/main/java/org/apache/druid/server/initialization/jetty/CliIndexerServerModule.java](server/src/main/java/org/apache/druid/server/initialization/jetty/CliIndexerServerModule.java)
- [server/src/main/java/org/apache/druid/server/initialization/jetty/JettyServerModule.java](server/src/main/java/org/apache/druid/server/initialization/jetty/JettyServerModule.java)
- [server/src/main/java/org/apache/druid/server/initialization/jetty/StandardResponseHeaderFilterHolder.java](server/src/main/java/org/apache/druid/server/initialization/jetty/StandardResponseHeaderFilterHolder.java)
- [server/src/main/java/org/apache/druid/server/metrics/MonitorsConfig.java](server/src/main/java/org/apache/druid/server/metrics/MonitorsConfig.java)
- [server/src/main/java/org/apache/druid/server/security/AuthorizationUtils.java](server/src/main/java/org/apache/druid/server/security/AuthorizationUtils.java)
- [server/src/main/java/org/apache/druid/server/security/CustomCheckX509TrustManager.java](server/src/main/java/org/apache/druid/server/security/CustomCheckX509TrustManager.java)
- [server/src/test/java/org/apache/druid/guice/DefaultServerHolderModuleTest.java](server/src/test/java/org/apache/druid/guice/DefaultServerHolderModuleTest.java)
- [server/src/test/java/org/apache/druid/initialization/ServerConfigTest.java](server/src/test/java/org/apache/druid/initialization/ServerConfigTest.java)
- [server/src/test/java/org/apache/druid/rpc/guice/ServiceClientModuleTest.java](server/src/test/java/org/apache/druid/rpc/guice/ServiceClientModuleTest.java)
- [server/src/test/java/org/apache/druid/server/initialization/JettyCertRenewTest.java](server/src/test/java/org/apache/druid/server/initialization/JettyCertRenewTest.java)
- [server/src/test/java/org/apache/druid/server/initialization/JettyTest.java](server/src/test/java/org/apache/druid/server/initialization/JettyTest.java)
- [server/src/test/java/org/apache/druid/server/initialization/JettyWithResponseFilterEnabledTest.java](server/src/test/java/org/apache/druid/server/initialization/JettyWithResponseFilterEnabledTest.java)
- [server/src/test/java/org/apache/druid/server/initialization/jetty/JettyServerModuleTest.java](server/src/test/java/org/apache/druid/server/initialization/jetty/JettyServerModuleTest.java)
- [server/src/test/java/org/apache/druid/server/security/AuthorizationUtilsTest.java](server/src/test/java/org/apache/druid/server/security/AuthorizationUtilsTest.java)
- [server/src/test/resources/server-new.jks](server/src/test/resources/server-new.jks)
- [server/src/test/resources/truststore-new.jks](server/src/test/resources/truststore-new.jks)
- [sql/src/main/java/org/apache/druid/sql/calcite/schema/InformationSchema.java](sql/src/main/java/org/apache/druid/sql/calcite/schema/InformationSchema.java)
- [website/script/link-lint.js](website/script/link-lint.js)

</details>



Apache Druid provides a robust security framework for protecting data and system resources. By default, security features are disabled to simplify initial deployment, but must be configured for production environments [docs/operations/security-overview.md:29-30](). The security model is built around three core pillars: **Authentication** (identifying who the user is), **Authorization** (determining what they can do), and **Encryption** (protecting data in transit via TLS) [docs/operations/security-overview.md:29-30]().

## Authentication and Authorization Model

Druid's security model is centered on **Resources** and **Actions** [docs/operations/security-user-auth.md:28-30]().

### Core Entities

| Entity | Description | Examples |
| :--- | :--- | :--- |
| **Resource** | The object being accessed or modified [docs/operations/security-user-auth.md:30-31](). | `DATASOURCE`, `CONFIG`, `STATE`, `EXTERNAL`, `SYSTEM_TABLE` [docs/operations/security-user-auth.md:34-41](). |
| **Action** | The operation being performed [docs/operations/security-user-auth.md:31-32](). | `READ`, `WRITE` [docs/operations/security-user-auth.md:46-50](). |
| **ResourceAction** | A combination of a Resource and an Action [server/src/main/java/org/apache/druid/server/security/AuthorizationUtils.java:60-62](). | `(DATASOURCE, "wikipedia", READ)` |

### Resource Types
* **DATASOURCE**: Individual Druid tables. `WRITE` permission here is highly privileged as it allows modifying data and accessing ingestion tasks [docs/operations/security-user-auth.md:36-36](), [docs/operations/security-overview.md:52-54]().
* **CONFIG**: Configuration endpoints for Coordinators, Overlords, and MiddleManagers. Includes "security" resource name for basic-security management [docs/operations/security-user-auth.md:84-103]().
* **STATE**: Cluster-wide state, such as server lists, segment availability, and task status [docs/operations/security-user-auth.md:111-139]().
* **EXTERNAL**: Data accessed via external providers like the `EXTERN` function [docs/operations/security-user-auth.md:104-109]().
* **SYSTEM_TABLE**: Tables in the `sys` schema (e.g., `sys.segments`). Enforced when `druid.sql.planner.authorizeSystemTablesDirectly` is enabled [docs/operations/security-user-auth.md:140-141]().

**Sources:** [docs/operations/security-user-auth.md:28-141](), [docs/operations/security-overview.md:52-56]()

---

## Basic Security Extension

The `druid-basic-security` extension provides a built-in implementation for Role-Based Access Control (RBAC) and HTTP Basic Authentication [docs/development/extensions-core/druid-basic-security.md:26-30]().

### Components
1.  **Authenticator**: Supports HTTP Basic auth using either the Druid metadata store or LDAP [docs/development/extensions-core/druid-basic-security.md:28-28]().
2.  **Authorizer**: Implements RBAC for users and groups stored in the metadata store or LDAP [docs/development/extensions-core/druid-basic-security.md:30-30]().
3.  **Escalator**: Defines how internal Druid processes authenticate with each other [docs/development/extensions-core/druid-basic-security.md:29-29]().

### Data Flow: Authentication & Authorization
The following diagram illustrates how a request is intercepted and validated using `Authenticator` and `Authorizer` implementations.

**Security Validation Flow**
```mermaid
graph TD
    subgraph "HTTP_Request_Processing"
    A["HttpServletRequest"] --> B["AuthenticatorChain"]
    B --> C["BasicHTTPAuthenticator"]
    C --> D{"Credentials_Valid?"}
    D -- "Yes" --> E["AuthenticationResult (Identity, AuthorizerName)"]
    D -- "No" --> F["401 Unauthorized"]
    E --> G["AuthorizationUtils.authorizeResourceAction"]
    G --> H["AuthorizerMapper.getAuthorizer(name)"]
    H --> I["Authorizer.authorize(AuthenticationResult, Resource, Action)"]
    I --> J{"Access_Granted?"}
    J -- "Yes" --> K["Execute Request"]
    J -- "No" --> L["403 Forbidden"]
    end
```
**Sources:** [server/src/main/java/org/apache/druid/server/security/AuthorizationUtils.java:64-75](), [extensions-core/druid-basic-security/src/main/java/org/apache/druid/security/basic/authentication/db/cache/CoordinatorPollingBasicAuthenticatorCacheManager.java:46-49](), [docs/development/extensions-core/druid-basic-security.md:81-111]()

---

## Row-Level Security via AuthorizationUtils

Druid supports row-level security and fine-grained access control through the `AuthorizationUtils` class and `Policy` objects [server/src/main/java/org/apache/druid/server/security/AuthorizationUtils.java:47-48]().

### Key Functions
*   **`authorizeResourceAction`**: Performs a check on a single `ResourceAction` for a given request [server/src/main/java/org/apache/druid/server/security/AuthorizationUtils.java:64-75]().
*   **`authorizeAllResourceActions`**: Used when a query touches multiple resources (e.g., a join query across multiple datasources) [server/src/main/java/org/apache/druid/server/security/AuthorizationUtils.java:179-184]().
*   **`authenticationResultFromRequest`**: Extracts the `AuthenticationResult` from the `HttpServletRequest` attribute `AuthConfig.DRUID_AUTHENTICATION_RESULT` [server/src/main/java/org/apache/druid/server/security/AuthorizationUtils.java:104-115]().

### Implementation Detail: Policy Enforcement
When an `Authorizer` returns an `AuthorizationResult`, it may include `Policy` restrictions [server/src/main/java/org/apache/druid/server/security/AuthorizationUtils.java:62-64](). These policies (such as those applicable to `DATASOURCE` types) allow the query engine to restrict data access at a granular level [server/src/main/java/org/apache/druid/server/security/AuthorizationUtils.java:49-51]().

**Code Entity Mapping**
```mermaid
graph LR
    subgraph "org.apache.druid.server.security"
    AU["AuthorizationUtils"] -- "calls" --> AM["AuthorizerMapper"]
    AM -- "manages" --> AZ["Authorizer (Interface)"]
    AU -- "returns" --> AR["AuthorizationResult"]
    AR -- "contains" --> P["Policy (Optional)"]
    end

    subgraph "Query Plan & Execution"
    IS["InformationSchema"] -- "uses" --> AU
    AU -- "filters" --> DS["Datasources/Tables"]
    end
```
**Sources:** [server/src/main/java/org/apache/druid/server/security/AuthorizationUtils.java:47-133](), [sql/src/main/java/org/apache/druid/sql/calcite/schema/InformationSchema.java:159-163]()

---

## LDAP Integration

LDAP is integrated via the `LDAPCredentialsValidator` within the basic security extension [extensions-core/druid-basic-security/src/main/java/org/apache/druid/security/basic/authentication/validator/LDAPCredentialsValidator.java:56-57]().

### Credential Validation Process
1.  **Cache Lookup**: Druid first checks a local `LruBlockCache` for the user principal [extensions-core/druid-basic-security/src/main/java/org/apache/druid/security/basic/authentication/validator/LDAPCredentialsValidator.java:162-162]().
2.  **Bind & Search**: If not cached, it performs an LDAP bind using configured `bindUser` and `bindPassword` [extensions-core/druid-basic-security/src/main/java/org/apache/druid/security/basic/authentication/validator/LDAPCredentialsValidator.java:118-121]().
3.  **User Authentication**: It then attempts to bind to the LDAP server using the specific user's DN and password [extensions-core/druid-basic-security/src/main/java/org/apache/druid/security/basic/authentication/validator/LDAPCredentialsValidator.java:124-130]().

**Sources:** [extensions-core/druid-basic-security/src/main/java/org/apache/druid/security/basic/authentication/validator/LDAPCredentialsValidator.java:56-172](), [docs/development/extensions-core/druid-basic-security.md:84-84]()

---

## TLS Configuration

TLS encrypts traffic between external clients and Druid, as well as internal communication between Druid services [docs/operations/security-overview.md:57-59]().

### Jetty Server Configuration
Druid uses Jetty as its embedded web server [server/src/main/java/org/apache/druid/server/initialization/jetty/JettyServerModule.java:143-151](). The `TLSServerConfig` class encapsulates properties for keystores, truststores, and cipher suites [server/src/main/java/org/apache/druid/server/initialization/TLSServerConfig.java]().

| Property | Description |
| :--- | :--- |
| `druid.enableTlsPort` | Enables the HTTPS connector [docs/operations/security-overview.md:95-95](). |
| `druid.server.https.keyStorePath` | Path to the TLS/SSL Key store [docs/operations/tls-support.md:48-48](). |
| `druid.server.https.reloadSslContext` | Enables dynamic reloading of SSL context when keystores change [docs/operations/tls-support.md:52-52](). |
| `druid.server.https.requireClientCertificate` | Enforces mutual TLS (mTLS) by requiring client certificates [docs/operations/tls-support.md:60-60](). |

### Internal Communication
To secure internal traffic, the `simple-client-sslcontext` extension must be loaded [docs/operations/security-overview.md:103-103](). Druid's `JettyServerModule` provides the `SslContextFactory` used to initialize the `ServerConnector` with HTTPS support [server/src/main/java/org/apache/druid/server/initialization/jetty/JettyServerModule.java:157-160]().

**TLS Component Interaction**
```mermaid
graph TD
    subgraph "org.eclipse.jetty.server"
    S["Server"] --> SC["ServerConnector"]
    SC --> SCF["SslContextFactory.Server"]
    end

    subgraph "org.apache.druid.server.initialization"
    JSM["JettyServerModule"] -- "provides" --> S
    JSM -- "configures" --> SCF
    TSC["TLSServerConfig"] -- "injects" --> JSM
    end

    subgraph "Security Entities"
    TCC["TLSCertificateChecker"] -- "validates" --> SCF
    CX["CustomCheckX509TrustManager"] -- "used by" --> SCF
    end
```
**Sources:** [server/src/main/java/org/apache/druid/server/initialization/jetty/JettyServerModule.java:141-160](), [docs/operations/tls-support.md:24-80](), [server/src/main/java/org/apache/druid/server/initialization/ServerConfig.java:200-205]()

---

## State Synchronization

For basic security, non-coordinator services poll the Coordinator to keep their local authentication and authorization caches up to date [extensions-core/druid-basic-security/src/main/java/org/apache/druid/security/basic/authentication/db/cache/CoordinatorPollingBasicAuthenticatorCacheManager.java:68-69]().

*   **Polling**: Services poll the Coordinator at a period defined by `druid.auth.basic.common.pollingPeriod` [docs/development/extensions-core/druid-basic-security.md:56-60]().
*   **Notifications**: If `enableCacheNotifications` is true, the Coordinator proactively notifies processes of changes [docs/development/extensions-core/druid-basic-security.md:129-133]().
*   **Disk Spilling**: Caches can be persisted to disk in a `cacheDirectory` to survive restarts when the Coordinator is unavailable [docs/development/extensions-core/druid-basic-security.md:74-78]().

**Sources:** [extensions-core/druid-basic-security/src/main/java/org/apache/druid/security/basic/authentication/db/cache/CoordinatorPollingBasicAuthenticatorCacheManager.java:108-136](), [docs/development/extensions-core/druid-basic-security.md:54-80]()

---

# Page: Extensions

# Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/pom.xml](benchmarks/pom.xml)
- [cloud/aws-common/pom.xml](cloud/aws-common/pom.xml)
- [cloud/aws-common/src/main/java/org/apache/druid/common/aws/AWSClientConfig.java](cloud/aws-common/src/main/java/org/apache/druid/common/aws/AWSClientConfig.java)
- [cloud/aws-common/src/main/java/org/apache/druid/common/aws/AWSClientUtil.java](cloud/aws-common/src/main/java/org/apache/druid/common/aws/AWSClientUtil.java)
- [cloud/aws-common/src/test/java/org/apache/druid/common/aws/AWSClientConfigTest.java](cloud/aws-common/src/test/java/org/apache/druid/common/aws/AWSClientConfigTest.java)
- [cloud/aws-common/src/test/java/org/apache/druid/common/aws/AWSClientUtilTest.java](cloud/aws-common/src/test/java/org/apache/druid/common/aws/AWSClientUtilTest.java)
- [cloud/gcp-common/pom.xml](cloud/gcp-common/pom.xml)
- [distribution/pom.xml](distribution/pom.xml)
- [docs/development/extensions-contrib/kafka-emitter.md](docs/development/extensions-contrib/kafka-emitter.md)
- [docs/development/extensions-core/k8s-jobs.md](docs/development/extensions-core/k8s-jobs.md)
- [docs/development/extensions-core/s3.md](docs/development/extensions-core/s3.md)
- [docs/tutorials/tutorial-extern.md](docs/tutorials/tutorial-extern.md)
- [extensions-contrib/aliyun-oss-extensions/src/main/java/org/apache/druid/data/input/aliyun/OssInputSource.java](extensions-contrib/aliyun-oss-extensions/src/main/java/org/apache/druid/data/input/aliyun/OssInputSource.java)
- [extensions-contrib/aliyun-oss-extensions/src/test/java/org/apache/druid/data/input/aliyun/OssInputSourceTest.java](extensions-contrib/aliyun-oss-extensions/src/test/java/org/apache/druid/data/input/aliyun/OssInputSourceTest.java)
- [extensions-contrib/ambari-metrics-emitter/pom.xml](extensions-contrib/ambari-metrics-emitter/pom.xml)
- [extensions-contrib/ambari-metrics-emitter/src/main/java/org/apache/druid/emitter/ambari/metrics/AmbariMetricsEmitter.java](extensions-contrib/ambari-metrics-emitter/src/main/java/org/apache/druid/emitter/ambari/metrics/AmbariMetricsEmitter.java)
- [extensions-contrib/ambari-metrics-emitter/src/test/java/org/apache/druid/emitter/ambari/metrics/AmbariMetricsEmitterTest.java](extensions-contrib/ambari-metrics-emitter/src/test/java/org/apache/druid/emitter/ambari/metrics/AmbariMetricsEmitterTest.java)
- [extensions-contrib/cassandra-storage/pom.xml](extensions-contrib/cassandra-storage/pom.xml)
- [extensions-contrib/cloudfiles-extensions/pom.xml](extensions-contrib/cloudfiles-extensions/pom.xml)
- [extensions-contrib/distinctcount/pom.xml](extensions-contrib/distinctcount/pom.xml)
- [extensions-contrib/dropwizard-emitter/src/main/java/org/apache/druid/emitter/dropwizard/DropwizardEmitter.java](extensions-contrib/dropwizard-emitter/src/main/java/org/apache/druid/emitter/dropwizard/DropwizardEmitter.java)
- [extensions-contrib/graphite-emitter/pom.xml](extensions-contrib/graphite-emitter/pom.xml)
- [extensions-contrib/graphite-emitter/src/main/java/org/apache/druid/emitter/graphite/GraphiteEmitter.java](extensions-contrib/graphite-emitter/src/main/java/org/apache/druid/emitter/graphite/GraphiteEmitter.java)
- [extensions-contrib/influx-extensions/pom.xml](extensions-contrib/influx-extensions/pom.xml)
- [extensions-contrib/kafka-emitter/pom.xml](extensions-contrib/kafka-emitter/pom.xml)
- [extensions-contrib/kafka-emitter/src/main/java/org/apache/druid/emitter/kafka/KafkaEmitter.java](extensions-contrib/kafka-emitter/src/main/java/org/apache/druid/emitter/kafka/KafkaEmitter.java)
- [extensions-contrib/kafka-emitter/src/main/java/org/apache/druid/emitter/kafka/KafkaEmitterConfig.java](extensions-contrib/kafka-emitter/src/main/java/org/apache/druid/emitter/kafka/KafkaEmitterConfig.java)
- [extensions-contrib/kafka-emitter/src/test/java/org/apache/druid/emitter/kafka/KafkaEmitterConfigTest.java](extensions-contrib/kafka-emitter/src/test/java/org/apache/druid/emitter/kafka/KafkaEmitterConfigTest.java)
- [extensions-contrib/kafka-emitter/src/test/java/org/apache/druid/emitter/kafka/KafkaEmitterTest.java](extensions-contrib/kafka-emitter/src/test/java/org/apache/druid/emitter/kafka/KafkaEmitterTest.java)
- [extensions-contrib/moving-average-query/pom.xml](extensions-contrib/moving-average-query/pom.xml)
- [extensions-contrib/statsd-emitter/pom.xml](extensions-contrib/statsd-emitter/pom.xml)
- [extensions-contrib/tdigestsketch/pom.xml](extensions-contrib/tdigestsketch/pom.xml)
- [extensions-contrib/tdigestsketch/src/test/java/org/apache/druid/query/aggregation/tdigestsketch/sql/TDigestSketchSqlAggregatorTest.java](extensions-contrib/tdigestsketch/src/test/java/org/apache/druid/query/aggregation/tdigestsketch/sql/TDigestSketchSqlAggregatorTest.java)
- [extensions-contrib/thrift-extensions/pom.xml](extensions-contrib/thrift-extensions/pom.xml)
- [extensions-core/avro-extensions/pom.xml](extensions-core/avro-extensions/pom.xml)
- [extensions-core/avro-extensions/src/main/java/org/apache/druid/data/input/avro/AvroFlattenerMaker.java](extensions-core/avro-extensions/src/main/java/org/apache/druid/data/input/avro/AvroFlattenerMaker.java)
- [extensions-core/avro-extensions/src/main/java/org/apache/druid/data/input/avro/AvroOCFInputFormat.java](extensions-core/avro-extensions/src/main/java/org/apache/druid/data/input/avro/AvroOCFInputFormat.java)
- [extensions-core/avro-extensions/src/main/java/org/apache/druid/data/input/avro/AvroOCFReader.java](extensions-core/avro-extensions/src/main/java/org/apache/druid/data/input/avro/AvroOCFReader.java)
- [extensions-core/avro-extensions/src/main/java/org/apache/druid/data/input/avro/AvroStreamInputFormat.java](extensions-core/avro-extensions/src/main/java/org/apache/druid/data/input/avro/AvroStreamInputFormat.java)
- [extensions-core/avro-extensions/src/main/java/org/apache/druid/data/input/avro/AvroStreamReader.java](extensions-core/avro-extensions/src/main/java/org/apache/druid/data/input/avro/AvroStreamReader.java)
- [extensions-core/avro-extensions/src/main/java/org/apache/druid/data/input/avro/GenericAvroJsonProvider.java](extensions-core/avro-extensions/src/main/java/org/apache/druid/data/input/avro/GenericAvroJsonProvider.java)
- [extensions-core/avro-extensions/src/test/avro/some-datum.avsc](extensions-core/avro-extensions/src/test/avro/some-datum.avsc)
- [extensions-core/avro-extensions/src/test/java/org/apache/druid/data/input/AvroStreamInputFormatTest.java](extensions-core/avro-extensions/src/test/java/org/apache/druid/data/input/AvroStreamInputFormatTest.java)
- [extensions-core/avro-extensions/src/test/java/org/apache/druid/data/input/avro/AvroFlattenerMakerTest.java](extensions-core/avro-extensions/src/test/java/org/apache/druid/data/input/avro/AvroFlattenerMakerTest.java)
- [extensions-core/avro-extensions/src/test/java/org/apache/druid/data/input/avro/AvroOCFInputFormatTest.java](extensions-core/avro-extensions/src/test/java/org/apache/druid/data/input/avro/AvroOCFInputFormatTest.java)
- [extensions-core/azure-extensions/src/main/java/org/apache/druid/data/input/azure/AzureInputSource.java](extensions-core/azure-extensions/src/main/java/org/apache/druid/data/input/azure/AzureInputSource.java)
- [extensions-core/azure-extensions/src/test/java/org/apache/druid/data/input/azure/AzureInputSourceTest.java](extensions-core/azure-extensions/src/test/java/org/apache/druid/data/input/azure/AzureInputSourceTest.java)
- [extensions-core/datasketches/pom.xml](extensions-core/datasketches/pom.xml)
- [extensions-core/datasketches/src/test/java/org/apache/druid/query/aggregation/datasketches/hll/sql/HllSketchSqlAggregatorTest.java](extensions-core/datasketches/src/test/java/org/apache/druid/query/aggregation/datasketches/hll/sql/HllSketchSqlAggregatorTest.java)
- [extensions-core/datasketches/src/test/java/org/apache/druid/query/aggregation/datasketches/quantiles/sql/DoublesSketchSqlAggregatorTest.java](extensions-core/datasketches/src/test/java/org/apache/druid/query/aggregation/datasketches/quantiles/sql/DoublesSketchSqlAggregatorTest.java)
- [extensions-core/datasketches/src/test/java/org/apache/druid/query/aggregation/datasketches/theta/sql/ThetaSketchSqlAggregatorTest.java](extensions-core/datasketches/src/test/java/org/apache/druid/query/aggregation/datasketches/theta/sql/ThetaSketchSqlAggregatorTest.java)
- [extensions-core/druid-bloom-filter/pom.xml](extensions-core/druid-bloom-filter/pom.xml)
- [extensions-core/druid-bloom-filter/src/test/java/org/apache/druid/query/aggregation/bloom/sql/BloomFilterSqlAggregatorTest.java](extensions-core/druid-bloom-filter/src/test/java/org/apache/druid/query/aggregation/bloom/sql/BloomFilterSqlAggregatorTest.java)
- [extensions-core/druid-bloom-filter/src/test/java/org/apache/druid/query/filter/sql/BloomDimFilterSqlTest.java](extensions-core/druid-bloom-filter/src/test/java/org/apache/druid/query/filter/sql/BloomDimFilterSqlTest.java)
- [extensions-core/druid-kerberos/pom.xml](extensions-core/druid-kerberos/pom.xml)
- [extensions-core/ec2-extensions/pom.xml](extensions-core/ec2-extensions/pom.xml)
- [extensions-core/google-extensions/pom.xml](extensions-core/google-extensions/pom.xml)
- [extensions-core/google-extensions/src/main/java/org/apache/druid/data/input/google/GoogleCloudStorageInputSource.java](extensions-core/google-extensions/src/main/java/org/apache/druid/data/input/google/GoogleCloudStorageInputSource.java)
- [extensions-core/google-extensions/src/test/java/org/apache/druid/data/input/google/GoogleCloudStorageInputSourceTest.java](extensions-core/google-extensions/src/test/java/org/apache/druid/data/input/google/GoogleCloudStorageInputSourceTest.java)
- [extensions-core/hdfs-storage/pom.xml](extensions-core/hdfs-storage/pom.xml)
- [extensions-core/histogram/pom.xml](extensions-core/histogram/pom.xml)
- [extensions-core/histogram/src/test/java/org/apache/druid/query/aggregation/histogram/sql/FixedBucketsHistogramQuantileSqlAggregatorTest.java](extensions-core/histogram/src/test/java/org/apache/druid/query/aggregation/histogram/sql/FixedBucketsHistogramQuantileSqlAggregatorTest.java)
- [extensions-core/histogram/src/test/java/org/apache/druid/query/aggregation/histogram/sql/QuantileSqlAggregatorTest.java](extensions-core/histogram/src/test/java/org/apache/druid/query/aggregation/histogram/sql/QuantileSqlAggregatorTest.java)
- [extensions-core/kafka-extraction-namespace/pom.xml](extensions-core/kafka-extraction-namespace/pom.xml)
- [extensions-core/kafka-indexing-service/pom.xml](extensions-core/kafka-indexing-service/pom.xml)
- [extensions-core/kinesis-indexing-service/pom.xml](extensions-core/kinesis-indexing-service/pom.xml)
- [extensions-core/kubernetes-overlord-extensions/pom.xml](extensions-core/kubernetes-overlord-extensions/pom.xml)
- [extensions-core/kubernetes-overlord-extensions/src/main/java/org/apache/druid/k8s/overlord/KubernetesOverlordModule.java](extensions-core/kubernetes-overlord-extensions/src/main/java/org/apache/druid/k8s/overlord/KubernetesOverlordModule.java)
- [extensions-core/kubernetes-overlord-extensions/src/main/java/org/apache/druid/k8s/overlord/KubernetesPeonLifecycle.java](extensions-core/kubernetes-overlord-extensions/src/main/java/org/apache/druid/k8s/overlord/KubernetesPeonLifecycle.java)
- [extensions-core/kubernetes-overlord-extensions/src/main/java/org/apache/druid/k8s/overlord/KubernetesPeonLifecycleFactory.java](extensions-core/kubernetes-overlord-extensions/src/main/java/org/apache/druid/k8s/overlord/KubernetesPeonLifecycleFactory.java)
- [extensions-core/kubernetes-overlord-extensions/src/main/java/org/apache/druid/k8s/overlord/KubernetesTaskRunner.java](extensions-core/kubernetes-overlord-extensions/src/main/java/org/apache/druid/k8s/overlord/KubernetesTaskRunner.java)
- [extensions-core/kubernetes-overlord-extensions/src/main/java/org/apache/druid/k8s/overlord/KubernetesTaskRunnerConfig.java](extensions-core/kubernetes-overlord-extensions/src/main/java/org/apache/druid/k8s/overlord/KubernetesTaskRunnerConfig.java)
- [extensions-core/kubernetes-overlord-extensions/src/main/java/org/apache/druid/k8s/overlord/KubernetesTaskRunnerEffectiveConfig.java](extensions-core/kubernetes-overlord-extensions/src/main/java/org/apache/druid/k8s/overlord/KubernetesTaskRunnerEffectiveConfig.java)
- [extensions-core/kubernetes-overlord-extensions/src/main/java/org/apache/druid/k8s/overlord/KubernetesTaskRunnerFactory.java](extensions-core/kubernetes-overlord-extensions/src/main/java/org/apache/druid/k8s/overlord/KubernetesTaskRunnerFactory.java)
- [extensions-core/kubernetes-overlord-extensions/src/main/java/org/apache/druid/k8s/overlord/KubernetesTaskRunnerStaticConfig.java](extensions-core/kubernetes-overlord-extensions/src/main/java/org/apache/druid/k8s/overlord/KubernetesTaskRunnerStaticConfig.java)
- [extensions-core/kubernetes-overlord-extensions/src/main/java/org/apache/druid/k8s/overlord/PeonLifecycleFactory.java](extensions-core/kubernetes-overlord-extensions/src/main/java/org/apache/druid/k8s/overlord/PeonLifecycleFactory.java)
- [extensions-core/kubernetes-overlord-extensions/src/main/java/org/apache/druid/k8s/overlord/common/DruidK8sConstants.java](extensions-core/kubernetes-overlord-extensions/src/main/java/org/apache/druid/k8s/overlord/common/DruidK8sConstants.java)
- [extensions-core/kubernetes-overlord-extensions/src/main/java/org/apache/druid/k8s/overlord/common/DruidKubernetesClient.java](extensions-core/kubernetes-overlord-extensions/src/main/java/org/apache/druid/k8s/overlord/common/DruidKubernetesClient.java)
- [extensions-core/kubernetes-overlord-extensions/src/main/java/org/apache/druid/k8s/overlord/common/K8sTaskId.java](extensions-core/kubernetes-overlord-extensions/src/main/java/org/apache/druid/k8s/overlord/common/K8sTaskId.java)
- [extensions-core/kubernetes-overlord-extensions/src/main/java/org/apache/druid/k8s/overlord/common/KubernetesOverlordUtils.java](extensions-core/kubernetes-overlord-extensions/src/main/java/org/apache/druid/k8s/overlord/common/KubernetesOverlordUtils.java)
- [extensions-core/kubernetes-overlord-extensions/src/main/java/org/apache/druid/k8s/overlord/common/KubernetesPeonClient.java](extensions-core/kubernetes-overlord-extensions/src/main/java/org/apache/druid/k8s/overlord/common/KubernetesPeonClient.java)
- [extensions-core/kubernetes-overlord-extensions/src/main/java/org/apache/druid/k8s/overlord/common/KubernetesResourceNotFoundException.java](extensions-core/kubernetes-overlord-extensions/src/main/java/org/apache/druid/k8s/overlord/common/KubernetesResourceNotFoundException.java)
- [extensions-core/kubernetes-overlord-extensions/src/main/java/org/apache/druid/k8s/overlord/common/httpclient/DruidKubernetesHttpClientFactory.java](extensions-core/kubernetes-overlord-extensions/src/main/java/org/apache/druid/k8s/overlord/common/httpclient/DruidKubernetesHttpClientFactory.java)
- [extensions-core/kubernetes-overlord-extensions/src/main/java/org/apache/druid/k8s/overlord/common/httpclient/jdk/DruidKubernetesJdkHttpClientConfig.java](extensions-core/kubernetes-overlord-extensions/src/main/java/org/apache/druid/k8s/overlord/common/httpclient/jdk/DruidKubernetesJdkHttpClientConfig.java)
- [extensions-core/kubernetes-overlord-extensions/src/main/java/org/apache/druid/k8s/overlord/common/httpclient/jdk/DruidKubernetesJdkHttpClientFactory.java](extensions-core/kubernetes-overlord-extensions/src/main/java/org/apache/druid/k8s/overlord/common/httpclient/jdk/DruidKubernetesJdkHttpClientFactory.java)
- [extensions-core/kubernetes-overlord-extensions/src/main/java/org/apache/druid/k8s/overlord/common/httpclient/okhttp/DruidKubernetesOkHttpHttpClientConfig.java](extensions-core/kubernetes-overlord-extensions/src/main/java/org/apache/druid/k8s/overlord/common/httpclient/okhttp/DruidKubernetesOkHttpHttpClientConfig.java)
- [extensions-core/kubernetes-overlord-extensions/src/main/java/org/apache/druid/k8s/overlord/common/httpclient/okhttp/DruidKubernetesOkHttpHttpClientFactory.java](extensions-core/kubernetes-overlord-extensions/src/main/java/org/apache/druid/k8s/overlord/common/httpclient/okhttp/DruidKubernetesOkHttpHttpClientFactory.java)
- [extensions-core/kubernetes-overlord-extensions/src/main/java/org/apache/druid/k8s/overlord/common/httpclient/vertx/DruidKubernetesVertxHttpClientConfig.java](extensions-core/kubernetes-overlord-extensions/src/main/java/org/apache/druid/k8s/overlord/common/httpclient/vertx/DruidKubernetesVertxHttpClientConfig.java)
- [extensions-core/kubernetes-overlord-extensions/src/main/java/org/apache/druid/k8s/overlord/common/httpclient/vertx/DruidKubernetesVertxHttpClientFactory.java](extensions-core/kubernetes-overlord-extensions/src/main/java/org/apache/druid/k8s/overlord/common/httpclient/vertx/DruidKubernetesVertxHttpClientFactory.java)
- [extensions-core/kubernetes-overlord-extensions/src/main/java/org/apache/druid/k8s/overlord/execution/PodTemplateSelectStrategy.java](extensions-core/kubernetes-overlord-extensions/src/main/java/org/apache/druid/k8s/overlord/execution/PodTemplateSelectStrategy.java)
- [extensions-core/kubernetes-overlord-extensions/src/main/java/org/apache/druid/k8s/overlord/execution/SelectorBasedPodTemplateSelectStrategy.java](extensions-core/kubernetes-overlord-extensions/src/main/java/org/apache/druid/k8s/overlord/execution/SelectorBasedPodTemplateSelectStrategy.java)
- [extensions-core/kubernetes-overlord-extensions/src/main/java/org/apache/druid/k8s/overlord/execution/TaskTypePodTemplateSelectStrategy.java](extensions-core/kubernetes-overlord-extensions/src/main/java/org/apache/druid/k8s/overlord/execution/TaskTypePodTemplateSelectStrategy.java)
- [extensions-core/kubernetes-overlord-extensions/src/main/java/org/apache/druid/k8s/overlord/taskadapter/DynamicConfigPodTemplateSelector.java](extensions-core/kubernetes-overlord-extensions/src/main/java/org/apache/druid/k8s/overlord/taskadapter/DynamicConfigPodTemplateSelector.java)
- [extensions-core/kubernetes-overlord-extensions/src/test/java/org/apache/druid/k8s/overlord/KubernetesOverlordModuleTest.java](extensions-core/kubernetes-overlord-extensions/src/test/java/org/apache/druid/k8s/overlord/KubernetesOverlordModuleTest.java)
- [extensions-core/kubernetes-overlord-extensions/src/test/java/org/apache/druid/k8s/overlord/KubernetesPeonLifecycleTest.java](extensions-core/kubernetes-overlord-extensions/src/test/java/org/apache/druid/k8s/overlord/KubernetesPeonLifecycleTest.java)
- [extensions-core/kubernetes-overlord-extensions/src/test/java/org/apache/druid/k8s/overlord/KubernetesTaskRunnerFactoryTest.java](extensions-core/kubernetes-overlord-extensions/src/test/java/org/apache/druid/k8s/overlord/KubernetesTaskRunnerFactoryTest.java)
- [extensions-core/kubernetes-overlord-extensions/src/test/java/org/apache/druid/k8s/overlord/KubernetesTaskRunnerTest.java](extensions-core/kubernetes-overlord-extensions/src/test/java/org/apache/druid/k8s/overlord/KubernetesTaskRunnerTest.java)
- [extensions-core/kubernetes-overlord-extensions/src/test/java/org/apache/druid/k8s/overlord/KubernetesWorkItemTest.java](extensions-core/kubernetes-overlord-extensions/src/test/java/org/apache/druid/k8s/overlord/KubernetesWorkItemTest.java)
- [extensions-core/kubernetes-overlord-extensions/src/test/java/org/apache/druid/k8s/overlord/common/KubernetesOverlordUtilsTest.java](extensions-core/kubernetes-overlord-extensions/src/test/java/org/apache/druid/k8s/overlord/common/KubernetesOverlordUtilsTest.java)
- [extensions-core/kubernetes-overlord-extensions/src/test/java/org/apache/druid/k8s/overlord/common/KubernetesPeonClientTest.java](extensions-core/kubernetes-overlord-extensions/src/test/java/org/apache/druid/k8s/overlord/common/KubernetesPeonClientTest.java)
- [extensions-core/kubernetes-overlord-extensions/src/test/java/org/apache/druid/k8s/overlord/execution/SelectorBasedPodTemplateSelectStrategyTest.java](extensions-core/kubernetes-overlord-extensions/src/test/java/org/apache/druid/k8s/overlord/execution/SelectorBasedPodTemplateSelectStrategyTest.java)
- [extensions-core/kubernetes-overlord-extensions/src/test/java/org/apache/druid/k8s/overlord/taskadapter/DruidPeonClientIntegrationTest.java](extensions-core/kubernetes-overlord-extensions/src/test/java/org/apache/druid/k8s/overlord/taskadapter/DruidPeonClientIntegrationTest.java)
- [extensions-core/kubernetes-overlord-extensions/src/test/java/org/apache/druid/k8s/overlord/taskadapter/DynamicConfigPodTemplateSelectorTest.java](extensions-core/kubernetes-overlord-extensions/src/test/java/org/apache/druid/k8s/overlord/taskadapter/DynamicConfigPodTemplateSelectorTest.java)
- [extensions-core/kubernetes-overlord-extensions/src/test/java/org/apache/druid/k8s/overlord/taskadapter/SingleContainerTaskAdapterTest.java](extensions-core/kubernetes-overlord-extensions/src/test/java/org/apache/druid/k8s/overlord/taskadapter/SingleContainerTaskAdapterTest.java)
- [extensions-core/lookups-cached-global/pom.xml](extensions-core/lookups-cached-global/pom.xml)
- [extensions-core/lookups-cached-single/pom.xml](extensions-core/lookups-cached-single/pom.xml)
- [extensions-core/mysql-metadata-storage/pom.xml](extensions-core/mysql-metadata-storage/pom.xml)
- [extensions-core/orc-extensions/src/main/java/org/apache/druid/data/input/orc/OrcExtensionsModule.java](extensions-core/orc-extensions/src/main/java/org/apache/druid/data/input/orc/OrcExtensionsModule.java)
- [extensions-core/orc-extensions/src/main/java/org/apache/druid/data/input/orc/OrcInputFormat.java](extensions-core/orc-extensions/src/main/java/org/apache/druid/data/input/orc/OrcInputFormat.java)
- [extensions-core/orc-extensions/src/main/java/org/apache/druid/data/input/orc/OrcReader.java](extensions-core/orc-extensions/src/main/java/org/apache/druid/data/input/orc/OrcReader.java)
- [extensions-core/orc-extensions/src/test/java/org/apache/druid/data/input/orc/OrcInputFormatTest.java](extensions-core/orc-extensions/src/test/java/org/apache/druid/data/input/orc/OrcInputFormatTest.java)
- [extensions-core/parquet-extensions/example/flattening/nullable_list.snappy.parquet](extensions-core/parquet-extensions/example/flattening/nullable_list.snappy.parquet)
- [extensions-core/parquet-extensions/src/main/java/org/apache/druid/data/input/parquet/ParquetExtensionsModule.java](extensions-core/parquet-extensions/src/main/java/org/apache/druid/data/input/parquet/ParquetExtensionsModule.java)
- [extensions-core/parquet-extensions/src/main/java/org/apache/druid/data/input/parquet/ParquetInputFormat.java](extensions-core/parquet-extensions/src/main/java/org/apache/druid/data/input/parquet/ParquetInputFormat.java)
- [extensions-core/parquet-extensions/src/main/java/org/apache/druid/data/input/parquet/ParquetReader.java](extensions-core/parquet-extensions/src/main/java/org/apache/druid/data/input/parquet/ParquetReader.java)
- [extensions-core/parquet-extensions/src/test/java/org/apache/druid/data/input/parquet/BaseParquetReaderTest.java](extensions-core/parquet-extensions/src/test/java/org/apache/druid/data/input/parquet/BaseParquetReaderTest.java)
- [extensions-core/parquet-extensions/src/test/java/org/apache/druid/data/input/parquet/FlattenSpecParquetReaderTest.java](extensions-core/parquet-extensions/src/test/java/org/apache/druid/data/input/parquet/FlattenSpecParquetReaderTest.java)
- [extensions-core/postgresql-metadata-storage/pom.xml](extensions-core/postgresql-metadata-storage/pom.xml)
- [extensions-core/protobuf-extensions/pom.xml](extensions-core/protobuf-extensions/pom.xml)
- [extensions-core/protobuf-extensions/src/main/java/org/apache/druid/data/input/protobuf/DescriptorBasedProtobufBytesDecoder.java](extensions-core/protobuf-extensions/src/main/java/org/apache/druid/data/input/protobuf/DescriptorBasedProtobufBytesDecoder.java)
- [extensions-core/protobuf-extensions/src/main/java/org/apache/druid/data/input/protobuf/FileBasedProtobufBytesDecoder.java](extensions-core/protobuf-extensions/src/main/java/org/apache/druid/data/input/protobuf/FileBasedProtobufBytesDecoder.java)
- [extensions-core/protobuf-extensions/src/main/java/org/apache/druid/data/input/protobuf/InlineDescriptorProtobufBytesDecoder.java](extensions-core/protobuf-extensions/src/main/java/org/apache/druid/data/input/protobuf/InlineDescriptorProtobufBytesDecoder.java)
- [extensions-core/protobuf-extensions/src/main/java/org/apache/druid/data/input/protobuf/ProtobufBytesDecoder.java](extensions-core/protobuf-extensions/src/main/java/org/apache/druid/data/input/protobuf/ProtobufBytesDecoder.java)
- [extensions-core/protobuf-extensions/src/main/java/org/apache/druid/data/input/protobuf/ProtobufConverter.java](extensions-core/protobuf-extensions/src/main/java/org/apache/druid/data/input/protobuf/ProtobufConverter.java)
- [extensions-core/protobuf-extensions/src/main/java/org/apache/druid/data/input/protobuf/ProtobufFlattenerMaker.java](extensions-core/protobuf-extensions/src/main/java/org/apache/druid/data/input/protobuf/ProtobufFlattenerMaker.java)
- [extensions-core/protobuf-extensions/src/main/java/org/apache/druid/data/input/protobuf/ProtobufInputFormat.java](extensions-core/protobuf-extensions/src/main/java/org/apache/druid/data/input/protobuf/ProtobufInputFormat.java)
- [extensions-core/protobuf-extensions/src/main/java/org/apache/druid/data/input/protobuf/ProtobufInputRowSchema.java](extensions-core/protobuf-extensions/src/main/java/org/apache/druid/data/input/protobuf/ProtobufInputRowSchema.java)
- [extensions-core/protobuf-extensions/src/main/java/org/apache/druid/data/input/protobuf/ProtobufJsonProvider.java](extensions-core/protobuf-extensions/src/main/java/org/apache/druid/data/input/protobuf/ProtobufJsonProvider.java)
- [extensions-core/protobuf-extensions/src/main/java/org/apache/druid/data/input/protobuf/ProtobufReader.java](extensions-core/protobuf-extensions/src/main/java/org/apache/druid/data/input/protobuf/ProtobufReader.java)
- [extensions-core/protobuf-extensions/src/main/java/org/apache/druid/data/input/protobuf/SchemaRegistryBasedProtobufBytesDecoder.java](extensions-core/protobuf-extensions/src/main/java/org/apache/druid/data/input/protobuf/SchemaRegistryBasedProtobufBytesDecoder.java)
- [extensions-core/protobuf-extensions/src/test/java/org/apache/druid/data/input/protobuf/FileBasedProtobufBytesDecoderTest.java](extensions-core/protobuf-extensions/src/test/java/org/apache/druid/data/input/protobuf/FileBasedProtobufBytesDecoderTest.java)
- [extensions-core/protobuf-extensions/src/test/java/org/apache/druid/data/input/protobuf/InlineDescriptorProtobufBytesDecoderTest.java](extensions-core/protobuf-extensions/src/test/java/org/apache/druid/data/input/protobuf/InlineDescriptorProtobufBytesDecoderTest.java)
- [extensions-core/protobuf-extensions/src/test/java/org/apache/druid/data/input/protobuf/ProtobufInputFormatTest.java](extensions-core/protobuf-extensions/src/test/java/org/apache/druid/data/input/protobuf/ProtobufInputFormatTest.java)
- [extensions-core/protobuf-extensions/src/test/java/org/apache/druid/data/input/protobuf/ProtobufReaderTest.java](extensions-core/protobuf-extensions/src/test/java/org/apache/druid/data/input/protobuf/ProtobufReaderTest.java)
- [extensions-core/protobuf-extensions/src/test/java/org/apache/druid/data/input/protobuf/SchemaRegistryBasedProtobufBytesDecoderTest.java](extensions-core/protobuf-extensions/src/test/java/org/apache/druid/data/input/protobuf/SchemaRegistryBasedProtobufBytesDecoderTest.java)
- [extensions-core/s3-extensions/pom.xml](extensions-core/s3-extensions/pom.xml)
- [extensions-core/s3-extensions/src/main/java/org/apache/druid/data/input/s3/S3InputSource.java](extensions-core/s3-extensions/src/main/java/org/apache/druid/data/input/s3/S3InputSource.java)
- [extensions-core/s3-extensions/src/main/java/org/apache/druid/storage/s3/S3DataSegmentKiller.java](extensions-core/s3-extensions/src/main/java/org/apache/druid/storage/s3/S3DataSegmentKiller.java)
- [extensions-core/s3-extensions/src/main/java/org/apache/druid/storage/s3/S3DataSegmentMover.java](extensions-core/s3-extensions/src/main/java/org/apache/druid/storage/s3/S3DataSegmentMover.java)
- [extensions-core/s3-extensions/src/main/java/org/apache/druid/storage/s3/S3DataSegmentPuller.java](extensions-core/s3-extensions/src/main/java/org/apache/druid/storage/s3/S3DataSegmentPuller.java)
- [extensions-core/s3-extensions/src/main/java/org/apache/druid/storage/s3/S3DataSegmentPusher.java](extensions-core/s3-extensions/src/main/java/org/apache/druid/storage/s3/S3DataSegmentPusher.java)
- [extensions-core/s3-extensions/src/main/java/org/apache/druid/storage/s3/S3StorageDruidModule.java](extensions-core/s3-extensions/src/main/java/org/apache/druid/storage/s3/S3StorageDruidModule.java)
- [extensions-core/s3-extensions/src/main/java/org/apache/druid/storage/s3/S3TaskLogs.java](extensions-core/s3-extensions/src/main/java/org/apache/druid/storage/s3/S3TaskLogs.java)
- [extensions-core/s3-extensions/src/main/java/org/apache/druid/storage/s3/S3TaskLogsConfig.java](extensions-core/s3-extensions/src/main/java/org/apache/druid/storage/s3/S3TaskLogsConfig.java)
- [extensions-core/s3-extensions/src/main/java/org/apache/druid/storage/s3/S3Utils.java](extensions-core/s3-extensions/src/main/java/org/apache/druid/storage/s3/S3Utils.java)
- [extensions-core/s3-extensions/src/main/java/org/apache/druid/storage/s3/ServerSideEncryptingAmazonS3.java](extensions-core/s3-extensions/src/main/java/org/apache/druid/storage/s3/ServerSideEncryptingAmazonS3.java)
- [extensions-core/s3-extensions/src/main/java/org/apache/druid/storage/s3/output/S3ExportStorageProvider.java](extensions-core/s3-extensions/src/main/java/org/apache/druid/storage/s3/output/S3ExportStorageProvider.java)
- [extensions-core/s3-extensions/src/test/java/org/apache/druid/data/input/s3/S3InputSourceTest.java](extensions-core/s3-extensions/src/test/java/org/apache/druid/data/input/s3/S3InputSourceTest.java)
- [extensions-core/s3-extensions/src/test/java/org/apache/druid/storage/s3/S3DataSegmentKillerTest.java](extensions-core/s3-extensions/src/test/java/org/apache/druid/storage/s3/S3DataSegmentKillerTest.java)
- [extensions-core/s3-extensions/src/test/java/org/apache/druid/storage/s3/S3DataSegmentMoverTest.java](extensions-core/s3-extensions/src/test/java/org/apache/druid/storage/s3/S3DataSegmentMoverTest.java)
- [extensions-core/s3-extensions/src/test/java/org/apache/druid/storage/s3/S3DataSegmentPullerTest.java](extensions-core/s3-extensions/src/test/java/org/apache/druid/storage/s3/S3DataSegmentPullerTest.java)
- [extensions-core/s3-extensions/src/test/java/org/apache/druid/storage/s3/S3DataSegmentPusherTest.java](extensions-core/s3-extensions/src/test/java/org/apache/druid/storage/s3/S3DataSegmentPusherTest.java)
- [extensions-core/s3-extensions/src/test/java/org/apache/druid/storage/s3/S3TaskLogsTest.java](extensions-core/s3-extensions/src/test/java/org/apache/druid/storage/s3/S3TaskLogsTest.java)
- [extensions-core/s3-extensions/src/test/java/org/apache/druid/storage/s3/S3TestUtils.java](extensions-core/s3-extensions/src/test/java/org/apache/druid/storage/s3/S3TestUtils.java)
- [extensions-core/s3-extensions/src/test/java/org/apache/druid/storage/s3/S3UtilsTest.java](extensions-core/s3-extensions/src/test/java/org/apache/druid/storage/s3/S3UtilsTest.java)
- [extensions-core/s3-extensions/src/test/java/org/apache/druid/storage/s3/output/S3ExportStorageProviderTest.java](extensions-core/s3-extensions/src/test/java/org/apache/druid/storage/s3/output/S3ExportStorageProviderTest.java)
- [extensions-core/stats/src/test/java/org/apache/druid/query/aggregation/variance/sql/VarianceSqlAggregatorTest.java](extensions-core/stats/src/test/java/org/apache/druid/query/aggregation/variance/sql/VarianceSqlAggregatorTest.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskRunnerUtils.java](indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskRunnerUtils.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/overlord/TaskRunnerUtilsTest.java](indexing-service/src/test/java/org/apache/druid/indexing/overlord/TaskRunnerUtilsTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/scheduledbatch/QuartzCronSchedulerConfigTest.java](indexing-service/src/test/java/org/apache/druid/indexing/scheduledbatch/QuartzCronSchedulerConfigTest.java)
- [processing/src/main/java/org/apache/druid/java/util/emitter/service/SegmentMetadataEvent.java](processing/src/main/java/org/apache/druid/java/util/emitter/service/SegmentMetadataEvent.java)
- [processing/src/main/java/org/apache/druid/utils/DynamicConfigProviderUtils.java](processing/src/main/java/org/apache/druid/utils/DynamicConfigProviderUtils.java)
- [processing/src/test/java/org/apache/druid/java/util/emitter/service/SegmentMetadataEventTest.java](processing/src/test/java/org/apache/druid/java/util/emitter/service/SegmentMetadataEventTest.java)
- [server/src/main/java/org/apache/druid/indexing/overlord/supervisor/VersionedSupervisorSpec.java](server/src/main/java/org/apache/druid/indexing/overlord/supervisor/VersionedSupervisorSpec.java)
- [server/src/main/java/org/apache/druid/metadata/MetadataSupervisorManager.java](server/src/main/java/org/apache/druid/metadata/MetadataSupervisorManager.java)
- [server/src/main/java/org/apache/druid/metadata/SQLMetadataSupervisorManager.java](server/src/main/java/org/apache/druid/metadata/SQLMetadataSupervisorManager.java)
- [server/src/test/java/org/apache/druid/metadata/SQLMetadataSupervisorManagerTest.java](server/src/test/java/org/apache/druid/metadata/SQLMetadataSupervisorManagerTest.java)
- [server/src/test/java/org/apache/druid/metadata/TestSupervisorSpec.java](server/src/test/java/org/apache/druid/metadata/TestSupervisorSpec.java)
- [sql/pom.xml](sql/pom.xml)

</details>



Apache Druid utilizes a modular extensions architecture to provide support for various deep storage systems, metadata stores, ingestion sources, and advanced query aggregators. This architecture allows the core Druid engine to remain lightweight while enabling users to plug in specific functionality as needed.

## Extensions Architecture

Druid extensions are loaded at runtime using a `DruidModule` which is an extension of the Guice `Module` interface [extensions-core/datasketches/src/test/java/org/apache/druid/query/aggregation/datasketches/hll/sql/HllSketchSqlAggregatorTest.java:27-27](). This allows extensions to register new implementations for core interfaces, such as `DataSegmentPusher` for storage or `AggregatorFactory` for query processing.

### Core vs. Contrib Extensions
The codebase is organized into two primary categories of extensions:
1.  **Core Extensions**: Maintained by the Druid community, these are considered stable and essential for production environments. They are located in the `extensions-core/` directory.
2.  **Contrib Extensions**: Community-contributed extensions that may be in various stages of maturity. These are located in the `extensions-contrib/` directory.

### Extension Loading Data Flow

The following diagram illustrates how extensions are integrated into the Druid lifecycle:

**Extension Registration Flow**
```mermaid
graph TD
    subgraph "Initialization Phase"
        A["Main Method"] --> B["DruidSecondaryModule"]
        B --> C["ExtensionsConfig"]
        C["ExtensionsConfig"] --> D["Initialization.getFromExtensions()"]
    end

    subgraph "Extension Bundle"
        D --> E["ServiceLoader (DruidModule)"]
        E --> F["Extension Implementation"]
    end

    subgraph "Guice Binding"
        F --> G["configure(Binder)"]
        G --> H["Jackson Module Registration"]
        G --> I["Interface Bindings"]
    end

    I --> J["Core Druid Services (Broker/Historical/etc)"]
```

**Sources:** [distribution/pom.xml:1-50](), [extensions-core/avro-extensions/pom.xml:21-35]()

---

## Core Extensions

Core extensions provide the primary integrations for the Druid ecosystem.

### Cloud and Distributed Storage
Druid uses extensions to interface with "Deep Storage." These extensions implement the `DataSegmentPusher`, `DataSegmentPuller`, and `DataSegmentKiller` interfaces.

| Storage System | Extension Module | Key Features |
| :--- | :--- | :--- |
| **Amazon S3** | `druid-s3-extensions` | Supports S3 as deep storage and task logs. Uses AWS SDK v2 [docs/development/extensions-core/s3.md:32-44](). |
| **HDFS** | `druid-hdfs-storage` | Supports Hadoop Distributed File System. Handles Kerberos authentication [extensions-core/hdfs-storage/pom.xml:21-50](). |
| **Google Cloud** | `druid-google-extensions` | Integration with Google Cloud Storage [extensions-core/google-extensions/pom.xml:1-30](). |

#### S3 Implementation Details
The S3 extension utilizes `S3Utils.retryS3Operation` to handle transient network issues by wrapping operations in a `RetryUtils` task [extensions-core/s3-extensions/src/main/java/org/apache/druid/storage/s3/S3Utils.java:127-130](). It handles segment retrieval via `S3DataSegmentPuller` and provides utility for error code extraction like `EntityTooLarge` [extensions-core/s3-extensions/src/main/java/org/apache/druid/storage/s3/S3Utils.java:71-71]().

**Sources:** [extensions-core/s3-extensions/pom.xml:21-110](), [extensions-core/hdfs-storage/pom.xml:21-50](), [extensions-core/s3-extensions/src/main/java/org/apache/druid/storage/s3/S3Utils.java:62-153]()

### Streaming Ingestion
Streaming extensions allow Druid to ingest data in real-time with exactly-once semantics.

*   **Kafka**: The `druid-kafka-indexing-service` enables the management of stream ingestion. It interacts directly with `kafka-clients` [extensions-core/kafka-indexing-service/pom.xml:62-75]().
*   **Kinesis**: The `druid-kinesis-indexing-service` provides similar functionality for AWS Kinesis streams.

### Data Formats
Extensions expand the types of data Druid can parse during ingestion:
*   **Avro**: `druid-avro-extensions` provides `AvroFlattenerMaker` for complex record handling [extensions-core/avro-extensions/src/main/java/org/apache/druid/data/input/avro/AvroFlattenerMaker.java:20-40]().
*   **Protobuf**: `druid-protobuf-extensions` supports protocol buffer messages, including integration with Confluent Schema Registry and `kafka-protobuf-provider` [extensions-core/protobuf-extensions/pom.xml:84-109]().
*   **ORC/Parquet**: Specialized extensions for columnar batch formats.

**Sources:** [extensions-core/kafka-indexing-service/pom.xml:21-75](), [extensions-core/avro-extensions/pom.xml:48-75](), [extensions-core/protobuf-extensions/pom.xml:21-165]()

---

## Advanced Aggregators: DataSketches

The `druid-datasketches` extension integrates the Apache DataSketches library to provide fast, approximate analysis of massive datasets.

### Supported Sketch Types
1.  **Theta Sketches**: Used for distinct counting and set operations.
2.  **HLL (HyperLogLog)**: Optimized for distinct counting with smaller storage footprint. Implementations include `HllSketchBuildAggregatorFactory` and `HllSketchMergeAggregatorFactory` [extensions-core/datasketches/src/test/java/org/apache/druid/query/aggregation/datasketches/hll/sql/HllSketchSqlAggregatorTest.java:44-45]().
3.  **Quantiles/KLL**: Used for calculating distributions and percentiles.

**Sketch Aggregation Logic**
```mermaid
classDiagram
    class AggregatorFactory {
        <<interface>>
        +factorize()
        +deserialize()
    }
    class HllSketchBuildAggregatorFactory {
        +factorize(ColumnSelectorFactory)
    }
    class HllSketchMergeAggregatorFactory {
        +factorize(ColumnSelectorFactory)
    }
    class HllSketchToEstimatePostAggregator {
        +compute(Map)
    }

    AggregatorFactory <|-- HllSketchBuildAggregatorFactory
    AggregatorFactory <|-- HllSketchMergeAggregatorFactory
    HllSketchBuildAggregatorFactory ..> HllSketchToEstimatePostAggregator : provides_input
```

**Sources:** [extensions-core/datasketches/pom.xml:21-55](), [extensions-core/datasketches/src/test/java/org/apache/druid/query/aggregation/datasketches/hll/sql/HllSketchSqlAggregatorTest.java:43-54]()

---

## Kubernetes Integration

The `druid-kubernetes-overlord-extensions` allow Druid to run indexing tasks as native Kubernetes Jobs rather than as processes on MiddleManagers.

### Client Modes
*   **Direct Mode**: Every read operation makes a direct HTTP call to the K8s API server [docs/development/extensions-core/k8s-jobs.md:52-52]().
*   **SharedInformer Mode (Experimental)**: Uses `Fabric8` `SharedInformer` objects for monitoring state changes via a local cache, reducing API server load [docs/development/extensions-core/k8s-jobs.md:40-46]().

### Key Components
*   **KubernetesPeonClient**: Interface for interacting with the Kubernetes cluster to manage task pods [extensions-core/kubernetes-overlord-extensions/src/main/java/org/apache/druid/k8s/overlord/common/KubernetesPeonClient.java:1-30]().
*   **Pod Adapter**: Builds the pod spec for each task. The `custom template pod adapter` allows for dynamic pod template selection [docs/development/extensions-core/k8s-jobs.md:75-76]().

**Sources:** [docs/development/extensions-core/k8s-jobs.md:28-60](), [extensions-core/kubernetes-overlord-extensions/pom.xml:1-40]()

---

## Contrib Extensions

Contrib extensions provide specialized functionality for specific use cases:
*   **Emitters**: `statsd-emitter`, `graphite-emitter`, and `kafka-emitter` [extensions-contrib/kafka-emitter/src/main/java/org/apache/druid/emitter/kafka/KafkaEmitter.java:1-40]().
*   **Storage**: `cassandra-storage` for using Apache Cassandra as deep storage.
*   **Formatters**: `thrift-extensions` for parsing Apache Thrift data [extensions-contrib/thrift-extensions/pom.xml:23-50]().

---

## Developing Custom Extensions

To create a custom extension, a developer must:

1.  **Create a Maven Module**: The module should depend on `druid-processing` and `druid-server` with `provided` scope [benchmarks/pom.xml:70-80]().
2.  **Implement DruidModule**: Create a class implementing `org.apache.druid.initialization.DruidModule`.
3.  **Register Bindings**: Use the `configure` method to bind new implementations to Druid interfaces.
4.  **Service Registration**: Add the full class name of the module to `META-INF/services/org.apache.druid.initialization.DruidModule`.

### Example: Custom Aggregator Registration
```java
public class MyCustomExtensionModule implements DruidModule {
  @Override
  public void configure(Binder binder) {
    // Register custom Jackson subtypes for JSON (de)serialization
    SqlModule.addSqlAggregator(binder, MyCustomSqlAggregator.class);
  }

  @Override
  public List<? extends Module> getJacksonModules() {
    return Collections.singletonList(
        new SimpleModule("MyCustomModule")
            .registerSubtypes(new NamedType(MyAggregatorFactory.class, "myAggregator"))
    );
  }
}
```

**Sources:** [benchmarks/pom.xml:90-105](), [extensions-core/avro-extensions/pom.xml:71-82](), [sql/pom.xml:135-145]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api-reference/sql-api.md](docs/api-reference/sql-api.md)
- [docs/api-reference/sql-jdbc.md](docs/api-reference/sql-jdbc.md)
- [docs/assets/tutorial-query-deepstorage-retention-rule.png](docs/assets/tutorial-query-deepstorage-retention-rule.png)
- [docs/configuration/index.md](docs/configuration/index.md)
- [docs/design/deep-storage.md](docs/design/deep-storage.md)
- [docs/design/segments.md](docs/design/segments.md)
- [docs/design/zookeeper.md](docs/design/zookeeper.md)
- [docs/development/extensions-contrib/compressed-big-decimal.md](docs/development/extensions-contrib/compressed-big-decimal.md)
- [docs/development/extensions-core/avro.md](docs/development/extensions-core/avro.md)
- [docs/development/extensions-core/bloom-filter.md](docs/development/extensions-core/bloom-filter.md)
- [docs/development/extensions-core/google.md](docs/development/extensions-core/google.md)
- [docs/development/extensions-core/hdfs.md](docs/development/extensions-core/hdfs.md)
- [docs/development/extensions-core/orc.md](docs/development/extensions-core/orc.md)
- [docs/development/extensions-core/test-stats.md](docs/development/extensions-core/test-stats.md)
- [docs/ingestion/hadoop.md](docs/ingestion/hadoop.md)
- [docs/ingestion/index.md](docs/ingestion/index.md)
- [docs/ingestion/native-batch.md](docs/ingestion/native-batch.md)
- [docs/ingestion/partitioning.md](docs/ingestion/partitioning.md)
- [docs/ingestion/rollup.md](docs/ingestion/rollup.md)
- [docs/ingestion/tasks.md](docs/ingestion/tasks.md)
- [docs/multi-stage-query/concepts.md](docs/multi-stage-query/concepts.md)
- [docs/multi-stage-query/examples.md](docs/multi-stage-query/examples.md)
- [docs/multi-stage-query/index.md](docs/multi-stage-query/index.md)
- [docs/multi-stage-query/known-issues.md](docs/multi-stage-query/known-issues.md)
- [docs/multi-stage-query/reference.md](docs/multi-stage-query/reference.md)
- [docs/operations/basic-cluster-tuning.md](docs/operations/basic-cluster-tuning.md)
- [docs/operations/clean-metadata-store.md](docs/operations/clean-metadata-store.md)
- [docs/operations/durable-storage.md](docs/operations/durable-storage.md)
- [docs/operations/metrics.md](docs/operations/metrics.md)
- [docs/querying/datasource.md](docs/querying/datasource.md)
- [docs/querying/math-expr.md](docs/querying/math-expr.md)
- [docs/querying/projections.md](docs/querying/projections.md)
- [docs/querying/query-from-deep-storage.md](docs/querying/query-from-deep-storage.md)
- [docs/querying/sql-aggregations.md](docs/querying/sql-aggregations.md)
- [docs/querying/sql-array-functions.md](docs/querying/sql-array-functions.md)
- [docs/querying/sql-data-types.md](docs/querying/sql-data-types.md)
- [docs/querying/sql-functions.md](docs/querying/sql-functions.md)
- [docs/querying/sql-json-functions.md](docs/querying/sql-json-functions.md)
- [docs/querying/sql-multivalue-string-functions.md](docs/querying/sql-multivalue-string-functions.md)
- [docs/querying/sql-scalar.md](docs/querying/sql-scalar.md)
- [docs/querying/sql.md](docs/querying/sql.md)
- [docs/release-info/migr-ansi-sql-null.md](docs/release-info/migr-ansi-sql-null.md)
- [docs/release-info/migr-mvd-array.md](docs/release-info/migr-mvd-array.md)
- [docs/release-info/migration-guide.md](docs/release-info/migration-guide.md)
- [docs/tutorials/tutorial-kerberos-hadoop.md](docs/tutorials/tutorial-kerberos-hadoop.md)
- [docs/tutorials/tutorial-query-deep-storage.md](docs/tutorials/tutorial-query-deep-storage.md)
- [docs/tutorials/tutorial-sql-null.md](docs/tutorials/tutorial-sql-null.md)
- [docs/tutorials/tutorial-unnest-arrays.md](docs/tutorials/tutorial-unnest-arrays.md)
- [embedded-tests/src/test/java/org/apache/druid/testing/embedded/msq/MultiStageQueryTest.java](embedded-tests/src/test/java/org/apache/druid/testing/embedded/msq/MultiStageQueryTest.java)
- [extensions-contrib/rabbit-stream-indexing-service/src/main/java/org/apache/druid/indexing/rabbitstream/RabbitStreamIndexTask.java](extensions-contrib/rabbit-stream-indexing-service/src/main/java/org/apache/druid/indexing/rabbitstream/RabbitStreamIndexTask.java)
- [extensions-core/avro-extensions/src/test/java/org/apache/druid/data/input/avro/AvroOCFReaderTest.java](extensions-core/avro-extensions/src/test/java/org/apache/druid/data/input/avro/AvroOCFReaderTest.java)
- [extensions-core/kafka-extraction-namespace/src/main/java/org/apache/druid/query/lookup/KafkaLookupExtractorFactory.java](extensions-core/kafka-extraction-namespace/src/main/java/org/apache/druid/query/lookup/KafkaLookupExtractorFactory.java)
- [extensions-core/kafka-extraction-namespace/src/test/java/org/apache/druid/query/lookup/TestKafkaExtractionCluster.java](extensions-core/kafka-extraction-namespace/src/test/java/org/apache/druid/query/lookup/TestKafkaExtractionCluster.java)
- [extensions-core/kafka-indexing-service/src/main/java/org/apache/druid/indexing/kafka/KafkaConsumerConfigs.java](extensions-core/kafka-indexing-service/src/main/java/org/apache/druid/indexing/kafka/KafkaConsumerConfigs.java)
- [extensions-core/kafka-indexing-service/src/main/java/org/apache/druid/indexing/kafka/KafkaIndexTask.java](extensions-core/kafka-indexing-service/src/main/java/org/apache/druid/indexing/kafka/KafkaIndexTask.java)
- [extensions-core/kafka-indexing-service/src/main/java/org/apache/druid/indexing/kafka/KafkaIndexTaskModule.java](extensions-core/kafka-indexing-service/src/main/java/org/apache/druid/indexing/kafka/KafkaIndexTaskModule.java)
- [extensions-core/kafka-indexing-service/src/main/java/org/apache/druid/indexing/kafka/KafkaRecordSupplier.java](extensions-core/kafka-indexing-service/src/main/java/org/apache/druid/indexing/kafka/KafkaRecordSupplier.java)
- [extensions-core/kafka-indexing-service/src/main/java/org/apache/druid/indexing/kafka/KafkaSamplerSpec.java](extensions-core/kafka-indexing-service/src/main/java/org/apache/druid/indexing/kafka/KafkaSamplerSpec.java)
- [extensions-core/kafka-indexing-service/src/main/java/org/apache/druid/indexing/kafka/supervisor/KafkaSupervisor.java](extensions-core/kafka-indexing-service/src/main/java/org/apache/druid/indexing/kafka/supervisor/KafkaSupervisor.java)
- [extensions-core/kafka-indexing-service/src/main/java/org/apache/druid/indexing/kafka/supervisor/KafkaSupervisorIOConfig.java](extensions-core/kafka-indexing-service/src/main/java/org/apache/druid/indexing/kafka/supervisor/KafkaSupervisorIOConfig.java)
- [extensions-core/kafka-indexing-service/src/main/java/org/apache/druid/indexing/kafka/supervisor/KafkaSupervisorTuningConfig.java](extensions-core/kafka-indexing-service/src/main/java/org/apache/druid/indexing/kafka/supervisor/KafkaSupervisorTuningConfig.java)
- [extensions-core/kafka-indexing-service/src/test/java/org/apache/druid/data/input/kafkainput/KafkaStringHeaderFormatTest.java](extensions-core/kafka-indexing-service/src/test/java/org/apache/druid/data/input/kafkainput/KafkaStringHeaderFormatTest.java)
- [extensions-core/kafka-indexing-service/src/test/java/org/apache/druid/indexing/kafka/KafkaIndexTaskTest.java](extensions-core/kafka-indexing-service/src/test/java/org/apache/druid/indexing/kafka/KafkaIndexTaskTest.java)
- [extensions-core/kafka-indexing-service/src/test/java/org/apache/druid/indexing/kafka/KafkaIndexTaskTuningConfigTest.java](extensions-core/kafka-indexing-service/src/test/java/org/apache/druid/indexing/kafka/KafkaIndexTaskTuningConfigTest.java)
- [extensions-core/kafka-indexing-service/src/test/java/org/apache/druid/indexing/kafka/KafkaRecordSupplierTest.java](extensions-core/kafka-indexing-service/src/test/java/org/apache/druid/indexing/kafka/KafkaRecordSupplierTest.java)
- [extensions-core/kafka-indexing-service/src/test/java/org/apache/druid/indexing/kafka/KafkaSamplerSpecTest.java](extensions-core/kafka-indexing-service/src/test/java/org/apache/druid/indexing/kafka/KafkaSamplerSpecTest.java)
- [extensions-core/kafka-indexing-service/src/test/java/org/apache/druid/indexing/kafka/simulate/KafkaResource.java](extensions-core/kafka-indexing-service/src/test/java/org/apache/druid/indexing/kafka/simulate/KafkaResource.java)
- [extensions-core/kafka-indexing-service/src/test/java/org/apache/druid/indexing/kafka/supervisor/KafkaSupervisorIOConfigTest.java](extensions-core/kafka-indexing-service/src/test/java/org/apache/druid/indexing/kafka/supervisor/KafkaSupervisorIOConfigTest.java)
- [extensions-core/kafka-indexing-service/src/test/java/org/apache/druid/indexing/kafka/supervisor/KafkaSupervisorTest.java](extensions-core/kafka-indexing-service/src/test/java/org/apache/druid/indexing/kafka/supervisor/KafkaSupervisorTest.java)
- [extensions-core/kafka-indexing-service/src/test/java/org/apache/druid/indexing/kafka/supervisor/KafkaSupervisorTuningConfigTest.java](extensions-core/kafka-indexing-service/src/test/java/org/apache/druid/indexing/kafka/supervisor/KafkaSupervisorTuningConfigTest.java)
- [extensions-core/kinesis-indexing-service/src/main/java/org/apache/druid/indexing/kinesis/KinesisIndexTask.java](extensions-core/kinesis-indexing-service/src/main/java/org/apache/druid/indexing/kinesis/KinesisIndexTask.java)
- [extensions-core/kinesis-indexing-service/src/main/java/org/apache/druid/indexing/kinesis/KinesisIndexTaskRunner.java](extensions-core/kinesis-indexing-service/src/main/java/org/apache/druid/indexing/kinesis/KinesisIndexTaskRunner.java)
- [extensions-core/kinesis-indexing-service/src/main/java/org/apache/druid/indexing/kinesis/KinesisIndexingServiceModule.java](extensions-core/kinesis-indexing-service/src/main/java/org/apache/druid/indexing/kinesis/KinesisIndexingServiceModule.java)
- [extensions-core/kinesis-indexing-service/src/main/java/org/apache/druid/indexing/kinesis/KinesisRecordSupplier.java](extensions-core/kinesis-indexing-service/src/main/java/org/apache/druid/indexing/kinesis/KinesisRecordSupplier.java)
- [extensions-core/kinesis-indexing-service/src/main/java/org/apache/druid/indexing/kinesis/KinesisSamplerSpec.java](extensions-core/kinesis-indexing-service/src/main/java/org/apache/druid/indexing/kinesis/KinesisSamplerSpec.java)
- [extensions-core/kinesis-indexing-service/src/main/java/org/apache/druid/indexing/kinesis/supervisor/KinesisSupervisor.java](extensions-core/kinesis-indexing-service/src/main/java/org/apache/druid/indexing/kinesis/supervisor/KinesisSupervisor.java)
- [extensions-core/kinesis-indexing-service/src/main/java/org/apache/druid/indexing/kinesis/supervisor/KinesisSupervisorIOConfig.java](extensions-core/kinesis-indexing-service/src/main/java/org/apache/druid/indexing/kinesis/supervisor/KinesisSupervisorIOConfig.java)
- [extensions-core/kinesis-indexing-service/src/main/java/org/apache/druid/indexing/kinesis/supervisor/KinesisSupervisorTuningConfig.java](extensions-core/kinesis-indexing-service/src/main/java/org/apache/druid/indexing/kinesis/supervisor/KinesisSupervisorTuningConfig.java)
- [extensions-core/kinesis-indexing-service/src/test/java/org/apache/druid/indexing/kinesis/KinesisIndexTaskSerdeTest.java](extensions-core/kinesis-indexing-service/src/test/java/org/apache/druid/indexing/kinesis/KinesisIndexTaskSerdeTest.java)
- [extensions-core/kinesis-indexing-service/src/test/java/org/apache/druid/indexing/kinesis/KinesisIndexTaskTest.java](extensions-core/kinesis-indexing-service/src/test/java/org/apache/druid/indexing/kinesis/KinesisIndexTaskTest.java)
- [extensions-core/kinesis-indexing-service/src/test/java/org/apache/druid/indexing/kinesis/KinesisIndexTaskTuningConfigTest.java](extensions-core/kinesis-indexing-service/src/test/java/org/apache/druid/indexing/kinesis/KinesisIndexTaskTuningConfigTest.java)
- [extensions-core/kinesis-indexing-service/src/test/java/org/apache/druid/indexing/kinesis/KinesisRecordSupplierTest.java](extensions-core/kinesis-indexing-service/src/test/java/org/apache/druid/indexing/kinesis/KinesisRecordSupplierTest.java)
- [extensions-core/kinesis-indexing-service/src/test/java/org/apache/druid/indexing/kinesis/KinesisSamplerSpecTest.java](extensions-core/kinesis-indexing-service/src/test/java/org/apache/druid/indexing/kinesis/KinesisSamplerSpecTest.java)
- [extensions-core/kinesis-indexing-service/src/test/java/org/apache/druid/indexing/kinesis/supervisor/KinesisSupervisorTest.java](extensions-core/kinesis-indexing-service/src/test/java/org/apache/druid/indexing/kinesis/supervisor/KinesisSupervisorTest.java)
- [extensions-core/kinesis-indexing-service/src/test/java/org/apache/druid/indexing/kinesis/supervisor/KinesisSupervisorTuningConfigTest.java](extensions-core/kinesis-indexing-service/src/test/java/org/apache/druid/indexing/kinesis/supervisor/KinesisSupervisorTuningConfigTest.java)
- [indexing-service/pom.xml](indexing-service/pom.xml)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/actions/LocalTaskActionClient.java](indexing-service/src/main/java/org/apache/druid/indexing/common/actions/LocalTaskActionClient.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/actions/SegmentAllocateRequest.java](indexing-service/src/main/java/org/apache/druid/indexing/common/actions/SegmentAllocateRequest.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/actions/SegmentAllocateResult.java](indexing-service/src/main/java/org/apache/druid/indexing/common/actions/SegmentAllocateResult.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/actions/SegmentAllocationQueue.java](indexing-service/src/main/java/org/apache/druid/indexing/common/actions/SegmentAllocationQueue.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/actions/TaskAction.java](indexing-service/src/main/java/org/apache/druid/indexing/common/actions/TaskAction.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/actions/TaskActionToolbox.java](indexing-service/src/main/java/org/apache/druid/indexing/common/actions/TaskActionToolbox.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/task/AbstractBatchIndexTask.java](indexing-service/src/main/java/org/apache/druid/indexing/common/task/AbstractBatchIndexTask.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/task/CompactionTask.java](indexing-service/src/main/java/org/apache/druid/indexing/common/task/CompactionTask.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/task/IndexTask.java](indexing-service/src/main/java/org/apache/druid/indexing/common/task/IndexTask.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/task/batch/parallel/ParallelIndexSupervisorTask.java](indexing-service/src/main/java/org/apache/druid/indexing/common/task/batch/parallel/ParallelIndexSupervisorTask.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/task/batch/parallel/ParallelIndexTuningConfig.java](indexing-service/src/main/java/org/apache/druid/indexing/common/task/batch/parallel/ParallelIndexTuningConfig.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/task/batch/parallel/PartialSegmentGenerateTask.java](indexing-service/src/main/java/org/apache/druid/indexing/common/task/batch/parallel/PartialSegmentGenerateTask.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/common/task/batch/parallel/SinglePhaseSubTask.java](indexing-service/src/main/java/org/apache/druid/indexing/common/task/batch/parallel/SinglePhaseSubTask.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskLockbox.java](indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskLockbox.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/overlord/config/TaskLockConfig.java](indexing-service/src/main/java/org/apache/druid/indexing/overlord/config/TaskLockConfig.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/SeekableStreamIndexTask.java](indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/SeekableStreamIndexTask.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/SeekableStreamIndexTaskRunner.java](indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/SeekableStreamIndexTaskRunner.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/common/RecordSupplier.java](indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/common/RecordSupplier.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/supervisor/SeekableStreamSupervisor.java](indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/supervisor/SeekableStreamSupervisor.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/supervisor/SeekableStreamSupervisorIOConfig.java](indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/supervisor/SeekableStreamSupervisorIOConfig.java)
- [indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/supervisor/SeekableStreamSupervisorTuningConfig.java](indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/supervisor/SeekableStreamSupervisorTuningConfig.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/actions/LocalTaskActionClientTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/actions/LocalTaskActionClientTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/actions/SegmentAllocateActionTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/actions/SegmentAllocateActionTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/actions/SegmentAllocationQueueTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/actions/SegmentAllocationQueueTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/actions/SegmentTransactionalInsertActionTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/actions/SegmentTransactionalInsertActionTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/actions/TaskActionTestKit.java](indexing-service/src/test/java/org/apache/druid/indexing/common/actions/TaskActionTestKit.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/actions/TaskActionToolboxTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/actions/TaskActionToolboxTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/task/CompactionTaskParallelRunTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/task/CompactionTaskParallelRunTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/task/CompactionTaskTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/task/CompactionTaskTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/task/IndexTaskTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/task/IndexTaskTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/task/IngestionTestBase.java](indexing-service/src/test/java/org/apache/druid/indexing/common/task/IngestionTestBase.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/task/TaskSerdeTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/task/TaskSerdeTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/AbstractMultiPhaseParallelIndexingTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/AbstractMultiPhaseParallelIndexingTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/AbstractParallelIndexSupervisorTaskTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/AbstractParallelIndexSupervisorTaskTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/HashPartitionMultiPhaseParallelIndexingTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/HashPartitionMultiPhaseParallelIndexingTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/MultiPhaseParallelIndexingRowStatsTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/MultiPhaseParallelIndexingRowStatsTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/ParallelIndexSupervisorTaskKillTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/ParallelIndexSupervisorTaskKillTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/ParallelIndexSupervisorTaskResourceTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/ParallelIndexSupervisorTaskResourceTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/ParallelIndexSupervisorTaskSerdeTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/ParallelIndexSupervisorTaskSerdeTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/ParallelIndexSupervisorTaskTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/ParallelIndexSupervisorTaskTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/ParallelIndexTuningConfigTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/ParallelIndexTuningConfigTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/RangePartitionMultiPhaseParallelIndexingTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/RangePartitionMultiPhaseParallelIndexingTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/SinglePhaseParallelIndexingTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/task/batch/parallel/SinglePhaseParallelIndexingTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/common/task/concurrent/ConcurrentReplaceAndAppendTest.java](indexing-service/src/test/java/org/apache/druid/indexing/common/task/concurrent/ConcurrentReplaceAndAppendTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/seekablestream/SeekableStreamIndexTaskRunnerAuthTest.java](indexing-service/src/test/java/org/apache/druid/indexing/seekablestream/SeekableStreamIndexTaskRunnerAuthTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/seekablestream/TestSeekableStreamDataSourceMetadata.java](indexing-service/src/test/java/org/apache/druid/indexing/seekablestream/TestSeekableStreamDataSourceMetadata.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/seekablestream/supervisor/SeekableStreamSupervisorIOConfigTest.java](indexing-service/src/test/java/org/apache/druid/indexing/seekablestream/supervisor/SeekableStreamSupervisorIOConfigTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/seekablestream/supervisor/SeekableStreamSupervisorStateTest.java](indexing-service/src/test/java/org/apache/druid/indexing/seekablestream/supervisor/SeekableStreamSupervisorStateTest.java)
- [indexing-service/src/test/java/org/apache/druid/indexing/test/TestIndexerMetadataStorageCoordinator.java](indexing-service/src/test/java/org/apache/druid/indexing/test/TestIndexerMetadataStorageCoordinator.java)
- [multi-stage-query/src/main/java/org/apache/druid/msq/indexing/destination/SegmentGenerationStageSpec.java](multi-stage-query/src/main/java/org/apache/druid/msq/indexing/destination/SegmentGenerationStageSpec.java)
- [pom.xml](pom.xml)
- [processing/pom.xml](processing/pom.xml)
- [processing/src/main/java/org/apache/druid/guice/ExpressionModule.java](processing/src/main/java/org/apache/druid/guice/ExpressionModule.java)
- [processing/src/main/java/org/apache/druid/guice/StartupInjectorBuilder.java](processing/src/main/java/org/apache/druid/guice/StartupInjectorBuilder.java)
- [processing/src/main/java/org/apache/druid/math/expr/Parser.java](processing/src/main/java/org/apache/druid/math/expr/Parser.java)
- [processing/src/main/java/org/apache/druid/query/aggregation/post/ExpressionPostAggregator.java](processing/src/main/java/org/apache/druid/query/aggregation/post/ExpressionPostAggregator.java)
- [processing/src/main/java/org/apache/druid/query/filter/ExpressionDimFilter.java](processing/src/main/java/org/apache/druid/query/filter/ExpressionDimFilter.java)
- [processing/src/main/java/org/apache/druid/query/filter/FilterSegmentPruner.java](processing/src/main/java/org/apache/druid/query/filter/FilterSegmentPruner.java)
- [processing/src/main/java/org/apache/druid/segment/VirtualColumn.java](processing/src/main/java/org/apache/druid/segment/VirtualColumn.java)
- [processing/src/main/java/org/apache/druid/segment/VirtualColumns.java](processing/src/main/java/org/apache/druid/segment/VirtualColumns.java)
- [processing/src/main/java/org/apache/druid/segment/column/ColumnTypeFactory.java](processing/src/main/java/org/apache/druid/segment/column/ColumnTypeFactory.java)
- [processing/src/main/java/org/apache/druid/segment/virtual/ExpressionVirtualColumn.java](processing/src/main/java/org/apache/druid/segment/virtual/ExpressionVirtualColumn.java)
- [processing/src/main/java/org/apache/druid/segment/virtual/NestedMergeVirtualColumn.java](processing/src/main/java/org/apache/druid/segment/virtual/NestedMergeVirtualColumn.java)
- [processing/src/main/java/org/apache/druid/segment/virtual/NestedObjectVirtualColumn.java](processing/src/main/java/org/apache/druid/segment/virtual/NestedObjectVirtualColumn.java)
- [processing/src/main/java/org/apache/druid/segment/virtual/PrefixFilteredVirtualColumn.java](processing/src/main/java/org/apache/druid/segment/virtual/PrefixFilteredVirtualColumn.java)
- [processing/src/main/java/org/apache/druid/segment/virtual/RegexFilteredVirtualColumn.java](processing/src/main/java/org/apache/druid/segment/virtual/RegexFilteredVirtualColumn.java)
- [processing/src/main/java/org/apache/druid/segment/virtual/VirtualColumnCacheHelper.java](processing/src/main/java/org/apache/druid/segment/virtual/VirtualColumnCacheHelper.java)
- [processing/src/main/java/org/apache/druid/timeline/DataSegment.java](processing/src/main/java/org/apache/druid/timeline/DataSegment.java)
- [processing/src/main/java/org/apache/druid/timeline/partition/BaseDimensionRangeShardSpec.java](processing/src/main/java/org/apache/druid/timeline/partition/BaseDimensionRangeShardSpec.java)
- [processing/src/main/java/org/apache/druid/timeline/partition/ShardSpec.java](processing/src/main/java/org/apache/druid/timeline/partition/ShardSpec.java)
- [processing/src/test/java/org/apache/druid/error/DruidExceptionMatcher.java](processing/src/test/java/org/apache/druid/error/DruidExceptionMatcher.java)
- [processing/src/test/java/org/apache/druid/guice/StartupInjectorBuilderTest.java](processing/src/test/java/org/apache/druid/guice/StartupInjectorBuilderTest.java)
- [processing/src/test/java/org/apache/druid/segment/VirtualColumnsTest.java](processing/src/test/java/org/apache/druid/segment/VirtualColumnsTest.java)
- [processing/src/test/java/org/apache/druid/segment/virtual/NestedMergeVirtualColumnTest.java](processing/src/test/java/org/apache/druid/segment/virtual/NestedMergeVirtualColumnTest.java)
- [processing/src/test/java/org/apache/druid/segment/virtual/PrefixFilteredVirtualColumnTest.java](processing/src/test/java/org/apache/druid/segment/virtual/PrefixFilteredVirtualColumnTest.java)
- [processing/src/test/java/org/apache/druid/segment/virtual/RegexFilteredVirtualColumnTest.java](processing/src/test/java/org/apache/druid/segment/virtual/RegexFilteredVirtualColumnTest.java)
- [server/pom.xml](server/pom.xml)
- [server/src/main/java/org/apache/druid/guice/AnnouncerModule.java](server/src/main/java/org/apache/druid/guice/AnnouncerModule.java)
- [server/src/main/java/org/apache/druid/indexing/overlord/IndexerMetadataStorageCoordinator.java](server/src/main/java/org/apache/druid/indexing/overlord/IndexerMetadataStorageCoordinator.java)
- [server/src/main/java/org/apache/druid/indexing/overlord/ObjectMetadata.java](server/src/main/java/org/apache/druid/indexing/overlord/ObjectMetadata.java)
- [server/src/main/java/org/apache/druid/metadata/IndexerSQLMetadataStorageCoordinator.java](server/src/main/java/org/apache/druid/metadata/IndexerSQLMetadataStorageCoordinator.java)
- [server/src/main/java/org/apache/druid/metadata/SegmentsMetadataManager.java](server/src/main/java/org/apache/druid/metadata/SegmentsMetadataManager.java)
- [server/src/main/java/org/apache/druid/metadata/SqlSegmentsMetadataManager.java](server/src/main/java/org/apache/druid/metadata/SqlSegmentsMetadataManager.java)
- [server/src/main/java/org/apache/druid/metadata/SqlSegmentsMetadataQuery.java](server/src/main/java/org/apache/druid/metadata/SqlSegmentsMetadataQuery.java)
- [server/src/main/java/org/apache/druid/server/coordination/BatchDataSegmentAnnouncer.java](server/src/main/java/org/apache/druid/server/coordination/BatchDataSegmentAnnouncer.java)
- [server/src/main/java/org/apache/druid/server/coordinator/duty/KillUnusedSegments.java](server/src/main/java/org/apache/druid/server/coordinator/duty/KillUnusedSegments.java)
- [server/src/main/java/org/apache/druid/server/http/DataSourcesResource.java](server/src/main/java/org/apache/druid/server/http/DataSourcesResource.java)
- [server/src/test/java/org/apache/druid/metadata/IndexerSQLMetadataStorageCoordinatorTest.java](server/src/test/java/org/apache/druid/metadata/IndexerSQLMetadataStorageCoordinatorTest.java)
- [server/src/test/java/org/apache/druid/metadata/SqlSegmentsMetadataManagerTest.java](server/src/test/java/org/apache/druid/metadata/SqlSegmentsMetadataManagerTest.java)
- [server/src/test/java/org/apache/druid/server/coordination/coordination/BatchDataSegmentAnnouncerTest.java](server/src/test/java/org/apache/druid/server/coordination/coordination/BatchDataSegmentAnnouncerTest.java)
- [server/src/test/java/org/apache/druid/server/coordinator/CostBalancerStrategyBenchmark.java](server/src/test/java/org/apache/druid/server/coordinator/CostBalancerStrategyBenchmark.java)
- [server/src/test/java/org/apache/druid/server/coordinator/CreateDataSegments.java](server/src/test/java/org/apache/druid/server/coordinator/CreateDataSegments.java)
- [server/src/test/java/org/apache/druid/server/coordinator/DruidCoordinatorConfigTest.java](server/src/test/java/org/apache/druid/server/coordinator/DruidCoordinatorConfigTest.java)
- [server/src/test/java/org/apache/druid/server/coordinator/duty/KillUnusedSegmentsTest.java](server/src/test/java/org/apache/druid/server/coordinator/duty/KillUnusedSegmentsTest.java)
- [server/src/test/java/org/apache/druid/server/coordinator/simulate/TestSegmentsMetadataManager.java](server/src/test/java/org/apache/druid/server/coordinator/simulate/TestSegmentsMetadataManager.java)
- [server/src/test/java/org/apache/druid/server/http/DataSourcesResourceTest.java](server/src/test/java/org/apache/druid/server/http/DataSourcesResourceTest.java)
- [services/pom.xml](services/pom.xml)
- [sql/src/main/java/org/apache/druid/sql/calcite/aggregation/builtin/EarliestLatestAnySqlAggregator.java](sql/src/main/java/org/apache/druid/sql/calcite/aggregation/builtin/EarliestLatestAnySqlAggregator.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/aggregation/builtin/EarliestLatestBySqlAggregator.java](sql/src/main/java/org/apache/druid/sql/calcite/aggregation/builtin/EarliestLatestBySqlAggregator.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/expression/DruidLiteral.java](sql/src/main/java/org/apache/druid/sql/calcite/expression/DruidLiteral.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/expression/Expressions.java](sql/src/main/java/org/apache/druid/sql/calcite/expression/Expressions.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/expression/builtin/ScalarInArrayOperatorConversion.java](sql/src/main/java/org/apache/druid/sql/calcite/expression/builtin/ScalarInArrayOperatorConversion.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/expression/builtin/TimeArithmeticOperatorConversion.java](sql/src/main/java/org/apache/druid/sql/calcite/expression/builtin/TimeArithmeticOperatorConversion.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/planner/Calcites.java](sql/src/main/java/org/apache/druid/sql/calcite/planner/Calcites.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/planner/DruidOperatorTable.java](sql/src/main/java/org/apache/druid/sql/calcite/planner/DruidOperatorTable.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/planner/PlannerConfig.java](sql/src/main/java/org/apache/druid/sql/calcite/planner/PlannerConfig.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidCorrelateUnnestRel.java](sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidCorrelateUnnestRel.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidJoinQueryRel.java](sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidJoinQueryRel.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidOuterQueryRel.java](sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidOuterQueryRel.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidQuery.java](sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidQuery.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidQueryRel.java](sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidQueryRel.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidRel.java](sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidRel.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidUnionDataSourceRel.java](sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidUnionDataSourceRel.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidUnionRel.java](sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidUnionRel.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/rel/PartialDruidQuery.java](sql/src/main/java/org/apache/druid/sql/calcite/rel/PartialDruidQuery.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/rule/DruidJoinRule.java](sql/src/main/java/org/apache/druid/sql/calcite/rule/DruidJoinRule.java)
- [sql/src/main/java/org/apache/druid/sql/calcite/rule/DruidRules.java](sql/src/main/java/org/apache/druid/sql/calcite/rule/DruidRules.java)
- [sql/src/main/java/org/apache/druid/sql/http/SqlResource.java](sql/src/main/java/org/apache/druid/sql/http/SqlResource.java)
- [sql/src/test/java/org/apache/druid/sql/avatica/DruidAvaticaHandlerTest.java](sql/src/test/java/org/apache/druid/sql/avatica/DruidAvaticaHandlerTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/BaseCalciteQueryTest.java](sql/src/test/java/org/apache/druid/sql/calcite/BaseCalciteQueryTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/CalciteArraysQueryTest.java](sql/src/test/java/org/apache/druid/sql/calcite/CalciteArraysQueryTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/CalciteJoinQueryTest.java](sql/src/test/java/org/apache/druid/sql/calcite/CalciteJoinQueryTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/CalciteQueryTest.java](sql/src/test/java/org/apache/druid/sql/calcite/CalciteQueryTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/CalciteSelectQueryTest.java](sql/src/test/java/org/apache/druid/sql/calcite/CalciteSelectQueryTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/expression/DruidExpressionTest.java](sql/src/test/java/org/apache/druid/sql/calcite/expression/DruidExpressionTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/expression/ExpressionsTest.java](sql/src/test/java/org/apache/druid/sql/calcite/expression/ExpressionsTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/planner/CalcitesTest.java](sql/src/test/java/org/apache/druid/sql/calcite/planner/CalcitesTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/rule/DruidJoinRuleTest.java](sql/src/test/java/org/apache/druid/sql/calcite/rule/DruidJoinRuleTest.java)
- [sql/src/test/java/org/apache/druid/sql/calcite/util/CalciteTests.java](sql/src/test/java/org/apache/druid/sql/calcite/util/CalciteTests.java)
- [sql/src/test/java/org/apache/druid/sql/http/SqlResourceTest.java](sql/src/test/java/org/apache/druid/sql/http/SqlResourceTest.java)
- [website/.spelling](website/.spelling)
- [website/sidebars.json](website/sidebars.json)

</details>



This page defines codebase-specific terms, abbreviations, and domain concepts essential for navigating the Apache Druid repository. It bridges high-level architectural concepts with their specific implementation classes and data structures.

## Ingestion and Task Management

Druid's ingestion system is built on a task-based architecture managed by the Overlord service.

| Term | Definition | Key Class/Code Pointer |
| :--- | :--- | :--- |
| **Task** | The fundamental unit of work in Druid. Tasks perform ingestion, compaction, or maintenance. | `org.apache.druid.indexing.common.task.Task` [indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/supervisor/SeekableStreamSupervisor.java:52-52]() |
| **Supervisor** | A long-running process on the Overlord that manages the lifecycle of streaming ingestion tasks (e.g., Kafka, Kinesis). | `org.apache.druid.indexing.overlord.supervisor.StreamSupervisor` [indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/supervisor/SeekableStreamSupervisor.java:61-61]() |
| **TaskLockbox** | The component responsible for managing locks on intervals for specific datasources to ensure atomicity and consistency during ingestion. | `org.apache.druid.indexing.overlord.TaskLockbox` [indexing-service/src/main/java/org/apache/druid/indexing/overlord/TaskLockbox.java:1-1]() |
| **Handoff** | The process where a Real-time task finishes building a segment, persists it to Deep Storage, and signals a Historical node to load it. | Logic often resides in `SeekableStreamIndexTaskRunner` [indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/SeekableStreamIndexTaskRunner.java:75-75]() |
| **Deep Storage** | Distributed storage (S3, HDFS, GCS) where segments are permanently stored. | Configured via `druid.storage.type` [docs/configuration/index.md:68-68]() |
| **Compaction** | A maintenance task that merges small segments into larger ones to improve query performance. | `org.apache.druid.indexing.common.task.CompactionTask` [indexing-service/src/main/java/org/apache/druid/indexing/common/task/CompactionTask.java:1-1]() |

**Sources:** [indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/supervisor/SeekableStreamSupervisor.java:50-80](), [docs/configuration/index.md:60-70](), [indexing-service/src/main/java/org/apache/druid/indexing/common/task/CompactionTask.java:1-50]()

---

## Segment Lifecycle

Segments are the core data format in Druid. Understanding their state transitions is critical for debugging data visibility issues.

### Segment State Flow
The following diagram maps the logical states of data to the code entities that manage them.

**Title: Segment Lifecycle Implementation**
```mermaid
graph TD
    subgraph "Real-time Node (Peon)"
        A["IncrementalIndex"] -- "Persist" --> B["QueryableIndex (Local Disk)"]
    end

    subgraph "Metadata & Storage"
        B -- "Task.pushSegments()" --> C["Deep Storage (S3/HDFS)"]
        B -- "IndexerSQLMetadataStorageCoordinator.announceHistoricalSegment()" --> D[("Metadata Store (MySQL/PostgreSQL)")]
    end

    subgraph "Historical Node"
        D -- "Coordinator Duty: LoadRule" --> E["SegmentLocalCacheManager"]
        E -- "Download" --> F["QueryableIndex (Local Disk)"]
    end

    style D stroke-dasharray: 5 5
```
**Sources:** [server/src/main/java/org/apache/druid/metadata/IndexerSQLMetadataStorageCoordinator.java:1-100](), [indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/SeekableStreamIndexTaskRunner.java:1-50]()

---

## Query Engine Terminology

Druid supports both Native queries (JSON-based) and SQL queries (translated via Calcite).

*   **Broker**: The entry point for queries. It routes queries to data-holding nodes and merges results. [server/pom.xml:24-26]()
*   **DruidRel**: A Calcite `RelNode` that represents a Druid query during the SQL planning phase. [sql/src/main/java/org/apache/druid/sql/calcite/rel/DruidQuery.java:1-1]()
*   **RowSignature**: Defines the column names and types for a set of rows, used extensively in the query engine to handle schema-on-read. `org.apache.druid.segment.column.RowSignature` [sql/src/test/java/org/apache/druid/sql/calcite/CalciteQueryTest.java:120-120]()
*   **Virtual Column**: A column generated at query time using expressions, not stored on disk. `org.apache.druid.segment.VirtualColumn` [sql/src/test/java/org/apache/druid/sql/calcite/CalciteQueryTest.java:116-116]()
*   **MSQ (Multi-Stage Query)**: An engine that allows Druid to run complex, long-running queries (like `INSERT` or `REPLACE`) using the task system. [services/pom.xml:62-64]()
*   **DART (Druid Async Real-Time)**: The interactive query engine used for high-performance async analytics. [services/pom.xml:62-64]()

**Sources:** [sql/src/test/java/org/apache/druid/sql/calcite/CalciteQueryTest.java:100-130](), [server/pom.xml:20-40](), [services/pom.xml:60-65]()

---

## Metadata and Coordination

Druid relies on a metadata store and ZooKeeper for cluster-wide coordination.

**Title: Coordination and Discovery Entities**
```mermaid
graph LR
    subgraph "ZooKeeper (Service Discovery)"
        ZK["CuratorFramework"] --- AN["Announcer"]
        AN --- DR["DruidNodeDiscovery"]
    end

    subgraph "Metadata Store (Relational DB)"
        SQL["IndexerSQLMetadataStorageCoordinator"] --- SEG["druid_segments table"]
        SQL --- TASKS["druid_tasks table"]
    end

    subgraph "Coordinator Service"
        CD["CoordinatorDuty"] --> SQL
        CD --> ZK
    end

    style ZK stroke-width:2px
    style SQL stroke-width:2px
```

### Key Metadata Classes
*   **IndexerSQLMetadataStorageCoordinator**: The primary interface for interacting with the segment and task metadata in the SQL database. [server/src/main/java/org/apache/druid/metadata/IndexerSQLMetadataStorageCoordinator.java:1-1]()
*   **SqlSegmentsMetadataQuery**: Used to perform complex queries against the `druid_segments` table, such as finding used or unused segments. [server/src/main/java/org/apache/druid/metadata/SqlSegmentsMetadataQuery.java:1-1]()
*   **MetadataSupervisorManager**: Manages the persistence of Supervisor specs (e.g., Kafka ingestion configs) in the metadata store. [indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/supervisor/SeekableStreamSupervisor.java:97-97]()
*   **TaskQueue**: Manages the lifecycle of tasks in the Overlord, including submission and status updates. [indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/supervisor/SeekableStreamSupervisor.java:56-56]()

**Sources:** [server/src/main/java/org/apache/druid/metadata/IndexerSQLMetadataStorageCoordinator.java:1-50](), [indexing-service/src/main/java/org/apache/druid/indexing/seekablestream/supervisor/SeekableStreamSupervisor.java:90-100](), [server/src/main/java/org/apache/druid/metadata/SqlSegmentsMetadataQuery.java:1-50]()

---

## Technical Abbreviations

| Abbreviation | Full Term | Context |
| :--- | :--- | :--- |
| **HLL** | HyperLogLog | Cardinality estimation aggregator. [website/.spelling:125-125]() |
| **MV** | Multi-Value | Refers to columns containing arrays of strings. [website/.spelling:205-205]() |
| **TTFB** | Time To First Byte | Metric measuring query latency between Broker and data nodes. [docs/operations/metrics.md:61-61]() |
| **MSQ** | Multi-Stage Query | SQL-based ingestion and heavy query engine. [website/.spelling:202-202]() |
| **ZK** | ZooKeeper | Used for leader election and service discovery. [docs/configuration/index.md:128-135]() |
| **DART** | Druid Async Real-Time | Interactive query engine concepts. [services/pom.xml:62-64]() |
| **EXTERN** | External Table Function | SQL syntax to read data from external sources (S3, GCS, etc.). [docs/multi-stage-query/reference.md:40-42]() |

**Sources:** [website/.spelling:100-270](), [docs/operations/metrics.md:50-70](), [docs/configuration/index.md:130-140](), [docs/multi-stage-query/reference.md:30-60]()