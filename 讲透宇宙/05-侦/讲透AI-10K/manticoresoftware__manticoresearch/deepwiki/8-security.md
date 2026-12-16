<!-- source: DeepWiki mcp.deepwiki.com · repo manticoresoftware/manticoresearch · page 8 Security · fetched 2026-11-19 -->

# Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/accumulator.cpp](src/accumulator.cpp)
- [src/accumulator.h](src/accumulator.h)
- [src/auth/auth_proto_http.cpp](src/auth/auth_proto_http.cpp)
- [src/auth/auth_proto_mysql.cpp](src/auth/auth_proto_mysql.cpp)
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
- [src/searchdssl.cpp](src/searchdssl.cpp)
- [src/searchdssl.h](src/searchdssl.h)
- [src/searchdssl_stub.cpp](src/searchdssl_stub.cpp)
- [src/task_info.cpp](src/task_info.cpp)
- [src/task_info.h](src/task_info.h)
- [test/clt-tests/buddy-plugins/test-auth-action-read.rec](test/clt-tests/buddy-plugins/test-auth-action-read.rec)
- [test/clt-tests/buddy-plugins/test-auth-mysql.rec](test/clt-tests/buddy-plugins/test-auth-mysql.rec)

</details>



Manticore Search implements security through a multi-layered approach involving connection encryption (SSL/TLS), protocol-specific authentication, and granular access control. Security configurations are primarily managed within the `searchd` daemon and its listeners.

## Authentication and Authorization
Manticore supports multiple authentication mechanisms depending on the protocol used (SphinxQL, HTTP, or Binary API). The system manages users and permissions through an internal `auth.json` storage format and provides granular control over read/write operations.

*   **MySQL Protocol**: Implements the MySQL native password authentication flow [src/netreceive_ql.cpp:19-20]().
*   **HTTP Protocol**: Supports Basic and Bearer token authentication [src/searchdhttp.cpp:32-33]().
*   **Binary API**: Includes decryption and user validation logic [src/netreceive_api.cpp:143-150]().
*   **Permissions**: Access can be restricted at the listener level (e.g., read-only listeners) or through user-specific grants.

For details, see [Authentication and Authorization](#8.1).

## SSL/TLS and Encryption
Encryption is provided for both client-to-server communication and inter-daemon communication (e.g., replication). Manticore uses OpenSSL to handle secure layers.

*   **Listener Configuration**: SSL can be enabled for specific listeners by setting the protocol to `HTTPS` or enabling SSL for MySQL/Binary ports [src/searchdaemon.h:188-198]().
*   **Certificate Management**: The daemon supports both external PEM certificates and the ability to generate in-memory self-signed certificates for quick setup [src/searchdssl.cpp:209-215]().
*   **Inter-daemon Security**: Used for Galera replication and distributed search agents to ensure data integrity across the cluster [src/searchdreplication.cpp:23-26]().

For details, see [SSL/TLS and Encryption](#8.2).

## Access Control
Access control is enforced at the network layer and the session layer.

| Feature | Implementation | Code Reference |
| :--- | :--- | :--- |
| **Read-Only Mode** | Configurable per listener to prevent DDL/DML | [src/searchdaemon.h:197]() |
| **VIP Connections** | Reserved slots for administrative access during high load | [src/net_action_accept.cpp:179-182]() |
| **Maxed Out Protection** | Dismisses non-essential clients when connection limits are reached | [src/netreceive_http.cpp:244-249]() |
| **Maintenance Mode** | Global flag to restrict access during system updates | [src/net_action_accept.cpp:35]() |

### Security Architecture Overview

The following diagram illustrates how incoming connections are processed through security layers:

**Connection Security Flow**
```mermaid
graph TD
    Client["Client Connection"] --> Listener["ListenerDesc_t (searchdaemon.h)"]
    Listener --> ProtoCheck{"Protocol Probe"}
    
    subgraph "Encryption Layer"
    ProtoCheck -- "SSL Required" --> SSL["MakeSecureLayer (searchdssl.cpp)"]
    SSL --> Auth
    end
    
    subgraph "Authentication Layer"
    ProtoCheck -- "Plain" --> Auth["ClientSession_c (client_session.h)"]
    Auth -- "MySQL" --> MyAuth["SqlServe (netreceive_ql.cpp)"]
    Auth -- "HTTP" --> HttpAuth["HttpServe (netreceive_http.cpp)"]
    Auth -- "Binary" --> ApiAuth["ApiServe (netreceive_api.cpp)"]
    end
    
    subgraph "Authorization"
    MyAuth --> Access{"Access Control"}
    HttpAuth --> Access
    ApiAuth --> Access
    Access -- "VIP/Read-Only?" --> Exec["Query Execution"]
    end
```
**Sources:** [src/searchdaemon.h:188-198](), [src/net_action_accept.cpp:112-148](), [src/netreceive_http.cpp:126-168](), [src/searchdssl.cpp:167-192]()

### Data Flow to Code Entities

This diagram bridges natural language security concepts to specific code structures:

**Security Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
    Cert["SSL Certificate"]
    User["User Credentials"]
    Perm["Read-Only Flag"]
    Session["Client Session"]
    end

    subgraph "Code Entity Space"
    Cert --> SSL_CTX["SmartSSL_CTX_t (searchdssl.cpp)"]
    User --> AuthJson["auth.json (src/auth/)"]
    Perm --> bReadOnly["ListenerDesc_t::m_bReadOnly (searchdaemon.h)"]
    Session --> ClientSess["ClientSession_c (client_session.h)"]
    end
    
    ClientSess --> ScopedInfo["ScopedClientInfo_c (net_action_accept.cpp)"]
    SSL_CTX --> SecureLayer["MakeSecureLayer()"]
```
**Sources:** [src/searchdssl.cpp:15-17](), [src/searchdaemon.h:197](), [src/net_action_accept.cpp:166-173](), [src/searchdssl.cpp:164-167]()

## Read-Only Mode
The `m_bReadOnly` flag in `ListenerDesc_t` [src/searchdaemon.h:197]() allows administrators to expose search capabilities while preventing any modifications to the indexes. This is typically used for public-facing search endpoints where `INSERT`, `REPLACE`, `UPDATE`, or `DROP` commands must be blocked at the protocol handler level.

**Sources:**
- [src/searchdaemon.h:188-198]()
- [src/searchdssl.cpp:15-26]()
- [src/netreceive_ql.cpp:19-27]()
- [src/netreceive_http.cpp:167-173]()
- [src/net_action_accept.cpp:34-36]()

---

