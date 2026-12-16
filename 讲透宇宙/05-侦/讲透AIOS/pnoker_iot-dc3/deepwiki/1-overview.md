<!-- source: DeepWiki mcp.deepwiki.com · repo pnoker/iot-dc3 · page 1 Overview · fetched 2026-11-16 -->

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

