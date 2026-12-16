<!-- source: DeepWiki mcp.deepwiki.com · repo pnoker/iot-dc3 · page 7 Infrastructure Abstractions · fetched 2026-11-16 -->

# Infrastructure Abstractions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dc3-common/dc3-common-api/pom.xml](dc3-common/dc3-common-api/pom.xml)
- [dc3-common/dc3-common-auth/pom.xml](dc3-common/dc3-common-auth/pom.xml)
- [dc3-common/dc3-common-constant/pom.xml](dc3-common/dc3-common-constant/pom.xml)
- [dc3-common/dc3-common-dal/pom.xml](dc3-common/dc3-common-dal/pom.xml)
- [dc3-common/dc3-common-data/pom.xml](dc3-common/dc3-common-data/pom.xml)
- [dc3-common/dc3-common-driver/pom.xml](dc3-common/dc3-common-driver/pom.xml)
- [dc3-common/dc3-common-gateway/pom.xml](dc3-common/dc3-common-gateway/pom.xml)
- [dc3-common/dc3-common-manager/pom.xml](dc3-common/dc3-common-manager/pom.xml)
- [dc3-common/dc3-common-model/pom.xml](dc3-common/dc3-common-model/pom.xml)
- [dc3-common/dc3-common-mqtt/pom.xml](dc3-common/dc3-common-mqtt/pom.xml)
- [dc3-common/dc3-common-public/pom.xml](dc3-common/dc3-common-public/pom.xml)
- [dc3-common/dc3-common-thread/pom.xml](dc3-common/dc3-common-thread/pom.xml)
- [dc3-common/dc3-common-web/pom.xml](dc3-common/dc3-common-web/pom.xml)
- [dc3-common/pom.xml](dc3-common/pom.xml)
- [dc3-db/dc3-db-core/README.md](dc3-db/dc3-db-core/README.md)
- [dc3-db/dc3-db-mariadb/README.md](dc3-db/dc3-db-mariadb/README.md)
- [dc3-db/dc3-db-mysql/README.md](dc3-db/dc3-db-mysql/README.md)
- [dc3-db/dc3-db-postgres/README.md](dc3-db/dc3-db-postgres/README.md)
- [dc3-db/dc3-db-tck/README.md](dc3-db/dc3-db-tck/README.md)
- [dc3-mq/dc3-mq-activemq/README.md](dc3-mq/dc3-mq-activemq/README.md)
- [dc3-mq/dc3-mq-core/README.md](dc3-mq/dc3-mq-core/README.md)
- [dc3-mq/dc3-mq-kafka/README.md](dc3-mq/dc3-mq-kafka/README.md)
- [dc3-mq/dc3-mq-mqtt/README.md](dc3-mq/dc3-mq-mqtt/README.md)
- [dc3-mq/dc3-mq-pulsar/README.md](dc3-mq/dc3-mq-pulsar/README.md)
- [dc3-mq/dc3-mq-rabbitmq/README.md](dc3-mq/dc3-mq-rabbitmq/README.md)
- [dc3-tsdb/dc3-tsdb-tck/pom.xml](dc3-tsdb/dc3-tsdb-tck/pom.xml)
- [dc3-tsdb/dc3-tsdb-tck/src/test/java/io/github/pnoker/common/tsdb/tck/TdengineContractTest.java](dc3-tsdb/dc3-tsdb-tck/src/test/java/io/github/pnoker/common/tsdb/tck/TdengineContractTest.java)
- [dc3-tsdb/dc3-tsdb-tdengine/pom.xml](dc3-tsdb/dc3-tsdb-tdengine/pom.xml)
- [dc3-tsdb/dc3-tsdb-tdengine/src/main/java/io/github/pnoker/common/tsdb/tdengine/TdengineTsdbStore.java](dc3-tsdb/dc3-tsdb-tdengine/src/main/java/io/github/pnoker/common/tsdb/tdengine/TdengineTsdbStore.java)
- [dc3-tsdb/dc3-tsdb-tdengine/src/main/java/io/github/pnoker/common/tsdb/tdengine/config/TdengineTsdbAutoConfiguration.java](dc3-tsdb/dc3-tsdb-tdengine/src/main/java/io/github/pnoker/common/tsdb/tdengine/config/TdengineTsdbAutoConfiguration.java)
- [dc3-tsdb/dc3-tsdb-tdengine/src/main/java/io/github/pnoker/common/tsdb/tdengine/config/TdengineTsdbProperties.java](dc3-tsdb/dc3-tsdb-tdengine/src/main/java/io/github/pnoker/common/tsdb/tdengine/config/TdengineTsdbProperties.java)
- [dc3-tsdb/dc3-tsdb-tdengine/src/main/resources/META-INF/spring/org.springframework.boot.autoconfigure.AutoConfiguration.imports](dc3-tsdb/dc3-tsdb-tdengine/src/main/resources/META-INF/spring/org.springframework.boot.autoconfigure.AutoConfiguration.imports)
- [dc3-tsdb/pom.xml](dc3-tsdb/pom.xml)
- [docs/design/mq-abstraction.md](docs/design/mq-abstraction.md)
- [docs/design/tsdb-abstraction.md](docs/design/tsdb-abstraction.md)

