<!-- source: DeepWiki mcp.deepwiki.com · repo fortra/impacket · page 2 Core Infrastructure · fetched 2026-11-16 -->

# Core Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [impacket/dcerpc/v5/dcomrt.py](impacket/dcerpc/v5/dcomrt.py)
- [impacket/dcerpc/v5/dtypes.py](impacket/dcerpc/v5/dtypes.py)
- [impacket/dcerpc/v5/ndr.py](impacket/dcerpc/v5/ndr.py)
- [impacket/dcerpc/v5/rpcrt.py](impacket/dcerpc/v5/rpcrt.py)
- [impacket/dcerpc/v5/transport.py](impacket/dcerpc/v5/transport.py)
- [impacket/version.py](impacket/version.py)
- [setup.py](setup.py)

</details>



The Core Infrastructure encompasses the foundational components that underpin all of Impacket's protocol implementations. This infrastructure provides the essential mechanisms for package distribution, low-level binary data processing (specifically NDR for RPC), and a unified network transport abstraction layer.

For details on specific areas, see the following child pages:
*   [Package Structure and Distribution](#2.1) — Details on organization, dependencies, and installation.
*   [Binary Data Processing](#2.2) — Deep dive into the NDR serialization and `Structure` framework.
*   [Network Transport Layer](#2.3) — Technical overview of the `DCERPCTransport` abstraction.

## Infrastructure Architecture

The core infrastructure forms a layered foundation. While the `Structure` class provides general binary parsing, the `NDR` system and `DCERPCTransport` factory enable complex remote procedure calls across varying network mediums.

```mermaid
graph TB
    subgraph "Distribution & Metadata"
        D1["setup.py"]
        D2["impacket/version.py"]
    end
    
    subgraph "Binary Data Processing [2.2]"
        B1["NDR Class Hierarchy"]
        B2["Structure Class"]
        B3["dtypes.py Definitions"]
    end
    
    subgraph "Network Transport Layer [2.3]"
        T1["DCERPCTransportFactory"]
        T2["DCERPCStringBinding"]
        T3["Transport Implementations<br/>(TCP, UDP, SMB, HTTP)"]
    end
    
    D1 -.-> B1
    B1 --> B2
    T1 --> T2
    T1 --> T3
    T3 --> B1
```

Sources: [setup.py:22-86](), [impacket/dcerpc/v5/ndr.py:38-154](), [impacket/dcerpc/v5/transport.py:113-150]()

## Package Structure and Distribution

Impacket is distributed as a Python package named `impacket`. The distribution is managed via `setup.py`, which handles versioning, dependencies such as `pycryptodomex` and `ldap3`, and the installation of command-line examples.

*   **Version Management**: Versions are dynamically generated, often including git commit hashes for development builds [setup.py:24-42]().
*   **Dependencies**: Key requirements include `pyasn1`, `pycryptodomex`, and `pyOpenSSL` [setup.py:74-75]().
*   **Entry Points**: Scripts located in the `examples/` directory are installed as system-wide executables [setup.py:71]().

For details, see [Package Structure and Distribution](#2.1).

Sources: [setup.py:1-86](), [impacket/version.py:1-29]()

## Binary Data Processing

The core of Impacket's data handling is the Network Data Representation (NDR) implementation and the `Structure` framework. These components allow for the declarative definition of complex C-style structures and their serialization into binary streams.

```mermaid
graph LR
    subgraph "NDR Processing Space"
        N1["ndr.NDR"]
        N2["ndr.NDRCALL"]
        N3["ndr.NDRSTRUCT"]
    end
    
    subgraph "Code Entities"
        E1["dtypes.DWORD"]
        E2["dtypes.GUID"]
        E3["dtypes.LPWSTR"]
    end
    
    N1 --> E1
    N3 --> E2
    N1 --> E3
```

Sources: [impacket/dcerpc/v5/ndr.py:38-50](), [impacket/dcerpc/v5/dtypes.py:28-271]()

*   **NDR Framework**: Implements the [C706] Transfer NDR Syntax required for DCE/RPC communication [impacket/dcerpc/v5/ndr.py:12]().
*   **Data Types**: The `dtypes.py` file maps standard Windows data types (e.g., `HRESULT`, `GUID`, `LPWSTR`) to NDR classes [impacket/dcerpc/v5/dtypes.py:1-271]().

For details, see [Binary Data Processing](#2.2).

## Network Transport Layer

Impacket abstracts network communication through the `DCERPCTransport` hierarchy. This allows protocol implementations to remain agnostic of whether they are communicating over raw TCP, UDP, SMB Named Pipes, or RPC-over-HTTP.

| Transport Type | Protocol Sequence | Class |
| :--- | :--- | :--- |
| TCP | `ncacn_ip_tcp` | `TCPTransport` |
| UDP | `ncadg_ip_udp` | `UDPTransport` |
| SMB Pipe | `ncacn_np` | `SMBTransport` |
| HTTP Proxy | `ncacn_http` | `HTTPTransport` |

The `DCERPCTransportFactory` parses "String Bindings" (e.g., `ncacn_ip_tcp:192.168.1.1[135]`) to instantiate the correct transport object [impacket/dcerpc/v5/transport.py:113-150]().

For details, see [Network Transport Layer](#2.3).

Sources: [impacket/dcerpc/v5/transport.py:36-150](), [impacket/dcerpc/v5/rpcrt.py:39-83]()

---

