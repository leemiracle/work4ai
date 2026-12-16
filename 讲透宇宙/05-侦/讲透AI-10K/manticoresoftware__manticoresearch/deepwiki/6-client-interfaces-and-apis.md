<!-- source: DeepWiki mcp.deepwiki.com · repo manticoresoftware/manticoresearch · page 6 Client Interfaces and APIs · fetched 2026-11-19 -->

# Client Interfaces and APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/libsphinxclient/CMakeLists.txt](api/libsphinxclient/CMakeLists.txt)
- [api/libsphinxclient/smoke.cmake](api/libsphinxclient/smoke.cmake)
- [api/libsphinxclient/smoke_data.csv](api/libsphinxclient/smoke_data.csv)
- [api/libsphinxclient/smoke_ref.txt](api/libsphinxclient/smoke_ref.txt)
- [api/libsphinxclient/smoke_test.conf](api/libsphinxclient/smoke_test.conf)
- [api/libsphinxclient/sphinxclient.c](api/libsphinxclient/sphinxclient.c)
- [api/libsphinxclient/sphinxclient.h](api/libsphinxclient/sphinxclient.h)
- [api/libsphinxclient/test.c](api/libsphinxclient/test.c)
- [api/ruby/lib/sphinx/client.rb](api/ruby/lib/sphinx/client.rb)
- [api/ruby/lib/sphinx/request.rb](api/ruby/lib/sphinx/request.rb)
- [api/sphinxapi.php](api/sphinxapi.php)
- [cmake/fixup_test_name.cmake](cmake/fixup_test_name.cmake)
- [src/accumulator.cpp](src/accumulator.cpp)
- [src/accumulator.h](src/accumulator.h)
- [src/client_task_info.cpp](src/client_task_info.cpp)
- [src/client_task_info.h](src/client_task_info.h)
- [src/net_action_accept.cpp](src/net_action_accept.cpp)
- [src/netreceive_api.cpp](src/netreceive_api.cpp)
- [src/netreceive_api.h](src/netreceive_api.h)
- [src/netreceive_http.cpp](src/netreceive_http.cpp)
- [src/netreceive_http.h](src/netreceive_http.h)
- [src/netreceive_ql.cpp](src/netreceive_ql.cpp)
- [src/netreceive_ql.h](src/netreceive_ql.h)
- [src/networking_daemon.cpp](src/networking_daemon.cpp)
- [src/networking_daemon.h](src/networking_daemon.h)
- [src/searchdaemon.cpp](src/searchdaemon.cpp)
- [src/searchdaemon.h](src/searchdaemon.h)
- [src/searchdhttp.cpp](src/searchdhttp.cpp)
- [src/searchdreplication.cpp](src/searchdreplication.cpp)
- [src/searchdreplication.h](src/searchdreplication.h)
- [src/task_info.cpp](src/task_info.cpp)
- [src/task_info.h](src/task_info.h)

</details>



This page provides a high-level overview of the various ways clients can interact with Manticore Search. Manticore supports multiple protocols and APIs, ranging from standard SQL interfaces to RESTful JSON endpoints and legacy binary protocols.

## Overview of Connectivity

Manticore Search acts as a server daemon (`searchd`) that listens on specific ports for incoming client connections. The networking core, implemented in `CSphNetLoop`, manages these listeners and dispatches connections to appropriate protocol handlers [src/networking_daemon.cpp:111-140]().

### Supported Protocols and Ports

The `ListenerDesc_t` structure defines the properties of a listener, including the protocol type (`Proto_e`) and port [src/searchdaemon.h:188-198]().

| Protocol | Default Port | Internal Identifier | Description |
| :--- | :--- | :--- | :--- |
| **MySQL (SphinxQL)** | `9306` | `Proto_e::MYSQL41` | SQL interface using MySQL wire protocol. |
| **HTTP JSON API** | `9308` | `Proto_e::HTTP` | RESTful API for search, CRUD, and bulk ops. |
| **Binary Protocol** | `9312` | `Proto_e::SPHINX` | Legacy native SphinxAPI protocol. |

Sources: [src/searchdaemon.h:105-106](), [src/searchdaemon.h:188-198](), [src/net_action_accept.cpp:117-148]()

---

## 6.1 MySQL Protocol and SphinxQL
The MySQL protocol interface allows Manticore to be treated as a standard MySQL server. This is the primary and recommended way to interact with the engine using SQL.

*   **Implementation**: Handled by `SqlServe` and logic in `netreceive_ql.cpp` [src/netreceive_ql.cpp:188-263](). It implements the MySQL handshake, packet framing (e.g., `SQLPacketHeader_c`), and command processing [src/netreceive_ql.cpp:162-182]().
*   **Dialect**: Uses **SphinxQL**, a subset of SQL optimized for full-text search.
*   **Features**: Supports MySQL-specific features like `SERVER_STATUS_AUTOCOMMIT` and compressed protocols (`zlib`, `zstd`) [src/netreceive_ql.cpp:13-15](), [src/netreceive_ql.cpp:188-193]().

