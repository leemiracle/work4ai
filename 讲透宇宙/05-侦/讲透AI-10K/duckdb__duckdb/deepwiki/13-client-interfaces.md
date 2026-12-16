<!-- source: DeepWiki mcp.deepwiki.com · repo duckdb/duckdb · page 13 Client Interfaces · fetched 2026-11-19 -->

# Client Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/common/adbc/CMakeLists.txt](src/common/adbc/CMakeLists.txt)
- [src/common/adbc/adbc.cpp](src/common/adbc/adbc.cpp)
- [src/common/adbc/nanoarrow/allocator.cpp](src/common/adbc/nanoarrow/allocator.cpp)
- [src/common/adbc/nanoarrow/metadata.cpp](src/common/adbc/nanoarrow/metadata.cpp)
- [src/common/adbc/nanoarrow/schema.cpp](src/common/adbc/nanoarrow/schema.cpp)
- [src/include/duckdb.h](src/include/duckdb.h)
- [src/include/duckdb/common/adbc/adbc-init.hpp](src/include/duckdb/common/adbc/adbc-init.hpp)
- [src/include/duckdb/common/adbc/adbc.h](src/include/duckdb/common/adbc/adbc.h)
- [src/include/duckdb/common/adbc/adbc.hpp](src/include/duckdb/common/adbc/adbc.hpp)
- [src/include/duckdb/common/adbc/single_batch_array_stream.hpp](src/include/duckdb/common/adbc/single_batch_array_stream.hpp)
- [src/include/duckdb/common/adbc/wrappers.hpp](src/include/duckdb/common/adbc/wrappers.hpp)
- [src/include/duckdb/common/arrow/arrow.hpp](src/include/duckdb/common/arrow/arrow.hpp)
- [src/include/duckdb/main/capi/extension_api.hpp](src/include/duckdb/main/capi/extension_api.hpp)
- [src/include/duckdb_extension.h](src/include/duckdb_extension.h)
- [test/api/adbc/CMakeLists.txt](test/api/adbc/CMakeLists.txt)
- [test/api/adbc/driver_manager.cpp](test/api/adbc/driver_manager.cpp)
- [test/api/adbc/driver_manager.h](test/api/adbc/driver_manager.h)
- [test/api/adbc/test_adbc.cpp](test/api/adbc/test_adbc.cpp)

</details>



## Purpose and Scope

DuckDB’s client interfaces provide entry points for applications and tools to use the database. This parent page surveys the C API (v1 and v2), C++ API, command-line shell, Arrow integration, and Swift package; it links to child pages for implementation details. The supplied source excerpts document the C API’s version controls, the C extension API’s function-pointer structure, and the ADBC driver’s initialization and Arrow stream interfaces. [src/include/duckdb.h:65-115]()[src/include/duckdb_extension.h:86-115]()[src/common/adbc/adbc.cpp:43-120]()

