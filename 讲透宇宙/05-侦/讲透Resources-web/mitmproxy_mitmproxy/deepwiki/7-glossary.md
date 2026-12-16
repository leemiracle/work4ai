<!-- source: DeepWiki mcp.deepwiki.com · repo mitmproxy/mitmproxy · page 7 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/contrib/tls_passthrough.py](examples/contrib/tls_passthrough.py)
- [mitmproxy/addons/__init__.py](mitmproxy/addons/__init__.py)
- [mitmproxy/addons/command_history.py](mitmproxy/addons/command_history.py)
- [mitmproxy/addons/proxyserver.py](mitmproxy/addons/proxyserver.py)
- [mitmproxy/addons/tlsconfig.py](mitmproxy/addons/tlsconfig.py)
- [mitmproxy/certs.py](mitmproxy/certs.py)
- [mitmproxy/command.py](mitmproxy/command.py)
- [mitmproxy/flow.py](mitmproxy/flow.py)
- [mitmproxy/http.py](mitmproxy/http.py)
- [mitmproxy/net/http/url.py](mitmproxy/net/http/url.py)
- [mitmproxy/net/server_spec.py](mitmproxy/net/server_spec.py)
- [mitmproxy/net/tls.py](mitmproxy/net/tls.py)
- [mitmproxy/options.py](mitmproxy/options.py)
- [mitmproxy/optmanager.py](mitmproxy/optmanager.py)
- [mitmproxy/proxy/layers/tls.py](mitmproxy/proxy/layers/tls.py)
- [mitmproxy/proxy/mode_servers.py](mitmproxy/proxy/mode_servers.py)
- [mitmproxy/proxy/mode_specs.py](mitmproxy/proxy/mode_specs.py)
- [mitmproxy/proxy/server.py](mitmproxy/proxy/server.py)
- [mitmproxy/tcp.py](mitmproxy/tcp.py)
- [mitmproxy/tools/cmdline.py](mitmproxy/tools/cmdline.py)
- [mitmproxy/tools/console/commander/commander.py](mitmproxy/tools/console/commander/commander.py)
- [mitmproxy/tools/main.py](mitmproxy/tools/main.py)
- [mitmproxy/types.py](mitmproxy/types.py)
- [test/mitmproxy/addons/test_command_history.py](test/mitmproxy/addons/test_command_history.py)
- [test/mitmproxy/addons/test_proxyserver.py](test/mitmproxy/addons/test_proxyserver.py)
- [test/mitmproxy/addons/test_tlsconfig.py](test/mitmproxy/addons/test_tlsconfig.py)
- [test/mitmproxy/net/http/test_url.py](test/mitmproxy/net/http/test_url.py)
- [test/mitmproxy/net/test_server_spec.py](test/mitmproxy/net/test_server_spec.py)
- [test/mitmproxy/net/test_tls.py](test/mitmproxy/net/test_tls.py)
- [test/mitmproxy/proxy/layers/test_tls.py](test/mitmproxy/proxy/layers/test_tls.py)
- [test/mitmproxy/proxy/test_mode_servers.py](test/mitmproxy/proxy/test_mode_servers.py)
- [test/mitmproxy/proxy/test_mode_specs.py](test/mitmproxy/proxy/test_mode_specs.py)
- [test/mitmproxy/proxy/tutils.py](test/mitmproxy/proxy/tutils.py)
- [test/mitmproxy/test_certs.py](test/mitmproxy/test_certs.py)
- [test/mitmproxy/test_command.py](test/mitmproxy/test_command.py)
- [test/mitmproxy/test_flow.py](test/mitmproxy/test_flow.py)
- [test/mitmproxy/test_http.py](test/mitmproxy/test_http.py)
- [test/mitmproxy/test_optmanager.py](test/mitmproxy/test_optmanager.py)
- [test/mitmproxy/test_proxy.py](test/mitmproxy/test_proxy.py)
- [test/mitmproxy/test_types.py](test/mitmproxy/test_types.py)
- [test/mitmproxy/tools/console/test_commander.py](test/mitmproxy/tools/console/test_commander.py)
- [test/mitmproxy/tools/console/test_defaultkeys.py](test/mitmproxy/tools/console/test_defaultkeys.py)
- [web/src/js/ducks/_options_gen.ts](web/src/js/ducks/_options_gen.ts)

</details>



