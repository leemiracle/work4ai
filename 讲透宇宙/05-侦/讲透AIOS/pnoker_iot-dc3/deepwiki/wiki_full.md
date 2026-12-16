# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [COPYRIGHT](COPYRIGHT)
- [LICENSE-AGPL.txt](LICENSE-AGPL.txt)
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
- [SECURITY.md](SECURITY.md)
- [dc3-center/dc3-center-auth/pom.xml](dc3-center/dc3-center-auth/pom.xml)
- [dc3-center/dc3-center-data/pom.xml](dc3-center/dc3-center-data/pom.xml)
- [dc3-center/dc3-center-manager/pom.xml](dc3-center/dc3-center-manager/pom.xml)
- [dc3-center/pom.xml](dc3-center/pom.xml)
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
- [pom.xml](pom.xml)

</details>



IoT DC3 (Distributed Cloud Control Center) is a fully open-source, AI-ready distributed IoT platform designed for industrial automation and smart connectivity [pom.xml:30-34](). Built on a cloud-native foundation using **Java 21**, **Spring Boot 4**, and **Spring Cloud 2025**, it provides a scalable framework for connecting devices, collecting data organized for AI, and orchestrating closed-loop industrial actions [README.md:25-33]().

The platform bridges the gap between diverse field devices and high-level applications by providing a standardized six-layer microservice architecture, a robust Driver SDK for protocol abstraction, and a specialized Agentic Center for LLM-powered operations [README.md:78-86]().

## Purpose and Scope

IoT DC3 serves as a complete industrial IoT solution with the following primary objectives:

- **Multi-Protocol Connectivity**: Support for 36+ industrial, IoT, and data bridging protocols [README.md:97-109]().
- **AI-Powered Operations**: Integrating Large Language Models (LLMs) for natural-language device queries, intelligent alarm analysis, and automated tool calling [README.md:112-123]().
- **Cloud-Native Architecture**: Leveraging gRPC for efficient inter-service communication and stateless design for horizontal scaling [README.md:124-133]().
- **Enterprise Security**: End-to-end tenant isolation across databases, caches, and API paths [README.md:88-90]().
- **Pluggable Infrastructure**: Abstracted layers for Message Brokers (MQ) and Time-Series Databases (TSDB) to prevent vendor lock-in [README.md:134-137]().

Sources: [README.md:30-44](), [pom.xml:30-34](), [AGENTS.md:31-40]()

## Platform Architecture

IoT DC3 follows a strictly layered microservice design. Business modules typically follow a reactive flow: `Controller (WebFlux) -> Service (BO) -> Manager (DO) -> Mapper (SQL)` [AGENTS.md:68-73]().

### The Six-Layer Architecture

```mermaid
flowchart TB
    subgraph "Client_Layer"
        WebUI["dc3-web (Vue 3/TS)"]
        MobileApp["Mobile Applications"]
        ThirdParty["Third-Party API Clients"]
    end
    
    subgraph "Gateway_Layer"
        Gateway["dc3-gateway (Spring Cloud Gateway)"]
    end
    
    subgraph "Center_Services_Layer"
        Auth["dc3-center-auth"]
        Manager["dc3-center-manager"]
        Data["dc3-center-data"]
        Agentic["dc3-center-agentic (AI)"]
    end
    
    subgraph "Message_Bus_Layer"
        Broker["Pluggable MQ (RabbitMQ/Kafka/Pulsar)"]
    end
    
    subgraph "Driver_Layer"
        SDK["Driver SDK"]
        Modbus["dc3-driver-modbus"]
        MQTT["dc3-driver-mqtt"]
        OPCUA["dc3-driver-opc-ua"]
        Others["30+ Other Drivers"]
    end
    
    subgraph "Perception_Layer"
        Devices["Field Devices / Sensors / PLCs"]
    end
    
    Client_Layer --> Gateway_Layer
    Gateway_Layer --> Center_Services_Layer
    Center_Services_Layer <--> Message_Bus_Layer
    Message_Bus_Layer <--> Driver_Layer
    Driver_Layer <--> Perception_Layer
```

Sources: [README.md:78-86](), [AGENTS.md:31-40](), [AGENTS.md:70-74]()

## Core System Components

The system is composed of specialized microservices that communicate primarily via gRPC and asynchronous messaging [README.md:84-90]().

### Center Services
- **Auth Center (`dc3-center-auth`)**: Handles tenant, user, role, and resource management. It manages API authorization and token issuance [AGENTS.md:35]().
- **Manager Center (`dc3-center-manager`)**: The metadata core. It manages drivers, devices, points, profiles, and their associated configurations [AGENTS.md:36]().
- **Data Center (`dc3-center-data`)**: Responsible for point-value ingestion, historical queries, command dispatching, and dashboarding [AGENTS.md:37]().
- **Agentic Center (`dc3-center-agentic`)**: Built on **Spring AI**, it enables AI-assisted operations through OpenAI-compatible APIs, supporting tool calling for device interaction [README.md:114-123]().

### Gateway and Drivers
- **Gateway (`dc3-gateway`)**: The unified HTTP entry point providing routing, authentication filters, and rate limiting [AGENTS.md:34]().
- **Drivers (`dc3-driver-*`)**: Protocol adapters built on the shared Driver SDK. They translate field protocols into the internal DC3 data model [AGENTS.md:39]().

Sources: [AGENTS.md:31-40](), [dc3-center/pom.xml:68-74](), [dc3-gateway/pom.xml:38-41]()

## Data and Command Flow

IoT DC3 separates telemetry ingestion from command execution. Telemetry flows from drivers to the data center via the message bus, while commands flow from the data center back to drivers [README.md:134-137]().

### Natural Language to Code Entity Mapping

This diagram maps high-level user actions to the specific code entities and gRPC/MQ interfaces that handle them.

```mermaid
sequenceDiagram
    participant User as "User / AI Agent"
    participant Web as "dc3-web (Vue)"
    participant Gtw as "dc3-gateway"
    participant Agt as "dc3-center-agentic"
    participant Dat as "dc3-center-data"
    participant Mng as "dc3-center-manager"
    participant MQ as "Broker (RabbitMQ)"
    participant Drv as "dc3-driver-modbus"

    User->>Web: "Turn on Device A"
    Web->>Gtw: POST /data/command
    Gtw->>Dat: Forward to DeviceCommandController
    Dat->>Mng: gRPC: GetDevice(deviceId)
    Mng-->>Dat: Return DeviceMetadataDTO
    Dat->>MQ: Publish: DeviceCommandMetadata
    MQ->>Drv: Consumer: onReceiveCommand()
    Drv->>Drv: DriverCustomService.write()
    Drv-->>MQ: Publish: CommandResponse
    MQ-->>Dat: Update Command Status
    Dat-->>User: R.ok("Command Sent")
```

Sources: [AGENTS.md:31-40](), [dc3-center/dc3-center-data/pom.xml:31-34](), [README.md:134-137]()

## Technical Foundation

### Core Frameworks
- **Java 21**: Utilizing modern language features [pom.xml:65]().
- **Spring Boot 4.0.7 & Spring Cloud 2025.1.2**: For service governance and configuration [pom.xml:70-71]().
- **Spring AI 2.0.0**: Powering the Agentic Center [pom.xml:72]().
- **gRPC & Protobuf**: High-performance internal RPC [pom.xml:84-86]().

### Storage & Messaging
- **Relational DB**: PostgreSQL (with TimescaleDB for time-series, pgvector for AI embeddings, and Apache AGE for graph data) [README.md:84-86]().
- **Message Broker**: Pluggable support for RabbitMQ, Kafka, and Pulsar via `dc3-mq` [AGENTS.md:58]().
- **TSDB**: Pluggable support for InfluxDB, TDengine, and TimescaleDB via `dc3-tsdb` [AGENTS.md:59]().

Sources: [pom.xml:63-145](), [README.md:84-86](), [AGENTS.md:58-60]()

## Key Components Reference

| Component | Code Path | Port (Default) | Role |
| :--- | :--- | :--- | :--- |
| **Gateway** | `dc3-gateway/` | 8000 | Unified entry, Routing, Auth Filter |
| **Auth** | `dc3-center/dc3-center-auth/` | 8300 | RBAC, Token, Tenant Management |
| **Manager** | `dc3-center/dc3-center-manager/` | 8400 | Metadata, Device/Driver Registry |
| **Data** | `dc3-center/dc3-center-data/` | 8500 | Point Value Ingestion, Commands |
| **Agentic** | `dc3-center/dc3-center-agentic/` | 8600 | AI Chat, Tool Calling, LLM Orchestration |
| **Driver SDK** | `dc3-common/dc3-common-driver/` | N/A | Framework for custom protocol drivers |

Sources: [AGENTS.md:31-40](), [AGENTS.md:47-64](), [dc3-gateway/pom.xml:38-41]()

## Licensing

IoT DC3 is licensed under the **GNU Affero General Public License v3.0** [pom.xml:49-55](). This ensures the platform remains open-source while allowing for distributed use in cloud environments [README.md:24]().

---

# Page: Architecture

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

# Page: System Components

# System Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dc3-center/dc3-center-agentic/src/main/resources/application.yml](dc3-center/dc3-center-agentic/src/main/resources/application.yml)
- [dc3-center/dc3-center-agentic/src/test/java/io/github/pnoker/center/agentic/AgenticApplicationTest.java](dc3-center/dc3-center-agentic/src/test/java/io/github/pnoker/center/agentic/AgenticApplicationTest.java)
- [dc3-center/dc3-center-auth/src/main/java/io/github/pnoker/center/auth/AuthApplication.java](dc3-center/dc3-center-auth/src/main/java/io/github/pnoker/center/auth/AuthApplication.java)
- [dc3-center/dc3-center-auth/src/main/resources/application-dev.yml](dc3-center/dc3-center-auth/src/main/resources/application-dev.yml)
- [dc3-center/dc3-center-auth/src/main/resources/application-pre.yml](dc3-center/dc3-center-auth/src/main/resources/application-pre.yml)
- [dc3-center/dc3-center-auth/src/main/resources/application-pro.yml](dc3-center/dc3-center-auth/src/main/resources/application-pro.yml)
- [dc3-center/dc3-center-auth/src/main/resources/application-test.yml](dc3-center/dc3-center-auth/src/main/resources/application-test.yml)
- [dc3-center/dc3-center-auth/src/main/resources/application.yml](dc3-center/dc3-center-auth/src/main/resources/application.yml)
- [dc3-center/dc3-center-auth/src/test/java/io/github/pnoker/center/auth/AuthApplicationTest.java](dc3-center/dc3-center-auth/src/test/java/io/github/pnoker/center/auth/AuthApplicationTest.java)
- [dc3-center/dc3-center-data/src/main/java/io/github/pnoker/center/data/DataApplication.java](dc3-center/dc3-center-data/src/main/java/io/github/pnoker/center/data/DataApplication.java)
- [dc3-center/dc3-center-data/src/main/resources/application-dev.yml](dc3-center/dc3-center-data/src/main/resources/application-dev.yml)
- [dc3-center/dc3-center-data/src/main/resources/application-pre.yml](dc3-center/dc3-center-data/src/main/resources/application-pre.yml)
- [dc3-center/dc3-center-data/src/main/resources/application-pro.yml](dc3-center/dc3-center-data/src/main/resources/application-pro.yml)
- [dc3-center/dc3-center-data/src/main/resources/application-test.yml](dc3-center/dc3-center-data/src/main/resources/application-test.yml)
- [dc3-center/dc3-center-data/src/main/resources/application.yml](dc3-center/dc3-center-data/src/main/resources/application.yml)
- [dc3-center/dc3-center-data/src/test/java/io/github/pnoker/center/data/DataApplicationTest.java](dc3-center/dc3-center-data/src/test/java/io/github/pnoker/center/data/DataApplicationTest.java)
- [dc3-center/dc3-center-manager/src/main/java/io/github/pnoker/center/manager/ManagerApplication.java](dc3-center/dc3-center-manager/src/main/java/io/github/pnoker/center/manager/ManagerApplication.java)
- [dc3-center/dc3-center-manager/src/main/resources/application-dev.yml](dc3-center/dc3-center-manager/src/main/resources/application-dev.yml)
- [dc3-center/dc3-center-manager/src/main/resources/application-pre.yml](dc3-center/dc3-center-manager/src/main/resources/application-pre.yml)
- [dc3-center/dc3-center-manager/src/main/resources/application-pro.yml](dc3-center/dc3-center-manager/src/main/resources/application-pro.yml)
- [dc3-center/dc3-center-manager/src/main/resources/application-test.yml](dc3-center/dc3-center-manager/src/main/resources/application-test.yml)
- [dc3-center/dc3-center-manager/src/main/resources/application.yml](dc3-center/dc3-center-manager/src/main/resources/application.yml)
- [dc3-center/dc3-center-manager/src/test/java/io/github/pnoker/center/manager/ManagerApplicationTest.java](dc3-center/dc3-center-manager/src/test/java/io/github/pnoker/center/manager/ManagerApplicationTest.java)
- [dc3-center/dc3-center-single/src/main/java/io/github/pnoker/center/SingleApplication.java](dc3-center/dc3-center-single/src/main/java/io/github/pnoker/center/SingleApplication.java)
- [dc3-center/dc3-center-single/src/main/resources/application-dev.yml](dc3-center/dc3-center-single/src/main/resources/application-dev.yml)
- [dc3-center/dc3-center-single/src/main/resources/application-pre.yml](dc3-center/dc3-center-single/src/main/resources/application-pre.yml)
- [dc3-center/dc3-center-single/src/main/resources/application-pro.yml](dc3-center/dc3-center-single/src/main/resources/application-pro.yml)
- [dc3-center/dc3-center-single/src/main/resources/application-test.yml](dc3-center/dc3-center-single/src/main/resources/application-test.yml)
- [dc3-center/dc3-center-single/src/main/resources/application.yml](dc3-center/dc3-center-single/src/main/resources/application.yml)
- [dc3-center/dc3-center-single/src/test/java/io/github/pnoker/center/SingleApplicationTest.java](dc3-center/dc3-center-single/src/test/java/io/github/pnoker/center/SingleApplicationTest.java)
- [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/config/AgenticProperties.java](dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/config/AgenticProperties.java)
- [dc3-common/dc3-common-agentic/src/main/resources/application-agentic.yml](dc3-common/dc3-common-agentic/src/main/resources/application-agentic.yml)
- [dc3-common/dc3-common-dal/src/main/resources/META-INF/spring/org.springframework.boot.autoconfigure.AutoConfiguration.imports](dc3-common/dc3-common-dal/src/main/resources/META-INF/spring/org.springframework.boot.autoconfigure.AutoConfiguration.imports)
- [dc3-gateway/src/main/java/io/github/pnoker/gateway/GatewayApplication.java](dc3-gateway/src/main/java/io/github/pnoker/gateway/GatewayApplication.java)
- [dc3-gateway/src/main/resources/application.yml](dc3-gateway/src/main/resources/application.yml)

</details>



This page provides a comprehensive overview of the IoT-DC3 platform's core system components and their relationships. It focuses on the primary microservices that form the backbone of the distributed IoT platform, including the gateway, authentication, manager, data, and agentic services.

## Core Service Architecture

The IoT-DC3 platform implements a distributed microservices architecture built on Spring Cloud. The system consists of several key components that work together to provide device management, data collection, authentication, and API access. The platform utilizes a six-layer design, with core services typically exposing both REST endpoints for the gateway and gRPC interfaces for high-performance inter-service communication.

```mermaid
graph TB
    subgraph "Client Layer"
        Web["dc3-web (Vue 3)"]
        Client["External REST Clients"]
    end
    
    subgraph "Gateway Layer"
        Gateway["dc3-gateway<br>Port: 8000"]
    end
    
    subgraph "Core Service Layer"
        Auth["dc3-center-auth<br>Port: 8300 / gRPC: 9300"]
        Manager["dc3-center-manager<br>Port: 8400 / gRPC: 9400"]
        Data["dc3-center-data<br>Port: 8500 / gRPC: 9500"]
        Agentic["dc3-center-agentic<br>Port: 8600 / gRPC: 9600"]
    end
    
    subgraph "Driver Layer"
        Drivers["dc3-driver-*<br>(Modbus, MQTT, OPC UA, etc.)"]
    end
    
    subgraph "Persistence & Middleware"
        Postgres[(PostgreSQL)]
        Redis[(Redis)]
        RabbitMQ[RabbitMQ]
    end
    
    Web & Client --> Gateway
    Gateway -- "REST" --> Auth & Manager & Data & Agentic
    
    Auth -- "JDBC" --> Postgres
    Auth -- "Cache" --> Redis
    
    Manager -- "gRPC" --> Auth
    Manager -- "JDBC" --> Postgres
    Manager -- "AMQP" --> RabbitMQ
    
    Data -- "gRPC" --> Auth & Manager
    Data -- "JDBC/History" --> Postgres
    Data -- "AMQP" --> RabbitMQ
    
    Agentic -- "gRPC" --> Auth & Manager & Data
    
    Drivers -- "AMQP" --> Data
    Drivers -- "gRPC/REST" --> Manager
```

Sources: [dc3-gateway/src/main/resources/application.yml:19-20](), [dc3-center/dc3-center-data/src/main/resources/application.yml:18-28](), [dc3-center/dc3-center-manager/src/main/resources/application.yml:18-28](), [dc3-center/dc3-center-auth/src/main/resources/application.yml:18-28]()

## Gateway Service

The gateway service (`dc3-gateway`) acts as the unified entry point. It uses `AuthenticGatewayFilter` for security and handles dynamic routing to downstream microservices. It also provides an aggregated Swagger UI that federates API documentation from all centers.

*   **Port:** 8000
*   **Implementation:** Spring Cloud Gateway
*   **Key Functions:** Routing, Request ID propagation, Swagger aggregation.

```mermaid
graph LR
    subgraph "dc3-gateway"
        AGF["AuthenticGatewayFilter"]
        Swagger["Swagger Aggregator"]
    end

    Client["Client"] -->|HTTP| AGF
    AGF -->|/auth/**| Auth["dc3-center-auth"]
    AGF -->|/manager/**| Manager["dc3-center-manager"]
    AGF -->|/data/**| Data["dc3-center-data"]
    AGF -->|/agentic/**| Agentic["dc3-center-agentic"]

    Swagger -.->|/v3/api-docs/auth| Auth
    Swagger -.->|/v3/api-docs/manager| Manager
```

Sources: [dc3-gateway/src/main/resources/application.yml:19-60](), [dc3-gateway/src/main/java/io/github/pnoker/gateway/GatewayApplication.java:33-35]()

## Authentication Service

The authentication service (`dc3-center-auth`) manages the platform's RBAC (Role-Based Access Control), users, tenants, and token lifecycles. It provides gRPC facades for other services to verify permissions and retrieve tenant context.

*   **Port:** 8300 (HTTP), 9300 (gRPC)
*   **Database Schema:** `dc3_auth`
*   **Key Classes:** `AuthApplication`

Sources: [dc3-center/dc3-center-auth/src/main/resources/application-dev.yml:27-28](), [dc3-center/dc3-center-auth/src/main/java/io/github/pnoker/center/auth/AuthApplication.java:34-35]()

## Manager Service

The manager service (`dc3-center-manager`) is the metadata core. It stores definitions for drivers, profiles, points, and devices. It acts as the registry for driver instances and manages their lifecycle.

*   **Port:** 8400 (HTTP), 9400 (gRPC)
*   **Database Schema:** `dc3_manager`
*   **Inter-service Dependencies:** Calls `dc3-center-auth` for permission checks and `dc3-center-data` for status synchronization.

Sources: [dc3-center/dc3-center-manager/src/main/resources/application-dev.yml:26-48](), [dc3-center/dc3-center-manager/src/main/java/io/github/pnoker/center/manager/ManagerApplication.java:34-35]()

## Data Service

The data service (`dc3-center-data`) handles the ingestion and processing of point values. It supports batch processing of incoming data and manages historical storage.

*   **Port:** 8500 (HTTP), 9500 (gRPC)
*   **Database Schemas:** `dc3_data` (metadata/state), `dc3_history` (time-series)
*   **Key Configuration:** `dc3.data.point.batch` settings for high-throughput ingestion.

| Property | Default Value | Description |
| :--- | :--- | :--- |
| `batch-size` | 500 | Number of point values per batch |
| `concurrent-consumers` | 4 | Parallel threads for processing |
| `prefetch-count` | 1000 | RabbitMQ prefetch limit |

Sources: [dc3-center/dc3-center-data/src/main/resources/application.yml:33-45](), [dc3-center/dc3-center-data/src/main/resources/application-dev.yml:25-30]()

## Agentic Service

The agentic service (`dc3-center-agentic`) is the AI orchestration layer. It integrates Large Language Models (LLMs) and provides the "Agentic Assistant" interface. It uses the Model Context Protocol (MCP) to allow AI models to interact with DC3 resources (devices, points) as tools.

*   **Port:** 8600 (HTTP), 9600 (gRPC)
*   **Key Configuration:** LLM provider details, MCP server registrations.

Sources: [dc3-center/dc3-center-agentic/src/main/resources/application.yml:18-28](), [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/config/AgenticProperties.java:31-35]()

## Inter-Service Communication Details

The platform primarily uses gRPC for synchronous internal calls. The `dc3.facade.mode` property determines how services interact (typically set to `grpc` in distributed mode).

```mermaid
sequenceDiagram
    participant G as dc3-gateway
    participant M as dc3-center-manager
    participant A as dc3-center-auth
    participant D as dc3-center-data

    G->>M: REST: GET /manager/device/list
    M->>A: gRPC: Authenticate(Token)
    A-->>M: AuthResult(TenantID)
    M->>M: Query DB (Schema: dc3_manager)
    M-->>G: R<List<Device>>
    
    D->>M: gRPC: GetDeviceMetadata(ID)
    M-->>D: DeviceMetadata
```

Sources: [dc3-center/dc3-center-data/src/main/resources/application-dev.yml:39-52](), [dc3-center/dc3-center-manager/src/main/resources/application-dev.yml:35-48](), [dc3-gateway/src/main/resources/application.yml:41-43]()

## Environment Profiles

All components share a consistent profiling strategy to manage configuration across environments:

1.  **dev**: Development environment. Uses non-standard ports (e.g., PostgreSQL on 35432) to avoid local conflicts.
2.  **test**: Integration testing environment.
3.  **pre**: Pre-release/Staging.
4.  **pro**: Production environment. Disables Swagger/OpenAPI and uses standard infrastructure ports.

Sources: [dc3-center/dc3-center-data/src/main/resources/application-dev.yml:19-38](), [dc3-center/dc3-center-data/src/main/resources/application-pro.yml:18-69](), [dc3-gateway/src/main/resources/application.yml:36-39]()

---

# Page: Data Flow

# Data Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dc3-api/dc3-api-data/src/main/protobuf/api/common/data/point_value.proto](dc3-api/dc3-api-data/src/main/protobuf/api/common/data/point_value.proto)
- [dc3-common/dc3-common-agentic/src/test/java/io/github/pnoker/common/agentic/tools/DeviceToolTest.java](dc3-common/dc3-common-agentic/src/test/java/io/github/pnoker/common/agentic/tools/DeviceToolTest.java)
- [dc3-common/dc3-common-agentic/src/test/java/io/github/pnoker/common/agentic/tools/DriverToolTest.java](dc3-common/dc3-common-agentic/src/test/java/io/github/pnoker/common/agentic/tools/DriverToolTest.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/PointValueService.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/PointValueService.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/model/PointValueDO.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/model/PointValueDO.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/PointValueVO.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/PointValueVO.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/grpc/server/CommandHistoryServer.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/grpc/server/CommandHistoryServer.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/grpc/server/EventHistoryServer.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/grpc/server/EventHistoryServer.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/grpc/server/PointValueServer.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/grpc/server/PointValueServer.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/rabbit/DeviceAlarmReceiver.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/rabbit/DeviceAlarmReceiver.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/rabbit/DeviceStateReceiver.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/rabbit/DeviceStateReceiver.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/rabbit/DriverAlarmReceiver.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/rabbit/DriverAlarmReceiver.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/rabbit/DriverStateReceiver.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/rabbit/DriverStateReceiver.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/rabbit/EventReportReceiver.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/rabbit/EventReportReceiver.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/rabbit/PointValueReceiver.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/rabbit/PointValueReceiver.java)
- [dc3-common/dc3-common-data/src/test/java/io/github/pnoker/common/data/grpc/server/PointValueServerTest.java](dc3-common/dc3-common-data/src/test/java/io/github/pnoker/common/data/grpc/server/PointValueServerTest.java)
- [dc3-common/dc3-common-data/src/test/java/io/github/pnoker/common/data/rabbit/PointValueReceiverTest.java](dc3-common/dc3-common-data/src/test/java/io/github/pnoker/common/data/rabbit/PointValueReceiverTest.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/entity/bean/PointValue.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/entity/bean/PointValue.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/init/DriverInitRunner.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/init/DriverInitRunner.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/job/BufferRepublishScheduleJob.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/job/BufferRepublishScheduleJob.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/job/DriverReadScheduleJob.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/job/DriverReadScheduleJob.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/receiver/rabbit/CommandReceiver.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/receiver/rabbit/CommandReceiver.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/receiver/rabbit/PointCommandReceiver.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/receiver/rabbit/PointCommandReceiver.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/DriverCustomService.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/DriverCustomService.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/DriverLifecycle.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/DriverLifecycle.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/DriverMetadataListener.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/DriverMetadataListener.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/DriverProtocol.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/DriverProtocol.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/DriverReadService.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/DriverReadService.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/DriverRegisterService.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/DriverRegisterService.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/DriverScheduleService.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/DriverScheduleService.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/DriverSenderService.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/DriverSenderService.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/DriverWriteService.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/DriverWriteService.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverReadServiceImpl.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverReadServiceImpl.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverRegisterServiceImpl.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverRegisterServiceImpl.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverScheduleServiceImpl.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverScheduleServiceImpl.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverSenderServiceImpl.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverSenderServiceImpl.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverWriteServiceImpl.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverWriteServiceImpl.java)
- [dc3-common/dc3-common-driver/src/test/java/io/github/pnoker/common/driver/job/DeviceHealthScheduleJobTest.java](dc3-common/dc3-common-driver/src/test/java/io/github/pnoker/common/driver/job/DeviceHealthScheduleJobTest.java)
- [dc3-common/dc3-common-driver/src/test/java/io/github/pnoker/common/driver/receiver/rabbit/CommandReceiverTest.java](dc3-common/dc3-common-driver/src/test/java/io/github/pnoker/common/driver/receiver/rabbit/CommandReceiverTest.java)
- [dc3-common/dc3-common-driver/src/test/java/io/github/pnoker/common/driver/receiver/rabbit/PointCommandReceiverTest.java](dc3-common/dc3-common-driver/src/test/java/io/github/pnoker/common/driver/receiver/rabbit/PointCommandReceiverTest.java)
- [dc3-common/dc3-common-facade/dc3-common-facade-api/src/main/java/io/github/pnoker/common/facade/api/PointValueFacade.java](dc3-common/dc3-common-facade/dc3-common-facade-api/src/main/java/io/github/pnoker/common/facade/api/PointValueFacade.java)
- [dc3-common/dc3-common-facade/dc3-common-facade-grpc/src/main/java/io/github/pnoker/common/facade/grpc/PointValueGrpcFacade.java](dc3-common/dc3-common-facade/dc3-common-facade-grpc/src/main/java/io/github/pnoker/common/facade/grpc/PointValueGrpcFacade.java)
- [dc3-common/dc3-common-facade/dc3-common-facade-local-data/src/main/java/io/github/pnoker/common/facade/local/PointValueLocalFacade.java](dc3-common/dc3-common-facade/dc3-common-facade-local-data/src/main/java/io/github/pnoker/common/facade/local/PointValueLocalFacade.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/event/metadata/MetadataEventListener.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/event/metadata/MetadataEventListener.java)
- [dc3-common/dc3-common-model/src/main/java/io/github/pnoker/common/entity/event/MetadataEvent.java](dc3-common/dc3-common-model/src/main/java/io/github/pnoker/common/entity/event/MetadataEvent.java)

</details>



## Overview

This documentation explains how data flows through the IoT DC3 platform, covering the journey of device data from acquisition through storage to retrieval. It details the path that data takes through various system components, including the communication between devices, drivers, and core services.

For information about the general system architecture, see [Architecture](#2), and for details about individual components, see [System Components](#2.1).

## Device Data Ingestion Path

The primary function of the IoT DC3 platform is collecting data from diverse IoT devices. The ingestion path is designed for high throughput and durability, utilizing a local SQLite buffer in drivers and a batch-processing consumer in the Data service.

### Point Value Pipeline

```mermaid
sequenceDiagram
    participant Device as "IoT Device"
    participant SDK as "Driver SDK (CustomService)"
    participant Buffer as "BufferService (SQLite)"
    participant MQ as "Message Broker (RabbitMQ)"
    participant Receiver as "PointValueReceiver"
    participant DB as "Data Service (PostgreSQL/TSDB)"
    
    Device->>SDK: Raw Data
    SDK->>SDK: read() / write() logic
    SDK->>Buffer: pointValueSender(PointValue)
    Note over Buffer: Persistent Outbox (SQLite)
    
    loop Every BufferRepublishScheduleJob
        Buffer->>MQ: MqMessage (Topic: point_value)
    end
    
    MQ->>Receiver: pointValueReceive(List<MqReceived>, Ack)
    Note over Receiver: Schema V1 Validation
    Receiver->>DB: pointValueService.save(List<PointValueBO>)
    DB-->>Receiver: Transaction Commit
    Receiver->>MQ: ack.ack()
```

Sources: [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverSenderServiceImpl.java:58-85](), [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/rabbit/PointValueReceiver.java:49-83](), [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverScheduleServiceImpl.java:118-128]()

### Data Processing in Drivers

Drivers utilize the `dc3-common-driver` SDK to standardize data. The `DriverSenderServiceImpl` handles the dispatch of point values, alarms, and status events [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverSenderServiceImpl.java:58-77]().

1.  **Read/Write Operations**: The `DriverReadServiceImpl` and `DriverWriteServiceImpl` resolve metadata via `DeviceMetadata` and `PointMetadata` before delegating to the protocol-specific `DriverCustomService` [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverReadServiceImpl.java:75-119](), [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverWriteServiceImpl.java:87-136]().
2.  **Normalization**: The `PointValue` class handles numeric projection and scaling. It stamps a `messageId` for idempotency and a `schemaVersion` (currently `1`) to ensure wire compatibility [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/entity/bean/PointValue.java:51-65]().
3.  **Local Buffering**: To survive network partitions or manager outages, point values are first saved to a `BufferService` [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverSenderServiceImpl.java:83](). The `BufferRepublishScheduleJob` periodically attempts to flush this buffer to the message broker [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverScheduleServiceImpl.java:126-128]().

Sources: [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/entity/bean/PointValue.java:132-161](), [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverReadServiceImpl.java:49-69]()

## Data Persistence Flow

When the `dc3-center-data` service receives point values, the `PointValueReceiver` performs batch processing to optimize database interactions.

1.  **Validation**: Every message in a batch is validated against `SUPPORTED_SCHEMA_VERSION` [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/rabbit/PointValueReceiver.java:70-77]().
2.  **Atomicity**: The `pointValueService.save(values)` call persists the batch. Only after a successful database commit does the receiver acknowledge the message to the broker via `ack.ack()` [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/rabbit/PointValueReceiver.java:79-81]().
3.  **Persistence Models**: Data is mapped to `PointValueDO` for relational storage (PostgreSQL/MySQL), which includes a `numValue` field for optimized time-series aggregation [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/model/PointValueDO.java:100-105]().

Sources: [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/rabbit/PointValueReceiver.java:63-83](), [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/model/PointValueDO.java:36-130]()

## Command and Control Flow

The command flow allows clients to interact with devices. This path is synchronous from the client's perspective but asynchronous internally via MQ.

```mermaid
sequenceDiagram
    participant API as "REST API / gRPC Facade"
    participant Manager as "Manager Center"
    participant MQ as "Message Broker"
    participant Driver as "Driver (CommandReceiver)"
    participant Device as "Physical Device"
    
    API->>Manager: Send Command
    Manager->>MQ: Publish to driver topic
    MQ->>Driver: Command Message
    Driver->>Device: Protocol Write/Action
    Device-->>Driver: Success/Fail
    Driver-->>MQ: Result Message
    MQ-->>API: Command Result
```

Sources: [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverWriteServiceImpl.java:120-131](), [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverSenderServiceImpl.java:27-33]()

### Write Echo Mechanism
When a command successfully updates a device, the driver echoes the final value back through the standard point value ingestion path using `PointValue.ofRawValue` [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverWriteServiceImpl.java:126-128](). This ensures that the platform's "latest value" cache is updated immediately after a command.

## Lifecycle and Metadata Sync

Drivers must register and stay synchronized with the `dc3-center-manager` to receive configuration updates.

1.  **Bootstrap**: The `DriverInitRunner` executes a `registerWithRetry` sequence, attempting to register with the Manager center via gRPC up to 30 times with exponential backoff [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/init/DriverInitRunner.java:109-129]().
2.  **Registration**: The `DriverRegisterServiceImpl` builds a `RegisterBO` containing driver codes, service names, and attribute definitions [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverRegisterServiceImpl.java:77-99]().
3.  **Scheduling**: Once registered, the `DriverScheduleServiceImpl` starts Quartz jobs for health monitoring (`DriverHealthScheduleJob`), lease renewal (`DriverLeaseRenewScheduleJob`), and periodic data collection (`DriverReadScheduleJob`) [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverScheduleServiceImpl.java:73-105]().

Sources: [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/init/DriverInitRunner.java:86-101](), [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverScheduleServiceImpl.java:48-64]()

## Status and Event Flow

The platform monitors the health of both drivers and devices using heartbeat and state messages.

| Message Type | Sender | Topic | Description |
| :--- | :--- | :--- | :--- |
| **Driver State** | `DriverSenderService` | `STATE` | Reports driver online/offline/maintenance status [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverSenderServiceImpl.java:91-96](). |
| **Device State** | `DriverSenderService` | `STATE` | Reports individual device connectivity status [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverSenderServiceImpl.java:104-109](). |
| **Alarms** | `DriverSenderService` | `ALARM` | Human-readable alerts for driver or device failures [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverSenderServiceImpl.java:143-182](). |

Sources: [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverSenderServiceImpl.java:86-109](), [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverSenderServiceImpl.java:143-182]()

---

# Page: Core Services

# Core Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dc3-center/dc3-center-agentic/src/test/java/io/github/pnoker/center/agentic/AgenticApplicationTest.java](dc3-center/dc3-center-agentic/src/test/java/io/github/pnoker/center/agentic/AgenticApplicationTest.java)
- [dc3-center/dc3-center-auth/src/main/java/io/github/pnoker/center/auth/AuthApplication.java](dc3-center/dc3-center-auth/src/main/java/io/github/pnoker/center/auth/AuthApplication.java)
- [dc3-center/dc3-center-auth/src/main/resources/application-dev.yml](dc3-center/dc3-center-auth/src/main/resources/application-dev.yml)
- [dc3-center/dc3-center-auth/src/main/resources/application-pre.yml](dc3-center/dc3-center-auth/src/main/resources/application-pre.yml)
- [dc3-center/dc3-center-auth/src/main/resources/application-pro.yml](dc3-center/dc3-center-auth/src/main/resources/application-pro.yml)
- [dc3-center/dc3-center-auth/src/main/resources/application-test.yml](dc3-center/dc3-center-auth/src/main/resources/application-test.yml)
- [dc3-center/dc3-center-auth/src/test/java/io/github/pnoker/center/auth/AuthApplicationTest.java](dc3-center/dc3-center-auth/src/test/java/io/github/pnoker/center/auth/AuthApplicationTest.java)
- [dc3-center/dc3-center-data/src/main/java/io/github/pnoker/center/data/DataApplication.java](dc3-center/dc3-center-data/src/main/java/io/github/pnoker/center/data/DataApplication.java)
- [dc3-center/dc3-center-data/src/main/resources/application-dev.yml](dc3-center/dc3-center-data/src/main/resources/application-dev.yml)
- [dc3-center/dc3-center-data/src/main/resources/application-pre.yml](dc3-center/dc3-center-data/src/main/resources/application-pre.yml)
- [dc3-center/dc3-center-data/src/main/resources/application-pro.yml](dc3-center/dc3-center-data/src/main/resources/application-pro.yml)
- [dc3-center/dc3-center-data/src/main/resources/application-test.yml](dc3-center/dc3-center-data/src/main/resources/application-test.yml)
- [dc3-center/dc3-center-data/src/test/java/io/github/pnoker/center/data/DataApplicationTest.java](dc3-center/dc3-center-data/src/test/java/io/github/pnoker/center/data/DataApplicationTest.java)
- [dc3-center/dc3-center-manager/src/main/java/io/github/pnoker/center/manager/ManagerApplication.java](dc3-center/dc3-center-manager/src/main/java/io/github/pnoker/center/manager/ManagerApplication.java)
- [dc3-center/dc3-center-manager/src/main/resources/application-dev.yml](dc3-center/dc3-center-manager/src/main/resources/application-dev.yml)
- [dc3-center/dc3-center-manager/src/main/resources/application-pre.yml](dc3-center/dc3-center-manager/src/main/resources/application-pre.yml)
- [dc3-center/dc3-center-manager/src/main/resources/application-pro.yml](dc3-center/dc3-center-manager/src/main/resources/application-pro.yml)
- [dc3-center/dc3-center-manager/src/main/resources/application-test.yml](dc3-center/dc3-center-manager/src/main/resources/application-test.yml)
- [dc3-center/dc3-center-manager/src/test/java/io/github/pnoker/center/manager/ManagerApplicationTest.java](dc3-center/dc3-center-manager/src/test/java/io/github/pnoker/center/manager/ManagerApplicationTest.java)
- [dc3-center/dc3-center-single/src/main/java/io/github/pnoker/center/SingleApplication.java](dc3-center/dc3-center-single/src/main/java/io/github/pnoker/center/SingleApplication.java)
- [dc3-center/dc3-center-single/src/test/java/io/github/pnoker/center/SingleApplicationTest.java](dc3-center/dc3-center-single/src/test/java/io/github/pnoker/center/SingleApplicationTest.java)
- [dc3-common/dc3-common-dal/src/main/resources/META-INF/spring/org.springframework.boot.autoconfigure.AutoConfiguration.imports](dc3-common/dc3-common-dal/src/main/resources/META-INF/spring/org.springframework.boot.autoconfigure.AutoConfiguration.imports)
- [dc3-gateway/src/main/java/io/github/pnoker/gateway/GatewayApplication.java](dc3-gateway/src/main/java/io/github/pnoker/gateway/GatewayApplication.java)

</details>



## Overview

The Core Services are the central microservices of the IoT-DC3 platform, providing essential functionalities for device management, data collection, processing, AI-driven orchestration, and user authentication. These services form the backbone of the platform's architecture and enable the seamless operation of connected IoT devices.

The platform's core services are designed to be modular and scalable. For details on the overall platform architecture, see [Architecture](#2).

Sources: [dc3-center/dc3-center-data/src/main/java/io/github/pnoker/center/data/DataApplication.java:24-32](), [dc3-center/dc3-center-manager/src/main/java/io/github/pnoker/center/manager/ManagerApplication.java:24-32]()

## Core Services Architecture

The IoT-DC3 platform consists of five primary core services and a gateway service. These services interact via gRPC for synchronous metadata/auth checks and RabbitMQ for asynchronous data pipelines.

### Service Map: Code to Entity

The following diagram maps the logical system components to their respective entry-point classes and network configurations found in the codebase.

```mermaid
flowchart TB
    subgraph "Core Microservices (dc3-center-*)"
        Gateway["dc3-gateway<br/>(GatewayApplication)<br/>Port: 8000"]
        Auth["dc3-center-auth<br/>(AuthApplication)<br/>Port: 8300 / gRPC: 9300"]
        Manager["dc3-center-manager<br/>(ManagerApplication)<br/>Port: 8400 / gRPC: 9400"]
        Data["dc3-center-data<br/>(DataApplication)<br/>Port: 8500 / gRPC: 9500"]
        Agentic["dc3-center-agentic<br/>(AgenticApplication)<br/>Port: 8600 / gRPC: 9600"]
    end

    subgraph "Infrastructure Layer"
        Postgres[("PostgreSQL<br/>Schemas: dc3_auth, dc3_manager, dc3_data")]
        RabbitMQ["RabbitMQ<br/>VHost: /dc3"]
    end

    Gateway -- "AuthenticGatewayFilter" --> Auth
    Manager -- "gRPC Channel" --> Auth
    Data -- "gRPC Channel" --> Manager
    Data -- "gRPC Channel" --> Auth
    Agentic -- "gRPC Channel" --> Manager

    Auth -- "Master Datasource" --> Postgres
    Manager -- "Master Datasource" --> Postgres
    Data -- "Master & History Datasource" --> Postgres
    
    Manager -- "RabbitMQ" --> RabbitMQ
    Data -- "RabbitMQ" --> RabbitMQ
```

Sources: [dc3-center/dc3-center-data/src/main/resources/application-dev.yml:22-52](), [dc3-center/dc3-center-manager/src/main/resources/application-dev.yml:22-48](), [dc3-center/dc3-center-auth/src/main/resources/application-dev.yml:23-30]()

## Service Descriptions

### Gateway Service
The entry point for all external traffic. It handles routing, authentication via the `AuthenticGatewayFilter`, and rate limiting. It acts as the primary MCP (Model Context Protocol) gateway for AI tool discovery.
For details, see [Gateway Service](#3.1).

### Auth Service
Manages identities, tenants, and RBAC (Role-Based Access Control). It provides token management and resource registry synchronization to ensure secure access across the cluster.
For details, see [Auth Service](#3.2).

### Manager Service
The configuration hub for the platform. It manages the lifecycle of `Driver`, `Device`, `Profile`, and `Point` entities. It implements gRPC servers to provide metadata to other services.
For details, see [Manager Service](#3.3).

### Data Service
Handles the ingestion and processing of `PointValue` data. It manages device status, executes alarm rules, and provides historical data APIs. It utilizes a `history` datasource for long-term storage.
For details, see [Data Service](#3.4).

### Agentic Service
The AI orchestration center. It integrates Large Language Models (LLMs) with the IoT platform using the Model Context Protocol (MCP). It allows for natural language device control and intelligent data analysis.
For details, see [Agentic Service](#3.5).

## Inter-Service Communication (gRPC)

The core services use gRPC for low-latency, internal communication. Configuration for these channels is defined in the `spring.grpc.client.channels` section of the application profiles.

| Client Service | Target Service | Purpose | Port |
| :--- | :--- | :--- | :--- |
| `dc3-center-manager` | `dc3-center-auth` | Permission & Tenant validation | 9300 |
| `dc3-center-data` | `dc3-center-manager` | Metadata lookup (Device/Point) | 9400 |
| `dc3-center-data` | `dc3-center-auth` | Token validation | 9300 |

```mermaid
sequenceDiagram
    participant D as dc3-center-data
    participant M as dc3-center-manager
    participant A as dc3-center-auth

    Note over D,A: gRPC Internal Communication
    D->>M: getDeviceById(deviceId) [Channel: dc3-center-manager]
    M-->>D: DeviceMetadata
    D->>A: validateToken(token) [Channel: dc3-center-auth]
    A-->>D: AuthResult
```

Sources: [dc3-center/dc3-center-data/src/main/resources/application-dev.yml:39-51](), [dc3-center/dc3-center-manager/src/main/resources/application-dev.yml:35-47]()

## Data Persistence Strategy

The platform uses a dynamic multi-datasource strategy. Each service typically connects to a `master` datasource, while the Data service additionally connects to a `history` datasource for time-series data.

| Service | Schema | Database Technology |
| :--- | :--- | :--- |
| **Auth** | `dc3_auth` | PostgreSQL |
| **Manager** | `dc3_manager` | PostgreSQL |
| **Data (Master)** | `dc3_data` | PostgreSQL |
| **Data (History)** | `dc3_history` | PostgreSQL (TimescaleDB) |

Sources: [dc3-center/dc3-center-data/src/main/resources/application-dev.yml:22-32](), [dc3-center/dc3-center-manager/src/main/resources/application-dev.yml:22-28](), [dc3-center/dc3-center-auth/src/main/resources/application-dev.yml:23-30]()

## Environment Profiles

Services support multiple environment profiles to manage configuration across development and production:
- `dev`: Development environment with local infrastructure defaults (e.g., port 35432 for Postgres) [dc3-center/dc3-center-data/src/main/resources/application-dev.yml:26]().
- `test`: Testing environment [dc3-center/dc3-center-data/src/main/resources/application-test.yml:18]().
- `pre`: Pre-release environment [dc3-center/dc3-center-data/src/main/resources/application-pre.yml:18]().
- `pro`: Production environment (OpenAPI/Swagger disabled for security) [dc3-center/dc3-center-data/src/main/resources/application-pro.yml:65-69]().

---

# Page: Gateway Service

# Gateway Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dc3-center/dc3-center-agentic/src/main/resources/application.yml](dc3-center/dc3-center-agentic/src/main/resources/application.yml)
- [dc3-center/dc3-center-auth/src/main/resources/application.yml](dc3-center/dc3-center-auth/src/main/resources/application.yml)
- [dc3-center/dc3-center-data/src/main/resources/application.yml](dc3-center/dc3-center-data/src/main/resources/application.yml)
- [dc3-center/dc3-center-manager/src/main/resources/application.yml](dc3-center/dc3-center-manager/src/main/resources/application.yml)
- [dc3-center/dc3-center-single/src/main/resources/application.yml](dc3-center/dc3-center-single/src/main/resources/application.yml)
- [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/config/AgenticProperties.java](dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/config/AgenticProperties.java)
- [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/config/ActiveAgenticProfileConfig.java](dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/config/ActiveAgenticProfileConfig.java)
- [dc3-common/dc3-common-agentic/src/main/resources/application-agentic.yml](dc3-common/dc3-common-agentic/src/main/resources/application-agentic.yml)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/config/ActiveDataProfileConfig.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/config/ActiveDataProfileConfig.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/validator/PointCommandValidator.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/validator/PointCommandValidator.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/support/TypedValueConverter.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/support/TypedValueConverter.java)
- [dc3-common/dc3-common-gateway/src/main/java/io/github/pnoker/common/config/ActiveGatewayProfileConfig.java](dc3-common/dc3-common-gateway/src/main/java/io/github/pnoker/common/config/ActiveGatewayProfileConfig.java)
- [dc3-common/dc3-common-gateway/src/main/java/io/github/pnoker/common/gateway/filter/AuthenticGatewayFilter.java](dc3-common/dc3-common-gateway/src/main/java/io/github/pnoker/common/gateway/filter/AuthenticGatewayFilter.java)
- [dc3-common/dc3-common-gateway/src/main/java/io/github/pnoker/common/gateway/filter/AuthenticGatewayFilterFactory.java](dc3-common/dc3-common-gateway/src/main/java/io/github/pnoker/common/gateway/filter/AuthenticGatewayFilterFactory.java)
- [dc3-common/dc3-common-gateway/src/main/java/io/github/pnoker/common/gateway/service/FilterService.java](dc3-common/dc3-common-gateway/src/main/java/io/github/pnoker/common/gateway/service/FilterService.java)
- [dc3-common/dc3-common-gateway/src/main/java/io/github/pnoker/common/gateway/service/impl/FilterServiceImpl.java](dc3-common/dc3-common-gateway/src/main/java/io/github/pnoker/common/gateway/service/impl/FilterServiceImpl.java)
- [dc3-common/dc3-common-gateway/src/main/resources/META-INF/spring.factories](dc3-common/dc3-common-gateway/src/main/resources/META-INF/spring.factories)
- [dc3-common/dc3-common-public/src/main/java/io/github/pnoker/common/utils/FileUtil.java](dc3-common/dc3-common-public/src/main/java/io/github/pnoker/common/utils/FileUtil.java)
- [dc3-common/dc3-common-web/src/main/java/io/github/pnoker/common/config/ActiveWebProfileConfig.java](dc3-common/dc3-common-web/src/main/java/io/github/pnoker/common/config/ActiveWebProfileConfig.java)
- [dc3-driver/dc3-driver-bacnet-ip/src/main/java/io/github/pnoker/driver/service/impl/BacnetIpDriverCustomServiceImpl.java](dc3-driver/dc3-driver-bacnet-ip/src/main/java/io/github/pnoker/driver/service/impl/BacnetIpDriverCustomServiceImpl.java)
- [dc3-driver/dc3-driver-ethernet-ip/src/main/java/io/github/pnoker/driver/service/impl/EthernetIpDriverCustomServiceImpl.java](dc3-driver/dc3-driver-ethernet-ip/src/main/java/io/github/pnoker/driver/service/impl/EthernetIpDriverCustomServiceImpl.java)
- [dc3-driver/dc3-driver-fins/src/main/java/io/github/pnoker/driver/service/impl/FinsDriverCustomServiceImpl.java](dc3-driver/dc3-driver-fins/src/main/java/io/github/pnoker/driver/service/impl/FinsDriverCustomServiceImpl.java)
- [dc3-driver/dc3-driver-lwm2m/src/main/java/io/github/pnoker/driver/lwm2m/Lwm2mProperties.java](dc3-driver/dc3-driver-lwm2m/src/main/java/io/github/pnoker/driver/lwm2m/Lwm2mProperties.java)
- [dc3-driver/dc3-driver-lwm2m/src/main/java/io/github/pnoker/driver/lwm2m/Lwm2mServerManager.java](dc3-driver/dc3-driver-lwm2m/src/main/java/io/github/pnoker/driver/lwm2m/Lwm2mServerManager.java)
- [dc3-driver/dc3-driver-modbus-rtu/src/main/java/io/github/pnoker/driver/service/impl/ModbusRtuDriverCustomServiceImpl.java](dc3-driver/dc3-driver-modbus-rtu/src/main/java/io/github/pnoker/driver/service/impl/ModbusRtuDriverCustomServiceImpl.java)
- [dc3-driver/dc3-driver-serial/src/main/java/io/github/pnoker/driver/service/impl/SerialFrameParser.java](dc3-driver/dc3-driver-serial/src/main/java/io/github/pnoker/driver/service/impl/SerialFrameParser.java)
- [dc3-driver/dc3-driver-serial/src/main/java/io/github/pnoker/driver/service/impl/SerialPortConnection.java](dc3-driver/dc3-driver-serial/src/main/java/io/github/pnoker/driver/service/impl/SerialPortConnection.java)
- [dc3-driver/dc3-driver-sl651/src/main/java/io/github/pnoker/driver/service/impl/Sl651DriverCustomServiceImpl.java](dc3-driver/dc3-driver-sl651/src/main/java/io/github/pnoker/driver/service/impl/Sl651DriverCustomServiceImpl.java)
- [dc3-driver/dc3-driver-sl651/src/test/java/io/github/pnoker/driver/service/impl/Sl651DriverCustomServiceImplTest.java](dc3-driver/dc3-driver-sl651/src/test/java/io/github/pnoker/driver/service/impl/Sl651DriverCustomServiceImplTest.java)
- [dc3-driver/dc3-driver-snmp/src/main/java/io/github/pnoker/driver/service/impl/SnmpDriverCustomServiceImpl.java](dc3-driver/dc3-driver-snmp/src/main/java/io/github/pnoker/driver/service/impl/SnmpDriverCustomServiceImpl.java)
- [dc3-driver/dc3-driver-tcp-udp/src/main/java/io/github/pnoker/driver/service/impl/TcpUdpDriverCustomServiceImpl.java](dc3-driver/dc3-driver-tcp-udp/src/main/java/io/github/pnoker/driver/service/impl/TcpUdpDriverCustomServiceImpl.java)
- [dc3-gateway/src/main/resources/application-dev.yml](dc3-gateway/src/main/resources/application-dev.yml)
- [dc3-gateway/src/main/resources/application-pre.yml](dc3-gateway/src/main/resources/application-pre.yml)
- [dc3-gateway/src/main/resources/application-pro.yml](dc3-gateway/src/main/resources/application-pro.yml)
- [dc3-gateway/src/main/resources/application-test.yml](dc3-gateway/src/main/resources/application-test.yml)
- [dc3-gateway/src/main/resources/application.yml](dc3-gateway/src/main/resources/application.yml)

</details>



The Gateway Service (`dc3-gateway`) serves as the unified entry point to the IoT-DC3 platform. It handles API routing, authentication, and rate limiting, providing a centralized access control mechanism for all client requests. Built on **Spring Cloud Gateway**, it operates as a reactive reverse proxy using Netty.

## Overview

The Gateway Service sits between client applications and core microservices. It performs request validation, identity resolution, and routing. Unlike other services, it does not contain business controllers; instead, it federates API documentation and secures downstream services via the `AuthenticGatewayFilter`.

```mermaid
flowchart TB
    subgraph "Client Space"
        Web["dc3-web (Vue 3)"]
        ThirdParty["External Systems"]
    end
    
    subgraph "dc3-gateway [Port: 8000]"
        AGF["AuthenticGatewayFilter"]
        FS["FilterServiceImpl"]
        TC["Caffeine Auth Cache"]
    end
    
    subgraph "Core Centers [gRPC Ports: 9300-9600]"
        Auth["dc3-center-auth"]
        Manager["dc3-center-manager"]
        Data["dc3-center-data"]
        Agentic["dc3-center-agentic"]
    end
    
    Web & ThirdParty -- "HTTP/REST" --> AGF
    AGF -- "resolve" --> FS
    FS -- "gRPC Facade" --> Auth
    FS -- "Lookup" --> TC
    
    AGF -- "Proxy to /auth" --> Auth
    AGF -- "Proxy to /manager" --> Manager
    AGF -- "Proxy to /data" --> Data
    AGF -- "Proxy to /agentic" --> Agentic
```

Sources: [dc3-gateway/src/main/resources/application.yml:19-20](), [dc3-gateway/src/main/resources/application.yml:45-48](), [dc3-common/dc3-common-gateway/src/main/java/io/github/pnoker/common/gateway/filter/AuthenticGatewayFilter.java:53-60]()

## Authentication Mechanism

Authentication is handled by the `AuthenticGatewayFilter` and `FilterServiceImpl`. The gateway excludes default Spring Security auto-configuration to avoid reactive password locks, relying instead on a custom filter chain [dc3-gateway/src/main/resources/application.yml:26-35]().

### AuthenticGatewayFilter
This filter intercepts every request to resolve the principal identity. To prevent blocking the Netty event loop during gRPC calls to the Auth service, the filter executes its logic on the `boundedElastic` scheduler [dc3-common/dc3-common-gateway/src/main/java/io/github/pnoker/common/gateway/filter/AuthenticGatewayFilter.java:63-66]().

1. **Identity Resolution**: Calls `resolvePrincipalHeader` to fetch Tenant, Credential, and User details [dc3-common/dc3-common-gateway/src/main/java/io/github/pnoker/common/gateway/filter/AuthenticGatewayFilter.java:97-102]().
2. **Header Mutation**: Injects the resolved `RequestHeader.PrincipalHeader` as a JSON string into the `X-Auth-Principal` header [dc3-common/dc3-common-gateway/src/main/java/io/github/pnoker/common/gateway/filter/AuthenticGatewayFilter.java:68-70]().
3. **HMAC Signing**: If enabled via `HmacAuthSigner`, it signs the principal JSON to prevent downstream header spoofing [dc3-common/dc3-common-gateway/src/main/java/io/github/pnoker/common/gateway/filter/AuthenticGatewayFilter.java:71-77]().

### FilterServiceImpl & Caching
`FilterServiceImpl` performs the heavy lifting of communicating with the Auth Center via gRPC facades. To optimize performance, it utilizes Caffeine caches with a 60-second TTL for tenants, credentials, and users [dc3-common/dc3-common-gateway/src/main/java/io/github/pnoker/common/gateway/service/impl/FilterServiceImpl.java:60-73]().

- **Tenant Resolution**: Fetches tenant by code from `X-Auth-Tenant` header [dc3-common/dc3-common-gateway/src/main/java/io/github/pnoker/common/gateway/service/impl/FilterServiceImpl.java:84-96]().
- **Credential Resolution**: Fetches credentials by login name from `X-Auth-Login` header [dc3-common/dc3-common-gateway/src/main/java/io/github/pnoker/common/gateway/service/impl/FilterServiceImpl.java:99-112]().
- **Token Validation**: Checks token validity against the `TokenFacade`. This specific check is **not cached** to ensure immediate revocation support [dc3-common/dc3-common-gateway/src/main/java/io/github/pnoker/common/gateway/service/impl/FilterServiceImpl.java:154-156]().

Sources: [dc3-common/dc3-common-gateway/src/main/java/io/github/pnoker/common/gateway/filter/AuthenticGatewayFilter.java:51-88](), [dc3-common/dc3-common-gateway/src/main/java/io/github/pnoker/common/gateway/service/impl/FilterServiceImpl.java:57-157]()

## Data Flow: Client to Service

The following diagram maps the logical flow of a request through the gateway code entities.

```mermaid
sequenceDiagram
    participant C as Client
    participant AGF as AuthenticGatewayFilter
    participant FS as FilterServiceImpl
    participant TF as TokenFacade (gRPC)
    participant DS as Downstream Service
    
    C->>AGF: GET /api/v3/data/point/value
    Note over AGF: Mono.fromCallable(...)<br/>.subscribeOn(boundedElastic)
    AGF->>FS: getTenant(request)
    FS-->>AGF: FacadeTenantBO
    AGF->>FS: getLocalCredential(request)
    FS-->>AGF: FacadeLocalCredentialBO
    AGF->>FS: checkValid(request, tenant, credential)
    FS->>TF: checkValid(tenantCode, loginName, token)
    TF-->>FS: boolean (valid)
    FS-->>AGF: void
    Note over AGF: request.mutate()<br/>.header(X-Auth-Principal, json)
    AGF->>DS: Forwarded Request
```

Sources: [dc3-common/dc3-common-gateway/src/main/java/io/github/pnoker/common/gateway/filter/AuthenticGatewayFilter.java:60-79](), [dc3-common/dc3-common-gateway/src/main/java/io/github/pnoker/common/gateway/service/impl/FilterServiceImpl.java:137-156]()

## Configuration and Profiles

The gateway behavior is adjusted based on the `NODE_ENV` environment variable, which defaults to `dev` [dc3-gateway/src/main/resources/application.yml:37-39]().

### Environment Settings
- **Dev/Test**: Logging is set to `DEBUG` for the `io.github.pnoker` package to assist in troubleshooting routing and auth issues [dc3-gateway/src/main/resources/application-dev.yml:24-26](), [dc3-gateway/src/main/resources/application-test.yml:20-22]().
- **Production (Pro)**: Swagger UI and OpenAPI documentation endpoints are explicitly disabled for security [dc3-gateway/src/main/resources/application-pro.yml:22-28]().
- **Facade Mode**: Configurable via `DC3_FACADE_MODE`, typically set to `grpc` for distributed deployments [dc3-gateway/src/main/resources/application.yml:41-43]().

### API Documentation Aggregation
The gateway acts as an aggregator for the OpenAPI definitions of all center services. It provides a service selector in Swagger UI for:
- **Auth Center**: `/v3/api-docs/auth`
- **Manager Center**: `/v3/api-docs/manager`
- **Data Center**: `/v3/api-docs/data`
- **Agentic Center**: `/v3/api-docs/agentic`

Sources: [dc3-gateway/src/main/resources/application.yml:50-60](), [dc3-gateway/src/main/resources/application-pro.yml:22-28]()

## MCP Gateway Endpoints
The Gateway facilitates communication with the Agentic Center (`dc3-center-agentic`), which handles Model Context Protocol (MCP) integrations. Requests to `/agentic/**` are routed to the Agentic Center [dc3-gateway/src/main/resources/application.yml:59-60](), allowing the platform's AI components to access device metadata and historical data through a unified interface.

Sources: [dc3-center/dc3-center-agentic/src/main/resources/application.yml:18-27](), [dc3-gateway/src/main/resources/application.yml:59-60]()

---

# Page: Auth Service

# Auth Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/biz/OAuthMcpRuntimeService.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/biz/OAuthMcpRuntimeService.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/biz/impl/DictionaryForAuthServiceImpl.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/biz/impl/DictionaryForAuthServiceImpl.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/biz/impl/OAuthMcpRuntimeServiceImpl.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/biz/impl/OAuthMcpRuntimeServiceImpl.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/biz/impl/ResourceRegistrySyncServiceImpl.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/biz/impl/ResourceRegistrySyncServiceImpl.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/biz/impl/TokenServiceImpl.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/biz/impl/TokenServiceImpl.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/cache/TokenDenylistCache.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/cache/TokenDenylistCache.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/controller/ApiController.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/controller/ApiController.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/controller/AuditLogController.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/controller/AuditLogController.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/controller/LocalCredentialController.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/controller/LocalCredentialController.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/controller/McpManagementController.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/controller/McpManagementController.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/controller/MenuController.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/controller/MenuController.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/controller/OAuthController.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/controller/OAuthController.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/controller/PrincipalController.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/controller/PrincipalController.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/controller/ResourceController.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/controller/ResourceController.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/controller/RoleController.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/controller/RoleController.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/controller/RolePrincipalBindController.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/controller/RolePrincipalBindController.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/controller/RoleResourceBindController.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/controller/RoleResourceBindController.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/controller/ServiceAccountController.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/controller/ServiceAccountController.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/controller/TenantController.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/controller/TenantController.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/controller/TenantMembershipController.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/controller/TenantMembershipController.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/controller/UserController.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/controller/UserController.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/entity/bo/IdentityAuditLogBO.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/entity/bo/IdentityAuditLogBO.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/entity/bo/LocalCredentialBO.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/entity/bo/LocalCredentialBO.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/entity/bo/MenuTreeBO.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/entity/bo/MenuTreeBO.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/entity/bo/ResourceRegistryScannedApi.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/entity/bo/ResourceRegistryScannedApi.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/entity/bo/ResourceTreeBO.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/entity/bo/ResourceTreeBO.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/entity/bo/TenantMembershipBO.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/entity/bo/TenantMembershipBO.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/entity/builder/IdentityAuditLogBuilder.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/entity/builder/IdentityAuditLogBuilder.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/entity/builder/LocalCredentialBuilder.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/entity/builder/LocalCredentialBuilder.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/entity/builder/PrincipalBuilder.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/entity/builder/PrincipalBuilder.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/entity/builder/TenantMembershipBuilder.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/entity/builder/TenantMembershipBuilder.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/entity/oauth/McpAuditCommand.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/entity/oauth/McpAuditCommand.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/entity/oauth/McpConnectionRecord.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/entity/oauth/McpConnectionRecord.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/entity/oauth/McpToolRecord.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/entity/oauth/McpToolRecord.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/entity/query/TenantMembershipQuery.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/entity/query/TenantMembershipQuery.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/entity/vo/IdentityAuditLogVO.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/entity/vo/IdentityAuditLogVO.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/entity/vo/LocalCredentialVO.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/entity/vo/LocalCredentialVO.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/entity/vo/MenuTreeVO.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/entity/vo/MenuTreeVO.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/entity/vo/OAuthClientRegistrationRequestVO.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/entity/vo/OAuthClientRegistrationRequestVO.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/entity/vo/OAuthClientRegistrationResponseVO.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/entity/vo/OAuthClientRegistrationResponseVO.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/entity/vo/ResourceTreeVO.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/entity/vo/ResourceTreeVO.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/entity/vo/TenantMembershipVO.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/entity/vo/TenantMembershipVO.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/grpc/ResourceRegistryServer.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/grpc/ResourceRegistryServer.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/grpc/TenantServer.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/grpc/TenantServer.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/grpc/TokenServer.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/grpc/TokenServer.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/grpc/UserServer.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/grpc/UserServer.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/mapper/OAuthMcpMapper.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/mapper/OAuthMcpMapper.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/security/AdminChecker.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/security/AdminChecker.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/service/AuditLogService.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/service/AuditLogService.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/service/LocalCredentialService.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/service/LocalCredentialService.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/service/PrincipalService.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/service/PrincipalService.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/service/RolePrincipalBindService.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/service/RolePrincipalBindService.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/service/RoleResourceBindService.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/service/RoleResourceBindService.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/service/ServiceAccountService.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/service/ServiceAccountService.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/service/TenantMembershipService.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/service/TenantMembershipService.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/service/impl/ApiServiceImpl.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/service/impl/ApiServiceImpl.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/service/impl/AuditLogServiceImpl.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/service/impl/AuditLogServiceImpl.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/service/impl/LocalCredentialServiceImpl.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/service/impl/LocalCredentialServiceImpl.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/service/impl/MenuServiceImpl.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/service/impl/MenuServiceImpl.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/service/impl/PrincipalServiceImpl.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/service/impl/PrincipalServiceImpl.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/service/impl/ResourceServiceImpl.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/service/impl/ResourceServiceImpl.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/service/impl/RoleResourceBindServiceImpl.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/service/impl/RoleResourceBindServiceImpl.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/service/impl/RoleServiceImpl.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/service/impl/RoleServiceImpl.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/service/impl/ServiceAccountServiceImpl.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/service/impl/ServiceAccountServiceImpl.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/service/impl/TenantMembershipServiceImpl.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/service/impl/TenantMembershipServiceImpl.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/service/impl/TenantServiceImpl.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/service/impl/TenantServiceImpl.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/service/impl/UserServiceImpl.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/service/impl/UserServiceImpl.java)
- [dc3-common/dc3-common-auth/src/main/resources/mapping/IdentityAuditLogMapper.xml](dc3-common/dc3-common-auth/src/main/resources/mapping/IdentityAuditLogMapper.xml)
- [dc3-common/dc3-common-auth/src/main/resources/mapping/OAuthMcpMapper.xml](dc3-common/dc3-common-auth/src/main/resources/mapping/OAuthMcpMapper.xml)
- [dc3-common/dc3-common-auth/src/test/java/io/github/pnoker/common/auth/biz/impl/OAuthMcpRuntimeServiceImplTest.java](dc3-common/dc3-common-auth/src/test/java/io/github/pnoker/common/auth/biz/impl/OAuthMcpRuntimeServiceImplTest.java)
- [dc3-common/dc3-common-auth/src/test/java/io/github/pnoker/common/auth/biz/impl/ToolQualityMergeTest.java](dc3-common/dc3-common-auth/src/test/java/io/github/pnoker/common/auth/biz/impl/ToolQualityMergeTest.java)
- [dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/enums/RequirePasswordChangeFlagEnum.java](dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/enums/RequirePasswordChangeFlagEnum.java)
- [dc3-common/dc3-common-facade/dc3-common-facade-api/src/main/java/io/github/pnoker/common/facade/entity/bo/FacadeScannedApiBO.java](dc3-common/dc3-common-facade/dc3-common-facade-api/src/main/java/io/github/pnoker/common/facade/entity/bo/FacadeScannedApiBO.java)
- [dc3-common/dc3-common-facade/dc3-common-facade-grpc/src/main/java/io/github/pnoker/common/facade/grpc/ResourceRegistryGrpcFacade.java](dc3-common/dc3-common-facade/dc3-common-facade-grpc/src/main/java/io/github/pnoker/common/facade/grpc/ResourceRegistryGrpcFacade.java)
- [dc3-common/dc3-common-facade/dc3-common-facade-local-auth/src/main/java/io/github/pnoker/common/facade/local/ResourceRegistryLocalFacade.java](dc3-common/dc3-common-facade/dc3-common-facade-local-auth/src/main/java/io/github/pnoker/common/facade/local/ResourceRegistryLocalFacade.java)
- [dc3-common/dc3-common-gateway/src/main/java/io/github/pnoker/common/gateway/mcp/McpGatewayController.java](dc3-common/dc3-common-gateway/src/main/java/io/github/pnoker/common/gateway/mcp/McpGatewayController.java)
- [dc3-common/dc3-common-gateway/src/main/resources/application-gateway.yml](dc3-common/dc3-common-gateway/src/main/resources/application-gateway.yml)
- [dc3-common/dc3-common-gateway/src/test/java/io/github/pnoker/common/gateway/mcp/McpGatewayControllerTest.java](dc3-common/dc3-common-gateway/src/test/java/io/github/pnoker/common/gateway/mcp/McpGatewayControllerTest.java)
- [dc3-common/dc3-common-gateway/src/test/java/io/github/pnoker/common/gateway/mcp/McpGatewayPropertiesTest.java](dc3-common/dc3-common-gateway/src/test/java/io/github/pnoker/common/gateway/mcp/McpGatewayPropertiesTest.java)
- [dc3-common/dc3-common-model/src/main/java/io/github/pnoker/common/entity/dto/McpIntrospectResponseDTO.java](dc3-common/dc3-common-model/src/main/java/io/github/pnoker/common/entity/dto/McpIntrospectResponseDTO.java)
- [dc3-common/dc3-common-model/src/main/java/io/github/pnoker/common/entity/ext/ApiExt.java](dc3-common/dc3-common-model/src/main/java/io/github/pnoker/common/entity/ext/ApiExt.java)
- [dc3-common/dc3-common-resource-registrar/src/main/java/io/github/pnoker/common/resource/registrar/scan/ApiEndpointScanner.java](dc3-common/dc3-common-resource-registrar/src/main/java/io/github/pnoker/common/resource/registrar/scan/ApiEndpointScanner.java)
- [dc3-common/dc3-common-resource-registrar/src/test/java/io/github/pnoker/common/resource/registrar/ResourceRegistrarTest.java](dc3-common/dc3-common-resource-registrar/src/test/java/io/github/pnoker/common/resource/registrar/ResourceRegistrarTest.java)
- [dc3-common/dc3-common-resource-registrar/src/test/java/io/github/pnoker/common/resource/registrar/scan/ApiEndpointScannerTest.java](dc3-common/dc3-common-resource-registrar/src/test/java/io/github/pnoker/common/resource/registrar/scan/ApiEndpointScannerTest.java)
- [dc3-db/dc3-db-mysql/src/main/resources/META-INF/spring.factories](dc3-db/dc3-db-mysql/src/main/resources/META-INF/spring.factories)
- [dc3-db/dc3-db-mysql/src/main/resources/META-INF/spring/org.springframework.boot.autoconfigure.AutoConfiguration.imports](dc3-db/dc3-db-mysql/src/main/resources/META-INF/spring/org.springframework.boot.autoconfigure.AutoConfiguration.imports)
- [dc3-db/dc3-db-postgres/src/main/java/io/github/pnoker/common/config/ActivePostgresProfileConfig.java](dc3-db/dc3-db-postgres/src/main/java/io/github/pnoker/common/config/ActivePostgresProfileConfig.java)
- [dc3-db/dc3-db-postgres/src/main/java/io/github/pnoker/common/config/PostgresDbAutoConfiguration.java](dc3-db/dc3-db-postgres/src/main/java/io/github/pnoker/common/config/PostgresDbAutoConfiguration.java)
- [dc3-db/dc3-db-postgres/src/main/resources/META-INF/spring/org.springframework.boot.autoconfigure.AutoConfiguration.imports](dc3-db/dc3-db-postgres/src/main/resources/META-INF/spring/org.springframework.boot.autoconfigure.AutoConfiguration.imports)

</details>



The Auth Service (`dc3-center-auth`) is the security anchor of the IoT-DC3 platform. It provides a WebFlux-native implementation for authentication and authorization, managing users, tenants, and fine-grained RBAC (Role-Based Access Control). It also implements the **Model Context Protocol (MCP)** and **OAuth 2.1** for AI agent integration.

## Purpose and Responsibilities

The Auth Service is responsible for:
- **Identity Management**: Managing `Principal` entities (Users and Service Accounts) [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/biz/impl/OAuthMcpRuntimeServiceImpl.java:35-36]().
- **Multi-Tenancy**: Enforcing tenant isolation via `TenantMembershipService` [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/service/impl/TenantMembershipServiceImpl.java:49-50]().
- **RBAC**: Mapping roles to resources (APIs and Menus) [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/service/impl/RoleResourceBindServiceImpl.java:68-83]().
- **OAuth 2.1 / MCP**: Serving as an Authorization Server for AI agents and external clients [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/controller/OAuthController.java:58-60]().
- **Resource Synchronization**: Reconciling API endpoint inventories from all microservices [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/biz/impl/ResourceRegistrySyncServiceImpl.java:70-72]().

Sources: [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/biz/impl/OAuthMcpRuntimeServiceImpl.java:113-124](), [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/biz/impl/ResourceRegistrySyncServiceImpl.java:61-68]()

## Architecture and Code Entities

The service bridges standard authentication protocols with the DC3 domain model. The diagram below maps the logical components to specific code entities.

### Logic to Code Entity Map
```mermaid
graph TD
    subgraph "Auth Runtime (Code Space)"
        OAuth["OAuthMcpRuntimeServiceImpl"]
        Token["TokenServiceImpl"]
        Sync["ResourceRegistrySyncServiceImpl"]
    end

    subgraph "Controllers (API Space)"
        OAuthCtrl["OAuthController"]
        McpCtrl["McpGatewayController"]
        UserCtrl["UserController"]
    end

    subgraph "Persistence (Data Space)"
        McpMapper["OAuthMcpMapper"]
        ResourceMgr["ResourceManager"]
        PrincipalMgr["PrincipalManager"]
    end

    OAuthCtrl -- calls --> OAuth
    McpCtrl -- introspects --> OAuth
    OAuth -- uses --> McpMapper
    Sync -- uses --> ResourceMgr
    Token -- uses --> PrincipalMgr
```
Sources: [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/biz/impl/OAuthMcpRuntimeServiceImpl.java:124-140](), [dc3-common/dc3-common-gateway/src/main/java/io/github/pnoker/common/gateway/mcp/McpGatewayController.java:72-74](), [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/biz/impl/ResourceRegistrySyncServiceImpl.java:72-76]()

## Core Components

### 1. User and Tenant Management
Identity in DC3 is centered around the `Principal`. A `Principal` can be a `USER` or a `SERVICE_ACCOUNT` [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/biz/impl/OAuthMcpRuntimeServiceImpl.java:66-67](). Users are linked to tenants via `TenantMembership`, which controls their scope of access [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/service/impl/TenantMembershipServiceImpl.java:142-143]().

### 2. Token Management
The `TokenService` handles JWT lifecycle. It supports:
- **Salt Generation**: Unique per login attempt [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/biz/impl/TokenServiceImpl.java:69-75]().
- **Denylisting**: Tracking logouts to invalidate tokens before expiration [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/biz/impl/TokenServiceImpl.java:123-139]().
- **Password Policies**: Enforcing password changes on expiry [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/biz/impl/TokenServiceImpl.java:96-102]().

### 3. Resource Registry Synchronization
Every DC3 microservice uses `ApiEndpointScanner` to inventory its endpoints [dc3-common/dc3-common-resource-registrar/src/main/java/io/github/pnoker/common/resource/registrar/scan/ApiEndpointScanner.java:54-65](). These are sent to `ResourceRegistrySyncServiceImpl`, which:
- Maps HTTP methods to `ResourceScopeTypeEnum` (e.g., POST -> ADD, GET -> LIST) [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/biz/impl/ResourceRegistrySyncServiceImpl.java:114-126]().
- Automatically builds a hierarchical resource tree (Service > Group > API) [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/biz/impl/ResourceRegistrySyncServiceImpl.java:56-59]().

Sources: [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/biz/impl/ResourceRegistrySyncServiceImpl.java:72-89](), [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/biz/impl/TokenServiceImpl.java:56-67]()

## OAuth 2.1 and MCP Integration

DC3 implements the Model Context Protocol (MCP) to allow AI agents to securely call platform tools.

### MCP Authentication Flow
```mermaid
sequenceDiagram
    participant Agent as "AI Agent (MCP Client)"
    participant Gateway as "dc3-gateway"
    participant Auth as "dc3-center-auth"

    Agent->>Gateway: GET /.well-known/protected-resource
    Gateway-->>Agent: Auth Server Metadata (RFC 9728)
    Agent->>Auth: OAuth 2.1 Auth Request (PKCE)
    Auth-->>Agent: Auth Code
    Agent->>Auth: Token Request
    Auth-->>Agent: Access Token (JWT)
    Agent->>Gateway: MCP JSON-RPC (tools/call) + Bearer Token
    Gateway->>Auth: Introspect Token
    Auth-->>Gateway: Active + Scopes
    Gateway->>Gateway: Dispatch to Backend Service
```
Sources: [dc3-common/dc3-common-gateway/src/main/java/io/github/pnoker/common/gateway/mcp/McpGatewayController.java:97-105](), [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/controller/OAuthController.java:138-146]()

### Data Models for OAuth/MCP
The system persists OAuth state in specialized tables via `OAuthMcpMapper`:
- `dc3_oauth_registered_client`: Stores client metadata and secrets [dc3-common/dc3-common-auth/src/main/resources/mapping/OAuthMcpMapper.xml:21-43]().
- `dc3_oauth_authorization`: Tracks active grants, refresh tokens, and JTI for revocation [dc3-common/dc3-common-auth/src/main/resources/mapping/OAuthMcpMapper.xml:115-143]().
- `dc3_mcp_tool`: A catalog of platform APIs exposed as AI tools, including risk levels and quality hints [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/biz/impl/OAuthMcpRuntimeServiceImpl.java:152-153]().

## Key Implementation Details

### API to Resource Mapping
The `ResourceRegistrySyncServiceImpl` uses a deterministic naming convention to convert code into permissions:
- **API Code**: `<service>:<TYPE>:<path>` [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/biz/impl/ResourceRegistrySyncServiceImpl.java:87-89]().
- **Resource Code**: `<service>:<apiName>` [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/biz/impl/ResourceRegistrySyncServiceImpl.java:164-167]().

### Permission Checking
The platform uses a custom `@perm.can('domain', 'scope')` annotation [dc3-common/dc3-common-resource-registrar/src/main/java/io/github/pnoker/common/resource/registrar/scan/ApiEndpointScanner.java:62-63](). The `ApiEndpointScanner` parses these annotations during the scan to ensure the auth database exactly matches the requirements defined in the source code [dc3-common/dc3-common-resource-registrar/src/main/java/io/github/pnoker/common/resource/registrar/scan/ApiEndpointScanner.java:98-112]().

### Token Security
- **JWT Signatures**: Uses RSA keys (`dc3-oauth-rsa`) [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/biz/impl/OAuthMcpRuntimeServiceImpl.java:126]().
- **HMAC Signing**: Requests between the gateway and auth center can be further secured using HMAC [dc3-common/dc3-common-gateway/src/main/java/io/github/pnoker/common/gateway/mcp/McpGatewayController.java:32]().

Sources: [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/biz/impl/ResourceRegistrySyncServiceImpl.java:72-107](), [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/biz/impl/TokenServiceImpl.java:159-163]()

---

# Page: Manager Service

# Manager Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dc3-common/dc3-common-facade/dc3-common-facade-grpc/src/main/java/io/github/pnoker/common/facade/grpc/DeviceGrpcFacade.java](dc3-common/dc3-common-facade/dc3-common-facade-grpc/src/main/java/io/github/pnoker/common/facade/grpc/DeviceGrpcFacade.java)
- [dc3-common/dc3-common-facade/dc3-common-facade-grpc/src/main/java/io/github/pnoker/common/facade/grpc/DriverGrpcFacade.java](dc3-common/dc3-common-facade/dc3-common-facade-grpc/src/main/java/io/github/pnoker/common/facade/grpc/DriverGrpcFacade.java)
- [dc3-common/dc3-common-facade/dc3-common-facade-grpc/src/main/java/io/github/pnoker/common/facade/grpc/PointGrpcFacade.java](dc3-common/dc3-common-facade/dc3-common-facade-grpc/src/main/java/io/github/pnoker/common/facade/grpc/PointGrpcFacade.java)
- [dc3-common/dc3-common-facade/dc3-common-facade-grpc/src/main/java/io/github/pnoker/common/facade/grpc/ProfileGrpcFacade.java](dc3-common/dc3-common-facade/dc3-common-facade-grpc/src/main/java/io/github/pnoker/common/facade/grpc/ProfileGrpcFacade.java)
- [dc3-common/dc3-common-facade/dc3-common-facade-grpc/src/main/java/io/github/pnoker/common/facade/grpc/TenantGrpcFacade.java](dc3-common/dc3-common-facade/dc3-common-facade-grpc/src/main/java/io/github/pnoker/common/facade/grpc/TenantGrpcFacade.java)
- [dc3-common/dc3-common-facade/dc3-common-facade-grpc/src/main/java/io/github/pnoker/common/facade/grpc/UserGrpcFacade.java](dc3-common/dc3-common-facade/dc3-common-facade-grpc/src/main/java/io/github/pnoker/common/facade/grpc/UserGrpcFacade.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/biz/impl/DriverRegisterServiceImpl.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/biz/impl/DriverRegisterServiceImpl.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/controller/DashboardController.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/controller/DashboardController.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/controller/DeviceController.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/controller/DeviceController.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/controller/DriverAttributeConfigController.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/controller/DriverAttributeConfigController.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/controller/DriverAttributeController.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/controller/DriverAttributeController.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/controller/DriverController.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/controller/DriverController.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/controller/GroupBindController.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/controller/GroupBindController.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/controller/GroupController.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/controller/GroupController.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/controller/LabelBindController.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/controller/LabelBindController.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/controller/LabelController.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/controller/LabelController.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/controller/PointAttributeConfigController.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/controller/PointAttributeConfigController.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/controller/PointAttributeController.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/controller/PointAttributeController.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/controller/PointController.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/controller/PointController.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/controller/ProfileController.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/controller/ProfileController.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/entity/builder/PointBuilder.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/entity/builder/PointBuilder.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/entity/vo/dashboard/BucketVO.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/entity/vo/dashboard/BucketVO.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/entity/vo/dashboard/DeviceStatsVO.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/entity/vo/dashboard/DeviceStatsVO.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/entity/vo/dashboard/DriverStatsVO.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/entity/vo/dashboard/DriverStatsVO.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/entity/vo/dashboard/GrowthVO.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/entity/vo/dashboard/GrowthVO.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/grpc/server/driver/DriverDeviceServer.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/grpc/server/driver/DriverDeviceServer.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/grpc/server/driver/DriverDriverServer.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/grpc/server/driver/DriverDriverServer.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/grpc/server/driver/DriverPointServer.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/grpc/server/driver/DriverPointServer.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/grpc/server/manager/ManagerDeviceServer.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/grpc/server/manager/ManagerDeviceServer.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/grpc/server/manager/ManagerDriverServer.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/grpc/server/manager/ManagerDriverServer.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/grpc/server/manager/ManagerPointServer.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/grpc/server/manager/ManagerPointServer.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/grpc/server/manager/ManagerProfileServer.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/grpc/server/manager/ManagerProfileServer.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/mapper/DashboardMapper.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/mapper/DashboardMapper.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/service/CommandParamService.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/service/CommandParamService.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/service/CommandService.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/service/CommandService.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/service/DashboardService.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/service/DashboardService.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/service/EventParamService.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/service/EventParamService.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/service/EventService.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/service/EventService.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/service/PointService.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/service/PointService.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/service/impl/CommandAttributeConfigServiceImpl.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/service/impl/CommandAttributeConfigServiceImpl.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/service/impl/CommandAttributeServiceImpl.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/service/impl/CommandAttributeServiceImpl.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/service/impl/CommandParamServiceImpl.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/service/impl/CommandParamServiceImpl.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/service/impl/CommandServiceImpl.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/service/impl/CommandServiceImpl.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/service/impl/DashboardServiceImpl.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/service/impl/DashboardServiceImpl.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/service/impl/DeviceServiceImpl.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/service/impl/DeviceServiceImpl.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/service/impl/DriverAttributeConfigServiceImpl.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/service/impl/DriverAttributeConfigServiceImpl.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/service/impl/DriverAttributeServiceImpl.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/service/impl/DriverAttributeServiceImpl.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/service/impl/DriverServiceImpl.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/service/impl/DriverServiceImpl.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/service/impl/EventAttributeConfigServiceImpl.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/service/impl/EventAttributeConfigServiceImpl.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/service/impl/EventAttributeServiceImpl.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/service/impl/EventAttributeServiceImpl.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/service/impl/EventParamServiceImpl.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/service/impl/EventParamServiceImpl.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/service/impl/EventServiceImpl.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/service/impl/EventServiceImpl.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/service/impl/PointAttributeConfigServiceImpl.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/service/impl/PointAttributeConfigServiceImpl.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/service/impl/PointAttributeServiceImpl.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/service/impl/PointAttributeServiceImpl.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/service/impl/PointServiceImpl.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/service/impl/PointServiceImpl.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/service/impl/ProfileServiceImpl.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/service/impl/ProfileServiceImpl.java)
- [dc3-common/dc3-common-manager/src/main/resources/mapping/DashboardMapper.xml](dc3-common/dc3-common-manager/src/main/resources/mapping/DashboardMapper.xml)

</details>



The Manager Service is a core component of the IoT-DC3 platform responsible for managing device metadata, driver configurations, and establishing the relationships between physical devices and their data points. It serves as the central registry and configuration manager for all connected devices, their associated profiles, and the drivers that communicate with them.

## Purpose and Scope

This document covers the architecture, components, and functionality of the Manager Service, including its role in device management, driver registration, profile and point configuration, and integration with other DC3 platform components. It also details the Dashboard aggregation logic and the gRPC interfaces used for metadata synchronization.

## Architecture Overview

The Manager Service is one of the three center services in the DC3 platform, designed following a microservice architecture pattern. It uses a layered architecture with controllers handling API requests, services implementing business logic, and a Data Access Layer (DAL) managing database operations through MyBatis-Plus.

```mermaid
flowchart TB
    subgraph "Manager Service Components"
        direction TB
        API["REST API Controllers"]
        GRPC["gRPC Service Endpoints"]
        Services["Business Services"]
        DataAccess["DAL / MyBatis Mappers"]
        Events["MetadataEventPublisher"]
        
        API --> Services
        GRPC --> Services
        Services --> DataAccess
        Services --> Events
    end
    
    Gateway["dc3-gateway"] --> API
    AuthService["dc3-center-auth"] <-- "gRPC" --> Services
    DataService["dc3-center-data"] <-- "gRPC" --> GRPC
    Events -- "Redis/MQ" --> Drivers["Device Drivers"]
    
    DataAccess --> DB[("Relational DB (dc3-db)")]
```

Sources:
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/service/impl/DriverServiceImpl.java:66-75]()
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/service/impl/DeviceServiceImpl.java:96-117]()
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/service/impl/PointServiceImpl.java:81-98]()

## Core Components

The Manager Service is composed of several core components that work together to provide device and driver management capabilities.

### Entity Space Mapping
The following diagram bridges the natural language concepts to the specific code entities used in the implementation.

```mermaid
classDiagram
    class DeviceController {
        +add(DeviceVO)
        +delete(Long id)
        +update(DeviceVO)
    }
    
    class DriverController {
        +add(DriverVO)
        +list(DriverQuery)
    }
    
    class DeviceServiceImpl {
        -DeviceManager deviceManager
        -MetadataEventPublisher metadataEventPublisher
        +add(DeviceBO)
        +delete(Long id)
    }
    
    class DriverServiceImpl {
        -DriverManager driverManager
        +getByServiceName(String, Long)
    }
    
    class PointServiceImpl {
        -PointManager pointManager
        +listByProfileId(Long)
    }
    
    class DashboardServiceImpl {
        -DashboardMapper dashboardMapper
        -Cache topologyCache
        +getTopology(Long)
    }
    
    DeviceController ..> DeviceServiceImpl : calls
    DriverController ..> DriverServiceImpl : calls
    DeviceServiceImpl ..> MetadataEventPublisher : triggers
    DashboardServiceImpl ..> DashboardMapper : queries
```

Sources:
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/controller/DeviceController.java:80-113]()
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/service/impl/DeviceServiceImpl.java:96-138]()
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/service/impl/DashboardServiceImpl.java:74-84]()

### Metadata Event Publishing
When metadata (Devices, Points, or Drivers) is modified, the service publishes a `MetadataEvent` via the `MetadataEventPublisher` [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/service/impl/PointServiceImpl.java:112-117](). These events notify drivers to refresh their local caches. For example, adding a `Point` triggers an `ADD` event targeted at the specific `driverServiceNames` associated with the point's profile [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/service/impl/PointServiceImpl.java:113-115]().

## Dashboard and Topology

The Manager Service provides a home-page aggregation engine through `DashboardService`. It calculates growth metrics, resource distribution (by protocol or status), and a complex topology graph.

### Topology Aggregation
The `DashboardServiceImpl` constructs a hierarchical view of the system: **Driver → Device → Profile → Point**.
1.  **Drivers**: Fetched via `topologyDrivers` [dc3-common/dc3-common-manager/src/main/resources/mapping/DashboardMapper.xml:124-137]().
2.  **Devices**: Linked to drivers via `topologyDevicesByDrivers` [dc3-common/dc3-common-manager/src/main/resources/mapping/DashboardMapper.xml:139-152]().
3.  **Profiles**: Bound to devices via `topologyProfileBindings` [dc3-common/dc3-common-manager/src/main/resources/mapping/DashboardMapper.xml:154-167]().
4.  **Points**: Linked to profiles via `topologyPointsByProfiles` [dc3-common/dc3-common-manager/src/main/resources/mapping/DashboardMapper.xml:181-193]().

The service implements **Top-N** logic, grouping nodes that exceed limits into an "Others" bucket to prevent frontend performance degradation [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/service/impl/DashboardServiceImpl.java:79-82]().

Sources:
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/service/impl/DashboardServiceImpl.java:74-164]()
- [dc3-common/dc3-common-manager/src/main/resources/mapping/DashboardMapper.xml:27-114]()

## Driver Registration Workflow

Drivers register themselves with the Manager Service upon startup via gRPC. This process is handled by `DriverRegisterServiceImpl`.

```mermaid
sequenceDiagram
    participant D as Driver Service
    participant R as DriverRegisterServiceImpl
    participant S as DriverService
    participant A as DriverAttributeService

    D->>R: registerDriver(GrpcDriverRegisterDTO)
    R->>S: getByServiceName(name, tenantId)
    alt Driver Exists
        R->>S: update(DriverBO)
    else New Driver
        R->>S: add(DriverBO)
    end
    
    D->>R: registerDriverAttribute(DTO, DriverBO)
    R->>A: listByDriverId(id)
    Note over R: Diff attributes (Insert/Update/Delete)
    R->>A: save/update/remove batch
```

Sources:
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/biz/impl/DriverRegisterServiceImpl.java:92-121]()
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/biz/impl/DriverRegisterServiceImpl.java:124-160]()

## gRPC Server Implementations

The service exposes two sets of gRPC interfaces defined in `dc3-api`:
1.  **Manager Facades**: Used by other center services (e.g., `dc3-center-data`) to query metadata.
2.  **Driver Facades**: Used by protocol drivers to sync configuration.

### Driver-Facing gRPC (`DriverPointServer`, `DriverDeviceServer`)
These servers ensure that drivers can only access metadata belonging to their assigned tenant and driver ID. For example, `DriverPointServer.listByPage` resolves profile IDs associated with the requesting driver and filters points accordingly [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/grpc/server/driver/DriverPointServer.java:146-174]().

### Manager-Facing gRPC (`ManagerPointServer`, `ManagerDeviceServer`)
These provide broader access for internal platform components. `ManagerPointServer.listByIds` allows fetching a specific set of points by their primary keys [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/grpc/server/manager/ManagerPointServer.java:104-129]().

Sources:
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/grpc/server/driver/DriverPointServer.java:61-109]()
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/grpc/server/driver/DriverDeviceServer.java:71-136]()
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/grpc/server/manager/ManagerPointServer.java:57-101]()

## Key Data Models

| Entity | Role | Key File |
| :--- | :--- | :--- |
| **Driver** | Defines a protocol service instance. | [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/service/impl/DriverServiceImpl.java]() |
| **Device** | Represents a physical/logical asset. | [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/service/impl/DeviceServiceImpl.java]() |
| **Profile** | A template grouping multiple points. | [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/service/impl/ProfileServiceImpl.java]() |
| **Point** | A specific sensor/tag within a profile. | [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/service/impl/PointServiceImpl.java]() |
| **Attribute** | Configuration metadata (e.g., IP, Port). | [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/service/impl/DriverAttributeServiceImpl.java]() |

## Summary

The Manager Service acts as the "Source of Truth" for the IoT-DC3 platform's static configuration. By combining a flexible REST API for users, a high-performance gRPC interface for drivers, and a sophisticated topology engine for the dashboard, it ensures that device metadata is consistent across the entire distributed system.

---

# Page: Data Service

# Data Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/CommandHistoryService.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/CommandHistoryService.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/DashboardService.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/DashboardService.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/DeviceStatusService.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/DeviceStatusService.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/DriverStatusService.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/DriverStatusService.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/EventHistoryService.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/EventHistoryService.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/PointCommandHistoryService.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/PointCommandHistoryService.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/SystemHealthService.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/SystemHealthService.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/alarm/AlarmRulePipelineService.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/alarm/AlarmRulePipelineService.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/alarm/AlarmRulePipelineServiceImpl.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/alarm/AlarmRulePipelineServiceImpl.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/alarm/AlarmRuleTriggerService.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/alarm/AlarmRuleTriggerService.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/alarm/AlarmRuleTriggerServiceImpl.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/alarm/AlarmRuleTriggerServiceImpl.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/alarm/ConditionEvaluator.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/alarm/ConditionEvaluator.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/alarm/NotifyPolicyEngine.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/alarm/NotifyPolicyEngine.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/alarm/NotifyPolicyEngineImpl.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/alarm/NotifyPolicyEngineImpl.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/alarm/NotifyTaskSender.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/alarm/NotifyTaskSender.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/alarm/NotifyWorker.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/alarm/NotifyWorker.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/alarm/PropertyNotifyCredentialResolver.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/alarm/PropertyNotifyCredentialResolver.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/alarm/RuleAlarmPersistenceServiceImpl.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/alarm/RuleAlarmPersistenceServiceImpl.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/alarm/RuleFactValues.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/alarm/RuleFactValues.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/alarm/RuleNotificationService.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/alarm/RuleNotificationService.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/alarm/RuleNotificationServiceImpl.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/alarm/RuleNotificationServiceImpl.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/alarm/TsdbWindowDataSource.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/alarm/TsdbWindowDataSource.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/alarm/WindowSample.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/alarm/WindowSample.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/alarm/WindowSampleBuffer.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/alarm/WindowSampleBuffer.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/alarm/WindowSampleKey.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/alarm/WindowSampleKey.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/analytics/DataAnalyticsService.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/analytics/DataAnalyticsService.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/analytics/impl/DataAnalyticsServiceImpl.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/analytics/impl/DataAnalyticsServiceImpl.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/impl/CommandHistoryServiceImpl.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/impl/CommandHistoryServiceImpl.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/impl/DashboardServiceImpl.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/impl/DashboardServiceImpl.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/impl/DeviceStateServiceImpl.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/impl/DeviceStateServiceImpl.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/impl/DeviceStatusServiceImpl.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/impl/DeviceStatusServiceImpl.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/impl/DriverStateServiceImpl.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/impl/DriverStateServiceImpl.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/impl/DriverStatusServiceImpl.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/impl/DriverStatusServiceImpl.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/impl/EntityStateExpiryScanner.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/impl/EntityStateExpiryScanner.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/impl/EventHistoryServiceImpl.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/impl/EventHistoryServiceImpl.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/impl/PointCommandServiceImpl.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/impl/PointCommandServiceImpl.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/impl/PointValueServiceImpl.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/impl/PointValueServiceImpl.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/impl/ScheduleForDataServiceImpl.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/impl/ScheduleForDataServiceImpl.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/impl/SystemHealthServiceImpl.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/impl/SystemHealthServiceImpl.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/store/impl/PointValueIngestServiceImpl.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/store/impl/PointValueIngestServiceImpl.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/controller/AnalyticsController.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/controller/AnalyticsController.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/controller/CommandHistoryController.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/controller/CommandHistoryController.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/controller/DashboardController.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/controller/DashboardController.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/controller/DeviceStatusController.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/controller/DeviceStatusController.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/controller/DriverStatusController.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/controller/DriverStatusController.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/controller/EventHistoryController.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/controller/EventHistoryController.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/controller/PointCommandController.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/controller/PointCommandController.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/controller/PointCommandHistoryController.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/controller/PointCommandHistoryController.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/model/EntityStateDO.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/model/EntityStateDO.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/property/AlarmWindowProperties.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/property/AlarmWindowProperties.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/CommandCallVO.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/CommandCallVO.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/CommandHistoryQueryVO.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/CommandHistoryQueryVO.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/EventHistoryQueryVO.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/EventHistoryQueryVO.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/EventReportVO.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/EventReportVO.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/analytics/AnalyticsModel.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/analytics/AnalyticsModel.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/dashboard/AlertActivityCellVO.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/dashboard/AlertActivityCellVO.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/dashboard/AlertBulkConfirmVO.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/dashboard/AlertBulkConfirmVO.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/dashboard/AlertItemVO.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/dashboard/AlertItemVO.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/dashboard/AlertStatsVO.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/dashboard/AlertStatsVO.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/dashboard/AlertTypeBucketVO.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/dashboard/AlertTypeBucketVO.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/dashboard/LatestPointValueVO.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/dashboard/LatestPointValueVO.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/dashboard/SystemHealthVO.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/dashboard/SystemHealthVO.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/dashboard/TimeseriesPointVO.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/dashboard/TimeseriesPointVO.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/dashboard/TopEntityVO.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/dashboard/TopEntityVO.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/mapper/AlertMapper.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/mapper/AlertMapper.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/mapper/EntityStateMapper.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/mapper/EntityStateMapper.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/rabbit/CommandDeadReceiver.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/rabbit/CommandDeadReceiver.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/rabbit/CommandResultReceiver.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/rabbit/CommandResultReceiver.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/rabbit/DriverTimeoutCheckReceiver.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/rabbit/DriverTimeoutCheckReceiver.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/rabbit/PointCommandDeadReceiver.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/rabbit/PointCommandDeadReceiver.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/rabbit/PointCommandResultReceiver.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/rabbit/PointCommandResultReceiver.java)
- [dc3-common/dc3-common-data/src/main/resources/mapping/AlertMapper.xml](dc3-common/dc3-common-data/src/main/resources/mapping/AlertMapper.xml)
- [dc3-common/dc3-common-data/src/test/java/io/github/pnoker/common/data/biz/alarm/AlarmRuleTriggerServiceImplTest.java](dc3-common/dc3-common-data/src/test/java/io/github/pnoker/common/data/biz/alarm/AlarmRuleTriggerServiceImplTest.java)
- [dc3-common/dc3-common-data/src/test/java/io/github/pnoker/common/data/biz/alarm/NotifyTaskSenderTest.java](dc3-common/dc3-common-data/src/test/java/io/github/pnoker/common/data/biz/alarm/NotifyTaskSenderTest.java)
- [dc3-common/dc3-common-data/src/test/java/io/github/pnoker/common/data/biz/alarm/NotifyWorkerTest.java](dc3-common/dc3-common-data/src/test/java/io/github/pnoker/common/data/biz/alarm/NotifyWorkerTest.java)
- [dc3-common/dc3-common-data/src/test/java/io/github/pnoker/common/data/biz/alarm/TsdbWindowDataSourceTest.java](dc3-common/dc3-common-data/src/test/java/io/github/pnoker/common/data/biz/alarm/TsdbWindowDataSourceTest.java)
- [dc3-common/dc3-common-data/src/test/java/io/github/pnoker/common/data/biz/alarm/WindowSampleBufferTest.java](dc3-common/dc3-common-data/src/test/java/io/github/pnoker/common/data/biz/alarm/WindowSampleBufferTest.java)
- [dc3-common/dc3-common-data/src/test/java/io/github/pnoker/common/data/biz/analytics/impl/DataAnalyticsServiceImplTest.java](dc3-common/dc3-common-data/src/test/java/io/github/pnoker/common/data/biz/analytics/impl/DataAnalyticsServiceImplTest.java)
- [dc3-common/dc3-common-data/src/test/java/io/github/pnoker/common/data/biz/impl/CommandHistoryServiceImplTest.java](dc3-common/dc3-common-data/src/test/java/io/github/pnoker/common/data/biz/impl/CommandHistoryServiceImplTest.java)
- [dc3-common/dc3-common-data/src/test/java/io/github/pnoker/common/data/biz/impl/DeviceStateServiceImplTest.java](dc3-common/dc3-common-data/src/test/java/io/github/pnoker/common/data/biz/impl/DeviceStateServiceImplTest.java)
- [dc3-common/dc3-common-data/src/test/java/io/github/pnoker/common/data/biz/impl/DeviceStatusServiceImplTest.java](dc3-common/dc3-common-data/src/test/java/io/github/pnoker/common/data/biz/impl/DeviceStatusServiceImplTest.java)
- [dc3-common/dc3-common-data/src/test/java/io/github/pnoker/common/data/biz/impl/DriverStateServiceImplTest.java](dc3-common/dc3-common-data/src/test/java/io/github/pnoker/common/data/biz/impl/DriverStateServiceImplTest.java)
- [dc3-common/dc3-common-data/src/test/java/io/github/pnoker/common/data/biz/impl/DriverStatusServiceImplTest.java](dc3-common/dc3-common-data/src/test/java/io/github/pnoker/common/data/biz/impl/DriverStatusServiceImplTest.java)
- [dc3-common/dc3-common-data/src/test/java/io/github/pnoker/common/data/biz/impl/EntityStateExpiryScannerTest.java](dc3-common/dc3-common-data/src/test/java/io/github/pnoker/common/data/biz/impl/EntityStateExpiryScannerTest.java)
- [dc3-common/dc3-common-data/src/test/java/io/github/pnoker/common/data/biz/impl/EventHistoryServiceImplTest.java](dc3-common/dc3-common-data/src/test/java/io/github/pnoker/common/data/biz/impl/EventHistoryServiceImplTest.java)
- [dc3-common/dc3-common-data/src/test/java/io/github/pnoker/common/data/biz/impl/PointCommandServiceImplTest.java](dc3-common/dc3-common-data/src/test/java/io/github/pnoker/common/data/biz/impl/PointCommandServiceImplTest.java)
- [dc3-common/dc3-common-data/src/test/java/io/github/pnoker/common/data/biz/impl/PointValueServiceImplTest.java](dc3-common/dc3-common-data/src/test/java/io/github/pnoker/common/data/biz/impl/PointValueServiceImplTest.java)
- [dc3-common/dc3-common-data/src/test/java/io/github/pnoker/common/data/biz/impl/ScheduleForDataServiceImplTest.java](dc3-common/dc3-common-data/src/test/java/io/github/pnoker/common/data/biz/impl/ScheduleForDataServiceImplTest.java)
- [dc3-common/dc3-common-data/src/test/java/io/github/pnoker/common/data/job/HourlyJobForDataTest.java](dc3-common/dc3-common-data/src/test/java/io/github/pnoker/common/data/job/HourlyJobForDataTest.java)
- [dc3-common/dc3-common-facade/dc3-common-facade-grpc/src/main/java/io/github/pnoker/common/facade/grpc/config/GrpcFacadeAutoConfiguration.java](dc3-common/dc3-common-facade/dc3-common-facade-grpc/src/main/java/io/github/pnoker/common/facade/grpc/config/GrpcFacadeAutoConfiguration.java)
- [dc3-common/dc3-common-facade/dc3-common-facade-grpc/src/main/java/io/github/pnoker/common/facade/grpc/config/GrpcFacadeProperties.java](dc3-common/dc3-common-facade/dc3-common-facade-grpc/src/main/java/io/github/pnoker/common/facade/grpc/config/GrpcFacadeProperties.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/biz/impl/ImportDeviceServiceImpl.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/biz/impl/ImportDeviceServiceImpl.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/controller/CommandController.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/controller/CommandController.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/controller/EventController.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/controller/EventController.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/entity/vo/TopicVO.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/entity/vo/TopicVO.java)
- [dc3-common/dc3-common-model/src/main/java/io/github/pnoker/common/entity/dto/NotifyTaskDTO.java](dc3-common/dc3-common-model/src/main/java/io/github/pnoker/common/entity/dto/NotifyTaskDTO.java)
- [dc3-common/dc3-common-model/src/main/java/io/github/pnoker/common/entity/dto/PointCommandResultDTO.java](dc3-common/dc3-common-model/src/main/java/io/github/pnoker/common/entity/dto/PointCommandResultDTO.java)
- [dc3-db/dc3-db-core/src/main/java/io/github/pnoker/common/config/MybatisPlusConfig.java](dc3-db/dc3-db-core/src/main/java/io/github/pnoker/common/config/MybatisPlusConfig.java)
- [dc3-db/dc3-db-core/src/main/resources/META-INF/spring.factories](dc3-db/dc3-db-core/src/main/resources/META-INF/spring.factories)
- [dc3-driver/dc3-driver-http/src/main/java/io/github/pnoker/driver/service/impl/HttpDriverCustomServiceImpl.java](dc3-driver/dc3-driver-http/src/main/java/io/github/pnoker/driver/service/impl/HttpDriverCustomServiceImpl.java)

</details>



The Data Service is a core microservice in the IoT-DC3 platform responsible for device data collection, processing, storage, and management of device/driver status information. It acts as the central hub for handling all device measurements (point values), evaluating alarm rules, and maintaining real-time state information about connected entities.

## Overview

The Data Service performs several critical functions within the IoT-DC3 platform:

1.  **Data Ingestion**: Collecting and storing point values from protocol drivers via the `PointValueIngestService` [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/impl/PointValueServiceImpl.java:96-98]().
2.  **Status Tracking**: Monitoring device and driver online/offline status using a heartbeat lease system [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/impl/EntityStateExpiryScanner.java:53-60]().
3.  **Alarm Engine**: Evaluating point values against rules and triggering notifications [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/alarm/AlarmRuleTriggerServiceImpl.java:23-23]().
4.  **Analytics & Dashboard**: Providing aggregated statistics, time-series data, and health snapshots for the frontend [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/impl/DashboardServiceImpl.java:68-75]().
5.  **History Management**: Maintaining event, command, and point value history across pluggable TSDB and relational stores.

Sources:
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/impl/PointValueServiceImpl.java]()
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/impl/DashboardServiceImpl.java]()
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/impl/EntityStateExpiryScanner.java]()

## Core Components

### Point Value Service
The `PointValueService` manages the lifecycle of telemetry data. Writes are orchestrated through `PointValueIngestService`, while reads are fulfilled by the `TsdbStore` (history) and `PointValueLatestService` (latest projection) [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/impl/PointValueServiceImpl.java:62-66]().

#### Data Flow: Ingestion to Alarm
When a driver reports data, the service stamps it with an `operateTime` and persists it before triggering alarm evaluation [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/impl/PointValueServiceImpl.java:110-125]().

```mermaid
sequenceDiagram
    participant Driver as "Protocol Driver"
    participant PVS as "PointValueServiceImpl"
    participant TSDB as "TsdbStore (SPI)"
    participant Alarm as "AlarmRuleTriggerService"
    
    Driver->>PVS: save(PointValueBO)
    PVS->>PVS: setOperateTime(now)
    PVS->>TSDB: persistPointValue()
    PVS->>Alarm: processPointValue(pointValueBO)
    Alarm->>Alarm: Evaluate Rules
```
Sources:
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/impl/PointValueServiceImpl.java:104-126]()

### Status & Health Management
The platform tracks entity health through the `EntityStateManager`. A dedicated `EntityStateExpiryScanner` uses a RabbitMQ-based tick system to claim expired leases and mark devices offline [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/impl/EntityStateExpiryScanner.java:53-65]().

#### System Health Snapshot
The `SystemHealthServiceImpl` probes internal centers (Auth, Manager) and infrastructure (Database, MQ) to provide a real-time health dashboard [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/impl/SystemHealthServiceImpl.java:129-137]().

```mermaid
flowchart LR
    subgraph "Status Monitoring"
        Scanner["EntityStateExpiryScanner"]
        Heartbeat["Heartbeat Receiver"]
        StateDB[("dc3_entity_state")]
    end

    Heartbeat -- "Renew Lease" --> StateDB
    Scanner -- "Check expire_time <= now()" --> StateDB
    Scanner -- "Claim Offline" --> AlarmService["AlarmRuleTriggerService"]
    
    subgraph "Health Probes"
        HealthSvc["SystemHealthServiceImpl"]
        HealthSvc -- "gRPC Probe" --> ManagerFacade["DriverFacade/DeviceFacade"]
        HealthSvc -- "JDBC Probe" --> DataSource["DataSource"]
    end
```
Sources:
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/impl/EntityStateExpiryScanner.java:96-117]()
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/impl/SystemHealthServiceImpl.java:145-162]()

### Alarm & Notification Engine
The alarm system consists of `AlarmRuleTriggerService` for evaluation and `RuleNotificationService` for dispatching alerts through various channels (Email, Webhook, etc.) [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/alarm/RuleNotificationServiceImpl.java:70-89]().

- **Rule Matching**: Uses `NotifyPolicyEngine` to decide if a notification should be sent based on suppression or repetition rules [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/alarm/RuleNotificationServiceImpl.java:130-134]().
- **Dispatch**: Messages are rendered via `MessageRenderService` and published to MQ via `NotifyTaskSender` [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/alarm/RuleNotificationServiceImpl.java:136-152]().

Sources:
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/alarm/RuleNotificationServiceImpl.java:91-154]()

## Dashboard & Analytics APIs
The `DashboardController` provides high-level aggregation for the UI, including:
- **Today Stats**: Delta comparisons of point/alert counts [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/controller/DashboardController.java:93-105]().
- **Latency Histogram**: Distribution of collection-to-storage latency [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/impl/DashboardServiceImpl.java:129-147]().
- **Activity Heatmap**: 7x24 grid of device activity or alarm frequency [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/impl/DashboardServiceImpl.java:150-176]().

### Alarm Aggregate Queries
The `AlertMapper` performs complex SQL aggregations over the `dc3_entity_alarm` table, supporting PostgreSQL and MySQL dialects for features like JSON extraction and date truncation [dc3-common/dc3-common-data/src/main/resources/mapping/AlertMapper.xml:29-150]().

| Feature | Code Entity | Table/Source |
| :--- | :--- | :--- |
| **Alert Counters** | `AlertMapper.countAll` | `dc3_entity_alarm` |
| **Time Series** | `DashboardService.timeseries` | `TsdbStore` |
| **Top Entities** | `DashboardService.top` | `TsdbStore` |
| **System Health** | `SystemHealthService.snapshot` | Multi-probe |

Sources:
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/DashboardService.java]()
- [dc3-common/dc3-common-data/src/main/resources/mapping/AlertMapper.xml]()

## Implementation Detail: Entity State Lease
The system uses an atomic claim mechanism in `EntityStateMapper` to prevent race conditions during state transitions.

```sql
-- Conceptual claim logic in EntityStateMapper.xml
UPDATE dc3_entity_state 
SET state_flag = #{offlineFlag}, 
    lease_version = lease_version + 1,
    expire_time = ...
WHERE id IN (...) AND lease_version = old_version
```
Sources:
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/impl/EntityStateExpiryScanner.java:125-140]()
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/mapper/EntityStateMapper.java]()

---

# Page: Agentic Service

# Agentic Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dc3-api/dc3-api-auth/src/main/protobuf/api/common/auth/mcp_runtime.proto](dc3-api/dc3-api-auth/src/main/protobuf/api/common/auth/mcp_runtime.proto)
- [dc3-api/dc3-api-auth/src/main/protobuf/api/common/auth/tenant.proto](dc3-api/dc3-api-auth/src/main/protobuf/api/common/auth/tenant.proto)
- [dc3-api/dc3-api-auth/src/main/protobuf/api/common/auth/token.proto](dc3-api/dc3-api-auth/src/main/protobuf/api/common/auth/token.proto)
- [dc3-common/dc3-common-agentic/pom.xml](dc3-common/dc3-common-agentic/pom.xml)
- [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/config/ChatClientConfig.java](dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/config/ChatClientConfig.java)
- [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/config/ChatClientFactory.java](dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/config/ChatClientFactory.java)
- [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/config/MessageChatMemoryRepository.java](dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/config/MessageChatMemoryRepository.java)
- [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/controller/ActionController.java](dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/controller/ActionController.java)
- [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/controller/AttachmentController.java](dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/controller/AttachmentController.java)
- [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/controller/ChatController.java](dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/controller/ChatController.java)
- [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/controller/MessageController.java](dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/controller/MessageController.java)
- [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/controller/ModelController.java](dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/controller/ModelController.java)
- [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/controller/ProviderController.java](dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/controller/ProviderController.java)
- [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/controller/SessionController.java](dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/controller/SessionController.java)
- [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/entity/bo/ActionBO.java](dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/entity/bo/ActionBO.java)
- [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/entity/bo/AttachmentBO.java](dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/entity/bo/AttachmentBO.java)
- [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/entity/bo/MessageBO.java](dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/entity/bo/MessageBO.java)
- [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/entity/bo/ModelConfigBO.java](dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/entity/bo/ModelConfigBO.java)
- [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/entity/bo/ModelProviderBO.java](dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/entity/bo/ModelProviderBO.java)
- [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/entity/bo/SessionBO.java](dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/entity/bo/SessionBO.java)
- [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/entity/builder/ActionBuilder.java](dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/entity/builder/ActionBuilder.java)
- [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/entity/builder/AttachmentBuilder.java](dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/entity/builder/AttachmentBuilder.java)
- [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/entity/builder/MessageBuilder.java](dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/entity/builder/MessageBuilder.java)
- [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/entity/builder/ModelConfigBuilder.java](dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/entity/builder/ModelConfigBuilder.java)
- [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/entity/builder/ModelProviderBuilder.java](dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/entity/builder/ModelProviderBuilder.java)
- [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/entity/dto/ChatMessageDTO.java](dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/entity/dto/ChatMessageDTO.java)
- [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/entity/model/AgenticMessageContent.java](dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/entity/model/AgenticMessageContent.java)
- [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/entity/model/AgenticRunEvent.java](dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/entity/model/AgenticRunEvent.java)
- [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/entity/model/ModelConfigDO.java](dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/entity/model/ModelConfigDO.java)
- [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/entity/model/ModelProviderDO.java](dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/entity/model/ModelProviderDO.java)
- [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/entity/model/SessionDO.java](dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/entity/model/SessionDO.java)
- [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/entity/vo/MessageVO.java](dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/entity/vo/MessageVO.java)
- [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/entity/vo/ModelConfigVO.java](dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/entity/vo/ModelConfigVO.java)
- [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/entity/vo/ModelProviderVO.java](dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/entity/vo/ModelProviderVO.java)
- [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/entity/vo/SessionVO.java](dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/entity/vo/SessionVO.java)
- [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/service/AgenticChatService.java](dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/service/AgenticChatService.java)
- [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/service/SessionService.java](dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/service/SessionService.java)
- [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/service/chat/AgenticChatRequestPreparer.java](dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/service/chat/AgenticChatRequestPreparer.java)
- [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/service/chat/AgenticChatResponseCodec.java](dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/service/chat/AgenticChatResponseCodec.java)
- [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/service/chat/AgenticMessageRecorder.java](dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/service/chat/AgenticMessageRecorder.java)
- [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/service/chat/AgenticPreparedChatBO.java](dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/service/chat/AgenticPreparedChatBO.java)
- [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/service/chat/AgenticPromptBuilder.java](dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/service/chat/AgenticPromptBuilder.java)
- [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/service/impl/ActionServiceImpl.java](dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/service/impl/ActionServiceImpl.java)
- [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/service/impl/AgenticChatServiceImpl.java](dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/service/impl/AgenticChatServiceImpl.java)
- [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/service/impl/AttachmentServiceImpl.java](dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/service/impl/AttachmentServiceImpl.java)
- [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/service/impl/MessageServiceImpl.java](dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/service/impl/MessageServiceImpl.java)
- [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/service/impl/ModelConfigServiceImpl.java](dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/service/impl/ModelConfigServiceImpl.java)
- [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/service/impl/ModelProviderServiceImpl.java](dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/service/impl/ModelProviderServiceImpl.java)
- [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/service/impl/SessionServiceImpl.java](dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/service/impl/SessionServiceImpl.java)
- [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/service/runtime/AgenticToolTracingCallback.java](dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/service/runtime/AgenticToolTracingCallback.java)
- [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/service/runtime/AgenticToolTracingCallbackProvider.java](dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/service/runtime/AgenticToolTracingCallbackProvider.java)
- [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/service/runtime/OpenAiCompatibleAgenticRuntime.java](dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/service/runtime/OpenAiCompatibleAgenticRuntime.java)
- [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/tools/PointValueTool.java](dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/tools/PointValueTool.java)
- [dc3-common/dc3-common-agentic/src/test/java/io/github/pnoker/common/agentic/config/ChatClientConfigTest.java](dc3-common/dc3-common-agentic/src/test/java/io/github/pnoker/common/agentic/config/ChatClientConfigTest.java)
- [dc3-common/dc3-common-agentic/src/test/java/io/github/pnoker/common/agentic/scan/AgenticAnnotationGateTest.java](dc3-common/dc3-common-agentic/src/test/java/io/github/pnoker/common/agentic/scan/AgenticAnnotationGateTest.java)
- [dc3-common/dc3-common-agentic/src/test/java/io/github/pnoker/common/agentic/service/chat/AgenticChatResponseCodecTest.java](dc3-common/dc3-common-agentic/src/test/java/io/github/pnoker/common/agentic/service/chat/AgenticChatResponseCodecTest.java)
- [dc3-common/dc3-common-agentic/src/test/java/io/github/pnoker/common/agentic/service/chat/AgenticPromptBuilderTest.java](dc3-common/dc3-common-agentic/src/test/java/io/github/pnoker/common/agentic/service/chat/AgenticPromptBuilderTest.java)
- [dc3-common/dc3-common-agentic/src/test/java/io/github/pnoker/common/agentic/service/impl/MessageServiceImplTest.java](dc3-common/dc3-common-agentic/src/test/java/io/github/pnoker/common/agentic/service/impl/MessageServiceImplTest.java)
- [dc3-common/dc3-common-agentic/src/test/java/io/github/pnoker/common/agentic/service/impl/SessionServiceImplTest.java](dc3-common/dc3-common-agentic/src/test/java/io/github/pnoker/common/agentic/service/impl/SessionServiceImplTest.java)
- [dc3-common/dc3-common-agentic/src/test/java/io/github/pnoker/common/agentic/service/runtime/AgenticToolTracingCallbackTest.java](dc3-common/dc3-common-agentic/src/test/java/io/github/pnoker/common/agentic/service/runtime/AgenticToolTracingCallbackTest.java)
- [dc3-common/dc3-common-agentic/src/test/java/io/github/pnoker/common/agentic/tools/PointValueToolTest.java](dc3-common/dc3-common-agentic/src/test/java/io/github/pnoker/common/agentic/tools/PointValueToolTest.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/biz/TokenService.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/biz/TokenService.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/controller/TokenController.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/controller/TokenController.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/grpc/McpRuntimeServer.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/grpc/McpRuntimeServer.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/tool/McpOpenApiAggregator.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/tool/McpOpenApiAggregator.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/tool/ToolQuality.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/tool/ToolQuality.java)
- [dc3-common/dc3-common-auth/src/test/java/io/github/pnoker/common/auth/biz/impl/DictionaryForAuthServiceImplTest.java](dc3-common/dc3-common-auth/src/test/java/io/github/pnoker/common/auth/biz/impl/DictionaryForAuthServiceImplTest.java)
- [dc3-common/dc3-common-auth/src/test/java/io/github/pnoker/common/auth/biz/impl/ResourceRegistrySyncServiceImplTest.java](dc3-common/dc3-common-auth/src/test/java/io/github/pnoker/common/auth/biz/impl/ResourceRegistrySyncServiceImplTest.java)
- [dc3-common/dc3-common-auth/src/test/java/io/github/pnoker/common/auth/biz/impl/TokenServiceImplTest.java](dc3-common/dc3-common-auth/src/test/java/io/github/pnoker/common/auth/biz/impl/TokenServiceImplTest.java)
- [dc3-common/dc3-common-auth/src/test/java/io/github/pnoker/common/auth/grpc/McpRuntimeServerTest.java](dc3-common/dc3-common-auth/src/test/java/io/github/pnoker/common/auth/grpc/McpRuntimeServerTest.java)
- [dc3-common/dc3-common-auth/src/test/java/io/github/pnoker/common/auth/tool/McpOpenApiAggregatorTest.java](dc3-common/dc3-common-auth/src/test/java/io/github/pnoker/common/auth/tool/McpOpenApiAggregatorTest.java)
- [dc3-common/dc3-common-auth/src/test/java/io/github/pnoker/common/auth/tool/ToolQualityAggregationTest.java](dc3-common/dc3-common-auth/src/test/java/io/github/pnoker/common/auth/tool/ToolQualityAggregationTest.java)
- [dc3-common/dc3-common-auth/src/test/resources/openapi/openapi-fixturesvc.json](dc3-common/dc3-common-auth/src/test/resources/openapi/openapi-fixturesvc.json)
- [dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/constant/service/AgenticConstant.java](dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/constant/service/AgenticConstant.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/alarm/MessageRenderServiceImpl.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/alarm/MessageRenderServiceImpl.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/controller/PointValueController.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/controller/PointValueController.java)
- [dc3-common/dc3-common-facade/dc3-common-facade-api/src/main/java/io/github/pnoker/common/facade/api/McpRuntimeFacade.java](dc3-common/dc3-common-facade/dc3-common-facade-api/src/main/java/io/github/pnoker/common/facade/api/McpRuntimeFacade.java)
- [dc3-common/dc3-common-facade/dc3-common-facade-api/src/main/java/io/github/pnoker/common/facade/entity/bo/FacadeDriverDeviceStatusSummaryBO.java](dc3-common/dc3-common-facade/dc3-common-facade-api/src/main/java/io/github/pnoker/common/facade/entity/bo/FacadeDriverDeviceStatusSummaryBO.java)
- [dc3-common/dc3-common-facade/dc3-common-facade-grpc/src/main/java/io/github/pnoker/common/facade/grpc/McpRuntimeGrpcFacade.java](dc3-common/dc3-common-facade/dc3-common-facade-grpc/src/main/java/io/github/pnoker/common/facade/grpc/McpRuntimeGrpcFacade.java)
- [dc3-common/dc3-common-facade/dc3-common-facade-local-auth/src/main/java/io/github/pnoker/common/facade/local/McpRuntimeLocalFacade.java](dc3-common/dc3-common-facade/dc3-common-facade-local-auth/src/main/java/io/github/pnoker/common/facade/local/McpRuntimeLocalFacade.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/service/TopicService.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/service/TopicService.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/service/impl/TopicServiceImpl.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/service/impl/TopicServiceImpl.java)
- [dc3-common/dc3-common-public/src/test/java/io/github/pnoker/common/utils/KeyUtilTest.java](dc3-common/dc3-common-public/src/test/java/io/github/pnoker/common/utils/KeyUtilTest.java)
- [dc3-common/dc3-common-resource-registrar/src/main/java/io/github/pnoker/common/resource/registrar/scan/ApiAnnotationValidator.java](dc3-common/dc3-common-resource-registrar/src/main/java/io/github/pnoker/common/resource/registrar/scan/ApiAnnotationValidator.java)
- [dc3-common/dc3-common-resource-registrar/src/main/java/io/github/pnoker/common/resource/registrar/scan/ControllerAnnotationGate.java](dc3-common/dc3-common-resource-registrar/src/main/java/io/github/pnoker/common/resource/registrar/scan/ControllerAnnotationGate.java)
- [dc3-common/dc3-common-resource-registrar/src/test/java/io/github/pnoker/common/resource/registrar/scan/ApiAnnotationValidatorTest.java](dc3-common/dc3-common-resource-registrar/src/test/java/io/github/pnoker/common/resource/registrar/scan/ApiAnnotationValidatorTest.java)
- [dc3-common/dc3-common-resource-registrar/src/test/java/io/github/pnoker/common/resource/registrar/scan/ControllerAnnotationGateTest.java](dc3-common/dc3-common-resource-registrar/src/test/java/io/github/pnoker/common/resource/registrar/scan/ControllerAnnotationGateTest.java)
- [dc3-common/dc3-common-resource-registrar/src/test/java/io/github/pnoker/common/resource/registrar/scan/ValidatorFixtures.java](dc3-common/dc3-common-resource-registrar/src/test/java/io/github/pnoker/common/resource/registrar/scan/ValidatorFixtures.java)
- [dc3-common/dc3-common-resource-registrar/src/test/java/io/github/pnoker/common/resource/registrar/scan/gatefixtures/DefectiveController.java](dc3-common/dc3-common-resource-registrar/src/test/java/io/github/pnoker/common/resource/registrar/scan/gatefixtures/DefectiveController.java)
- [dc3-common/dc3-common-resource-registrar/src/test/java/io/github/pnoker/common/resource/registrar/scan/gatefixtures/WellFormedController.java](dc3-common/dc3-common-resource-registrar/src/test/java/io/github/pnoker/common/resource/registrar/scan/gatefixtures/WellFormedController.java)
- [dc3-db/dc3-db-postgres/pom.xml](dc3-db/dc3-db-postgres/pom.xml)
- [dc3-driver/dc3-driver-can/src/main/java/io/github/pnoker/driver/service/impl/CanDriverCustomServiceImpl.java](dc3-driver/dc3-driver-can/src/main/java/io/github/pnoker/driver/service/impl/CanDriverCustomServiceImpl.java)

</details>



The **Agentic Service** is the AI-powered orchestration center of the IoT-DC3 platform. It provides an OpenAI-compatible chat interface that allows users to interact with the IoT ecosystem using natural language. The service leverages Large Language Models (LLMs) and the Model Context Protocol (MCP) to perform platform actions, query device data, and manage conversation state.

## 1. Service Orchestration

The core logic for handling AI interactions resides in the `AgenticChatServiceImpl`, which orchestrates the flow between user requests, LLM execution, and result persistence. It supports both blocking (synchronous) and streaming (Server-Sent Events) completion modes.

### Chat Data Flow
The following diagram illustrates the lifecycle of a chat request from the initial API call to the final LLM response, highlighting the interaction between the request preparer, the runtime, and the message recorder.

**Diagram: Chat Execution Pipeline**
```mermaid
sequenceDiagram
    participant C as ChatController
    participant P as AgenticChatRequestPreparer
    participant R as AgenticRuntime
    participant M as AgenticMessageRecorder
    participant LLM as LLM Provider (OpenAI/Anthropic)

    C->>P: prepare(request, userHeader)
    P->>P: resolveModel() & buildToolContext()
    P->>M: persistUserMessage()
    C->>R: call() or stream()
    R->>LLM: Chat Request + Tools + Memory
    LLM-->>R: Tool Call / Content Delta
    R->>M: persistAssistantMessage()
    R-->>C: ChatCompletionResponseVO / SSE
```

**Sources:**
- `AgenticChatServiceImpl.java` [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/service/impl/AgenticChatServiceImpl.java:55-122]()
- `AgenticChatRequestPreparer.java` [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/service/chat/AgenticChatRequestPreparer.java:80-120]()

## 2. LLM Provider Configuration

The service utilizes a dynamic factory pattern to manage multiple LLM providers. Configurations are stored in the database, allowing for runtime switching between models and providers without service restarts.

### ChatClientFactory
The `ChatClientFactory` is responsible for:
*   **Model Resolution**: Selecting the best available model based on a three-level fallback: Requested -> Default -> Spring AI Fallback [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/config/ChatClientFactory.java:109-134]().
*   **Client Caching**: Caching `ChatClient` instances per provider (OpenAI, Anthropic, etc.) [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/config/ChatClientFactory.java:74-74]().
*   **Advisor Injection**: Wiring clients with `MessageChatMemoryAdvisor` and `ToolCallingAdvisor` [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/config/ChatClientFactory.java:137-160]().

**Sources:**
- `ChatClientFactory.java` [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/config/ChatClientFactory.java:72-134]()
- `ChatClientConfig.java` [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/config/ChatClientConfig.java:56-155]()

## 3. Tool Calling and Native Tools

The Agentic Service enables LLMs to interact with the platform through "Native Tools". These tools are Java methods annotated to be discoverable by the LLM, allowing it to fetch real-time data or perform actions.

### Supported Native Tools
| Tool Class | Responsibility |
| :--- | :--- |
| `DeviceTool` | Lookup device metadata and status. |
| `PointValueTool` | Read real-time and historical point values. |
| `DriverTool` | Query driver information and health. |
| `TenantTool` | Resolve tenant-specific context. |
| `SystemTool` | Monitor platform health and service status. |

**Sources:**
- `ChatClientConfig.java` [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/config/ChatClientConfig.java:143-155]()
- `PointValueTool.java` [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/tools/PointValueTool.java]()

## 4. Model Context Protocol (MCP) Integration

Beyond native tools, the service implements the **Model Context Protocol (MCP)** to allow external agents or the gateway to securely access platform capabilities.

### MCP Runtime and Facade
The MCP integration is split between the Auth service (providing security and discovery) and the Gateway/Agentic layers (consuming the tools).

*   **`McpRuntimeServer`**: A gRPC server in the Auth service that handles introspection, tool listing, and authorization [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/grpc/McpRuntimeServer.java:53-146]().
*   **`McpRuntimeGrpcFacade`**: A client-side abstraction used to communicate with the `McpRuntimeServer` via gRPC [dc3-common/dc3-common-facade/dc3-common-facade-grpc/src/main/java/io/github/pnoker/common/facade/grpc/McpRuntimeGrpcFacade.java:48-116]().

**Diagram: MCP Tool Resolution & Auth**
```mermaid
graph TD
    subgraph "Gateway Space"
        G_CTRL["McpGatewayController"]
        G_FACADE["McpRuntimeGrpcFacade"]
    end

    subgraph "Auth Service Space"
        A_GRPC["McpRuntimeServer"]
        A_BIZ["OAuthMcpRuntimeService"]
    end

    G_CTRL -- "calls" --> G_FACADE
    G_FACADE -- "gRPC: ResolveTool" --> A_GRPC
    A_GRPC -- "executes" --> A_BIZ
    A_BIZ -- "returns Metadata" --> A_GRPC
```

**Sources:**
- `mcp_runtime.proto` [dc3-api/dc3-api-auth/src/main/protobuf/api/common/auth/mcp_runtime.proto:30-45]()
- `McpRuntimeServer.java` [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/grpc/McpRuntimeServer.java:53-71]()
- `McpRuntimeGrpcFacade.java` [dc3-common/dc3-common-facade/dc3-common-facade-grpc/src/main/java/io/github/pnoker/common/facade/grpc/McpRuntimeGrpcFacade.java:48-63]()

## 5. Session and Memory Management

Conversation state is persisted in the `dc3_message` and `dc3_session` tables. This allows the AI to maintain context across multiple turns and allows users to resume past conversations.

### Session Lifecycle
1.  **Touch**: When a chat request arrives, `SessionServiceImpl.touch()` updates the session's `last_active_time` or creates a new one if the `conversationId` is new [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/service/impl/SessionServiceImpl.java:66-89]().
2.  **Memory Retrieval**: The `MessageChatMemoryRepository` fetches the last `N` messages from the database to populate the LLM prompt context [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/config/ChatClientConfig.java:82-102]().
3.  **Persistence**: `AgenticMessageRecorder` saves both the user's prompt and the assistant's response (including reasoning content) [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/service/impl/AgenticChatServiceImpl.java:70-94]().

**Sources:**
- `SessionServiceImpl.java` [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/service/impl/SessionServiceImpl.java:55-121]()
- `SessionController.java` [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/controller/SessionController.java:82-121]()
- `MessageChatMemoryRepository.java` [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/config/MessageChatMemoryRepository.java]()

## 6. Security and Auditing

All AI-triggered actions are subject to the platform's RBAC and auditing policies.

*   **Risk Levels**: Tools are annotated with risk levels (LOW/MEDIUM/HIGH). HIGH risk actions (like writing a point value or deleting a session) require explicit authorization [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/controller/SessionController.java:132-135]().
*   **Auditing**: The `McpRuntimeServer.audit` method records every tool invocation, including the `trace_id`, `principal_id`, and `duration_ms` for compliance and debugging [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/grpc/McpRuntimeServer.java:149-154]().

**Sources:**
- `McpRuntimeServer.java` [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/grpc/McpRuntimeServer.java:119-146]()
- `TokenController.java` [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/controller/TokenController.java:118-121]()

---

# Page: Device Drivers

# Device Drivers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dc3-common/dc3-common-driver/README.md](dc3-common/dc3-common-driver/README.md)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/init/DriverInitRunner.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/init/DriverInitRunner.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/job/BufferRepublishScheduleJob.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/job/BufferRepublishScheduleJob.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/job/DriverReadScheduleJob.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/job/DriverReadScheduleJob.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/DriverCustomService.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/DriverCustomService.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/DriverLifecycle.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/DriverLifecycle.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/DriverMetadataListener.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/DriverMetadataListener.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/DriverProtocol.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/DriverProtocol.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/DriverReadService.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/DriverReadService.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/DriverRegisterService.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/DriverRegisterService.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/DriverScheduleService.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/DriverScheduleService.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/DriverSenderService.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/DriverSenderService.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/DriverWriteService.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/DriverWriteService.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverReadServiceImpl.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverReadServiceImpl.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverRegisterServiceImpl.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverRegisterServiceImpl.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverScheduleServiceImpl.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverScheduleServiceImpl.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverSenderServiceImpl.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverSenderServiceImpl.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverWriteServiceImpl.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverWriteServiceImpl.java)
- [dc3-driver/dc3-driver-listening-virtual/README.md](dc3-driver/dc3-driver-listening-virtual/README.md)
- [dc3-driver/dc3-driver-modbus-tcp/README.md](dc3-driver/dc3-driver-modbus-tcp/README.md)
- [dc3-driver/dc3-driver-mqtt/README.md](dc3-driver/dc3-driver-mqtt/README.md)
- [dc3-driver/dc3-driver-opc-da/README.md](dc3-driver/dc3-driver-opc-da/README.md)
- [dc3-driver/dc3-driver-opc-ua/README.md](dc3-driver/dc3-driver-opc-ua/README.md)
- [dc3-driver/dc3-driver-plcs7/README.md](dc3-driver/dc3-driver-plcs7/README.md)
- [dc3-driver/dc3-driver-virtual/README.md](dc3-driver/dc3-driver-virtual/README.md)

</details>



## Purpose and Scope

Device drivers in the IoT-DC3 platform serve as the protocol-specific bridge between physical hardware and the platform's core microservices. They encapsulate the complexity of industrial and IoT protocols, providing a unified interface for data ingestion and command execution. This page provides a high-level overview of the driver SDK lifecycle and the various protocol implementations available.

For a deep dive into the underlying SDK, see [Driver Framework](#4.1). For implementation details of specific protocols, see [Protocol-Specific Drivers](#4.2).

## Driver SDK Lifecycle

The driver framework, defined in `dc3-common-driver`, provides a standardized bootstrap sequence managed by the `DriverInitRunner` [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/init/DriverInitRunner.java:52-52](). This ensures that every driver, regardless of protocol, follows a consistent startup pattern:

1.  **Buffer Initialization**: The `BufferService` starts a local SQLite-backed outbox to ensure data persistence during network partitions [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/init/DriverInitRunner.java:89-89]().
2.  **Registration**: The driver registers its capabilities and attributes with the `manager` center via gRPC [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverRegisterServiceImpl.java:58-65]().
3.  **Custom Initialization**: The protocol-specific `initial()` hook is called [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/init/DriverInitRunner.java:96-96]().
4.  **Schedule Activation**: The `DriverScheduleService` starts Quartz jobs for health checks, lease renewals, and periodic reads [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverScheduleServiceImpl.java:65-135]().

### Driver Service Interaction

The following diagram illustrates how the `DriverCustomService` SPI bridges the generic SDK logic with protocol-specific implementations.

**Driver Entity Relationship**
```mermaid
classDiagram
    class DriverInitRunner {
        +run(ApplicationArguments)
    }
    class DriverCustomService {
        <<interface>>
        +initial()
        +read()
        +write()
    }
    class DriverSenderService {
        <<interface>>
        +pointValueSender(PointValue)
        +deviceStatusSender(Long, EntityStatusEnum)
    }
    class DriverReadService {
        <<interface>>
        +read(Long deviceId, Long pointId)
    }

    DriverInitRunner --> DriverCustomService : invokes initial()
    DriverReadService --> DriverCustomService : delegates to read()
    DriverCustomService --> DriverSenderService : reports data
```

Sources:
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/init/DriverInitRunner.java:67-76]()
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/DriverCustomService.java:36-36]()
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverReadServiceImpl.java:69-75]()

## Data Ingestion and Command Execution

Drivers facilitate two primary data flows:
*   **Northbound (Ingestion)**: Drivers collect data via polling (e.g., Modbus) or listening (e.g., MQTT) and use `DriverSenderService` to publish to the message broker [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverSenderServiceImpl.java:58-84]().
*   **Southbound (Commands)**: The `DriverWriteService` resolves metadata and triggers protocol-specific writes through the `DriverCustomService.write()` method [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverWriteServiceImpl.java:121-122]().

**Command and Data Flow Path**
```mermaid
flowchart LR
    subgraph "Core Services"
        Manager["dc3-center-manager"]
        Data["dc3-center-data"]
    end

    subgraph "Driver Process"
        SDK["dc3-common-driver"]
        Custom["DriverCustomServiceImpl"]
        Buffer["BufferService (SQLite)"]
    end

    Manager -- "gRPC (Metadata)" --> SDK
    Data -- "MQ (Write Command)" --> SDK
    SDK -- "write()" --> Custom
    Custom -- "Protocol I/O" --> Device["Physical Device"]
    Device -- "Protocol I/O" --> Custom
    Custom -- "pointValueSender()" --> SDK
    SDK -- "persist" --> Buffer
    Buffer -- "republish" --> Data
```

Sources:
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverWriteServiceImpl.java:78-87]()
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverSenderServiceImpl.java:80-83]()
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverReadServiceImpl.java:109-113]()

## Driver Framework
The common driver framework (`dc3-common-driver`) provides shared services for metadata management, connection backoff, and Quartz-based scheduling. It ensures that protocol developers only need to focus on the `DriverCustomService` implementation.

Key components include:
*   **Metadata Services**: `DeviceMetadata`, `DriverMetadata`, and `PointMetadata` provide cached access to platform configurations [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverWriteServiceImpl.java:55-66]().
*   **Connection Backoff**: Prevents hammering unreachable devices by tracking failures and enforcing delays [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverReadServiceImpl.java:76-80]().

For details, see [Driver Framework](#4.1).

## Protocol-Specific Drivers
IoT-DC3 includes a wide array of pre-built drivers for industrial and IoT standards. Each driver defines its own set of `DriverAttributes` (e.g., IP/Port) and `PointAttributes` (e.g., Register Offset, Topic Name).

| Driver | Protocol Type | Key Attributes |
| :--- | :--- | :--- |
| **Modbus TCP** | Polling | Slave ID, Function Code, Offset [dc3-driver/dc3-driver-modbus-tcp/README.md:21-28]() |
| **MQTT** | Listening | Topic, QoS, ClientID [dc3-driver/dc3-driver-mqtt/README.md:1-10]() |
| **OPC UA** | Session-based | Namespace, Tag, Endpoint Path [dc3-driver/dc3-driver-opc-ua/README.md:14-28]() |
| **PLC S7** | S7 Protocol | Rack, Slot, DB Number [dc3-driver/dc3-driver-plcs7/README.md:1-10]() |
| **Virtual** | Simulated | Random Data Generation [dc3-driver/dc3-driver-virtual/README.md:1-10]() |

For details, see [Protocol-Specific Drivers](#4.2).

---

# Page: Driver Framework

# Driver Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dc3-api/dc3-api-data/src/main/protobuf/api/common/data/point_value.proto](dc3-api/dc3-api-data/src/main/protobuf/api/common/data/point_value.proto)
- [dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/constant/driver/ScheduleConstant.java](dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/constant/driver/ScheduleConstant.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/PointValueService.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/PointValueService.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/model/PointValueDO.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/model/PointValueDO.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/PointValueVO.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/PointValueVO.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/grpc/server/CommandHistoryServer.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/grpc/server/CommandHistoryServer.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/grpc/server/EventHistoryServer.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/grpc/server/EventHistoryServer.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/grpc/server/PointValueServer.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/grpc/server/PointValueServer.java)
- [dc3-common/dc3-common-data/src/test/java/io/github/pnoker/common/data/grpc/server/PointValueServerTest.java](dc3-common/dc3-common-data/src/test/java/io/github/pnoker/common/data/grpc/server/PointValueServerTest.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/entity/bean/PointValue.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/entity/bean/PointValue.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/entity/property/DriverProperties.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/entity/property/DriverProperties.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/event/metadata/MetadataEventListener.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/event/metadata/MetadataEventListener.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/event/metadata/MetadataEventPublisher.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/event/metadata/MetadataEventPublisher.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/grpc/client/DeviceClient.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/grpc/client/DeviceClient.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/grpc/client/DriverClient.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/grpc/client/DriverClient.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/grpc/client/PointClient.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/grpc/client/PointClient.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/init/DriverInitRunner.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/init/DriverInitRunner.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/job/BufferRepublishScheduleJob.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/job/BufferRepublishScheduleJob.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/job/DriverCustomScheduleJob.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/job/DriverCustomScheduleJob.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/job/DriverReadScheduleJob.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/job/DriverReadScheduleJob.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/metadata/AbstractMetadataCache.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/metadata/AbstractMetadataCache.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/metadata/DeviceMetadata.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/metadata/DeviceMetadata.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/metadata/DriverMetadata.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/metadata/DriverMetadata.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/metadata/PointMetadata.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/metadata/PointMetadata.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/receiver/rabbit/MetadataReceiver.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/receiver/rabbit/MetadataReceiver.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/DriverCustomService.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/DriverCustomService.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/DriverLifecycle.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/DriverLifecycle.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/DriverMetadataListener.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/DriverMetadataListener.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/DriverProtocol.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/DriverProtocol.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/DriverReadService.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/DriverReadService.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/DriverRegisterService.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/DriverRegisterService.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/DriverScheduleService.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/DriverScheduleService.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/DriverSenderService.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/DriverSenderService.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/DriverWriteService.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/DriverWriteService.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverReadServiceImpl.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverReadServiceImpl.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverRegisterServiceImpl.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverRegisterServiceImpl.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverScheduleServiceImpl.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverScheduleServiceImpl.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverSenderServiceImpl.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverSenderServiceImpl.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverWriteServiceImpl.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverWriteServiceImpl.java)
- [dc3-common/dc3-common-driver/src/test/java/io/github/pnoker/common/driver/event/metadata/MetadataEventPublisherTest.java](dc3-common/dc3-common-driver/src/test/java/io/github/pnoker/common/driver/event/metadata/MetadataEventPublisherTest.java)
- [dc3-common/dc3-common-driver/src/test/java/io/github/pnoker/common/driver/metadata/DeviceMetadataTest.java](dc3-common/dc3-common-driver/src/test/java/io/github/pnoker/common/driver/metadata/DeviceMetadataTest.java)
- [dc3-common/dc3-common-driver/src/test/java/io/github/pnoker/common/driver/receiver/rabbit/MetadataReceiverTest.java](dc3-common/dc3-common-driver/src/test/java/io/github/pnoker/common/driver/receiver/rabbit/MetadataReceiverTest.java)
- [dc3-common/dc3-common-facade/dc3-common-facade-api/src/main/java/io/github/pnoker/common/facade/api/PointValueFacade.java](dc3-common/dc3-common-facade/dc3-common-facade-api/src/main/java/io/github/pnoker/common/facade/api/PointValueFacade.java)
- [dc3-common/dc3-common-facade/dc3-common-facade-grpc/src/main/java/io/github/pnoker/common/facade/grpc/PointValueGrpcFacade.java](dc3-common/dc3-common-facade/dc3-common-facade-grpc/src/main/java/io/github/pnoker/common/facade/grpc/PointValueGrpcFacade.java)
- [dc3-common/dc3-common-facade/dc3-common-facade-local-data/src/main/java/io/github/pnoker/common/facade/local/PointValueLocalFacade.java](dc3-common/dc3-common-facade/dc3-common-facade-local-data/src/main/java/io/github/pnoker/common/facade/local/PointValueLocalFacade.java)
- [dc3-common/dc3-common-manager/src/test/java/io/github/pnoker/common/manager/event/metadata/MetadataEventListenerTest.java](dc3-common/dc3-common-manager/src/test/java/io/github/pnoker/common/manager/event/metadata/MetadataEventListenerTest.java)
- [dc3-common/dc3-common-manager/src/test/java/io/github/pnoker/common/manager/grpc/server/driver/DriverDriverServerTest.java](dc3-common/dc3-common-manager/src/test/java/io/github/pnoker/common/manager/grpc/server/driver/DriverDriverServerTest.java)
- [dc3-common/dc3-common-manager/src/test/java/io/github/pnoker/common/manager/job/HourlyJobForManagerTest.java](dc3-common/dc3-common-manager/src/test/java/io/github/pnoker/common/manager/job/HourlyJobForManagerTest.java)
- [dc3-common/dc3-common-public/src/test/java/io/github/pnoker/common/contract/ApiRouteNamingContractTest.java](dc3-common/dc3-common-public/src/test/java/io/github/pnoker/common/contract/ApiRouteNamingContractTest.java)
- [dc3-driver/dc3-driver-listening-virtual/src/main/resources/application.yml](dc3-driver/dc3-driver-listening-virtual/src/main/resources/application.yml)
- [dc3-driver/dc3-driver-lwm2m/src/main/resources/application.yml](dc3-driver/dc3-driver-lwm2m/src/main/resources/application.yml)
- [dc3-driver/dc3-driver-modbus-tcp/src/main/resources/application.yml](dc3-driver/dc3-driver-modbus-tcp/src/main/resources/application.yml)
- [dc3-driver/dc3-driver-mqtt/src/main/resources/application.yml](dc3-driver/dc3-driver-mqtt/src/main/resources/application.yml)
- [dc3-driver/dc3-driver-opc-da/src/main/resources/application.yml](dc3-driver/dc3-driver-opc-da/src/main/resources/application.yml)
- [dc3-driver/dc3-driver-opc-ua/src/main/resources/application.yml](dc3-driver/dc3-driver-opc-ua/src/main/resources/application.yml)
- [dc3-driver/dc3-driver-plcs7/src/main/resources/application.yml](dc3-driver/dc3-driver-plcs7/src/main/resources/application.yml)
- [dc3-driver/dc3-driver-virtual/src/main/resources/application.yml](dc3-driver/dc3-driver-virtual/src/main/resources/application.yml)

</details>



The Driver Framework (`dc3-common-driver`) is a standardized SDK that provides the foundational abstractions for implementing protocol-specific device drivers. It manages the lifecycle of a driver instance, handles metadata synchronization with the Manager service via gRPC and RabbitMQ, provides a durable SQLite-based outbox for data reliability, and defines the SPI (Service Provider Interface) that all protocol implementations must follow.

## Architecture and Data Flow

The framework acts as an intermediary between physical devices and the platform's core services (`dc3-center-manager` and `dc3-center-data`). It abstracts away the complexities of message queuing, metadata caching, and health reporting.

### Natural Language to Code Entity Mapping

| System Concept | Code Entity | Role |
| :--- | :--- | :--- |
| **Driver SDK Entry** | `DriverInitRunner` | Orchestrates startup, registration, and task scheduling. |
| **Protocol Implementation** | `DriverCustomService` | The SPI interface implemented by specific drivers (e.g., MQTT, Modbus). |
| **Metadata Registry** | `DriverMetadata`, `DeviceMetadata` | Local Caffeine-backed caches for device/point configurations. |
| **Outbound Dispatcher** | `DriverSenderServiceImpl` | Handles sending point values, alarms, and status updates. |
| **Local Buffer** | `BufferService` | SQLite-based outbox for point values during broker outages. |
| **Metadata Sync** | `MetadataReceiver` | RabbitMQ listener that invalidates local caches on platform changes. |

### Component Interaction Diagram

```mermaid
flowchart TD
    subgraph "dc3-common-driver (SDK)"
        Init["DriverInitRunner"]
        Register["DriverRegisterService"]
        Metadata["DriverMetadata / DeviceMetadata"]
        Sender["DriverSenderServiceImpl"]
        Buffer["BufferService (SQLite)"]
        Receiver["MetadataReceiver (RabbitMQ)"]
    end

    subgraph "Custom Driver (e.g., dc3-driver-mqtt)"
        CustomImpl["DriverCustomServiceImpl"]
    end

    subgraph "Center Services"
        Manager["dc3-center-manager (gRPC/MQ)"]
        Data["dc3-center-data (MQ)"]
    end

    Init --> Register
    Register -- "gRPC: DriverApi" --> Manager
    Init -- "gRPC: DeviceApi" --> Metadata
    Receiver -- "MQ: METADATA" --> Manager
    Receiver -- "Invalidate" --> Metadata
    
    CustomImpl -- "Read/Write" --> Metadata
    CustomImpl -- "Send Value" --> Sender
    Sender -- "Store" --> Buffer
    Buffer -- "Publish (MQ: VALUE)" --> Data
```
Sources:
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/init/DriverInitRunner.java]()
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverSenderServiceImpl.java:75-83]()
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/receiver/rabbit/MetadataReceiver.java:69-71]()

## Core Framework Services

### 1. DriverInitRunner & Registration
The `DriverInitRunner` is the bootstrap component. It executes the following sequence:
1. **Registration**: Calls `DriverRegisterService` to register the driver instance with `dc3-center-manager` via gRPC.
2. **Metadata Loading**: Fetches initial driver, device, and point metadata.
3. **Task Scheduling**: Initializes Quartz jobs for periodic reading (`DriverReadScheduleJob`), health checks, and custom driver tasks.
4. **Custom Init**: Invokes `driverCustomService.initial()` for protocol-specific setup.

Sources:
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/init/DriverInitRunner.java]()
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverRegisterServiceImpl.java]()

### 2. Metadata Management & Sync
Metadata is cached locally using Caffeine to minimize gRPC overhead. Freshness is maintained via `MetadataReceiver`, which listens to the `MqTopic.METADATA` broadcast exchange.

*   **DeviceMetadata**: Caches `DeviceBO` objects. If a device is deleted in the Manager but the driver misses the event, `postLoad` will prune orphan IDs during the next periodic scan [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/metadata/DeviceMetadata.java:86-94]().
*   **Attribute Resolution**: `getDriverConfig` and `getPointConfig` resolve the specific configuration values (e.g., Modbus Slave ID, MQTT Topic) required for communication [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/metadata/DeviceMetadata.java:105-133]().

Sources:
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/metadata/DeviceMetadata.java]()
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/receiver/rabbit/MetadataReceiver.java:91-110]()

### 3. DriverSenderService & SQLite Outbox
The `DriverSenderServiceImpl` is responsible for all outbound communication.
*   **Point Values**: Values are first passed to `BufferService` to be stored in a local SQLite database (`buffer.db`). This ensures that if the message broker (RabbitMQ) is down, data is not lost. The `BufferRepublishScheduleJob` periodically retries sending buffered values [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverSenderServiceImpl.java:80-83]().
*   **Health Reporting**: `deviceStatusSender` reports the online/offline state of devices with a lease timeout [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverSenderServiceImpl.java:115-135]().
*   **Alarms**: Provides methods to send driver-scoped and device-scoped alarms [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverSenderServiceImpl.java:143-182]().

Sources:
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverSenderServiceImpl.java]()
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/job/BufferRepublishScheduleJob.java]()

## Protocol Implementation (DriverCustomService)

To create a new driver, developers implement `DriverCustomService`. The framework handles the "outer" logic (metadata lookups, error logging, MQ dispatch), while the custom service handles the "inner" protocol logic.

### Read/Write Flow Entity Diagram

```mermaid
sequenceDiagram
    participant SDK as DriverWriteServiceImpl
    participant Custom as DriverCustomServiceImpl
    participant Backoff as ConnectionBackoff
    participant Device as Physical Device

    SDK->>Backoff: shouldAttempt(deviceId)
    Backoff-->>SDK: true
    SDK->>Custom: write(driverConfig, pointConfig, device, point, value)
    Custom->>Device: Protocol Write (e.g., Modbus FC6)
    Device-->>Custom: Ack
    Custom-->>SDK: true
    SDK->>Backoff: recordSuccess(deviceId)
    SDK->>Sender: pointValueSender(echoValue)
```

*   **DriverWriteServiceImpl**: Resolves all necessary metadata and configs before calling the custom implementation. It also implements a `ConnectionBackoff` mechanism to prevent flooding unreachable devices [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverWriteServiceImpl.java:88-135]().
*   **DriverReadServiceImpl**: Similar to write, it orchestrates periodic or on-demand reads, delegating the protocol-specific bit-parsing to the custom service.

Sources:
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverWriteServiceImpl.java]()
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/DriverCustomService.java]()

## Configuration (application.yml)

Every driver requires a `dc3.driver` configuration block. This defines the driver's identity and its expected attributes.

| Property | Description |
| :--- | :--- |
| `tenant` | The tenant ownership of the driver [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/entity/property/DriverProperties.java:58](). |
| `schedule.read` | Cron expression for periodic data collection [dc3-driver/dc3-driver-virtual/src/main/resources/application.yml:27-29](). |
| `health.device` | Configuration for how often to report device status [dc3-driver/dc3-driver-virtual/src/main/resources/application.yml:33-38](). |
| `driver-attribute` | Definitions of global driver settings (e.g., Host, Port) [dc3-driver/dc3-driver-modbus-tcp/src/main/resources/application.yml:39-49](). |
| `point-attribute` | Definitions of point-specific settings (e.g., SlaveID, Offset) [dc3-driver/dc3-driver-modbus-tcp/src/main/resources/application.yml:50-65](). |
| `buffer.db-path` | Path to the local SQLite outbox database [dc3-driver/dc3-driver-virtual/src/main/resources/application.yml:80](). |

Sources:
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/entity/property/DriverProperties.java]()
- [dc3-driver/dc3-driver-virtual/src/main/resources/application.yml]()
- [dc3-driver/dc3-driver-modbus-tcp/src/main/resources/application.yml]()

---

# Page: Protocol-Specific Drivers

# Protocol-Specific Drivers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/validator/PointCommandValidator.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/validator/PointCommandValidator.java)
- [dc3-common/dc3-common-driver/README.md](dc3-common/dc3-common-driver/README.md)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/support/TypedValueConverter.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/support/TypedValueConverter.java)
- [dc3-common/dc3-common-gateway/src/main/java/io/github/pnoker/common/gateway/filter/AuthenticGatewayFilterFactory.java](dc3-common/dc3-common-gateway/src/main/java/io/github/pnoker/common/gateway/filter/AuthenticGatewayFilterFactory.java)
- [dc3-common/dc3-common-public/src/main/java/io/github/pnoker/common/utils/FileUtil.java](dc3-common/dc3-common-public/src/main/java/io/github/pnoker/common/utils/FileUtil.java)
- [dc3-common/dc3-common-sql/README.md](dc3-common/dc3-common-sql/README.md)
- [dc3-common/dc3-common-sql/src/main/java/io/github/pnoker/common/sql/AbstractJdbcDriverCustomService.java](dc3-common/dc3-common-sql/src/main/java/io/github/pnoker/common/sql/AbstractJdbcDriverCustomService.java)
- [dc3-common/dc3-common-sql/src/test/java/io/github/pnoker/common/sql/JdbcDriverCustomServiceTest.java](dc3-common/dc3-common-sql/src/test/java/io/github/pnoker/common/sql/JdbcDriverCustomServiceTest.java)
- [dc3-driver/dc3-driver-bacnet-ip/src/main/java/io/github/pnoker/driver/service/impl/BacnetIpDriverCustomServiceImpl.java](dc3-driver/dc3-driver-bacnet-ip/src/main/java/io/github/pnoker/driver/service/impl/BacnetIpDriverCustomServiceImpl.java)
- [dc3-driver/dc3-driver-ble/src/main/java/io/github/pnoker/driver/service/impl/BleDriverCustomServiceImpl.java](dc3-driver/dc3-driver-ble/src/main/java/io/github/pnoker/driver/service/impl/BleDriverCustomServiceImpl.java)
- [dc3-driver/dc3-driver-ble/src/main/java/io/github/pnoker/driver/service/impl/BleManagerFactory.java](dc3-driver/dc3-driver-ble/src/main/java/io/github/pnoker/driver/service/impl/BleManagerFactory.java)
- [dc3-driver/dc3-driver-ble/src/test/java/io/github/pnoker/driver/service/impl/BleDriverCustomServiceImplTest.java](dc3-driver/dc3-driver-ble/src/test/java/io/github/pnoker/driver/service/impl/BleDriverCustomServiceImplTest.java)
- [dc3-driver/dc3-driver-coap/src/main/java/io/github/pnoker/driver/service/impl/CoapDriverCustomServiceImpl.java](dc3-driver/dc3-driver-coap/src/main/java/io/github/pnoker/driver/service/impl/CoapDriverCustomServiceImpl.java)
- [dc3-driver/dc3-driver-ethernet-ip/src/main/java/io/github/pnoker/driver/service/impl/EthernetIpDriverCustomServiceImpl.java](dc3-driver/dc3-driver-ethernet-ip/src/main/java/io/github/pnoker/driver/service/impl/EthernetIpDriverCustomServiceImpl.java)
- [dc3-driver/dc3-driver-fins/src/main/java/io/github/pnoker/driver/service/impl/FinsDriverCustomServiceImpl.java](dc3-driver/dc3-driver-fins/src/main/java/io/github/pnoker/driver/service/impl/FinsDriverCustomServiceImpl.java)
- [dc3-driver/dc3-driver-listening-virtual/README.md](dc3-driver/dc3-driver-listening-virtual/README.md)
- [dc3-driver/dc3-driver-listening-virtual/src/main/java/io/github/pnoker/driver/service/impl/ListeningVirtualDriverCustomServiceImpl.java](dc3-driver/dc3-driver-listening-virtual/src/main/java/io/github/pnoker/driver/service/impl/ListeningVirtualDriverCustomServiceImpl.java)
- [dc3-driver/dc3-driver-listening-virtual/src/main/java/io/github/pnoker/driver/service/netty/NettyServerHandler.java](dc3-driver/dc3-driver-listening-virtual/src/main/java/io/github/pnoker/driver/service/netty/NettyServerHandler.java)
- [dc3-driver/dc3-driver-listening-virtual/src/main/java/io/github/pnoker/driver/service/netty/tcp/NettyTcpServer.java](dc3-driver/dc3-driver-listening-virtual/src/main/java/io/github/pnoker/driver/service/netty/tcp/NettyTcpServer.java)
- [dc3-driver/dc3-driver-listening-virtual/src/main/java/io/github/pnoker/driver/service/netty/tcp/NettyTcpServerHandler.java](dc3-driver/dc3-driver-listening-virtual/src/main/java/io/github/pnoker/driver/service/netty/tcp/NettyTcpServerHandler.java)
- [dc3-driver/dc3-driver-listening-virtual/src/main/java/io/github/pnoker/driver/service/netty/udp/NettyUdpServer.java](dc3-driver/dc3-driver-listening-virtual/src/main/java/io/github/pnoker/driver/service/netty/udp/NettyUdpServer.java)
- [dc3-driver/dc3-driver-listening-virtual/src/main/java/io/github/pnoker/driver/service/netty/udp/NettyUdpServerHandler.java](dc3-driver/dc3-driver-listening-virtual/src/main/java/io/github/pnoker/driver/service/netty/udp/NettyUdpServerHandler.java)
- [dc3-driver/dc3-driver-lwm2m/src/main/java/io/github/pnoker/driver/lwm2m/Lwm2mProperties.java](dc3-driver/dc3-driver-lwm2m/src/main/java/io/github/pnoker/driver/lwm2m/Lwm2mProperties.java)
- [dc3-driver/dc3-driver-lwm2m/src/main/java/io/github/pnoker/driver/lwm2m/Lwm2mServerManager.java](dc3-driver/dc3-driver-lwm2m/src/main/java/io/github/pnoker/driver/lwm2m/Lwm2mServerManager.java)
- [dc3-driver/dc3-driver-melsec/src/main/java/io/github/pnoker/driver/service/impl/MelsecDriverCustomServiceImpl.java](dc3-driver/dc3-driver-melsec/src/main/java/io/github/pnoker/driver/service/impl/MelsecDriverCustomServiceImpl.java)
- [dc3-driver/dc3-driver-modbus-rtu/src/main/java/io/github/pnoker/driver/service/impl/ModbusRtuDriverCustomServiceImpl.java](dc3-driver/dc3-driver-modbus-rtu/src/main/java/io/github/pnoker/driver/service/impl/ModbusRtuDriverCustomServiceImpl.java)
- [dc3-driver/dc3-driver-modbus-tcp/README.md](dc3-driver/dc3-driver-modbus-tcp/README.md)
- [dc3-driver/dc3-driver-modbus-tcp/src/main/java/io/github/pnoker/driver/service/impl/ModbusTcpDriverCustomServiceImpl.java](dc3-driver/dc3-driver-modbus-tcp/src/main/java/io/github/pnoker/driver/service/impl/ModbusTcpDriverCustomServiceImpl.java)
- [dc3-driver/dc3-driver-mqtt/README.md](dc3-driver/dc3-driver-mqtt/README.md)
- [dc3-driver/dc3-driver-mqtt/src/main/java/io/github/pnoker/driver/mqtt/service/impl/MqttReceiveServiceImpl.java](dc3-driver/dc3-driver-mqtt/src/main/java/io/github/pnoker/driver/mqtt/service/impl/MqttReceiveServiceImpl.java)
- [dc3-driver/dc3-driver-mqtt/src/main/java/io/github/pnoker/driver/service/impl/MqttDriverCustomServiceImpl.java](dc3-driver/dc3-driver-mqtt/src/main/java/io/github/pnoker/driver/service/impl/MqttDriverCustomServiceImpl.java)
- [dc3-driver/dc3-driver-mysql/src/main/java/io/github/pnoker/driver/service/impl/MysqlDriverCustomServiceImpl.java](dc3-driver/dc3-driver-mysql/src/main/java/io/github/pnoker/driver/service/impl/MysqlDriverCustomServiceImpl.java)
- [dc3-driver/dc3-driver-mysql/src/test/java/io/github/pnoker/driver/service/impl/MysqlDriverCustomServiceImplTest.java](dc3-driver/dc3-driver-mysql/src/test/java/io/github/pnoker/driver/service/impl/MysqlDriverCustomServiceImplTest.java)
- [dc3-driver/dc3-driver-opc-da/README.md](dc3-driver/dc3-driver-opc-da/README.md)
- [dc3-driver/dc3-driver-opc-da/src/main/java/io/github/pnoker/driver/service/impl/OpcDaDriverCustomServiceImpl.java](dc3-driver/dc3-driver-opc-da/src/main/java/io/github/pnoker/driver/service/impl/OpcDaDriverCustomServiceImpl.java)
- [dc3-driver/dc3-driver-opc-ua/README.md](dc3-driver/dc3-driver-opc-ua/README.md)
- [dc3-driver/dc3-driver-opc-ua/src/main/java/io/github/pnoker/driver/key/KeyLoader.java](dc3-driver/dc3-driver-opc-ua/src/main/java/io/github/pnoker/driver/key/KeyLoader.java)
- [dc3-driver/dc3-driver-opc-ua/src/main/java/io/github/pnoker/driver/key/OpcUaKeyLoaderFactory.java](dc3-driver/dc3-driver-opc-ua/src/main/java/io/github/pnoker/driver/key/OpcUaKeyLoaderFactory.java)
- [dc3-driver/dc3-driver-opc-ua/src/main/java/io/github/pnoker/driver/service/impl/OpcUaDriverCustomServiceImpl.java](dc3-driver/dc3-driver-opc-ua/src/main/java/io/github/pnoker/driver/service/impl/OpcUaDriverCustomServiceImpl.java)
- [dc3-driver/dc3-driver-opc-ua/src/test/java/io/github/pnoker/driver/key/KeyLoaderTest.java](dc3-driver/dc3-driver-opc-ua/src/test/java/io/github/pnoker/driver/key/KeyLoaderTest.java)
- [dc3-driver/dc3-driver-opc-ua/src/test/java/io/github/pnoker/driver/service/impl/OpcUaDriverCustomServiceImplTest.java](dc3-driver/dc3-driver-opc-ua/src/test/java/io/github/pnoker/driver/service/impl/OpcUaDriverCustomServiceImplTest.java)
- [dc3-driver/dc3-driver-oracle/README.md](dc3-driver/dc3-driver-oracle/README.md)
- [dc3-driver/dc3-driver-oracle/src/main/java/io/github/pnoker/driver/service/impl/OracleDriverCustomServiceImpl.java](dc3-driver/dc3-driver-oracle/src/main/java/io/github/pnoker/driver/service/impl/OracleDriverCustomServiceImpl.java)
- [dc3-driver/dc3-driver-oracle/src/main/resources/application.yml](dc3-driver/dc3-driver-oracle/src/main/resources/application.yml)
- [dc3-driver/dc3-driver-oracle/src/test/java/io/github/pnoker/driver/service/impl/OracleDriverCustomServiceImplTest.java](dc3-driver/dc3-driver-oracle/src/test/java/io/github/pnoker/driver/service/impl/OracleDriverCustomServiceImplTest.java)
- [dc3-driver/dc3-driver-plcs7/README.md](dc3-driver/dc3-driver-plcs7/README.md)
- [dc3-driver/dc3-driver-plcs7/src/main/java/io/github/pnoker/driver/service/impl/PlcS7DriverCustomServiceImpl.java](dc3-driver/dc3-driver-plcs7/src/main/java/io/github/pnoker/driver/service/impl/PlcS7DriverCustomServiceImpl.java)
- [dc3-driver/dc3-driver-postgresql/src/main/java/io/github/pnoker/driver/service/impl/PostgresqlDriverCustomServiceImpl.java](dc3-driver/dc3-driver-postgresql/src/main/java/io/github/pnoker/driver/service/impl/PostgresqlDriverCustomServiceImpl.java)
- [dc3-driver/dc3-driver-postgresql/src/test/java/io/github/pnoker/driver/service/impl/PostgresqlDriverCustomServiceIT.java](dc3-driver/dc3-driver-postgresql/src/test/java/io/github/pnoker/driver/service/impl/PostgresqlDriverCustomServiceIT.java)
- [dc3-driver/dc3-driver-postgresql/src/test/java/io/github/pnoker/driver/service/impl/PostgresqlDriverCustomServiceImplTest.java](dc3-driver/dc3-driver-postgresql/src/test/java/io/github/pnoker/driver/service/impl/PostgresqlDriverCustomServiceImplTest.java)
- [dc3-driver/dc3-driver-serial/src/main/java/io/github/pnoker/driver/service/impl/SerialFrameParser.java](dc3-driver/dc3-driver-serial/src/main/java/io/github/pnoker/driver/service/impl/SerialFrameParser.java)
- [dc3-driver/dc3-driver-serial/src/main/java/io/github/pnoker/driver/service/impl/SerialPortConnection.java](dc3-driver/dc3-driver-serial/src/main/java/io/github/pnoker/driver/service/impl/SerialPortConnection.java)
- [dc3-driver/dc3-driver-sl651/src/main/java/io/github/pnoker/driver/service/impl/Sl651DriverCustomServiceImpl.java](dc3-driver/dc3-driver-sl651/src/main/java/io/github/pnoker/driver/service/impl/Sl651DriverCustomServiceImpl.java)
- [dc3-driver/dc3-driver-sl651/src/test/java/io/github/pnoker/driver/service/impl/Sl651DriverCustomServiceImplTest.java](dc3-driver/dc3-driver-sl651/src/test/java/io/github/pnoker/driver/service/impl/Sl651DriverCustomServiceImplTest.java)
- [dc3-driver/dc3-driver-snmp/src/main/java/io/github/pnoker/driver/service/impl/SnmpDriverCustomServiceImpl.java](dc3-driver/dc3-driver-snmp/src/main/java/io/github/pnoker/driver/service/impl/SnmpDriverCustomServiceImpl.java)
- [dc3-driver/dc3-driver-sqlserver/src/main/java/io/github/pnoker/driver/service/impl/SqlserverDriverCustomServiceImpl.java](dc3-driver/dc3-driver-sqlserver/src/main/java/io/github/pnoker/driver/service/impl/SqlserverDriverCustomServiceImpl.java)
- [dc3-driver/dc3-driver-sqlserver/src/test/java/io/github/pnoker/driver/service/impl/SqlserverDriverCustomServiceImplTest.java](dc3-driver/dc3-driver-sqlserver/src/test/java/io/github/pnoker/driver/service/impl/SqlserverDriverCustomServiceImplTest.java)
- [dc3-driver/dc3-driver-tcp-udp/src/main/java/io/github/pnoker/driver/service/impl/TcpUdpDriverCustomServiceImpl.java](dc3-driver/dc3-driver-tcp-udp/src/main/java/io/github/pnoker/driver/service/impl/TcpUdpDriverCustomServiceImpl.java)
- [dc3-driver/dc3-driver-virtual/README.md](dc3-driver/dc3-driver-virtual/README.md)
- [dc3-driver/dc3-driver-virtual/src/main/java/io/github/pnoker/driver/service/impl/VirtualDriverCustomServiceImpl.java](dc3-driver/dc3-driver-virtual/src/main/java/io/github/pnoker/driver/service/impl/VirtualDriverCustomServiceImpl.java)
- [dc3-driver/dc3-driver-zigbee/src/main/java/io/github/pnoker/driver/service/impl/ZigbeeDriverCustomServiceImpl.java](dc3-driver/dc3-driver-zigbee/src/main/java/io/github/pnoker/driver/service/impl/ZigbeeDriverCustomServiceImpl.java)
- [dc3-driver/dc3-driver-zigbee/src/main/java/io/github/pnoker/driver/service/impl/ZigbeeNetworkManagerFactory.java](dc3-driver/dc3-driver-zigbee/src/main/java/io/github/pnoker/driver/service/impl/ZigbeeNetworkManagerFactory.java)
- [dc3-driver/dc3-driver-zigbee/src/test/java/io/github/pnoker/driver/service/impl/ZigbeeDriverCustomServiceImplTest.java](dc3-driver/dc3-driver-zigbee/src/test/java/io/github/pnoker/driver/service/impl/ZigbeeDriverCustomServiceImplTest.java)

</details>



## Introduction

Protocol-specific drivers in the IoT DC3 platform serve as the interface layer between various IoT devices and the DC3 platform core services. These drivers implement the `DriverCustomService` SPI defined in the [Driver Framework](4.1) to provide protocol-level I/O, connection management, and data parsing.

Sources: [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/DriverCustomService.java:1-38](), [dc3-driver/dc3-driver-modbus-tcp/src/main/java/io/github/pnoker/driver/service/impl/ModbusTcpDriverCustomServiceImpl.java:72-81]()

## Driver Classification

The platform categorizes drivers based on their communication initiation pattern:

```mermaid
graph TB
    subgraph "Driver Communication Models"
        Client["[DRIVER_CLIENT]<br/>Actively polls devices"]
        Server["[DRIVER_SERVER]<br/>Passively receives data"]
        Gateway["[GATEWAY]<br/>Bridges external ecosystems"]
    end

    subgraph "Client Implementations"
        ModbusTCP["ModbusTcpDriverCustomServiceImpl"]
        OPCUA["OpcUaDriverCustomServiceImpl"]
        PLCS7["PlcS7DriverCustomServiceImpl"]
        JDBC["AbstractJdbcDriverCustomService"]
    end

    subgraph "Server Implementations"
        MQTT["MqttDriverCustomServiceImpl"]
        Listening["ListeningVirtualDriverCustomServiceImpl"]
    end

    Client --> ModbusTCP
    Client --> OPCUA
    Client --> PLCS7
    Client --> JDBC

    Server --> MQTT
    Server --> Listening
```

Sources: [dc3-driver/dc3-driver-modbus-tcp/src/main/java/io/github/pnoker/driver/service/impl/ModbusTcpDriverCustomServiceImpl.java:72-81](), [dc3-driver/dc3-driver-mqtt/src/main/java/io/github/pnoker/driver/service/impl/MqttDriverCustomServiceImpl.java:74-81](), [dc3-common/dc3-common-sql/src/main/java/io/github/pnoker/common/sql/AbstractJdbcDriverCustomService.java:40-50]()

## Protocol Implementations

### Modbus TCP Driver
The Modbus TCP driver manages `ModbusMaster` instances to communicate with industrial PLCs and sensors.

*   **Implementation**: Uses `modbus4j` for protocol framing [dc3-driver/dc3-driver-modbus-tcp/src/main/java/io/github/pnoker/driver/service/impl/ModbusTcpDriverCustomServiceImpl.java:86]().
*   **Connection Management**: Caches connections in a `connectMap` [dc3-driver/dc3-driver-modbus-tcp/src/main/java/io/github/pnoker/driver/service/impl/ModbusTcpDriverCustomServiceImpl.java:94]().
*   **Backoff Logic**: Implements a `FAILURE_BACKOFF_THRESHOLD` of 3 to prevent connection storms against unreachable devices [dc3-driver/dc3-driver-modbus-tcp/src/main/java/io/github/pnoker/driver/service/impl/ModbusTcpDriverCustomServiceImpl.java:77-81]().
*   **Function Codes**: Supports Reading (FC 1-4) and Writing (Coils/Registers) [dc3-driver/dc3-driver-modbus-tcp/src/main/java/io/github/pnoker/driver/service/impl/ModbusTcpDriverCustomServiceImpl.java:131-143]().

### MQTT Driver
Unlike polling drivers, the MQTT driver is reactive. It handles incoming telemetry via the `MqttReceiveService`.

*   **Async Reception**: Data is ingested via `receiveValue(MqttMessage)` and forwarded to `driverSenderService.pointValueSender()` [dc3-driver/dc3-driver-mqtt/src/main/java/io/github/pnoker/driver/mqtt/service/impl/MqttReceiveServiceImpl.java:83-96]().
*   **Health Monitoring**: Monitors broker connectivity by listening to `MqttIntegrationEvent` (e.g., `MqttSubscribedEvent`) [dc3-driver/dc3-driver-mqtt/src/main/java/io/github/pnoker/driver/service/impl/MqttDriverCustomServiceImpl.java:148-161]().
*   **Event Reporting**: Supports reporting platform events based on MQTT payloads using `eventFacade` [dc3-driver/dc3-driver-mqtt/src/main/java/io/github/pnoker/driver/mqtt/service/impl/MqttReceiveServiceImpl.java:132-173]().

### OPC UA Driver
Provides secure industrial data access using the Eclipse Milo stack.

*   **Security**: Manages X.509 certificates via `OpcUaKeyLoaderFactory` [dc3-driver/dc3-driver-opc-ua/src/main/java/io/github/pnoker/driver/service/impl/OpcUaDriverCustomServiceImpl.java:138-144]().
*   **Node Access**: Maps DC3 Points to OPC UA `NodeId` using namespace and tag configurations [dc3-driver/dc3-driver-opc-ua/src/main/java/io/github/pnoker/driver/service/impl/OpcUaDriverCustomServiceImpl.java:235-245]().
*   **Stateful Connectivity**: Maintains an `OpcUaClient` cache and handles automatic re-connection during health checks [dc3-driver/dc3-driver-opc-ua/src/main/java/io/github/pnoker/driver/service/impl/OpcUaDriverCustomServiceImpl.java:153-170]().

### PLC S7 Driver
Communicates with Siemens S7-200/300/400/1200/1500 PLCs.

*   **Framing**: Uses `com.github.xingshuangs.iot` protocol library [dc3-driver/dc3-driver-plcs7/src/main/java/io/github/pnoker/driver/service/impl/PlcS7DriverCustomServiceImpl.java:20-21]().
*   **Memory Areas**: Supports DB, Input, Output, and Merker areas via `PlcS7PointVariable` [dc3-driver/dc3-driver-plcs7/src/main/java/io/github/pnoker/driver/service/impl/PlcS7DriverCustomServiceImpl.java:38]().
*   **Concurrency**: Uses a `ReentrantLock` per connection to ensure thread-safe request/response cycles [dc3-driver/dc3-driver-plcs7/src/main/java/io/github/pnoker/driver/service/impl/PlcS7DriverCustomServiceImpl.java:122-134]().

### JDBC (SQL) Drivers
The platform provides a base `AbstractJdbcDriverCustomService` for interacting with relational databases as if they were IoT devices.

*   **Generic Logic**: Handles `HikariDataSource` pooling and SQL execution [dc3-common/dc3-common-sql/src/main/java/io/github/pnoker/common/sql/AbstractJdbcDriverCustomService.java:40-100]().
*   **MySQL/PostgreSQL/Oracle/SQLServer**: Specific implementations override `buildJdbcUrl` and `getDriverClassName` [dc3-driver/dc3-driver-oracle/src/main/java/io/github/pnoker/driver/service/impl/OracleDriverCustomServiceImpl.java:44-56]().

### Listening Virtual Driver
A Netty-based driver that opens ports to receive raw TCP/UDP packets.

*   **Netty Integration**: Starts `NettyTcpServer` and `NettyUdpServer` during `initial()` [dc3-driver/dc3-driver-listening-virtual/src/main/java/io/github/pnoker/driver/service/netty/tcp/NettyTcpServer.java:109-132]().
*   **Payload Parsing**: The `NettyServerHandler` parses incoming `ByteBuf` based on fixed offsets:
    *   `DEVICE_NAME_LENGTH` (22 bytes) for identification [dc3-driver/dc3-driver-listening-virtual/src/main/java/io/github/pnoker/driver/service/netty/NettyServerHandler.java:62]().
    *   `HEX_KEY_OFFSET` (22 bytes) for point identification [dc3-driver/dc3-driver-listening-virtual/src/main/java/io/github/pnoker/driver/service/netty/NettyServerHandler.java:63]().

## Data Flow Diagram

The following diagram illustrates how a protocol-specific driver (e.g., Listening Virtual) bridges the gap between raw network bytes and the DC3 `PointValue` entity.

```mermaid
sequenceDiagram
    participant Device as "External Device"
    participant Netty as "NettyTcpServer"
    participant Handler as "NettyServerHandler"
    participant Metadata as "DeviceMetadata"
    participant Sender as "DriverSenderService"

    Device->>Netty: Send TCP Bytes
    Netty->>Handler: read(ChannelHandlerContext, ByteBuf)
    Handler->>Handler: extract deviceName (0-22 bytes)
    Handler->>Handler: parseDeviceId(deviceName)
    Handler->>Metadata: getCache(deviceId)
    Handler->>Metadata: getPointConfig(deviceId)
    Handler->>Handler: readConfiguredValue(byteBuf, start, end)
    Handler->>Sender: pointValueSender(List<PointValue>)
```

Sources: [dc3-driver/dc3-driver-listening-virtual/src/main/java/io/github/pnoker/driver/service/netty/NettyServerHandler.java:86-144](), [dc3-driver/dc3-driver-listening-virtual/src/main/java/io/github/pnoker/driver/service/netty/tcp/NettyTcpServer.java:73-75]()

## Driver Implementation Matrix

| Driver | Protocol | Library | I/O Pattern |
| :--- | :--- | :--- | :--- |
| `ModbusTcp` | Modbus TCP | Modbus4J | Client Poll |
| `Mqtt` | MQTT | Spring Integration | Server Push |
| `OpcUa` | OPC UA | Eclipse Milo | Client Poll |
| `PlcS7` | Siemens S7 | iot-communication | Client Poll |
| `Fins` | Omron FINS | Native Sockets | Client Poll |
| `Oracle` | JDBC | Oracle Driver | Client Poll |

Sources: [dc3-driver/dc3-driver-modbus-tcp/src/main/java/io/github/pnoker/driver/service/impl/ModbusTcpDriverCustomServiceImpl.java:86](), [dc3-driver/dc3-driver-opc-ua/src/main/java/io/github/pnoker/driver/service/impl/OpcUaDriverCustomServiceImpl.java:43](), [dc3-driver/dc3-driver-plcs7/src/main/java/io/github/pnoker/driver/service/impl/PlcS7DriverCustomServiceImpl.java:21](), [dc3-driver/dc3-driver-fins/src/main/java/io/github/pnoker/driver/service/impl/FinsDriverCustomServiceImpl.java:53-72]()

## Metadata Event Handling

All drivers must respond to `MetadataEventDTO` to ensure connection pools are kept in sync with the platform configuration.

```java
@Override
public void event(MetadataEventDTO metadataEvent) {
    if (MetadataTypeEnum.DEVICE.equals(metadataEvent.getMetadataType())) {
        if (MetadataOperateTypeEnum.DELETE.equals(metadataEvent.getOperateType())
                || MetadataOperateTypeEnum.UPDATE.equals(metadataEvent.getOperateType())) {
            // Invalidate cached connection
            connectMap.remove(metadataEvent.getId());
        }
    }
}
```

Sources: [dc3-driver/dc3-driver-plcs7/src/main/java/io/github/pnoker/driver/service/impl/PlcS7DriverCustomServiceImpl.java:91-112](), [dc3-driver/dc3-driver-opc-da/src/main/java/io/github/pnoker/driver/service/impl/OpcDaDriverCustomServiceImpl.java:113-139]()

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.env.example](.env.example)
- [Dockerfile](Dockerfile)
- [dc3/deploy/helm/dc3/README.md](dc3/deploy/helm/dc3/README.md)
- [dc3/deploy/helm/dc3/templates/app-deployment.yaml](dc3/deploy/helm/dc3/templates/app-deployment.yaml)
- [dc3/deploy/helm/dc3/values.yaml](dc3/deploy/helm/dc3/values.yaml)
- [dc3/deploy/k8s/README.md](dc3/deploy/k8s/README.md)
- [dc3/deploy/k8s/drivers/generate.sh](dc3/deploy/k8s/drivers/generate.sh)
- [dc3/deploy/k8s/drivers/list.txt](dc3/deploy/k8s/drivers/list.txt)
- [dc3/deploy/k8s/kustomization.yaml](dc3/deploy/k8s/kustomization.yaml)
- [dc3/deploy/k8s/web/deployment.yaml](dc3/deploy/k8s/web/deployment.yaml)
- [dc3/docker-compose-db.yml](dc3/docker-compose-db.yml)
- [dc3/docker-compose-dev.yml](dc3/docker-compose-dev.yml)
- [dc3/docker-compose.yml](dc3/docker-compose.yml)
- [dc3/env/dev.env](dc3/env/dev.env)
- [dc3/env/dev.env.sh](dc3/env/dev.env.sh)

</details>



This document provides comprehensive instructions for deploying the IoT-DC3 platform using Docker, Docker Compose, and Kubernetes. It covers the deployment architecture, container configuration, infrastructure requirements, and multi-environment strategies.

## Deployment Architecture

The IoT-DC3 platform uses a microservices architecture implemented through containerized services. The platform consists of core center services, infrastructure dependencies, and protocol-specific drivers, all communicating via gRPC and message brokers.

### Core Components and Ports

```mermaid
flowchart TB
    subgraph "Infrastructure Services"
        postgres["dc3-postgres
        Port: 35432:5432"]
        rabbitmq["dc3-rabbitmq
        Ports: 35672, 31883:1883, 15672"]
    end

    subgraph "Core Services"
        gateway["dc3-gateway
        Port: 8000"]
        auth["dc3-center-auth
        Ports: 8300/9300"]
        manager["dc3-center-manager
        Ports: 8400/9400"]
        data["dc3-center-data
        Ports: 8500/9500"]
        agentic["dc3-center-agentic
        Port: 8600"]
        web["dc3-web
        Ports: 8080:80 / 8443:443"]
    end

    subgraph "Protocol Drivers"
        modbus["dc3-driver-modbus-tcp"]
        mqtt["dc3-driver-mqtt"]
        opcua["dc3-driver-opc-ua"]
        plcs7["dc3-driver-plcs7"]
        listening["dc3-driver-listening-virtual
        Ports: 6270/6271"]
    end

    Infrastructure_Services --> Core_Services
    Core_Services --> Protocol_Drivers
    web --> gateway
```

Sources: [dc3/docker-compose.yml:79-280](), [dc3/docker-compose-db.yml:25-89](), [.env.example:76-87]()

### Container Dependencies

```mermaid
flowchart TB
    subgraph "Client Space"
        browser["Browser (dc3-web)"]
    end

    subgraph "Application Space"
        gateway["dc3-gateway"]
        auth["dc3-center-auth"]
        manager["dc3-center-manager"]
        data["dc3-center-data"]
        agentic["dc3-center-agentic"]
    end

    subgraph "Persistence & Messaging"
        db["dc3-postgres"]
        mq["dc3-rabbitmq"]
    end

    browser -- "REST" --> gateway
    gateway -- "gRPC" --> auth
    gateway -- "gRPC" --> manager
    gateway -- "gRPC" --> data
    gateway -- "REST" --> agentic

    auth -- "SQL" --> db
    manager -- "SQL" --> db
    data -- "SQL" --> db
    
    manager -- "Events" --> mq
    data -- "PointValues" --> mq
    agentic -- "Context" --> mq
```

Sources: [dc3/docker-compose.yml:117-125](), [dc3/docker-compose.yml:168-170](), [dc3/deploy/helm/dc3/values.yaml:51-85]()

## Infrastructure Requirements

The IoT-DC3 platform requires several pluggable infrastructure services. While the default stack uses PostgreSQL and RabbitMQ, the platform supports various alternatives through abstraction layers.

| Service | Default Container | Logical Port | Options |
| :--- | :--- | :--- | :--- |
| **Relational DB** | `dc3-postgres` | 5432 | PostgreSQL, MySQL, MariaDB |
| **Message Broker** | `dc3-rabbitmq` | 5672 | RabbitMQ, Kafka, Pulsar, RocketMQ |
| **Time-Series DB** | `dc3-timescale` | 5432 | TimescaleDB, InfluxDB, TDengine, IoTDB |

For details on how to switch between these providers, see [Configuration](#5.1).

Sources: [dc3/docker-compose.yml:24-44](), [.env.example:31-60]()

## Docker Containerization

The platform uses a unified **multi-stage Dockerfile** at the repository root. This allows for a single build context that produces all service images while maximizing layer caching for Maven dependencies.

- **Builder Stage**: Runs `mvn package` using a JDK 21 image [Dockerfile:56-72]().
- **Runtime Base**: Declares common environment defaults, timezones, and JRE 21 [Dockerfile:78-89]().
- **Service Targets**: Specific targets for `dc3-gateway`, `dc3-center-auth`, etc., which inherit from the base and copy their respective JAR files [Dockerfile:101-180]().

For detailed container specifications and dependency graphs, see [Docker Containers](#5.2).

Sources: [Dockerfile:21-41](), [dc3/docker-compose-dev.yml:81-84]()

## Kubernetes and Helm

For production orchestration, IoT-DC3 provides both **Kustomize** manifests and a **Helm** chart.

### Helm Deployment
The Helm chart organizes the platform into:
1. **Stateful Dependencies**: Single-replica `StatefulSets` for PostgreSQL and RabbitMQ [dc3/deploy/helm/dc3/values.yaml:86-114]().
2. **Stateless App Tier**: `Deployments` with horizontal scaling (HPA) support for center services [dc3/deploy/helm/dc3/templates/app-deployment.yaml:27-43]().
3. **Protocol Drivers**: Standardized `Deployments` for various IoT protocols [dc3/deploy/helm/dc3/values.yaml:206-230]().

### Kustomize
Located in `dc3/deploy/k8s`, this provides a flat manifest structure for simpler environments, including resource limits, Pod Disruption Budgets (PDB), and Ingress configurations [dc3/deploy/k8s/kustomization.yaml:18-94]().

For detailed Kubernetes setup and driver generation scripts, see [Kubernetes and Helm](#5.3).

Sources: [dc3/deploy/helm/dc3/values.yaml:1-230](), [dc3/deploy/k8s/kustomization.yaml:1-191]()

## Configuration Management

Deployment behavior is primarily controlled via environment variables. The system distinguishes between:
- **Build-time settings**: Handled via Maven profiles (`dev`, `test`, `pro`) [Dockerfile:60-71]().
- **Runtime settings**: Handled via `.env` files or Kubernetes `ConfigMaps`/`Secrets` [dc3/deploy/helm/dc3/values.yaml:50-85]().

Key configuration categories include:
- **Facade Mode**: Choosing between `local` and `grpc` for inter-service calls [.env.example:90]().
- **Security Keys**: Mandatory HMAC and JWT signing keys [.env.example:17-18]().
- **Driver Leases**: Controlling how drivers register and maintain health status [.env.example:129-131]().

For a full reference of available variables, see [Configuration](#5.1).

Sources: [dc3/env/dev.env.sh:61-81](), [.env.example:1-167]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dc3-center/dc3-center-agentic/src/main/resources/application-dev.yml](dc3-center/dc3-center-agentic/src/main/resources/application-dev.yml)
- [dc3-center/dc3-center-agentic/src/main/resources/application-pre.yml](dc3-center/dc3-center-agentic/src/main/resources/application-pre.yml)
- [dc3-center/dc3-center-agentic/src/main/resources/application-pro.yml](dc3-center/dc3-center-agentic/src/main/resources/application-pro.yml)
- [dc3-center/dc3-center-agentic/src/main/resources/application-test.yml](dc3-center/dc3-center-agentic/src/main/resources/application-test.yml)
- [dc3-center/dc3-center-auth/src/main/resources/application-dev.yml](dc3-center/dc3-center-auth/src/main/resources/application-dev.yml)
- [dc3-center/dc3-center-auth/src/main/resources/application-pre.yml](dc3-center/dc3-center-auth/src/main/resources/application-pre.yml)
- [dc3-center/dc3-center-auth/src/main/resources/application-pro.yml](dc3-center/dc3-center-auth/src/main/resources/application-pro.yml)
- [dc3-center/dc3-center-auth/src/main/resources/application-test.yml](dc3-center/dc3-center-auth/src/main/resources/application-test.yml)
- [dc3-center/dc3-center-data/src/main/resources/application-dev.yml](dc3-center/dc3-center-data/src/main/resources/application-dev.yml)
- [dc3-center/dc3-center-data/src/main/resources/application-pre.yml](dc3-center/dc3-center-data/src/main/resources/application-pre.yml)
- [dc3-center/dc3-center-data/src/main/resources/application-pro.yml](dc3-center/dc3-center-data/src/main/resources/application-pro.yml)
- [dc3-center/dc3-center-data/src/main/resources/application-test.yml](dc3-center/dc3-center-data/src/main/resources/application-test.yml)
- [dc3-center/dc3-center-manager/src/main/resources/application-dev.yml](dc3-center/dc3-center-manager/src/main/resources/application-dev.yml)
- [dc3-center/dc3-center-manager/src/main/resources/application-pre.yml](dc3-center/dc3-center-manager/src/main/resources/application-pre.yml)
- [dc3-center/dc3-center-manager/src/main/resources/application-pro.yml](dc3-center/dc3-center-manager/src/main/resources/application-pro.yml)
- [dc3-center/dc3-center-manager/src/main/resources/application-test.yml](dc3-center/dc3-center-manager/src/main/resources/application-test.yml)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/config/ActiveAuthProfileConfig.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/config/ActiveAuthProfileConfig.java)
- [dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/constant/common/EnvironmentConstant.java](dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/constant/common/EnvironmentConstant.java)
- [dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/constant/common/RequestConstant.java](dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/constant/common/RequestConstant.java)
- [dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/constant/service/AuthConstant.java](dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/constant/service/AuthConstant.java)
- [dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/constant/service/McpConstant.java](dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/constant/service/McpConstant.java)
- [dc3-common/dc3-common-exception/src/main/java/io/github/pnoker/common/exception/PasswordChangeRequiredException.java](dc3-common/dc3-common-exception/src/main/java/io/github/pnoker/common/exception/PasswordChangeRequiredException.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/config/ActiveManagerProfileConfig.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/config/ActiveManagerProfileConfig.java)
- [dc3-common/dc3-common-mqtt/src/main/java/io/github/pnoker/common/config/ActiveMqttProfileConfig.java](dc3-common/dc3-common-mqtt/src/main/java/io/github/pnoker/common/config/ActiveMqttProfileConfig.java)
- [dc3-common/dc3-common-mqtt/src/main/java/io/github/pnoker/common/config/MqttEnvironmentConfig.java](dc3-common/dc3-common-mqtt/src/main/java/io/github/pnoker/common/config/MqttEnvironmentConfig.java)
- [dc3-common/dc3-common-quartz/src/main/java/io/github/pnoker/common/config/ActiveQuartzProfileConfig.java](dc3-common/dc3-common-quartz/src/main/java/io/github/pnoker/common/config/ActiveQuartzProfileConfig.java)
- [dc3-common/dc3-common-quartz/src/main/java/io/github/pnoker/common/config/QuartzConfig.java](dc3-common/dc3-common-quartz/src/main/java/io/github/pnoker/common/config/QuartzConfig.java)
- [dc3-common/dc3-common-quartz/src/main/java/io/github/pnoker/common/quartz/QuartzService.java](dc3-common/dc3-common-quartz/src/main/java/io/github/pnoker/common/quartz/QuartzService.java)
- [dc3-common/dc3-common-thread/src/main/java/io/github/pnoker/common/config/ActiveThreadProfileConfig.java](dc3-common/dc3-common-thread/src/main/java/io/github/pnoker/common/config/ActiveThreadProfileConfig.java)
- [dc3-common/dc3-common-thread/src/main/java/io/github/pnoker/common/config/ThreadEnvironmentConfig.java](dc3-common/dc3-common-thread/src/main/java/io/github/pnoker/common/config/ThreadEnvironmentConfig.java)
- [dc3-common/dc3-common-thread/src/main/java/io/github/pnoker/common/config/ThreadPoolConfig.java](dc3-common/dc3-common-thread/src/main/java/io/github/pnoker/common/config/ThreadPoolConfig.java)
- [dc3-common/dc3-common-thread/src/main/java/io/github/pnoker/common/thread/entity/property/ThreadProperties.java](dc3-common/dc3-common-thread/src/main/java/io/github/pnoker/common/thread/entity/property/ThreadProperties.java)
- [dc3-driver/dc3-driver-listening-virtual/src/main/resources/application-dev.yml](dc3-driver/dc3-driver-listening-virtual/src/main/resources/application-dev.yml)
- [dc3-driver/dc3-driver-modbus-tcp/src/main/resources/application-dev.yml](dc3-driver/dc3-driver-modbus-tcp/src/main/resources/application-dev.yml)
- [dc3-driver/dc3-driver-mqtt/src/main/resources/application-dev.yml](dc3-driver/dc3-driver-mqtt/src/main/resources/application-dev.yml)
- [dc3-driver/dc3-driver-opc-da/src/main/resources/application-dev.yml](dc3-driver/dc3-driver-opc-da/src/main/resources/application-dev.yml)
- [dc3-driver/dc3-driver-opc-ua/src/main/resources/application-dev.yml](dc3-driver/dc3-driver-opc-ua/src/main/resources/application-dev.yml)
- [dc3-driver/dc3-driver-plcs7/src/main/resources/application-dev.yml](dc3-driver/dc3-driver-plcs7/src/main/resources/application-dev.yml)
- [dc3-driver/dc3-driver-virtual/src/main/resources/application-dev.yml](dc3-driver/dc3-driver-virtual/src/main/resources/application-dev.yml)
- [dc3-driver/dc3-driver-virtual/src/main/resources/application-pre.yml](dc3-driver/dc3-driver-virtual/src/main/resources/application-pre.yml)
- [dc3-driver/dc3-driver-virtual/src/main/resources/application-pro.yml](dc3-driver/dc3-driver-virtual/src/main/resources/application-pro.yml)
- [dc3-driver/dc3-driver-virtual/src/main/resources/application-test.yml](dc3-driver/dc3-driver-virtual/src/main/resources/application-test.yml)
- [dc3-gateway/src/main/resources/application-dev.yml](dc3-gateway/src/main/resources/application-dev.yml)
- [dc3-gateway/src/main/resources/application-pre.yml](dc3-gateway/src/main/resources/application-pre.yml)
- [dc3-gateway/src/main/resources/application-pro.yml](dc3-gateway/src/main/resources/application-pro.yml)
- [dc3-gateway/src/main/resources/application-test.yml](dc3-gateway/src/main/resources/application-test.yml)

</details>



This page details the configuration options and patterns used throughout the IoT-DC3 platform. It covers service-specific configurations, environment-based configuration, infrastructure settings, and driver-specific configurations. For deployment-related information, see [Docker Containers](#5.2).

## Configuration Overview

The IoT-DC3 platform implements a layered configuration approach using Spring Boot's configuration capabilities. Configuration is primarily managed through YAML files with a hierarchical structure that allows for environment-specific overrides and externalized configuration through environment variables.

### Configuration File Structure

```mermaid
flowchart TD
    subgraph "Configuration Hierarchy"
        base["Base Configuration<br>application.yml"]
        envDev["Development Environment<br>application-dev.yml"]
        envTest["Testing Environment<br>application-test.yml"]
        envPre["Pre-Production Environment<br>application-pre.yml"]
        envPro["Production Environment<br>application-pro.yml"]
        envVars["Environment Variables<br>Docker/.env"]
        
        base --> envDev
        base --> envTest
        base --> envPre
        base --> envPro
        
        envDev --> envVars
        envTest --> envVars
        envPre --> envVars
        envPro --> envVars
        
        note["Higher levels override settings<br>from lower levels"]
    end
```

Sources:
- [dc3-gateway/src/main/resources/application-dev.yml:1-26]()
- [dc3-gateway/src/main/resources/application-test.yml:1-22]()
- [dc3-gateway/src/main/resources/application-pre.yml:1-20]()
- [dc3-gateway/src/main/resources/application-pro.yml:1-28]()

## Environment-Based Configuration

The platform uses Spring profiles to switch between different environments. The active profile is determined by the `NODE_ENV` environment variable, with a default value of `dev`.

The `EnvironmentConstant` class defines these profile identifiers used across the system:
- `DEV`: Development environment [dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/constant/common/EnvironmentConstant.java:27-27]()
- `TEST`: Testing environment [dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/constant/common/EnvironmentConstant.java:32-32]()
- `PRE`: Pre-production environment [dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/constant/common/EnvironmentConstant.java:37-37]()
- `PRO`: Production environment [dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/constant/common/EnvironmentConstant.java:42-42]()

| Environment | Profile | Description | DB Port (Default) | RabbitMQ Port |
|-------------|---------|-------------|-------------------|---------------|
| Development | dev     | Local development | 35432             | 35672         |
| Testing     | test    | Testing environment | 5432              | 5672          |
| Pre-Release | pre     | Staging environment | 5432              | 5672          |
| Production  | pro     | Production environment | 5432              | 5672          |

Sources:
- [dc3-center/dc3-center-data/src/main/resources/application-dev.yml:26-36]()
- [dc3-center/dc3-center-data/src/main/resources/application-test.yml:24-34]()
- [dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/constant/common/EnvironmentConstant.java:23-43]()

## Core Services Configuration

Each core service in the IoT-DC3 platform has its own configuration files with service-specific settings.

### Database Schemas and Multi-Datasource

The platform utilizes a multi-datasource configuration via `dynamic-datasource` to separate metadata from historical data.

```mermaid
graph TD
    subgraph "Service Database Connections"
        AuthService["dc3-center-auth"] -- "Schema: dc3_auth" --> AuthDB[("PostgreSQL Master")]
        ManagerService["dc3-center-manager"] -- "Schema: dc3_manager" --> ManagerDB[("PostgreSQL Master")]
        DataService["dc3-center-data"] -- "Schema: dc3_data" --> DataDB[("PostgreSQL Master")]
        DataService -- "Schema: dc3_history" --> HistoryDB[("PostgreSQL History")]
    end
```

Key configuration properties for `dc3-center-data`:
- **Master Datasource**: Used for configuration and status [dc3-center/dc3-center-data/src/main/resources/application-dev.yml:25-28]()
- **History Datasource**: Used for point value history [dc3-center/dc3-center-data/src/main/resources/application-dev.yml:29-32]()

Sources:
- [dc3-center/dc3-center-auth/src/main/resources/application-dev.yml:23-31]()
- [dc3-center/dc3-center-manager/src/main/resources/application-dev.yml:23-28]()
- [dc3-center/dc3-center-data/src/main/resources/application-dev.yml:22-32]()

### gRPC Client Configuration

Services communicate via gRPC. Channels are configured statically in `dev` and `test` profiles using the `grpc.client.channels` property.

Example for `dc3-center-data` connecting to `dc3-center-auth` and `dc3-center-manager`:
- **Auth Channel**: `static://${CENTER_AUTH_HOST:dc3-center-auth}:9300` [dc3-center/dc3-center-data/src/main/resources/application-dev.yml:42-43]()
- **Manager Channel**: `static://${CENTER_MANAGER_HOST:dc3-center-manager}:9400` [dc3-center/dc3-center-data/src/main/resources/application-dev.yml:47-48]()

Sources:
- [dc3-center/dc3-center-data/src/main/resources/application-dev.yml:39-51]()
- [dc3-center/dc3-center-manager/src/main/resources/application-dev.yml:35-47]()

### Thread Pool Configuration

The platform provides a centralized `ThreadPoolConfig` that manages `ThreadPoolExecutor` instances for various tasks. It uses `ThreadProperties` to define core and max pool sizes.

- **Class**: `ThreadPoolConfig` [dc3-common/dc3-common-thread/src/main/java/io/github/pnoker/common/config/ThreadPoolConfig.java:38-38]()
- **Properties**: `ThreadProperties` [dc3-common/dc3-common-thread/src/main/java/io/github/pnoker/common/thread/entity/property/ThreadProperties.java:31-31]()

Sources:
- [dc3-common/dc3-common-thread/src/main/java/io/github/pnoker/common/config/ThreadPoolConfig.java:38-66]()
- [dc3-common/dc3-common-thread/src/main/java/io/github/pnoker/common/thread/entity/property/ThreadProperties.java:31-48]()

## Infrastructure Configuration

### Messaging (RabbitMQ)

RabbitMQ is the primary message broker. Connection details are externalized via environment variables such as `RABBITMQ_HOST` and `RABBITMQ_PORT`.

```yaml
spring:
  rabbitmq:
    virtual-host: ${RABBITMQ_VIRTUAL_HOST:dc3}
    host: ${RABBITMQ_HOST:dc3-rabbitmq}
    port: ${RABBITMQ_PORT:35672}
```

Sources:
- [dc3-center/dc3-center-data/src/main/resources/application-dev.yml:33-38]()
- [dc3-center/dc3-center-manager/src/main/resources/application-dev.yml:29-34]()

### MQTT Configuration

MQTT settings are used by both the `dc3-center-data` service and individual drivers (e.g., `dc3-driver-mqtt`).

- **URL**: `tcp://${MQTT_BROKER_HOST:dc3-rabbitmq}:${MQTT_BROKER_PORT:1883}` [dc3-center/dc3-center-data/src/main/resources/application-test.yml:54-54]()
- **Auth Type**: `USERNAME` [dc3-center/dc3-center-data/src/main/resources/application-test.yml:55-55]()

Sources:
- [dc3-center/dc3-center-data/src/main/resources/application-test.yml:51-62]()
- [dc3-common/dc3-common-mqtt/src/main/java/io/github/pnoker/common/config/MqttEnvironmentConfig.java:28-35]()

## Driver Configuration

Drivers utilize specific profiles to manage their connection to the core services and their own protocol-specific settings.

### Protocol Driver Examples

| Driver | Default Profile Settings (Dev) | Source |
|--------|-------------------------------|--------|
| MQTT   | Port 1883, Topic dc3/driver-mqtt/ | [dc3-driver/dc3-driver-mqtt/src/main/resources/application-dev.yml]() |
| Modbus | TCP Port 502 | [dc3-driver/dc3-driver-modbus-tcp/src/main/resources/application-dev.yml]() |
| PLC S7 | Default Slot/Rack settings | [dc3-driver/dc3-driver-plcs7/src/main/resources/application-dev.yml]() |

## Production Hardening

In the `pro` (Production) profile, certain features are disabled for security and performance:
- **SpringDoc/Swagger**: `springdoc.api-docs.enabled: false` and `springdoc.swagger-ui.enabled: false` [dc3-center/dc3-center-data/src/main/resources/application-pro.yml:65-69]()
- **Logging**: Level is typically restricted to `INFO` or `WARN` compared to `DEBUG` in dev [dc3-center/dc3-center-data/src/main/resources/application-dev.yml:53-55]().

Sources:
- [dc3-center/dc3-center-data/src/main/resources/application-pro.yml:63-69]()
- [dc3-gateway/src/main/resources/application-pro.yml:22-28]()

## Configuration Entity Mapping

The following diagram maps configuration environment variables to their respective Java configuration classes.

```mermaid
classDiagram
    class ThreadEnvironmentConfig {
        +String THREAD_CORE_POOL_SIZE
        +String THREAD_MAXIMUM_POOL_SIZE
        +String THREAD_KEEP_ALIVE_TIME
    }
    class MqttEnvironmentConfig {
        +String MQTT_URL
        +String MQTT_USERNAME
        +String MQTT_PASSWORD
    }
    class AuthConstant {
        +String AUTH_HEADER
        +String AUTH_TENANT
        +String AUTH_TOKEN
    }

    ThreadEnvironmentConfig ..> ThreadProperties : "populates"
    MqttEnvironmentConfig ..> ActiveMqttProfileConfig : "populates"
```

Sources:
- [dc3-common/dc3-common-thread/src/main/java/io/github/pnoker/common/config/ThreadEnvironmentConfig.java:26-36]()
- [dc3-common/dc3-common-mqtt/src/main/java/io/github/pnoker/common/config/MqttEnvironmentConfig.java:28-35]()
- [dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/constant/service/AuthConstant.java:26-31]()

---

# Page: Docker Containers

# Docker Containers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.env.example](.env.example)
- [.mvn/jvm.config](.mvn/jvm.config)
- [.mvn/maven.config](.mvn/maven.config)
- [.mvn/wrapper/maven-wrapper.properties](.mvn/wrapper/maven-wrapper.properties)
- [Dockerfile](Dockerfile)
- [dc3-web/public/favicon.svg](dc3-web/public/favicon.svg)
- [dc3-web/public/images/common/llm.svg](dc3-web/public/images/common/llm.svg)
- [dc3-web/public/images/logo/logo-white.svg](dc3-web/public/images/logo/logo-white.svg)
- [dc3-web/public/images/logo/logo.svg](dc3-web/public/images/logo/logo.svg)
- [dc3-web/src/config/i18n/locales/en.ts](dc3-web/src/config/i18n/locales/en.ts)
- [dc3-web/src/config/i18n/locales/zh.ts](dc3-web/src/config/i18n/locales/zh.ts)
- [dc3/dependencies/mysql/initdb/00-iot-dc3-extensions.sql](dc3/dependencies/mysql/initdb/00-iot-dc3-extensions.sql)
- [dc3/dependencies/mysql/initdb/01-iot-dc3-common.sql](dc3/dependencies/mysql/initdb/01-iot-dc3-common.sql)
- [dc3/dependencies/mysql/initdb/02-iot-dc3-auth.sql](dc3/dependencies/mysql/initdb/02-iot-dc3-auth.sql)
- [dc3/dependencies/mysql/initdb/03-iot-dc3-data.sql](dc3/dependencies/mysql/initdb/03-iot-dc3-data.sql)
- [dc3/dependencies/mysql/initdb/04-iot-dc3-manager.sql](dc3/dependencies/mysql/initdb/04-iot-dc3-manager.sql)
- [dc3/dependencies/mysql/initdb/05-iot-dc3-history.sql](dc3/dependencies/mysql/initdb/05-iot-dc3-history.sql)
- [dc3/dependencies/mysql/initdb/06-iot-dc3-agentic.sql](dc3/dependencies/mysql/initdb/06-iot-dc3-agentic.sql)
- [dc3/dependencies/mysql/pg2mysql_seed.py](dc3/dependencies/mysql/pg2mysql_seed.py)
- [dc3/docker-compose-db.yml](dc3/docker-compose-db.yml)
- [dc3/docker-compose-dev.yml](dc3/docker-compose-dev.yml)
- [dc3/docker-compose-optional.yml](dc3/docker-compose-optional.yml)
- [dc3/docker-compose.yml](dc3/docker-compose.yml)
- [dc3/env/dev.env](dc3/env/dev.env)
- [dc3/env/dev.env.sh](dc3/env/dev.env.sh)
- [mvnw](mvnw)
- [mvnw.cmd](mvnw.cmd)

</details>



## Purpose and Scope

This document details the Docker container architecture of the IoT-DC3 platform, including the unified multi-stage build process, container organization, service dependency graph, and orchestration variants. It covers how the platform leverages Docker to provide a consistent environment for core services, protocol drivers, and optional infrastructure.

## Overview

The IoT-DC3 platform utilizes a microservice architecture where every component is containerized. The system emphasizes portability through a **Unified Multi-target Dockerfile** [Dockerfile:21-26](), which allows for efficient builds using Docker BuildKit or Podman Buildah by reusing a shared builder stage across all service targets.

Sources: [Dockerfile:21-41](), [dc3/docker-compose.yml:79-84]()

## Container Architecture

### Service Dependency Graph

The platform follows a strict startup order to ensure that core dependencies (Auth, Manager, Data) are available before the Gateway and Frontend become operational.

```mermaid
flowchart TD
    subgraph "Infrastructure Layer"
        DB["dc3-postgres"]
        MQ["dc3-rabbitmq"]
    end

    subgraph "Core Center Layer"
        Auth["dc3-center-auth"]
        Manager["dc3-center-manager"]
        Data["dc3-center-data"]
        Agentic["dc3-center-agentic"]
    end

    subgraph "Access Layer"
        Gateway["dc3-gateway"]
        Web["dc3-web"]
    end

    subgraph "Driver Layer"
        Drivers["dc3-driver-*"]
    end

    Auth -.-> DB
    Manager -.-> Auth
    Data -.-> Auth
    Data -.-> Manager
    Agentic -.-> Auth
    
    Gateway --> Auth
    Gateway --> Manager
    Gateway --> Data
    Gateway --> Agentic
    
    Web --> Gateway
    
    Drivers --> Auth
    Drivers --> Manager
```
Sources: [dc3/docker-compose.yml:89-91](), [dc3/docker-compose.yml:117-125](), [dc3/docker-compose.yml:168-170](), [dc3/docker-compose.yml:182-187]()

### Container Image Hierarchy

IoT-DC3 uses a multi-stage build strategy to separate the build-time environment (JDK) from the runtime environment (JRE), minimizing the attack surface and image size.

```mermaid
flowchart TB
    JDK["dc3-jdk:21<br/>(Build Environment)"]
    JRE["dc3-jre:21<br/>(Runtime Base)"]

    subgraph "Stage 1: Builder"
        Maven["mvn package<br/>(Platform Agnostic)"]
    end

    subgraph "Stage 2: Runtime Targets"
        GatewayTarget["dc3-gateway"]
        AuthTarget["dc3-center-auth"]
        ManagerTarget["dc3-center-manager"]
        DataTarget["dc3-center-data"]
        AgenticTarget["dc3-center-agentic"]
    end

    JDK --> Maven
    Maven -- "COPY --from=builder" --> GatewayTarget
    Maven -- "COPY --from=builder" --> AuthTarget
    JRE --> GatewayTarget
    JRE --> AuthTarget
```
Sources: [Dockerfile:43-78](), [Dockerfile:101-108](), [Dockerfile:125-131]()

## Build Implementation

### Multi-Stage Dockerfile
The primary [Dockerfile]() uses `BUILDPLATFORM` to ensure Maven runs on the host's native architecture, avoiding QEMU emulation during multi-arch builds [Dockerfile:50-55]().

1.  **Builder Stage**: Executes `mvn -s .mvn/settings-container.xml clean package` for the entire reactor [Dockerfile:70-72](). It uses a cache mount for `~/.m2/repository` to speed up subsequent builds [Dockerfile:70]().
2.  **Runtime Base**: Declares common environment defaults like `NODE_ENV=test`, `SERVER_PACKAGES=io.github.pnoker`, and timezone settings [Dockerfile:78-88]().
3.  **Service Targets**: Inherit from `runtime-base`, define service-specific ports (e.g., `DC3_GATEWAY_PORT=8000`), and copy the resulting `.jar` from the builder stage [Dockerfile:101-113]().

Sources: [Dockerfile:43-131](), [.dockerignore:29-32]()

## Container Types

### Core Center Services
Core services are the heart of the platform, managing metadata, authentication, and data persistence.

| Container Name | Internal Port | gRPC Port | Data Volume |
| :--- | :--- | :--- | :--- |
| `dc3-center-auth` | 8300 | 9300 | `/dc3-center/dc3-center-auth/dc3/logs` |
| `dc3-center-manager` | 8400 | 9400 | `/dc3-center/dc3-center-manager/dc3/logs` |
| `dc3-center-data` | 8500 | 9500 | `/dc3-center/dc3-center-data/dc3/logs` |
| `dc3-center-agentic` | 8600 | - | `/dc3-center/dc3-center-agentic/dc3/logs` |

Sources: [dc3/docker-compose.yml:144-198](), [Dockerfile:116-168]()

### Infrastructure and Optional Services
The platform supports pluggable infrastructure defined in `dc3/docker-compose-optional.yml`.

*   **MQTT Broker**: `dc3-emqx` handles device connectivity [dc3/docker-compose-optional.yml:30-54]().
*   **Observability**: Includes `dc3-prometheus`, `dc3-grafana` (with pre-provisioned dashboards), and the ELK stack (`elasticsearch`, `logstash`, `kibana`, `apm`) [dc3/docker-compose-optional.yml:57-212]().
*   **TSDBs**: Supports `tdengine`, `influxdb`, and `iotdb` as alternative time-series stores [dc3/docker-compose-optional.yml:216-250]().

Sources: [dc3/docker-compose-optional.yml:1-250](), [.env.example:52-60]()

## Container Configuration

### Runtime Environment Variables
Services are configured via a unified `x-app-runtime-env` block in Docker Compose, which pulls values from the `.env` file.

| Variable | Default | Description |
| :--- | :--- | :--- |
| `DC3_MQ_TYPE` | `rabbitmq` | Internal async-plane broker selection [dc3/docker-compose.yml:27]() |
| `DC3_DB_TYPE` | `postgres` | Relational dialect selection [dc3/docker-compose.yml:29]() |
| `DC3_TSDB_TYPE` | `timescale` | Time-series store selection [dc3/docker-compose.yml:31]() |
| `APM_AGENT_ENABLE`| `false` | Toggles Elastic APM agent [dc3/docker-compose.yml:45]() |
| `DC3_SECURITY_KEY`| (Static) | Base key for security operations [dc3/docker-compose.yml:46]() |

Sources: [dc3/docker-compose.yml:24-77](), [.env.example:6-18]()

### Networking and Persistence
All containers communicate over the `dc3net` bridge network [dc3/docker-compose.yml:109-113](). Hostnames are aliased to service names to facilitate internal discovery (e.g., `dc3-center-auth`).

Logging is standardized using the `json-file` driver with a default `max-size` of 10M and `max-file` count of 20 [dc3/docker-compose.yml:18-22]().

Sources: [dc3/docker-compose.yml:18-22](), [dc3/docker-compose.yml:139-142]()

## Development Workflow

### Build Variants
*   **Production/Standard**: Uses pre-built images from the registry defined by `DC3_IMAGE_REGISTRY` (default: `pnoker`) [dc3/docker-compose.yml:84]().
*   **Development**: Uses `dc3/docker-compose-dev.yml` which includes `build` instructions for every service, allowing local source changes to be containerized immediately [dc3/docker-compose-dev.yml:81-84]().

### Database Initialization
Relational databases are initialized via scripts in `dc3/dependencies/[db]/initdb/`. For MySQL users, a translation script `pg2mysql_seed.py` is provided to derive MySQL 8 seeds from the PostgreSQL source of truth [dc3/dependencies/mysql/pg2mysql_seed.py:20-36]().

Sources: [dc3/docker-compose-dev.yml:80-84](), [dc3/dependencies/mysql/pg2mysql_seed.py:1-36]()

---

# Page: Kubernetes and Helm

# Kubernetes and Helm

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dc3/deploy/helm/dc3/README.md](dc3/deploy/helm/dc3/README.md)
- [dc3/deploy/helm/dc3/templates/app-deployment.yaml](dc3/deploy/helm/dc3/templates/app-deployment.yaml)
- [dc3/deploy/helm/dc3/values.yaml](dc3/deploy/helm/dc3/values.yaml)
- [dc3/deploy/k8s/README.md](dc3/deploy/k8s/README.md)
- [dc3/deploy/k8s/drivers/driver-ble.yaml](dc3/deploy/k8s/drivers/driver-ble.yaml)
- [dc3/deploy/k8s/drivers/driver-can.yaml](dc3/deploy/k8s/drivers/driver-can.yaml)
- [dc3/deploy/k8s/drivers/driver-dlt645.yaml](dc3/deploy/k8s/drivers/driver-dlt645.yaml)
- [dc3/deploy/k8s/drivers/driver-dnp3.yaml](dc3/deploy/k8s/drivers/driver-dnp3.yaml)
- [dc3/deploy/k8s/drivers/driver-iec61850.yaml](dc3/deploy/k8s/drivers/driver-iec61850.yaml)
- [dc3/deploy/k8s/drivers/driver-kafka.yaml](dc3/deploy/k8s/drivers/driver-kafka.yaml)
- [dc3/deploy/k8s/drivers/driver-knx.yaml](dc3/deploy/k8s/drivers/driver-knx.yaml)
- [dc3/deploy/k8s/drivers/driver-lorawan.yaml](dc3/deploy/k8s/drivers/driver-lorawan.yaml)
- [dc3/deploy/k8s/drivers/driver-mbus.yaml](dc3/deploy/k8s/drivers/driver-mbus.yaml)
- [dc3/deploy/k8s/drivers/driver-redis.yaml](dc3/deploy/k8s/drivers/driver-redis.yaml)
- [dc3/deploy/k8s/drivers/generate.sh](dc3/deploy/k8s/drivers/generate.sh)
- [dc3/deploy/k8s/drivers/list.txt](dc3/deploy/k8s/drivers/list.txt)
- [dc3/deploy/k8s/kustomization.yaml](dc3/deploy/k8s/kustomization.yaml)
- [dc3/deploy/k8s/web/deployment.yaml](dc3/deploy/k8s/web/deployment.yaml)

</details>



This page explains the Kubernetes deployment architecture for the IoT-DC3 platform. It covers the two primary deployment methods: **Helm charts** for templated, scalable installations and **Kustomize manifests** for environment-specific overlays. The deployment includes configurations for Horizontal Pod Autoscalers (HPA), StatefulSets for persistent dependencies, and automated generation scripts for protocol drivers.

## 1. Deployment Overview

IoT-DC3 utilizes Kubernetes primitives to manage the lifecycle of its microservices, including the `dc3-gateway`, core center services (`auth`, `manager`, `data`, `agentic`), and a large fleet of protocol drivers [dc3/deploy/helm/dc3/README.md:27-36]().

### Deployment Architectures
*   **Helm:** Located in `dc3/deploy/helm/dc3`, providing a high-level abstraction using `values.yaml` for global configuration [dc3/deploy/helm/dc3/values.yaml:18-24]().
*   **Kustomize:** Located in `dc3/deploy/k8s`, utilizing a `kustomization.yaml` to aggregate individual service manifests [dc3/deploy/k8s/kustomization.yaml:18-33]().

### Entity Mapping: Natural Language to Code
The following diagram bridges high-level deployment concepts to specific Kubernetes resources defined in the codebase.

| System Role | K8s Resource Kind | Code Reference |
| :--- | :--- | :--- |
| **Persistence Layer** | `StatefulSet` | `postgres/statefulset.yaml`, `rabbitmq/statefulset.yaml` |
| **Stateless Services** | `Deployment` | `auth/deployment.yaml`, `gateway/deployment.yaml`, etc. |
| **Protocol Drivers** | `Deployment` | `drivers/driver-*.yaml` |
| **External Access** | `Ingress` | `ingress.yaml` |
| **Configuration** | `ConfigMap` / `Secret` | `configmap.yaml`, `secret.env` |

**Sources:** [dc3/deploy/k8s/kustomization.yaml:35-94](), [dc3/deploy/helm/dc3/README.md:27-36]()

---

## 2. Helm Chart Implementation

The Helm chart centralizes configuration through `values.yaml`, allowing users to toggle drivers and scale services globally.

### Service Templating
Stateless applications (Gateway, Auth, Manager, Data, Agentic, Web) are rendered via `templates/app-deployment.yaml`. This template dynamically calculates log paths and volume mounts based on the service name [dc3/deploy/helm/dc3/templates/app-deployment.yaml:18-25]().

```mermaid
graph TD
    subgraph "Helm Rendering Engine"
        VAL["values.yaml"] -- "Iterates over .Values.services" --> TEMPLATE["app-deployment.yaml"]
    end

    TEMPLATE -- "Generates" --> D_GATEWAY["dc3-gateway Deployment"]
    TEMPLATE -- "Generates" --> D_AUTH["dc3-center-auth Deployment"]
    TEMPLATE -- "Generates" --> D_MANAGER["dc3-center-manager Deployment"]
    TEMPLATE -- "Generates" --> D_DATA["dc3-center-data Deployment"]
    TEMPLATE -- "Generates" --> D_AGENTIC["dc3-center-agentic Deployment"]
    TEMPLATE -- "Generates" --> D_WEB["dc3-web Deployment"]

    subgraph "Shared Resources"
        CM["ConfigMap: dc3-config"]
        SEC["Secret: dc3-secrets"]
    end

    D_GATEWAY -.-> CM
    D_AUTH -.-> SEC
```
**Sources:** [dc3/deploy/helm/dc3/templates/app-deployment.yaml:18-60](), [dc3/deploy/helm/dc3/values.yaml:118-190]()

### Scaling Semantics
*   **Gateway & Web:** Can scale freely using `replicas` and are backed by HPA for CPU-based scaling [dc3/deploy/helm/dc3/values.yaml:134-143](), [dc3/deploy/helm/dc3/README.md:49]().
*   **Drivers:** Generally safe to scale because each pod uses an `emptyDir` for its SQLite outbox buffer [dc3/deploy/helm/dc3/README.md:62-65]().
*   **Exceptions:** `dc3-driver-listening-virtual` must remain at `replicas: 1` because inbound device sockets are connection-pinned to a specific pod [dc3/deploy/helm/dc3/values.yaml:206-210]().

---

## 3. Kustomize and Driver Generation

The Kustomize root in `dc3/deploy/k8s` manages a large number of protocol drivers. To maintain consistency, the project uses a generation script.

### Driver Deployment Generation
The script `dc3/deploy/k8s/drivers/generate.sh` automates the creation of driver manifests from a common template [dc3/deploy/k8s/drivers/generate.sh:20-23]().

1.  **Input:** Reads driver names from `list.txt` [dc3/deploy/k8s/drivers/generate.sh:26-37]().
2.  **Transformation:** Uses `sed` to replace `__DRIVER__` placeholders in `template.yaml` [dc3/deploy/k8s/drivers/generate.sh:28]().
3.  **Special Cases:** For `listening-virtual`, it injects TCP/UDP container ports (6270/6271) using `awk` [dc3/deploy/k8s/drivers/generate.sh:29-35]().

### Manifest Structure
Every generated driver (e.g., `driver-kafka.yaml`, `driver-dnp3.yaml`) follows a standard resource profile:
*   **Requests:** 50m CPU, 64Mi Memory [dc3/deploy/k8s/drivers/driver-kafka.yaml:47-49]().
*   **Limits:** 0.5 CPU, 512Mi Memory [dc3/deploy/k8s/drivers/driver-kafka.yaml:50-52]().
*   **Volumes:** Two `emptyDir` volumes for `logs` and `data` (SQLite outbox) [dc3/deploy/k8s/drivers/driver-kafka.yaml:53-62]().

**Sources:** [dc3/deploy/k8s/drivers/generate.sh:1-37](), [dc3/deploy/k8s/drivers/driver-kafka.yaml:18-62](), [dc3/deploy/k8s/drivers/driver-dnp3.yaml:18-62]()

---

## 4. Stateful Dependencies

IoT-DC3 requires PostgreSQL and RabbitMQ. These are deployed as `StatefulSet` resources to ensure stable network identifiers and persistent storage.

| Component | Kind | Storage | Image |
| :--- | :--- | :--- | :--- |
| `dc3-postgres` | `StatefulSet` | 20Gi PVC | `dc3-postgres` |
| `dc3-rabbitmq` | `StatefulSet` | 8Gi PVC | `dc3-rabbitmq` |

**Sources:** [dc3/deploy/helm/dc3/values.yaml:89-114](), [dc3/deploy/helm/dc3/README.md:29-30]()

### Resource Constraints
Stateful components are configured with higher resource limits compared to stateless services. For example, PostgreSQL is allocated up to 2 CPU cores and 2048Mi memory [dc3/deploy/helm/dc3/values.yaml:98-100]().

---

## 5. Network Entry and Ingress

Traffic enters the cluster through two main paths:

1.  **HTTP/Web Entry:** The `Ingress` resource routes external traffic to `dc3-web` (Vue frontend) and `dc3-gateway` (API) [dc3/deploy/k8s/kustomization.yaml:92]().
2.  **Device Protocol Entry:** The `dc3-driver-listening-virtual` service uses a `NodePort` (TCP 30670, UDP 30671) to allow direct device communication [dc3/deploy/helm/dc3/values.yaml:207-210]().

```mermaid
graph LR
    USER["User / Browser"] -- "HTTP (Ingress)" --> WEB["dc3-web"]
    WEB -- "Proxy /api" --> GATEWAY["dc3-gateway"]
    
    DEVICE["IoT Device"] -- "TCP/UDP (NodePort)" --> LV_SVC["service-listening-virtual"]
    LV_SVC --> LV_POD["dc3-driver-listening-virtual Pod"]
```
**Sources:** [dc3/deploy/helm/dc3/README.md:33-35](), [dc3/deploy/k8s/web/deployment.yaml:47-51](), [dc3/deploy/helm/dc3/templates/app-deployment.yaml:61-67]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dc3-api/dc3-api-auth/README.md](dc3-api/dc3-api-auth/README.md)
- [dc3-api/dc3-api-auth/pom.xml](dc3-api/dc3-api-auth/pom.xml)
- [dc3-api/dc3-api-data/README.md](dc3-api/dc3-api-data/README.md)
- [dc3-api/dc3-api-data/pom.xml](dc3-api/dc3-api-data/pom.xml)
- [dc3-api/dc3-api-driver/README.md](dc3-api/dc3-api-driver/README.md)
- [dc3-api/dc3-api-manager/README.md](dc3-api/dc3-api-manager/README.md)
- [dc3-api/dc3-api-manager/pom.xml](dc3-api/dc3-api-manager/pom.xml)
- [dc3-api/pom.xml](dc3-api/pom.xml)
- [dc3-center/dc3-center-auth/README.md](dc3-center/dc3-center-auth/README.md)
- [dc3-center/dc3-center-data/README.md](dc3-center/dc3-center-data/README.md)
- [dc3-center/dc3-center-manager/README.md](dc3-center/dc3-center-manager/README.md)
- [dc3-center/dc3-center-single/README.md](dc3-center/dc3-center-single/README.md)
- [dc3-common/dc3-common-api/README.md](dc3-common/dc3-common-api/README.md)
- [dc3-common/dc3-common-auth/README.md](dc3-common/dc3-common-auth/README.md)
- [dc3-common/dc3-common-gateway/README.md](dc3-common/dc3-common-gateway/README.md)

</details>



## Introduction

This document provides high-level reference documentation for the APIs exposed by the IoT-DC3 platform. These interfaces allow developers to interact programmatically with the platform for device management, data collection, configuration, and AI-driven analysis.

The platform exposes three primary categories of interfaces:
*   **REST APIs**: High-level endpoints for frontend applications and third-party integrations, typically routed through the `dc3-gateway`.
*   **gRPC APIs**: High-performance inter-service communication contracts defined in `dc3-api` [dc3-api/pom.xml:37-39]().
*   **Device Integration (SDK)**: Specialized interfaces for protocol drivers to register with the platform and report data.

For platform architecture, see [Architecture](#2). For deployment, see [Deployment](#5).

## Common API Conventions

### Request/Response Format
All REST APIs follow a standardized response format using the `R<T>` wrapper class [dc3-center/dc3-center-auth/README.md:31-41]().

```json
{
  "ok": true,
  "code": 200,
  "message": "Success",
  "data": { /* response payload */ }
}
```

### Authentication
Most APIs require a JWT token obtained from the Auth Service. Requests must include the token in the header: `Authorization: Bearer {token}` [dc3-common/dc3-common-gateway/README.md:27-36]().

## API Architecture Overview

The following diagram bridges the logical API structure to the core service entities:

```mermaid
graph TD
    Client["Client Application"] -- "HTTP/REST" --> Gateway["dc3-gateway"]
    Gateway -- "AuthenticGatewayFilter" --> Auth["dc3-center-auth"]
    
    subgraph "Core Services"
        Auth -- "TokenApi/UserApi (gRPC)" --> Manager["dc3-center-manager"]
        Manager -- "DriverApi/DeviceApi (gRPC)" --> Data["dc3-center-data"]
        Data -- "PointValueApi (gRPC)" --> Agentic["dc3-center-agentic"]
    end

    subgraph "Driver Layer"
        Driver["Protocol Driver"] -- "DriverApi.DriverRegister (gRPC)" --> Manager
        Driver -- "dc3.e.value (MQ)" --> Data
    end
```
Sources: [dc3-api/dc3-api-driver/README.md:21-30](), [dc3-center/dc3-center-data/README.md:23-31](), [dc3-common/dc3-common-gateway/README.md:15-24]()

## REST APIs
The REST APIs are the primary entry point for external clients. They are grouped by functional center:
*   **Auth**: Token issuance, tenant management, and dictionary lookups [dc3-center/dc3-center-auth/README.md:31-41]().
*   **Manager**: CRUD operations for drivers, devices, profiles, and points [dc3-center/dc3-center-manager/README.md:32-53]().
*   **Data**: Historical data queries, real-time telemetry, and command dispatch [dc3-center/dc3-center-data/README.md:33-35]().
*   **Agentic**: LLM-powered chat and tool execution.

For details, see [REST APIs](#6.1).

## gRPC APIs
Inter-service communication is handled via gRPC to ensure low latency and strong typing.
*   **dc3-api-auth**: Provides `TokenApi` and `PermissionApi` for identity validation [dc3-api/dc3-api-auth/README.md:8-17]().
*   **dc3-api-manager**: Provides metadata lookups for devices and points [dc3-api/dc3-api-manager/README.md:8-15]().
*   **dc3-api-data**: Handles point value queries and command dispatching [dc3-api/dc3-api-data/README.md:8-16]().
*   **dc3-api-driver**: Used by drivers for registration and lease renewal [dc3-api/dc3-api-driver/README.md:8-17]().

For details, see [gRPC APIs](#6.2).

## Device Integration
New hardware is integrated into IoT-DC3 via the Driver SDK. This involves:
1.  **Registration**: Using `DriverApi.DriverRegister` to sync metadata with the Manager Center [dc3-api/dc3-api-driver/README.md:21-25]().
2.  **Data Ingestion**: Reporting point values via RabbitMQ to the `dc3.e.value` exchange [dc3-center/dc3-center-data/README.md:39-46]().
3.  **Command Handling**: Implementing the `DriverCustomService` SPI to process read/write requests from the platform.

The following diagram illustrates the code-level interaction during driver registration:

```mermaid
sequenceDiagram
    participant SDK as "dc3-common-driver"
    participant Manager as "dc3-center-manager"
    participant DB as "PostgreSQL (Manager DB)"

    SDK->>SDK: "DriverInitRunner.run()"
    SDK->>Manager: "DriverApi.DriverRegister(GrpcDriverRegisterDTO)"
    Manager->>DB: "Save Driver/Attributes"
    Manager-->>SDK: "GrpcRDriverRegisterDTO (Metadata + Config)"
    SDK->>SDK: "Initialize Protocol Schedule"
```
Sources: [dc3-api/dc3-api-driver/README.md:21-30](), [dc3-center/dc3-center-manager/README.md:23-30]()

For details, see [Device Integration](#6.3).

---

# Page: REST APIs

# REST APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/controller/ApiController.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/controller/ApiController.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/controller/MenuController.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/controller/MenuController.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/controller/ResourceController.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/controller/ResourceController.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/controller/RoleController.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/controller/RoleController.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/controller/RoleResourceBindController.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/controller/RoleResourceBindController.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/controller/TenantController.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/controller/TenantController.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/controller/UserController.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/controller/UserController.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/security/AdminChecker.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/security/AdminChecker.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/DashboardService.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/DashboardService.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/SystemHealthService.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/SystemHealthService.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/impl/DashboardServiceImpl.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/impl/DashboardServiceImpl.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/impl/SystemHealthServiceImpl.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/impl/SystemHealthServiceImpl.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/controller/DashboardController.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/controller/DashboardController.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/dashboard/AlertActivityCellVO.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/dashboard/AlertActivityCellVO.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/dashboard/AlertBulkConfirmVO.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/dashboard/AlertBulkConfirmVO.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/dashboard/AlertItemVO.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/dashboard/AlertItemVO.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/dashboard/AlertStatsVO.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/dashboard/AlertStatsVO.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/dashboard/AlertTypeBucketVO.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/dashboard/AlertTypeBucketVO.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/dashboard/LatestPointValueVO.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/dashboard/LatestPointValueVO.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/dashboard/SystemHealthVO.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/dashboard/SystemHealthVO.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/dashboard/TimeseriesPointVO.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/dashboard/TimeseriesPointVO.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/dashboard/TopEntityVO.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/dashboard/TopEntityVO.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/mapper/AlertMapper.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/mapper/AlertMapper.java)
- [dc3-common/dc3-common-data/src/main/resources/mapping/AlertMapper.xml](dc3-common/dc3-common-data/src/main/resources/mapping/AlertMapper.xml)
- [dc3-common/dc3-common-facade/dc3-common-facade-grpc/src/main/java/io/github/pnoker/common/facade/grpc/config/RequestIdGrpcClientInterceptor.java](dc3-common/dc3-common-facade/dc3-common-facade-grpc/src/main/java/io/github/pnoker/common/facade/grpc/config/RequestIdGrpcClientInterceptor.java)
- [dc3-common/dc3-common-facade/dc3-common-facade-grpc/src/main/java/io/github/pnoker/common/facade/grpc/config/RequestIdGrpcServerInterceptor.java](dc3-common/dc3-common-facade/dc3-common-facade-grpc/src/main/java/io/github/pnoker/common/facade/grpc/config/RequestIdGrpcServerInterceptor.java)
- [dc3-common/dc3-common-log/src/main/resources/logback.xml](dc3-common/dc3-common-log/src/main/resources/logback.xml)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/controller/DeviceController.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/controller/DeviceController.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/controller/DriverAttributeConfigController.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/controller/DriverAttributeConfigController.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/controller/DriverAttributeController.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/controller/DriverAttributeController.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/controller/DriverController.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/controller/DriverController.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/controller/GroupBindController.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/controller/GroupBindController.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/controller/GroupController.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/controller/GroupController.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/controller/LabelBindController.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/controller/LabelBindController.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/controller/LabelController.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/controller/LabelController.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/controller/PointAttributeConfigController.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/controller/PointAttributeConfigController.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/controller/PointAttributeController.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/controller/PointAttributeController.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/controller/PointController.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/controller/PointController.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/controller/ProfileController.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/controller/ProfileController.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/entity/builder/PointBuilder.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/entity/builder/PointBuilder.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/entity/vo/TopicVO.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/entity/vo/TopicVO.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/service/PointService.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/service/PointService.java)
- [dc3-common/dc3-common-web/src/main/java/io/github/pnoker/common/base/BaseController.java](dc3-common/dc3-common-web/src/main/java/io/github/pnoker/common/base/BaseController.java)
- [dc3-common/dc3-common-web/src/main/java/io/github/pnoker/common/filter/RequestIdWebFilter.java](dc3-common/dc3-common-web/src/main/java/io/github/pnoker/common/filter/RequestIdWebFilter.java)
- [dc3-common/dc3-common-web/src/main/resources/application-web.yml](dc3-common/dc3-common-web/src/main/resources/application-web.yml)
- [dc3-common/dc3-common-web/src/test/java/io/github/pnoker/common/filter/RequestIdMdcThreadingTest.java](dc3-common/dc3-common-web/src/test/java/io/github/pnoker/common/filter/RequestIdMdcThreadingTest.java)
- [dc3-driver/dc3-driver-http/src/main/java/io/github/pnoker/driver/service/impl/HttpDriverCustomServiceImpl.java](dc3-driver/dc3-driver-http/src/main/java/io/github/pnoker/driver/service/impl/HttpDriverCustomServiceImpl.java)

</details>



## Purpose and Scope

This document provides comprehensive documentation for the RESTful APIs exposed by the IoT-DC3 platform. These APIs enable client applications to interact with the platform for device management, data collection, dashboard visualization, and authentication. For information about gRPC interfaces used for inter-service communication, see [gRPC APIs](#6.2).

## API Design Principles

The REST APIs in IoT-DC3 follow consistent design principles across all services:

- **RESTful resource-oriented design**: Standard HTTP methods (GET, POST) mapping to CRUD and specialized actions.
- **JSON Payload**: Request and response bodies are formatted as JSON.
- **Unified Response**: All endpoints return a standard `R<T>` wrapper [dc3-common/dc3-common-web/src/main/java/io/github/pnoker/common/base/BaseController.java:136-136]().
- **Reactive Stack**: Controllers are built using Spring WebFlux, returning `Mono` or `Flux` [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/controller/DashboardController.java:42-42]().
- **Multi-tenant Isolation**: Tenant context is extracted from headers and enforced at the service or DB layer [dc3-common/dc3-common-web/src/main/java/io/github/pnoker/common/base/BaseController.java:72-74]().

```mermaid
flowchart TB
    subgraph "Client Applications"
        Client["Web UI / Mobile App"]
    end

    subgraph "Gateway Layer"
        Gateway["dc3-gateway<br/>Port: 8000"]
    end

    subgraph "Service Layer"
        Auth["dc3-center-auth<br/>RBAC & Identity"]
        Manager["dc3-center-manager<br/>Metadata & Config"]
        Data["dc3-center-data<br/>TSDB & Dashboard"]
    end

    Client -- "REST + JWT" --> Gateway
    Gateway -- "Forward" --> Auth
    Gateway -- "Forward" --> Manager
    Gateway -- "Forward" --> Data
```

Sources: [dc3-common/dc3-common-web/src/main/java/io/github/pnoker/common/base/BaseController.java](), [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/controller/DashboardController.java]()

## Dashboard and Monitoring APIs

The `DashboardController` provides high-level aggregation endpoints for the platform's home page, sourcing data from both relational (PostgreSQL/MySQL) and time-series (TimescaleDB/TDengine) stores [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/impl/DashboardServiceImpl.java:69-75]().

### Dashboard Endpoints (`/api/v3/data/dashboard`)

| Endpoint | Method | Description | Source Code |
|----------|--------|-------------|-------------|
| `/stats/today` | GET | Returns today's, yesterday's, and cumulative counts for devices, points, and alerts. | [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/controller/DashboardController.java:93-105]() |
| `/stats/timeseries` | GET | Time-bucketed counts (hour/day) for trend charts. | [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/controller/DashboardController.java:124-134]() |
| `/top` | GET | Rank entities (device/point/driver) by message volume. | [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/controller/DashboardController.java:154-165]() |
| `/alert/stats` | GET | Total and unconfirmed alert breakdown. | [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/controller/DashboardController.java:214-220]() |
| `/alert/page` | POST | Paged alert history with source/type filters. | [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/controller/DashboardController.java:257-268]() |
| `/health/snapshot` | GET | Real-time probe of centers, infra (DB/MQ), and fleet status. | [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/controller/DashboardController.java:374-378]() |

### Data Flow: Dashboard Statistics
The dashboard utilizes the `TsdbStore` SPI for point-value analytics and `AlertMapper` for alarm statistics.

```mermaid
sequenceDiagram
    participant UI as "Dashboard UI"
    participant DC as "DashboardController"
    participant DS as "DashboardServiceImpl"
    participant TSDB as "TsdbStore (Timescale/TDengine)"
    participant SQL as "AlertMapper (PostgreSQL/MySQL)"

    UI->>DC: GET /stats/timeseries?granularity=hour
    DC->>DS: timeseries(tenantId, hour, 24)
    DS->>TSDB: bucketedCount(tenantId, window, Duration.ofHours(1))
    TSDB-->>DS: BucketAggregate List
    DS-->>DC: List<TimeseriesPointVO>
    DC-->>UI: R.ok(data)

    UI->>DC: GET /alert/stats
    DC->>DS: alertStats(tenantId)
    DS->>SQL: countAll(tenantId)
    SQL-->>DS: AlertCountersRow
    DS-->>DC: AlertStatsVO
```

Sources: [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/impl/DashboardServiceImpl.java:154-156](), [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/mapper/AlertMapper.java:39-44](), [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/controller/DashboardController.java:73-75]()

## Authentication and RBAC APIs

The `dc3-center-auth` service exposes APIs for managing the security hierarchy, including Users, Roles, Resources, and Menus.

### User Management (`/api/v3/auth/user`)
Manages user accounts and their memberships within tenants.
- **Add User**: Creates a `PrincipalDO` and links it to a `UserBO` and `TenantMembershipBO` [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/controller/UserController.java:97-134]().
- **Delete User**: Revokes access by removing tenant membership [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/controller/UserController.java:146-152]().

### Resource & Role Binding (`/api/v3/auth/role_resource_bind`)
Controls which roles have access to which resources (API codes).
- **Add Binding**: Associates a `ResourceBO` with a `RoleBO` [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/controller/RoleResourceBindController.java:100-108]().
- **Enforcement**: Permissions are checked via the `@PreAuthorize("@perm.can('resource', 'action')")` expression [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/controller/ResourceController.java:81-81]().

### Menu Management (`/api/v3/auth/menu`)
Defines the UI sidebar structure visible to users based on their roles [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/controller/MenuController.java:66-71]().

Sources: [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/controller/UserController.java](), [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/controller/RoleResourceBindController.java](), [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/controller/MenuController.java]()

## Device and Metadata APIs

Located in `dc3-center-manager`, these APIs handle the lifecycle of the IoT fleet.

### Core Entities
- **Drivers**: Managed via `DriverController`.
- **Devices**: Managed via `DeviceController`.
- **Profiles**: Managed via `ProfileController`.
- **Points**: Managed via `PointController`.

### Implementation Details
Most controllers extend `BaseController` and use the `async()` wrapper to run blocking DB operations on the `boundedElastic` scheduler [dc3-common/dc3-common-web/src/main/java/io/github/pnoker/common/base/BaseController.java:136-163](). This prevents the Netty event loop from stalling during JDBC calls.

Sources: [dc3-common/dc3-common-web/src/main/java/io/github/pnoker/common/base/BaseController.java](), [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/controller/DeviceController.java]()

## System Health and Probes

The platform includes a specialized `SystemHealthService` that probes dependencies with a hard timeout (default 2000ms) to ensure the dashboard remains responsive even if a component is down [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/impl/SystemHealthServiceImpl.java:79-79]().

### Probe Logic
- **Database**: Validates connection via `dataSource.getConnection().isValid(1)` [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/impl/SystemHealthServiceImpl.java:165-169]().
- **MQ**: Checks RabbitMQ connection factory [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/impl/SystemHealthServiceImpl.java:170-172]().
- **Centers**: Probes `auth` and `manager` via their gRPC facades [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/impl/SystemHealthServiceImpl.java:145-154]().

```mermaid
classDiagram
    class SystemHealthService {
        <<interface>>
        +snapshot(tenantId) SystemHealthVO
    }
    class SystemHealthServiceImpl {
        -DataSource dataSource
        -ConnectionFactory rabbitConnectionFactory
        -TenantFacade tenantFacade
        -DriverFacade driverFacade
        +snapshot(tenantId) SystemHealthVO
        -probeCenter() Map
        -probeInfra() Map
    }
    SystemHealthServiceImpl ..|> SystemHealthService
```

Sources: [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/impl/SystemHealthServiceImpl.java:73-73](), [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/SystemHealthService.java:21-21]()

## Request Tracing

Every REST request is assigned a unique `requestId` via `RequestIdWebFilter` [dc3-common/dc3-common-web/src/main/java/io/github/pnoker/common/filter/RequestIdWebFilter.java](). This ID is:
1. Propagated through the Reactor Context.
2. Mapped to MDC for logging [dc3-common/dc3-common-web/src/main/java/io/github/pnoker/common/base/BaseController.java:152-152]().
3. Included in gRPC headers for downstream service calls via `RequestIdGrpcClientInterceptor` [dc3-common/dc3-common-facade/dc3-common-facade-grpc/src/main/java/io/github/pnoker/common/facade/grpc/config/RequestIdGrpcClientInterceptor.java]().

Sources: [dc3-common/dc3-common-web/src/main/java/io/github/pnoker/common/base/BaseController.java:150-153](), [dc3-common/dc3-common-log/src/main/resources/logback.xml:22-23]()

---

# Page: gRPC APIs

# gRPC APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dc3-api/dc3-api-auth/README.md](dc3-api/dc3-api-auth/README.md)
- [dc3-api/dc3-api-auth/pom.xml](dc3-api/dc3-api-auth/pom.xml)
- [dc3-api/dc3-api-data/README.md](dc3-api/dc3-api-data/README.md)
- [dc3-api/dc3-api-data/pom.xml](dc3-api/dc3-api-data/pom.xml)
- [dc3-api/dc3-api-driver/README.md](dc3-api/dc3-api-driver/README.md)
- [dc3-api/dc3-api-manager/README.md](dc3-api/dc3-api-manager/README.md)
- [dc3-api/dc3-api-manager/pom.xml](dc3-api/dc3-api-manager/pom.xml)
- [dc3-api/pom.xml](dc3-api/pom.xml)
- [dc3-center/dc3-center-auth/README.md](dc3-center/dc3-center-auth/README.md)
- [dc3-center/dc3-center-data/README.md](dc3-center/dc3-center-data/README.md)
- [dc3-center/dc3-center-manager/README.md](dc3-center/dc3-center-manager/README.md)
- [dc3-center/dc3-center-single/README.md](dc3-center/dc3-center-single/README.md)
- [dc3-common/dc3-common-api/README.md](dc3-common/dc3-common-api/README.md)
- [dc3-common/dc3-common-auth/README.md](dc3-common/dc3-common-auth/README.md)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/grpc/server/StatusHealthServer.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/grpc/server/StatusHealthServer.java)
- [dc3-common/dc3-common-facade/dc3-common-facade-api/pom.xml](dc3-common/dc3-common-facade/dc3-common-facade-api/pom.xml)
- [dc3-common/dc3-common-facade/dc3-common-facade-api/src/main/java/io/github/pnoker/common/facade/api/DeviceFacade.java](dc3-common/dc3-common-facade/dc3-common-facade-api/src/main/java/io/github/pnoker/common/facade/api/DeviceFacade.java)
- [dc3-common/dc3-common-facade/dc3-common-facade-api/src/main/java/io/github/pnoker/common/facade/api/DriverFacade.java](dc3-common/dc3-common-facade/dc3-common-facade-api/src/main/java/io/github/pnoker/common/facade/api/DriverFacade.java)
- [dc3-common/dc3-common-facade/dc3-common-facade-api/src/main/java/io/github/pnoker/common/facade/api/PermissionFacade.java](dc3-common/dc3-common-facade/dc3-common-facade-api/src/main/java/io/github/pnoker/common/facade/api/PermissionFacade.java)
- [dc3-common/dc3-common-facade/dc3-common-facade-api/src/main/java/io/github/pnoker/common/facade/api/PointFacade.java](dc3-common/dc3-common-facade/dc3-common-facade-api/src/main/java/io/github/pnoker/common/facade/api/PointFacade.java)
- [dc3-common/dc3-common-facade/dc3-common-facade-api/src/main/java/io/github/pnoker/common/facade/api/ProfileFacade.java](dc3-common/dc3-common-facade/dc3-common-facade-api/src/main/java/io/github/pnoker/common/facade/api/ProfileFacade.java)
- [dc3-common/dc3-common-facade/dc3-common-facade-api/src/main/java/io/github/pnoker/common/facade/api/StatusHealthFacade.java](dc3-common/dc3-common-facade/dc3-common-facade-api/src/main/java/io/github/pnoker/common/facade/api/StatusHealthFacade.java)
- [dc3-common/dc3-common-facade/dc3-common-facade-api/src/main/java/io/github/pnoker/common/facade/entity/bo/FacadeProfileBO.java](dc3-common/dc3-common-facade/dc3-common-facade-api/src/main/java/io/github/pnoker/common/facade/entity/bo/FacadeProfileBO.java)
- [dc3-common/dc3-common-facade/dc3-common-facade-api/src/main/java/io/github/pnoker/common/facade/entity/bo/FacadeSystemHealthBO.java](dc3-common/dc3-common-facade/dc3-common-facade-api/src/main/java/io/github/pnoker/common/facade/entity/bo/FacadeSystemHealthBO.java)
- [dc3-common/dc3-common-facade/dc3-common-facade-api/src/main/java/io/github/pnoker/common/facade/entity/query/FacadeProfileQuery.java](dc3-common/dc3-common-facade/dc3-common-facade-api/src/main/java/io/github/pnoker/common/facade/entity/query/FacadeProfileQuery.java)
- [dc3-common/dc3-common-facade/dc3-common-facade-grpc/pom.xml](dc3-common/dc3-common-facade/dc3-common-facade-grpc/pom.xml)
- [dc3-common/dc3-common-facade/dc3-common-facade-grpc/src/main/java/io/github/pnoker/common/facade/grpc/DeviceGrpcFacade.java](dc3-common/dc3-common-facade/dc3-common-facade-grpc/src/main/java/io/github/pnoker/common/facade/grpc/DeviceGrpcFacade.java)
- [dc3-common/dc3-common-facade/dc3-common-facade-grpc/src/main/java/io/github/pnoker/common/facade/grpc/DriverGrpcFacade.java](dc3-common/dc3-common-facade/dc3-common-facade-grpc/src/main/java/io/github/pnoker/common/facade/grpc/DriverGrpcFacade.java)
- [dc3-common/dc3-common-facade/dc3-common-facade-grpc/src/main/java/io/github/pnoker/common/facade/grpc/GrpcFacadeSupport.java](dc3-common/dc3-common-facade/dc3-common-facade-grpc/src/main/java/io/github/pnoker/common/facade/grpc/GrpcFacadeSupport.java)
- [dc3-common/dc3-common-facade/dc3-common-facade-grpc/src/main/java/io/github/pnoker/common/facade/grpc/PointGrpcFacade.java](dc3-common/dc3-common-facade/dc3-common-facade-grpc/src/main/java/io/github/pnoker/common/facade/grpc/PointGrpcFacade.java)
- [dc3-common/dc3-common-facade/dc3-common-facade-grpc/src/main/java/io/github/pnoker/common/facade/grpc/ProfileGrpcFacade.java](dc3-common/dc3-common-facade/dc3-common-facade-grpc/src/main/java/io/github/pnoker/common/facade/grpc/ProfileGrpcFacade.java)
- [dc3-common/dc3-common-facade/dc3-common-facade-grpc/src/main/java/io/github/pnoker/common/facade/grpc/StatusHealthGrpcFacade.java](dc3-common/dc3-common-facade/dc3-common-facade-grpc/src/main/java/io/github/pnoker/common/facade/grpc/StatusHealthGrpcFacade.java)
- [dc3-common/dc3-common-facade/dc3-common-facade-grpc/src/main/java/io/github/pnoker/common/facade/grpc/TenantGrpcFacade.java](dc3-common/dc3-common-facade/dc3-common-facade-grpc/src/main/java/io/github/pnoker/common/facade/grpc/TenantGrpcFacade.java)
- [dc3-common/dc3-common-facade/dc3-common-facade-grpc/src/main/java/io/github/pnoker/common/facade/grpc/UserGrpcFacade.java](dc3-common/dc3-common-facade/dc3-common-facade-grpc/src/main/java/io/github/pnoker/common/facade/grpc/UserGrpcFacade.java)
- [dc3-common/dc3-common-facade/dc3-common-facade-local-auth/pom.xml](dc3-common/dc3-common-facade/dc3-common-facade-local-auth/pom.xml)
- [dc3-common/dc3-common-facade/dc3-common-facade-local-data/pom.xml](dc3-common/dc3-common-facade/dc3-common-facade-local-data/pom.xml)
- [dc3-common/dc3-common-facade/dc3-common-facade-local-data/src/main/java/io/github/pnoker/common/facade/local/StatusHealthLocalFacade.java](dc3-common/dc3-common-facade/dc3-common-facade-local-data/src/main/java/io/github/pnoker/common/facade/local/StatusHealthLocalFacade.java)
- [dc3-common/dc3-common-facade/dc3-common-facade-local-manager/pom.xml](dc3-common/dc3-common-facade/dc3-common-facade-local-manager/pom.xml)
- [dc3-common/dc3-common-facade/dc3-common-facade-local-manager/src/main/java/io/github/pnoker/common/facade/local/DeviceLocalFacade.java](dc3-common/dc3-common-facade/dc3-common-facade-local-manager/src/main/java/io/github/pnoker/common/facade/local/DeviceLocalFacade.java)
- [dc3-common/dc3-common-facade/dc3-common-facade-local-manager/src/main/java/io/github/pnoker/common/facade/local/DriverLocalFacade.java](dc3-common/dc3-common-facade/dc3-common-facade-local-manager/src/main/java/io/github/pnoker/common/facade/local/DriverLocalFacade.java)
- [dc3-common/dc3-common-facade/dc3-common-facade-local-manager/src/main/java/io/github/pnoker/common/facade/local/PointLocalFacade.java](dc3-common/dc3-common-facade/dc3-common-facade-local-manager/src/main/java/io/github/pnoker/common/facade/local/PointLocalFacade.java)
- [dc3-common/dc3-common-facade/dc3-common-facade-local-manager/src/main/java/io/github/pnoker/common/facade/local/ProfileLocalFacade.java](dc3-common/dc3-common-facade/dc3-common-facade-local-manager/src/main/java/io/github/pnoker/common/facade/local/ProfileLocalFacade.java)
- [dc3-common/dc3-common-facade/dc3-common-facade-local/pom.xml](dc3-common/dc3-common-facade/dc3-common-facade-local/pom.xml)
- [dc3-common/dc3-common-facade/pom.xml](dc3-common/dc3-common-facade/pom.xml)
- [dc3-common/dc3-common-gateway/README.md](dc3-common/dc3-common-gateway/README.md)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/grpc/server/driver/DriverDeviceServer.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/grpc/server/driver/DriverDeviceServer.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/grpc/server/driver/DriverDriverServer.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/grpc/server/driver/DriverDriverServer.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/grpc/server/driver/DriverPointServer.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/grpc/server/driver/DriverPointServer.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/grpc/server/manager/ManagerDeviceServer.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/grpc/server/manager/ManagerDeviceServer.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/grpc/server/manager/ManagerDriverServer.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/grpc/server/manager/ManagerDriverServer.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/grpc/server/manager/ManagerPointServer.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/grpc/server/manager/ManagerPointServer.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/grpc/server/manager/ManagerProfileServer.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/grpc/server/manager/ManagerProfileServer.java)
- [dc3-common/dc3-common-web/src/main/java/io/github/pnoker/common/config/SpringDocConfig.java](dc3-common/dc3-common-web/src/main/java/io/github/pnoker/common/config/SpringDocConfig.java)

</details>



## Overview

The IoT-DC3 platform utilizes gRPC as the high-performance communication backbone for inter-service interactions. By leveraging Protocol Buffers (protobuf), the platform ensures type-safe, contract-first development across its microservices. The gRPC interfaces are centralized in the `dc3-api` module, which defines the communication schema for authentication, data collection, and device management.

## gRPC Architecture and Contracts

The gRPC implementation is structured into two main parts: the protobuf contracts (`dc3-api`) and the implementation layers within the `dc3-common` and center services.

### Protobuf Contract Modules
The `dc3-api` module is a collection of gRPC API definitions partitioned by functional domain:
*   **dc3-api-auth**: Defines identity and access control contracts, including tenant, user, and token validation [dc3-api/dc3-api-auth/pom.xml:28-30]().
*   **dc3-api-manager**: Defines management contracts for drivers, devices, profiles, and points [dc3-api/dc3-api-manager/pom.xml:28-30]().
*   **dc3-api-data**: Defines contracts for point values, commands, events, and system health [dc3-api/dc3-api-data/README.md:3-4]().
*   **dc3-api-driver**: Specifically handles the registration and lease management for protocol drivers [dc3-api/dc3-api-driver/README.md:3-4]().

### Natural Language to Code Entity Mapping

The following diagram bridges the conceptual "Registration and Query" flow to the specific gRPC code entities used in the platform.

**Diagram: Registration and Metadata Flow Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Reg["'Register a Driver'"]
        GetDev["'Fetch Device Config'"]
        QueryPoint["'Page through Points'"]
    end

    subgraph "Code Entity Space (dc3-api-driver)"
        DriverApi["DriverApiGrpc.DriverApiImplBase"]
        DeviceApi["DeviceApiGrpc.DeviceApiImplBase"]
        PointApi["PointApiGrpc.PointApiImplBase"]
        
        RegDTO["GrpcDriverRegisterDTO"]
        DevDTO["GrpcRDeviceDTO"]
        PointDTO["GrpcRPagePointDTO"]
    end

    Reg -.->|implemented by| DriverApi
    Reg -.->|uses| RegDTO
    GetDev -.->|implemented by| DeviceApi
    GetDev -.->|uses| DevDTO
    QueryPoint -.->|implemented by| PointApi
    QueryPoint -.->|uses| PointDTO
```
Sources: [dc3-api/dc3-api-driver/README.md:8-16](), [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/grpc/server/driver/DriverDeviceServer.java:71-71]()

## Facade Pattern: Local vs. Remote

IoT-DC3 employs a Facade pattern to abstract the underlying communication mechanism. This allows the system to switch between local method calls (in a monolithic/single-node deployment) and remote gRPC calls (in a distributed microservice deployment) based on the `dc3.facade.mode` configuration [dc3-common/dc3-common-facade/dc3-common-facade-grpc/pom.xml:35-38]().

### gRPC Facade Implementation
When `dc3.facade.mode=grpc`, the system uses `BlockingStubs` to forward requests to the target center service. The facade layer is responsible for:
1.  Converting Facade BOs/Queries to Protobuf DTOs using builders [dc3-common/dc3-common-facade/dc3-common-facade-grpc/src/main/java/io/github/pnoker/common/facade/grpc/DriverGrpcFacade.java:58-62]().
2.  Propagating OpenTelemetry tracing context [dc3-common/dc3-common-facade/dc3-common-facade-grpc/pom.xml:86-90]().
3.  Handling gRPC-specific errors and translating them into `ServiceException` [dc3-common/dc3-common-facade/dc3-common-facade-grpc/src/main/java/io/github/pnoker/common/facade/grpc/DriverGrpcFacade.java:132-139]().

**Diagram: Facade Invocation Data Flow**
```mermaid
sequenceDiagram
    participant Client as "Business Logic"
    participant Facade as "DriverGrpcFacade"
    participant Builder as "FacadeGrpcDriverBuilder"
    participant Stub as "DriverApiBlockingStub"
    participant Server as "ManagerDriverServer"

    Client->>Facade: getById(tenantId, driverId)
    Facade->>Builder: toGrpcQuery(query)
    Builder-->>Facade: GrpcDriverQuery
    Facade->>Stub: getByDriverId(GrpcDriverQuery)
    Stub->>Server: gRPC Request
    Server-->>Stub: GrpcRDriverDTO
    Stub-->>Facade: GrpcRDriverDTO
    Facade->>Builder: toFacadeBO(dto.getData())
    Builder-->>Facade: FacadeDriverBO
    Facade-->>Client: FacadeDriverBO
```
Sources: [dc3-common/dc3-common-facade/dc3-common-facade-grpc/src/main/java/io/github/pnoker/common/facade/grpc/DriverGrpcFacade.java:65-74](), [dc3-common/dc3-common-facade/dc3-common-facade-grpc/src/main/java/io/github/pnoker/common/facade/grpc/GrpcFacadeSupport.java:1-20]()

## gRPC Server Implementations

The `dc3-center-manager` and `dc3-center-data` services implement the server-side logic for the gRPC contracts.

### Manager Center Servers
The Manager Center provides two sets of gRPC servers:
1.  **Manager-facing**: Used by other core services (e.g., `ManagerPointServer`) to query metadata [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/grpc/server/manager/ManagerPointServer.java:57-57]().
2.  **Driver-facing**: Used by protocol drivers (e.g., `DriverDeviceServer`, `DriverPointServer`) to retrieve configuration specific to their assigned devices [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/grpc/server/driver/DriverDeviceServer.java:71-71]().

### Data Scoping and Multi-tenancy
All gRPC server implementations must enforce multi-tenancy by extracting the `tenantId` from the request and setting it in the `TenantContextHolder` before proceeding with business logic [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/grpc/server/manager/ManagerPointServer.java:65-65]().

### Example: Point Query Implementation
The `ManagerPointServer` implements standard CRUD operations like `listByPage` and `getById`. It uses `GrpcRFactory` to generate standard response envelopes [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/grpc/server/manager/ManagerPointServer.java:76-76]().

| Method | Request Type | Response Type | Description |
| :--- | :--- | :--- | :--- |
| `listByPage` | `GrpcPagePointQuery` | `GrpcRPagePointDTO` | Paginated query for points within a tenant [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/grpc/server/manager/ManagerPointServer.java:64-64]() |
| `listByIds` | `GrpcPointIdsQuery` | `GrpcRPointListDTO` | Batch retrieval of points by ID list [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/grpc/server/manager/ManagerPointServer.java:104-104]() |
| `getById` | `GrpcPointQuery` | `GrpcRPointDTO` | Single point retrieval by ID [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/grpc/server/manager/ManagerPointServer.java:132-132]() |

## Key gRPC Contracts

### Data Service APIs
The `dc3-api-data` module defines critical RPCs for the real-time data pipeline [dc3-api/dc3-api-data/README.md:8-16]():

*   **PointValueApi**:
    *   `GetLastValue`: Retrieves the most recent value for a point.
    *   `ReadCommand` / `WriteCommand`: Dispatches commands to devices.
*   **StatusHealthApi**:
    *   `DeviceStatusesByIds`: Bulk query of device online/offline status.
    *   `SystemHealth`: Platform-wide health check.

### Driver Service APIs
The `dc3-api-driver` module handles the lifecycle of protocol drivers [dc3-api/dc3-api-driver/README.md:8-16]():

*   **DriverApi**:
    *   `DriverRegister`: Used by `dc3-common-driver` to register metadata from `application.yml` [dc3-api/dc3-api-driver/README.md:23-25]().
    *   `RenewLease`: A streaming RPC used to maintain driver heartbeat and receive device assignment updates [dc3-api/dc3-api-driver/README.md:12-12]().

### Auth Service APIs
The `dc3-api-auth` module provides identity verification [dc3-api/dc3-api-auth/README.md:8-16]():

*   **TokenApi**: `CheckValid` for validating JWTs during ingress at the gateway.
*   **ResourceRegistryApi**: `Sync` for updating the RBAC resource tree based on code annotations.
*   **McpRuntimeApi**: Specialized for Model Context Protocol (MCP) tool authorization and auditing [dc3-api/dc3-api-auth/README.md:16-16]().

Sources: [dc3-api/pom.xml:1-142](), [dc3-api/dc3-api-auth/pom.xml:1-32](), [dc3-api/dc3-api-data/pom.xml:1-32](), [dc3-api/dc3-api-manager/pom.xml:1-32](), [dc3-api/dc3-api-auth/README.md:1-41](), [dc3-api/dc3-api-data/README.md:1-36](), [dc3-api/dc3-api-driver/README.md:1-58](), [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/grpc/server/manager/ManagerPointServer.java:1-160](), [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/grpc/server/driver/DriverDeviceServer.java:1-163](), [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/grpc/server/driver/DriverPointServer.java:1-175](), [dc3-common/dc3-common-facade/dc3-common-facade-grpc/pom.xml:1-97](), [dc3-common/dc3-common-facade/dc3-common-facade-grpc/src/main/java/io/github/pnoker/common/facade/grpc/DriverGrpcFacade.java:1-141]()

---

# Page: Device Integration

# Device Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dc3-api/dc3-api-data/src/main/protobuf/api/common/data/point_value.proto](dc3-api/dc3-api-data/src/main/protobuf/api/common/data/point_value.proto)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/PointValueService.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/PointValueService.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/model/PointValueDO.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/model/PointValueDO.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/PointValueVO.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/PointValueVO.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/grpc/server/CommandHistoryServer.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/grpc/server/CommandHistoryServer.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/grpc/server/EventHistoryServer.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/grpc/server/EventHistoryServer.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/grpc/server/PointValueServer.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/grpc/server/PointValueServer.java)
- [dc3-common/dc3-common-data/src/test/java/io/github/pnoker/common/data/grpc/server/PointValueServerTest.java](dc3-common/dc3-common-data/src/test/java/io/github/pnoker/common/data/grpc/server/PointValueServerTest.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/entity/bean/PointValue.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/entity/bean/PointValue.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/init/DriverInitRunner.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/init/DriverInitRunner.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/job/BufferRepublishScheduleJob.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/job/BufferRepublishScheduleJob.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/job/DriverReadScheduleJob.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/job/DriverReadScheduleJob.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/DriverCustomService.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/DriverCustomService.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/DriverLifecycle.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/DriverLifecycle.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/DriverMetadataListener.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/DriverMetadataListener.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/DriverProtocol.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/DriverProtocol.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/DriverReadService.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/DriverReadService.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/DriverRegisterService.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/DriverRegisterService.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/DriverScheduleService.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/DriverScheduleService.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/DriverSenderService.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/DriverSenderService.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/DriverWriteService.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/DriverWriteService.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverReadServiceImpl.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverReadServiceImpl.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverRegisterServiceImpl.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverRegisterServiceImpl.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverScheduleServiceImpl.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverScheduleServiceImpl.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverSenderServiceImpl.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverSenderServiceImpl.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverWriteServiceImpl.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverWriteServiceImpl.java)
- [dc3-common/dc3-common-facade/dc3-common-facade-api/src/main/java/io/github/pnoker/common/facade/api/PointValueFacade.java](dc3-common/dc3-common-facade/dc3-common-facade-api/src/main/java/io/github/pnoker/common/facade/api/PointValueFacade.java)
- [dc3-common/dc3-common-facade/dc3-common-facade-grpc/src/main/java/io/github/pnoker/common/facade/grpc/PointValueGrpcFacade.java](dc3-common/dc3-common-facade/dc3-common-facade-grpc/src/main/java/io/github/pnoker/common/facade/grpc/PointValueGrpcFacade.java)
- [dc3-common/dc3-common-facade/dc3-common-facade-local-data/src/main/java/io/github/pnoker/common/facade/local/PointValueLocalFacade.java](dc3-common/dc3-common-facade/dc3-common-facade-local-data/src/main/java/io/github/pnoker/common/facade/local/PointValueLocalFacade.java)
- [dc3-driver/dc3-driver-listening-virtual/src/main/resources/application.yml](dc3-driver/dc3-driver-listening-virtual/src/main/resources/application.yml)
- [dc3-driver/dc3-driver-lwm2m/src/main/resources/application.yml](dc3-driver/dc3-driver-lwm2m/src/main/resources/application.yml)
- [dc3-driver/dc3-driver-modbus-tcp/src/main/resources/application.yml](dc3-driver/dc3-driver-modbus-tcp/src/main/resources/application.yml)
- [dc3-driver/dc3-driver-mqtt/src/main/resources/application.yml](dc3-driver/dc3-driver-mqtt/src/main/resources/application.yml)
- [dc3-driver/dc3-driver-opc-da/src/main/resources/application.yml](dc3-driver/dc3-driver-opc-da/src/main/resources/application.yml)
- [dc3-driver/dc3-driver-opc-ua/src/main/resources/application.yml](dc3-driver/dc3-driver-opc-ua/src/main/resources/application.yml)
- [dc3-driver/dc3-driver-plcs7/src/main/resources/application.yml](dc3-driver/dc3-driver-plcs7/src/main/resources/application.yml)
- [dc3-driver/dc3-driver-virtual/src/main/resources/application.yml](dc3-driver/dc3-driver-virtual/src/main/resources/application.yml)

</details>



This page explains how to integrate physical or virtual devices with the IoT-DC3 platform. It covers the device integration architecture, driver SDK implementation, point value reporting, command handling, and the `DriverCustomService` SPI.

## Device Integration Architecture

The IoT-DC3 platform employs a flexible architecture for device integration that separates device metadata management from device communication. This approach enables support for diverse device protocols and communication patterns while maintaining a consistent internal representation.

```mermaid
flowchart TB
    subgraph "Device Layer"
        [PhysicalDevices] --> [VirtualDevices]
    end

    subgraph "Driver Layer"
        [DriverInitRunner] --> [DriverCustomService]
        [DriverSenderServiceImpl] --> [BufferService]
        [DriverReadServiceImpl]
        [DriverWriteServiceImpl]
    end

    subgraph "Manager Layer"
        [DriverRegisterServiceImpl] --> [DriverMetadata]
        [DeviceMetadata]
        [PointMetadata]
    end

    subgraph "Data Layer"
        [PointValueServer] --> [PointValueService]
    end

    [DriverCustomService] <--> [PhysicalDevices]
    [DriverReadServiceImpl] -- "calls" --> [DriverCustomService]
    [DriverWriteServiceImpl] -- "calls" --> [DriverCustomService]
    [DriverSenderServiceImpl] -- "MqTopic.VALUE" --> [PointValueServer]
    [DriverInitRunner] -- "initializes" --> [DriverRegisterServiceImpl]
```

Sources:
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/init/DriverInitRunner.java:52-131]()
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverSenderServiceImpl.java:58-84]()
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverReadServiceImpl.java:49-70]()

## Driver SDK and Lifecycle

The driver SDK (found in `dc3-common-driver`) provides the lifecycle management for all protocol drivers. The bootstrap sequence is managed by `DriverInitRunner` [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/init/DriverInitRunner.java:86-101]().

### Initialization Sequence
1.  **Buffer Initialization**: The `BufferService` (backed by SQLite) is initialized to ensure readings survive platform outages [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/init/DriverInitRunner.java:89]().
2.  **Registration**: The driver registers with the Manager Center via gRPC, using exponential backoff to handle transient manager unavailability [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/init/DriverInitRunner.java:109-129]().
3.  **Custom Initial**: The `DriverCustomService.initial()` hook is executed for protocol-specific setup [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/init/DriverInitRunner.java:96]().
4.  **Schedule Initialization**: The `DriverScheduleService` starts tasks for status monitoring and periodic reading [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/init/DriverInitRunner.java:100]().

### Driver Configuration (YAML)
Each driver defines its attributes and scheduling in `application.yml`. For example, the **Virtual Driver** defines a 30-second read interval and custom attributes for host/port [dc3-driver/dc3-driver-virtual/src/main/resources/application.yml:25-50]().

| Protocol | Type | Key Attributes |
| :--- | :--- | :--- |
| **MQTT** | `DRIVER_SERVER` | `commandTopic`, `sourceTopic`, `payloadTemplate` [dc3-driver/dc3-driver-mqtt/src/main/resources/application.yml:40-81]() |
| **Modbus TCP** | `DRIVER_CLIENT` | `slaveId`, `functionCode`, `offset` [dc3-driver/dc3-driver-modbus-tcp/src/main/resources/application.yml:51-86]() |
| **OPC UA** | `DRIVER_CLIENT` | `host`, `port`, `namespace`, `tag` [dc3-driver/dc3-driver-opc-ua/src/main/resources/application.yml:39-65]() |
| **PLC S7** | `DRIVER_CLIENT` | `plcType`, `dbNum`, `byteOffset` [dc3-driver/dc3-driver-plcs7/src/main/resources/application.yml:50-70]() |

## DriverCustomService SPI

The `DriverCustomService` is the primary Service Provider Interface (SPI) that developers must implement to integrate new protocols.

| Method | Description |
| :--- | :--- |
| `initial()` | Setup protocol clients or server listeners. |
| `read(...)` | Logic to poll a specific point from a device. Returns `ReadPointValue`. |
| `write(...)` | Logic to send a command to a device point. Returns `Boolean` success. |
| `schedule()` | Custom periodic logic (e.g., heartbeat maintenance). |

Sources:
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/DriverCustomService.java]()

## Data Reporting and Command Handling

### Telemetry Reporting (Point Values)
When a driver collects data, it uses `DriverSenderService.pointValueSender()` to dispatch the information. The framework handles numeric projection and scaling automatically via the `PointValue` constructor [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/entity/bean/PointValue.java:132-140]().

```mermaid
sequenceDiagram
    participant D as DriverCustomService
    participant R as DriverReadServiceImpl
    participant S as DriverSenderServiceImpl
    participant B as BufferService
    participant M as MessageSender

    R->>D: read(driverConfig, pointConfig, device, point)
    D-->>R: ReadPointValue
    R->>S: pointValueSender(PointValue)
    S->>B: add(PointValue)
    S->>M: send(MqTopic.VALUE, PointValue)
```

Sources:
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverReadServiceImpl.java:109-114]()
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverSenderServiceImpl.java:200-218]()

### Downstream Commands (Write Operations)
The `DriverWriteServiceImpl` manages the flow for writing values to devices. It includes a `ConnectionBackoff` mechanism to prevent hammering offline devices [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverWriteServiceImpl.java:88-92]().

**Success Echo**: A key feature is that the platform only echoes the value back to the data center if the device acknowledges the write [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverWriteServiceImpl.java:126-128]().

### Status and Alarms
Drivers are responsible for reporting the health of the devices they manage.
- **Device Status**: Reported via `deviceStatusSender` [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverSenderServiceImpl.java:114-118]().
- **Alarms**: Drivers can send driver-scoped or device-scoped alarms using `driverAlarmSender` and `deviceAlarmSender` [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverSenderServiceImpl.java:143-181]().

## Reliability Features

### Local Outbox (BufferService)
All outbound point values are first committed to a local SQLite database (`buffer.db`) [dc3-driver/dc3-driver-virtual/src/main/resources/application.yml:80](). The `BufferRepublishScheduleJob` continuously attempts to republish these values until the message broker confirms receipt [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverSenderServiceImpl.java:80-82]().

### Connection Backoff
To protect the network and device resources, the `ConnectionBackoff` utility tracks failures. If a device fails to respond, subsequent read/write attempts are blocked for a calculated delay [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverReadServiceImpl.java:76-80]().

Sources:
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/service/impl/DriverWriteServiceImpl.java:130-135]()
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/support/ConnectionBackoff.java]()

---

# Page: Infrastructure Abstractions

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

# Page: Message Broker Abstraction (MQ)

# Message Broker Abstraction (MQ)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dc3-common/dc3-common-api/pom.xml](dc3-common/dc3-common-api/pom.xml)
- [dc3-common/dc3-common-auth/pom.xml](dc3-common/dc3-common-auth/pom.xml)
- [dc3-common/dc3-common-constant/pom.xml](dc3-common/dc3-common-constant/pom.xml)
- [dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/constant/common/BaseConstant.java](dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/constant/common/BaseConstant.java)
- [dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/constant/common/DefaultConstant.java](dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/constant/common/DefaultConstant.java)
- [dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/constant/common/QueryWrapperConstant.java](dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/constant/common/QueryWrapperConstant.java)
- [dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/constant/common/SymbolConstant.java](dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/constant/common/SymbolConstant.java)
- [dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/constant/common/TimeConstant.java](dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/constant/common/TimeConstant.java)
- [dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/constant/driver/EventConstant.java](dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/constant/driver/EventConstant.java)
- [dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/constant/driver/MetadataConstant.java](dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/constant/driver/MetadataConstant.java)
- [dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/constant/driver/RabbitConstant.java](dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/constant/driver/RabbitConstant.java)
- [dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/constant/driver/StrategyConstant.java](dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/constant/driver/StrategyConstant.java)
- [dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/constant/service/DataConstant.java](dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/constant/service/DataConstant.java)
- [dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/constant/service/DriverConstant.java](dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/constant/service/DriverConstant.java)
- [dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/constant/service/ManagerConstant.java](dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/constant/service/ManagerConstant.java)
- [dc3-common/dc3-common-dal/pom.xml](dc3-common/dc3-common-dal/pom.xml)
- [dc3-common/dc3-common-data/pom.xml](dc3-common/dc3-common-data/pom.xml)
- [dc3-common/dc3-common-driver/pom.xml](dc3-common/dc3-common-driver/pom.xml)
- [dc3-common/dc3-common-gateway/pom.xml](dc3-common/dc3-common-gateway/pom.xml)
- [dc3-common/dc3-common-manager/pom.xml](dc3-common/dc3-common-manager/pom.xml)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/grpc/builder/GrpcDriverAttributeConfigBuilder.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/grpc/builder/GrpcDriverAttributeConfigBuilder.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/grpc/builder/GrpcPointAttributeConfigBuilder.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/grpc/builder/GrpcPointAttributeConfigBuilder.java)
- [dc3-common/dc3-common-model/pom.xml](dc3-common/dc3-common-model/pom.xml)
- [dc3-common/dc3-common-mqtt/pom.xml](dc3-common/dc3-common-mqtt/pom.xml)
- [dc3-common/dc3-common-mqtt/src/main/java/io/github/pnoker/common/mqtt/entity/MessageHeader.java](dc3-common/dc3-common-mqtt/src/main/java/io/github/pnoker/common/mqtt/entity/MessageHeader.java)
- [dc3-common/dc3-common-mqtt/src/main/java/io/github/pnoker/common/mqtt/entity/MqttMessage.java](dc3-common/dc3-common-mqtt/src/main/java/io/github/pnoker/common/mqtt/entity/MqttMessage.java)
- [dc3-common/dc3-common-mqtt/src/main/java/io/github/pnoker/common/mqtt/entity/property/MqttProperties.java](dc3-common/dc3-common-mqtt/src/main/java/io/github/pnoker/common/mqtt/entity/property/MqttProperties.java)
- [dc3-common/dc3-common-mqtt/src/main/java/io/github/pnoker/common/mqtt/handler/MqttReceiveHandler.java](dc3-common/dc3-common-mqtt/src/main/java/io/github/pnoker/common/mqtt/handler/MqttReceiveHandler.java)
- [dc3-common/dc3-common-mqtt/src/main/java/io/github/pnoker/common/mqtt/service/MqttReceiveService.java](dc3-common/dc3-common-mqtt/src/main/java/io/github/pnoker/common/mqtt/service/MqttReceiveService.java)
- [dc3-common/dc3-common-mqtt/src/main/java/io/github/pnoker/common/mqtt/service/MqttScheduleService.java](dc3-common/dc3-common-mqtt/src/main/java/io/github/pnoker/common/mqtt/service/MqttScheduleService.java)
- [dc3-common/dc3-common-mqtt/src/main/java/io/github/pnoker/common/mqtt/service/impl/MqttScheduleServiceImpl.java](dc3-common/dc3-common-mqtt/src/main/java/io/github/pnoker/common/mqtt/service/impl/MqttScheduleServiceImpl.java)
- [dc3-common/dc3-common-mqtt/src/main/java/io/github/pnoker/common/mqtt/service/job/MqttScheduleJob.java](dc3-common/dc3-common-mqtt/src/main/java/io/github/pnoker/common/mqtt/service/job/MqttScheduleJob.java)
- [dc3-common/dc3-common-mqtt/src/test/java/io/github/pnoker/common/config/MqttConfigTest.java](dc3-common/dc3-common-mqtt/src/test/java/io/github/pnoker/common/config/MqttConfigTest.java)
- [dc3-common/dc3-common-mqtt/src/test/java/io/github/pnoker/common/mqtt/service/job/MqttScheduleJobTest.java](dc3-common/dc3-common-mqtt/src/test/java/io/github/pnoker/common/mqtt/service/job/MqttScheduleJobTest.java)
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
- [docs/design/mq-abstraction.md](docs/design/mq-abstraction.md)

</details>



The IoT-DC3 platform utilizes a pluggable Message Broker Abstraction layer (`dc3-mq`) to decouple business logic from specific messaging middleware. This architecture allows the platform to support various brokers—such as RabbitMQ, Kafka, and Pulsar—while maintaining consistent semantics for device data ingestion, command routing, and inter-service events.

## 1. Overview and Architecture

The MQ layer provides a thin **port** (`dc3-mq-core`) that abstracts the core messaging requirements of the platform [docs/design/mq-abstraction.md:19-21](). It models two primary subscription modes that every mainstream broker can express: **LOAD_BALANCE** (queue-based) and **BROADCAST** (fan-out/topic-based) [docs/design/mq-abstraction.md:26-28]().

### Messaging Plane Components
The system distinguishes between two distinct messaging planes:
1.  **Internal Async Plane**: The backbone for `center ↔ driver` communication, using the MQ abstraction [docs/design/mq-abstraction.md:7-7]().
2.  **Device-Access Plane**: Protocol-specific ingestion (e.g., MQTT devices), which is handled by specialized modules like `dc3-common-mqtt` [docs/design/mq-abstraction.md:30-32]().

### Data Flow and Code Mapping
The following diagram maps natural language concepts to the specific code entities implementing the MQ abstraction.

**Diagram: MQ Abstraction Entity Mapping**
```mermaid
graph TD
    subgraph "Logical Concepts"
        Topic["MqTopic (Logical Topic)"]
        SubMode["Subscription Mode"]
        Adapter["Broker Adapter"]
    end

    subgraph "Code Entity Space (dc3-mq-core)"
        BrokerAdapter["BrokerAdapter (SPI Interface)"]
        MqTopic["MqTopic (Domain Model)"]
        LoadBalance["SubMode.LOAD_BALANCE"]
        Broadcast["SubMode.BROADCAST"]
    end

    subgraph "Implementation Space (Adapters)"
        RabbitAdapter["RabbitBrokerAdapter"]
        KafkaAdapter["KafkaBrokerAdapter"]
        PulsarAdapter["PulsarBrokerAdapter"]
    end

    Topic --> MqTopic
    SubMode --> LoadBalance
    SubMode --> Broadcast
    Adapter --> BrokerAdapter
    BrokerAdapter -- implements --> RabbitAdapter
    BrokerAdapter -- implements --> KafkaAdapter
    BrokerAdapter -- implements --> PulsarAdapter
```
**Sources:** [docs/design/mq-abstraction.md:19-28](), [dc3-mq/dc3-mq-core/README.md]().

## 2. The BrokerAdapter SPI

The `BrokerAdapter` is the central SPI (Service Provider Interface) that all message broker implementations must satisfy. It abstracts complex broker-specific operations into high-level semantics required by DC3, such as delayed delivery and publisher confirmations [docs/design/mq-abstraction.md:19-21]().

### Key Responsibilities
*   **Logical Topic Mapping**: Translating `MqTopic` entities into broker-specific structures (e.g., Exchanges/Queues in RabbitMQ, Topics/Partitions in Kafka) [docs/design/mq-abstraction.md:26-27]().
*   **Transactional Acknowledgement**: Handling batch consumption with manual or automatic ACKs [docs/design/mq-abstraction.md:20-21]().
*   **Capability Negotiation**: Declaring broker features (e.g., TTL, Dead Lettering) and providing fallbacks where features are missing [docs/design/mq-abstraction.md:27-28]().

### Supported Adapters
The platform provides several certified and experimental adapters:
| Adapter | Status | Implementation Details |
| :--- | :--- | :--- |
| **RabbitMQ** | Default / Certified | Uses `RabbitTemplate` and `dc3.e.<domain>` topic exchanges [docs/design/mq-abstraction.md:5-8](), [dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/constant/driver/RabbitConstant.java:43-48](). |
| **Kafka** | Certified | Optimized for high-throughput telemetry ingestion [docs/design/mq-abstraction.md:5-8](). |
| **Pulsar** | Certified | Supports multi-tenancy and unified queuing/streaming [docs/design/mq-abstraction.md:5-8](). |
| **MQTT 5** | Certified | Allows the internal plane to run over existing MQTT brokers like EMQX [docs/design/mq-abstraction.md:23-24](). |
| **RocketMQ** | Experimental | Opt-in TCK; not yet fully certified [docs/design/mq-abstraction.md:5-5](). |

**Sources:** [docs/design/mq-abstraction.md:5-8](), [dc3-mq/dc3-mq-rabbitmq/README.md](), [dc3-mq/dc3-mq-kafka/README.md]().

## 3. Logical Topics and Subscription Modes

DC3 uses a set of predefined logical topics to manage communication between microservices. These are typically prefixed by environment tags (e.g., `dc3.rabbit.tag`) to support multi-environment isolation on a single broker [dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/constant/driver/RabbitConstant.java:27-32]().

### Subscription Modes
1.  **LOAD_BALANCE**: Messages are distributed across multiple consumers. Used for point value processing where multiple `dc3-center-data` instances share the load [docs/design/mq-abstraction.md:20-21]().
2.  **BROADCAST**: Every consumer receives a copy of the message. Used for metadata synchronization where every driver instance must update its local cache [docs/design/mq-abstraction.md:19-21]().

### Primary Logical Topics (RabbitMQ Example)
| Topic Constant | Type | Purpose |
| :--- | :--- | :--- |
| `TOPIC_EXCHANGE_VALUE` | Load Balance | Point values from drivers to data center [dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/constant/driver/RabbitConstant.java:198-202](). |
| `TOPIC_EXCHANGE_METADATA` | Broadcast | Metadata updates (Device/Point changes) to drivers [dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/constant/driver/RabbitConstant.java:178-180](). |
| `TOPIC_EXCHANGE_POINT_COMMAND` | Targeted | Read/Write commands sent to specific driver nodes [dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/constant/driver/RabbitConstant.java:187-191](). |

**Sources:** [dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/constant/driver/RabbitConstant.java:178-202](), [docs/design/mq-abstraction.md:19-28]().

## 4. Inbound Message Handling (MQTT Example)

The platform includes specialized handlers for high-speed ingestion. For example, the `MqttReceiveHandler` manages incoming MQTT device data and can switch between single-message processing and batch processing based on the current message speed [dc3-common/dc3-common-mqtt/src/main/java/io/github/pnoker/common/mqtt/handler/MqttReceiveHandler.java:85-92]().

**Diagram: Inbound Message Flow (dc3-common-mqtt)**
```mermaid
sequenceDiagram
    participant Broker as "External MQTT Broker"
    participant Handler as "MqttReceiveHandler"
    participant Job as "MqttScheduleJob"
    participant Service as "MqttReceiveService"

    Broker->>Handler: "mqttInboundReceive(message)"
    Handler->>Job: "recordMessage()"
    alt "Speed < batchSpeed"
        Handler->>Service: "receiveSingle(mqttMessage)"
    else "Speed >= batchSpeed"
        Handler->>Job: "addMqttMessages(mqttMessage)"
        Note over Job: "Quartz Trigger (Interval)"
        Job->>Service: "receiveBatch(snapshot)"
    end
```
**Sources:** [dc3-common/dc3-common-mqtt/src/main/java/io/github/pnoker/common/mqtt/handler/MqttReceiveHandler.java:70-98](), [dc3-common/dc3-common-mqtt/src/main/java/io/github/pnoker/common/mqtt/service/job/MqttScheduleJob.java:151-177]().

## 5. TCK (Technology Compatibility Kit)

To ensure that any third-party or community-contributed adapter functions correctly, DC3 provides a **TCK contract suite**. This suite consists of a set of automated tests that any `BrokerAdapter` implementation must pass to be considered "certified" [docs/design/mq-abstraction.md:22-23]().

The TCK validates:
*   **Connectivity**: Basic connection and reconnection logic.
*   **Semantics**: Correct implementation of `LOAD_BALANCE` vs `BROADCAST`.
*   **Durability**: Message persistence and recovery.
*   **Performance**: Handling of batch acknowledgments and high-frequency publishing.

**Sources:** [docs/design/mq-abstraction.md:22-24](), [dc3-db/dc3-db-tck/README.md]().

---

# Page: Time-Series Database Abstraction (TSDB)

# Time-Series Database Abstraction (TSDB)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/mapper/PointValueMapper.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/mapper/PointValueMapper.java)
- [dc3-common/dc3-common-data/src/main/resources/mapping/EntityStateMapper.xml](dc3-common/dc3-common-data/src/main/resources/mapping/EntityStateMapper.xml)
- [dc3-common/dc3-common-data/src/main/resources/mapping/PointValueMapper.xml](dc3-common/dc3-common-data/src/main/resources/mapping/PointValueMapper.xml)
- [dc3-common/dc3-common-manager/src/main/resources/mapping/DriverLeaseMapper.xml](dc3-common/dc3-common-manager/src/main/resources/mapping/DriverLeaseMapper.xml)
- [dc3-db/dc3-db-tck/pom.xml](dc3-db/dc3-db-tck/pom.xml)
- [dc3-db/dc3-db-tck/src/test/java/io/github/pnoker/db/tck/AbstractDbDialectContractTest.java](dc3-db/dc3-db-tck/src/test/java/io/github/pnoker/db/tck/AbstractDbDialectContractTest.java)
- [dc3-db/dc3-db-tck/src/test/java/io/github/pnoker/db/tck/MysqlDialectContractTest.java](dc3-db/dc3-db-tck/src/test/java/io/github/pnoker/db/tck/MysqlDialectContractTest.java)
- [dc3-db/dc3-db-tck/src/test/java/io/github/pnoker/db/tck/PostgresDialectContractTest.java](dc3-db/dc3-db-tck/src/test/java/io/github/pnoker/db/tck/PostgresDialectContractTest.java)
- [dc3-db/pom.xml](dc3-db/pom.xml)
- [dc3-tsdb/dc3-tsdb-core/pom.xml](dc3-tsdb/dc3-tsdb-core/pom.xml)
- [dc3-tsdb/dc3-tsdb-core/src/main/java/io/github/pnoker/common/tsdb/model/TsdbModel.java](dc3-tsdb/dc3-tsdb-core/src/main/java/io/github/pnoker/common/tsdb/model/TsdbModel.java)
- [dc3-tsdb/dc3-tsdb-core/src/main/java/io/github/pnoker/common/tsdb/spi/TsdbStore.java](dc3-tsdb/dc3-tsdb-core/src/main/java/io/github/pnoker/common/tsdb/spi/TsdbStore.java)
- [dc3-tsdb/dc3-tsdb-influxdb/src/main/java/io/github/pnoker/common/tsdb/influxdb/InfluxdbTsdbStore.java](dc3-tsdb/dc3-tsdb-influxdb/src/main/java/io/github/pnoker/common/tsdb/influxdb/InfluxdbTsdbStore.java)
- [dc3-tsdb/dc3-tsdb-influxdb/src/main/java/io/github/pnoker/common/tsdb/influxdb/config/InfluxdbTsdbAutoConfiguration.java](dc3-tsdb/dc3-tsdb-influxdb/src/main/java/io/github/pnoker/common/tsdb/influxdb/config/InfluxdbTsdbAutoConfiguration.java)
- [dc3-tsdb/dc3-tsdb-influxdb/src/main/resources/META-INF/spring/org.springframework.boot.autoconfigure.AutoConfiguration.imports](dc3-tsdb/dc3-tsdb-influxdb/src/main/resources/META-INF/spring/org.springframework.boot.autoconfigure.AutoConfiguration.imports)
- [dc3-tsdb/dc3-tsdb-iotdb/src/main/java/io/github/pnoker/common/tsdb/iotdb/IotdbTsdbStore.java](dc3-tsdb/dc3-tsdb-iotdb/src/main/java/io/github/pnoker/common/tsdb/iotdb/IotdbTsdbStore.java)
- [dc3-tsdb/dc3-tsdb-iotdb/src/main/java/io/github/pnoker/common/tsdb/iotdb/config/IotdbTsdbAutoConfiguration.java](dc3-tsdb/dc3-tsdb-iotdb/src/main/java/io/github/pnoker/common/tsdb/iotdb/config/IotdbTsdbAutoConfiguration.java)
- [dc3-tsdb/dc3-tsdb-iotdb/src/main/java/io/github/pnoker/common/tsdb/iotdb/config/IotdbTsdbProperties.java](dc3-tsdb/dc3-tsdb-iotdb/src/main/java/io/github/pnoker/common/tsdb/iotdb/config/IotdbTsdbProperties.java)
- [dc3-tsdb/dc3-tsdb-iotdb/src/main/resources/META-INF/spring/org.springframework.boot.autoconfigure.AutoConfiguration.imports](dc3-tsdb/dc3-tsdb-iotdb/src/main/resources/META-INF/spring/org.springframework.boot.autoconfigure.AutoConfiguration.imports)
- [dc3-tsdb/dc3-tsdb-tck/pom.xml](dc3-tsdb/dc3-tsdb-tck/pom.xml)
- [dc3-tsdb/dc3-tsdb-tck/src/test/java/io/github/pnoker/common/tsdb/tck/AbstractTsdbContractTest.java](dc3-tsdb/dc3-tsdb-tck/src/test/java/io/github/pnoker/common/tsdb/tck/AbstractTsdbContractTest.java)
- [dc3-tsdb/dc3-tsdb-tck/src/test/java/io/github/pnoker/common/tsdb/tck/TdengineContractTest.java](dc3-tsdb/dc3-tsdb-tck/src/test/java/io/github/pnoker/common/tsdb/tck/TdengineContractTest.java)
- [dc3-tsdb/dc3-tsdb-tck/src/test/java/io/github/pnoker/common/tsdb/tck/TimescaleContractTest.java](dc3-tsdb/dc3-tsdb-tck/src/test/java/io/github/pnoker/common/tsdb/tck/TimescaleContractTest.java)
- [dc3-tsdb/dc3-tsdb-tck/src/test/resources/iotdb/iotdb-system.properties](dc3-tsdb/dc3-tsdb-tck/src/test/resources/iotdb/iotdb-system.properties)
- [dc3-tsdb/dc3-tsdb-tdengine/pom.xml](dc3-tsdb/dc3-tsdb-tdengine/pom.xml)
- [dc3-tsdb/dc3-tsdb-tdengine/src/main/java/io/github/pnoker/common/tsdb/tdengine/TdengineTsdbStore.java](dc3-tsdb/dc3-tsdb-tdengine/src/main/java/io/github/pnoker/common/tsdb/tdengine/TdengineTsdbStore.java)
- [dc3-tsdb/dc3-tsdb-tdengine/src/main/java/io/github/pnoker/common/tsdb/tdengine/config/TdengineTsdbAutoConfiguration.java](dc3-tsdb/dc3-tsdb-tdengine/src/main/java/io/github/pnoker/common/tsdb/tdengine/config/TdengineTsdbAutoConfiguration.java)
- [dc3-tsdb/dc3-tsdb-tdengine/src/main/java/io/github/pnoker/common/tsdb/tdengine/config/TdengineTsdbProperties.java](dc3-tsdb/dc3-tsdb-tdengine/src/main/java/io/github/pnoker/common/tsdb/tdengine/config/TdengineTsdbProperties.java)
- [dc3-tsdb/dc3-tsdb-tdengine/src/main/resources/META-INF/spring/org.springframework.boot.autoconfigure.AutoConfiguration.imports](dc3-tsdb/dc3-tsdb-tdengine/src/main/resources/META-INF/spring/org.springframework.boot.autoconfigure.AutoConfiguration.imports)
- [dc3-tsdb/dc3-tsdb-timescale/pom.xml](dc3-tsdb/dc3-tsdb-timescale/pom.xml)
- [dc3-tsdb/dc3-tsdb-timescale/src/main/java/io/github/pnoker/common/tsdb/timescale/TimescaleTsdbStore.java](dc3-tsdb/dc3-tsdb-timescale/src/main/java/io/github/pnoker/common/tsdb/timescale/TimescaleTsdbStore.java)
- [dc3-tsdb/dc3-tsdb-timescale/src/main/java/io/github/pnoker/common/tsdb/timescale/config/TsdbTimescaleAutoConfiguration.java](dc3-tsdb/dc3-tsdb-timescale/src/main/java/io/github/pnoker/common/tsdb/timescale/config/TsdbTimescaleAutoConfiguration.java)
- [dc3-tsdb/dc3-tsdb-timescale/src/main/resources/META-INF/spring/org.springframework.boot.autoconfigure.AutoConfiguration.imports](dc3-tsdb/dc3-tsdb-timescale/src/main/resources/META-INF/spring/org.springframework.boot.autoconfigure.AutoConfiguration.imports)
- [dc3-tsdb/pom.xml](dc3-tsdb/pom.xml)
- [dc3/dependencies/iotdb/iotdb-system.properties](dc3/dependencies/iotdb/iotdb-system.properties)
- [dc3/dependencies/postgres/initdb/07-iot-dc3-observability.sql](dc3/dependencies/postgres/initdb/07-iot-dc3-observability.sql)
- [docs/db-dialects.md](docs/db-dialects.md)
- [docs/design/storage-abstraction.md](docs/design/storage-abstraction.md)
- [docs/design/tsdb-abstraction.md](docs/design/tsdb-abstraction.md)
- [docs/tsdb-stores.md](docs/tsdb-stores.md)

</details>



The IoT-DC3 platform employs a pluggable time-series storage layer designed to decouple the telemetry data ingestion and analysis from specific database implementations [docs/design/tsdb-abstraction.md:1-11](). This abstraction allows deployers to select between different TSDB engines—such as TimescaleDB, TDengine, InfluxDB, or IoTDB—based on their specific performance and infrastructure requirements [docs/design/storage-abstraction.md:15-18]().

## 1. Architecture Overview

The TSDB layer is organized into a Port/Adapter pattern. The core logic resides in `dc3-tsdb-core`, which defines the `TsdbStore` SPI. Each supported database provides a specific adapter implementation [dc3-tsdb/pom.xml:34-40]().

### Data Flow and Storage Strategy
To maintain consistency and simplify cross-database support, the platform follows two key architectural decisions:
1.  **Latest Value Projection**: The "current" state of a device point (`dc3_point_latest`) is stored in the relational database (PostgreSQL or MySQL) to facilitate complex JOIN operations and fencing-token guards [docs/design/tsdb-abstraction.md:28-30]().
2.  **Historical Telemetry**: The TSDB adapters are strictly responsible for historical data (`dc3_point_value`), utilizing natural upsert strategies (Series + Timestamp) to handle idempotency [docs/design/tsdb-abstraction.md:31-33]().

### Code Entity Space Mapping
The following diagram illustrates the relationship between the logical TSDB components and their code implementations.

**TSDB Component to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Port (dc3-tsdb-core)"
        SPI["TsdbStore Interface"]
        Model["TsdbModel (SeriesKey, PointValueSample)"]
    end

    subgraph "Adapters (dc3-tsdb-*)"
        Timescale["TimescaleTsdbStore"]
        TDengine["TdengineTsdbStore"]
        Influx["InfluxdbTsdbStore"]
        IoTDB["IotdbTsdbStore"]
    end

    subgraph "Relational Storage (dc3-common-data)"
        Latest["PointValueMapper.upsertLatestBatch"]
    end

    SPI --> Timescale
    SPI --> TDengine
    SPI --> Influx
    SPI --> IoTDB
    
    Latest -.->|Metadata Join| SPI
```
**Sources:** [dc3-tsdb/dc3-tsdb-core/src/main/java/io/github/pnoker/common/tsdb/spi/TsdbStore.java:36-78](), [dc3-tsdb/dc3-tsdb-timescale/src/main/java/io/github/pnoker/common/tsdb/timescale/TimescaleTsdbStore.java:69-70](), [dc3-common/dc3-common-data/src/main/resources/mapping/PointValueMapper.xml:29-42]()

---

## 2. The TsdbStore SPI

The `TsdbStore` interface defines the contract for all time-series operations. It supports batch writes, unified filtering (single series, multi-series, or tenant-wide), and complex analytical queries [dc3-tsdb/dc3-tsdb-core/src/main/java/io/github/pnoker/common/tsdb/spi/TsdbStore.java:36-165]().

### Key SPI Functions
| Function | Purpose | Implementation Detail |
| :--- | :--- | :--- |
| `append` | Batch insert telemetry samples | Handles store-level upserts based on `deviceTime` [dc3-tsdb/dc3-tsdb-core/src/main/java/io/github/pnoker/common/tsdb/spi/TsdbStore.java:92]() |
| `last` | Retrieve newest N samples | Returns samples grouped by `SeriesKey` [dc3-tsdb/dc3-tsdb-core/src/main/java/io/github/pnoker/common/tsdb/spi/TsdbStore.java:105]() |
| `history` | Cursor-based pagination | Supports descending pages using a global `Cursor` [dc3-tsdb/dc3-tsdb-core/src/main/java/io/github/pnoker/common/tsdb/spi/TsdbStore.java:119-120]() |
| `aggregate` | Single-window aggregation | Supports AVG, MIN, MAX, SUM, COUNT, and PERCENTILE [dc3-tsdb/dc3-tsdb-core/src/main/java/io/github/pnoker/common/tsdb/spi/TsdbStore.java:134-135]() |
| `bucketedAggregate` | Time-bucketed series | Used for dashboard charts with `bucketWidth` alignment [dc3-tsdb/dc3-tsdb-core/src/main/java/io/github/pnoker/common/tsdb/spi/TsdbStore.java:151-154]() |

**Sources:** [dc3-tsdb/dc3-tsdb-core/src/main/java/io/github/pnoker/common/tsdb/spi/TsdbStore.java:36-165]()

---

## 3. Supported Adapters

### 3.1 TimescaleDB (Default)
The `TimescaleTsdbStore` uses an embedded or standalone PostgreSQL instance with the TimescaleDB extension. It manages a hypertable named `dc3_point_value` [dc3-tsdb/dc3-tsdb-timescale/src/main/java/io/github/pnoker/common/tsdb/timescale/TimescaleTsdbStore.java:69-71]().
*   **Rollups**: Supports native continuous aggregates (`cagg_point_value_1m`, `cagg_point_value_1h`) [dc3-tsdb/dc3-tsdb-timescale/src/main/java/io/github/pnoker/common/tsdb/timescale/TimescaleTsdbStore.java:81-83]().
*   **Precision**: Uses `TIMESTAMPTZ` with microsecond precision [dc3-tsdb/dc3-tsdb-timescale/src/main/java/io/github/pnoker/common/tsdb/timescale/TimescaleTsdbStore.java:62-63]().

### 3.2 TDengine
The `TdengineTsdbStore` maps the IoT-DC3 model to TDengine's "Supertable" concept.
*   **Structure**: One supertable `point_value` with tags for `tenant_id`, `device_id`, and `point_id`. Subtables are created dynamically per series [dc3-tsdb/dc3-tsdb-tdengine/src/main/java/io/github/pnoker/common/tsdb/tdengine/TdengineTsdbStore.java:40-42]().
*   **Precision**: Configured with `PRECISION 'us'` (microseconds) to ensure exact round-tripping of `Instant` objects [dc3-tsdb/dc3-tsdb-tdengine/src/main/java/io/github/pnoker/common/tsdb/tdengine/TdengineTsdbStore.java:43-44]().

**Sources:** [dc3-tsdb/dc3-tsdb-timescale/src/main/java/io/github/pnoker/common/tsdb/timescale/TimescaleTsdbStore.java:69-83](), [dc3-tsdb/dc3-tsdb-tdengine/src/main/java/io/github/pnoker/common/tsdb/tdengine/TdengineTsdbStore.java:40-44]()

---

## 4. Capability Negotiation

Not all TSDB engines support the same feature set (e.g., Pearson correlation or native rollups). The `TsdbCapabilities` class allows adapters to declare their strengths during bootstrap [dc3-tsdb/dc3-tsdb-core/src/main/java/io/github/pnoker/common/tsdb/spi/TsdbStore.java:78]().

**Capability Interaction Flow**
```mermaid
sequenceDiagram
    participant App as "Spring Context"
    participant Config as "TsdbTimescaleAutoConfiguration"
    participant Store as "TimescaleTsdbStore"
    
    App->>Config: Load (dc3.tsdb.type=timescale)
    Config->>Store: new TimescaleTsdbStore(tsdbDataSource)
    Store->>Store: bootstrap()
    Store->>Store: Negotiate RollupSupport (NATIVE/NONE)
    Store-->>Config: return TsdbStore
    Config->>App: Log "TSDB port negotiated, capabilities=..."
```
**Sources:** [dc3-tsdb/dc3-tsdb-timescale/src/main/java/io/github/pnoker/common/tsdb/timescale/config/TsdbTimescaleAutoConfiguration.java:50-63](), [dc3-tsdb/dc3-tsdb-timescale/src/main/java/io/github/pnoker/common/tsdb/timescale/TimescaleTsdbStore.java:109-120]()

---

## 5. TCK Contract Suite

To ensure new adapters comply with platform requirements, the `dc3-tsdb-tck` module provides a store-neutral test suite (`AbstractTsdbContractTest`). Any community-contributed adapter must pass these tests to be considered "DC3-Compatible" [dc3-tsdb/dc3-tsdb-tck/src/test/java/io/github/pnoker/common/tsdb/tck/AbstractTsdbContractTest.java:39-42]().

### Test Coverage
*   **Field Preservation**: Verifies that all metadata (fencing tokens, quality, message IDs) round-trips exactly [dc3-tsdb/dc3-tsdb-tck/src/test/java/io/github/pnoker/common/tsdb/tck/AbstractTsdbContractTest.java:73-96]().
*   **Pagination Logic**: Ensures `history` calls terminate and do not skip or duplicate records across cursor pages [dc3-tsdb/dc3-tsdb-tck/src/test/java/io/github/pnoker/common/tsdb/tck/AbstractTsdbContractTest.java:115-141]().
*   **Aggregate Correctness**: Validates that numeric aggregations skip non-numeric `raw_value` strings while maintaining an accurate `sampleCount` [dc3-tsdb/dc3-tsdb-tck/src/test/java/io/github/pnoker/common/tsdb/tck/AbstractTsdbContractTest.java:144-164]().

**Sources:** [dc3-tsdb/dc3-tsdb-tck/src/test/java/io/github/pnoker/common/tsdb/tck/AbstractTsdbContractTest.java:39-164]()

---

# Page: Relational Database Layer (DB)

# Relational Database Layer (DB)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/biz/OAuthMcpRuntimeService.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/biz/OAuthMcpRuntimeService.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/biz/impl/OAuthMcpRuntimeServiceImpl.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/biz/impl/OAuthMcpRuntimeServiceImpl.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/controller/McpManagementController.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/controller/McpManagementController.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/controller/OAuthController.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/controller/OAuthController.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/entity/oauth/McpAuditCommand.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/entity/oauth/McpAuditCommand.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/entity/oauth/McpConnectionRecord.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/entity/oauth/McpConnectionRecord.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/entity/oauth/McpToolRecord.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/entity/oauth/McpToolRecord.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/entity/vo/OAuthClientRegistrationRequestVO.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/entity/vo/OAuthClientRegistrationRequestVO.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/entity/vo/OAuthClientRegistrationResponseVO.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/entity/vo/OAuthClientRegistrationResponseVO.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/mapper/OAuthMcpMapper.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/mapper/OAuthMcpMapper.java)
- [dc3-common/dc3-common-auth/src/main/resources/mapping/IdentityAuditLogMapper.xml](dc3-common/dc3-common-auth/src/main/resources/mapping/IdentityAuditLogMapper.xml)
- [dc3-common/dc3-common-auth/src/main/resources/mapping/OAuthMcpMapper.xml](dc3-common/dc3-common-auth/src/main/resources/mapping/OAuthMcpMapper.xml)
- [dc3-common/dc3-common-auth/src/test/java/io/github/pnoker/common/auth/biz/impl/OAuthMcpRuntimeServiceImplTest.java](dc3-common/dc3-common-auth/src/test/java/io/github/pnoker/common/auth/biz/impl/OAuthMcpRuntimeServiceImplTest.java)
- [dc3-common/dc3-common-auth/src/test/java/io/github/pnoker/common/auth/biz/impl/ToolQualityMergeTest.java](dc3-common/dc3-common-auth/src/test/java/io/github/pnoker/common/auth/biz/impl/ToolQualityMergeTest.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/mapper/PointValueMapper.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/mapper/PointValueMapper.java)
- [dc3-common/dc3-common-data/src/main/resources/mapping/EntityStateMapper.xml](dc3-common/dc3-common-data/src/main/resources/mapping/EntityStateMapper.xml)
- [dc3-common/dc3-common-data/src/main/resources/mapping/PointValueMapper.xml](dc3-common/dc3-common-data/src/main/resources/mapping/PointValueMapper.xml)
- [dc3-common/dc3-common-gateway/src/main/java/io/github/pnoker/common/gateway/mcp/McpGatewayController.java](dc3-common/dc3-common-gateway/src/main/java/io/github/pnoker/common/gateway/mcp/McpGatewayController.java)
- [dc3-common/dc3-common-gateway/src/main/resources/application-gateway.yml](dc3-common/dc3-common-gateway/src/main/resources/application-gateway.yml)
- [dc3-common/dc3-common-gateway/src/test/java/io/github/pnoker/common/gateway/mcp/McpGatewayControllerTest.java](dc3-common/dc3-common-gateway/src/test/java/io/github/pnoker/common/gateway/mcp/McpGatewayControllerTest.java)
- [dc3-common/dc3-common-gateway/src/test/java/io/github/pnoker/common/gateway/mcp/McpGatewayPropertiesTest.java](dc3-common/dc3-common-gateway/src/test/java/io/github/pnoker/common/gateway/mcp/McpGatewayPropertiesTest.java)
- [dc3-common/dc3-common-manager/src/main/resources/mapping/DriverLeaseMapper.xml](dc3-common/dc3-common-manager/src/main/resources/mapping/DriverLeaseMapper.xml)
- [dc3-common/dc3-common-model/src/main/java/io/github/pnoker/common/entity/dto/McpIntrospectResponseDTO.java](dc3-common/dc3-common-model/src/main/java/io/github/pnoker/common/entity/dto/McpIntrospectResponseDTO.java)
- [dc3-db/dc3-db-mysql/src/main/resources/META-INF/spring.factories](dc3-db/dc3-db-mysql/src/main/resources/META-INF/spring.factories)
- [dc3-db/dc3-db-mysql/src/main/resources/META-INF/spring/org.springframework.boot.autoconfigure.AutoConfiguration.imports](dc3-db/dc3-db-mysql/src/main/resources/META-INF/spring/org.springframework.boot.autoconfigure.AutoConfiguration.imports)
- [dc3-db/dc3-db-postgres/src/main/java/io/github/pnoker/common/config/ActivePostgresProfileConfig.java](dc3-db/dc3-db-postgres/src/main/java/io/github/pnoker/common/config/ActivePostgresProfileConfig.java)
- [dc3-db/dc3-db-postgres/src/main/java/io/github/pnoker/common/config/PostgresDbAutoConfiguration.java](dc3-db/dc3-db-postgres/src/main/java/io/github/pnoker/common/config/PostgresDbAutoConfiguration.java)
- [dc3-db/dc3-db-postgres/src/main/resources/META-INF/spring/org.springframework.boot.autoconfigure.AutoConfiguration.imports](dc3-db/dc3-db-postgres/src/main/resources/META-INF/spring/org.springframework.boot.autoconfigure.AutoConfiguration.imports)
- [dc3-db/dc3-db-tck/pom.xml](dc3-db/dc3-db-tck/pom.xml)
- [dc3-db/dc3-db-tck/src/test/java/io/github/pnoker/db/tck/AbstractDbDialectContractTest.java](dc3-db/dc3-db-tck/src/test/java/io/github/pnoker/db/tck/AbstractDbDialectContractTest.java)
- [dc3-db/dc3-db-tck/src/test/java/io/github/pnoker/db/tck/MysqlDialectContractTest.java](dc3-db/dc3-db-tck/src/test/java/io/github/pnoker/db/tck/MysqlDialectContractTest.java)
- [dc3-db/dc3-db-tck/src/test/java/io/github/pnoker/db/tck/PostgresDialectContractTest.java](dc3-db/dc3-db-tck/src/test/java/io/github/pnoker/db/tck/PostgresDialectContractTest.java)
- [dc3-db/pom.xml](dc3-db/pom.xml)
- [dc3-web/src/config/i18n/locales/en.ts](dc3-web/src/config/i18n/locales/en.ts)
- [dc3-web/src/config/i18n/locales/zh.ts](dc3-web/src/config/i18n/locales/zh.ts)
- [dc3/dependencies/mysql/initdb/00-iot-dc3-extensions.sql](dc3/dependencies/mysql/initdb/00-iot-dc3-extensions.sql)
- [dc3/dependencies/mysql/initdb/01-iot-dc3-common.sql](dc3/dependencies/mysql/initdb/01-iot-dc3-common.sql)
- [dc3/dependencies/mysql/initdb/02-iot-dc3-auth.sql](dc3/dependencies/mysql/initdb/02-iot-dc3-auth.sql)
- [dc3/dependencies/mysql/initdb/03-iot-dc3-data.sql](dc3/dependencies/mysql/initdb/03-iot-dc3-data.sql)
- [dc3/dependencies/mysql/initdb/04-iot-dc3-manager.sql](dc3/dependencies/mysql/initdb/04-iot-dc3-manager.sql)
- [dc3/dependencies/mysql/initdb/05-iot-dc3-history.sql](dc3/dependencies/mysql/initdb/05-iot-dc3-history.sql)
- [dc3/dependencies/mysql/initdb/06-iot-dc3-agentic.sql](dc3/dependencies/mysql/initdb/06-iot-dc3-agentic.sql)
- [dc3/dependencies/mysql/pg2mysql_seed.py](dc3/dependencies/mysql/pg2mysql_seed.py)
- [dc3/dependencies/postgres/initdb/00-iot-dc3-extensions.sql](dc3/dependencies/postgres/initdb/00-iot-dc3-extensions.sql)
- [dc3/dependencies/postgres/initdb/01-iot-dc3-common.sql](dc3/dependencies/postgres/initdb/01-iot-dc3-common.sql)
- [dc3/dependencies/postgres/initdb/02-iot-dc3-auth.sql](dc3/dependencies/postgres/initdb/02-iot-dc3-auth.sql)
- [dc3/dependencies/postgres/initdb/03-iot-dc3-data.sql](dc3/dependencies/postgres/initdb/03-iot-dc3-data.sql)
- [dc3/dependencies/postgres/initdb/04-iot-dc3-manager.sql](dc3/dependencies/postgres/initdb/04-iot-dc3-manager.sql)
- [dc3/dependencies/postgres/initdb/05-iot-dc3-history.sql](dc3/dependencies/postgres/initdb/05-iot-dc3-history.sql)
- [dc3/dependencies/postgres/initdb/06-iot-dc3-agentic.sql](dc3/dependencies/postgres/initdb/06-iot-dc3-agentic.sql)
- [dc3/docker-compose-optional.yml](dc3/docker-compose-optional.yml)
- [docs/db-dialects.md](docs/db-dialects.md)
- [docs/design/storage-abstraction.md](docs/design/storage-abstraction.md)

</details>



The Relational Database Layer provides a pluggable persistence architecture for the IoT-DC3 platform. It abstracts the underlying relational database (RDB) implementation, allowing the platform to support multiple SQL dialects—primarily **PostgreSQL** and **MySQL**—while maintaining consistent business logic across all microservices [docs/design/storage-abstraction.md:13-18]().

## 1. Architecture Overview

The DB layer is designed around the `dc3-db` module, which facilitates a multi-dialect strategy. It utilizes MyBatis-Plus for ORM capabilities and provides specialized configurations for tenant isolation and dialect-specific SQL execution [docs/design/storage-abstraction.md:27-30]().

### Data Flow and Code Entity Mapping
The following diagram illustrates how high-level database operations map to specific code entities and SQL mappers.

**Diagram: DB Layer Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Multi-Tenant Query"]
        B["Latest Point Value Upsert"]
        C["Entity State Management"]
    end

    subgraph "Code Entity Space"
        A --> D["TenantLineHandler"]
        B --> E["PointValueMapper.xml"]
        C --> F["EntityStateMapper.xml"]
    end

    subgraph "Database Dialects"
        E --> E1["databaseId='mysql'"]
        E --> E2["databaseId='postgres'"]
        F --> F1["databaseId='mysql'"]
        F --> F2["databaseId='postgres'"]
    end
    
    D -- "Injects tenant_id" --> E
    D -- "Injects tenant_id" --> F
```
**Sources:** [dc3-common/dc3-common-data/src/main/resources/mapping/PointValueMapper.xml:29-112](), [dc3-common/dc3-common-data/src/main/resources/mapping/EntityStateMapper.xml:42-154](), [docs/design/storage-abstraction.md:38-52]()

---

## 2. Pluggable Dialects

IoT-DC3 supports independent selection of the relational core via the `dc3.db.type` configuration [docs/design/storage-abstraction.md:34-36]().

### 2.1 PostgreSQL Adapter
PostgreSQL is the default relational store. It is utilized for core metadata (Auth, Manager) and as the foundation for the **TimescaleDB** time-series hypertable [docs/design/storage-abstraction.md:20-22]().
*   **Schema Initialization:** Scripts are located in `dc3/dependencies/postgres/initdb/` and include schema definitions for `dc3_auth`, `dc3_manager`, `dc3_data`, and `dc3_history` [dc3/dependencies/postgres/initdb/04-iot-dc3-manager.sql:18-19](), [dc3/dependencies/postgres/initdb/05-iot-dc3-history.sql:18-19]().
*   **Advanced Features:** Uses `ON CONFLICT` for idempotent inserts and `pg_advisory_xact_lock` for distributed locking in the resource registry [docs/design/storage-abstraction.md:78-82]().

### 2.2 MySQL Adapter
The MySQL adapter provides compatibility for environments where MySQL 8 is preferred.
*   **Dialect Handling:** Uses the MyBatis `databaseId` attribute to fork SQL statements that require specific syntax, such as `ON DUPLICATE KEY UPDATE` instead of PostgreSQL's `ON CONFLICT` [dc3-common/dc3-common-data/src/main/resources/mapping/PointValueMapper.xml:29-65]().
*   **JSON Operations:** Maps PostgreSQL `->>` operators to MySQL `JSON_UNQUOTE(JSON_EXTRACT(...))` functions [dc3-common/dc3-common-data/src/main/resources/mapping/EntityStateMapper.xml:95-101]().

**Sources:** [docs/design/storage-abstraction.md:68-85](), [dc3-common/dc3-common-data/src/main/resources/mapping/PointValueMapper.xml:69-110]()

---

## 3. Multi-Tenant SQL Filtering

Tenant isolation is enforced at the database layer using MyBatis-Plus's `TenantLineHandler`. This mechanism ensures that all queries and updates are automatically scoped to the current tenant context.

*   **Implementation:** The handler intercepts SQL generation to inject a `WHERE tenant_id = ?` clause for select/update/delete statements and includes `tenant_id` in insert statements [dc3/dependencies/postgres/initdb/04-iot-dc3-manager.sql:47]().
*   **Tenant Context:** The `tenant_id` is typically resolved from the `TenantContextHolder` during the request lifecycle [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/biz/impl/OAuthMcpRuntimeServiceImpl.java:67]().

---

## 4. Database Schema and Initialization

The platform uses a modular schema design where each microservice owns its specific schema.

| Schema | Purpose | Key Tables |
| :--- | :--- | :--- |
| `dc3_auth` | Authentication and RBAC | `dc3_user`, `dc3_tenant`, `dc3_oauth_registered_client` |
| `dc3_manager` | Device and Driver Metadata | `dc3_driver`, `dc3_device`, `dc3_point`, `dc3_profile` |
| `dc3_data` | Real-time state and alarms | `dc3_entity_state`, `dc3_point_latest` |
| `dc3_history` | Time-series telemetry | `dc3_point_value` (Hypertable) |

**Sources:** [dc3-common/dc3-common-auth/src/main/resources/mapping/OAuthMcpMapper.xml:39-47](), [dc3/dependencies/postgres/initdb/04-iot-dc3-manager.sql:37-61](), [dc3/dependencies/postgres/initdb/05-iot-dc3-history.sql:129-140]()

---

## 5. DB Technology Compatibility Kit (TCK)

To ensure that different database adapters adhere to the platform's requirements, a TCK (Technology Compatibility Kit) is implemented in `dc3-db-tck`.

**Diagram: DB TCK Execution Flow**
```mermaid
sequenceDiagram
    participant TCK as "AbstractDbDialectContractTest"
    participant PG as "PostgresDialectContractTest"
    participant MY as "MysqlDialectContractTest"
    participant DB as "Database Instance"

    Note over TCK, MY: Testcontainers boot up DB
    TCK->>DB: Execute upsertLatestBatch (Common Logic)
    DB-->>TCK: Verify Result
    
    PG->>DB: Execute Postgres-specific JSON logic
    DB-->>PG: Verify Result
    
    MY->>DB: Execute MySQL-specific JSON logic
    DB-->>MY: Verify Result
```

*   **Contract Testing:** The `AbstractDbDialectContractTest` defines the baseline behavior expected from any relational adapter, including multi-tenant filtering and batch upsert idempotency [dc3-db/dc3-db-tck/src/test/java/io/github/pnoker/db/tck/AbstractDbDialectContractTest.java]() (referenced via file path).
*   **Dialect Validation:** Specific implementations like `PostgresDialectContractTest` and `MysqlDialectContractTest` validate that dialect-specific forks in XML mappers produce identical results [dc3-db/dc3-db-tck/src/test/java/io/github/pnoker/db/tck/PostgresDialectContractTest.java](), [dc3-db/dc3-db-tck/src/test/java/io/github/pnoker/db/tck/MysqlDialectContractTest.java]().

**Sources:** [docs/design/storage-abstraction.md:34-36](), [dc3-common/dc3-common-data/src/main/resources/mapping/PointValueMapper.xml:22-28]()

---

# Page: Frontend (dc3-web)

# Frontend (dc3-web)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dc3-web/Dockerfile](dc3-web/Dockerfile)
- [dc3-web/Makefile](dc3-web/Makefile)
- [dc3-web/README.md](dc3-web/README.md)
- [dc3-web/eslint.config.mjs](dc3-web/eslint.config.mjs)
- [dc3-web/index.html](dc3-web/index.html)
- [dc3-web/package.json](dc3-web/package.json)
- [dc3-web/playwright.config.ts](dc3-web/playwright.config.ts)
- [dc3-web/pnpm-lock.yaml](dc3-web/pnpm-lock.yaml)
- [dc3-web/pnpm-workspace.yaml](dc3-web/pnpm-workspace.yaml)
- [dc3-web/src/App.vue](dc3-web/src/App.vue)
- [dc3-web/src/components/layout/Layout.vue](dc3-web/src/components/layout/Layout.vue)
- [dc3-web/src/config/plugins/element/element.ts](dc3-web/src/config/plugins/element/element.ts)
- [dc3-web/src/config/plugins/index.ts](dc3-web/src/config/plugins/index.ts)
- [dc3-web/src/config/types/agentic.ts](dc3-web/src/config/types/agentic.ts)
- [dc3-web/src/main.ts](dc3-web/src/main.ts)
- [dc3-web/src/mock/db.ts](dc3-web/src/mock/db.ts)
- [dc3-web/src/mock/fetch.ts](dc3-web/src/mock/fetch.ts)
- [dc3-web/src/mock/handlers/agentic.ts](dc3-web/src/mock/handlers/agentic.ts)
- [dc3-web/src/mock/handlers/dashboard.ts](dc3-web/src/mock/handlers/dashboard.ts)
- [dc3-web/src/mock/index.ts](dc3-web/src/mock/index.ts)
- [dc3-web/src/mock/seed/auth.ts](dc3-web/src/mock/seed/auth.ts)
- [dc3-web/src/mock/seed/dashboard.ts](dc3-web/src/mock/seed/dashboard.ts)
- [dc3-web/src/mock/seed/entities.ts](dc3-web/src/mock/seed/entities.ts)
- [dc3-web/src/mock/seed/manager.ts](dc3-web/src/mock/seed/manager.ts)
- [dc3-web/src/mock/seed/menuTree.ts](dc3-web/src/mock/seed/menuTree.ts)
- [dc3-web/src/views/login/Login.vue](dc3-web/src/views/login/Login.vue)
- [dc3-web/tests/component/layout.test.ts](dc3-web/tests/component/layout.test.ts)
- [dc3-web/tests/e2e/specs/responsive.spec.ts](dc3-web/tests/e2e/specs/responsive.spec.ts)
- [dc3-web/tests/guardrails/ai-guardrails.test.ts](dc3-web/tests/guardrails/ai-guardrails.test.ts)
- [dc3-web/tests/guardrails/breakpoint-contract.test.ts](dc3-web/tests/guardrails/breakpoint-contract.test.ts)
- [dc3-web/tests/unit/mock-adapter.test.ts](dc3-web/tests/unit/mock-adapter.test.ts)
- [dc3-web/vite.config.ts](dc3-web/vite.config.ts)
- [dc3/dependencies/nginx/certs/dc3.site/fullchain.cer](dc3/dependencies/nginx/certs/dc3.site/fullchain.cer)

</details>



The `dc3-web` module is a modern Single Page Application (SPA) built with **Vue 3**, **TypeScript**, and **Element Plus** [dc3-web/package.json:6-6](). It serves as the primary administrative console for the IoT-DC3 platform, providing interfaces for device management, driver configuration, data visualization, and AI-assisted operations.

The application is designed with a "three-terminal" responsive strategy, ensuring a consistent and functional experience across mobile, tablet, and desktop viewports [dc3-web/src/components/layout/Layout.vue:22-23]().

### Core Technology Stack

The frontend utilizes a robust ecosystem of tools to manage state, routing, and internationalization:

| Category | Technology | Purpose |
| :--- | :--- | :--- |
| **Framework** | `Vue 3.5` | Component-based UI development using the Composition API [dc3-web/package.json:66-66](). |
| **Build Tool** | `Vite 8.1` | Fast HMR and optimized production bundling [dc3-web/package.json:93-93](). |
| **State Management** | `Pinia 4.0` | Centralized store for auth, menus, and AI sessions [dc3-web/package.json:65-65](). |
| **UI Library** | `Element Plus` | Enterprise-grade component library [dc3-web/package.json:62-62](). |
| **Visualization** | `AntV G2/G6` | Data charting and relationship graphing [dc3-web/package.json:56-57](). |
| **I18n** | `vue-i18n` | Multi-language support (EN/ZH) [dc3-web/package.json:68-68](). |

**Sources:** [dc3-web/package.json:55-70](), [dc3-web/src/main.ts:18-25]()

---

### System Integration and Entry Point

The application initializes by setting up global stores and internationalization before mounting the router to prevent "light-mode flashes" or unauthenticated access during the initial load [dc3-web/src/main.ts:53-63]().

#### Application Bootstrapping Flow
The `bootstrap` function in `main.ts` manages the sequence of plugin installation and optional mock service activation.

```mermaid
graph TD
    Start["main.ts: bootstrap()"] --> ModeCheck{"Check import.meta.env.MODE"}
    ModeCheck -- "mode === 'mock'" --> SetupMock["setupMock(): Install Axios Adapter"]
    ModeCheck -- "mode === 'production'" --> SkipMock["Skip Mocking"]
    
    SetupMock --> PluginInstall["Install Pinia, i18n, & Plugins"]
    SkipMock --> PluginInstall
    
    PluginInstall --> AppStoreInit["useAppStore().init(): Apply Theme"]
    AppStoreInit --> RouterReady["router.isReady()"]
    RouterReady --> Mount["app.mount('#app')"]
    
    subgraph "Code Entities"
        SetupMock -.-> [dc3-web/src/mock/index.ts:46-46]
        PluginInstall -.-> [dc3-web/src/config/plugins/index.ts:1-1]
        AppStoreInit -.-> [dc3-web/src/store/modules/app.ts:1-1]
    end
```
**Sources:** [dc3-web/src/main.ts:42-64](), [dc3-web/src/mock/index.ts:46-67]()

---

### Key Modules

#### 1. Frontend Architecture
The architecture emphasizes a clean separation between the API layer (Axios), state management (Pinia), and the view layer. It includes a specialized `mock` mode that allows the entire frontend to run without a backend by intercepting network requests with a custom Axios adapter.

For details, see [Frontend Architecture](#8.1).

#### 2. UI Views and Components
The UI is organized into several functional domains:
*   **Device Management:** Drivers, Profiles, and Devices.
*   **Data Exploration:** Point value history and real-time monitoring.
*   **Settings:** RBAC (Roles, Users, Resources), Groups, Labels, and MCP (Model Context Protocol) configurations.
*   **Agentic Assistant:** A persistent AI chat interface (`AgenticAssistant.vue`) integrated into the global layout [dc3-web/src/components/layout/Layout.vue:128-128]().

For details, see [UI Views and Components](#8.2).

---

### Responsive Shell Adaptation
The application uses the `useBreakpoint` composable to adapt the shell dynamically [dc3-web/src/components/layout/Layout.vue:143-143]().

*   **Mobile (< 768px):** Navigation moves to a `nav-drawer` triggered by a hamburger menu [dc3-web/src/components/layout/Layout.vue:93-102]().
*   **Tablet (768px - 1200px):** Navigation uses a compact icon-only strip [dc3-web/src/components/layout/Layout.vue:37-37]().
*   **Desktop (> 1200px):** Full horizontal menu and visible user details [dc3-web/src/components/layout/Layout.vue:75-76]().

```mermaid
graph LR
    subgraph "Layout.vue Components"
        Header["header.header"]
        Body["div.body"]
        Assistant["agentic-assistant"]
    end

    Header --> NavMenu["nav-menu"]
    Header --> User["el-dropdown (User)"]
    
    Body --> Breadcrumb["el-breadcrumb"]
    Body --> View["router-view"]
    
    NavMenu -- "Mobile" --> Drawer["el-drawer (nav-drawer)"]
    NavMenu -- "Desktop" --> Strip["Horizontal Strip"]

    subgraph "Entity Space"
        NavMenu -.-> [dc3-web/src/components/layout/NavMenu.vue]
        Assistant -.-> [dc3-web/src/components/agentic/AgenticAssistant.vue]
        View -.-> [dc3-web/src/config/router.ts]
    end
```
**Sources:** [dc3-web/src/components/layout/Layout.vue:19-137](), [dc3-web/tests/e2e/specs/responsive.spec.ts:88-131]()

---

### Deployment and Build
The frontend is containerized using a multi-stage `Dockerfile`.
1.  **Builder Stage:** Uses `pnpm` to compile the Vue application into static assets in the `/dist` folder [dc3-web/Dockerfile:20-32]().
2.  **Runtime Stage:** Uses `Nginx` to serve the static files, with `envsubst` used at startup to inject backend API host and port variables into the Nginx configuration [dc3-web/Dockerfile:35-50]().

**Sources:** [dc3-web/Dockerfile:1-50](), [dc3-web/package.json:26-32]()

---

# Page: Frontend Architecture

# Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dc3-web/Dockerfile](dc3-web/Dockerfile)
- [dc3-web/Makefile](dc3-web/Makefile)
- [dc3-web/README.md](dc3-web/README.md)
- [dc3-web/eslint.config.mjs](dc3-web/eslint.config.mjs)
- [dc3-web/index.html](dc3-web/index.html)
- [dc3-web/package.json](dc3-web/package.json)
- [dc3-web/playwright.config.ts](dc3-web/playwright.config.ts)
- [dc3-web/pnpm-lock.yaml](dc3-web/pnpm-lock.yaml)
- [dc3-web/pnpm-workspace.yaml](dc3-web/pnpm-workspace.yaml)
- [dc3-web/src/App.vue](dc3-web/src/App.vue)
- [dc3-web/src/components/card/dashboard/DashboardCard.vue](dc3-web/src/components/card/dashboard/DashboardCard.vue)
- [dc3-web/src/components/layout/Layout.vue](dc3-web/src/components/layout/Layout.vue)
- [dc3-web/src/composables/useBreakpoint.ts](dc3-web/src/composables/useBreakpoint.ts)
- [dc3-web/src/composables/useEntityListPage.ts](dc3-web/src/composables/useEntityListPage.ts)
- [dc3-web/src/composables/useEntityNames.ts](dc3-web/src/composables/useEntityNames.ts)
- [dc3-web/src/composables/useMediaQuery.ts](dc3-web/src/composables/useMediaQuery.ts)
- [dc3-web/src/composables/usePagedList.ts](dc3-web/src/composables/usePagedList.ts)
- [dc3-web/src/composables/usePointerCapability.ts](dc3-web/src/composables/usePointerCapability.ts)
- [dc3-web/src/config/constant/breakpoints.ts](dc3-web/src/config/constant/breakpoints.ts)
- [dc3-web/src/config/plugins/element/element-variables.scss](dc3-web/src/config/plugins/element/element-variables.scss)
- [dc3-web/src/config/plugins/element/element.ts](dc3-web/src/config/plugins/element/element.ts)
- [dc3-web/src/config/plugins/index.ts](dc3-web/src/config/plugins/index.ts)
- [dc3-web/src/config/types/agentic.ts](dc3-web/src/config/types/agentic.ts)
- [dc3-web/src/main.ts](dc3-web/src/main.ts)
- [dc3-web/src/mock/db.ts](dc3-web/src/mock/db.ts)
- [dc3-web/src/mock/fetch.ts](dc3-web/src/mock/fetch.ts)
- [dc3-web/src/mock/handlers/agentic.ts](dc3-web/src/mock/handlers/agentic.ts)
- [dc3-web/src/mock/handlers/dashboard.ts](dc3-web/src/mock/handlers/dashboard.ts)
- [dc3-web/src/mock/index.ts](dc3-web/src/mock/index.ts)
- [dc3-web/src/mock/seed/auth.ts](dc3-web/src/mock/seed/auth.ts)
- [dc3-web/src/mock/seed/dashboard.ts](dc3-web/src/mock/seed/dashboard.ts)
- [dc3-web/src/mock/seed/entities.ts](dc3-web/src/mock/seed/entities.ts)
- [dc3-web/src/mock/seed/manager.ts](dc3-web/src/mock/seed/manager.ts)
- [dc3-web/src/mock/seed/menuTree.ts](dc3-web/src/mock/seed/menuTree.ts)
- [dc3-web/src/store/modules/agentic.ts](dc3-web/src/store/modules/agentic.ts)
- [dc3-web/src/store/modules/app.ts](dc3-web/src/store/modules/app.ts)
- [dc3-web/src/store/modules/auth.ts](dc3-web/src/store/modules/auth.ts)
- [dc3-web/src/store/modules/menu.ts](dc3-web/src/store/modules/menu.ts)
- [dc3-web/src/styles/global.scss](dc3-web/src/styles/global.scss)
- [dc3-web/src/styles/theme.scss](dc3-web/src/styles/theme.scss)
- [dc3-web/src/styles/tokens.scss](dc3-web/src/styles/tokens.scss)
- [dc3-web/src/utils/dateUtil.ts](dc3-web/src/utils/dateUtil.ts)
- [dc3-web/src/utils/formRuleUtil.ts](dc3-web/src/utils/formRuleUtil.ts)
- [dc3-web/src/utils/jsonUtil.ts](dc3-web/src/utils/jsonUtil.ts)
- [dc3-web/src/utils/pointFormatUtil.ts](dc3-web/src/utils/pointFormatUtil.ts)
- [dc3-web/src/utils/storageUtil.ts](dc3-web/src/utils/storageUtil.ts)
- [dc3-web/src/utils/timeUtil.ts](dc3-web/src/utils/timeUtil.ts)
- [dc3-web/src/views/login/Login.vue](dc3-web/src/views/login/Login.vue)
- [dc3-web/tests/component/layout.test.ts](dc3-web/tests/component/layout.test.ts)
- [dc3-web/tests/e2e/specs/responsive.spec.ts](dc3-web/tests/e2e/specs/responsive.spec.ts)
- [dc3-web/tests/guardrails/ai-guardrails.test.ts](dc3-web/tests/guardrails/ai-guardrails.test.ts)
- [dc3-web/tests/guardrails/breakpoint-contract.test.ts](dc3-web/tests/guardrails/breakpoint-contract.test.ts)
- [dc3-web/tests/unit/mock-adapter.test.ts](dc3-web/tests/unit/mock-adapter.test.ts)
- [dc3-web/tests/unit/use-breakpoint.test.ts](dc3-web/tests/unit/use-breakpoint.test.ts)
- [dc3-web/tests/unit/use-paged-list.test.ts](dc3-web/tests/unit/use-paged-list.test.ts)
- [dc3-web/tests/unit/utils-services.test.ts](dc3-web/tests/unit/utils-services.test.ts)
- [dc3-web/vite.config.ts](dc3-web/vite.config.ts)
- [dc3/dependencies/nginx/certs/dc3.site/fullchain.cer](dc3/dependencies/nginx/certs/dc3.site/fullchain.cer)

</details>



The `dc3-web` module is a modern Single Page Application (SPA) built with **Vue 3**, **TypeScript**, and **Vite**. It serves as the primary management console for the IoT-DC3 platform, providing interfaces for device administration, driver monitoring, and AI-assisted orchestration [dc3-web/package.json:1-6](). The architecture is designed for high performance and responsiveness across desktop, tablet, and mobile devices.

## 1. Build and Core Stack

The frontend utilizes a modern toolchain centered around **Vite** for rapid development and optimized production builds [dc3-web/package.json:93]().

### Key Technologies
| Category | Technology | File Reference |
| :--- | :--- | :--- |
| **Framework** | Vue 3 (Composition API) | [dc3-web/package.json:66]() |
| **Build Tool** | Vite | [dc3-web/package.json:93]() |
| **State Management** | Pinia | [dc3-web/package.json:65]() |
| **Routing** | Vue Router 5 | [dc3-web/package.json:69]() |
| **UI Library** | Element Plus | [dc3-web/package.json:62]() |
| **Styling** | Sass (SCSS) | [dc3-web/package.json:89]() |
| **Charts/Graphs** | AntV G2/G6 | [dc3-web/package.json:56-57]() |

### Build Configurations
The application supports multiple build modes defined in `package.json`:
*   `dev`: Standard development mode with hot module replacement [dc3-web/package.json:27]().
*   `build`: Production-ready minified bundle [dc3-web/package.json:30]().
*   `build:mock`: A special build that includes a Mock Service Worker (MSW) layer for backend-free demonstrations [dc3-web/package.json:31]().

Sources: [dc3-web/package.json:1-103](), [dc3-web/pnpm-lock.yaml:1-60]()

## 2. Application Entry and Bootstrapping

The application entry point is `main.ts`, which orchestrates the initialization sequence. A critical feature of the bootstrap process is the conditional loading of mock services based on the build mode.

### Initialization Sequence Diagram
"Frontend Initialization Flow"
```mermaid
sequenceDiagram
    participant B as Browser
    participant M as main.ts
    participant MS as MockService
    participant P as Pinia/Store
    participant R as Router

    B->>M: Load module
    M->>M: createApp(App)
    alt mode === 'mock'
        M->>MS: setupMock()
        MS-->>M: Interceptors Installed
    end
    M->>P: app.use(pinia)
    M->>P: useAppStore().init() (Theme/Lang)
    M->>R: app.use(router)
    M->>R: router.isReady()
    M->>B: app.mount('#app')
```

Sources: [dc3-web/src/main.ts:18-64](), [dc3-web/index.html:54-68]()

## 3. State Management (Pinia)

State is managed using **Pinia**, organized into functional modules. This ensures a clean separation of concerns for authentication, navigation, and application settings.

*   **`useAuthStore`**: Handles user identity, JWT tokens, and tenant context [dc3-web/src/store/modules/auth.ts]().
*   **`useMenuStore`**: Manages the dynamic navigation tree fetched from the `dc3-center-auth` service [dc3-web/src/store/modules/menu.ts]().
*   **`useAppStore`**: Controls global UI state, including theme (light/dark) and language preferences [dc3-web/src/store/modules/app.ts]().
*   **`useAgenticStore`**: Manages AI chat sessions and tool-calling states for the Agentic Assistant [dc3-web/src/store/modules/agentic.ts]().

Sources: [dc3-web/src/main.ts:55-60](), [dc3-web/src/components/layout/Layout.vue:160-168]()

## 4. API Layer and Mocking

The frontend communicates with backend microservices via an Axios-based API layer.

### Mock Service Worker (MSW) Setup
For development and static demos, `dc3-web` includes a comprehensive mock layer. When `import.meta.env.MODE === 'mock'` is active, `setupMock()` is called during bootstrap [dc3-web/src/main.ts:48-51](). This installs interceptors that return data from a local mock database [dc3-web/src/mock/db.ts]() seeded with realistic IoT entities [dc3-web/src/mock/seed/entities.ts]().

### Entity Name Resolution
A specialized composable, `useEntityNames`, provides a reactive, process-wide cache for resolving UUIDs to human-readable names (e.g., converting a `deviceId` to "Temperature Sensor 01"). It features:
*   **Inflight Deduping**: Prevents multiple concurrent requests for the same ID [dc3-web/src/composables/useEntityNames.ts:34-36]().
*   **Locale Awareness**: Caches names based on the current UI language [dc3-web/src/composables/useEntityNames.ts:31-33]().

Sources: [dc3-web/src/composables/useEntityNames.ts:1-186](), [dc3-web/src/mock/index.ts](), [dc3-web/src/main.ts:42-51]()

## 5. Three-Terminal Responsive Design

The UI implements a "Three-Terminal" UX strategy, ensuring usability across Desktop, Tablet, and Mobile viewports. This is managed via the `useBreakpoint` composable [dc3-web/src/composables/useBreakpoint.ts]().

### Layout Adaptation
The `Layout.vue` component dynamically adjusts the navigation shell based on the detected breakpoint:
*   **Desktop**: Horizontal menu strip and fixed sidebars [dc3-web/src/components/layout/Layout.vue:36-38]().
*   **Tablet**: Compact icon-only navigation [dc3-web/src/components/layout/Layout.vue:37]().
*   **Mobile (< 768px)**: A hamburger menu toggle that opens a drawer navigation [dc3-web/src/components/layout/Layout.vue:24-31]().

### Theming System
The application uses a CSS variable-based theming system defined in `theme.scss`. It supports light and dark modes by toggling a `.dark` class on the `<html>` element [dc3-web/src/styles/theme.scss:20-23]().

"Responsive Layout Logic"
```mermaid
graph TD
    subgraph "useBreakpoint Composable"
        Width["window.innerWidth"] --> BP{"Breakpoint?"}
        BP -- "< 768px" --> Mobile["isMobile = true"]
        BP -- "768px - 1200px" --> Tablet["isTablet = true"]
        BP -- "> 1200px" --> Desktop["isDesktop = true"]
    end

    Mobile --> Shell["Drawer Navigation"]
    Tablet --> Shell["Compact Menu Strip"]
    Desktop --> Shell["Full Menu Strip + User Labels"]

    Shell --> Layout["Layout.vue Component"]
```

Sources: [dc3-web/src/components/layout/Layout.vue:18-137](), [dc3-web/src/styles/theme.scss:1-171](), [dc3-web/tests/e2e/specs/responsive.spec.ts:88-131]()

## 6. Deployment and Runtime Configuration

The frontend is containerized using a multi-stage Dockerfile.
1.  **Builder Stage**: Uses `pnoker/dc3-node` to install dependencies via `pnpm` and execute `vite build` [dc3-web/Dockerfile:20-32]().
2.  **Runtime Stage**: Uses `pnoker/dc3-nginx` to serve the static assets [dc3-web/Dockerfile:35-42]().

At runtime, environment variables (`APP_API_HOST`, `APP_API_PORT`) are injected into the Nginx configuration via `envsubst` to point the `/api` proxy to the correct `dc3-gateway` instance [dc3-web/Dockerfile:50]().

Sources: [dc3-web/Dockerfile:1-50](), [dc3-web/package.json:21-24]()

---

# Page: UI Views and Components

# UI Views and Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dc3-web/src/api/device.ts](dc3-web/src/api/device.ts)
- [dc3-web/src/components/agentic/AgenticAssistant.vue](dc3-web/src/components/agentic/AgenticAssistant.vue)
- [dc3-web/src/components/card/base/CardShell.vue](dc3-web/src/components/card/base/CardShell.vue)
- [dc3-web/src/components/card/info/InfoCard.vue](dc3-web/src/components/card/info/InfoCard.vue)
- [dc3-web/src/components/card/stat/StatCard.vue](dc3-web/src/components/card/stat/StatCard.vue)
- [dc3-web/src/components/card/tool/ToolCard.vue](dc3-web/src/components/card/tool/ToolCard.vue)
- [dc3-web/src/components/layout/NavMenu.vue](dc3-web/src/components/layout/NavMenu.vue)
- [dc3-web/src/config/constant/ui.ts](dc3-web/src/config/constant/ui.ts)
- [dc3-web/src/config/types/entityList.ts](dc3-web/src/config/types/entityList.ts)
- [dc3-web/src/mock/handlers/core.ts](dc3-web/src/mock/handlers/core.ts)
- [dc3-web/src/mock/handlers/dictionary.ts](dc3-web/src/mock/handlers/dictionary.ts)
- [dc3-web/src/mock/seed/agentic.ts](dc3-web/src/mock/seed/agentic.ts)
- [dc3-web/src/store/index.ts](dc3-web/src/store/index.ts)
- [dc3-web/src/styles/shared-form-widths.scss](dc3-web/src/styles/shared-form-widths.scss)
- [dc3-web/src/views/device/Device.vue](dc3-web/src/views/device/Device.vue)
- [dc3-web/src/views/device/detail/DeviceDetail.vue](dc3-web/src/views/device/detail/DeviceDetail.vue)
- [dc3-web/src/views/device/edit/index.ts](dc3-web/src/views/device/edit/index.ts)
- [dc3-web/src/views/device/import/DeviceImportForm.vue](dc3-web/src/views/device/import/DeviceImportForm.vue)
- [dc3-web/src/views/driver/detail/DriverDetail.vue](dc3-web/src/views/driver/detail/DriverDetail.vue)
- [dc3-web/src/views/home/Home.vue](dc3-web/src/views/home/Home.vue)
- [dc3-web/src/views/login/style.scss](dc3-web/src/views/login/style.scss)
- [dc3-web/src/views/point/detail/PointDetail.vue](dc3-web/src/views/point/detail/PointDetail.vue)
- [dc3-web/src/views/point/value/card/PointValueCard.vue](dc3-web/src/views/point/value/card/PointValueCard.vue)
- [dc3-web/src/views/profile/detail/ProfileDetail.vue](dc3-web/src/views/profile/detail/ProfileDetail.vue)
- [dc3-web/src/views/settings/Settings.vue](dc3-web/src/views/settings/Settings.vue)
- [dc3-web/src/views/settings/alarm/Overview.vue](dc3-web/src/views/settings/alarm/Overview.vue)
- [dc3-web/src/views/settings/alarm/components/EventTable.vue](dc3-web/src/views/settings/alarm/components/EventTable.vue)
- [dc3-web/src/views/settings/api/apiConfig.ts](dc3-web/src/views/settings/api/apiConfig.ts)
- [dc3-web/src/views/settings/command/CommandHistory.vue](dc3-web/src/views/settings/command/CommandHistory.vue)
- [dc3-web/src/views/settings/components/SettingsSidebarMenu.vue](dc3-web/src/views/settings/components/SettingsSidebarMenu.vue)
- [dc3-web/src/views/settings/event/EventHistory.vue](dc3-web/src/views/settings/event/EventHistory.vue)
- [dc3-web/src/views/settings/group/groupConfig.ts](dc3-web/src/views/settings/group/groupConfig.ts)
- [dc3-web/src/views/settings/identityAudit/identityAuditConfig.ts](dc3-web/src/views/settings/identityAudit/identityAuditConfig.ts)
- [dc3-web/src/views/settings/label/labelConfig.ts](dc3-web/src/views/settings/label/labelConfig.ts)
- [dc3-web/src/views/settings/mcp/mcpClientConfig.ts](dc3-web/src/views/settings/mcp/mcpClientConfig.ts)
- [dc3-web/src/views/settings/mcp/mcpConnectionConfig.ts](dc3-web/src/views/settings/mcp/mcpConnectionConfig.ts)
- [dc3-web/src/views/settings/mcp/mcpToolConfig.ts](dc3-web/src/views/settings/mcp/mcpToolConfig.ts)
- [dc3-web/src/views/settings/mcpAudit/mcpAuditConfig.ts](dc3-web/src/views/settings/mcpAudit/mcpAuditConfig.ts)
- [dc3-web/src/views/settings/menu/menuConfig.ts](dc3-web/src/views/settings/menu/menuConfig.ts)
- [dc3-web/src/views/settings/principal/index.ts](dc3-web/src/views/settings/principal/index.ts)
- [dc3-web/src/views/settings/resource/resourceConfig.ts](dc3-web/src/views/settings/resource/resourceConfig.ts)
- [dc3-web/src/views/settings/role/roleConfig.ts](dc3-web/src/views/settings/role/roleConfig.ts)
- [dc3-web/src/views/settings/rolePrincipalBind/rolePrincipalBindConfig.ts](dc3-web/src/views/settings/rolePrincipalBind/rolePrincipalBindConfig.ts)
- [dc3-web/src/views/settings/tenantMembership/tenantMembershipConfig.ts](dc3-web/src/views/settings/tenantMembership/tenantMembershipConfig.ts)
- [dc3-web/src/views/settings/user/userConfig.ts](dc3-web/src/views/settings/user/userConfig.ts)
- [dc3-web/tests/api/__snapshots__/api-contracts.test.ts.snap](dc3-web/tests/api/__snapshots__/api-contracts.test.ts.snap)
- [dc3-web/tests/api/api-contracts.test.ts](dc3-web/tests/api/api-contracts.test.ts)

</details>



The IoT-DC3 frontend (`dc3-web`) is a Vue 3 Single Page Application (SPA) designed to provide a comprehensive management interface for IoT devices, drivers, profiles, and AI-driven operations. It employs a responsive, three-terminal design (Desktop, Tablet, Mobile) and utilizes a configuration-driven approach for entity management and settings.

## Core Management Views

The platform provides dedicated views for managing the lifecycle and configuration of IoT entities. These views typically follow a pattern of List -> Detail -> Edit.

### Device Management
The Device view handles the registration and monitoring of physical or virtual hardware.
*   **List View**: Displays device status (ONLINE, OFFLINE, FAULT) and basic metadata [dc3-web/src/mock/handlers/core.ts:74-81]().
*   **Edit/Matrix Interface**: A complex configuration interface that allows mapping driver-specific attributes to device instances. It uses a "Matrix" approach to manage `DriverInfo`, `PointInfo`, `CommandInfo`, and `EventInfo` [dc3-web/src/views/device/edit/index.ts:105-134]().
*   **Data Flow**: When editing a device, the UI fetches attributes by `driverId` and existing info by `deviceId`, merging them into a reactive matrix for bulk updates [dc3-web/src/views/device/edit/index.ts:33-55]().

### Driver and Profile Views
*   **Driver**: Primarily read-only in the UI as drivers are registered by the backend service. The UI provides status monitoring and attribute definitions [dc3-web/src/mock/handlers/core.ts:51-59]().
*   **Profile**: Acts as a template for devices. Profiles define the set of points, commands, and events that a device supports [dc3-web/src/mock/handlers/core.ts:96-101]().

### Point and Value Monitoring
*   **Point**: Defines the specific data metrics (e.g., temperature, humidity) for a profile [dc3-web/src/mock/handlers/core.ts:116-122]().
*   **Point Value**: Real-time data visualization is handled through components like `PointValueCard`, which display the latest ingested values from the `dc3-center-data` service.

## Reusable Components

The UI is built on a set of standardized, reusable components to ensure consistency across different entity types.

### ToolCard
The `ToolCard` is the standard header for list views, providing search filters, pagination, and action buttons (Add, Import, Export) [dc3-web/src/components/card/tool/ToolCard.vue:19-81]().
*   **Responsive Layout**: Automatically switches to a compact pager on mobile devices [dc3-web/src/components/card/tool/ToolCard.vue:134]().
*   **Grid System**: Uses a wrapping flex grid for filters to prevent horizontal overflow [dc3-web/src/components/card/tool/ToolCard.vue:180-198]().

### StatCard
Used in the Dashboard and Overview pages to display key performance indicators (KPIs) with sparkline trends and color-coded "tones" (blue, green, orange, purple, red) [dc3-web/src/views/home/Home.vue:134-147]().

### Logic Association Diagram: Entity Management
This diagram bridges the visual components to the underlying API and data structures.

Title: Entity Management Data Flow
```mermaid
graph TD
    subgraph "UI Component Space"
        TC["ToolCard (Search/Filter)"]
        DC["DeviceEdit Matrix"]
        IC["InfoCard (Detail Display)"]
    end

    subgraph "Code Entity Space"
        direction LR
        API_DEVICE["api/device.ts"]
        API_INFO["api/info.ts"]
        MOCK_CORE["mock/handlers/core.ts"]
        
        TC -- "calls listDevice" --> API_DEVICE
        DC -- "calls updatePointInfo" --> API_INFO
        API_DEVICE -- "intercepted by" --> MOCK_CORE
    end

    subgraph "Data Structures"
        DeviceRecord["DeviceRecord (id, name, driverId)"]
        PointInfo["PointInfo (deviceId, pointId, value)"]
    end

    MOCK_CORE --> DeviceRecord
    API_INFO --> PointInfo
```
Sources: [dc3-web/src/components/card/tool/ToolCard.vue:120-126](), [dc3-web/src/views/device/edit/index.ts:34-55](), [dc3-web/src/mock/handlers/core.ts:74-81]().

## Settings and RBAC

The Settings module is housed in a dedicated shell (`Settings.vue`) with a collapsible sidebar for desktop and a drawer for mobile [dc3-web/src/views/settings/Settings.vue:19-24]().

### RBAC (Role-Based Access Control)
The system uses a sophisticated configuration-driven RBAC UI:
*   **Role-Principal Binding**: Manages the relationship between roles and principals (Users or Service Accounts) [dc3-web/src/views/settings/rolePrincipalBind/rolePrincipalBindConfig.ts:25-48]().
*   **Tenant Membership**: Handles user association with tenants and their membership status (ACTIVE, SUSPENDED, INVITED) [dc3-web/src/views/settings/tenantMembership/tenantMembershipConfig.ts:24-60]().
*   **Resource Management**: A tree-based view for managing linkable resources like Drivers, Devices, and APIs [dc3-web/src/views/settings/resource/resourceConfig.ts:75-106]().

### MCP (Model Context Protocol)
The UI includes views for managing MCP connections, tools, and clients, enabling the AI agent to interact with system resources.
*   **Tool Management**: Lists available AI tools and their configurations [dc3-web/src/mock/seed/agentic.ts:19-20]().
*   **Audit Logs**: Tracks MCP tool calls and authentication events [dc3-web/src/mock/seed/agentic.ts:22-27]().

## AgenticAssistant Interface

The `AgenticAssistant.vue` component provides a floating chat interface for interacting with the `dc3-center-agentic` service [dc3-web/src/components/agentic/AgenticAssistant.vue:18-27]().

### Key Features
*   **Model Selection**: Allows users to switch between configured LLMs (e.g., GPT-4o, DeepSeek-V3) [dc3-web/src/components/agentic/AgenticAssistant.vue:62-75]().
*   **Capability Toggles**: Real-time switches for Reasoning, Stream, and Tool Calling capabilities [dc3-web/src/components/agentic/AgenticAssistant.vue:77-89]().
*   **Session Management**: History tracking with the ability to rename, delete, and switch between conversation sessions [dc3-web/src/components/agentic/AgenticAssistant.vue:141-167]().
*   **Data Integration**: The assistant can invoke MCP tools to query device status or historical data directly from the chat.

Title: Agentic Assistant Component Interaction
```mermaid
graph TD
    subgraph "AgenticAssistant.vue"
        UI_CHAT["Chat Window"]
        UI_MODELS["Model Selector"]
        UI_HISTORY["Session History"]
    end

    subgraph "State & Logic"
        Store["AgenticStore (Pinia)"]
        Prefs["handlePrefsChange()"]
        Session["handleNewSession()"]
    end

    subgraph "Backend/Mock Service"
        Provider["AgenticProvider (OpenAI/Claude)"]
        ModelCfg["AgenticModelConfig"]
    end

    UI_CHAT -- "messages" --> Store
    UI_MODELS -- "update selectedModel" --> Store
    Store -- "fetches" --> ModelCfg
    ModelCfg -- "links to" --> Provider
    UI_HISTORY -- "select:id" --> Session
```
Sources: [dc3-web/src/components/agentic/AgenticAssistant.vue:30-58](), [dc3-web/src/components/agentic/AgenticAssistant.vue:62-75](), [dc3-web/src/mock/seed/agentic.ts:40-73](), [dc3-web/src/mock/seed/agentic.ts:104-161]().

## Event and Alarm Overview

The `Overview.vue` in the alarm settings provides a diagnostic dashboard for system health [dc3-web/src/views/settings/alarm/Overview.vue:19-23]().
*   **Quick Actions**: Deep-links to unconfirmed alarms for Devices, Drivers, and Points [dc3-web/src/views/settings/alarm/Overview.vue:27-106]().
*   **Diagnostic Tabs**:
    *   **Situation**: Real-time trend charts and activity heatmaps [dc3-web/src/views/settings/alarm/Overview.vue:125-141]().
    *   **Noise**: Analysis of flapping sources and alert correlations [dc3-web/src/views/settings/alarm/Overview.vue:143-151]().
    *   **Availability**: SLA monitoring and uptime statistics [dc3-web/src/views/settings/alarm/Overview.vue:153-154]().

Sources:
- `dc3-web/src/views/device/edit/index.ts`
- `dc3-web/src/mock/handlers/core.ts`
- `dc3-web/src/components/card/tool/ToolCard.vue`
- `dc3-web/src/views/settings/Settings.vue`
- `dc3-web/src/views/settings/rolePrincipalBind/rolePrincipalBindConfig.ts`
- `dc3-web/src/views/settings/tenantMembership/tenantMembershipConfig.ts`
- `dc3-web/src/views/settings/resource/resourceConfig.ts`
- `dc3-web/src/components/agentic/AgenticAssistant.vue`
- `dc3-web/src/mock/seed/agentic.ts`
- `dc3-web/src/views/settings/alarm/Overview.vue`
- `dc3-web/src/views/home/Home.vue`

---

# Page: Development and CI/CD

# Development and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/codeql/codeql-config.yml](.github/codeql/codeql-config.yml)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/ci-backend.yml](.github/workflows/ci-backend.yml)
- [.github/workflows/ci-web.yml](.github/workflows/ci-web.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/deploy-ghpages.yml](.github/workflows/deploy-ghpages.yml)
- [.github/workflows/docker-ci.yml](.github/workflows/docker-ci.yml)
- [.github/workflows/e2e.yml](.github/workflows/e2e.yml)
- [.github/workflows/security.yml](.github/workflows/security.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.gitignore](.gitignore)
- [dc3-common/dc3-common-test/src/main/java/io/github/pnoker/test/containers/MqttContainer.java](dc3-common/dc3-common-test/src/main/java/io/github/pnoker/test/containers/MqttContainer.java)
- [dc3-common/dc3-common-test/src/main/java/io/github/pnoker/test/containers/PgTimescaleContainer.java](dc3-common/dc3-common-test/src/main/java/io/github/pnoker/test/containers/PgTimescaleContainer.java)
- [dc3-common/dc3-common-test/src/main/java/io/github/pnoker/test/containers/RabbitContainer.java](dc3-common/dc3-common-test/src/main/java/io/github/pnoker/test/containers/RabbitContainer.java)
- [dc3-coverage/pom.xml](dc3-coverage/pom.xml)
- [dc3-e2e/pom.xml](dc3-e2e/pom.xml)
- [dc3-e2e/src/test/java/io/github/pnoker/e2e/HarnessSmokeIT.java](dc3-e2e/src/test/java/io/github/pnoker/e2e/HarnessSmokeIT.java)
- [dc3-e2e/src/test/java/io/github/pnoker/e2e/MqttVendorNeutralityIT.java](dc3-e2e/src/test/java/io/github/pnoker/e2e/MqttVendorNeutralityIT.java)
- [dc3-e2e/src/test/java/io/github/pnoker/e2e/PostgresHypertableIT.java](dc3-e2e/src/test/java/io/github/pnoker/e2e/PostgresHypertableIT.java)
- [dc3-e2e/src/test/java/io/github/pnoker/e2e/RabbitDeliveryIT.java](dc3-e2e/src/test/java/io/github/pnoker/e2e/RabbitDeliveryIT.java)
- [dc3-e2e/src/test/java/io/github/pnoker/e2e/RestAssuredHarnessIT.java](dc3-e2e/src/test/java/io/github/pnoker/e2e/RestAssuredHarnessIT.java)
- [dc3-e2e/src/test/java/io/github/pnoker/e2e/harness/BaseE2eIT.java](dc3-e2e/src/test/java/io/github/pnoker/e2e/harness/BaseE2eIT.java)
- [dc3-e2e/src/test/java/io/github/pnoker/e2e/harness/E2eStack.java](dc3-e2e/src/test/java/io/github/pnoker/e2e/harness/E2eStack.java)
- [dc3-web/public/CNAME](dc3-web/public/CNAME)
- [dc3-web/src/mock/handlers/fallback.ts](dc3-web/src/mock/handlers/fallback.ts)
- [dc3/bin/check_documentation.py](dc3/bin/check_documentation.py)
- [dc3/bin/tag.sh](dc3/bin/tag.sh)
- [docs/mq-brokers.md](docs/mq-brokers.md)

</details>



This page provides an overview of the development lifecycle, automation pipelines, and quality assurance strategies used in the IoT-DC3 platform. The project utilizes a comprehensive GitHub Actions suite to manage multi-module builds, security scanning, and containerized deployments.

## Development Workflow

The development process follows a standardized microservice pattern using Java 21 and Maven for the backend, and Vue 3 with pnpm for the frontend.

### Build and Compilation
The backend is a multi-module Maven project. The primary build artifact for each service is an executable JAR file [pom.xml:1-26](). 
- **Backend Compilation**: Managed via standard Maven phases. The CI validates compilation and Javadoc integrity [ .github/workflows/ci-backend.yml:46-58]().
- **Frontend Build**: Uses Vite for bundling the `dc3-web` application [ .github/workflows/ci-web.yml:75-76]().

### Release Tagging
Releases are initiated by creating a git tag matching the version defined in the root `pom.xml`. A helper script, `dc3/bin/tag.sh`, automates this by verifying a clean working tree on the `main` branch before pushing the tag to origin [dc3/bin/tag.sh:35-76]().

## CI/CD Pipelines

The platform uses GitHub Actions to enforce quality gates and automate artifact delivery.

### Automated Workflows
*   **Backend CI**: Triggered on pushes to `develop` and `main` (excluding frontend paths). It audits controller permissions, validates database schemas, and runs the Java compilation [ .github/workflows/ci-backend.yml:3-50]().
*   **Web CI**: Validates the `dc3-web` module, including linting, type checking, and unit testing with coverage [ .github/workflows/ci-web.yml:63-74]().
*   **Docker CI**: Triggered by version tags (e.g., `v2026.5.22`). It performs a multi-platform build (linux/amd64, linux/arm64) using BuildKit and pushes images to DockerHub and Aliyun Registry [ .github/workflows/docker-ci.yml:1-179]().
*   **Security Scanning**: 
    *   **CodeQL**: Performs static analysis for security vulnerabilities in Java and TypeScript [ .github/workflows/codeql.yml:1-70]().
    *   **Dependency Review**: Scans Pull Requests for vulnerable third-party libraries [ .github/workflows/security.yml:20-36]().
    *   **Scorecard**: Assesses the repository against OSSF security best practices [ .github/workflows/security.yml:37-63]().

For details, see [CI/CD Pipelines](#9.1).

### CI to Code Entity Mapping

The following diagram illustrates how GitHub Actions interact with specific codebase validation scripts and build tools.

**CI Validation Map**
```mermaid
graph TD
    subgraph "GitHub Actions Workflow"
        [ci-backend.yml] --> [Audit_Step]
        [ci-backend.yml] --> [Doc_Check_Step]
        [docker-ci.yml] --> [Build_Step]
    end

    subgraph "Codebase Scripts & Tools"
        [Audit_Step] -- "executes" --> [audit_controller_permissions.py]
        [Doc_Check_Step] -- "executes" --> [check_documentation.py]
        [Build_Step] -- "targets" --> [Dockerfile]
        [Dockerfile] -- "binary" --> [dc3-gateway.jar]
        [Dockerfile] -- "binary" --> [dc3-center-auth.jar]
    end
```
**Sources:** [ .github/workflows/ci-backend.yml:37-45](), [ .github/workflows/docker-ci.yml:103-146](), [dc3/bin/check_documentation.py]()

## Testing Strategy

IoT-DC3 employs a three-tier testing hierarchy to ensure platform stability across its pluggable infrastructure.

### Test Tiers
1.  **Unit Tests**: Focused on isolated logic, skipping integration requirements [ .github/workflows/test.yml:19-39]().
2.  **Integration Tests**: Utilizes **Testcontainers** to spin up real instances of PostgreSQL, RabbitMQ, and MQTT brokers during the Maven `verify` phase [ .github/workflows/test.yml:58-85]().
3.  **End-to-End (E2E) Tests**: A dedicated module (`dc3-e2e`) that boots the full infrastructure stack and uses **RestAssured** to validate high-level API flows [dc3-e2e/pom.xml:31-37]().

### Coverage and TCKs
*   **Coverage Aggregation**: The `dc3-coverage` module uses JaCoCo to merge execution data from all microservices into a single report, enforcing a minimum line coverage gate (currently ~24%) [dc3-coverage/pom.xml:31-48]().
*   **Technology Compatibility Kits (TCK)**: Infrastructure abstractions for MQ [docs/mq-brokers.md:37-40]() and TSDB include TCK suites. These ensure that any new adapter (e.g., Kafka or Pulsar) satisfies the platform's behavioral requirements.

For details, see [Testing Strategy](#9.2).

### Testing Logic to Infrastructure Mapping

This diagram shows how the test harness maps to specific infrastructure containers defined in the `dc3-common-test` utility.

**Infrastructure Test Mapping**
```mermaid
graph LR
    subgraph "Test Harness"
        [BaseE2eIT]
        [MqttVendorNeutralityIT]
        [PostgresHypertableIT]
    end

    subgraph "Testcontainers Helpers"
        [RabbitContainer]
        [MqttContainer]
        [PgTimescaleContainer]
    end

    [BaseE2eIT] -- "uses" --> [RabbitContainer]
    [MqttVendorNeutralityIT] -- "uses" --> [MqttContainer]
    [PostgresHypertableIT] -- "uses" --> [PgTimescaleContainer]
```
**Sources:** [dc3-e2e/src/test/java/io/github/pnoker/e2e/harness/BaseE2eIT.java](), [dc3-common/dc3-common-test/src/main/java/io/github/pnoker/test/containers/PgTimescaleContainer.java](), [dc3-e2e/src/test/java/io/github/pnoker/e2e/MqttVendorNeutralityIT.java]()

## Tooling

| Tool | Purpose | Configuration |
| :--- | :--- | :--- |
| **Maven** | Backend build and dependency management | `pom.xml` |
| **pnpm** | Frontend package management | `dc3-web/pnpm-lock.yaml` |
| **Testcontainers** | Ephemeral infrastructure for integration testing | `dc3-common-test` |
| **BuildKit** | Multi-platform Docker builds with caching | `Dockerfile`, `docker-ci.yml` |
| **CheckDocumentation** | Enforces sync between code and wiki docs | `dc3/bin/check_documentation.py` |

**Sources:** [ .github/workflows/docker-ci.yml:85-87](), [ .github/workflows/ci-web.yml:48-52](), [dc3-coverage/pom.xml:18-36]()

---

# Page: CI/CD Pipelines

# CI/CD Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/ISSUE_TEMPLATE/bug-report.md](.github/ISSUE_TEMPLATE/bug-report.md)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature-request.md](.github/ISSUE_TEMPLATE/feature-request.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/brand/gen-banners.mjs](.github/brand/gen-banners.mjs)
- [.github/brand/svg/banner.en.svg](.github/brand/svg/banner.en.svg)
- [.github/brand/svg/banner.es.svg](.github/brand/svg/banner.es.svg)
- [.github/brand/svg/banner.ja.svg](.github/brand/svg/banner.ja.svg)
- [.github/brand/svg/banner.ko.svg](.github/brand/svg/banner.ko.svg)
- [.github/brand/svg/banner.ru.svg](.github/brand/svg/banner.ru.svg)
- [.github/brand/svg/banner.template.svg](.github/brand/svg/banner.template.svg)
- [.github/brand/svg/banner.vi.svg](.github/brand/svg/banner.vi.svg)
- [.github/brand/svg/banner.zh.svg](.github/brand/svg/banner.zh.svg)
- [.github/brand/svg/social-preview.svg](.github/brand/svg/social-preview.svg)
- [.github/codeql/codeql-config.yml](.github/codeql/codeql-config.yml)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/ci-backend.yml](.github/workflows/ci-backend.yml)
- [.github/workflows/ci-web.yml](.github/workflows/ci-web.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/deploy-ghpages.yml](.github/workflows/deploy-ghpages.yml)
- [.github/workflows/docker-ci.yml](.github/workflows/docker-ci.yml)
- [.github/workflows/e2e.yml](.github/workflows/e2e.yml)
- [.github/workflows/security.yml](.github/workflows/security.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.gitignore](.gitignore)
- [dc3-web/public/CNAME](dc3-web/public/CNAME)
- [dc3-web/src/mock/handlers/fallback.ts](dc3-web/src/mock/handlers/fallback.ts)
- [dc3/bin/check_documentation.py](dc3/bin/check_documentation.py)
- [dc3/bin/tag.sh](dc3/bin/tag.sh)

</details>



The IoT-DC3 platform utilizes GitHub Actions to automate the integration, testing, security analysis, and deployment of its microservices and web frontend. The pipeline is designed to enforce strict documentation standards, verify cross-platform Docker builds, and ensure code quality through automated test suites.

## Pipeline Overview

The CI/CD architecture is divided into three primary functional areas:
1.  **Verification (CI):** Runs on every Pull Request and push to `develop`/`main` to ensure code compiles and tests pass.
2.  **Security (DevSecOps):** Performs static analysis (SAST) and dependency auditing.
3.  **Release (CD):** Handles version tagging and publishing multi-arch Docker images to DockerHub and Aliyun.

### Workflow Orchestration Data Flow

The following diagram illustrates how different GitHub Actions workflows interact during a code submission.

**Diagram: CI Workflow Interaction**
```mermaid
graph TD
    subgraph "Triggers"
        PR["Pull Request"]
        PUSH["Push to develop/main"]
        TAG["v* Tag Push"]
    end

    subgraph "Verification Layer"
        BCI["Backend CI"]
        WCI["Web CI"]
        TEST["Test Workflow"]
        E2E["E2E Suite"]
    end

    subgraph "Security Layer"
        CQL["CodeQL Advanced"]
        SEC["Security (Scorecard/Dep)"]
    end

    subgraph "Release Layer"
        DCI["Docker CI"]
    end

    PR --> BCI
    PR --> WCI
    PR --> E2E
    PR --> CQL
    PR --> SEC

    PUSH --> BCI
    PUSH --> WCI
    PUSH --> CQL
    
    TAG --> DCI
    DCI --> TEST
    DCI --> WCI
    DCI --> BCI
```
**Sources:** [ .github/workflows/ci-backend.yml:3-13 ](), [ .github/workflows/ci-web.yml:3-25 ](), [ .github/workflows/docker-ci.yml:3-9 ](), [ .github/workflows/codeql.yml:3-9 ]().

---

## Backend CI and Verification

The `Backend CI` workflow ([.github/workflows/ci-backend.yml]()) and `Test` workflow ([.github/workflows/test.yml]()) form the core of the Java verification process.

### Documentation and Scripted Audits
Before compilation, the pipeline executes several Python scripts to enforce repository standards:
*   **Documentation Check:** `python3 dc3/bin/check_documentation.py` ensures that documentation files exist and meet project requirements [[.github/workflows/ci-backend.yml:44-44]]().
*   **Permission Audit:** `python3 dc3/bin/audit_controller_permissions.py` verifies that REST controllers have appropriate security annotations [[.github/workflows/ci-backend.yml:38-38]]().
*   **DB Schema Validation:** `python3 dc3/bin/check_postgres_init.py` ensures SQL initialization scripts are valid [[.github/workflows/ci-backend.yml:41-41]]().

### Testing Strategy
The `Test` workflow implements a three-tier testing approach:
1.  **Unit Tests:** Executed via `mvn test` with `-Dskip.integration.tests=true` [[.github/workflows/test.yml:35-38]]().
2.  **Integration Tests:** Utilizes Testcontainers for real service dependencies, executed via `mvn verify` with `-Dskip.unit.tests=true` [[.github/workflows/test.yml:79-84]]().
3.  **Aggregated Coverage:** The `dc3-coverage` module aggregates `jacoco.exec` (unit) and `jacoco-it.exec` (integration) files to generate a unified report [[.github/workflows/test.yml:135-139]]().

**Sources:** [ .github/workflows/ci-backend.yml:22-58 ](), [ .github/workflows/test.yml:1-148 ]().

---

## Web CI (dc3-web)

The `Web CI` workflow handles the Vue 3 frontend quality gates. It uses `pnpm` for package management and Node 22 for the runtime environment [[.github/workflows/ci-web.yml:48-58]]().

### Quality Gates
| Step | Command | Purpose |
| :--- | :--- | :--- |
| **Lint** | `pnpm run lint:check` | Enforces ESLint/Prettier rules [[.github/workflows/ci-web.yml:63-64]](). |
| **Type Check** | `pnpm run check` | Runs `vue-tsc` to verify TypeScript types [[.github/workflows/ci-web.yml:66-67]](). |
| **Guardrails** | `pnpm run test:guard` | Custom sanity checks for frontend code [[.github/workflows/ci-web.yml:69-70]](). |
| **Unit/IT** | `pnpm run test:ci` | Vitest suite with coverage reporting [[.github/workflows/ci-web.yml:72-73]](). |
| **E2E** | `pnpm run test:e2e` | Playwright tests against a target URL [[.github/workflows/ci-web.yml:107-108]](). |

**Sources:** [ .github/workflows/ci-web.yml:34-123 ]().

---

## Docker Release Pipeline

The `Docker Images` workflow ([.github/workflows/docker-ci.yml]()) is the primary release vehicle. It is triggered by tags matching `v*` [[.github/workflows/docker-ci.yml:3-6]]().

### Multi-Arch Build Process
The pipeline uses `docker buildx` to build images for both `linux/amd64` and `linux/arm64` platforms [[.github/workflows/docker-ci.yml:170-170]](). 

**Key Implementation Details:**
*   **Shared Builder Stage:** The workflow uses a root-level `Dockerfile` with a shared `builder` stage. BuildKit caches this stage using `type=gha` to ensure that the `mvn package` step runs once and is reused across all 30+ microservice images [[.github/workflows/docker-ci.yml:164-178]]().
*   **Registry Targets:** Images are simultaneously pushed to DockerHub (`pnoker/`) and Aliyun (`registry.cn-beijing.aliyuncs.com/dc3/`) [[.github/workflows/docker-ci.yml:20-21]]().
*   **Tagging Strategy:** Each image receives three tags: `latest`, the major.minor series (e.g., `2024.1`), and the full version (e.g., `2024.1.0`) [[.github/workflows/docker-ci.yml:153-160]]().

### Release Identity Validation
The `validate` job ensures that the Git tag matches the version defined in the root `pom.xml`. If the tag is `v2024.1.0` but the `pom.xml` version is `2024.2.0`, the build fails to prevent inconsistent releases [[.github/workflows/docker-ci.yml:35-60]]().

**Sources:** [ .github/workflows/docker-ci.yml:1-180 ]().

---

## Security Scanning

Security is enforced through two primary workflows:

### CodeQL Advanced
Performs deep static analysis for Java, JavaScript/TypeScript, and GitHub Actions workflows [[.github/workflows/codeql.yml:30-38]]().
*   **Java Analysis:** Requires a manual build step (`mvn compile`) to allow CodeQL to observe the build process [[.github/workflows/codeql.yml:60-64]]().
*   **Schedule:** Runs weekly in addition to PR triggers to catch new vulnerabilities in existing code [[.github/workflows/codeql.yml:8-9]]().

### Security Workflow
*   **Dependency Review:** Scans PRs for new dependencies with known vulnerabilities (severity `high` or above) [[.github/workflows/security.yml:20-36]]().
*   **OSSF Scorecard:** Evaluates the repository against Open Source Security Foundation best practices [[.github/workflows/security.yml:37-63]]().

**Sources:** [ .github/workflows/codeql.yml:1-70 ](), [ .github/workflows/security.yml:1-63 ]().

---

## Release Tooling

### Tagging Script
The `dc3/bin/tag.sh` script is the entry point for creating a release. It performs the following safety checks before pushing a tag:
1.  Ensures the current branch is `main` [[dc3/bin/tag.sh:36-39]]().
2.  Verifies a clean working tree [[dc3/bin/tag.sh:41-44]]().
3.  Ensures local `main` matches `origin/main` [[dc3/bin/tag.sh:49-52]]().
4.  Extracts the version from `pom.xml` and checks for semantic versioning format [[dc3/bin/tag.sh:54-58]]().
5.  Checks if the tag already exists locally or on the remote [[dc3/bin/tag.sh:61-69]]().

**Sources:** [ dc3/bin/tag.sh:1-77 ]().

---

## Entity Mapping

The following diagram maps CI/CD concepts to the specific scripts and workflows in the codebase.

**Diagram: CI/CD Entity Mapping**
```mermaid
graph LR
    subgraph "Logic & Scripts"
        TGS["tag.sh"]
        DCP["check_documentation.py"]
        ACP["audit_controller_permissions.py"]
        CPI["check_postgres_init.py"]
    end

    subgraph "GitHub Workflows"
        BCI_W["ci-backend.yml"]
        WCI_W["ci-web.yml"]
        DCI_W["docker-ci.yml"]
        TST_W["test.yml"]
    end

    TGS -- "Triggers" --> DCI_W
    DCP -- "Used by" --> BCI_W
    DCP -- "Used by" --> WCI_W
    ACP -- "Used by" --> BCI_W
    CPI -- "Used by" --> BCI_W
    TST_W -- "Called by" --> DCI_W
```
**Sources:** [ .github/workflows/ci-backend.yml:38-44 ](), [ .github/workflows/docker-ci.yml:62-62 ](), [ dc3/bin/tag.sh:76-76 ]().

---

# Page: Testing Strategy

# Testing Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dc3-common/dc3-common-auth/src/test/java/io/github/pnoker/common/auth/service/impl/TenantServiceImplTest.java](dc3-common/dc3-common-auth/src/test/java/io/github/pnoker/common/auth/service/impl/TenantServiceImplTest.java)
- [dc3-common/dc3-common-driver/src/test/java/io/github/pnoker/common/driver/service/impl/DriverReadServiceImplTest.java](dc3-common/dc3-common-driver/src/test/java/io/github/pnoker/common/driver/service/impl/DriverReadServiceImplTest.java)
- [dc3-common/dc3-common-driver/src/test/java/io/github/pnoker/common/driver/service/impl/DriverRegisterServiceImplTest.java](dc3-common/dc3-common-driver/src/test/java/io/github/pnoker/common/driver/service/impl/DriverRegisterServiceImplTest.java)
- [dc3-common/dc3-common-driver/src/test/java/io/github/pnoker/common/driver/service/impl/DriverScheduleServiceImplTest.java](dc3-common/dc3-common-driver/src/test/java/io/github/pnoker/common/driver/service/impl/DriverScheduleServiceImplTest.java)
- [dc3-common/dc3-common-driver/src/test/java/io/github/pnoker/common/driver/service/impl/DriverSenderServiceImplTest.java](dc3-common/dc3-common-driver/src/test/java/io/github/pnoker/common/driver/service/impl/DriverSenderServiceImplTest.java)
- [dc3-common/dc3-common-driver/src/test/java/io/github/pnoker/common/driver/service/impl/DriverWriteServiceImplTest.java](dc3-common/dc3-common-driver/src/test/java/io/github/pnoker/common/driver/service/impl/DriverWriteServiceImplTest.java)
- [dc3-common/dc3-common-facade/dc3-common-facade-local-auth/src/test/java/io/github/pnoker/common/facade/local/TenantLocalFacadeTest.java](dc3-common/dc3-common-facade/dc3-common-facade-local-auth/src/test/java/io/github/pnoker/common/facade/local/TenantLocalFacadeTest.java)
- [dc3-common/dc3-common-facade/dc3-common-facade-local-auth/src/test/java/io/github/pnoker/common/facade/local/UserLocalFacadeTest.java](dc3-common/dc3-common-facade/dc3-common-facade-local-auth/src/test/java/io/github/pnoker/common/facade/local/UserLocalFacadeTest.java)
- [dc3-common/dc3-common-facade/dc3-common-facade-local-manager/src/test/java/io/github/pnoker/common/facade/local/DeviceLocalFacadeTest.java](dc3-common/dc3-common-facade/dc3-common-facade-local-manager/src/test/java/io/github/pnoker/common/facade/local/DeviceLocalFacadeTest.java)
- [dc3-common/dc3-common-facade/dc3-common-facade-local-manager/src/test/java/io/github/pnoker/common/facade/local/DriverLocalFacadeTest.java](dc3-common/dc3-common-facade/dc3-common-facade-local-manager/src/test/java/io/github/pnoker/common/facade/local/DriverLocalFacadeTest.java)
- [dc3-common/dc3-common-facade/dc3-common-facade-local-manager/src/test/java/io/github/pnoker/common/facade/local/PointLocalFacadeTest.java](dc3-common/dc3-common-facade/dc3-common-facade-local-manager/src/test/java/io/github/pnoker/common/facade/local/PointLocalFacadeTest.java)
- [dc3-common/dc3-common-manager/src/test/java/io/github/pnoker/common/manager/biz/impl/DictionaryForManagerServiceImplTest.java](dc3-common/dc3-common-manager/src/test/java/io/github/pnoker/common/manager/biz/impl/DictionaryForManagerServiceImplTest.java)
- [dc3-common/dc3-common-manager/src/test/java/io/github/pnoker/common/manager/biz/impl/DriverRegisterServiceImplTest.java](dc3-common/dc3-common-manager/src/test/java/io/github/pnoker/common/manager/biz/impl/DriverRegisterServiceImplTest.java)
- [dc3-common/dc3-common-manager/src/test/java/io/github/pnoker/common/manager/controller/DriverControllerTest.java](dc3-common/dc3-common-manager/src/test/java/io/github/pnoker/common/manager/controller/DriverControllerTest.java)
- [dc3-common/dc3-common-manager/src/test/java/io/github/pnoker/common/manager/grpc/server/ManagerDriverServerTest.java](dc3-common/dc3-common-manager/src/test/java/io/github/pnoker/common/manager/grpc/server/ManagerDriverServerTest.java)
- [dc3-common/dc3-common-manager/src/test/java/io/github/pnoker/common/manager/service/impl/DeviceServiceImplTest.java](dc3-common/dc3-common-manager/src/test/java/io/github/pnoker/common/manager/service/impl/DeviceServiceImplTest.java)
- [dc3-common/dc3-common-manager/src/test/java/io/github/pnoker/common/manager/service/impl/DriverAttributeServiceImplTest.java](dc3-common/dc3-common-manager/src/test/java/io/github/pnoker/common/manager/service/impl/DriverAttributeServiceImplTest.java)
- [dc3-common/dc3-common-manager/src/test/java/io/github/pnoker/common/manager/service/impl/DriverServiceImplTest.java](dc3-common/dc3-common-manager/src/test/java/io/github/pnoker/common/manager/service/impl/DriverServiceImplTest.java)
- [dc3-common/dc3-common-manager/src/test/java/io/github/pnoker/common/manager/service/impl/PointAttributeServiceImplTest.java](dc3-common/dc3-common-manager/src/test/java/io/github/pnoker/common/manager/service/impl/PointAttributeServiceImplTest.java)
- [dc3-common/dc3-common-manager/src/test/java/io/github/pnoker/common/manager/service/impl/PointServiceImplTest.java](dc3-common/dc3-common-manager/src/test/java/io/github/pnoker/common/manager/service/impl/PointServiceImplTest.java)
- [dc3-common/dc3-common-manager/src/test/java/io/github/pnoker/common/manager/service/impl/ProfileServiceImplTest.java](dc3-common/dc3-common-manager/src/test/java/io/github/pnoker/common/manager/service/impl/ProfileServiceImplTest.java)
- [dc3-common/dc3-common-test/src/main/java/io/github/pnoker/test/containers/MqttContainer.java](dc3-common/dc3-common-test/src/main/java/io/github/pnoker/test/containers/MqttContainer.java)
- [dc3-common/dc3-common-test/src/main/java/io/github/pnoker/test/containers/PgTimescaleContainer.java](dc3-common/dc3-common-test/src/main/java/io/github/pnoker/test/containers/PgTimescaleContainer.java)
- [dc3-common/dc3-common-test/src/main/java/io/github/pnoker/test/containers/RabbitContainer.java](dc3-common/dc3-common-test/src/main/java/io/github/pnoker/test/containers/RabbitContainer.java)
- [dc3-coverage/pom.xml](dc3-coverage/pom.xml)
- [dc3-driver/dc3-driver-coap/src/test/java/io/github/pnoker/driver/service/impl/CoapDriverCustomServiceImplTest.java](dc3-driver/dc3-driver-coap/src/test/java/io/github/pnoker/driver/service/impl/CoapDriverCustomServiceImplTest.java)
- [dc3-driver/dc3-driver-listening-virtual/src/test/java/io/github/pnoker/driver/service/impl/ListeningVirtualDriverCustomServiceImplTest.java](dc3-driver/dc3-driver-listening-virtual/src/test/java/io/github/pnoker/driver/service/impl/ListeningVirtualDriverCustomServiceImplTest.java)
- [dc3-driver/dc3-driver-modbus-tcp/src/test/java/io/github/pnoker/driver/service/impl/ModbusTcpDriverCustomServiceImplTest.java](dc3-driver/dc3-driver-modbus-tcp/src/test/java/io/github/pnoker/driver/service/impl/ModbusTcpDriverCustomServiceImplTest.java)
- [dc3-driver/dc3-driver-mqtt/src/test/java/io/github/pnoker/driver/mqtt/service/impl/MqttReceiveServiceImplTest.java](dc3-driver/dc3-driver-mqtt/src/test/java/io/github/pnoker/driver/mqtt/service/impl/MqttReceiveServiceImplTest.java)
- [dc3-driver/dc3-driver-mqtt/src/test/java/io/github/pnoker/driver/service/impl/MqttDriverCustomServiceImplTest.java](dc3-driver/dc3-driver-mqtt/src/test/java/io/github/pnoker/driver/service/impl/MqttDriverCustomServiceImplTest.java)
- [dc3-driver/dc3-driver-opc-da/src/test/java/io/github/pnoker/driver/service/impl/OpcDaDriverCustomServiceImplTest.java](dc3-driver/dc3-driver-opc-da/src/test/java/io/github/pnoker/driver/service/impl/OpcDaDriverCustomServiceImplTest.java)
- [dc3-driver/dc3-driver-plcs7/src/test/java/io/github/pnoker/driver/service/impl/PlcS7DriverCustomServiceImplTest.java](dc3-driver/dc3-driver-plcs7/src/test/java/io/github/pnoker/driver/service/impl/PlcS7DriverCustomServiceImplTest.java)
- [dc3-driver/dc3-driver-virtual/src/test/java/io/github/pnoker/driver/service/impl/VirtualDriverCustomServiceImplTest.java](dc3-driver/dc3-driver-virtual/src/test/java/io/github/pnoker/driver/service/impl/VirtualDriverCustomServiceImplTest.java)
- [dc3-e2e/pom.xml](dc3-e2e/pom.xml)
- [dc3-e2e/src/test/java/io/github/pnoker/e2e/HarnessSmokeIT.java](dc3-e2e/src/test/java/io/github/pnoker/e2e/HarnessSmokeIT.java)
- [dc3-e2e/src/test/java/io/github/pnoker/e2e/MqttVendorNeutralityIT.java](dc3-e2e/src/test/java/io/github/pnoker/e2e/MqttVendorNeutralityIT.java)
- [dc3-e2e/src/test/java/io/github/pnoker/e2e/PostgresHypertableIT.java](dc3-e2e/src/test/java/io/github/pnoker/e2e/PostgresHypertableIT.java)
- [dc3-e2e/src/test/java/io/github/pnoker/e2e/RabbitDeliveryIT.java](dc3-e2e/src/test/java/io/github/pnoker/e2e/RabbitDeliveryIT.java)
- [dc3-e2e/src/test/java/io/github/pnoker/e2e/RestAssuredHarnessIT.java](dc3-e2e/src/test/java/io/github/pnoker/e2e/RestAssuredHarnessIT.java)
- [dc3-e2e/src/test/java/io/github/pnoker/e2e/harness/BaseE2eIT.java](dc3-e2e/src/test/java/io/github/pnoker/e2e/harness/BaseE2eIT.java)
- [dc3-e2e/src/test/java/io/github/pnoker/e2e/harness/E2eStack.java](dc3-e2e/src/test/java/io/github/pnoker/e2e/harness/E2eStack.java)
- [docs/mq-brokers.md](docs/mq-brokers.md)

</details>



The IoT-DC3 platform employs a rigorous three-tier testing strategy designed to ensure reliability across its microservice architecture, pluggable infrastructure, and diverse protocol drivers. This strategy spans from localized unit logic to full-stack infrastructure-backed scenarios.

## 1. Three-Tier Testing Approach

IoT-DC3 categorizes tests into three distinct levels to balance execution speed with system fidelity.

### 1.1. Unit Tests
Unit tests focus on individual components, mocking external dependencies using **Mockito** and **AssertJ**. These tests are mandatory for all `dc3-common` logic and center service implementations.

*   **Service Layer Tests:** Validate business logic, tenant isolation, and exception handling (e.g., `ProfileServiceImplTest` [dc3-common/dc3-common-manager/src/test/java/io/github/pnoker/common/manager/service/impl/ProfileServiceImplTest.java:55-195]()).
*   **Facade Tests:** Ensure the `TenantContextHolder` is correctly managed during local facade calls to prevent cross-tenant data leaks [dc3-common/dc3-common-facade/dc3-common-facade-local-manager/src/test/java/io/github/pnoker/common/facade/local/DriverLocalFacadeTest.java:72-105]().
*   **Reactive Controller Tests:** Use `StepVerifier` to exercise WebFlux endpoints with manual security context injection [dc3-common/dc3-common-manager/src/test/java/io/github/pnoker/common/manager/controller/DriverControllerTest.java:50-100]().
*   **gRPC Server Tests:** Utilize `InProcessServerBuilder` to test protobuf-based service implementations without requiring network overhead [dc3-common/dc3-common-manager/src/test/java/io/github/pnoker/common/manager/grpc/server/ManagerDriverServerTest.java:65-83]().

### 1.2. Integration Tests (Testcontainers)
Integration tests verify the interaction between the application and its external dependencies (Databases, MQ) using **Testcontainers**.

*   **Shared Containers:** The `dc3-common-test` module provides reusable container definitions for PostgreSQL/TimescaleDB, RabbitMQ, and MQTT [dc3-e2e/pom.xml:47-51]().
*   **Infrastructure Verification:** Tests like `PostgresHypertableIT` ensure that the specialized database extensions required by the platform are correctly configured in the environment.

### 1.3. End-to-End (E2E) Tests
The `dc3-e2e` module contains a full-stack harness that boots production-aligned containers to validate user flows and cross-service communication [dc3-e2e/pom.xml:32-37]().

*   **RestAssured:** Used for HTTP assertions against the gateway and center services [dc3-e2e/pom.xml:65-69]().
*   **Harness Stack:** The `E2eStack` class orchestrates the lifecycle of PostgreSQL and RabbitMQ for the test suite.

### Code-to-Entity Mapping: Testing Harness
This diagram shows how testing utilities in the code relate to the infrastructure they validate.

```mermaid
graph TD
    subgraph "Testing Entities (Code)"
        TCK["TCK Suites (dc3-mq-tck / dc3-tsdb-tck)"]
        Harness["dc3-e2e Harness"]
        StepV["StepVerifier (Reactive Tests)"]
    end

    subgraph "System Components"
        MQ["BrokerAdapter (dc3-mq-core)"]
        TSDB["TsdbStore (dc3-tsdb-core)"]
        CTRL["Reactive Controllers"]
    end

    TCK -- "Validates SPI" --> MQ
    TCK -- "Validates SPI" --> TSDB
    Harness -- "RestAssured Calls" --> CTRL
    StepV -- "Probes" --> CTRL
```
**Sources:** [dc3-e2e/pom.xml:32-37](), [docs/mq-brokers.md:37-39](), [dc3-common/dc3-common-manager/src/test/java/io/github/pnoker/common/manager/controller/DriverControllerTest.java:50-56]().

---

## 2. Pluggable Infrastructure TCKs

To support multiple Message Brokers (MQ) and Time-Series Databases (TSDB), IoT-DC3 uses a **Technology Compatibility Kit (TCK)** approach.

### 2.1. MQ TCK (`dc3-mq-tck`)
Every broker adapter (RabbitMQ, Kafka, Pulsar, etc.) must pass the same contract suite to ensure "broker-neutrality" [docs/mq-brokers.md:37-39]().
*   **Validated Behaviors:** Broadcast, Per-message ACK, Publisher Confirmation, and Batch delivery [docs/mq-brokers.md:52-64]().
*   **Vendor Neutrality:** The `MqttVendorNeutralityIT` verifies that driver code works identically across different MQTT broker implementations (e.g., EMQX vs Mosquitto) by swapping only the connection URL [docs/mq-brokers.md:22-29]().

### 2.2. TSDB TCK (`dc3-tsdb-tck`)
Ensures that pluggable storage engines (TimescaleDB, InfluxDB, TDengine) correctly implement the `TsdbStore` SPI, handling point value ingestion and historical queries consistently.

---

## 3. Coverage Aggregation via `dc3-coverage`

IoT-DC3 uses **JaCoCo** to track test effectiveness. Because the project is a multi-module Maven reactor, the `dc3-coverage` module acts as a centralized aggregator [dc3-coverage/pom.xml:31-36]().

*   **Purpose:** It collects execution data from all hand-written runtime modules (e.g., `dc3-common-driver`, `dc3-common-manager`) while excluding generated code like Protobuf artifacts [dc3-coverage/pom.xml:51-55]().
*   **Gates:** The build enforces repository-level coverage gates. As of the current baseline, the project targets a minimum of **24% line coverage** and **20% branch coverage** across the entire reactor [dc3-coverage/pom.xml:41-48]().

### Coverage Data Flow
```mermaid
graph LR
    subgraph "Source Modules"
        M1["dc3-common-manager"]
        M2["dc3-common-driver"]
        M3["dc3-db-postgres"]
    end

    subgraph "Coverage Module"
        Agg["dc3-coverage (Aggregator)"]
        Gate["Coverage Gate (Jacoco)"]
    end

    M1 -- "jacoco.exec" --> Agg
    M2 -- "jacoco.exec" --> Agg
    M3 -- "jacoco.exec" --> Agg
    Agg --> Gate
    Gate -- "Fail/Pass" --> CI["GitHub Actions CI"]
```
**Sources:** [dc3-coverage/pom.xml:31-48]().

---

## 4. Driver Logic Validation

Drivers implement the `DriverCustomService` SPI. Testing these involves verifying the translation between protocol-specific data and the DC3 `PointValue` model.

*   **Write Service Testing:** `DriverWriteServiceImplTest` validates that commands are only sent if the device and point are correctly cached in `DeviceMetadata` and `PointMetadata` [dc3-common/dc3-common-driver/src/test/java/io/github/pnoker/common/driver/service/impl/DriverWriteServiceImplTest.java:80-94]().
*   **Error Handling:** Tests verify that `WritePointException` is thrown for unknown devices or empty configurations [dc3-common/dc3-common-driver/src/test/java/io/github/pnoker/common/driver/service/impl/DriverWriteServiceImplTest.java:131-165]().

### Key Driver Testing Classes
| Class | Responsibility |
| :--- | :--- |
| `DriverReadServiceImplTest` | Validates point value reading logic and metadata lookups. |
| `DriverWriteServiceImplTest` | Validates command execution and echo-back to `DriverSenderService`. |
| `MqttDriverCustomServiceImplTest` | Protocol-specific unit tests for MQTT driver logic. |
| `ModbusTcpDriverCustomServiceImplTest` | Protocol-specific unit tests for Modbus TCP driver logic. |

**Sources:** [dc3-common/dc3-common-driver/src/test/java/io/github/pnoker/common/driver/service/impl/DriverWriteServiceImplTest.java:50-65](), [dc3-driver/dc3-driver-mqtt/src/test/java/io/github/pnoker/driver/service/impl/MqttDriverCustomServiceImplTest.java]().

---

## 5. Summary of Test Execution
Tests are executed via standard Maven profiles. The `e2e` profile is typically reserved for CI/CD environments or manual local verification due to the requirement for a Docker daemon [dc3-e2e/pom.xml:109-117]().

```bash
# Run unit and integration tests
mvn clean test

# Run E2E tests (requires Docker)
mvn clean test -P e2e -pl dc3-e2e
```

**Sources:** [dc3-e2e/pom.xml:40-44](), [dc3-e2e/pom.xml:109-117]().

---

# Page: Common Libraries

# Common Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dc3-common/README.md](dc3-common/README.md)
- [dc3-common/dc3-common-api/pom.xml](dc3-common/dc3-common-api/pom.xml)
- [dc3-common/dc3-common-auth/pom.xml](dc3-common/dc3-common-auth/pom.xml)
- [dc3-common/dc3-common-constant/README.md](dc3-common/dc3-common-constant/README.md)
- [dc3-common/dc3-common-constant/pom.xml](dc3-common/dc3-common-constant/pom.xml)
- [dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/constant/common/RequestIdConstant.java](dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/constant/common/RequestIdConstant.java)
- [dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/enums/ErrorCode.java](dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/enums/ErrorCode.java)
- [dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/enums/SuccessCode.java](dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/enums/SuccessCode.java)
- [dc3-common/dc3-common-constant/src/test/java/io/github/pnoker/common/enums/IndexedEnumContractTest.java](dc3-common/dc3-common-constant/src/test/java/io/github/pnoker/common/enums/IndexedEnumContractTest.java)
- [dc3-common/dc3-common-dal/pom.xml](dc3-common/dc3-common-dal/pom.xml)
- [dc3-common/dc3-common-data/pom.xml](dc3-common/dc3-common-data/pom.xml)
- [dc3-common/dc3-common-driver/pom.xml](dc3-common/dc3-common-driver/pom.xml)
- [dc3-common/dc3-common-gateway/pom.xml](dc3-common/dc3-common-gateway/pom.xml)
- [dc3-common/dc3-common-manager/pom.xml](dc3-common/dc3-common-manager/pom.xml)
- [dc3-common/dc3-common-model/README.md](dc3-common/dc3-common-model/README.md)
- [dc3-common/dc3-common-model/pom.xml](dc3-common/dc3-common-model/pom.xml)
- [dc3-common/dc3-common-mqtt/pom.xml](dc3-common/dc3-common-mqtt/pom.xml)
- [dc3-common/dc3-common-public/README.md](dc3-common/dc3-common-public/README.md)
- [dc3-common/dc3-common-public/pom.xml](dc3-common/dc3-common-public/pom.xml)
- [dc3-common/dc3-common-public/src/test/java/io/github/pnoker/common/contract/CommonModuleBoundaryTest.java](dc3-common/dc3-common-public/src/test/java/io/github/pnoker/common/contract/CommonModuleBoundaryTest.java)
- [dc3-common/dc3-common-thread/pom.xml](dc3-common/dc3-common-thread/pom.xml)
- [dc3-common/dc3-common-web/pom.xml](dc3-common/dc3-common-web/pom.xml)
- [dc3-common/pom.xml](dc3-common/pom.xml)
- [docs/design/mq-abstraction.md](docs/design/mq-abstraction.md)

</details>



The `dc3-common` module serves as the foundational shared library for the IoT-DC3 platform. It provides a suite of cross-cutting concerns, including security, messaging abstractions, data models, and utility classes, ensuring consistency across all microservices [dc3-common/pom.xml:37-39]().

## Module Hierarchy

The library is organized into specialized modules to minimize coupling. Services typically depend on `dc3-common-public` for basic utilities or specialized modules like `dc3-common-web` for reactive web support [dc3-common/pom.xml:80-102]().

### Core Shared Modules
| Module | Responsibility |
| :--- | :--- |
| `dc3-common-public` | Base utilities, JSON serialization, and cryptographic foundations [dc3-common/dc3-common-public/pom.xml:38-39](). |
| `dc3-common-constant` | Platform-wide enums, symbol constants, and request headers [dc3-common/dc3-common-constant/pom.xml:35-37](). |
| `dc3-common-model` | Shared domain entities and DTOs used across gRPC and REST boundaries [dc3-common/dc3-common-model/pom.xml:35-37](). |
| `dc3-common-web` | Reactive WebFlux configurations, security filters, and OpenAPI integration [dc3-common/dc3-common-web/pom.xml:38-40](). |
| `dc3-common-thread` | Standardized thread pool configurations and task executors [dc3-common/dc3-common-thread/pom.xml:38-40](). |

**Sources:** [dc3-common/pom.xml:80-102](), [dc3-common/dc3-common-public/pom.xml:31-39](), [dc3-common/dc3-common-web/pom.xml:71-115]().

---

## Security and Authentication Utilities

The platform implements a robust security layer distributed between `dc3-common-public` and `dc3-common-web`. This includes HMAC-based request signing, JWT token lifecycle management, and X.509 certificate utilities for secure communication [dc3-common/dc3-common-public/pom.xml:124-141]().

Key security components include:
*   **JWT Management**: Handled via `jjwt` for token generation and validation [dc3-common/dc3-common-public/pom.xml:126-128]().
*   **Reactive Security**: `dc3-common-web` provides `spring-boot-starter-security` configurations tailored for WebFlux [dc3-common/dc3-common-web/pom.xml:77-80]().
*   **Resource Registration**: A dedicated `dc3-common-resource-registrar` module manages the synchronization of protected resources [dc3-common/pom.xml:98]().

For detailed implementation details, see [Security and Authentication Utilities](#10.1).

**Sources:** [dc3-common/dc3-common-public/pom.xml:124-141](), [dc3-common/dc3-common-web/pom.xml:77-80]().

---

## Shared Utilities and Cross-Cutting Concerns

Shared utilities facilitate standardized behavior for logging, error handling, and data access. The platform uses a consistent response wrapper `R<T>` for all API communications [dc3-common/dc3-common-public/pom.xml:152-156]().

### Cross-Cutting Infrastructure
*   **Messaging (MQ)**: The `dc3-mq-core` provides a broker-neutral abstraction layer, allowing the platform to switch between RabbitMQ, Kafka, and others via adapters [docs/design/mq-abstraction.md:19-25]().
*   **Data Access (DAL)**: Shared logic for groups and labels is centralized in `dc3-common-dal` [dc3-common/pom.xml:85]().
*   **Observability**: Integrated OpenTelemetry and Micrometer support for tracing and metrics propagation across services [dc3-common/dc3-common-web/pom.xml:85-120]().

For details on logging, thread pools, and the `R<T>` pattern, see [Shared Utilities and Cross-Cutting Concerns](#10.2).

**Sources:** [docs/design/mq-abstraction.md:19-25](), [dc3-common/dc3-common-web/pom.xml:91-115](), [dc3-common/dc3-common-public/pom.xml:152-156]().

---

## Code Entity Mapping

The following diagram illustrates how high-level platform concerns map to specific library modules and external dependencies.

### Common Library Dependency Map
```mermaid
graph TD
    subgraph "Natural Language Space"
        Auth["Authentication & Security"]
        Net["Network & API"]
        Data["Data & Persistence"]
        Async["Async Messaging"]
    end

    subgraph "Code Entity Space (dc3-common-*)"
        [dc3-common-public] --> AuthDep["jjwt / BouncyCastle"]
        [dc3-common-web] --> WebDep["Spring WebFlux / Security"]
        [dc3-common-dal] --> DBDep["MyBatis-Plus / dc3-db"]
        [dc3-mq-core] --> MQDep["RabbitMQ / Kafka Adapters"]
    end

    Auth --- [dc3-common-public]
    Net --- [dc3-common-web]
    Data --- [dc3-common-dal]
    Async --- [dc3-mq-core]

    style Auth fill:none
    style Net fill:none
    style Data fill:none
    style Async fill:none
```
**Sources:** [dc3-common/dc3-common-public/pom.xml:124-141](), [dc3-common/dc3-common-web/pom.xml:72-80](), [dc3-common/dc3-common-dal/pom.xml:1-20](), [docs/design/mq-abstraction.md:19-25]().

### Domain Enum Contract Verification
All domain enums within `io.github.pnoker.common.enums` are subject to a standard contract verified by `IndexedEnumContractTest`. This ensures that every enum constant has a unique `Byte` index and supports bidirectional mapping via `ofIndex()` [dc3-common/dc3-common-constant/src/test/java/io/github/pnoker/common/enums/IndexedEnumContractTest.java:42-57]().

```mermaid
sequenceDiagram
    participant C as Client Code
    participant E as IndexedEnum (e.g., ErrorCode)
    participant T as IndexedEnumContractTest

    T->>E: scan package io.github.pnoker.common.enums
    E-->>T: return Enum Classes
    T->>E: verify getIndex() uniqueness
    T->>E: verify ofIndex(index) round-trip
    C->>E: getIndex()
    E-->>C: Byte index
    C->>E: ofIndex(Byte)
    E-->>C: Enum Constant
```
**Sources:** [dc3-common/dc3-common-constant/src/test/java/io/github/pnoker/common/enums/IndexedEnumContractTest.java:42-57](), [dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/enums/ErrorCode.java:1-20]().

---

# Page: Security and Authentication Utilities

# Security and Authentication Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/grpc/PermissionServer.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/grpc/PermissionServer.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/security/AuthPermissionProvider.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/security/AuthPermissionProvider.java)
- [dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/constant/common/AlgorithmConstant.java](dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/constant/common/AlgorithmConstant.java)
- [dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/constant/common/FolderConstant.java](dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/constant/common/FolderConstant.java)
- [dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/constant/common/PrefixConstant.java](dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/constant/common/PrefixConstant.java)
- [dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/constant/common/SuffixConstant.java](dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/constant/common/SuffixConstant.java)
- [dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/exception/TenantNotScopedException.java](dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/exception/TenantNotScopedException.java)
- [dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/tenant/TenantContextHolder.java](dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/tenant/TenantContextHolder.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/command/DeviceLockManager.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/command/DeviceLockManager.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/entity/bean/DeviceHealthState.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/entity/bean/DeviceHealthState.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/entity/bean/DriverHealthState.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/entity/bean/DriverHealthState.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/job/DeviceHealthScheduleJob.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/job/DeviceHealthScheduleJob.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/job/DriverHealthScheduleJob.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/job/DriverHealthScheduleJob.java)
- [dc3-common/dc3-common-exception/src/main/java/io/github/pnoker/common/exception/ServiceException.java](dc3-common/dc3-common-exception/src/main/java/io/github/pnoker/common/exception/ServiceException.java)
- [dc3-common/dc3-common-facade/dc3-common-facade-grpc/src/main/java/io/github/pnoker/common/facade/grpc/PermissionGrpcFacade.java](dc3-common/dc3-common-facade/dc3-common-facade-grpc/src/main/java/io/github/pnoker/common/facade/grpc/PermissionGrpcFacade.java)
- [dc3-common/dc3-common-facade/dc3-common-facade-grpc/src/main/java/io/github/pnoker/common/facade/grpc/config/GrpcStubConfig.java](dc3-common/dc3-common-facade/dc3-common-facade-grpc/src/main/java/io/github/pnoker/common/facade/grpc/config/GrpcStubConfig.java)
- [dc3-common/dc3-common-facade/dc3-common-facade-local-auth/src/main/java/io/github/pnoker/common/facade/local/PermissionLocalFacade.java](dc3-common/dc3-common-facade/dc3-common-facade-local-auth/src/main/java/io/github/pnoker/common/facade/local/PermissionLocalFacade.java)
- [dc3-common/dc3-common-facade/dc3-common-facade-local-auth/src/main/java/io/github/pnoker/common/facade/local/config/LocalFacadeAuthAutoConfiguration.java](dc3-common/dc3-common-facade/dc3-common-facade-local-auth/src/main/java/io/github/pnoker/common/facade/local/config/LocalFacadeAuthAutoConfiguration.java)
- [dc3-common/dc3-common-facade/dc3-common-facade-local-data/src/main/java/io/github/pnoker/common/facade/local/config/LocalFacadeDataAutoConfiguration.java](dc3-common/dc3-common-facade/dc3-common-facade-local-data/src/main/java/io/github/pnoker/common/facade/local/config/LocalFacadeDataAutoConfiguration.java)
- [dc3-common/dc3-common-public/src/main/java/io/github/pnoker/common/config/HmacAuthConfig.java](dc3-common/dc3-common-public/src/main/java/io/github/pnoker/common/config/HmacAuthConfig.java)
- [dc3-common/dc3-common-public/src/main/java/io/github/pnoker/common/config/HmacAuthProperties.java](dc3-common/dc3-common-public/src/main/java/io/github/pnoker/common/config/HmacAuthProperties.java)
- [dc3-common/dc3-common-public/src/main/java/io/github/pnoker/common/config/OkHttpConfig.java](dc3-common/dc3-common-public/src/main/java/io/github/pnoker/common/config/OkHttpConfig.java)
- [dc3-common/dc3-common-public/src/main/java/io/github/pnoker/common/config/OkHttpProperties.java](dc3-common/dc3-common-public/src/main/java/io/github/pnoker/common/config/OkHttpProperties.java)
- [dc3-common/dc3-common-public/src/main/java/io/github/pnoker/common/utils/CmdUtil.java](dc3-common/dc3-common-public/src/main/java/io/github/pnoker/common/utils/CmdUtil.java)
- [dc3-common/dc3-common-public/src/main/java/io/github/pnoker/common/utils/DecodeUtil.java](dc3-common/dc3-common-public/src/main/java/io/github/pnoker/common/utils/DecodeUtil.java)
- [dc3-common/dc3-common-public/src/main/java/io/github/pnoker/common/utils/HmacAuthSigner.java](dc3-common/dc3-common-public/src/main/java/io/github/pnoker/common/utils/HmacAuthSigner.java)
- [dc3-common/dc3-common-public/src/main/java/io/github/pnoker/common/utils/HostUtil.java](dc3-common/dc3-common-public/src/main/java/io/github/pnoker/common/utils/HostUtil.java)
- [dc3-common/dc3-common-public/src/main/java/io/github/pnoker/common/utils/KeyStoreUtil.java](dc3-common/dc3-common-public/src/main/java/io/github/pnoker/common/utils/KeyStoreUtil.java)
- [dc3-common/dc3-common-public/src/main/java/io/github/pnoker/common/utils/KeyUtil.java](dc3-common/dc3-common-public/src/main/java/io/github/pnoker/common/utils/KeyUtil.java)
- [dc3-common/dc3-common-public/src/main/java/io/github/pnoker/common/utils/X509Util.java](dc3-common/dc3-common-public/src/main/java/io/github/pnoker/common/utils/X509Util.java)
- [dc3-common/dc3-common-public/src/test/java/io/github/pnoker/common/config/HmacAuthConfigTest.java](dc3-common/dc3-common-public/src/test/java/io/github/pnoker/common/config/HmacAuthConfigTest.java)
- [dc3-common/dc3-common-public/src/test/java/io/github/pnoker/common/config/OkHttpConfigTest.java](dc3-common/dc3-common-public/src/test/java/io/github/pnoker/common/config/OkHttpConfigTest.java)
- [dc3-common/dc3-common-public/src/test/java/io/github/pnoker/common/utils/X509UtilTest.java](dc3-common/dc3-common-public/src/test/java/io/github/pnoker/common/utils/X509UtilTest.java)
- [dc3-common/dc3-common-web/src/main/java/io/github/pnoker/common/config/ExceptionConfig.java](dc3-common/dc3-common-web/src/main/java/io/github/pnoker/common/config/ExceptionConfig.java)
- [dc3-common/dc3-common-web/src/main/java/io/github/pnoker/common/config/WebFluxConfig.java](dc3-common/dc3-common-web/src/main/java/io/github/pnoker/common/config/WebFluxConfig.java)
- [dc3-common/dc3-common-web/src/main/java/io/github/pnoker/common/config/WebFluxSecurityConfig.java](dc3-common/dc3-common-web/src/main/java/io/github/pnoker/common/config/WebFluxSecurityConfig.java)
- [dc3-common/dc3-common-web/src/main/java/io/github/pnoker/common/security/FacadePermissionProvider.java](dc3-common/dc3-common-web/src/main/java/io/github/pnoker/common/security/FacadePermissionProvider.java)
- [dc3-common/dc3-common-web/src/main/java/io/github/pnoker/common/security/PermissionMethods.java](dc3-common/dc3-common-web/src/main/java/io/github/pnoker/common/security/PermissionMethods.java)
- [dc3-common/dc3-common-web/src/main/java/io/github/pnoker/common/security/PermissionProvider.java](dc3-common/dc3-common-web/src/main/java/io/github/pnoker/common/security/PermissionProvider.java)
- [dc3-common/dc3-common-web/src/main/java/io/github/pnoker/common/utils/ResponseUtil.java](dc3-common/dc3-common-web/src/main/java/io/github/pnoker/common/utils/ResponseUtil.java)
- [dc3-common/dc3-common-web/src/test/java/io/github/pnoker/common/security/PermissionMethodsTest.java](dc3-common/dc3-common-web/src/test/java/io/github/pnoker/common/security/PermissionMethodsTest.java)

</details>



This page details the security infrastructure provided by `dc3-common-public` and `dc3-common-web`. The IoT-DC3 platform employs a defense-in-depth strategy involving HMAC request signing for inter-service trust, JWT management for user sessions, and a reactive Spring Security pipeline for fine-grained resource access control.

## HMAC Request Signing

The platform uses HMAC-SHA256 signing to protect the `X-Auth-Principal` header as it travels from the API Gateway to backend services. This prevents "header spoofing" where a client might attempt to bypass the gateway and reach a backend service directly with a forged identity [dc3-common/dc3-common-public/src/main/java/io/github/pnoker/common/utils/HmacAuthSigner.java:32-37]().

### HmacAuthSigner Logic
The `HmacAuthSigner` class handles both the generation and constant-time verification of signatures [dc3-common/dc3-common-public/src/main/java/io/github/pnoker/common/utils/HmacAuthSigner.java:48-51]().

1.  **Secret Resolution**: The secret is loaded from the `dc3.auth.hmac.secret` property or the `AUTH_HMAC_SECRET` environment variable [dc3-common/dc3-common-public/src/main/java/io/github/pnoker/common/config/HmacAuthConfig.java:59-63]().
2.  **Environment Validation**: In protected environments (`pre` or `pro`), the system fails fast if the secret is blank or matches the weak development default (`io.github.pnoker.dc3`) [dc3-common/dc3-common-public/src/main/java/io/github/pnoker/common/config/HmacAuthConfig.java:73-86]().
3.  **Signing**: The gateway signs the JSON representation of the user principal and attaches it to the `X-Auth-Sign` header [dc3-common/dc3-common-public/src/main/java/io/github/pnoker/common/utils/HmacAuthSigner.java:92-104]().
4.  **Verification**: Backend services recompute the HMAC and perform a constant-time comparison to prevent timing attacks [dc3-common/dc3-common-public/src/main/java/io/github/pnoker/common/utils/HmacAuthSigner.java:114-127]().

**Sources:**
- `io.github.pnoker.common.utils.HmacAuthSigner` [dc3-common/dc3-common-public/src/main/java/io/github/pnoker/common/utils/HmacAuthSigner.java:18-129]()
- `io.github.pnoker.common.config.HmacAuthConfig` [dc3-common/dc3-common-public/src/main/java/io/github/pnoker/common/config/HmacAuthConfig.java:18-108]()
- `io.github.pnoker.common.config.HmacAuthProperties` [dc3-common/dc3-common-public/src/main/java/io/github/pnoker/common/config/HmacAuthProperties.java:18-44]()

## WebFlux Security and PermissionProvider

Every backend center service (except the Gateway) utilizes a reactive Spring Security pipeline configured in `WebFluxSecurityConfig`. This configuration replaces legacy filters with a standard `SecurityWebFilterChain` [dc3-common/dc3-common-web/src/main/java/io/github/pnoker/common/config/WebFluxSecurityConfig.java:61-65]().

### Permission Architecture
Authorization is handled via the `@perm.can(...)` SpEL expression on controller methods, which delegates to the `PermissionProvider` SPI [dc3-common/dc3-common-web/src/main/java/io/github/pnoker/common/security/PermissionMethods.java:26-27]().

| Entity | Role | Implementation |
| :--- | :--- | :--- |
| `PermissionProvider` | Interface defining the `hasPermission` check. | [dc3-common/dc3-common-web/src/main/java/io/github/pnoker/common/security/PermissionProvider.java]() |
| `AuthPermissionProvider` | Real implementation used in `dc3-center-auth` (direct DB/Cache access). | [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/security/AuthPermissionProvider.java]() |
| `FacadePermissionProvider` | Proxy implementation for other services; calls Auth service via gRPC. | [dc3-common/dc3-common-web/src/main/java/io/github/pnoker/common/security/FacadePermissionProvider.java]() |
| `GatewayJwtConverter` | Extracts authentication from headers and populates the `SecurityContext`. | [dc3-common/dc3-common-web/src/main/java/io/github/pnoker/common/security/GatewayJwtConverter.java]() |

### Security Data Flow
The following diagram illustrates how an inbound request is authenticated and authorized within a center service.

**Request Authentication and Authorization Flow**
```mermaid
sequenceDiagram
    participant GW as "AuthenticGatewayFilter (Gateway)"
    participant SEC as "SecurityWebFilterChain (WebFlux)"
    participant CONV as "GatewayJwtConverter"
    participant PERM as "PermissionMethods (@perm)"
    participant PROV as "PermissionProvider (Facade/Local)"

    GW->>SEC: Request with X-Auth-Principal & X-Auth-Sign
    SEC->>CONV: convert(ServerWebExchange)
    Note over CONV: Verifies HMAC Sign via HmacAuthSigner
    CONV-->>SEC: AuthenticationToken (Principal + Tenant)
    SEC->>PERM: can(resource, type)
    PERM->>PROV: hasPermission(tenantId, userId, ...)
    PROV-->>PERM: Boolean Result
    PERM-->>SEC: AuthorizationDecision
    SEC->>SEC: Proceed to Controller
```
**Sources:**
- `io.github.pnoker.common.config.WebFluxSecurityConfig` [dc3-common/dc3-common-web/src/main/java/io/github/pnoker/common/config/WebFluxSecurityConfig.java:100-150]()
- `io.github.pnoker.common.security.PermissionMethods` [dc3-common/dc3-common-web/src/main/java/io/github/pnoker/common/security/PermissionMethods.java:26-113]()
- `io.github.pnoker.common.security.FacadePermissionProvider` [dc3-common/dc3-common-web/src/main/java/io/github/pnoker/common/security/FacadePermissionProvider.java:24-40]()

## Multi-Tenant Context Management

The platform enforces data isolation through the `TenantContextHolder`. This utility manages the `tenant_id` bound to the current thread, which is automatically consumed by MyBatis-Plus to inject `WHERE tenant_id = ?` predicates into SQL queries [dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/tenant/TenantContextHolder.java:22-25]().

### Key Functions
- `setTenantId(Long)`: Binds a tenant ID to the current `ThreadLocal` [dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/tenant/TenantContextHolder.java:61-63]().
- `runIgnore(Supplier)`: Executes logic with tenant filtering disabled (e.g., during login or internal orchestration). It uses a `try-finally` block to ensure the previous state is restored, preventing "leaked" ignore flags [dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/tenant/TenantContextHolder.java:82-90]().
- `clear()`: Detaches all tenant state, essential for thread reuse in reactive pools [dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/tenant/TenantContextHolder.java:112-115]().

**Sources:**
- `io.github.pnoker.common.tenant.TenantContextHolder` [dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/tenant/TenantContextHolder.java:38-116]()

## Cryptography and Token Utilities

### KeyUtil
`KeyUtil` provides high-level abstractions for AES and RSA encryption, as well as JWT token generation [dc3-common/dc3-common-public/src/main/java/io/github/pnoker/common/utils/KeyUtil.java:64-65]().
- **AES-GCM**: Uses `AES/GCM/NoPadding` with a 96-bit random IV prepended to the ciphertext (`IV || ciphertext+tag`) [dc3-common/dc3-common-public/src/main/java/io/github/pnoker/common/utils/KeyUtil.java:96-127]().
- **RSA**: Handles key pair generation and encryption using `RSA/ECB/OAEPWithSHA-256AndMGF1Padding` [dc3-common/dc3-common-public/src/main/java/io/github/pnoker/common/utils/KeyUtil.java:162-210]().
- **JWT**: Simplifies building and parsing tokens using the `io.jsonwebtoken` library [dc3-common/dc3-common-public/src/main/java/io/github/pnoker/common/utils/KeyUtil.java:286-292]().

### X.509 and KeyStore
Utilities for handling certificates, particularly for MQTT mutual TLS (mTLS) and SSL socket factories:
- `X509Util`: Loads PEM-encoded CA and client certificates. It supports PKCS#1 and PKCS#8 private keys (encrypted or plain) via BouncyCastle [dc3-common/dc3-common-public/src/main/java/io/github/pnoker/common/utils/X509Util.java:57-66]().
- `KeyStoreUtil`: Automates the import of certificates into the JDK's `cacerts` trust store, including atomic file replacement to prevent corruption [dc3-common/dc3-common-public/src/main/java/io/github/pnoker/common/utils/KeyStoreUtil.java:46-146]().

**Code Entity Mapping**
```mermaid
classDiagram
    class "KeyUtil" {
        +genAesKey()
        +encryptAes(content, key)
        +decryptAes(content, key)
        +generateJwt(claims, secret)
    }
    class "X509Util" {
        +getSSLSocketFactory(ca, crt, key, pw)
        +loadCertificate(path)
        +loadPrivateKey(path, pw)
    }
    class "KeyStoreUtil" {
        +importKeystore(crtFile, alias)
    }
    
    "X509Util" ..> "BouncyCastleProvider" : uses
    "KeyStoreUtil" ..> "KeyStore" : manages
```

**Sources:**
- `io.github.pnoker.common.utils.KeyUtil` [dc3-common/dc3-common-public/src/main/java/io/github/pnoker/common/utils/KeyUtil.java:64-292]()
- `io.github.pnoker.common.utils.X509Util` [dc3-common/dc3-common-public/src/main/java/io/github/pnoker/common/utils/X509Util.java:68-120]()
- `io.github.pnoker.common.utils.KeyStoreUtil` [dc3-common/dc3-common-public/src/main/java/io/github/pnoker/common/utils/KeyStoreUtil.java:46-146]()

## Global Exception Handling

Security-related failures (like expired tokens or insufficient permissions) are mapped to standard response envelopes via `ExceptionConfig`.

- **BusinessException**: Reads an `ErrorCode` to align the HTTP status and response body code [dc3-common/dc3-common-web/src/main/java/io/github/pnoker/common/config/ExceptionConfig.java:89-104]().
- **PasswordChangeRequiredException**: A special case for the login flow that returns HTTP 200 but carries code `R4031/R4032` to trigger the frontend password change UI [dc3-common/dc3-common-web/src/main/java/io/github/pnoker/common/config/ExceptionConfig.java:71-78]().
- **Validation Exceptions**: Mapped to `HTTP 422 Unprocessable Content` with detailed field errors [dc3-common/dc3-common-web/src/main/java/io/github/pnoker/common/config/ExceptionConfig.java:147-148]().

**Sources:**
- `io.github.pnoker.common.config.ExceptionConfig` [dc3-common/dc3-common-web/src/main/java/io/github/pnoker/common/config/ExceptionConfig.java:59-138]()

---

# Page: Shared Utilities and Cross-Cutting Concerns

# Shared Utilities and Cross-Cutting Concerns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dc3-common/README.md](dc3-common/README.md)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/config/OAuthProperties.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/config/OAuthProperties.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/config/ActiveAuthProfileConfig.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/config/ActiveAuthProfileConfig.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/init/AuthInitRunner.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/init/AuthInitRunner.java)
- [dc3-common/dc3-common-constant/README.md](dc3-common/dc3-common-constant/README.md)
- [dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/constant/common/EnvironmentConstant.java](dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/constant/common/EnvironmentConstant.java)
- [dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/constant/common/RequestConstant.java](dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/constant/common/RequestConstant.java)
- [dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/constant/common/RequestIdConstant.java](dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/constant/common/RequestIdConstant.java)
- [dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/constant/service/AuthConstant.java](dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/constant/service/AuthConstant.java)
- [dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/constant/service/McpConstant.java](dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/constant/service/McpConstant.java)
- [dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/enums/ErrorCode.java](dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/enums/ErrorCode.java)
- [dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/enums/SuccessCode.java](dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/enums/SuccessCode.java)
- [dc3-common/dc3-common-constant/src/test/java/io/github/pnoker/common/enums/IndexedEnumContractTest.java](dc3-common/dc3-common-constant/src/test/java/io/github/pnoker/common/enums/IndexedEnumContractTest.java)
- [dc3-common/dc3-common-dal/src/main/java/io/github/pnoker/common/config/DalConfig.java](dc3-common/dc3-common-dal/src/main/java/io/github/pnoker/common/config/DalConfig.java)
- [dc3-common/dc3-common-dal/src/main/java/io/github/pnoker/common/dal/entity/bo/GroupBindBO.java](dc3-common/dc3-common-dal/src/main/java/io/github/pnoker/common/dal/entity/bo/GroupBindBO.java)
- [dc3-common/dc3-common-dal/src/main/java/io/github/pnoker/common/dal/entity/bo/LabelBindBO.java](dc3-common/dc3-common-dal/src/main/java/io/github/pnoker/common/dal/entity/bo/LabelBindBO.java)
- [dc3-common/dc3-common-dal/src/main/java/io/github/pnoker/common/dal/entity/builder/GroupBindBuilder.java](dc3-common/dc3-common-dal/src/main/java/io/github/pnoker/common/dal/entity/builder/GroupBindBuilder.java)
- [dc3-common/dc3-common-dal/src/main/java/io/github/pnoker/common/dal/entity/builder/GroupBuilder.java](dc3-common/dc3-common-dal/src/main/java/io/github/pnoker/common/dal/entity/builder/GroupBuilder.java)
- [dc3-common/dc3-common-dal/src/main/java/io/github/pnoker/common/dal/entity/builder/LabelBindBuilder.java](dc3-common/dc3-common-dal/src/main/java/io/github/pnoker/common/dal/entity/builder/LabelBindBuilder.java)
- [dc3-common/dc3-common-dal/src/main/java/io/github/pnoker/common/dal/entity/model/GroupDO.java](dc3-common/dc3-common-dal/src/main/java/io/github/pnoker/common/dal/entity/model/GroupDO.java)
- [dc3-common/dc3-common-dal/src/main/java/io/github/pnoker/common/dal/service/GroupBindService.java](dc3-common/dc3-common-dal/src/main/java/io/github/pnoker/common/dal/service/GroupBindService.java)
- [dc3-common/dc3-common-dal/src/main/java/io/github/pnoker/common/dal/service/impl/GroupBindServiceImpl.java](dc3-common/dc3-common-dal/src/main/java/io/github/pnoker/common/dal/service/impl/GroupBindServiceImpl.java)
- [dc3-common/dc3-common-dal/src/main/java/io/github/pnoker/common/dal/service/impl/GroupServiceImpl.java](dc3-common/dc3-common-dal/src/main/java/io/github/pnoker/common/dal/service/impl/GroupServiceImpl.java)
- [dc3-common/dc3-common-dal/src/main/java/io/github/pnoker/common/dal/service/impl/LabelBindServiceImpl.java](dc3-common/dc3-common-dal/src/main/java/io/github/pnoker/common/dal/service/impl/LabelBindServiceImpl.java)
- [dc3-common/dc3-common-dal/src/main/java/io/github/pnoker/common/dal/service/impl/LabelServiceImpl.java](dc3-common/dc3-common-dal/src/main/java/io/github/pnoker/common/dal/service/impl/LabelServiceImpl.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/init/DataInitRunner.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/init/DataInitRunner.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/config/ActiveDriverProfileConfig.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/config/ActiveDriverProfileConfig.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/config/DriverEnvironmentConfig.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/config/DriverEnvironmentConfig.java)
- [dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/support/CodecUtil.java](dc3-common/dc3-common-driver/src/main/java/io/github/pnoker/common/driver/support/CodecUtil.java)
- [dc3-common/dc3-common-driver/src/main/resources/META-INF/spring/org.springframework.boot.autoconfigure.AutoConfiguration.imports](dc3-common/dc3-common-driver/src/main/resources/META-INF/spring/org.springframework.boot.autoconfigure.AutoConfiguration.imports)
- [dc3-common/dc3-common-driver/src/test/java/io/github/pnoker/common/driver/support/CodecUtilTest.java](dc3-common/dc3-common-driver/src/test/java/io/github/pnoker/common/driver/support/CodecUtilTest.java)
- [dc3-common/dc3-common-exception/src/main/java/io/github/pnoker/common/exception/ExceptionMessageFormatter.java](dc3-common/dc3-common-exception/src/main/java/io/github/pnoker/common/exception/ExceptionMessageFormatter.java)
- [dc3-common/dc3-common-exception/src/main/java/io/github/pnoker/common/exception/PasswordChangeRequiredException.java](dc3-common/dc3-common-exception/src/main/java/io/github/pnoker/common/exception/PasswordChangeRequiredException.java)
- [dc3-common/dc3-common-facade/dc3-common-facade-grpc/src/main/java/io/github/pnoker/common/facade/grpc/config/RequestIdGrpcClientInterceptor.java](dc3-common/dc3-common-facade/dc3-common-facade-grpc/src/main/java/io/github/pnoker/common/facade/grpc/config/RequestIdGrpcClientInterceptor.java)
- [dc3-common/dc3-common-facade/dc3-common-facade-grpc/src/main/java/io/github/pnoker/common/facade/grpc/config/RequestIdGrpcServerInterceptor.java](dc3-common/dc3-common-facade/dc3-common-facade-grpc/src/main/java/io/github/pnoker/common/facade/grpc/config/RequestIdGrpcServerInterceptor.java)
- [dc3-common/dc3-common-facade/dc3-common-facade-local-manager/src/main/java/io/github/pnoker/common/facade/local/builder/FacadeDeviceBuilder.java](dc3-common/dc3-common-facade/dc3-common-facade-local-manager/src/main/java/io/github/pnoker/common/facade/local/builder/FacadeDeviceBuilder.java)
- [dc3-common/dc3-common-facade/dc3-common-facade-local-manager/src/main/java/io/github/pnoker/common/facade/local/builder/FacadeDriverBuilder.java](dc3-common/dc3-common-facade/dc3-common-facade-local-manager/src/main/java/io/github/pnoker/common/facade/local/builder/FacadeDriverBuilder.java)
- [dc3-common/dc3-common-facade/dc3-common-facade-local-manager/src/main/java/io/github/pnoker/common/facade/local/builder/FacadePointBuilder.java](dc3-common/dc3-common-facade/dc3-common-facade-local-manager/src/main/java/io/github/pnoker/common/facade/local/builder/FacadePointBuilder.java)
- [dc3-common/dc3-common-gateway/src/main/java/io/github/pnoker/common/init/GatewayInitRunner.java](dc3-common/dc3-common-gateway/src/main/java/io/github/pnoker/common/init/GatewayInitRunner.java)
- [dc3-common/dc3-common-log/src/main/resources/logback.xml](dc3-common/dc3-common-log/src/main/resources/logback.xml)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/config/ActiveManagerProfileConfig.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/config/ActiveManagerProfileConfig.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/init/ManagerInitRunner.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/init/ManagerInitRunner.java)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/event/metadata/MetadataEventPublisher.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/event/metadata/MetadataEventPublisher.java)
- [dc3-common/dc3-common-model/README.md](dc3-common/dc3-common-model/README.md)
- [dc3-common/dc3-common-mqtt/src/main/java/io/github/pnoker/common/config/ActiveMqttProfileConfig.java](dc3-common/dc3-common-mqtt/src/main/java/io/github/pnoker/common/config/ActiveMqttProfileConfig.java)
- [dc3-common/dc3-common-mqtt/src/main/java/io/github/pnoker/common/config/MqttConfig.java](dc3-common/dc3-common-mqtt/src/main/java/io/github/pnoker/common/config/MqttConfig.java)
- [dc3-common/dc3-common-mqtt/src/main/java/io/github/pnoker/common/config/MqttEnvironmentConfig.java](dc3-common/dc3-common-mqtt/src/main/java/io/github/pnoker/common/config/MqttEnvironmentConfig.java)
- [dc3-common/dc3-common-mqtt/src/main/java/io/github/pnoker/common/init/MqttInitRunner.java](dc3-common/dc3-common-mqtt/src/main/java/io/github/pnoker/common/init/MqttInitRunner.java)
- [dc3-common/dc3-common-public/README.md](dc3-common/dc3-common-public/README.md)
- [dc3-common/dc3-common-public/src/main/java/io/github/pnoker/common/optional/IntegerOptional.java](dc3-common/dc3-common-public/src/main/java/io/github/pnoker/common/optional/IntegerOptional.java)
- [dc3-common/dc3-common-public/src/main/java/io/github/pnoker/common/optional/LongOptional.java](dc3-common/dc3-common-public/src/main/java/io/github/pnoker/common/optional/LongOptional.java)
- [dc3-common/dc3-common-public/src/main/java/io/github/pnoker/common/utils/JsonUtil.java](dc3-common/dc3-common-public/src/main/java/io/github/pnoker/common/utils/JsonUtil.java)
- [dc3-common/dc3-common-public/src/main/java/io/github/pnoker/common/utils/TimeRangeUtil.java](dc3-common/dc3-common-public/src/main/java/io/github/pnoker/common/utils/TimeRangeUtil.java)
- [dc3-common/dc3-common-public/src/main/java/io/github/pnoker/common/utils/TimeUtil.java](dc3-common/dc3-common-public/src/main/java/io/github/pnoker/common/utils/TimeUtil.java)
- [dc3-common/dc3-common-public/src/main/java/io/github/pnoker/common/utils/TreeUtil.java](dc3-common/dc3-common-public/src/main/java/io/github/pnoker/common/utils/TreeUtil.java)
- [dc3-common/dc3-common-public/src/test/java/io/github/pnoker/common/contract/CommonModuleBoundaryTest.java](dc3-common/dc3-common-public/src/test/java/io/github/pnoker/common/contract/CommonModuleBoundaryTest.java)
- [dc3-common/dc3-common-public/src/test/java/io/github/pnoker/common/utils/TimeUtilTest.java](dc3-common/dc3-common-public/src/test/java/io/github/pnoker/common/utils/TimeUtilTest.java)
- [dc3-common/dc3-common-public/src/test/java/io/github/pnoker/common/utils/TreeUtilTest.java](dc3-common/dc3-common-public/src/test/java/io/github/pnoker/common/utils/TreeUtilTest.java)
- [dc3-common/dc3-common-quartz/src/main/java/io/github/pnoker/common/config/ActiveQuartzProfileConfig.java](dc3-common/dc3-common-quartz/src/main/java/io/github/pnoker/common/config/ActiveQuartzProfileConfig.java)
- [dc3-common/dc3-common-quartz/src/main/java/io/github/pnoker/common/config/QuartzConfig.java](dc3-common/dc3-common-quartz/src/main/java/io/github/pnoker/common/config/QuartzConfig.java)
- [dc3-common/dc3-common-quartz/src/main/java/io/github/pnoker/common/quartz/QuartzService.java](dc3-common/dc3-common-quartz/src/main/java/io/github/pnoker/common/quartz/QuartzService.java)
- [dc3-common/dc3-common-resource-registrar/src/main/java/io/github/pnoker/common/resource/registrar/ResourceRegistrar.java](dc3-common/dc3-common-resource-registrar/src/main/java/io/github/pnoker/common/resource/registrar/ResourceRegistrar.java)
- [dc3-common/dc3-common-resource-registrar/src/main/java/io/github/pnoker/common/resource/registrar/config/ResourceRegistrarAutoConfiguration.java](dc3-common/dc3-common-resource-registrar/src/main/java/io/github/pnoker/common/resource/registrar/config/ResourceRegistrarAutoConfiguration.java)
- [dc3-common/dc3-common-thread/src/main/java/io/github/pnoker/common/config/ActiveThreadProfileConfig.java](dc3-common/dc3-common-thread/src/main/java/io/github/pnoker/common/config/ActiveThreadProfileConfig.java)
- [dc3-common/dc3-common-thread/src/main/java/io/github/pnoker/common/config/ThreadEnvironmentConfig.java](dc3-common/dc3-common-thread/src/main/java/io/github/pnoker/common/config/ThreadEnvironmentConfig.java)
- [dc3-common/dc3-common-thread/src/main/java/io/github/pnoker/common/config/ThreadPoolConfig.java](dc3-common/dc3-common-thread/src/main/java/io/github/pnoker/common/config/ThreadPoolConfig.java)
- [dc3-common/dc3-common-thread/src/main/java/io/github/pnoker/common/init/ThreadInitRunner.java](dc3-common/dc3-common-thread/src/main/java/io/github/pnoker/common/init/ThreadInitRunner.java)
- [dc3-common/dc3-common-thread/src/main/java/io/github/pnoker/common/thread/entity/property/ThreadProperties.java](dc3-common/dc3-common-thread/src/main/java/io/github/pnoker/common/thread/entity/property/ThreadProperties.java)
- [dc3-common/dc3-common-web/src/main/java/io/github/pnoker/common/base/BaseController.java](dc3-common/dc3-common-web/src/main/java/io/github/pnoker/common/base/BaseController.java)
- [dc3-common/dc3-common-web/src/main/java/io/github/pnoker/common/filter/RequestIdWebFilter.java](dc3-common/dc3-common-web/src/main/java/io/github/pnoker/common/filter/RequestIdWebFilter.java)
- [dc3-common/dc3-common-web/src/main/resources/application-web.yml](dc3-common/dc3-common-web/src/main/resources/application-web.yml)
- [dc3-common/dc3-common-web/src/test/java/io/github/pnoker/common/filter/RequestIdMdcThreadingTest.java](dc3-common/dc3-common-web/src/test/java/io/github/pnoker/common/filter/RequestIdMdcThreadingTest.java)

</details>



This section documents the shared infrastructure, utility libraries, and cross-cutting concerns provided by the `dc3-common` modules. These utilities ensure consistency across the IoT-DC3 microservices in areas such as observability, threading, scheduling, and data access.

## Observability and Logging

IoT-DC3 utilizes a unified logging strategy based on Logback, with a focus on distributed tracing and structured logging.

### Logback Configuration
The platform defines a standard `logback.xml` that provides both human-readable console output and machine-readable JSON output for log aggregation systems like ELK or Loki.

*   **Console Output**: Includes colored formatting and prints the `requestId`, `traceId`, and `spanId` from the MDC [dc3-common/dc3-common-log/src/main/resources/logback.xml:22-23]().
*   **JSON Output**: Uses `LoggingEventCompositeJsonEncoder` to produce structured logs containing service names, PIDs, and MDC context [dc3-common/dc3-common-log/src/main/resources/logback.xml:48-65]().
*   **Async Appenders**: Both console and file logging are wrapped in `AsyncAppender` to prevent logging I/O from blocking application threads [dc3-common/dc3-common-log/src/main/resources/logback.xml:69-83]().

### RequestId Propagation
To track requests across reactive and gRPC boundaries, IoT-DC3 implements a custom propagation mechanism:

1.  **Web Boundary**: `RequestIdWebFilter` extracts or generates a `requestId` and stores it in the Reactor Context [dc3-common/dc3-common-web/src/main/java/io/github/pnoker/common/filter/RequestIdWebFilter.java]().
2.  **gRPC Boundary**: `RequestIdGrpcClientInterceptor` and `RequestIdGrpcServerInterceptor` ensure the ID is passed through gRPC metadata [dc3-common/dc3-common-facade/dc3-common-facade-grpc/src/main/java/io/github/pnoker/common/facade/grpc/config/RequestIdGrpcClientInterceptor.java](), [dc3-common/dc3-common-facade/dc3-common-facade-grpc/src/main/java/io/github/pnoker/common/facade/grpc/config/RequestIdGrpcServerInterceptor.java]().
3.  **Thread Hops**: The `BaseController.async()` method manually restores the `requestId` to the MDC when jumping from the Netty event loop to the `boundedElastic` scheduler [dc3-common/dc3-common-web/src/main/java/io/github/pnoker/common/base/BaseController.java:150-153]().

**Sources:** [dc3-common/dc3-common-log/src/main/resources/logback.xml:1-120](), [dc3-common/dc3-common-web/src/main/java/io/github/pnoker/common/base/BaseController.java:136-163]().

---

## Reactive Web Base and Response Pattern

All REST controllers in the platform are encouraged to implement the `BaseController` interface to leverage standardized reactive utilities and the `R<T>` response wrapper.

### Response Wrapper `R<T>`
The `R<T>` class (Result) is the standard envelope for all API responses. It contains:
*   `code`: A success or error code.
*   `message`: A descriptive message.
*   `data`: The actual payload of type `T`.
*   `requestId`: The unique identifier for the request.

### BaseController Implementation
The `BaseController` provides default methods for common reactive patterns:

| Method | Purpose |
| :--- | :--- |
| `async(Supplier<R<T>>)` | Wraps blocking JDBC/Service calls, running them on `Schedulers.boundedElastic()` while preserving `TenantContext` and `MDC` [dc3-common/dc3-common-web/src/main/java/io/github/pnoker/common/base/BaseController.java:136-163](). |
| `getTenantId()` | Retrieves the current tenant ID from the `PrincipalHeader` in the security context [dc3-common/dc3-common-web/src/main/java/io/github/pnoker/common/base/BaseController.java:72-74](). |
| `requireTenant(...)` | "Fail-closed" check that ensures an entity belongs to the caller's tenant, throwing `NotFoundException` otherwise [dc3-common/dc3-common-web/src/main/java/io/github/pnoker/common/base/BaseController.java:80-85](). |

**Sources:** [dc3-common/dc3-common-web/src/main/java/io/github/pnoker/common/base/BaseController.java:18-177]().

---

## Data Access Layer (DAL) Services

The `dc3-common-dal` module provides shared business logic for common entities like Groups and Labels, which are used across multiple services (e.g., Manager and Data).

### Group and Label Management
*   **GroupServiceImpl**: Handles hierarchical grouping of entities. It includes validation for duplicate names within the same tenant and parent, and prevents deletion of groups that have children or active bindings [dc3-common/dc3-common-dal/src/main/java/io/github/pnoker/common/dal/service/impl/GroupServiceImpl.java:73-105]().
*   **LabelServiceImpl**: Manages entity tagging. It supports color coding and validates that labels are only applied to supported entity types [dc3-common/dc3-common-dal/src/main/java/io/github/pnoker/common/dal/service/impl/LabelServiceImpl.java:67-92]().

### DAL Entity Flow
The following diagram illustrates how the DAL services bridge the gap between Business Objects (BO) and Data Objects (DO) using MapStruct-based builders.

**Entity Transformation Flow**
```mermaid
graph LR
    subgraph "Natural Language Space"
        User["User/Client"]
        Logic["Business Logic"]
    end

    subgraph "Code Entity Space"
        BO["GroupBO / LabelBO"]
        Service["GroupServiceImpl / LabelServiceImpl"]
        Builder["GroupBuilder / LabelBuilder"]
        DO["GroupDO / LabelDO"]
        Manager["GroupManager / LabelManager"]
        DB[("Database")]
    end

    User -- "Request" --> Service
    Service -- "Validates" --> BO
    Service -- "Uses" --> Builder
    Builder -- "buildDOByBO()" --> DO
    Service -- "Calls" --> Manager
    Manager -- "save/update" --> DO
    Manager -- "Persists" --> DB
```
**Sources:** [dc3-common/dc3-common-dal/src/main/java/io/github/pnoker/common/dal/service/impl/GroupServiceImpl.java:64-135](), [dc3-common/dc3-common-dal/src/main/java/io/github/pnoker/common/dal/service/impl/LabelServiceImpl.java:58-121]().

---

## Constants and Enums

IoT-DC3 maintains a strict contract for constants and enums to ensure type safety and consistent serialization.

### Environment Constants
The `EnvironmentConstant` class centralizes profile names and configuration keys used throughout the platform:
*   **Profiles**: `dev`, `test`, `pre`, `pro` [dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/constant/common/EnvironmentConstant.java:35-50]().
*   **System Keys**: `spring.application.name`, `dc3.db.type`, `dc3.driver.tenant` [dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/constant/common/EnvironmentConstant.java:65-180]().

### Indexed Enums
Domain enums follow a standard contract: they must provide a `Byte index` and a static `ofIndex(Byte)` method. This is verified by `IndexedEnumContractTest` to ensure uniqueness and round-trip consistency [dc3-common/dc3-common-constant/src/test/java/io/github/pnoker/common/enums/IndexedEnumContractTest.java:42-53]().

**Sources:** [dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/constant/common/EnvironmentConstant.java:30-225](), [dc3-common/dc3-common-constant/src/test/java/io/github/pnoker/common/enums/IndexedEnumContractTest.java:58-167]().

---

## Initialization and Scheduling

### Application Runners
Microservices use `ApplicationRunner` implementations to perform startup tasks:
*   **DataInitRunner**: Initializes data-related schedules and scans for MyBatis mappers [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/init/DataInitRunner.java:46-61]().
*   **ManagerInitRunner**: Sets up the manager scheduling service [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/init/ManagerInitRunner.java:42-59]().
*   **MqttInitRunner**: Triggers the MQTT batch scheduler if a receiver service is present [dc3-common/dc3-common-mqtt/src/main/java/io/github/pnoker/common/init/MqttInitRunner.java:46-67]().

### Quartz Scheduling
The `QuartzService` provides a unified interface for managing dynamic jobs. It is configured via `QuartzConfig` and supports auto-activation based on the `dc3.quartz.auto-profile` property [dc3-common/dc3-common-quartz/src/main/java/io/github/pnoker/common/config/QuartzConfig.java](), [dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/constant/common/EnvironmentConstant.java:215]().

**Sources:** [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/init/DataInitRunner.java:1-61](), [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/init/ManagerInitRunner.java:1-59](), [dc3-common/dc3-common-mqtt/src/main/java/io/github/pnoker/common/init/MqttInitRunner.java:1-67]().

---

## Thread Pool Configuration

The `dc3-common-thread` module provides a standardized way to configure `ThreadPoolTaskExecutor` instances across the platform.

### Thread Properties
Configuration is driven by `ThreadProperties`, allowing per-service tuning of:
*   `corePoolSize`, `maxPoolSize`, `queueCapacity`, and `keepAliveSeconds` [dc3-common/dc3-common-thread/src/main/java/io/github/pnoker/common/thread/entity/property/ThreadProperties.java]().

**Thread Initialization Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Pool["Executor Pool"]
        Config["Thread Config"]
    end

    subgraph "Code Entity Space"
        TProp["ThreadProperties"]
        TPConfig["ThreadPoolConfig"]
        TInit["ThreadInitRunner"]
        SpringPool["ThreadPoolTaskExecutor"]
    end

    TProp -- "defines" --> Config
    TPConfig -- "creates @Bean" --> SpringPool
    TInit -- "logs status" --> SpringPool
    Pool -- "maps to" --> SpringPool
```

**Sources:** [dc3-common/dc3-common-thread/src/main/java/io/github/pnoker/common/thread/entity/property/ThreadProperties.java:1-30](), [dc3-common/dc3-common-thread/src/main/java/io/github/pnoker/common/config/ThreadPoolConfig.java:1-50]().

---

# Page: Glossary

# Glossary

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
- [dc3-common/dc3-common-agentic/pom.xml](dc3-common/dc3-common-agentic/pom.xml)
- [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/config/ChatClientConfig.java](dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/config/ChatClientConfig.java)
- [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/config/ChatClientFactory.java](dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/config/ChatClientFactory.java)
- [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/config/MessageChatMemoryRepository.java](dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/config/MessageChatMemoryRepository.java)
- [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/entity/model/AgenticMessageContent.java](dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/entity/model/AgenticMessageContent.java)
- [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/service/chat/AgenticChatRequestPreparer.java](dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/service/chat/AgenticChatRequestPreparer.java)
- [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/service/chat/AgenticChatResponseCodec.java](dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/service/chat/AgenticChatResponseCodec.java)
- [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/service/chat/AgenticMessageRecorder.java](dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/service/chat/AgenticMessageRecorder.java)
- [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/service/chat/AgenticPromptBuilder.java](dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/service/chat/AgenticPromptBuilder.java)
- [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/service/impl/AgenticChatServiceImpl.java](dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/service/impl/AgenticChatServiceImpl.java)
- [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/service/runtime/AgenticToolTracingCallback.java](dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/service/runtime/AgenticToolTracingCallback.java)
- [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/service/runtime/AgenticToolTracingCallbackProvider.java](dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/service/runtime/AgenticToolTracingCallbackProvider.java)
- [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/tools/PointValueTool.java](dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/tools/PointValueTool.java)
- [dc3-common/dc3-common-agentic/src/test/java/io/github/pnoker/common/agentic/config/ChatClientConfigTest.java](dc3-common/dc3-common-agentic/src/test/java/io/github/pnoker/common/agentic/config/ChatClientConfigTest.java)
- [dc3-common/dc3-common-agentic/src/test/java/io/github/pnoker/common/agentic/service/chat/AgenticChatResponseCodecTest.java](dc3-common/dc3-common-agentic/src/test/java/io/github/pnoker/common/agentic/service/chat/AgenticChatResponseCodecTest.java)
- [dc3-common/dc3-common-agentic/src/test/java/io/github/pnoker/common/agentic/service/chat/AgenticPromptBuilderTest.java](dc3-common/dc3-common-agentic/src/test/java/io/github/pnoker/common/agentic/service/chat/AgenticPromptBuilderTest.java)
- [dc3-common/dc3-common-agentic/src/test/java/io/github/pnoker/common/agentic/service/runtime/AgenticToolTracingCallbackTest.java](dc3-common/dc3-common-agentic/src/test/java/io/github/pnoker/common/agentic/service/runtime/AgenticToolTracingCallbackTest.java)
- [dc3-common/dc3-common-agentic/src/test/java/io/github/pnoker/common/agentic/tools/PointValueToolTest.java](dc3-common/dc3-common-agentic/src/test/java/io/github/pnoker/common/agentic/tools/PointValueToolTest.java)
- [dc3-common/dc3-common-api/pom.xml](dc3-common/dc3-common-api/pom.xml)
- [dc3-common/dc3-common-auth/pom.xml](dc3-common/dc3-common-auth/pom.xml)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/biz/OAuthMcpRuntimeService.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/biz/OAuthMcpRuntimeService.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/biz/impl/OAuthMcpRuntimeServiceImpl.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/biz/impl/OAuthMcpRuntimeServiceImpl.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/controller/McpManagementController.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/controller/McpManagementController.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/controller/OAuthController.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/controller/OAuthController.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/entity/oauth/McpAuditCommand.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/entity/oauth/McpAuditCommand.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/entity/oauth/McpConnectionRecord.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/entity/oauth/McpConnectionRecord.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/entity/oauth/McpToolRecord.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/entity/oauth/McpToolRecord.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/entity/vo/OAuthClientRegistrationRequestVO.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/entity/vo/OAuthClientRegistrationRequestVO.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/entity/vo/OAuthClientRegistrationResponseVO.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/entity/vo/OAuthClientRegistrationResponseVO.java)
- [dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/mapper/OAuthMcpMapper.java](dc3-common/dc3-common-auth/src/main/java/io/github/pnoker/common/auth/mapper/OAuthMcpMapper.java)
- [dc3-common/dc3-common-auth/src/main/resources/mapping/IdentityAuditLogMapper.xml](dc3-common/dc3-common-auth/src/main/resources/mapping/IdentityAuditLogMapper.xml)
- [dc3-common/dc3-common-auth/src/main/resources/mapping/OAuthMcpMapper.xml](dc3-common/dc3-common-auth/src/main/resources/mapping/OAuthMcpMapper.xml)
- [dc3-common/dc3-common-auth/src/test/java/io/github/pnoker/common/auth/biz/impl/OAuthMcpRuntimeServiceImplTest.java](dc3-common/dc3-common-auth/src/test/java/io/github/pnoker/common/auth/biz/impl/OAuthMcpRuntimeServiceImplTest.java)
- [dc3-common/dc3-common-auth/src/test/java/io/github/pnoker/common/auth/biz/impl/ToolQualityMergeTest.java](dc3-common/dc3-common-auth/src/test/java/io/github/pnoker/common/auth/biz/impl/ToolQualityMergeTest.java)
- [dc3-common/dc3-common-constant/pom.xml](dc3-common/dc3-common-constant/pom.xml)
- [dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/constant/service/AgenticConstant.java](dc3-common/dc3-common-constant/src/main/java/io/github/pnoker/common/constant/service/AgenticConstant.java)
- [dc3-common/dc3-common-dal/pom.xml](dc3-common/dc3-common-dal/pom.xml)
- [dc3-common/dc3-common-data/pom.xml](dc3-common/dc3-common-data/pom.xml)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/DashboardService.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/DashboardService.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/SystemHealthService.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/SystemHealthService.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/alarm/MessageRenderServiceImpl.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/alarm/MessageRenderServiceImpl.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/impl/DashboardServiceImpl.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/impl/DashboardServiceImpl.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/impl/SystemHealthServiceImpl.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/biz/impl/SystemHealthServiceImpl.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/controller/DashboardController.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/controller/DashboardController.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/dashboard/AlertActivityCellVO.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/dashboard/AlertActivityCellVO.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/dashboard/AlertBulkConfirmVO.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/dashboard/AlertBulkConfirmVO.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/dashboard/AlertItemVO.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/dashboard/AlertItemVO.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/dashboard/AlertStatsVO.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/dashboard/AlertStatsVO.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/dashboard/AlertTypeBucketVO.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/dashboard/AlertTypeBucketVO.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/dashboard/LatestPointValueVO.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/dashboard/LatestPointValueVO.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/dashboard/SystemHealthVO.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/dashboard/SystemHealthVO.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/dashboard/TimeseriesPointVO.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/dashboard/TimeseriesPointVO.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/dashboard/TopEntityVO.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/entity/vo/dashboard/TopEntityVO.java)
- [dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/mapper/AlertMapper.java](dc3-common/dc3-common-data/src/main/java/io/github/pnoker/common/data/mapper/AlertMapper.java)
- [dc3-common/dc3-common-data/src/main/resources/mapping/AlertMapper.xml](dc3-common/dc3-common-data/src/main/resources/mapping/AlertMapper.xml)
- [dc3-common/dc3-common-driver/pom.xml](dc3-common/dc3-common-driver/pom.xml)
- [dc3-common/dc3-common-gateway/pom.xml](dc3-common/dc3-common-gateway/pom.xml)
- [dc3-common/dc3-common-gateway/src/main/java/io/github/pnoker/common/gateway/mcp/McpGatewayController.java](dc3-common/dc3-common-gateway/src/main/java/io/github/pnoker/common/gateway/mcp/McpGatewayController.java)
- [dc3-common/dc3-common-gateway/src/main/resources/application-gateway.yml](dc3-common/dc3-common-gateway/src/main/resources/application-gateway.yml)
- [dc3-common/dc3-common-gateway/src/test/java/io/github/pnoker/common/gateway/mcp/McpGatewayControllerTest.java](dc3-common/dc3-common-gateway/src/test/java/io/github/pnoker/common/gateway/mcp/McpGatewayControllerTest.java)
- [dc3-common/dc3-common-gateway/src/test/java/io/github/pnoker/common/gateway/mcp/McpGatewayPropertiesTest.java](dc3-common/dc3-common-gateway/src/test/java/io/github/pnoker/common/gateway/mcp/McpGatewayPropertiesTest.java)
- [dc3-common/dc3-common-manager/pom.xml](dc3-common/dc3-common-manager/pom.xml)
- [dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/entity/vo/TopicVO.java](dc3-common/dc3-common-manager/src/main/java/io/github/pnoker/common/manager/entity/vo/TopicVO.java)
- [dc3-common/dc3-common-model/pom.xml](dc3-common/dc3-common-model/pom.xml)
- [dc3-common/dc3-common-model/src/main/java/io/github/pnoker/common/entity/dto/McpIntrospectResponseDTO.java](dc3-common/dc3-common-model/src/main/java/io/github/pnoker/common/entity/dto/McpIntrospectResponseDTO.java)
- [dc3-common/dc3-common-mqtt/pom.xml](dc3-common/dc3-common-mqtt/pom.xml)
- [dc3-common/dc3-common-public/pom.xml](dc3-common/dc3-common-public/pom.xml)
- [dc3-common/dc3-common-thread/pom.xml](dc3-common/dc3-common-thread/pom.xml)
- [dc3-common/dc3-common-web/pom.xml](dc3-common/dc3-common-web/pom.xml)
- [dc3-common/pom.xml](dc3-common/pom.xml)
- [dc3-db/dc3-db-core/README.md](dc3-db/dc3-db-core/README.md)
- [dc3-db/dc3-db-mariadb/README.md](dc3-db/dc3-db-mariadb/README.md)
- [dc3-db/dc3-db-mysql/README.md](dc3-db/dc3-db-mysql/README.md)
- [dc3-db/dc3-db-mysql/src/main/resources/META-INF/spring.factories](dc3-db/dc3-db-mysql/src/main/resources/META-INF/spring.factories)
- [dc3-db/dc3-db-mysql/src/main/resources/META-INF/spring/org.springframework.boot.autoconfigure.AutoConfiguration.imports](dc3-db/dc3-db-mysql/src/main/resources/META-INF/spring/org.springframework.boot.autoconfigure.AutoConfiguration.imports)
- [dc3-db/dc3-db-postgres/README.md](dc3-db/dc3-db-postgres/README.md)
- [dc3-db/dc3-db-postgres/pom.xml](dc3-db/dc3-db-postgres/pom.xml)
- [dc3-db/dc3-db-postgres/src/main/java/io/github/pnoker/common/config/ActivePostgresProfileConfig.java](dc3-db/dc3-db-postgres/src/main/java/io/github/pnoker/common/config/ActivePostgresProfileConfig.java)
- [dc3-db/dc3-db-postgres/src/main/java/io/github/pnoker/common/config/PostgresDbAutoConfiguration.java](dc3-db/dc3-db-postgres/src/main/java/io/github/pnoker/common/config/PostgresDbAutoConfiguration.java)
- [dc3-db/dc3-db-postgres/src/main/resources/META-INF/spring/org.springframework.boot.autoconfigure.AutoConfiguration.imports](dc3-db/dc3-db-postgres/src/main/resources/META-INF/spring/org.springframework.boot.autoconfigure.AutoConfiguration.imports)
- [dc3-db/dc3-db-tck/README.md](dc3-db/dc3-db-tck/README.md)
- [dc3-driver/dc3-driver-can/src/main/java/io/github/pnoker/driver/service/impl/CanDriverCustomServiceImpl.java](dc3-driver/dc3-driver-can/src/main/java/io/github/pnoker/driver/service/impl/CanDriverCustomServiceImpl.java)
- [dc3-driver/dc3-driver-http/src/main/java/io/github/pnoker/driver/service/impl/HttpDriverCustomServiceImpl.java](dc3-driver/dc3-driver-http/src/main/java/io/github/pnoker/driver/service/impl/HttpDriverCustomServiceImpl.java)
- [dc3-driver/dc3-driver-listening-virtual/pom.xml](dc3-driver/dc3-driver-listening-virtual/pom.xml)
- [dc3-driver/dc3-driver-modbus-tcp/pom.xml](dc3-driver/dc3-driver-modbus-tcp/pom.xml)
- [dc3-driver/dc3-driver-mqtt/pom.xml](dc3-driver/dc3-driver-mqtt/pom.xml)
- [dc3-driver/dc3-driver-opc-da/pom.xml](dc3-driver/dc3-driver-opc-da/pom.xml)
- [dc3-driver/dc3-driver-opc-ua/pom.xml](dc3-driver/dc3-driver-opc-ua/pom.xml)
- [dc3-driver/dc3-driver-plcs7/pom.xml](dc3-driver/dc3-driver-plcs7/pom.xml)
- [dc3-driver/dc3-driver-virtual/pom.xml](dc3-driver/dc3-driver-virtual/pom.xml)
- [dc3-driver/pom.xml](dc3-driver/pom.xml)
- [dc3-gateway/pom.xml](dc3-gateway/pom.xml)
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
- [dc3/bin/changelog.py](dc3/bin/changelog.py)
- [dc3/doc/CHANGE.md](dc3/doc/CHANGE.md)
- [dc3/doc/DEPLOYMENT.md](dc3/doc/DEPLOYMENT.md)
- [dc3/doc/README.md](dc3/doc/README.md)
- [dc3/doc/TITLE.md](dc3/doc/TITLE.md)
- [dc3/doc/USAGE.md](dc3/doc/USAGE.md)
- [docs/design/mq-abstraction.md](docs/design/mq-abstraction.md)
- [docs/design/tsdb-abstraction.md](docs/design/tsdb-abstraction.md)
- [pom.xml](pom.xml)

</details>



This glossary provides definitions for codebase-specific terms, jargon, and domain concepts used throughout the IoT-DC3 platform. It serves as a technical reference for onboarding engineers to bridge the gap between industrial IoT domain knowledge and the specific architectural implementation of this platform.

## Core System Entities

### Device
A physical or logical entity that provides data or accepts commands. In IoT-DC3, a `Device` is an instance of a `Profile` and is associated with a specific `Driver`.
*   **Implementation**: Represented by the `Device` model in `dc3-common-model`.
*   **Sources**: [AGENTS.md:36-36](), [README.md:97-110]()

### Driver
A protocol adapter responsible for communicating with field devices. Drivers are built using the `dc3-common-driver` SDK and handle the translation between protocol-specific payloads (e.g., Modbus, OPC UA) and the internal IoT-DC3 data format.
*   **Implementation**: Modules under `dc3-driver/` (e.g., `dc3-driver-mqtt`, `dc3-driver-modbus-tcp`).
*   **Sources**: [dc3-driver/pom.xml:31-33](), [AGENTS.md:39-39]()

### Profile
A template or blueprint that defines a set of `Points` (data points). Multiple `Devices` can share the same `Profile` to inherit its data structure and configuration.
*   **Implementation**: Managed by `dc3-center-manager`.
*   **Sources**: [AGENTS.md:36-36]()

### Point
The smallest unit of telemetry data, representing a single sensor value or state (e.g., temperature, humidity, switch status).
*   **Implementation**: Defined in `dc3-common-model` and collected by drivers.
*   **Sources**: [AGENTS.md:36-36](), [dc3-center/dc3-center-data/pom.xml:31-34]()

## Architectural Concepts

### Agentic Center
An AI-powered orchestration layer based on **Spring AI**. it enables natural-language interaction with the IoT platform, allowing Large Language Models (LLMs) to query device data and execute commands via Tool Calling.
*   **Key Classes**: `AgenticChatServiceImpl` [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/service/impl/AgenticChatServiceImpl.java:1-30](), `ChatClientConfig` [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/config/ChatClientConfig.java:1-25]().
*   **Sources**: [README.md:112-123](), [AGENTS.md:38-38]()

### Facade
A design pattern used for inter-service communication. All cross-service calls (e.g., between `dc3-center-data` and `dc3-center-manager`) must go through a `Facade` interface, typically implemented using gRPC.
*   **Module**: `dc3-common-facade` and `dc3-common-facade-grpc`.
*   **Sources**: [README.md:88-90](), [AGENTS.md:49-49]()

### Multi-Tenancy
A hard requirement where data and access are isolated by `tenantId`. Isolation is enforced across the database (PostgreSQL), cache (Redis), and API layers.
*   **Implementation**: `TenantOwned` marker interface in `dc3-common-public`.
*   **Sources**: [AGENTS.md:115-122](), [README.md:134-139]()

## Domain to Code Mapping

The following diagrams illustrate how natural language concepts map to specific code entities and service boundaries.

### Telemetry Data Flow
Title: "Telemetry Data Path: Device to Storage"
```mermaid
graph TD
    subgraph "Field Layer"
        "Physical Device" -- "Protocol (Modbus/MQTT)" --> DRV["dc3-driver-*"]
    end

    subgraph "Driver SDK (dc3-common-driver)"
        DRV -->|"PointValue"| MQ_PUB["MqTopic (Logical Topic)"]
    end

    subgraph "Messaging Layer"
        MQ_PUB -->|"AMQP/Kafka"| MQ_BROKER["Message Broker (RabbitMQ)"]
    end

    subgraph "Center Layer"
        MQ_BROKER --> DATA_SVC["dc3-center-data"]
        DATA_SVC -->|"TsdbStore SPI"| TSDB["Time-Series DB (TimescaleDB)"]
    end
```
**Sources**: [dc3-center/dc3-center-data/pom.xml:31-34](), [README.md:134-136](), [AGENTS.md:58-60]()

### AI Command Execution
Title: "AI Agentic Tool Calling Flow"
```mermaid
graph LR
    subgraph "Client Space"
        User["Natural Language Query"] --> WEB["dc3-web (Vue 3)"]
    end

    subgraph "Agentic Center (dc3-center-agentic)"
        WEB --> AGENT["AgenticChatServiceImpl"]
        AGENT -->|"Spring AI"| LLM["Large Language Model"]
        LLM -->|"Tool Call"| TOOL["DeviceControlTool"]
    end

    subgraph "Manager & Data Centers"
        TOOL -->|"gRPC Facade"| MGR["dc3-center-manager"]
        TOOL -->|"gRPC Facade"| DATA["dc3-center-data"]
    end
```
**Sources**: [README.md:112-123](), [AGENTS.md:38-38](), [dc3-common/dc3-common-agentic/src/main/java/io/github/pnoker/common/agentic/service/impl/AgenticChatServiceImpl.java:1-30]()

## Technical Terms & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **BO** | Business Object. Used within the `Service` layer for business logic. | `BaseBO` [AGENTS.md:90-90]() |
| **DO** | Data Object. Used by MyBatis-Plus `Mapper` for database persistence. | `BaseMapper<DO>` [AGENTS.md:79-80]() |
| **VO** | View Object. The data shape returned by REST `Controllers`. | `BaseVO` [AGENTS.md:90-90]() |
| **MCP** | Model Context Protocol. Used for AI agent tool integration. | `McpGatewayController` [dc3-common/dc3-common-gateway/src/main/java/io/github/pnoker/common/gateway/mcp/McpGatewayController.java:1-25]() |
| **TSDB** | Time-Series Database. Pluggable storage for point values. | `dc3-tsdb` [AGENTS.md:59-59]() |
| **MQ** | Message Queue. Pluggable abstraction for service communication. | `dc3-mq` [AGENTS.md:58-58]() |
| **DAL** | Data Access Layer. Shared services for groups and labels. | `dc3-common-dal` [AGENTS.md:85-85]() |

**Sources**: [AGENTS.md:73-81](), [AGENTS.md:85-93](), [README.md:88-90]()