</details>



IoT-DC3 utilizes a pluggable infrastructure architecture to ensure the platform remains vendor-neutral and adaptable to various deployment environments. By abstracting the messaging, time-series storage, and relational database layers, the platform allows users to swap underlying technologies (e.g., switching from RabbitMQ to Kafka or TimescaleDB to TDengine) without modifying business logic [docs/design/mq-abstraction.md:14-17](), [docs/design/tsdb-abstraction.md:21-25]().

### Infrastructure Layering Model

The following diagram illustrates how business modules interact with infrastructure through standardized **Ports** (Core modules) and **Adapters**.

**Infrastructure Bridge: Code Entity Space**
```mermaid
graph TD
    subgraph "Business Space"
        [dc3-center-data]
        [dc3-center-manager]
        [dc3-common-driver]
    end

    subgraph "Infrastructure Port (SPI)"
        MQ_PORT["dc3-mq-core"]
        TSDB_PORT["dc3-tsdb-core"]
        DB_PORT["dc3-db-core"]
    end

    subgraph "Adapters (Implementation)"
        MQ_PORT --> MQ_RABBIT["dc3-mq-rabbitmq"]
        MQ_PORT --> MQ_KAFKA["dc3-mq-kafka"]
        
        TSDB_PORT --> TSDB_TIMESCALE["dc3-tsdb-timescale"]
        TSDB_PORT --> TSDB_TDENGINE["dc3-tsdb-tdengine"]
        
        DB_PORT --> DB_POSTGRES["dc3-db-postgres"]
        DB_PORT --> DB_MYSQL["dc3-db-mysql"]
    end

    [dc3-center-data] -.-> MQ_PORT
    [dc3-center-data] -.-> TSDB_PORT
    [dc3-center-manager] -.-> DB_PORT
```
**Sources:** [dc3-common/dc3-common-data/pom.xml:96-109](), [dc3-common/dc3-common-manager/pom.xml:104-121](), [docs/design/mq-abstraction.md:19-24](), [docs/design/tsdb-abstraction.md:20-25]().

---

## Message Broker Abstraction (MQ)

The **MQ Port** (`dc3-mq-core`) abstracts the asynchronous communication plane between the center services and device drivers [docs/design/mq-abstraction.md:7-8](). It replaces direct dependencies on Spring AMQP with a logical messaging model that supports various brokers through the `BrokerAdapter` SPI.

*   **Supported Adapters:** RabbitMQ (Default), Kafka, Pulsar, ActiveMQ, and MQTT 5 [docs/design/mq-abstraction.md:5-8]().
*   **Key Concepts:** Logical topics, load-balanced vs. broadcast subscriptions, and publisher confirmations [docs/design/mq-abstraction.md:19-21]().
*   **Reliability:** Complemented by a mandatory SQLite outbox in the driver layer to ensure durability during broker outages [docs/design/mq-abstraction.md:34-37]().

