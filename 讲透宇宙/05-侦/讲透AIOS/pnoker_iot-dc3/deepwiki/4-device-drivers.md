<!-- source: DeepWiki mcp.deepwiki.com · repo pnoker/iot-dc3 · page 4 Device Drivers · fetched 2026-11-16 -->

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