For details, see [MySQL Protocol and SphinxQL](#6.1).

Sources: [src/netreceive_ql.cpp:1-263](), [src/net_action_accept.cpp:120]()

---

## 6.2 HTTP JSON API
The HTTP interface provides a RESTful way to interact with Manticore, making it easily accessible from web environments and languages without native MySQL drivers.

*   **Endpoints**: Routes are defined in `StrToHttpEndpoint`, including `/sql`, `/json/search`, `/json/bulk`, and Elasticsearch-compatible `/_bulk` [src/searchdhttp.cpp:163-192]().
*   **Handling**: The `HttpServe` function in `netreceive_http.cpp` manages the lifecycle of an HTTP connection, including SSL termination via `MakeSecureLayer` [src/netreceive_http.cpp:126-175]().
*   **Parsing**: The `HttpRequestParser_c` handles header parsing and identifies if a request is a "buddy" query [src/netreceive_http.cpp:179-240]().

For details, see [HTTP JSON API](#6.2).

Sources: [src/searchdhttp.cpp:157-192](), [src/netreceive_http.cpp:126-266]()

---

## 6.3 Binary Protocol (SphinxAPI)
The Binary Protocol is the legacy native protocol. While still supported for backward compatibility, users are encouraged to migrate to SphinxQL or REST APIs [api/sphinxapi.php:18-29]().

*   **Command Set**: Commands are enumerated in `SearchdCommand_e`, such as `SEARCHD_COMMAND_SEARCH` and `SEARCHD_COMMAND_UPDATE` [src/searchdaemon.cpp:50-53]().
*   **Versioning**: Protocol versions are strictly tracked via `SearchdCommandV_e` (e.g., `VER_COMMAND_SEARCH = 0x127`) [src/searchdaemon.h:145-164]().
*   **Handling**: Dispatched via `ApiServe` in the networking layer [src/net_action_accept.cpp:134-136]().

For details, see [Binary Protocol (SphinxAPI)](#6.3).

Sources: [src/searchdaemon.h:145-164](), [src/searchdaemon.cpp:50-60](), [api/sphinxapi.php:37-43]()

---

## 6.4 MySQL Storage Engine (ha_sphinx)
`ha_sphinx` is a storage engine plugin for MySQL/MariaDB. It allows users to run "federated" queries where MySQL handles the JOINs and general SQL logic, while Manticore handles the full-text heavy lifting.

*   **Mechanism**: It acts as a client to `searchd`, translating MySQL internal handler calls into the Manticore binary protocol.
*   **Location**: Source code is located in the `mysqlse/` directory.

For details, see [MySQL Storage Engine (ha_sphinx)](#6.4).

---

## 6.5 Client Libraries
Manticore maintains official client libraries that abstract the underlying protocols.

*   **Implementation**: Libraries like `libsphinxclient` (C) and `sphinxapi.php` implement the binary protocol framing, including 64-bit integer packing (`sphPackI64`) and result set unpacking [api/sphinxapi.php:151-197](), [api/libsphinxclient/sphinxclient.c:206-260]().
*   **Legacy Warning**: Most libraries now contain warnings recommending the use of SphinxQL or REST APIs over the native SphinxAPI [api/libsphinxclient/sphinxclient.c:13-16]().

For details, see [Client Libraries](#6.5).

Sources: [api/sphinxapi.php:1-60](), [api/libsphinxclient/sphinxclient.c:1-200]()

---

## Architectural Mapping

### Protocol Dispatch Flow
This diagram shows how `searchd` accepts connections and routes them to the correct handler based on the protocol probe.

```mermaid
graph TD
    subgraph "Networking Layer"
        NL["CSphNetLoop::Impl_c"]
        ACC["NetActionAccept_c::ProcessAccept"]
        PROBE["AsyncNetBuffer_c::Probe()"]
    end

    subgraph "Protocol Handlers"
        SQL["SqlServe (netreceive_ql.cpp)"]
        HTTP["HttpServe (netreceive_http.cpp)"]
        API["ApiServe (netreceive_api.cpp)"]
    end

    subgraph "Internal Logic"
        SH["search_handler.cpp"]
        ACCUM["RtAccum_t (accumulator.cpp)"]
    end

    NL --> ACC
    ACC --> PROBE
    PROBE -- "Proto_e::MYSQL41" --> SQL
    PROBE -- "Proto_e::HTTP" --> HTTP
    PROBE -- "Proto_e::SPHINX" --> API

    SQL --> SH
    HTTP --> SH
    API --> SH
    SH --> ACCUM
```

Sources: [src/networking_daemon.cpp:141-150](), [src/net_action_accept.cpp:112-148](), [src/accumulator.cpp:30-52]()

### Client-Server Command Mapping
Associating client-side library constants with the server-side command dispatcher.

```mermaid
graph LR
    subgraph "Client Library (api/libsphinxclient)"
        C_SEARCH["SEARCHD_COMMAND_SEARCH (0)"]
        C_EXCERPT["SEARCHD_COMMAND_EXCERPT (1)"]
        C_STATUS["SEARCHD_COMMAND_STATUS (5)"]
    end

    subgraph "Server Dispatch (src/searchdaemon.cpp)"
        S_CMD["szCommand(int)"]
        S_LIST["g_sCommands[]"]
        S_SEARCH["'command_search'"]
        S_EXCERPT["'command_excerpt'"]
        S_STATUS["'command_status'"]
    end

    C_SEARCH -- "OP 0" --> S_CMD
    C_EXCERPT -- "OP 1" --> S_CMD
    C_STATUS -- "OP 5" --> S_CMD
    S_CMD --> S_LIST
    S_LIST --> S_SEARCH
    S_LIST --> S_EXCERPT
    S_LIST --> S_STATUS
```

Sources: [api/libsphinxclient/sphinxclient.c:73-81](), [src/searchdaemon.cpp:50-60]()

---