For details, see [Message Broker Abstraction (MQ)](#7.1).

**Sources:** [docs/design/mq-abstraction.md:1-38](), [dc3-common/dc3-common-driver/pom.xml:81-84]().

---

## Time-Series Database Abstraction (TSDB)

The **TSDB Port** (`dc3-tsdb-core`) handles telemetry data storage and historical analysis. It decouples the platform from specific SQL dialects (like TimescaleDB's `time_bucket`) by providing a unified API for sequence appending, bucketed aggregation, and range queries [docs/design/tsdb-abstraction.md:20-25]().

*   **Supported Adapters:** TimescaleDB (Default), TDengine, InfluxDB, and IoTDB [docs/design/tsdb-abstraction.md:8]().
*   **Data Strategy:** TSDBs are used exclusively for **historical telemetry**, while the "latest value" projection is maintained in the relational database to facilitate complex metadata joins [docs/design/tsdb-abstraction.md:28-30]().
*   **Implementation Example:** The `TdengineTsdbStore` implements the `TsdbStore` SPI, mapping logical series (Tenant/Device/Point) to deterministic subtables [dc3-tsdb/dc3-tsdb-tdengine/src/main/java/io/github/pnoker/common/tsdb/tdengine/TdengineTsdbStore.java:38-44]().

For details, see [Time-Series Database Abstraction (TSDB)](#7.2).

**Sources:** [docs/design/tsdb-abstraction.md:1-32](), [dc3-tsdb/dc3-tsdb-tdengine/src/main/java/io/github/pnoker/common/tsdb/tdengine/TdengineTsdbStore.java:21-44]().

---

## Relational Database Layer (DB)

The **DB Layer** (`dc3-db`) provides the foundation for relational data, including device metadata, user permissions, and platform configurations. It utilizes MyBatis-Plus for Object-Relational Mapping (ORM) and includes multi-tenant filtering at the SQL level.

*   **Supported Databases:** PostgreSQL (Default) and MySQL [dc3-db/dc3-db-postgres/README.md](), [dc3-db/dc3-db-mysql/README.md]().
*   **Multi-Tenancy:** Implemented via a `TenantLineHandler` that automatically appends `tenant_id` filters to outgoing queries.
*   **Initialization:** Each adapter provides schema initialization scripts (e.g., `05-iot-dc3-history.sql`) to set up the required tables and indexes [docs/design/tsdb-abstraction.md:49-56]().

For details, see [Relational Database Layer (DB)](#7.3).

**Sources:** [dc3-common/dc3-common-public/pom.xml:81-89](), [docs/design/tsdb-abstraction.md:49-57]().

---

## Technical Compatibility Kit (TCK)

To ensure that third-party or community-contributed adapters meet platform requirements, IoT-DC3 provides a **TCK (Technical Compatibility Kit)** for each abstraction layer.

| TCK Suite | Target SPI | Example Test Class |
| :--- | :--- | :--- |
| **MQ TCK** | `BrokerAdapter` | `RabbitMqContractTest` |
| **TSDB TCK** | `TsdbStore` | `TdengineContractTest` |
| **DB TCK** | `Repository` | `PostgresContractTest` |

These suites use **Testcontainers** to run behavior-equivalence tests against real infrastructure instances, ensuring that an adapter handles edge cases like microsecond precision or bucketed gaps correctly [dc3-tsdb/dc3-tsdb-tck/src/test/java/io/github/pnoker/common/tsdb/tck/TdengineContractTest.java:22-25](), [docs/design/tsdb-abstraction.md:22-24]().

**Sources:** [docs/design/mq-abstraction.md:22-24](), [docs/design/tsdb-abstraction.md:5](), [dc3-tsdb/dc3-tsdb-tdengine/src/main/java/io/github/pnoker/common/tsdb/tdengine/TdengineTsdbStore.java:43-45]().

---

