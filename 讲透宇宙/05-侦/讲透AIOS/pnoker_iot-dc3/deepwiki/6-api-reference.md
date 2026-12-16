<!-- source: DeepWiki mcp.deepwiki.com · repo pnoker/iot-dc3 · page 6 API Reference · fetched 2026-11-16 -->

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

