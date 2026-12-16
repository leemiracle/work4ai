<!-- source: DeepWiki mcp.deepwiki.com · repo fortra/impacket · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [impacket/dcerpc/v5/dcomrt.py](impacket/dcerpc/v5/dcomrt.py)
- [impacket/dcerpc/v5/rpcrt.py](impacket/dcerpc/v5/rpcrt.py)
- [impacket/dcerpc/v5/transport.py](impacket/dcerpc/v5/transport.py)
- [impacket/smb.py](impacket/smb.py)
- [impacket/smb3.py](impacket/smb3.py)
- [impacket/smbconnection.py](impacket/smbconnection.py)
- [impacket/version.py](impacket/version.py)
- [setup.py](setup.py)

</details>



Impacket is a collection of Python classes for working with network protocols, focused on providing low-level programmatic access to packets and protocol implementations. It is primarily used for security research, penetration testing, and administrative tasks in Windows-centric environments.

**Scope**: This page provides a high-level architectural overview of Impacket's components, their relationships, and the layered structure of the codebase.

Sources: [README.md:1-138](), [setup.py:1-87]()

## What is Impacket

Impacket consists of three primary layers:

1.  **Protocol Implementation Layer**: Low-level implementations of network protocols including SMB1/2/3, DCE/RPC, NTLM, Kerberos, and LDAP.
2.  **Client/Server Library Layer**: High-level APIs and connection managers that abstract protocol details.
3.  **Tools and Examples Layer**: Command-line utilities and attack frameworks demonstrating protocol usage.

The library supports multiple authentication mechanisms (password, hash, ticket, key) and provides both client-side and server-side implementations for several protocols.

Sources: [README.md:11-30](), [impacket/version.py:1-29]()

## Core Architecture

High-level architecture of the Impacket package and its internal dependencies.

```mermaid
graph TB
    subgraph "Package_Structure"
        ["impacket/"]
        DCERPC["impacket/dcerpc/"]
        DCERPC_V5["impacket/dcerpc/v5/"]
        KRB5["impacket/krb5/"]
        LDAP_PKG["impacket/ldap/"]
        EXAMPLES["impacket/examples/"]
        NTLMRELAY["impacket/examples/ntlmrelayx/"]
    end
    
    subgraph "Core_Protocol_Modules"
        SMB["smb.py"]
        SMB3["smb3.py"]
        SMBCONN["smbconnection.py"]
        NTLM_MOD["ntlm.py"]
        SPNEGO["spnego.py"]
    end
    
    subgraph "Authentication_&_Crypto"
        KRB5_MOD["kerberosv5.py"]
        CCACHE["ccache.py"]
        CRYPTO["crypto.py"]
    end
    
    subgraph "RPC_Infrastructure"
        RPCRT["rpcrt.py"]
        TRANSPORT["transport.py"]
        NDR["ndr.py"]
        DTYPES["dtypes.py"]
    end
    
    subgraph "High-Level_Tools"
        SECRETSDUMP["secretsdump.py"]
        NTLMRELAYX["ntlmrelayx.py"]
        SMBCLIENT["smbclient.py"]
    end
    
    CORE --> DCERPC
    DCERPC --> DCERPC_V5
    CORE --> KRB5
    CORE --> LDAP_PKG
    CORE --> EXAMPLES
    EXAMPLES --> NTLMRELAY
    
    CORE -.contains.-> SMB
    CORE -.contains.-> SMB3
    CORE -.contains.-> SMBCONN
    CORE -.contains.-> NTLM_MOD
    CORE -.contains.-> SPNEGO
    
    KRB5 -.contains.-> KRB5_MOD
    KRB5 -.contains.-> CCACHE
    KRB5 -.contains.-> CRYPTO
    
    DCERPC_V5 -.contains.-> RPCRT
    DCERPC_V5 -.contains.-> TRANSPORT
    DCERPC_V5 -.contains.-> NDR
    DCERPC_V5 -.contains.-> DTYPES
    
    EXAMPLES -.contains.-> SECRETSDUMP
    EXAMPLES -.contains.-> NTLMRELAYX
    EXAMPLES -.contains.-> SMBCLIENT
    
    SMBCONN --> SMB
    SMBCONN --> SMB3
    SMB --> NTLM_MOD
    SMB3 --> NTLM_MOD
    
    RPCRT --> NDR
    RPCRT --> TRANSPORT
    
    SECRETSDUMP --> SMBCONN
    SECRETSDUMP --> RPCRT
    NTLMRELAYX --> SMB
    NTLMRELAYX --> NTLM_MOD
    SMBCLIENT --> SMBCONN
```

