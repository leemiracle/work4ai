<!-- source: DeepWiki mcp.deepwiki.com · repo pnoker/iot-dc3 · page 10 Common Libraries · fetched 2026-11-16 -->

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