This page provides a comprehensive reference for terms, jargon, and domain-specific concepts used within the mitmproxy codebase. It is intended to help onboarding engineers navigate the relationships between natural language concepts and their underlying code implementations.

## Overview and Scope

The mitmproxy glossary bridges high-level proxy concepts, networking terminology, and specific abstractions implemented across the codebase. Every term links directly to its authoritative definition or implementation in the source tree, facilitating rapid code navigation and architectural comprehension.

Sources: `[mitmproxy/flow.py:44-53]()`, `[mitmproxy/certs.py:64-110]()`

---

## Core Data Structures

### Flow
A **Flow** is the fundamental unit of network traffic in mitmproxy. It represents a complete interaction (e.g., an HTTP request/response pair or a sequence of TCP messages) between a client and a server.
*   **Implementation**: Defined in `mitmproxy/flow.py`. It is an abstract base class inherited by protocol-specific implementations `mitmproxy.http.HTTPFlow`, `mitmproxy.tcp.TCPFlow`, and `mitmproxy.udp.UDPFlow` [mitmproxy/flow.py:44-53]().
*   **Key Classes**:
    *   `Flow`: Base class providing metadata like `id`, `intercepted` status, `comment`, and state serialization methods [mitmproxy/flow.py:112-159]().
    *   `HTTPFlow`: Represents an HTTP transaction [mitmproxy/http.py:1]().
    *   `TCPFlow`: Represents a stream of TCP messages [mitmproxy/tcp.py:23]().
    *   `UDPFlow`: Represents a stream of UDP messages [mitmproxy/udp.py:1]().
*   **Lifecycle**: Flows are created when a connection is established and updated as the protocol layer processes data. They can be serialized to disk via `mitmproxy.io.FlowWriter` and read via `mitmproxy.io.FlowReader` [test/mitmproxy/test_flow.py:42-47]().
*   **Versioning**: Each serialized flow includes a `FLOW_FORMAT_VERSION` to ensure compatibility across updates [mitmproxy/flow.py:145]().

### Connection (Client & Server)
Mitmproxy maintains distinct objects for the two "legs" of a proxied connection.
*   **Client Connection**: Represented by `connection.Client`. It contains details about the client connecting to mitmproxy (e.g., `peername`, `tls_established`, `sni`) [mitmproxy/flow.py:55-56]().
*   **Server Connection**: Represented by `connection.Server`. It contains details about mitmproxy's connection to the destination server [mitmproxy/flow.py:58-66]().

### Error
In mitmproxy, an `Error` object represents protocol-level or connection-level failures that occur outside of a standard response (e.g., a connection timeout or a TCP reset). This is distinct from an HTTP 500 error, which is a valid `Response` object [mitmproxy/flow.py:19-27]().

Diagram: Flow Serialization and State Management
```mermaid
graph TD
    subgraph Natural_Language_Space
        NL_Flow["UserNetworkFlow"] --> NL_Serial["FlowSerializationToDisk"]
    end

    subgraph Code_Entity_Space
        NL_Flow --> CE_Flow["mitmproxy.flow.Flow"]
        CE_Flow --> CE_GetState["mitmproxy.flow.Flow.get_state"]
        CE_GetState --> CE_TNetstring["mitmproxy.io.tnetstring"]
        NL_Serial --> CE_Writer["mitmproxy.io.FlowWriter"]
        CE_Writer --> CE_Stream["mitmproxy.io.FlowReader.stream"]
    end
```
Sources: `[mitmproxy/flow.py:44-194]`, `[test/mitmproxy/test_flow.py:34-56]`

---

## Configuration and Options System

### OptManager and Options
Mitmproxy manages configuration using a reactive option management system.
*   **Implementation**: `mitmproxy/optmanager.py` and `mitmproxy/options.py`.
*   **Functionality**: `OptManager` provides type-checked option storage, rollback capabilities upon errors via `rollback()`, and a weak-reference subscription model via `subscribe()` [mitmproxy/optmanager.py:99-175](). `Options` inherits from `OptManager` and defines all built-in options such as `listen_port`, `mode`, `ignore_hosts`, and `http2` [mitmproxy/options.py:12-182]().

Sources: `[mitmproxy/optmanager.py:99-175]`, `[mitmproxy/options.py:12-182]`

---

## Command System