For details, see the child pages: [C API (v1)](#13.1), [C API v2 and the api_spec Generator](#13.2), [C++ API](#13.3), [Command-Line Shell](#13.4), [Arrow Integration](#13.5), and [Swift Package](#13.6).

Sources: [src/include/duckdb.h:65-115](), [src/include/duckdb_extension.h:86-115](), [src/common/adbc/adbc.cpp:43-120]()

## Architecture Overview

The interfaces covered here represent different ways to reach DuckDB or exchange data with it. The C API declares database and connection handles, while the C extension header defines a function-pointer interface. The ADBC driver exposes database, connection, and statement operations and uses Arrow structures for streamed results. [src/include/duckdb.h:143-146]()[src/include/duckdb_extension.h:97-125]()[src/common/adbc/adbc.cpp:54-81]()[src/include/duckdb/common/adbc/adbc.h:74-146]()

Title: "Client Interfaces and Code Entities"

```mermaid
graph TB
    subgraph "Client_Interfaces"
        CAPI["C API: duckdb.h"]
        ExtensionAPI["C extension API: duckdb_extension.h"]
        ADBC["ADBC driver: duckdb_adbc_init"]
        Arrow["Arrow C Stream: ArrowArrayStream"]
    end

    subgraph "Code_Entities"
        Database["duckdb_database"]
        Connection["duckdb_connection"]
        Driver["AdbcDriver"]
        Statement["AdbcStatement"]
        Stream["ArrowArrayStream"]
    end

    CAPI --> Database
    CAPI --> Connection
    ExtensionAPI --> Database
    ExtensionAPI --> Connection
    ADBC --> Driver
    Driver --> Connection
    Driver --> Statement
    Statement --> Stream
    Arrow --> Stream
```

Sources: [src/include/duckdb.h:143-146](), [src/include/duckdb_extension.h:99-125](), [src/common/adbc/adbc.cpp:43-81](), [src/include/duckdb/common/adbc/adbc.h:112-146]()

Title: "ADBC Operations and Arrow Stream Entities"

```mermaid
graph LR
    App["Application"]
    Init["duckdb_adbc_init"]
    Driver["AdbcDriver"]
    DBNew["DatabaseNew"]
    ConnNew["ConnectionNew"]
    Stmt["StatementExecuteQuery"]
    Result["ArrowArrayStream"]
    Schema["ArrowSchema"]
    Array["ArrowArray"]

    App --> Init
    Init --> Driver
    Driver --> DBNew
    Driver --> ConnNew
    ConnNew --> Stmt
    Stmt --> Result
    Result --> Schema
    Result --> Array
```

Sources: [src/common/adbc/adbc.cpp:43-81](), [src/include/duckdb/common/adbc/adbc.hpp:108-135](), [src/include/duckdb/common/adbc/adbc.h:74-146]()

---

## 13.1. C API (v1)

The C API header, `duckdb.h`, defines a C-compatible API surface with version-selection macros and opaque handles, including `duckdb_database` and `duckdb_connection`. The header also controls whether deprecated or unstable API surfaces are enabled. [src/include/duckdb.h:65-115]()[src/include/duckdb.h:143-146]()

The extension-facing header, `duckdb_extension.h`, includes `duckdb.h` and defines a function-pointer structure for forwarding API calls. Its comments describe version targeting and the extension API’s supported version range. For details, see [C API (v1)](#13.1). [src/include/duckdb_extension.h:38-89]()[src/include/duckdb_extension.h:96-125]()

Sources: [src/include/duckdb.h:65-115](), [src/include/duckdb.h:143-146](), [src/include/duckdb_extension.h:38-89](), [src/include/duckdb_extension.h:96-125]()

---

## 13.2. C API v2 and the api_spec Generator

The child page covers the next-generation C API, its function tables, and the `api_spec/` and `capigen` generation workflow. The supplied excerpts show the v1 C API header and extension function-pointer structure, but do not include the v2 headers or generator implementation. For details, see [C API v2 and the api_spec Generator](#13.2).

Sources: [src/include/duckdb.h:65-85](), [src/include/duckdb_extension.h:96-115]()

---

## 13.3. C++ API

The C++ wrapper and the internal C++ client classes are covered by the child page. The supplied excerpts do not include the `tools/cpp` implementation, so this page does not describe its classes or packaging. For details, see [C++ API](#13.3).

Sources: [src/include/duckdb.h:143-146]()

---

## 13.4. Command-Line Shell

The command-line shell is covered by the child page, including its shell commands, rendering, and interactive behavior. The supplied excerpts do not include shell source files, so this overview does not characterize the implementation. For details, see [Command-Line Shell](#13.4).

Sources: [src/include/duckdb.h:143-146]()

---

## 13.5. Arrow Integration

DuckDB’s provided Arrow interface definitions include `ArrowSchema`, `ArrowArray`, and `ArrowArrayStream`. The stream carries callbacks for retrieving a schema and successive arrays, reporting an error, and releasing stream resources. [src/include/duckdb/common/adbc/adbc.h:74-146]()

The ADBC implementation includes Arrow-related components and assigns statement execution to driver function pointers; its test code executes statements into an `ArrowArrayStream`. For details on Arrow table functions, conversion, metadata, and result export, see [Arrow Integration](#13.5). [src/common/adbc/adbc.cpp:7-24]()[src/common/adbc/adbc.cpp:56-81]()[test/api/adbc/test_adbc.cpp:99-112]()

Sources: [src/include/duckdb/common/adbc/adbc.h:74-146](), [src/common/adbc/adbc.cpp:7-24](), [src/common/adbc/adbc.cpp:56-81](), [test/api/adbc/test_adbc.cpp:99-112]()

---

## 13.6. Swift Package

The Swift package and its native API are covered by the child page. The supplied excerpts do not include Swift package files, so this overview does not describe its implementation or supported platforms. For details, see [Swift Package](#13.6).

Sources: [src/include/duckdb.h:143-146]()

---

