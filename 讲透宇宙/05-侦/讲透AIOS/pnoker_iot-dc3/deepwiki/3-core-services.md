<!-- source: DeepWiki mcp.deepwiki.com · repo pnoker/iot-dc3 · page 3 Core Services · fetched 2026-11-16 -->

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

