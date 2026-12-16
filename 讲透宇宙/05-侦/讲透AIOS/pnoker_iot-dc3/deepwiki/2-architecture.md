<!-- source: DeepWiki mcp.deepwiki.com · repo pnoker/iot-dc3 · page 2 Architecture · fetched 2026-11-16 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE.txt](LICENSE.txt)
- [Makefile](Makefile)
- [README.ai.md](README.ai.md)
- [README.es.md](README.es.md)
- [README.ja.md](README.ja.md)
- [README.ko.md](README.ko.md)
- [README.md](README.md)
- [README.ru.md](README.ru.md)
- [README.vi.md](README.vi.md)
- [README.zh.md](README.zh.md)
- [dc3-center/dc3-center-auth/pom.xml](dc3-center/dc3-center-auth/pom.xml)
- [dc3-center/dc3-center-data/pom.xml](dc3-center/dc3-center-data/pom.xml)
- [dc3-center/dc3-center-manager/pom.xml](dc3-center/dc3-center-manager/pom.xml)
- [dc3-center/pom.xml](dc3-center/pom.xml)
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
- [dc3-driver/dc3-driver-listening-virtual/pom.xml](dc3-driver/dc3-driver-listening-virtual/pom.xml)
- [dc3-driver/dc3-driver-modbus-tcp/pom.xml](dc3-driver/dc3-driver-modbus-tcp/pom.xml)
- [dc3-driver/dc3-driver-mqtt/pom.xml](dc3-driver/dc3-driver-mqtt/pom.xml)
- [dc3-driver/dc3-driver-opc-da/pom.xml](dc3-driver/dc3-driver-opc-da/pom.xml)
- [dc3-driver/dc3-driver-opc-ua/pom.xml](dc3-driver/dc3-driver-opc-ua/pom.xml)
- [dc3-driver/dc3-driver-plcs7/pom.xml](dc3-driver/dc3-driver-plcs7/pom.xml)
- [dc3-driver/dc3-driver-virtual/pom.xml](dc3-driver/dc3-driver-virtual/pom.xml)
- [dc3-driver/pom.xml](dc3-driver/pom.xml)
- [dc3-gateway/pom.xml](dc3-gateway/pom.xml)
- [dc3/bin/changelog.py](dc3/bin/changelog.py)
- [dc3/doc/CHANGE.md](dc3/doc/CHANGE.md)
- [dc3/doc/DEPLOYMENT.md](dc3/doc/DEPLOYMENT.md)
- [dc3/doc/README.md](dc3/doc/README.md)
- [dc3/doc/TITLE.md](dc3/doc/TITLE.md)
- [dc3/doc/USAGE.md](dc3/doc/USAGE.md)
- [docs/design/mq-abstraction.md](docs/design/mq-abstraction.md)
- [pom.xml](pom.xml)

</details>



This document provides a comprehensive description of the IoT-DC3 platform architecture, detailing its high-level design, component organization, and interaction patterns. The architecture documentation serves as a technical reference to understand how the platform is structured to support IoT device connectivity, data collection, and AI-powered orchestration.