**Package Organization**: The codebase is organized into `impacket` (core library), `impacket.dcerpc` (RPC protocols), `impacket.krb5` (Kerberos), `impacket.ldap` (LDAP), and `impacket.examples` (tools and attack implementations). The `setup.py` configuration defines package boundaries and dependencies.

Sources: [setup.py:66-70](), [impacket/smbconnection.py:1-18](), [impacket/smb.py:1-64](), [impacket/smb3.py:1-53]()

## Protocol Foundation Layer

The protocol foundation provides low-level implementations of Windows network protocols. These classes can construct packets from scratch or parse raw data.

```mermaid
graph LR
    subgraph "SMB_Protocol_Stack"
        SMB_PKT["SMB"]
        SMB3_PKT["SMB3"]
        SMB_CONN["SMBConnection"]
    end
    
    subgraph "Authentication_Layer"
        NTLM_CLS["ntlm.py"]
        SPNEGO_CLS["spnego.py"]
        KRB5_CLS["kerberosv5.py"]
    end
    
    subgraph "DCE/RPC_Stack"
        DCERPC_CLS["DCERPC_v5"]
        TRANSPORT_CLS["DCERPCTransportFactory"]
        NDR_CLS["NDRSTRUCT"]
    end
    
    SMB_CONN --> SMB_PKT
    SMB_CONN --> SMB3_PKT
    SMB_PKT --> NTLM_CLS
    SMB3_PKT --> NTLM_CLS
    SMB_PKT --> SPNEGO_CLS
    SMB3_PKT --> SPNEGO_CLS
    
    DCERPC_CLS --> TRANSPORT_CLS
    DCERPC_CLS --> NDR_CLS
    DCERPC_CLS --> NTLM_CLS
```

**Key Protocol Classes**:

| Protocol | Primary Class | File Path | Description |
| :--- | :--- | :--- | :--- |
| SMBv1 | `SMB` | [impacket/smb.py:1-21]() | SMBv1 protocol implementation |
| SMBv2/v3 | `SMB3` | [impacket/smb3.py:186-189]() | Modern SMB2/SMB3 with encryption support |
| SMB Facade | `SMBConnection` | [impacket/smbconnection.py:46-48]() | Unified SMB1/2/3 interface |
| DCE/RPC | `DCERPC_v5` | [impacket/dcerpc/v5/rpcrt.py:1-13]() | RPC runtime and binding |
| RPC Transport | `DCERPCTransport` | [impacket/dcerpc/v5/transport.py:152-154]() | Transport abstraction layer |
| DCOM | `DCOMConnection` | [impacket/dcerpc/v5/dcomrt.py:1-12]() | Distributed COM implementation |

Sources: [impacket/smbconnection.py:46-95](), [impacket/smb.py:76-154](), [impacket/smb3.py:186-243](), [impacket/dcerpc/v5/rpcrt.py:1-83]()

## Authentication Architecture

Impacket supports multiple authentication methods across all protocol implementations, enabling pass-the-hash, pass-the-ticket, and other credential-based operations.

```mermaid
graph TB
    subgraph "Credential_Inputs"
        PASS["Password String"]
        HASH["NTLM Hash"]
        TICKET["Kerberos Ticket"]
    end
    
    subgraph "Authentication_Modules"
        NTLM_AUTH["ntlm.py"]
        KRB_AUTH["kerberosv5.py"]
        SPNEGO_NEG["spnego.py"]
    end
    
    subgraph "Integration_Points"
        SMB_LOGIN["SMBConnection.negotiateSession"]
        RPC_LOGIN["DCERPCTransport.set_credentials"]
    end
    
    PASS --> NTLM_AUTH
    HASH --> NTLM_AUTH
    TICKET --> KRB_AUTH
    
    NTLM_AUTH --> SPNEGO_NEG
    KRB_AUTH --> SPNEGO_NEG
    
    SPNEGO_NEG --> SMB_LOGIN
    SPNEGO_NEG --> RPC_LOGIN
```

