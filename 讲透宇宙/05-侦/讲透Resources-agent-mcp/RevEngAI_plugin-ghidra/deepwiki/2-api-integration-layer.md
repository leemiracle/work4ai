<!-- source: DeepWiki mcp.deepwiki.com · repo RevEngAI/plugin-ghidra · page 2 API Integration Layer · fetched 2026-11-16 -->

# API Integration Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiImplementation.java](src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiImplementation.java)
- [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiInterface.java](src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiInterface.java)
- [src/test/java/ai/reveng/toolkit/ghidra/core/services/api/SdkSchemaTest.java](src/test/java/ai/reveng/toolkit/ghidra/core/services/api/SdkSchemaTest.java)

</details>



The API Integration Layer provides the abstraction and implementation for communication between the RevEng.AI Ghidra plugin and the RevEng.AI backend portal. It isolates Ghidra-specific UI logic from network operations by offering a strictly typed Java interface (`TypedApiInterface`), a concrete HTTP client wrapper (`TypedApiImplementation`), a rich set of domain records and enums, and comprehensive stubs for testing.

For detailed information, refer to the child pages:
- [TypedApiInterface Contract](#2.1)
- [TypedApiImplementation (HTTP/SDK Client)](#2.2)
- [API Domain Types](#2.3)
- [Mock and Test API Implementations](#2.4)

```mermaid
graph TD
    sub5["Code Entity Space"]
        sub5 --> A[TypedApiInterface]
        sub5 --> B[TypedApiImplementation]
        sub5 --> C[SdkSchemaTest]
        sub5 --> D[AnalysisID]
        sub5 --> E[FunctionID]
        sub5 --> F[BinaryHash]
    sub6["Natural Language Space"]
        sub6 --> G["API Contract"]
        sub6 --> H["HTTP Client"]
        sub6 --> I["Schema Tests"]
        sub6 --> J["Boxed ID Records"]
    G --> A
    H --> B
    I --> C
    J --> D
    J --> E
    J --> F
```
Sources: [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiInterface.java:32-46](), [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiImplementation.java:42-106](), [src/test/java/ai/reveng/toolkit/ghidra/core/services/api/SdkSchemaTest.java:18-68]()

---

## 2.1 TypedApiInterface Contract

The `TypedApiInterface` defines the complete API surface exposed to core services. It avoids primitive obsession by enforcing boxed type records (such as `AnalysisID`, `FunctionID`, and `BinaryHash`) for identifiers and parameters. 

For complete details on operation signatures, default methods, and SDK schema validation tests, see [TypedApiInterface Contract](#2.1).

Sources: [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiInterface.java:32-144](), [src/test/java/ai/reveng/toolkit/ghidra/core/services/api/SdkSchemaTest.java:18-68]()

---

## 2.2 TypedApiImplementation (HTTP/SDK Client)

`TypedApiImplementation` provides the concrete implementation of `TypedApiInterface` utilizing the generated `ai.reveng:sdk` client libraries (`AnalysesCoreApi`, `ConfigApi`, `SearchApi`, etc.). It configures timeouts, User-Agent headers mirroring Ghidra runtime details, and logging interceptors for debugging network traffic.

For endpoint-by-endpoint mappings, pagination limits, timeout configurations, and error handling specifics, see [TypedApiImplementation (HTTP/SDK Client)](#2.2).

```mermaid
graph TD
    sub3["Code Entity Space"]
        sub3 --> A[TypedApiImplementation]
        sub3 --> B[AnalysesCoreApi]
        sub3 --> C[FunctionsCoreApi]
        sub3 --> D[DataTypesApi]
        sub3 --> E[LoggingInterceptor]
    sub4["Natural Language Space"]
        sub4 --> F["HTTP Client Wrapper"]
        sub4 --> G["Core Analysis SDK"]
        sub4 --> H["Functions SDK"]
        sub4 --> I["Data Types SDK"]
        sub4 --> J["Request/Response Logger"]
    F --> A
    G --> B
    H --> C
    I --> D
    J --> E
```
Sources: [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiImplementation.java:42-106]()

---

## 2.3 API Domain Types

The API integration layer defines several lightweight Java records and enums to represent backend entities safely. These include `AnalysisID`, `FunctionID`, `BinaryHash`, along with higher-level structures like `FunctionInfo`, `FunctionDetails`, `FunctionMatch`, and `AnalysisStatus`.

For a complete catalogue of domain records, helper classes, and custom exceptions, see [API Domain Types](#2.3).

Sources: [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiInterface.java:34-46]()

---

## 2.4 Mock and Test API Implementations

To facilitate unit and integration testing without requiring a live RevEng.AI backend connection, the plugin supplies mock implementations such as `MockApi` and `UnimplementedAPI`. These stubs allow deterministic test execution for dialogs, windows, and synchronization workflows.

For details on test stubs and test harness integration, see [Mock and Test API Implementations](#2.4).

Sources: [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/TypedApiInterface.java:32-144]()

---