For implementation details of specific components, refer to [System Components](#2.1) and [Data Flow](#2.2).

## High-Level Architecture Overview

IoT-DC3 (Distributed Cloud Control Center) is an open-source, AI-ready distributed IoT platform built on a six-layer microservice architecture using **Spring Boot 4** and **Spring Cloud 2025** [[pom.xml:70-71]](). The platform is designed to be cloud-native, scalable, and extensible, supporting 36+ industrial and IoT protocols [[README.md:99-109]]().

```mermaid
graph TB
    subgraph "Client Layer"
        WebClient["dc3-web (Vue 3)"]
        MobileClient["Mobile/App"]
        AIClient["AI Agents/Assistants"]
    end
    
    subgraph "Gateway Layer"
        Gateway["dc3-gateway (Spring Cloud Gateway)"]
    end
    
    subgraph "Center Layer (Logic)"
        Auth["dc3-center-auth"]
        Manager["dc3-center-manager"]
        Data["dc3-center-data"]
        Agentic["dc3-center-agentic (AI)"]
    end
    
    subgraph "Message Bus & Storage Layer"
        MQ["Message Broker (RabbitMQ/Kafka)"]
        TSDB["TSDB (TimescaleDB/InfluxDB)"]
        RDB["Relational DB (PostgreSQL/MySQL)"]
    end
    
    subgraph "Driver Layer"
        SDK["Driver SDK"]
        Drivers["36+ Protocol Drivers"]
    end
    
    subgraph "Device Layer"
        IoTDevices["Industrial/IoT Devices"]
    end
    
    ClientLayer --> GatewayLayer
    GatewayLayer --> CenterLayer
    CenterLayer <--> MessageBusLayer
    CenterLayer <--> DriverLayer
    DriverLayer <--> DeviceLayer
```

**Architecture Principles**
*   **Layered Separation**: The platform follows a strict DO/BO/VO model to separate persistence, business logic, and API shapes [[README.md:88-90]]().
*   **Facade Pattern**: Cross-service calls are strictly handled through Facade interfaces, primarily using gRPC with Protobuf serialization [[AGENTS.md:80-82]](), [[README.md:130-131]]().
*   **Tenant Isolation**: End-to-end isolation across databases, caches, and API paths [[AGENTS.md:115-120]]().
*   **AI-Ready**: An integrated Agentic Center built on **Spring AI** allows LLMs to interact with IoT devices via Tool Calling [[README.md:112-123]]().

Sources: [README.md:78-90](), [AGENTS.md:68-93](), [pom.xml:70-72]()

## Core Components

The IoT-DC3 platform consists of several core microservices and infrastructure modules. For a detailed breakdown of each service, its ports, and dependencies, see [System Components](#2.1).

### System Mapping: Logic to Code

The following diagram maps high-level system functions to their specific code modules and service implementations.

```mermaid
graph TD
    subgraph "dc3-center (Core Logic)"
        AuthService["dc3-center-auth"]
        ManagerService["dc3-center-manager"]
        DataService["dc3-center-data"]
        AgenticService["dc3-center-agentic"]
    end

    subgraph "dc3-common (Shared Libs)"
        SDK["dc3-common-driver"]
        Models["dc3-common-model"]
        Facade["dc3-common-facade"]
    end

    subgraph "Infrastructure Adapters"
        MQAdapter["dc3-mq"]
        TSDBAdapter["dc3-tsdb"]
        DBAdapter["dc3-db"]
    end

    AuthService --- Facade
    ManagerService --- Facade
    DataService --- MQAdapter
    AgenticService --- Facade
    SDK --- MQAdapter
```

### Component Roles
*   **Gateway (`dc3-gateway`)**: Unified entry point for HTTP traffic, handling routing, rate limiting, and initial authentication [[dc3-gateway/pom.xml:38-41]]().
*   **Auth Center (`dc3-center-auth`)**: Manages tenants, users, roles, and tokens using JWT and RBAC [[AGENTS.md:35]]().
*   **Manager Center (`dc3-center-manager`)**: The "Source of Truth" for metadata, managing drivers, devices, profiles, and points [[AGENTS.md:36]]().
*   **Data Center (`dc3-center-data`)**: Ingests point values from drivers via RabbitMQ and provides query/command APIs [[dc3-center/dc3-center-data/pom.xml:31-34]]().
*   **Agentic Center (`dc3-center-agentic`)**: Orchestrates AI workflows, connecting LLMs to the IoT environment for natural-language operations [[AGENTS.md:38]]().
*   **Drivers (`dc3-driver-*`)**: Protocol-specific adapters built on the `dc3-common-driver` SDK [[dc3-driver/pom.xml:31-33]]().

Sources: [AGENTS.md:31-40](), [dc3-center/pom.xml:35-39](), [dc3-gateway/pom.xml:38-41]()

## Data and Communication Flow

IoT-DC3 utilizes a hybrid communication model to balance performance and flexibility. For a deep dive into specific pipelines, see [Data Flow](#2.2).

### Communication Protocols
1.  **gRPC (Inter-Service)**: Used for internal service-to-service communication to ensure high performance and type safety [[AGENTS.md:49]]().
2.  **REST/WebFlux (External)**: Used by the `dc3-web` frontend and third-party clients to interact with the platform via the gateway [[AGENTS.md:73]]().
3.  **AMQP/MQTT (Data Ingestion)**: Drivers report telemetry data asynchronously through the message bus [[README.md:134-137]]().
4.  **Model Context Protocol (MCP)**: Used by the Agentic center to integrate with AI models and tools [[README.md:42]]().

### Bridging Code to Data Flow

This diagram illustrates how data travels through specific code entities during a standard telemetry ingestion cycle.

```mermaid
sequenceDiagram
    participant Device as "Physical Device"
    participant Driver as "dc3-driver-modbus-tcp"
    participant SDK as "dc3-common-driver"
    participant MQ as "dc3-mq-rabbitmq"
    participant Data as "dc3-center-data"
    participant TSDB as "dc3-tsdb-timescaledb"

    Device->>Driver: Raw Protocol Data
    Driver->>SDK: DriverCustomService.read()
    SDK->>MQ: BrokerAdapter.publish(MqTopic.POINT_VALUE)
    MQ->>Data: Message Listener
    Data->>TSDB: TsdbStore.savePointValue()
```

Sources: [README.md:126-137](), [AGENTS.md:73-82](), [dc3-center/dc3-center-data/pom.xml:31-34]()

## Deployment Architecture

The platform is designed for cloud-native deployment using **Docker**, **Kubernetes**, and **Helm**.

*   **Containerization**: Every service includes a multi-stage `Dockerfile` [[AGENTS.md:21]]().
*   **Orchestration**: Managed via `docker-compose` for development and Helm charts for production [[Makefile:25]]().
*   **Pluggable Infrastructure**: The platform uses SPI-based abstractions for MQ (`dc3-mq`), TSDB (`dc3-tsdb`), and RDB (`dc3-db`), allowing users to swap providers (e.g., RabbitMQ vs Kafka) without changing core logic [[AGENTS.md:58-60]]().

For setup instructions, see [Deployment](#5).

Sources: [Makefile:21-26](), [AGENTS.md:57-61](), [pom.xml:95-96]()

---