### CommandManager and Command
The command system allows users and extensions to invoke typed operations via the UI or CLI.
*   **Implementation**: `mitmproxy/command.py`.
*   **Functionality**: `CommandManager` collects command definitions from addons, registers them, and exposes parsing and execution functions [mitmproxy/command.py:167-194](). Each `Command` wraps a Python function, inspecting its type annotations to perform automatic argument binding, type-checking, and conversion [mitmproxy/command.py:65-159]().

Sources: `[mitmproxy/command.py:65-194]`

---

## Security and TLS Concepts

### CertStore
The central repository for managing CA certificates and generating leaf certificates on-the-fly for intercepted domains.
*   **Implementation**: `mitmproxy/certs.py`.
*   **Functionality**: It handles loading the mitmproxy CA and uses it to sign new certificates that match the `CN` or `altnames` (SANs) of the target server [mitmproxy/certs.py:64-110](), [test/mitmproxy/test_certs.py:81-92]().
*   **Expiry**: Leaf certificates are generated with a strict validity period (`CERT_EXPIRY`) to comply with modern browser and client requirements [mitmproxy/certs.py:41](), [test/mitmproxy/test_certs.py:148-157]().

### TlsConfig
An addon that supplies the proxy core with the necessary OpenSSL connection objects to negotiate TLS.
*   **Implementation**: `mitmproxy/addons/tlsconfig.py`.
*   **Responsibilities**:
    *   Configuring ALPN (`alpn_select_callback`) for protocol negotiation [mitmproxy/addons/tlsconfig.py:92-114]().
    *   Setting TLS versions (`tls_version_client_min`, `tls_version_server_min`) for client and server connections [mitmproxy/addons/tlsconfig.py:142-170]().
    *   Managing cipher suites, including security level settings (`_default_ciphers`) for older TLS versions [mitmproxy/addons/tlsconfig.py:34-77]().

Diagram: TLS Configuration and Context Creation
```mermaid
graph TD
    subgraph Natural_Language_Space
        NL_TLS["TLSConnectionSetup"] --> NL_Cipher["CipherAndProtocolConfiguration"]
    end

    subgraph Code_Entity_Space
        NL_TLS --> CE_TlsConfig["mitmproxy.addons.tlsconfig.TlsConfig"]
        CE_TlsConfig --> CE_Callback["mitmproxy.addons.tlsconfig.alpn_select_callback"]
        NL_Cipher --> CE_CreateContext["mitmproxy.net.tls.create_proxy_server_context"]
        CE_CreateContext --> CE_SSLContext["OpenSSL.SSL.Context"]
    end
```
Sources: `[mitmproxy/certs.py:40-110]`, `[mitmproxy/addons/tlsconfig.py:34-120]`, `[mitmproxy/net/tls.py:152-215]`, `[test/mitmproxy/test_certs.py:147-185]`

---

## Glossary Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **ALPN** | Protocol negotiation during TLS handshake (e.g., selecting `h2` or `http/1.1`). | `[mitmproxy/addons/tlsconfig.py:92]()` |
| **CertStore** | Repository for CA certificates and dynamic leaf certificate generation. | `[mitmproxy/certs.py:64]()` |
| **CommandManager** | Registry and dispatcher for typed interactive commands. | `[mitmproxy/command.py:167]()` |
| **Error** | Non-protocol exception or connection failure object attached to a flow. | `[mitmproxy/flow.py:19-27]()` |
| **Flow Format Version** | Internal versioning for serialized flow files (increments on breaking changes). | `[mitmproxy/flow.py:145]()` |
| **Intercept** | Pausing a flow to allow manual modification before forwarding. | `[mitmproxy/flow.py:71-75]()` |
| **Marker** | A visual annotation (e.g., Unicode emoji name) applied to a flow by a user. | `[mitmproxy/flow.py:77-90]()` |
| **OptManager** | Base class providing type-checked option validation, subscription, and rollback. | `[mitmproxy/optmanager.py:99]()` |
| **Proxyserver** | Addon responsible for orchestrating proxy server instances and active connection handlers. | `[mitmproxy/addons/proxyserver.py:113]()` |
| **TlsConfig** | Addon responsible for supplying OpenSSL connection parameters and ALPN callbacks. | `[mitmproxy/addons/tlsconfig.py:117]()` |

Sources: `[mitmproxy/flow.py:19-159]`, `[mitmproxy/certs.py:64-110]`, `[mitmproxy/addons/tlsconfig.py:92-117]`, `[mitmproxy/optmanager.py:99-175]`, `[mitmproxy/command.py:167-194]`, `[mitmproxy/addons/proxyserver.py:113-145]`