**Authentication Flow**: The `SMBConnection` class provides unified negotiation via `negotiateSession()`. It can handle protocol negotiation for SMB1 or SMB2/3 depending on the server response. Authentication is further handled through `login()` methods which leverage `ntlm.py` or Kerberos modules.

Sources: [impacket/smbconnection.py:95-154](), [impacket/smb3.py:193-202](), [impacket/dcerpc/v5/transport.py:163-175]()

## Tools and Examples Architecture

The `examples/` directory contains command-line tools built on the protocol foundation. These demonstrate library usage and provide practical security testing utilities.

```mermaid
graph TB
    subgraph "Offensive_Tools"
        SECRETSDUMP["secretsdump.py"]
        NTLMRELAYX["ntlmrelayx.py"]
        PSEXEC["psexec.py"]
    end
    
    subgraph "Library_Backing"
        SMBCONN["SMBConnection"]
        RPCRT["DCERPC_v5"]
        DCOM["DCOMConnection"]
    end
    
    SECRETSDUMP --> SMBCONN
    SECRETSDUMP --> RPCRT
    NTLMRELAYX --> SMBCONN
    PSEXEC --> RPCRT
    PSEXEC --> SMBCONN
```

**Tool Categories**:
1.  **Secret Extraction**: Tools like `secretsdump.py` use RPC and SMB to extract hashes from remote systems.
2.  **Remote Execution**: `psexec.py` and `smbexec.py` leverage Service Control Manager (SCMR) via RPC.
3.  **Relay Framework**: `ntlmrelayx.py` acts as a middleman for NTLM authentication across multiple protocols.

Sources: [setup.py:71-71](), [impacket/smbconnection.py:1-16](), [impacket/dcerpc/v5/dcomrt.py:1-12]()

## Package Dependencies

The library has minimal external dependencies, focusing on standard cryptographic and ASN.1 libraries.

| Dependency | Purpose |
| :--- | :--- |
| `pyasn1` | ASN.1 encoding/decoding for Kerberos and LDAP |
| `pycryptodomex` | Cryptographic primitives (AES, RC4, DES) |
| `pyOpenSSL` | SSL/TLS support for secure transports |
| `ldap3` | LDAP protocol communication |
| `six` | Python 2/3 compatibility layer |

Sources: [setup.py:74-76](), [requirements.txt:1-12]()

## Installation and Distribution

Impacket is distributed as a Python package with both library components and command-line scripts.

**Version Numbering**: The `setup.py` file generates version strings from Git metadata, combining major/minor/maintenance versions with Git commit timestamps and hashes. The `version.py` module provides a `BANNER` string displayed by all command-line tools.

**Script Installation**: The `setup.py` configuration uses `glob.glob(os.path.join('examples', '*.py'))` to automatically install all example scripts as command-line utilities.

Sources: [setup.py:22-57](), [impacket/version.py:1-29]()

## Error Handling

Impacket uses protocol-specific exception classes that preserve error codes and packet data for debugging.

| Exception Class | Module | Description |
| :--- | :--- | :--- |
| `SessionError` | [impacket/smb3.py:170-184]() | SMB2/SMB3 protocol errors |
| `DCERPCException` | [impacket/dcerpc/v5/rpcrt.py:102-112]() | Core RPC runtime errors |
| `DCERPCSessionError` | [impacket/dcerpc/v5/dcomrt.py:102-112]() | DCOM specific session errors |

Sources: [impacket/smb3.py:170-184](), [impacket/dcerpc/v5/rpcrt.py:149-192](), [impacket/dcerpc/v5/dcomrt.py:102-112]()

---

