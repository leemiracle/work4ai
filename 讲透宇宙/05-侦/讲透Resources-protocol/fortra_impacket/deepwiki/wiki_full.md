# Page: Overview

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

# Page: Core Infrastructure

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

# Page: Package Structure and Distribution

# Package Structure and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build_and_test.yml](.github/workflows/build_and_test.yml)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [impacket/version.py](impacket/version.py)
- [setup.py](setup.py)
- [tests/SMB_RPC/test_smbserver.py](tests/SMB_RPC/test_smbserver.py)
- [tests/walkmodules.py](tests/walkmodules.py)
- [tox.ini](tox.ini)

</details>



## Purpose and Scope

This document describes how Impacket is organized as a Python package, including its directory structure, version management system, dependency requirements, and distribution configuration. It covers the build and installation process through `setup.py`, dependency specifications in `requirements.txt`, and supported installation methods (pipx, pip, Docker).

For information about setting up the repository for development purposes, see [Setting Up the Repository](#7.1).

---

## Package Organization

Impacket is distributed as a standard Python package with a hierarchical structure of subpackages. The package hierarchy is defined in [setup.py:66-70]() and consists of the following modules:

| Package | Purpose |
|---------|---------|
| `impacket` | Root package containing core protocol implementations |
| `impacket.dcerpc` | Base DCE/RPC infrastructure |
| `impacket.dcerpc.v5` | DCE/RPC version 5 protocol implementations |
| `impacket.dcerpc.v5.dcom` | DCOM-specific protocol implementations |
| `impacket.krb5` | Kerberos v5 authentication components |
| `impacket.ldap` | LDAP protocol implementation |
| `impacket.mssql` | Microsoft SQL Server protocol components |
| `impacket.examples` | Base classes and utilities for example scripts |
| `impacket.examples.ntlmrelayx` | NTLM relay framework core |
| `impacket.examples.ntlmrelayx.clients` | Protocol clients for relay attacks |
| `impacket.examples.ntlmrelayx.servers` | Protocol servers for intercepting authentication |
| `impacket.examples.ntlmrelayx.servers.socksplugins` | SOCKS proxy plugins |
| `impacket.examples.ntlmrelayx.utils` | Relay framework utilities |
| `impacket.examples.ntlmrelayx.attacks` | Attack modules for relay framework |
| `impacket.examples.ntlmrelayx.attacks.httpattacks` | HTTP-specific attack modules |

### Package Hierarchy Diagram

```mermaid
graph TB
    impacket["impacket<br/>(Root Package)"]
    
    dcerpc["impacket.dcerpc<br/>(DCE/RPC Base)"]
    dcerpc_v5["impacket.dcerpc.v5<br/>(RPC Services)"]
    dcom["impacket.dcerpc.v5.dcom<br/>(DCOM)"]
    
    krb5["impacket.krb5<br/>(Kerberos)"]
    ldap["impacket.ldap<br/>(LDAP)"]
    mssql["impacket.mssql<br/>(MSSQL)"]
    
    examples["impacket.examples<br/>(Example Base)"]
    ntlmrelayx["impacket.examples.ntlmrelayx<br/>(Relay Core)"]
    relay_clients["impacket.examples.ntlmrelayx.clients"]
    relay_servers["impacket.examples.ntlmrelayx.servers"]
    socksplugins["impacket.examples.ntlmrelayx.servers.socksplugins"]
    relay_utils["impacket.examples.ntlmrelayx.utils"]
    relay_attacks["impacket.examples.ntlmrelayx.attacks"]
    httpattacks["impacket.examples.ntlmrelayx.attacks.httpattacks"]
    
    impacket --> dcerpc
    impacket --> krb5
    impacket --> ldap
    impacket --> mssql
    impacket --> examples
    
    dcerpc --> dcerpc_v5
    dcerpc_v5 --> dcom
    
    examples --> ntlmrelayx
    ntlmrelayx --> relay_clients
    ntlmrelayx --> relay_servers
    ntlmrelayx --> relay_utils
    ntlmrelayx --> relay_attacks
    
    relay_servers --> socksplugins
    relay_attacks --> httpattacks
```

**Sources:** [setup.py:66-70]()

### Executable Scripts

In addition to the package modules, Impacket includes executable example scripts distributed from the `examples/` directory. These are automatically installed as command-line tools via [setup.py:71](). The scripts are pattern-matched using `glob.glob(os.path.join('examples', '*.py'))`, which includes tools such as:

- `ntlmrelayx.py` - NTLM relay framework
- `secretsdump.py` - Credential extraction
- `smbclient.py` - SMB client shell
- `psexec.py` - Remote command execution
- `GetNPUsers.py` - Kerberoasting

---

## Version Management

Impacket uses a composite versioning scheme that combines semantic versioning with git metadata for development builds.

### Version Components

The version string is constructed in [setup.py:24-42]() with the following components:

| Component | Variable | Purpose |
|-----------|----------|---------|
| Major | `VER_MAJOR = 0` | Major version number |
| Minor | `VER_MINOR = 14` | Minor version number |
| Maintenance | `VER_MAINT = 0` | Patch/maintenance version |
| Pre-release | `VER_PREREL = "dev"` | Pre-release identifier (e.g., "dev") |
| Local | `VER_LOCAL` | Git-derived metadata (commit date, time, hash) |

### Git-Based Local Version

For development builds from a git repository, the local version component is automatically generated using git commands:

```mermaid
graph LR
    CheckGit["git branch<br/>check"] --> GitAvailable{"Git<br/>Available?"}
    GitAvailable -->|Yes| GetDate["git log -1<br/>--format=%cd<br/>--date=format:%Y%m%d.%H%M%S"]
    GitAvailable -->|No| EmptyLocal["VER_LOCAL = ''"]
    
    GetDate --> ParseDate["Parse<br/>VER_CDATE<br/>VER_CTIME"]
    ParseDate --> GetHash["git rev-parse<br/>--short HEAD"]
    GetHash --> BuildLocal["VER_LOCAL =<br/>'+YYYYMMDD.HHMMSS.hash'"]
    BuildLocal --> FinalVersion["Version String:<br/>0.14.0.dev+20240115.123045.a1b2c3d"]
    EmptyLocal --> ReleaseVersion["Version String:<br/>0.14.0.dev"]
```

The resulting version format is:
- **Release builds:** `{MAJOR}.{MINOR}.{MAINT}`
- **Development builds:** `{MAJOR}.{MINOR}.{MAINT}.{PREREL}+{DATE}.{TIME}.{HASH}`

**Sources:** [setup.py:24-42]()

### Runtime Version Access

The `impacket.version` module [impacket/version.py:1-29]() provides runtime access to version information:

```mermaid
graph TB
    ImportModule["Import<br/>impacket.version"]
    GetVersion["importlib.metadata.version<br/>get_version('impacket')"]
    
    ImportModule --> GetVersion
    GetVersion --> VersionFound{"Package<br/>Installed?"}
    
    VersionFound -->|Yes| SetVersion["version = 'X.Y.Z...'"]
    VersionFound -->|No| SetUnknown["version = '?'<br/>Print warning"]
    
    SetVersion --> GenerateBanner["BANNER =<br/>'Impacket vX.Y.Z - Copyright...'"]
    SetUnknown --> GenerateBanner
    
    GenerateBanner --> ExportSymbols["Export:<br/>version<br/>BANNER<br/>DEPRECATION_WARNING_BANNER<br/>getInstallationPath()"]
```

The module exports:
- **`version`** - String containing the current version [impacket/version.py:17-19]()
- **`BANNER`** - Formatted banner string used by command-line tools [impacket/version.py:22]()
- **`DEPRECATION_WARNING_BANNER`** - Warning message for deprecated features [impacket/version.py:23-25]()
- **`getInstallationPath()`** - Function returning the installation directory path [impacket/version.py:27-28]()

**Sources:** [impacket/version.py:12-28]()

---

## Dependency Management

Impacket's dependencies are specified in `setup.py` and `requirements.txt`.

### Core Dependencies

The dependencies required for installation are defined in [setup.py:74-75]():

| Dependency | Version Constraint | Purpose |
|------------|-------------------|---------|
| `pyasn1` | >=0.2.3 | ASN.1 parsing (LDAP, Kerberos) |
| `pyasn1_modules` | Any | Additional ASN.1 modules |
| `pycryptodomex` | Any | Cryptographic operations |
| `pyOpenSSL` | Any | SSL/TLS support |
| `six` | Any | Python 2/3 compatibility (legacy) |
| `ldap3` | >=2.5, !=2.5.0, !=2.5.2, !=2.6 | LDAP protocol client |
| `ldapdomaindump` | >=0.9.0 | LDAP domain information extraction |
| `flask` | >=1.0 | Web server for HTTP relay |
| `charset_normalizer` | Any | Character encoding detection |

### Platform-Specific Dependencies

The `pyreadline3` package is conditionally installed only on Windows platforms via the `extras_require` marker in [setup.py:76-77]():

```python
extras_require={':sys_platform=="win32"': ['pyreadline3']}
```

**Sources:** [setup.py:74-77]()

### Dependency Graph

```mermaid
graph TB
    Impacket["impacket"]
    
    Core["Core Infrastructure"]
    Crypto["Cryptography"]
    Protocols["Protocol Support"]
    Tools["Tool Support"]
    Platform["Platform-Specific"]
    
    six["six"]
    charset["charset_normalizer"]
    
    pyasn1["pyasn1>=0.2.3"]
    pyasn1_modules["pyasn1_modules"]
    
    pycryptodomex["pycryptodomex"]
    pyOpenSSL["pyOpenSSL"]
    
    ldap3["ldap3>=2.5"]
    ldapdomaindump["ldapdomaindump>=0.9.0"]
    flask["flask>=1.0"]
    
    pyreadline3["pyreadline3<br/>(Windows only)"]
    
    Impacket --> Core
    Impacket --> Crypto
    Impacket --> Protocols
    Impacket --> Tools
    Impacket --> Platform
    
    Core --> six
    Core --> charset
    
    Protocols --> pyasn1
    Protocols --> pyasn1_modules
    Protocols --> ldap3
    
    Crypto --> pycryptodomex
    Crypto --> pyOpenSSL
    
    Tools --> ldapdomaindump
    Tools --> flask
    
    Platform --> pyreadline3
```

**Sources:** [setup.py:74-77]()

---

## Installation Methods

### pipx Installation (Recommended)

The recommended installation method uses `pipx` for isolated system-wide access [README.md:73-84]():

```bash
# Latest stable
python3 -m pipx install impacket

# Development version
python3 -m pipx install .
```

### Docker Installation

Impacket provides a `Dockerfile` [Dockerfile:1-14]() for building a containerized environment based on `python:3.13-alpine`. It uses a multi-stage build to compile dependencies and provide a clean runtime environment [Dockerfile:1-13]().

```bash
# Build the image
docker build -t "impacket:latest" .

# Run the image
docker run -it --rm "impacket:latest"
```

**Sources:** [Dockerfile:1-14](), [README.md:86-95]()

---

## Distribution Configuration

### Setup Script

The [setup.py:54-86]() file configures package distribution using setuptools:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `name` | `"impacket"` | Package name on PyPI [setup.py:22]() |
| `version` | Computed string | Semantic version [setup.py:57]() |
| `packages` | List of subpackages | All subpackages to include [setup.py:66-70]() |
| `scripts` | `examples/*.py` | Executable scripts [setup.py:71]() |
| `classifiers` | Python 3.9-3.13 | Supported Python versions [setup.py:79-83]() |

### Package Manifest

The [MANIFEST.in:1-13]() file specifies additional files to include in source distributions, including `LICENSE`, `README.md`, `requirements.txt`, and the entire `tests/` and `examples/` directories [MANIFEST.in:1-12]().

### Build Artifacts and Exclusions

The [.gitignore:1-75]() file defines patterns for excluding build artifacts, including `__pycache__`, `build/`, `dist/`, and `.tox/` directories [.gitignore:2-16]().

---

## Platform Considerations

### Non-Darwin Data Files

Documentation files are included in the installation data files for all platforms except Darwin (macOS) [setup.py:44-47]().

### Python Version Support

Impacket officially supports Python 3.9 through 3.13 as declared in the setup classifiers [setup.py:79-83](). The build process is validated against these versions using GitHub Actions [build_and_test.yml:51-57]() and `tox` [tox.ini:3]().

**Sources:** [setup.py:44-47](), [setup.py:78-84](), [.github/workflows/build_and_test.yml:51-57](), [tox.ini:3]()

---

# Page: Binary Data Processing

# Binary Data Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/esentutl.py](examples/esentutl.py)
- [examples/mssqlinstance.py](examples/mssqlinstance.py)
- [examples/ntfs-read.py](examples/ntfs-read.py)
- [examples/registry-read.py](examples/registry-read.py)
- [examples/samedit.py](examples/samedit.py)
- [impacket/dcerpc/v5/dtypes.py](impacket/dcerpc/v5/dtypes.py)
- [impacket/dcerpc/v5/ndr.py](impacket/dcerpc/v5/ndr.py)
- [impacket/ese.py](impacket/ese.py)
- [impacket/structure.py](impacket/structure.py)
- [impacket/winregistry.py](impacket/winregistry.py)
- [tests/misc/test_ntfs_read.py](tests/misc/test_ntfs_read.py)

</details>



This page documents Impacket's foundational binary data processing infrastructure. It explains the NDR (Network Data Representation) serialization mechanism, the `Structure` framework for binary marshaling, and how these systems underpin RPC communication and complex file format parsing (Registry, ESE, NTFS).

## NDR Serialization Mechanism

Impacket implements the NDR transfer syntax [C706] required for DCE/RPC communication. The implementation is centered in `impacket/dcerpc/v5/ndr.py` and supports both standard NDR and NDR64.

### NDR Type Hierarchy

All NDR types inherit from the base `NDR` class [impacket/dcerpc/v5/ndr.py:38](). The hierarchy differentiates between primitives, constructed types (structures, unions), and pointers.

```mermaid
graph TD
    subgraph "NDR Class Hierarchy"
        NDR["NDR (Base Class)"]
        NDRSTRUCT["NDRSTRUCT"]
        NDRUNION["NDRUNION"]
        NDRPOINTER["NDRPOINTER"]
        NDRARRAY["NDRARRAY Types"]
    end

    subgraph "Specializations"
        NDRULONG["NDRULONG (Primitive)"]
        NDRUniConformantArray["NDRUniConformantArray"]
        NDRPOINTERNULL["NDRPOINTERNULL"]
    end

    NDR --> NDRSTRUCT
    NDR --> NDRUNION
    NDR --> NDRPOINTER
    NDR --> NDRARRAY
    NDR --> NDRULONG
    NDRARRAY --> NDRUniConformantArray
    NDRPOINTER --> NDRPOINTERNULL
```
Sources: [impacket/dcerpc/v5/ndr.py:38](), [impacket/dcerpc/v5/ndr.py:465](), [impacket/dcerpc/v5/ndr.py:534](), [impacket/dcerpc/v5/ndr.py:581]()

### NDR Marshaling and Unmarshaling

The `NDR` class provides the `getData()` [impacket/dcerpc/v5/ndr.py:192]() method for marshaling (serialization) and `fromString()` [impacket/dcerpc/v5/ndr.py:218]() for unmarshaling (deserialization).

Key features of the NDR engine include:
- **Alignment Handling**: Automatic insertion of alignment gaps before primitives as per Section 14.2.2 of [C706] [impacket/dcerpc/v5/ndr.py:32-37]().
- **Transfer Syntax Switching**: Support for changing between NDR and NDR64 via `changeTransferSyntax()` [impacket/dcerpc/v5/ndr.py:80-112]().
- **Deferred Referents**: Pointers in NDR are marshaled as "wire pointers" (usually a referent ID), while the actual data (referent) is marshaled at the end of the structure [impacket/dcerpc/v5/ndr.py:465-532]().

Sources: [impacket/dcerpc/v5/ndr.py:32-112](), [impacket/dcerpc/v5/ndr.py:192-230]()

## The Structure Framework

The `Structure` class [impacket/structure.py:23]() is the core utility for declarative binary data definition. It is used extensively for SMB headers, Registry hives, and NTFS metadata.

### Data Flow and Marshaling

```mermaid
graph LR
    subgraph "Input Space (Python)"
        Dict["self.fields (Dictionary)"]
        TupleDef["structure (Tuple Definition)"]
    end

    subgraph "Processing (Structure Class)"
        PackField["packField()"]
        FromString["fromString()"]
        PackCode["eval(packcode)"]
    end

    subgraph "Output Space (Binary)"
        Binary["Byte Stream"]
    end

    Dict --> PackField
    TupleDef --> PackField
    PackField --> Binary
    Binary --> FromString
    FromString --> Dict
```
Sources: [impacket/structure.py:23-155](), [impacket/structure.py:157-191]()

### Data Type Definitions (dtypes)

Impacket maps standard Windows data types ([MS-DTYP]) to NDR classes in `impacket/dcerpc/v5/dtypes.py`.

| DTYP Type | NDR Mapping | Implementation |
| :--- | :--- | :--- |
| `DWORD` | `NDRULONG` | [impacket/dcerpc/v5/dtypes.py:28]() |
| `BOOL` | `NDRULONG` | [impacket/dcerpc/v5/dtypes.py:29]() |
| `GUID` | `NDRSTRUCT` | [impacket/dcerpc/v5/dtypes.py:268-275]() |
| `LPWSTR` | `NDRPOINTER` to `WSTR` | [impacket/dcerpc/v5/dtypes.py:193-196]() |
| `STR` | `NDRSTRUCT` (UTF-8) | [impacket/dcerpc/v5/dtypes.py:90-103]() |

Sources: [impacket/dcerpc/v5/dtypes.py:23-275]()

## Binary Parsers Implementation

### Windows Registry (winregistry.py)
The registry parser uses `Structure` to navigate hives. It defines records like `REG_NK` (Key) and `REG_VK` (Value).
- `REG_NK`: Contains metadata for keys, including `NumSubKeys` and offsets to subkey lists [impacket/winregistry.py:85-105]().
- `REG_VK`: Contains value metadata, including `ValueType` and `OffsetData` [impacket/winregistry.py:107-118]().

Sources: [impacket/winregistry.py:85-118]()

### ESE Database (ese.py)
The Extensible Storage Engine parser handles complex page-based storage.
- **Page Flags**: Identifies page types like `FLAGS_LEAF` or `FLAGS_ROOT` [impacket/ese.py:50-60]().
- **Column Types**: Maps `JET_coltyp` constants to Python `struct` formats [impacket/ese.py:83-146]().

Sources: [impacket/ese.py:50-146]()

### NTFS Filesystem (ntfs-read.py)
The NTFS parser demonstrates the use of `Structure` for disk-level data.
- `NTFS_MFT_RECORD`: Defines the Master File Table record layout [examples/ntfs-read.py:172-188]().
- `NTFS_ATTRIBUTE_RECORD`: Handles resident and non-resident file attributes [examples/ntfs-read.py:190-221]().

Sources: [examples/ntfs-read.py:172-221]()

## Advanced Format Specifiers

The `Structure` class extends Python's `struct` module with specialized specifiers:

| Specifier | Description |
| :--- | :--- |
| `:` | Copy raw bytes or unpack remaining data [impacket/structure.py:69](). |
| `z` | ASCIIZ string (NUL-terminated) [impacket/structure.py:70](). |
| `u` | UTF16-LE encoded bytes (double NUL-terminated) [impacket/structure.py:71](). |
| `w` | Macro for NDR strings [impacket/structure.py:72](). |
| `?-field` | Length of named field [impacket/structure.py:73](). |
| `_` | Do not pack the field; used for internal state [impacket/structure.py:77](). |

Sources: [impacket/structure.py:68-82]()

---

# Page: Network Transport Layer

# Network Transport Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [impacket/dcerpc/v5/dcomrt.py](impacket/dcerpc/v5/dcomrt.py)
- [impacket/dcerpc/v5/rpch.py](impacket/dcerpc/v5/rpch.py)
- [impacket/dcerpc/v5/rpcrt.py](impacket/dcerpc/v5/rpcrt.py)
- [impacket/dcerpc/v5/transport.py](impacket/dcerpc/v5/transport.py)
- [impacket/http.py](impacket/http.py)
- [impacket/nmb.py](impacket/nmb.py)
- [impacket/uuid.py](impacket/uuid.py)
- [tests/SMB_RPC/test_ndr.py](tests/SMB_RPC/test_ndr.py)
- [tests/SMB_RPC/test_nmb.py](tests/SMB_RPC/test_nmb.py)
- [tests/dot11/test_Dot11Decoder.py](tests/dot11/test_Dot11Decoder.py)

</details>



This document covers the DCE/RPC transport abstraction layer in Impacket, which provides a unified interface for establishing DCE/RPC connections over multiple underlying network protocols. The transport layer handles connection management, credential configuration, and protocol-specific communication details.

For information about the DCE/RPC runtime that uses these transports, see [DCE/RPC Infrastructure](#3.4). For protocol implementations that establish authenticated sessions, see [NTLM Authentication](#3.2) and [Kerberos Authentication](#3.3).

## Architecture Overview

The DCE/RPC transport layer provides an abstraction that allows DCE/RPC communication over multiple underlying protocols. The architecture consists of string binding parsers, a transport factory, and protocol-specific transport implementations.

### Transport Hierarchy

```mermaid
graph TB
    subgraph "Transport Selection"
        SB["DCERPCStringBinding<br/>String binding parser"]
        FAC["DCERPCTransportFactory<br/>Creates appropriate transport"]
    end
    
    subgraph "Base Transport"
        BASE["DCERPCTransport<br/>Abstract base class<br/>Credentials, timeouts, connection mgmt"]
    end
    
    subgraph "Transport Implementations"
        TCP["TCPTransport<br/>ncacn_ip_tcp<br/>Direct TCP connection"]
        UDP["UDPTransport<br/>ncadg_ip_udp<br/>UDP datagrams"]
        SMB["SMBTransport<br/>ncacn_np<br/>SMB named pipes"]
        HTTP["HTTPTransport<br/>ncacn_http<br/>RPC over HTTP"]
        LOCAL["LOCALTransport<br/>ncalocal<br/>Local named pipes"]
    end
    
    subgraph "RPC Runtime"
        RPC["DCERPC_v5<br/>RPC protocol handler"]
    end
    
    SB --> FAC
    FAC --> BASE
    BASE --> TCP
    BASE --> UDP
    BASE --> SMB
    BASE --> HTTP
    BASE --> LOCAL
    
    TCP --> RPC
    UDP --> RPC
    SMB --> RPC
    HTTP --> RPC
    LOCAL --> RPC
```

Sources: [impacket/dcerpc/v5/transport.py:36-150](), [impacket/dcerpc/v5/transport.py:152-191]()

## String Binding Format

DCE/RPC uses string bindings to specify connection parameters. The `DCERPCStringBinding` class [impacket/dcerpc/v5/transport.py:36-40]() parses these strings using a regular expression into their components.

### String Binding Syntax

```
[uuid@]protocol_sequence:network_address[endpoint[,options]]
```

| Component | Description | Example |
|-----------|-------------|---------|
| UUID | Optional interface UUID | `12345678-1234-1234-1234-123456789012` |
| Protocol Sequence | Transport protocol identifier | `ncacn_ip_tcp`, `ncacn_np`, `ncacn_http` |
| Network Address | Target host (hostname/IP) | `192.168.1.100`, `server.domain.com` |
| Endpoint | Protocol-specific endpoint | Port number, pipe name |
| Options | Additional parameters | `RpcProxy=proxy.com:443` |

### String Binding Parsing

The `DCERPCStringBinding` class provides methods to extract components:

| Method | Returns | Description |
|--------|---------|-------------|
| `get_uuid()` | UUID string | Optional interface UUID [impacket/dcerpc/v5/transport.py:66-67]() |
| `get_protocol_sequence()` | Protocol string | Transport protocol (e.g., `ncacn_ip_tcp`) [impacket/dcerpc/v5/transport.py:69-70]() |
| `get_network_address()` | Address string | Target hostname or IP address [impacket/dcerpc/v5/transport.py:72-73]() |
| `get_endpoint()` | Endpoint string | Port number or pipe name [impacket/dcerpc/v5/transport.py:78-79]() |
| `get_options()` | Dictionary | Additional key-value options [impacket/dcerpc/v5/transport.py:81-82]() |

Sources: [impacket/dcerpc/v5/transport.py:36-94]()

## Transport Factory

The `DCERPCTransportFactory` function [impacket/dcerpc/v5/transport.py:113-114]() parses a string binding and instantiates the appropriate transport class based on the protocol sequence.

### Protocol Sequence Mapping

```mermaid
graph TD
    FACTORY["DCERPCTransportFactory()"]
    
    FACTORY -->|"ncacn_ip_tcp"| TCP["TCPTransport<br/>Direct TCP socket"]
    FACTORY -->|"ncadg_ip_udp"| UDP["UDPTransport<br/>UDP socket"]
    FACTORY -->|"ncacn_http"| HTTP["HTTPTransport<br/>RPC over HTTP/HTTPS"]
    FACTORY -->|"ncacn_np"| SMB["SMBTransport<br/>SMB named pipes"]
    FACTORY -->|"ncalocal"| LOCAL["LOCALTransport<br/>Local pipes (Windows)"]
    FACTORY -->|"Unknown"| ERR["DCERPCException"]
```

The factory extracts the network address and endpoint from the string binding, then constructs the appropriate transport with these parameters. For example, `ncacn_ip_tcp` creates a `TCPTransport` [impacket/dcerpc/v5/transport.py:124-129](), while `ncacn_np` creates an `SMBTransport` [impacket/dcerpc/v5/transport.py:136-142]().

Sources: [impacket/dcerpc/v5/transport.py:113-150]()

## Base Transport Class

The `DCERPCTransport` class [impacket/dcerpc/v5/transport.py:152-154]() defines the interface that all transport implementations must follow. It manages credentials, connection parameters, and provides common functionality.

### Core Transport Interface

| Method | Purpose |
|--------|---------|
| `connect()` | Establish the underlying connection [impacket/dcerpc/v5/transport.py:182-183]() |
| `disconnect()` | Close the connection [impacket/dcerpc/v5/transport.py:188-189]() |
| `send(data)` | Send data over the transport [impacket/dcerpc/v5/transport.py:184-185]() |
| `recv(count)` | Receive data from the transport [impacket/dcerpc/v5/transport.py:186-187]() |
| `get_dce_rpc()` | Create a `DCERPC_v5` instance using this transport [impacket/dcerpc/v5/transport.py:295-296]() |

### Connection Configuration

The base class stores credentials and connection parameters used during authentication:
- `set_credentials()`: Stores username, password, domain, NTLM hashes, and Kerberos tickets [impacket/dcerpc/v5/transport.py:271-289]().
- `set_kerberos()`: Enables Kerberos authentication and sets the KDC host [impacket/dcerpc/v5/transport.py:231-239]().
- `set_connect_timeout()`: Sets timeout for connection establishment [impacket/dcerpc/v5/transport.py:195-196]().

Sources: [impacket/dcerpc/v5/transport.py:152-296]()

## Transport Implementations

### TCP Transport (ncacn_ip_tcp)

The `TCPTransport` class [impacket/dcerpc/v5/transport.py:341-343]() implements direct TCP socket connections. It defaults to port 135 (the RPC Endpoint Mapper) if no endpoint is specified in the string binding [impacket/dcerpc/v5/transport.py:346-350]().

### UDP Transport (ncadg_ip_udp)

The `UDPTransport` class [impacket/dcerpc/v5/transport.py:298-300]() implements connectionless DCE/RPC over UDP. Unlike other transports, it defaults to using `DCERPC_v4` [impacket/dcerpc/v5/transport.py:302-303]().

### SMB Named Pipes Transport (ncacn_np)

The `SMBTransport` class [impacket/dcerpc/v5/transport.py:471-473]() implements DCE/RPC over SMB named pipes. This is the most common transport for Windows services like SAMR or LSARPC.

```mermaid
graph TB
    subgraph "SMBTransport Connection Flow"
        INIT["SMBTransport<br/>__init__()<br/>filename: pipe name"]
        SETUP["setup_smb_connection()<br/>Creates SMBConnection"]
        LOGIN["SMB Authentication<br/>login() or kerberosLogin()"]
        TREE["connectTree('IPC$')<br/>Connect to IPC share"]
        OPEN["openFile()<br/>Open named pipe"]
        RW["Read/Write<br/>via SMB file operations"]
    end
    
    INIT --> SETUP
    SETUP --> LOGIN
    LOGIN --> TREE
    TREE --> OPEN
    OPEN --> RW
```

Key characteristics:
- It can reuse an existing `SMBConnection` via `set_smb_connection()` [impacket/dcerpc/v5/transport.py:537-538]().
- It handles authentication via `login()` or `kerberosLogin()` depending on the `_doKerberos` flag [impacket/dcerpc/v5/transport.py:512-518]().
- It connects to the `IPC$` share to access named pipes [impacket/dcerpc/v5/transport.py:521-522]().

Sources: [impacket/dcerpc/v5/transport.py:471-573]()

### HTTP/RPC Proxy Transport (ncacn_http)

The `HTTPTransport` class [impacket/dcerpc/v5/transport.py:392-394]() implements RPC over HTTP/HTTPS. If the `RpcProxy` option is present in the string binding, it utilizes the `RPCProxyClient` [impacket/dcerpc/v5/rpch.py:31-33]() to tunnel RPC traffic [impacket/dcerpc/v5/transport.py:440-443]().

### Local Transport (ncalocal)

The `LOCALTransport` class [impacket/dcerpc/v5/transport.py:575-577]() provides access to local named pipes on Windows. It uses standard file operations (`os.open`, `os.read`, `os.write`) to communicate with pipes prefixed with `\\.\pipe\` [impacket/dcerpc/v5/transport.py:586-591]().

Sources: [impacket/dcerpc/v5/transport.py:392-600](), [impacket/dcerpc/v5/rpch.py:18-58]()

## Credential and Session Management

The transport layer bridges the gap between the RPC runtime and the underlying security providers.

### Code Entity Mapping: Authentication

```mermaid
graph LR
    subgraph "impacket/dcerpc/v5/transport.py"
        T_CRED["DCERPCTransport.set_credentials()"]
        T_KERB["DCERPCTransport.set_kerberos()"]
    end
    
    subgraph "impacket/dcerpc/v5/rpcrt.py"
        R_AUTH["DCERPC_v5.set_credentials()"]
        R_NTLM["RPC_C_AUTHN_WINNT"]
        R_KRB["RPC_C_AUTHN_GSS_KERBEROS"]
    end
    
    T_CRED --> R_AUTH
    T_KERB --> R_KRB
```

When a transport is connected, the credentials stored in the `DCERPCTransport` instance are used by the `DCERPC_v5` runtime to perform binds and authenticated requests. The transport layer supports:
- **NTLM**: Pass-the-hash via `lmhash` and `nthash` [impacket/dcerpc/v5/transport.py:271-289]().
- **Kerberos**: Ticket-based authentication via `TGT` and `TGS` or key-based via `aesKey` [impacket/dcerpc/v5/transport.py:271-289]().

Sources: [impacket/dcerpc/v5/transport.py:231-289](), [impacket/dcerpc/v5/rpcrt.py:103-110]()

---

# Page: Core Protocols

# Core Protocols

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [impacket/dcerpc/v5/dcomrt.py](impacket/dcerpc/v5/dcomrt.py)
- [impacket/dcerpc/v5/rpcrt.py](impacket/dcerpc/v5/rpcrt.py)
- [impacket/dcerpc/v5/transport.py](impacket/dcerpc/v5/transport.py)
- [impacket/krb5/ccache.py](impacket/krb5/ccache.py)
- [impacket/krb5/gssapi.py](impacket/krb5/gssapi.py)
- [impacket/krb5/kerberosv5.py](impacket/krb5/kerberosv5.py)
- [impacket/ntlm.py](impacket/ntlm.py)
- [impacket/smb.py](impacket/smb.py)
- [impacket/smb3.py](impacket/smb3.py)
- [impacket/smbconnection.py](impacket/smbconnection.py)
- [impacket/spnego.py](impacket/spnego.py)
- [tests/ImpactPacket/test_IP.py](tests/ImpactPacket/test_IP.py)
- [tests/ImpactPacket/test_LinuxSLL.py](tests/ImpactPacket/test_LinuxSLL.py)
- [tests/SMB_RPC/test_ntlm.py](tests/SMB_RPC/test_ntlm.py)

</details>



This page provides an overview of the core network protocol implementations in Impacket. These protocols form the foundation layer upon which all tools, attacks, and services are built. The implementation follows Microsoft protocol specifications including [MS-SMB], [MS-SMB2], [MS-NLMP], [MS-KILE], [MS-RPCE], and [MS-ADTS].

The core protocols covered on this page include:
- **SMB/SMB2/SMB3**: File sharing and remote administration (see [SMB Protocol Implementation](#3.1))
- **NTLM**: Challenge-response authentication (see [NTLM Authentication](#3.2))
- **Kerberos**: Ticket-based authentication (see [Kerberos Authentication](#3.3))
- **DCE/RPC**: Remote procedure call infrastructure (see [DCE/RPC Infrastructure](#3.4))
- **LDAP**: Directory access protocol (see [LDAP Protocol](#3.6))

For detailed information on specific protocol services built on DCE/RPC, see [RPC Protocol Services](#3.4.1). For information on DCOM and WMI, see [DCOM and WMI](#3.5).

## Foundation Layer Architecture

The core protocols form a layered architecture where authentication protocols (NTLM, Kerberos) support application protocols (SMB, DCE/RPC, LDAP), which in turn are used by tools and attack frameworks.

**Core Protocol Dependencies**

```mermaid
graph TB
    subgraph "Application Protocols"
        [SMB_SMB2_SMB3] --> ["impacket/smb.py"]
        [SMB_SMB2_SMB3] --> ["impacket/smb3.py"]
        [DCERPC] --> ["impacket/dcerpc/v5/rpcrt.py"]
        [LDAP] --> ["impacket/ldap/ldap.py"]
    end
    
    subgraph "Authentication & Security"
        [NTLM] --> ["impacket/ntlm.py"]
        [Kerberos] --> ["impacket/krb5/kerberosv5.py"]
        [SPNEGO] --> ["impacket/spnego.py"]
        [GSSAPI] --> ["impacket/krb5/gssapi.py"]
    end
    
    subgraph "Data Encoding"
        [NDR] --> ["impacket/dcerpc/v5/ndr.py"]
        [ASN1] --> ["pyasn1"]
    end
    
    subgraph "Transport"
        [TCP_Sockets] --> ["Direct connection"]
        [NetBIOS] --> ["impacket/nmb.py"]
    end
    
    [SMB_SMB2_SMB3] --> [NTLM]
    [SMB_SMB2_SMB3] --> [Kerberos]
    [SMB_SMB2_SMB3] --> [SPNEGO]
    [DCERPC] --> [NTLM]
    [DCERPC] --> [Kerberos]
    [DCERPC] --> [NDR]
    [LDAP] --> [NTLM]
    [LDAP] --> [Kerberos]
    [Kerberos] --> [SPNEGO]
    [Kerberos] --> [GSSAPI]
    [Kerberos] --> [ASN1]
    [SMB_SMB2_SMB3] --> [TCP_Sockets]
    [SMB_SMB2_SMB3] --> [NetBIOS]
    [DCERPC] --> [TCP_Sockets]
    [DCERPC] --> [NetBIOS]
    [LDAP] --> [TCP_Sockets]
```

The diagram shows how application protocols depend on authentication protocols, which use specific encoding schemes over network transports.

Sources: [impacket/smb.py:1-70](), [impacket/smb3.py:12-57](), [impacket/ntlm.py:1-43](), [impacket/krb5/kerberosv5.py:1-45](), [impacket/dcerpc/v5/rpcrt.py:1-60]()

## Protocol Implementation Classes

Each protocol is implemented through dedicated classes that handle the low-level details of packet construction, parsing, and state management. High-level facade classes provide consistent interfaces across protocol versions.

**Key Protocol Classes**

| Protocol | Primary Class | File | Description |
|----------|--------------|------|-------------|
| SMB 1.0 | `SMB` | [impacket/smb.py:2300]() | Original CIFS/SMB protocol |
| SMB 2.x/3.x | `SMB3` | [impacket/smb3.py:186]() | Modern SMB2/SMB3 dialects |
| SMB Facade | `SMBConnection` | [impacket/smbconnection.py:46]() | Unified SMB1/SMB2/SMB3 interface |
| NTLM | `computeResponse` | [impacket/ntlm.py:42]() | Challenge-response authentication entry point |
| Kerberos | `getKerberosTGT` | [impacket/krb5/kerberosv5.py:97]() | Ticket Granting Ticket acquisition |
| DCE/RPC | `DCERPC_v5` | [impacket/dcerpc/v5/rpcrt.py:1-119]() | RPC runtime implementation |
| Cred Cache | `CCache` | [impacket/krb5/ccache.py:1-50]() | Kerberos credential cache handler |

Sources: [impacket/smbconnection.py:46-94](), [impacket/smb3.py:186-225](), [impacket/ntlm.py:42-50](), [impacket/krb5/kerberosv5.py:97-120](), [impacket/dcerpc/v5/rpcrt.py:1-40]()

## Authentication and Crypto Integration

Authentication protocols are integrated throughout the protocol stack. Both NTLM and Kerberos can be used with SMB, DCE/RPC, and LDAP. SPNEGO provides automatic negotiation between authentication mechanisms via `SPNEGO_NegTokenInit` [impacket/spnego.py:155]().

**Authentication Flow Across Protocols**

```mermaid
graph TB
    subgraph "Protocol Login Methods"
        [SMB_login] --> ["SMBConnection.login()"]
        [SMB_kerb] --> ["SMBConnection.kerberosLogin()"]
        [RPC_auth] --> ["DCERPC_v5.set_auth_type()"]
    end
    
    subgraph "Authentication Protocol Selection"
        [NTLM_flow] --> ["ntlm.computeResponse()"]
        [Kerb_flow] --> ["kerberosv5.getKerberosTGT()"]
        [SPNEGO_flow] --> ["spnego.SPNEGO_NegTokenResp"]
    end
    
    subgraph "Cryptographic Operations"
        [NTLM_crypto] --> ["HMAC-MD5, RC4"]
        [Kerb_crypto] --> ["AES-256, HMAC-SHA1"]
        [GSSAPI_wrap] --> ["gssapi.GSS_Wrap()"]
    end
    
    [SMB_login] --> [NTLM_flow]
    [SMB_kerb] --> [Kerb_flow]
    [RPC_auth] --> [NTLM_flow]
    [RPC_auth] --> [Kerb_flow]
    
    [NTLM_flow] --> [SPNEGO_flow]
    [Kerb_flow] --> [SPNEGO_flow]
    
    [NTLM_flow] --> [NTLM_crypto]
    [Kerb_flow] --> [Kerb_crypto]
    [Kerb_crypto] --> [GSSAPI_wrap]
```

The authentication layer provides message integrity through signing and confidentiality through sealing (encryption). These features are implemented differently across SMB versions and DCE/RPC authentication levels like `RPC_C_AUTHN_LEVEL_PKT_PRIVACY` [impacket/dcerpc/v5/rpcrt.py:118]().

Sources: [impacket/ntlm.py:42-49](), [impacket/krb5/kerberosv5.py:97-185](), [impacket/spnego.py:155-210](), [impacket/krb5/gssapi.py:174-213]()

## Protocol Packet Structures

Each protocol implementation uses structured packet formats built on Impacket's `Structure` framework [impacket/smb.py:65](). These provide reliable binary parsing and construction for network communications.

### SMB Packet Hierarchy

```mermaid
graph TD
    [Structure] --> ["impacket/structure.py"]
    
    subgraph "SMB1 Packets"
        [NewSMBPacket] --> ["SMB Header + Commands"]
    end
    
    subgraph "SMB3 Packets" 
        [SMB2Packet] --> ["SMB2/3 Base Packet"]
        [TransformHeader] --> ["SMB2_TRANSFORM_HEADER"]
    end
    
    [Structure] --> [NewSMBPacket]
    [Structure] --> [SMB2Packet]
    [SMB2Packet] --> [TransformHeader]
```

Sources: [impacket/smb.py:65-75](), [impacket/smb3.py:48-52](), [impacket/smbconnection.py:136-145]()

### Key Packet Classes

| Packet Class | Purpose | Key Fields |
|--------------|---------|------------|
| `NewSMBPacket` | SMB1 protocol wrapper | `Command`, `Flags1`, `Flags2` |
| `SMB2Packet` | SMB2/3 protocol wrapper | `Command`, `MessageID`, `SessionID` |
| `SPNEGO_NegTokenResp` | Auth negotiation response | `negState`, `supportedMech`, `responseToken` |
| `AS_REQ` | Kerberos Authentication Service Req | `pvno`, `msg-type`, `padata`, `req-body` |

Sources: [impacket/smb3.py:140](), [impacket/spnego.py:155](), [impacket/krb5/kerberosv5.py:121-135]()

## Session Management

Protocol sessions maintain connection state, handle authentication, and manage security contexts.

### SMB Session Lifecycle

The SMB session lifecycle involves negotiation, authentication, and ongoing session maintenance:

1. **Protocol Negotiation**: Automatic dialect selection via `negotiateSession()` at [impacket/smbconnection.py:95]().
2. **Authentication**: NTLM or Kerberos login through the `SMBConnection` facade.
3. **Session Security**: Message signing (e.g., `AES-CMAC` for SMB3) and encryption based on negotiated capabilities.
4. **Resource Management**: Handling `TreeConnect` [impacket/smb3.py:66]() and file operations.

Sessions automatically handle features like:
- **Message Signing**: Controlled by `RequireMessageSigning` at [impacket/smb3.py:194]().
- **Encryption**: Support for `AES-CCM` and `AES-GCM` in SMB3 dialects.
- **Credential Handling**: Integration with `CCache` for Kerberos tickets [impacket/krb5/ccache.py:193]().

Sources: [impacket/smbconnection.py:95-150](), [impacket/smb3.py:186-210](), [impacket/krb5/ccache.py:193-220]()

---

# Page: SMB Protocol Implementation

# SMB Protocol Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/smbserver.py](examples/smbserver.py)
- [impacket/smb.py](impacket/smb.py)
- [impacket/smb3.py](impacket/smb3.py)
- [impacket/smb3structs.py](impacket/smb3structs.py)
- [impacket/smbconnection.py](impacket/smbconnection.py)
- [impacket/smbserver.py](impacket/smbserver.py)

</details>



## Purpose and Scope

This document describes the SMB (Server Message Block) protocol implementation in Impacket, covering SMBv1, SMBv2, and SMBv3 dialects. The implementation provides complete client-side support for file operations, authentication, message signing, and encryption. For authentication mechanisms (NTLM, Kerberos) used by SMB, see [3.2]() and [3.3](). For DCE/RPC transport over SMB named pipes, see [3.4]().

## Architecture Overview

The SMB implementation is organized in three layers:

1.  **Protocol-specific implementations**: `SMB` class for SMBv1 ([impacket/smb.py:341-341]()) and `SMB3` class for SMBv2/2.1/3.0/3.1.1 ([impacket/smb3.py:186-186]())
2.  **Unified facade**: `SMBConnection` class that abstracts dialect differences ([impacket/smbconnection.py:46-46]())
3.  **Packet structures**: Binary format definitions in [impacket/smb3structs.py:21-21]()

### Natural Language to Code Entity Mapping: Core Components

```mermaid
graph TB
    subgraph "Application Layer"
        Tools["Client Tools<br/>(smbclient.py, psexec.py)"]
    end
    
    subgraph "Facade Layer"
        SMBConnection["SMBConnection<br/>(impacket/smbconnection.py)"]
    end
    
    subgraph "Protocol Implementation"
        SMB["SMB (v1)<br/>(impacket/smb.py)<br/>SMB_DIALECT='NT LM 0.12'"]
        SMB3["SMB3 (v2/v3)<br/>(impacket/smb3.py)<br/>SMB2_DIALECT_002/21/30/311"]
    end
    
    subgraph "Packet Structures"
        SMB1Structs["Structure (impacket/smb.py)"]
        SMB2Structs["SMB2Packet (impacket/smb3structs.py)"]
        SMB3Structs["SMB3Packet (impacket/smb3structs.py)"]
    end
    
    subgraph "Transport"
        NetBIOS["NetBIOSTCPSession<br/>(impacket/nmb.py)"]
    end
    
    Tools --> SMBConnection
    SMBConnection --> SMB
    SMBConnection --> SMB3
    SMB --> SMB1Structs
    SMB3 --> SMB2Structs
    SMB3 --> SMB3Structs
    SMB --> NetBIOS
    SMB3 --> NetBIOS
```

**Sources:** [impacket/smb.py:77-77](), [impacket/smb3.py:186-186](), [impacket/smbconnection.py:46-46](), [impacket/smb3structs.py:28-98]()

## Class Hierarchy and Responsibilities

| Class | File | Dialects Supported | Primary Responsibilities |
| :--- | :--- | :--- | :--- |
| `SMB` | [impacket/smb.py]() | NT LM 0.12 (SMBv1) | SMBv1 protocol, command structures, NTLM authentication [impacket/smb.py:341-621]() |
| `SMB3` | [impacket/smb3.py]() | 2.002, 2.1, 3.0, 3.1.1 | SMBv2/3 protocol, signing (AES-CMAC), encryption (AES-CCM) [impacket/smb3.py:186-276]() |
| `SMBConnection` | [impacket/smbconnection.py]() | All | Unified API, dialect negotiation, version abstraction [impacket/smbconnection.py:46-94]() |
| `SMB2Packet` | [impacket/smb3structs.py]() | 2.002, 2.1 | SMB2 packet format, header parsing [impacket/smb3structs.py:28-48]() |
| `SMB3Packet` | [impacket/smb3structs.py]() | 3.0, 3.1.1 | SMB3 packet format with encryption support [impacket/smb3structs.py:530-554]() |

**Sources:** [impacket/smb.py:341-341](), [impacket/smb3.py:186-186](), [impacket/smbconnection.py:46-46](), [impacket/smb3structs.py:28-28]()

## Protocol Negotiation

### Negotiation Flow

```mermaid
sequenceDiagram
    participant Client as SMBConnection
    participant Nego as negotiateSessionWildcard
    participant NetBIOS as NetBIOSTCPSession
    participant Server as SMB Server
    
    Client->>Nego: negotiateSession(preferredDialect)
    Nego->>NetBIOS: Create session (port 445/139)
    Nego->>Server: SMB_COM_NEGOTIATE<br/>(dialects: NT LM 0.12, SMB 2.002, SMB 2.???)
    
    alt Server supports SMB2+
        Server-->>Nego: SMB2 NEGOTIATE response (0xFE)
        Nego->>Client: Create SMB3 instance
        Client->>Client: Set dialect (002/21/30/311)
    else Server only supports SMB1
        Server-->>Nego: SMB1 NEGOTIATE response
        Nego->>Client: Create SMB instance
        Client->>Client: Set dialect (NT LM 0.12)
    end
```

**Sources:** [impacket/smbconnection.py:95-163](), [impacket/smbconnection.py:165-207]()

### Dialect Selection Logic

The negotiation process determines protocol version through a multi-step handshake:

1.  **Initial Negotiation** ([impacket/smbconnection.py:134-145]()): Client sends `SMB_COM_NEGOTIATE` with multiple dialect strings.
2.  **Response Parsing** ([impacket/smbconnection.py:136-145]()): First byte indicates protocol:
    *   `0xFE` = SMB2/3 response.
    *   `0xFF` = SMB1 response.
3.  **Dialect Refinement** ([impacket/smb3.py:560-678]()): For SMB2+, negotiate specific version (2.002, 2.1, 3.0, 3.1.1).

**SMB3 Negotiation Details:**

```mermaid
graph TB
    Start["negotiateSession()"]
    CheckPreferred{"preferredDialect<br/>specified?"}
    SendWildcard["Send negotiate with<br/>all dialects"]
    SendSpecific["Send negotiate with<br/>specific dialect"]
    
    ParseResp["Parse NEGOTIATE response"]
    CheckDialect{"Dialect<br/>revision"}
    
    SMB2["Set Dialect 2.002/2.1<br/>SMB2Packet"]
    SMB30["Set Dialect 3.0+<br/>SMB3Packet"]
    
    ProcessCtx["Process context list<br/>SMB 3.1.1 only"]
    CheckSigning{"RequireSigning or<br/>Dialect == 311?"}
    EnableSigning["RequireSigning = True"]
    
    CheckCaps["Check capabilities:<br/>LEASING, MULTI_CREDIT<br/>DIRECTORY_LEASING<br/>MULTI_CHANNEL<br/>PERSISTENT_HANDLES<br/>ENCRYPTION"]
    
    Start --> CheckPreferred
    CheckPreferred -->|No| SendWildcard
    CheckPreferred -->|Yes| SendSpecific
    SendWildcard --> ParseResp
    SendSpecific --> ParseResp
    
    ParseResp --> CheckDialect
    CheckDialect -->|"< 3.0"| SMB2
    CheckDialect -->|">= 3.0"| SMB30
    
    SMB30 --> CheckSigning
    SMB2 --> CheckSigning
    CheckSigning -->|Yes| EnableSigning
    CheckSigning -->|No| CheckCaps
    EnableSigning --> CheckCaps
    
    SMB30 --> ProcessCtx
    ProcessCtx --> CheckCaps
```

**Sources:** [impacket/smb3.py:560-681](), [impacket/smb3.py:412-432]()

### Context Processing (SMB 3.1.1)

SMB 3.1.1 introduces negotiate contexts for capability negotiation ([impacket/smb3structs.py:66-70]()):

| Context Type | Constant | Purpose |
| :--- | :--- | :--- |
| `SMB2_PREAUTH_INTEGRITY_CAPABILITIES` | 0x0001 | Pre-authentication integrity hash algorithm |
| `SMB2_ENCRYPTION_CAPABILITIES` | 0x0002 | Encryption cipher selection (AES-128-CCM, etc.) |
| `SMB2_COMPRESSION_CAPABILITIES` | 0x0003 | Compression algorithm support |
| `SMB2_NETNAME_NEGOTIATE_CONTEXT_ID` | 0x0005 | Server name verification |

**Sources:** [impacket/smb3.py:412-432](), [impacket/smb3structs.py:66-70]()

## Packet Structure

### SMB2/3 Packet Format

The `SMB2Packet` and `SMB3Packet` classes define the wire format. The header is 64 bytes long ([impacket/smb3structs.py:26-26]()).

```mermaid
graph LR
    subgraph "SMB2Packet Header"
        ProtocolID["ProtocolID (4 bytes)<br/>0xFE 'SMB'"]
        StructureSize["StructureSize (2 bytes)<br/>64"]
        CreditCharge["CreditCharge (2 bytes)"]
        Status["Status (4 bytes)"]
        Command["Command (2 bytes)"]
        Credits["CreditRequest (2 bytes)"]
        Flags["Flags (4 bytes)"]
        NextCommand["NextCommand (4 bytes)"]
        MessageID["MessageID (8 bytes)"]
        Reserved["Reserved (4 bytes)"]
        TreeID["TreeID (4 bytes)"]
        SessionID["SessionID (8 bytes)"]
        Signature["Signature (16 bytes)"]
    end
    
    ProtocolID --> StructureSize
    StructureSize --> CreditCharge
    CreditCharge --> Status
    Status --> Command
    Command --> Credits
    Credits --> Flags
    Flags --> NextCommand
    NextCommand --> MessageID
    MessageID --> Reserved
    Reserved --> TreeID
    TreeID --> SessionID
    SessionID --> Signature
```

**Sources:** [impacket/smb3structs.py:26-26](), [impacket/smb3structs.py:433-465]()

### Command Types

Key SMB2/3 commands implemented ([impacket/smb3structs.py:29-47]()):

| Command | Value | Class/Function | Purpose |
| :--- | :--- | :--- | :--- |
| `SMB2_NEGOTIATE` | 0x0000 | `SMB2Negotiate` | Protocol negotiation |
| `SMB2_SESSION_SETUP` | 0x0001 | `SMB2SessionSetup` | Authentication |
| `SMB2_LOGOFF` | 0x0002 | `SMB2Logoff` | Session termination |
| `SMB2_TREE_CONNECT` | 0x0003 | `SMB2TreeConnect` | Share connection |
| `SMB2_CREATE` | 0x0005 | `SMB2Create` | File/directory creation |
| `SMB2_READ` | 0x0008 | `SMB2Read` | File read |
| `SMB2_WRITE` | 0x0009 | `SMB2Write` | File write |
| `SMB2_QUERY_INFO` | 0x0010 | `SMB2QueryInfo` | File/filesystem metadata |

**Sources:** [impacket/smb3structs.py:29-47]()

## Session Management

### Session State Tracking

The `SMB3` class maintains session state in the `_Session` dictionary ([impacket/smb3.py:245-273]()):

| Key | Description |
| :--- | :--- |
| `SessionID` | Unique identifier assigned by server [impacket/smb3.py:245-245]() |
| `SessionKey` | Key derived from authentication [impacket/smb3.py:248-248]() |
| `SigningKey` | Key used for AES-CMAC or HMAC-SHA256 [impacket/smb3.py:250-250]() |
| `EncryptionKey` | Key used for AES-CCM encryption [impacket/smb3.py:252-252]() |
| `TreeConnectTable` | Dict mapping TreeIDs to `TREE_CONNECT` [impacket/smb3.py:246-246]() |

**Sources:** [impacket/smb3.py:245-273]()

### Tree Connect Structure

Each connected share is tracked in `TREE_CONNECT` ([impacket/smb3.py:66-78]()):

```python
TREE_CONNECT = {
    'ShareName'       : '',
    'TreeConnectId'   : 0,
    'Session'         : 0,
    'IsDfsShare'      : False,
    'EncryptData'     : False,
    'IsScaleoutShare' : False,
}
```

**Sources:** [impacket/smb3.py:66-78]()

## Authentication Integration

### Login Methods

The `SMBConnection` facade provides multiple authentication methods:

```mermaid
graph TB
    LoginMethods["SMBConnection Methods"]
    
    NTLMLogin["login(user, password, domain, ...)<br/>(impacket/smbconnection.py:272)"]
    KerbLogin["kerberosLogin(user, password, domain, ...)<br/>(impacket/smbconnection.py:321)"]
    
    SMB1Path["SMB.login()<br/>(impacket/smb.py:693)"]
    SMB3Path["SMB3.login()<br/>(impacket/smb3.py:871)"]
    
    NTLMAuth["ntlm.py"]
    KerbAuth["krb5/gssapi.py"]
    
    LoginMethods --> NTLMLogin
    LoginMethods --> KerbLogin
    
    NTLMLogin -->|"Dialect == SMB_DIALECT"| SMB1Path
    NTLMLogin -->|"Dialect != SMB_DIALECT"| SMB3Path
    KerbLogin -->|"Dialect == SMB_DIALECT"| SMB1Path
    KerbLogin -->|"Dialect != SMB_DIALECT"| SMB3Path
    
    SMB1Path --> NTLMAuth
    SMB3Path --> KerbAuth
```

**Sources:** [impacket/smbconnection.py:272-351](), [impacket/smb3.py:871-1019]()

### Key Derivation for SMB 3.x

For dialects >= 3.0, keys are derived using `crypto.KDF_CounterMode` ([impacket/smb3.py:850-869]()):
*   **SigningKey**: Derived using label `"SmbSign\x00"` and context `"SMB2AESCMAC\x00"`.
*   **EncryptionKey**: Derived using label `"ServerIn \x00"` and context `"SMB2AESCCM\x00"`.
*   **DecryptionKey**: Derived using label `"ServerOut\x00"` and context `"SMB2AESCCM\x00"`.

**Sources:** [impacket/smb3.py:850-869]()

## Message Signing

### Signing Algorithm Selection

| Dialect | Algorithm | Key Source |
| :--- | :--- | :--- |
| 2.002, 2.1 | HMAC-SHA256 | `SessionKey` [impacket/smb3.py:434-444]() |
| 3.0+ | AES-128-CMAC | Derived `SigningKey` [impacket/smb3.py:434-444]() |

**Sources:** [impacket/smb3.py:434-444]()

### Signing Process

1.  Set `SMB2_FLAGS_SIGNED` in packet flags ([impacket/smb3.py:469-469]()).
2.  Zero out the `Signature` field ([impacket/smb3.py:435-435]()).
3.  Calculate cryptographic hash over the entire packet.
4.  Insert resulting 16 bytes into the `Signature` field ([impacket/smb3.py:443-443]()).

**Sources:** [impacket/smb3.py:434-507]()

## Encryption (SMB 3.0+)

### Transform Header

Encrypted packets are wrapped in an `SMB2_TRANSFORM_HEADER` (Protocol ID `0xFD` 'SMB') ([impacket/smb3structs.py:530-554]()):

```python
class SMB2_TRANSFORM_HEADER(Structure):
    structure = (
        ('ProtocolID','"\xfdSMB"'),
        ('Signature','16s=""'),
        ('Nonce','16s=""'),
        ('OriginalMessageSize','<L=0'),
        ('Reserved','<H=0'),
        ('Flags','<H=0'),
        ('SessionID','<Q=0'),
    )
```

**Sources:** [impacket/smb3structs.py:530-554]()

### Encryption Process

1.  Generate an 11-byte nonce ([impacket/smb3.py:491-491]()).
2.  Initialize `AES.new(EncryptionKey, AES.MODE_CCM, nonce)` ([impacket/smb3.py:495-495]()).
3.  Add the `transformHeader` from byte 20 onwards as Associated Authenticated Data (AAD) ([impacket/smb3.py:496-496]()).
4.  Encrypt the plaintext packet and append the authentication tag (signature) ([impacket/smb3.py:497-498]()).

**Sources:** [impacket/smb3.py:487-507]()

## File Operations

### Create/Open Files

The `createFile` and `openFile` methods in `SMBConnection` abstract dialect differences ([impacket/smbconnection.py:422-554]()):

*   **SMB1**: Uses `SMB_COM_NT_CREATE_ANDX` ([impacket/smb.py:1120-1120]()).
*   **SMB3**: Uses `SMB2_CREATE` ([impacket/smb3.py:1260-1260]()).

**Sources:** [impacket/smbconnection.py:422-554](), [impacket/smb3.py:1260-1260]()

### Access Mask Flags

Common access rights used in file operations ([impacket/smb.py:284-302]()):

| Constant | Value | Description |
| :--- | :--- | :--- |
| `FILE_READ_DATA` | 0x00000001 | Right to read data |
| `FILE_WRITE_DATA` | 0x00000002 | Right to write data |
| `GENERIC_READ` | 0x80000000 | Generic read access |
| `GENERIC_WRITE` | 0x40000000 | Generic write access |

**Sources:** [impacket/smb.py:284-302]()

## SMB Server Implementation

Impacket includes a `SimpleSMBServer` for testing and protocol emulation ([impacket/smbserver.py:81-81]()).

### Server Features
*   **Share Management**: Add shares with `addShare()` ([impacket/smbserver.py:87-87]()).
*   **Authentication**: Supports NTLM and Kerberos via `setNTLMSupport()` and `setKerberosSupport()` ([impacket/smbserver.py:90-91]()).
*   **Credential Capture**: Can output hashes in John the Ripper format via `outputToJohnFormat()` ([impacket/smbserver.py:143-143]()).
*   **Signing Support**: Can authenticate clients enforcing signing using computer accounts ([impacket/smbserver.py:125-125]()).

**Sources:** [impacket/smbserver.py:81-164](), [examples/smbserver.py:81-125]()

---

# Page: NTLM Authentication

# NTLM Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [impacket/krb5/gssapi.py](impacket/krb5/gssapi.py)
- [impacket/ntlm.py](impacket/ntlm.py)
- [impacket/spnego.py](impacket/spnego.py)
- [tests/ImpactPacket/test_IP.py](tests/ImpactPacket/test_IP.py)
- [tests/ImpactPacket/test_LinuxSLL.py](tests/ImpactPacket/test_LinuxSLL.py)
- [tests/SMB_RPC/test_ntlm.py](tests/SMB_RPC/test_ntlm.py)

</details>



## Purpose and Scope

This document describes the NTLM (NT LAN Manager) authentication protocol implementation in Impacket, covering message structures, cryptographic functions, and session security mechanisms. NTLM provides challenge-response authentication and optional message signing/sealing for network protocols.

For Kerberos authentication, see [Kerberos Authentication](#3.3). For SPNEGO negotiation that wraps NTLM, see the SPNEGO integration section below. For protocol-specific authentication usage (SMB, LDAP, DCE/RPC), see [SMB Protocol Implementation](#3.1), [LDAP Protocol](#3.6), and [DCE/RPC Infrastructure](#3.4).

## NTLM Protocol Overview

NTLM implements a three-way challenge-response authentication handshake between client and server. The protocol supports two versions: NTLMv1 (legacy) and NTLMv2 (modern, more secure). Impacket defaults to NTLMv2 unless explicitly configured otherwise via the `USE_NTLMv2` global variable [impacket/ntlm.py:37]().

```mermaid
sequenceDiagram
    participant Client
    participant Server
    
    Client->>Server: Type 1 (NEGOTIATE)
    Note over Client,Server: Client declares capabilities<br/>and requests authentication
    
    Server->>Client: Type 2 (CHALLENGE)
    Note over Server,Client: Server sends 8-byte challenge<br/>and declares capabilities
    
    Client->>Server: Type 3 (AUTHENTICATE)
    Note over Client,Server: Client sends response computed<br/>from challenge + credentials
    
    Note over Client,Server: Authentication complete<br/>Session keys established
```

**Sources:** [impacket/ntlm.py:28-37](), [impacket/ntlm.py:200-203]()

### Version Selection

The protocol version is controlled at the client level and is not explicitly negotiated. Both client and server must use the same version for authentication to succeed. The `USE_NTLMv2` global variable controls the default behavior [impacket/ntlm.py:37]().

| Version | Key Feature | Security Level |
|---------|-------------|----------------|
| NTLMv1 | Fixed DES-based responses | Vulnerable to rainbow tables |
| NTLMv1 + ESS | Extended Session Security with MD5 | Improved but still weak |
| NTLMv2 | HMAC-MD5 based responses with timestamp | Modern, recommended |

**Sources:** [impacket/ntlm.py:37](), [impacket/ntlm.py:42-49]()

## Core Message Structures

### Type 1: NTLMAuthNegotiate

The NEGOTIATE message initiates authentication by declaring client capabilities through negotiation flags. The client optionally includes domain and workstation names, and may include version information.

```mermaid
classDiagram
    class NTLMAuthNegotiate {
        +bytes signature "NTLMSSP\x00"
        +int message_type 0x01
        +int flags
        +str domain_name
        +str host_name
        +VERSION os_version
        +getData() bytes
        +fromString(data) void
        +setWorkstation(name) void
    }
    
    class VERSION {
        +byte ProductMajorVersion
        +byte ProductMinorVersion
        +short ProductBuild
        +byte[3] Reserved
        +byte NTLMRevisionCurrent
    }
    
    NTLMAuthNegotiate --> VERSION
```

Key negotiation flags include:
- `NTLMSSP_NEGOTIATE_UNICODE` (0x00000001): Unicode character encoding [impacket/ntlm.py:129]()
- `NTLMSSP_NEGOTIATE_NTLM` (0x00000200): NTLM authentication [impacket/ntlm.py:138]()
- `NTLMSSP_NEGOTIATE_EXTENDED_SESSIONSECURITY` (0x00080000): Extended session security [impacket/ntlm.py:116]()
- `NTLMSSP_NEGOTIATE_SIGN` (0x00000010): Message signing [impacket/ntlm.py:144]()
- `NTLMSSP_NEGOTIATE_SEAL` (0x00000020): Message encryption [impacket/ntlm.py:143]()
- `NTLMSSP_NEGOTIATE_KEY_EXCH` (0x40000000): Session key exchange [impacket/ntlm.py:76]()
- `NTLMSSP_NEGOTIATE_128` (0x20000000): 128-bit encryption [impacket/ntlm.py:85]()

**Sources:** [impacket/ntlm.py:65-197](), [impacket/ntlm.py:271-280](), [impacket/ntlm.py:282-340]()

### Type 2: NTLMAuthChallenge

The CHALLENGE message contains the server's 8-byte random challenge and declares server capabilities. It includes the `TargetInfoFields` containing name-value pairs about the server (hostname, domain, DNS names, timestamp).

```mermaid
classDiagram
    class NTLMAuthChallenge {
        +bytes signature "NTLMSSP\x00"
        +int message_type 0x02
        +str domain_name
        +int flags
        +bytes[8] challenge
        +bytes TargetInfoFields
        +VERSION Version
        +getData() bytes
        +fromString(data) void
    }
    
    class AV_PAIRS {
        +dict fields
        +__setitem__(key, value)
        +__getitem__(key)
        +getData() bytes
        +fromString(data) void
    }
    
    NTLMAuthChallenge --> AV_PAIRS : contains
```

The `TargetInfoFields` is an `AV_PAIRS` structure containing attribute-value pairs:
- `NTLMSSP_AV_HOSTNAME` (0x01): Server hostname [impacket/ntlm.py:205]()
- `NTLMSSP_AV_DOMAINNAME` (0x02): Domain name [impacket/ntlm.py:206]()
- `NTLMSSP_AV_DNS_HOSTNAME` (0x03): DNS hostname [impacket/ntlm.py:207]()
- `NTLMSSP_AV_DNS_DOMAINNAME` (0x04): DNS domain name [impacket/ntlm.py:208]()
- `NTLMSSP_AV_TIME` (0x07): Server timestamp [impacket/ntlm.py:211]()
- `NTLMSSP_AV_CHANNEL_BINDINGS` (0x0a): Channel binding hash [impacket/ntlm.py:214]()

**Sources:** [impacket/ntlm.py:204-216](), [impacket/ntlm.py:217-267](), [impacket/ntlm.py:357-394]()

### Type 3: NTLMAuthChallengeResponse

The AUTHENTICATE message contains the client's computed responses (LM and NT responses), along with domain, user, and workstation information. It may include an encrypted session key for establishing secure communications.

```mermaid
classDiagram
    class NTLMAuthChallengeResponse {
        +bytes signature "NTLMSSP\x00"
        +int message_type 0x03
        +bytes lanman LM response
        +bytes ntlm NT response
        +str domain_name
        +str user_name
        +str host_name
        +bytes session_key
        +int flags
        +VERSION Version
        +bytes MIC Message Integrity Code
        +getData() bytes
        +fromString(data) void
        +getUserString() str
    }
```

**Sources:** [impacket/ntlm.py:395-527]()

## Authentication Flow and Response Computation

The core authentication logic is encapsulated in the `computeResponse()` function [impacket/ntlm.py:42-49](), which dispatches to version-specific implementations based on the `use_ntlmv2` parameter.

```mermaid
graph TD
    A["computeResponse()"] -->|use_ntlmv2=True| B["computeResponseNTLMv2()"]
    A -->|use_ntlmv2=False| C["computeResponseNTLMv1()"]
    
    B --> D["NTOWFv2()<br/>HMAC-MD5(MD4(password), user+domain)"]
    B --> E["Create temp with<br/>timestamp + clientChallenge + TargetInfo"]
    B --> F["ntResponse = HMAC-MD5(responseKeyNT,<br/>serverChallenge + temp)"]
    B --> G["lmResponse = HMAC-MD5(responseKeyNT,<br/>serverChallenge + clientChallenge)"]
    
    C --> H["NTOWFv1()<br/>MD4(password)"]
    C --> I["LMOWFv1()<br/>DES(uppercase_password)"]
    C -->|Extended Session Security| J["MD5(serverChallenge +<br/>clientChallenge)[:8]"]
    C -->|Standard| K["DES encrypt with<br/>password-derived keys"]
```

**Sources:** [impacket/ntlm.py:42-49](), [impacket/ntlm.py:749-772](), [impacket/ntlm.py:814-897]()

### NTLMv1 Response Computation

NTLMv1 uses DES-based encryption with password-derived keys:

1. **LM Hash**: `compute_lmhash()` - DES-encrypts a known plaintext with password (uppercase, max 14 chars) [impacket/ntlm.py:774-791]().
2. **NT Hash**: `compute_nthash()` - MD4 hash of UTF-16LE encoded password [impacket/ntlm.py:793-801]().
3. **Response**: `get_ntlmv1_response()` - DES-encrypts server challenge using hash-derived keys [impacket/ntlm.py:562-586]().

The `ntlmssp_DES_encrypt()` function splits the 16-byte hash into three 7-byte keys and performs three DES encryptions of the 8-byte challenge [impacket/ntlm.py:562-586]().

**Sources:** [impacket/ntlm.py:562-586](), [impacket/ntlm.py:774-812]()

### NTLMv2 Response Computation

NTLMv2 uses HMAC-MD5 with additional entropy:

1. **Response Key**: `NTOWFv2()` - HMAC-MD5 of NT hash with user+domain as key [impacket/ntlm.py:905-916]().
2. **Temp Structure**: Contains timestamp, client challenge, target info [impacket/ntlm.py:814-897]().
3. **NT Response**: HMAC-MD5 of response key with (serverChallenge + temp) [impacket/ntlm.py:814-897]().
4. **LM Response**: HMAC-MD5 of response key with (serverChallenge + clientChallenge + padding) [impacket/ntlm.py:918-929]().

The temp structure includes the server's TargetInfo, making the response unique per authentication attempt and resistant to replay attacks.

**Sources:** [impacket/ntlm.py:814-897](), [impacket/ntlm.py:905-916](), [impacket/ntlm.py:918-929]()

## High-Level Authentication Functions

Two convenience functions wrap the complete NTLM handshake:

```mermaid
graph LR
    A["getNTLMSSPType1()"] --> B["NTLMAuthNegotiate"]
    B --> C["Set flags based on<br/>signingRequired, use_ntlmv2"]
    
    D["getNTLMSSPType3()"] --> E["Parse Type 2"]
    E --> F["computeResponse()"]
    F --> G["KXKEY() - derive key exchange key"]
    G --> H["generateEncryptedSessionKey()"]
    H --> I["NTLMAuthChallengeResponse"]
```

The `getNTLMSSPType1()` function creates an initial negotiate message with appropriate flags [impacket/ntlm.py:590-624](). The `getNTLMSSPType3()` function processes the challenge and creates the authenticate message, returning both the response message and the exported session key [impacket/ntlm.py:626-738]().

**Sources:** [impacket/ntlm.py:590-624](), [impacket/ntlm.py:626-738]()

## Cryptographic Key Derivation

NTLM derives multiple keys from the session base key for different security purposes.

```mermaid
graph TD
    A["Session Base Key<br/>(from password)"] --> B["KXKEY()<br/>Key Exchange Key"]
    B --> C["generateEncryptedSessionKey()<br/>Random Session Key"]
    
    C --> D["SIGNKEY()<br/>Signing Key"]
    C --> E["SEALKEY()<br/>Sealing Key"]
    
    D --> F["Client → Server<br/>HMAC-MD5"]
    D --> G["Server → Client<br/>HMAC-MD5"]
    
    E --> H["Client → Server<br/>RC4 or AES"]
    E --> I["Server → Client<br/>RC4 or AES"]
```

### Key Functions

| Function | Purpose | Output |
|----------|---------|--------|
| `SIGNKEY()` | Derives signing key from session key | 16 bytes for HMAC [impacket/ntlm.py:953-970]() |
| `SEALKEY()` | Derives sealing key from session key | 16 bytes for RC4/AES [impacket/ntlm.py:972-990]() |
| `KXKEY()` | Derives key exchange key from session base key | 16 bytes [impacket/ntlm.py:854-877]() |
| `generateEncryptedSessionKey()` | Encrypts random session key with KXKey | 16 bytes [impacket/ntlm.py:931-951]() |

For extended session security, keys are derived using specific MD5-based magic constants [impacket/ntlm.py:953-990]().

**Sources:** [impacket/ntlm.py:854-877](), [impacket/ntlm.py:931-951](), [impacket/ntlm.py:953-990]()

## Session Security: Signing and Sealing

Once authentication completes, NTLM provides message integrity (signing) and confidentiality (sealing) through the derived session keys.

### Message Signing (MAC)

The `MAC()` function computes a message signature using HMAC-MD5 [impacket/ntlm.py:818-844](). For extended session security (NTLMv2), the MAC structure contains a version, a checksum, and a sequence number [impacket/ntlm.py:546-558]().

**Sources:** [impacket/ntlm.py:546-558](), [impacket/ntlm.py:818-844]()

### Message Sealing (Encryption)

The `SEAL()` function encrypts the message and computes a signature using RC4 (for NTLMv1/v2) [impacket/ntlm.py:846-852]().

**Sources:** [impacket/ntlm.py:846-852]()

## SPNEGO Integration

SPNEGO (Simple and Protected GSSAPI Negotiation Mechanism) wraps NTLM for protocol negotiation [impacket/spnego.py:12](). The `SPNEGOCipher` class manages the NTLM session security state [impacket/spnego.py:414-477]().

```mermaid
graph TD
    A["SPNEGO_NegTokenInit"] --> B["MechTypes List"]
    B --> C["NTLMSSP OID:<br/>+\x06\x01\x04\x01\x827\x02\x02\n"]
    A --> D["MechToken"]
    D --> E["NTLMAuthNegotiate"]
```

**Sources:** [impacket/spnego.py:26-42](), [impacket/spnego.py:155-327](), [impacket/spnego.py:414-477]()

### SPNEGOCipher Class

The `SPNEGOCipher` class encapsulates NTLM session security with separate keys for client and server directions, maintaining sequence numbers for encryption and signing [impacket/spnego.py:414-477]().

**Sources:** [impacket/spnego.py:414-477]()

## Testing and Verification

The test suite in `tests/SMB_RPC/test_ntlm.py` validates NTLM implementation against known test vectors from Microsoft specifications [tests/SMB_RPC/test_ntlm.py:20-343]().

**Sources:** [tests/SMB_RPC/test_ntlm.py:20-343]()

## Configuration and Globals

Key global configuration variables:

| Variable | Default | Purpose |
|----------|---------|---------|
| `USE_NTLMv2` | `True` | Controls NTLMv1 vs NTLMv2 usage [impacket/ntlm.py:37]() |
| `TEST_CASE` | `False` | Disables randomness for testing [impacket/ntlm.py:38]() |
| `DEFAULT_LM_HASH` | `AAD3B435B51404EE...` | Empty LM hash constant [impacket/ntlm.py:40]() |

**Sources:** [impacket/ntlm.py:37-40]()

---

# Page: Kerberos Authentication

# Kerberos Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/badsuccessor.py](examples/badsuccessor.py)
- [examples/describeTicket.py](examples/describeTicket.py)
- [impacket/crypto.py](impacket/crypto.py)
- [impacket/dcerpc/v5/drsuapi.py](impacket/dcerpc/v5/drsuapi.py)
- [impacket/hresult_errors.py](impacket/hresult_errors.py)
- [impacket/krb5/__init__.py](impacket/krb5/__init__.py)
- [impacket/krb5/asn1.py](impacket/krb5/asn1.py)
- [impacket/krb5/ccache.py](impacket/krb5/ccache.py)
- [impacket/krb5/constants.py](impacket/krb5/constants.py)
- [impacket/krb5/crypto.py](impacket/krb5/crypto.py)
- [impacket/krb5/kerberosv5.py](impacket/krb5/kerberosv5.py)
- [impacket/krb5/keytab.py](impacket/krb5/keytab.py)
- [impacket/krb5/types.py](impacket/krb5/types.py)
- [tests/data/ccache-v1](tests/data/ccache-v1)
- [tests/data/ccache-v2](tests/data/ccache-v2)
- [tests/data/ccache-v3](tests/data/ccache-v3)
- [tests/data/ccache-v3-kirbi](tests/data/ccache-v3-kirbi)
- [tests/data/ccache-v4](tests/data/ccache-v4)
- [tests/data/ccache-v4-kirbi](tests/data/ccache-v4-kirbi)
- [tests/misc/test_ccache.py](tests/misc/test_ccache.py)

</details>



## Purpose and Scope

This document describes Impacket's implementation of Kerberos v5 authentication (RFC 4120), which provides strong authentication for network protocols. It covers ticket acquisition (TGT and TGS), credential caching (ccache), keytab support, AP-REQ construction, GSSAPI message wrapping, and PAC structure parsing.

For NTLM authentication, see [NTLM Authentication](). For higher-level protocol authentication flows, see [SMB Protocol Implementation](), [LDAP Protocol](), and [DCE/RPC Infrastructure]().

## Architecture Overview

Kerberos authentication in Impacket is implemented across several modules. The core functionality resides in the `krb5` package, with integration points in protocol-specific implementations.

### Core Components and Their Roles

```mermaid
graph TB
    subgraph "Ticket Acquisition Layer [kerberosv5.py]"
        getKerberosTGT["getKerberosTGT()"]
        getKerberosTGS["getKerberosTGS()"]
        sendReceive["sendReceive()"]
    end
    
    subgraph "Credential Management [ccache.py / keytab.py]"
        CCache["CCache class"]
        Keytab["Keytab class"]
        parseFile["CCache.parseFile()"]
    end
    
    subgraph "ASN.1 Structures [asn1.py]"
        AS_REQ["AS_REQ"]
        AS_REP["AS_REP"]
        TGS_REQ["TGS_REQ"]
        TGS_REP["TGS_REP"]
        AP_REQ["AP_REQ"]
        Ticket["Ticket"]
    end
    
    subgraph "Cryptography [crypto.py]"
        Key["Key class"]
        enctype_table["_enctype_table"]
        KeyUsage["Key Usage Constants"]
    end
    
    subgraph "GSSAPI Wrapping [gssapi.py]"
        GSSAPI["GSSAPI_AES / GSSAPI_RC4"]
        GSS_GetMIC["GSS_GetMIC()"]
        GSS_Wrap["GSS_Wrap()"]
    end
    
    getKerberosTGT --> AS_REQ
    getKerberosTGT --> sendReceive
    sendReceive --> AS_REP
    getKerberosTGS --> TGS_REQ
    getKerberosTGS --> AP_REQ
    sendReceive --> TGS_REP
    
    CCache --> Ticket
    Keytab --> Key
    
    AS_REP --> Key
    TGS_REP --> Key
    Key --> enctype_table
    
    GSSAPI --> GSS_GetMIC
    GSSAPI --> GSS_Wrap
    AP_REQ --> GSSAPI
```

**Sources:** [impacket/krb5/kerberosv5.py:1-95](), [impacket/krb5/ccache.py:1-45](), [impacket/krb5/gssapi.py:1-42](), [impacket/krb5/asn1.py:1-188]()

| Component | File | Primary Classes/Functions | Purpose |
|-----------|------|--------------------------|---------|
| Ticket Acquisition | `kerberosv5.py` | `getKerberosTGT()`, `getKerberosTGS()` | Request TGT and service tickets from KDC |
| Credential Cache | `ccache.py` | `CCache`, `Credential`, `Principal` | Parse and save Kerberos credential caches |
| Keytab Support | `keytab.py` | `Keytab`, `KeytabEntry` | Handle Kerberos keytab file format |
| GSSAPI Layer | `gssapi.py` | `GSSAPI_RC4`, `GSSAPI_AES256` | Message integrity and confidentiality |
| ASN.1 Types | `asn1.py` | `AS_REQ`, `TGS_REQ`, `AP_REQ`, `Ticket` | Protocol message structures via pyasn1 |
| Cryptography | `crypto.py` | `Key`, `_enctype_table`, `string_to_key` | Key derivation and encryption operations |

## Ticket Acquisition Flow

### TGT Acquisition (AS-REQ/AS-REP)

The `getKerberosTGT()` function handles initial authentication. It supports passwords, NT hashes, and raw AES keys.

```mermaid
sequenceDiagram
    participant Client as getKerberosTGT()
    participant sendReceive
    participant KDC as KDC (Port 88)
    participant Crypto as crypto.py
    
    Client->>Client: Build AS_REQ with PA_PAC_REQUEST
    Client->>sendReceive: AS_REQ (No Pre-Auth)
    sendReceive->>KDC: TCP/UDP Request
    KDC-->>sendReceive: KRB_ERROR (PREAUTH_REQUIRED)
    sendReceive-->>Client: KRB_ERROR + PA_DATA (Salt/Etype)
    
    Client->>Crypto: string_to_key(password, salt)
    Crypto-->>Client: Key Object
    Client->>Client: Build PA_ENC_TIMESTAMP
    Client->>Crypto: encrypt(Key, Usage 1, timestamp)
    
    Client->>sendReceive: AS_REQ (With PA_ENC_TIMESTAMP)
    sendReceive->>KDC: Authenticated Request
    KDC-->>sendReceive: AS_REP
    sendReceive-->>Client: AS_REP
    
    Client->>Crypto: decrypt(Key, Usage 3, enc_part)
    Crypto-->>Client: EncASRepPart (Session Key)
```

**Sources:** [impacket/krb5/kerberosv5.py:97-195](), [impacket/krb5/kerberosv5.py:270-360](), [impacket/krb5/crypto.py:71-118]()

### Service Ticket Acquisition (TGS-REQ/TGS-REP)

The `getKerberosTGS()` function uses a TGT to request access to specific SPNs.

1. **Authenticator**: An `Authenticator` is built and encrypted with the TGT session key using **Key Usage 7** [impacket/krb5/kerberosv5.py:409-415]().
2. **PA-TGS-REQ**: The encrypted authenticator and TGT are wrapped in an `AP_REQ` and placed in the `padata` of a `TGS_REQ` [impacket/krb5/kerberosv5.py:417-430]().
3. **Session Key**: The new service session key is decrypted from the `TGS_REP` using **Key Usage 8** [impacket/krb5/kerberosv5.py:470-475]().

**Sources:** [impacket/krb5/kerberosv5.py:369-500]()

## Credential Management

### Credential Cache (ccache)
Impacket implements the MIT Kerberos Credential Cache format in `ccache.py`. It supports versions 3 and 4 [impacket/krb5/ccache.py:224-230]().

- **`CCache.loadFile()`**: Loads a ccache file from disk [impacket/krb5/ccache.py:581-610]().
- **`CCache.parseFile()`**: A high-level helper to find and extract specific TGT/TGS from the default cache path (KRB5CCNAME) [impacket/krb5/ccache.py:352-380]().
- **`Credential.toTGT()` / `toTGS()`**: Converts internal cache structures back into ASN.1 objects for use in requests [impacket/krb5/ccache.py:302-350]().

**Sources:** [impacket/krb5/ccache.py:193-350](), [impacket/krb5/ccache.py:581-650]()

### Keytab Support
The `Keytab` class in `keytab.py` implements the Kerberos keytab format, allowing authentication using stored long-term keys instead of passwords.

- **`Keytab.loadFile()`**: Parses keytab entries containing principals, timestamps, and `KeyBlock` data [impacket/krb5/keytab.py:225-250]().
- **`Keytab.get_key()`**: Retrieves the best key for a principal based on encryption type preference (AES256 > AES128 > RC4) [impacket/krb5/keytab.py:252-270]().

**Sources:** [impacket/krb5/keytab.py:145-210](), [impacket/krb5/keytab.py:209-270]()

## GSSAPI and AP-REQ Construction

When a service ticket is used to authenticate a protocol session (SMB, LDAP, etc.), an `AP_REQ` is constructed.

### AP-REQ Components
- **Ticket**: The service ticket obtained from TGS-REP [impacket/krb5/asn1.py:187-193]().
- **Authenticator**: Contains a checksum (often `CheckSumField`) encrypted with the service session key using **Key Usage 11** [impacket/krb5/gssapi.py:109-115]().
- **GSSAPI Wrapping**: The `AP_REQ` is typically wrapped in a GSSAPI header for SPNEGO negotiation [impacket/krb5/gssapi.py:42-100]().

### GSSAPI Protection
Post-authentication, the `GSSAPI` classes provide:
- **`GSS_GetMIC()`**: Generates a Message Integrity Check (signature) [impacket/krb5/gssapi.py:150-180]().
- **`GSS_Wrap()`**: Provides confidentiality by encrypting the payload [impacket/krb5/gssapi.py:190-240]().

**Sources:** [impacket/krb5/gssapi.py:109-240](), [impacket/krb5/asn1.py:187-210]()

## PAC (Privilege Attribute Certificate)

Impacket can parse the PAC structures found in the `AuthorizationData` of a ticket.

### PAC Structure Parsing
The `impacket/krb5/pac.py` module (referenced in `describeTicket.py`) handles the complex NDR-encoded structures within the PAC.

- **`PAC_LOGON_INFO`**: Contains user SIDs, group SIDs, and account metadata [examples/describeTicket.py:46-80]().
- **`PAC_SIGNATURE_DATA`**: Contains the KDC and Server signatures for ticket validation.
- **`AD_IF_RELEVANT`**: The container within the Kerberos ticket that holds the PAC [examples/describeTicket.py:38]().

**Sources:** [examples/describeTicket.py:34-117](), [impacket/krb5/constants.py:135-150]()

## Key Usage Values

Key usage values are critical for Kerberos security, ensuring keys derived for one purpose cannot be used for another.

| Usage | Constant Name | Description |
|-------|---------------|-------------|
| 1 | `AS_REQ_PA_ENC_TIMESTAMP` | AS-REQ PA-ENC-TIMESTAMP |
| 3 | `AS_REP_ENCPART` | AS-REP encrypted part |
| 7 | `TGS_REQ_PA_TGS_REQ_PADATA` | TGS-REQ PA-TGS-REQ Authenticator |
| 8 | `TGS_REP_ENCPART_SESSION` | TGS-REP encrypted part (Session Key) |
| 11 | `AP_REQ_AUTHENTICATOR` | AP-REQ Authenticator |
| 16 | `KERB_NON_KERB_SALT` | Salt for non-Kerberos keys |

**Sources:** [impacket/krb5/constants.py:130-132](), [impacket/krb5/kerberosv5.py:279](), [impacket/krb5/kerberosv5.py:409](), [impacket/krb5/kerberosv5.py:470]()

## Cryptography and Enctypes

Impacket supports the following encryption types via the `_enctype_table` in `crypto.py`:
- **AES256-CTS-HMAC-SHA1-96** (Etype 18) [impacket/krb5/crypto.py:77]().
- **AES128-CTS-HMAC-SHA1-96** (Etype 17) [impacket/krb5/crypto.py:76]().
- **RC4-HMAC** (Etype 23) [impacket/krb5/crypto.py:78]().

### Key Derivation
- **`string_to_key`**: Converts a password and salt into a cryptographic key using PBKDF2 (for AES) or MD4 (for RC4) [impacket/krb5/crypto.py:195-210]().
- **`nfold`**: Implementation of the RFC 3961 n-fold algorithm for key stretching [impacket/krb5/crypto.py:120-150]().

**Sources:** [impacket/krb5/crypto.py:71-118](), [impacket/krb5/crypto.py:120-210]()

---

# Page: DCE/RPC Infrastructure

# DCE/RPC Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [impacket/dcerpc/v5/dcomrt.py](impacket/dcerpc/v5/dcomrt.py)
- [impacket/dcerpc/v5/dtypes.py](impacket/dcerpc/v5/dtypes.py)
- [impacket/dcerpc/v5/ndr.py](impacket/dcerpc/v5/ndr.py)
- [impacket/dcerpc/v5/rpcrt.py](impacket/dcerpc/v5/rpcrt.py)
- [impacket/dcerpc/v5/transport.py](impacket/dcerpc/v5/transport.py)

</details>



The DCE/RPC infrastructure provides the core runtime for connection-oriented remote procedure calls in Impacket. The `DCERPC_v5` class in `rpcrt.py` implements the [C706] and [MS-RPCE] specifications, handling packet framing, presentation context negotiation, authentication integration, and request/response processing. This runtime sits between the NDR serialization layer (see section 2.2) and protocol-specific implementations (see section 3.4.1).

## Runtime Architecture

The DCE/RPC runtime is centered around the `DCERPC_v5` class, which manages the lifecycle of RPC connections and coordinates between transport, authentication, and NDR layers.

**DCE/RPC Runtime Components**

```mermaid
graph TB
    subgraph "DCERPC_v5 Runtime"
        CORE["DCERPC_v5<br/>rpcrt.py"]
        BIND["bind()<br/>Establish Contexts"]
        CALL["call()<br/>Execute RPCs"]
        RECV["recv()<br/>Receive Responses"]
        AUTH["Authentication<br/>Integration"]
    end
    
    subgraph "Packet Structures"
        HDR["MSRPCHeader<br/>Common Header"]
        REQ["MSRPCRequestHeader<br/>Request Packets"]
        RESP["MSRPCRespHeader<br/>Response Packets"]
        BINDHDR["MSRPCBind<br/>Context Negotiation"]
        BINDACK["MSRPCBindAck<br/>Bind Responses"]
    end
    
    subgraph "Authentication Providers"
        NTLM_A["NTLM_HTTP<br/>NTLM Auth"]
        KRB5_A["Kerberos<br/>GSS-API"]
        NETLOG["NetLogon<br/>Secure Channel"]
    end
    
    subgraph "Transport Abstraction"
        TRANS["DCERPCTransport<br/>transport.py"]
        SMB["SMBTransport"]
        TCP["TCPTransport"]
        HTTP["HTTPTransport"]
    end
    
    CORE --> BIND
    CORE --> CALL
    CORE --> RECV
    CORE --> AUTH
    
    BIND --> BINDHDR
    CALL --> REQ
    RECV --> RESP
    
    AUTH --> NTLM_A
    AUTH --> KRB5_A
    AUTH --> NETLOG
    
    CORE --> TRANS
    TRANS --> SMB
    TRANS --> TCP
    TRANS --> HTTP
    
    BINDHDR --> HDR
    REQ --> HDR
    RESP --> HDR
    BINDACK --> HDR
```

Sources: [impacket/dcerpc/v5/rpcrt.py:1444-1522](), [impacket/dcerpc/v5/rpcrt.py:1068-1144](), [impacket/dcerpc/v5/rpcrt.py:1826-1890]()

## DCERPC_v5 Class

The `DCERPC_v5` class is the primary interface for RPC communication. It inherits from the base `DCERPC` class and implements protocol version 5 as specified in [C706] and [MS-RPCE].

### Core Methods

| Method | Purpose | Key Operations |
|--------|---------|----------------|
| `connect()` | Establish transport connection | Calls `_transport.connect()` |
| `bind()` | Negotiate presentation context | Sends `MSRPC_BIND`, receives `MSRPC_BINDACK` |
| `call()` | Execute RPC operation | Constructs request, handles fragmentation |
| `request()` | High-level RPC invocation | Calls `call()`, processes response, raises exceptions |
| `alter_ctx()` | Change presentation context | Sends `MSRPC_ALTERCTX` for new interface |
| `recv()` | Receive RPC response | Handles reassembly, authentication verification |

The runtime maintains state including:
- `_ctx`: Current presentation context ID
- `_callid`: Incrementing call identifier
- `_max_user_frag`: Maximum fragment size for requests
- Authentication credentials and session keys

Sources: [impacket/dcerpc/v5/rpcrt.py:1444-1522](), [impacket/dcerpc/v5/rpcrt.py:1826-1890](), [impacket/dcerpc/v5/rpcrt.py:1407-1439]()

## Bind Operations

Binding establishes a presentation context that associates an abstract syntax (interface UUID) with a transfer syntax (NDR format). The runtime supports multiple contexts on a single connection.

**Bind Operation Flow**

```mermaid
sequenceDiagram
    participant Client as "DCERPC_v5"
    participant Packet as "MSRPCBind"
    participant Server as "RPC Server"
    
    Note over Client: bind(iface, uuid)
    Client->>Packet: Create MSRPCBind
    Client->>Packet: Add CtxItem (ctx_id, iface, NDR syntax)
    Client->>Server: Send MSRPC_BIND packet
    Server->>Client: MSRPC_BINDACK
    
    alt Bind Success
        Note over Client: Store ctx_id
        Note over Client: Parse CtxItemResult
        Client->>Client: set_ctx_id(ctx_id)
    else Bind Failure
        Note over Server: Return rejection reason
        Client->>Client: Raise DCERPCException
    end
    
    Note over Client: Connection ready for RPC calls
```

### Context Items

Each `CtxItem` in a bind request contains:

| Field | Type | Description |
|-------|------|-------------|
| `ContextID` | `USHORT` | Unique identifier for this context |
| `TransItems` | `BYTE` | Number of transfer syntaxes (usually 1) |
| `AbstractSyntax` | `20s` | Interface UUID + version |
| `TransferSyntax` | `20s` | NDR syntax UUID (NDR32 or NDR64) |

The server responds with `CtxItemResult` structures indicating acceptance or rejection. The `Result` field contains:
- `0` (MSRPC_CONT_RESULT_ACCEPT): Context accepted
- `1` (MSRPC_CONT_RESULT_USER_REJECT): User rejection
- `2` (MSRPC_CONT_RESULT_PROV_REJECT): Provider rejection with reason code

Sources: [impacket/dcerpc/v5/rpcrt.py:1043-1057](), [impacket/dcerpc/v5/rpcrt.py:1826-1890](), [impacket/dcerpc/v5/rpcrt.py:1151-1188]()

### Alter Context

The `alter_ctx()` method allows changing to a different interface without reconnecting:

```python
def alter_ctx(self, newUID, bogus_binds = 0):
    # Send MSRPC_ALTERCTX with new interface UUID
    # Receive MSRPC_ALTERCTX_R response
    # Update internal context ID
```

This is used when multiple related interfaces need to be accessed sequentially on the same connection.

Sources: [impacket/dcerpc/v5/rpcrt.py:1951-2039]()

## Authentication Integration

The DCE/RPC runtime integrates authentication providers to secure RPC communication. Authentication is negotiated during the bind phase and applied to all subsequent requests.

**Authentication Architecture**

```mermaid
graph TB
    subgraph "Authentication Configuration"
        SETCRED["set_credentials()<br/>Username, Password, Hashes"]
        SETAUTH["set_auth_type()<br/>NTLM, Kerberos, NetLogon"]
        SETLEVEL["set_auth_level()<br/>PKT_INTEGRITY, PKT_PRIVACY"]
    end
    
    subgraph "Authentication Providers"
        NTLM["NTLM_HTTP<br/>RPC_C_AUTHN_WINNT (0x0A)"]
        KRB5["Kerberos<br/>RPC_C_AUTHN_GSS_KERBEROS (0x10)"]
        NEGO["SPNEGO<br/>RPC_C_AUTHN_GSS_NEGOTIATE (0x09)"]
        NETLOG["NetLogon<br/>RPC_C_AUTHN_NETLOGON (0x44)"]
    end
    
    subgraph "Packet Components"
        SECTRL["SEC_TRAILER<br/>auth_type, auth_level, auth_ctx_id"]
        AUTHDATA["auth_data<br/>Authentication Token"]
        SIGN["Signature<br/>Message Integrity"]
        SEAL["Encrypted Payload<br/>Message Privacy"]
    end
    
    SETAUTH --> NTLM
    SETAUTH --> KRB5
    SETAUTH --> NEGO
    SETAUTH --> NETLOG
    
    SETLEVEL --> SIGN
    SETLEVEL --> SEAL
    
    NTLM --> SECTRL
    KRB5 --> SECTRL
    SECTRL --> AUTHDATA
```

### Authentication Levels

| Level | Constant | Value | Protection |
|-------|----------|-------|------------|
| None | `RPC_C_AUTHN_LEVEL_NONE` | 1 | No authentication |
| Connect | `RPC_C_AUTHN_LEVEL_CONNECT` | 2 | Authentication on connect only |
| Call | `RPC_C_AUTHN_LEVEL_CALL` | 3 | Per-call authentication |
| Packet | `RPC_C_AUTHN_LEVEL_PKT` | 4 | Per-packet authentication |
| Packet Integrity | `RPC_C_AUTHN_LEVEL_PKT_INTEGRITY` | 5 | Packet signing (default) |
| Packet Privacy | `RPC_C_AUTHN_LEVEL_PKT_PRIVACY` | 6 | Packet encryption |

### SEC_TRAILER Structure

The `SEC_TRAILER` is appended to RPC packets when authentication is enabled:

| Field | Type | Purpose |
|-------|------|---------|
| `auth_type` | `BYTE` | Authentication provider (NTLM, Kerberos, etc.) |
| `auth_level` | `BYTE` | Authentication level |
| `auth_pad_len` | `BYTE` | Padding for alignment |
| `auth_rsvrd` | `BYTE` | Reserved |
| `auth_ctx_id` | `ULONG` | Authentication context identifier |

The `auth_data` field following the trailer contains provider-specific authentication tokens, signatures, or encrypted data.

Sources: [impacket/dcerpc/v5/rpcrt.py:1059-1066](), [impacket/dcerpc/v5/rpcrt.py:112-119](), [impacket/dcerpc/v5/rpcrt.py:1523-1620]()

### NTLM Authentication

NTLM authentication uses the `ntlm.py` module to handle the three-way handshake:

1. **BIND with auth_type=WINNT**: Client requests NTLM authentication
2. **BINDACK with CHALLENGE**: Server returns NTLM challenge in `auth_data`
3. **AUTH3 with AUTHENTICATE**: Client sends NTLM response

The runtime stores the `__clientSigningKey` and `__serverSigningKey` for packet integrity/privacy operations.

Sources: [impacket/dcerpc/v5/rpcrt.py:1621-1746](), [impacket/dcerpc/v5/rpcrt.py:2118-2210]()

### Kerberos Authentication

Kerberos uses GSS-API wrapping with the `kerberosv5.py` and `gssapi.py` modules:

1. **TGT/TGS Acquisition**: Obtain service ticket for target
2. **AP-REQ Construction**: Build Kerberos AP-REQ token
3. **GSS-API Wrapping**: Wrap token with GSS headers
4. **Session Key Derivation**: Extract session key for signing/sealing

The runtime supports both username/password and ticket-based authentication (pass-the-ticket).

Sources: [impacket/dcerpc/v5/rpcrt.py:1747-1825](), [impacket/dcerpc/v5/rpcrt.py:2211-2300]()

## Presentation Contexts

Presentation contexts map abstract syntaxes (interface UUIDs) to transfer syntaxes (NDR encodings). The runtime maintains a context ID for the currently active interface.

**Context Management**

```mermaid
graph TB
    subgraph "Context Negotiation"
        CTX1["CtxItem<br/>ContextID=0"]
        CTX2["CtxItem<br/>ContextID=1"]
        CTX3["CtxItem<br/>ContextID=2"]
    end
    
    subgraph "Syntax Definitions"
        ABS1["Abstract Syntax<br/>Interface UUID + Version"]
        TRANS1["Transfer Syntax<br/>NDR UUID (8a885d04...)"]
        TRANS2["Transfer Syntax<br/>NDR64 UUID (71710533...)"]
    end
    
    subgraph "Runtime State"
        CURCTX["_ctx<br/>Current Context ID"]
        CALLID["_callid<br/>Call Identifier"]
    end
    
    CTX1 --> ABS1
    CTX1 --> TRANS1
    CTX2 --> ABS1
    CTX2 --> TRANS2
    
    CTX1 --> CURCTX
    CURCTX --> CALLID
```

### Transfer Syntax Negotiation

The runtime supports two transfer syntaxes:

| Syntax | UUID | Description |
|--------|------|-------------|
| NDR | `8A885D04-1CEB-11C9-9FE8-08002B104860` | Standard 32-bit NDR |
| NDR64 | `71710533-BEBA-4937-8319-B5DBEF9CCC36` | 64-bit NDR for large data |

The `transfer_syntax` attribute (defaulting to NDR) determines which encoding is used. The `request()` method automatically applies `changeTransferSyntax()` to request/reponse objects when NDR64 is active.

Sources: [impacket/dcerpc/v5/rpcrt.py:1338-1343](), [impacket/dcerpc/v5/rpcrt.py:1407-1439](), [impacket/dcerpc/v5/ndr.py:80-113]()

## Fragmentation

Large RPC requests and responses are split into fragments to fit within transport limits. The runtime handles both fragmenting outgoing data and reassembling incoming fragments.

**Fragmentation Process**

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Runtime as "DCERPC_v5"
    participant Transport as "DCERPCTransport"
    
    App->>Runtime: call(function, large_data)
    
    Note over Runtime: Check _max_user_frag
    
    alt Data exceeds max_frag
        Runtime->>Runtime: Split into fragments
        loop For each fragment
            Runtime->>Runtime: Set PFC_FIRST_FRAG (first)
            Runtime->>Runtime: Set PFC_LAST_FRAG (last)
            Runtime->>Transport: send(fragment)
        end
    else Data fits in single packet
        Runtime->>Runtime: Set PFC_FIRST_FRAG | PFC_LAST_FRAG
        Runtime->>Transport: send(packet)
    end
    
    Transport->>Runtime: Response fragments
    Runtime->>Runtime: Reassemble fragments
    Runtime->>App: Complete response
```

### Fragment Flags

The `flags` field in `MSRPCHeader` indicates fragment position:

| Flag | Value | Meaning |
|------|-------|---------|
| `PFC_FIRST_FRAG` | 0x01 | First fragment of multi-fragment message |
| `PFC_LAST_FRAG` | 0x02 | Last fragment of multi-fragment message |
| Both set | 0x03 | Single unfragmented packet |

### Fragment Size Control

```python
# Set maximum fragment size
dce.set_max_fragment_size(1024)  # Fragments limited to 1024 bytes

# Default behavior
dce.set_max_fragment_size(-1)    # Use default (no fragmentation)
dce.set_max_fragment_size(0)     # No fragmentation
```

The `_max_user_frag` attribute controls the maximum size for request fragments. Response fragments are reassembled automatically regardless of size.

Sources: [impacket/dcerpc/v5/rpcrt.py:1364-1376](), [impacket/dcerpc/v5/rpcrt.py:85-101](), [impacket/dcerpc/v5/rpcrt.py:2040-2117]()

## Key Classes and Data Flow

### Primary Classes

| Class | Purpose | Key Methods |
|-------|---------|-------------|
| `DCERPC_v5` | Main RPC runtime | `connect()`, `bind()`, `call()` |
| `NDR` | Base NDR type | `getData()`, `fromString()` |
| `DCERPCTransport` | Transport abstraction | `send()`, `recv()`, `connect()` |
| `DCERPCStringBinding` | Binding parser | `get_protocol_sequence()`, `get_endpoint()` |

### Error Handling

All protocols implement custom exception classes derived from `DCERPCException`:

- `DCERPCSessionError`: Protocol-specific errors with Windows error code mapping.
- Status code dictionaries map numeric codes to descriptive messages.
- Helper functions automatically raise appropriate exceptions.

Sources: [impacket/dcerpc/v5/rpcrt.py:549-587](), [impacket/dcerpc/v5/dcomrt.py:102-112](), [impacket/dcerpc/v5/rpcrt.py:149-547]()

## RPC Protocol Services

Specific Windows services (e.g., SAMR, LSAD, SCMR) are implemented as subclasses of the core infrastructure. For details on these implementations, their UUIDs, and operations, see [RPC Protocol Services](#3.4.1).

---

# Page: RPC Protocol Services

# RPC Protocol Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ChangeLog.md](ChangeLog.md)
- [examples/badsuccessor.py](examples/badsuccessor.py)
- [examples/describeTicket.py](examples/describeTicket.py)
- [examples/reg.py](examples/reg.py)
- [impacket/crypto.py](impacket/crypto.py)
- [impacket/dcerpc/v5/atsvc.py](impacket/dcerpc/v5/atsvc.py)
- [impacket/dcerpc/v5/dhcpm.py](impacket/dcerpc/v5/dhcpm.py)
- [impacket/dcerpc/v5/drsuapi.py](impacket/dcerpc/v5/drsuapi.py)
- [impacket/dcerpc/v5/epm.py](impacket/dcerpc/v5/epm.py)
- [impacket/dcerpc/v5/lsad.py](impacket/dcerpc/v5/lsad.py)
- [impacket/dcerpc/v5/lsat.py](impacket/dcerpc/v5/lsat.py)
- [impacket/dcerpc/v5/nrpc.py](impacket/dcerpc/v5/nrpc.py)
- [impacket/dcerpc/v5/par.py](impacket/dcerpc/v5/par.py)
- [impacket/dcerpc/v5/rprn.py](impacket/dcerpc/v5/rprn.py)
- [impacket/dcerpc/v5/rrp.py](impacket/dcerpc/v5/rrp.py)
- [impacket/dcerpc/v5/samr.py](impacket/dcerpc/v5/samr.py)
- [impacket/dcerpc/v5/sasec.py](impacket/dcerpc/v5/sasec.py)
- [impacket/dcerpc/v5/scmr.py](impacket/dcerpc/v5/scmr.py)
- [impacket/dcerpc/v5/srvs.py](impacket/dcerpc/v5/srvs.py)
- [impacket/dcerpc/v5/tsch.py](impacket/dcerpc/v5/tsch.py)
- [impacket/dcerpc/v5/wkst.py](impacket/dcerpc/v5/wkst.py)
- [impacket/krb5/__init__.py](impacket/krb5/__init__.py)
- [impacket/krb5/asn1.py](impacket/krb5/asn1.py)
- [impacket/krb5/constants.py](impacket/krb5/constants.py)
- [impacket/krb5/crypto.py](impacket/krb5/crypto.py)
- [impacket/krb5/types.py](impacket/krb5/types.py)

</details>



## Purpose and Scope

This page documents the specific Windows RPC protocol implementations in Impacket that operate over the DCE/RPC infrastructure. Each protocol service provides remote access to a specific Windows subsystem through defined interfaces with unique UUIDs, data structures, and operations.

For information about the underlying DCE/RPC runtime infrastructure (transport, authentication, binding), see [DCE/RPC Infrastructure](#3.4). For protocol-specific uses in attack tools, see [NTLM Relay Framework](#4.1), [Secret Extraction Tools](#4.2), and [Remote Execution Tools](#5.2).

## Protocol Service Overview

Impacket implements a wide range of Windows RPC protocol services, each providing remote access to different Windows subsystems:

```mermaid
graph TB
    subgraph "DCE/RPC Foundation"
        DCERPC["DCERPC_v5<br/>rpcrt.py"]
        NDR["NDR Serialization<br/>ndr.py, dtypes.py"]
    end
    
    subgraph "Account and Security Protocols"
        SAMR["SAMR<br/>samr.py<br/>Account Management"]
        LSAD["LSAD<br/>lsad.py<br/>Domain Policy"]
        LSAT["LSAT<br/>lsat.py<br/>Name/SID Translation"]
        NRPC["NRPC<br/>nrpc.py<br/>Netlogon/Secure Channel"]
        DRSUAPI["DRSUAPI<br/>drsuapi.py<br/>Directory Replication"]
        GKDI["GKDI<br/>gkdi.py<br/>Group Key Distribution"]
    end
    
    subgraph "System Management Protocols"
        SCMR["SCMR<br/>scmr.py<br/>Service Control"]
        SRVS["SRVS<br/>srvs.py<br/>Share Management"]
        WKST["WKST<br/>wkst.py<br/>Workstation Info"]
        RRP["RRP<br/>rrp.py<br/>Remote Registry"]
        TSCH["TSCH<br/>tsch.py<br/>Task Scheduler"]
    end
    
    subgraph "Infrastructure and Peripheral"
        EPM["EPM<br/>epm.py<br/>Endpoint Mapper"]
        RPRN["RPRN<br/>rprn.py<br/>Print System"]
        DHCPM["DHCPM<br/>dhcpm.py<br/>DHCP Management"]
        EVEN["EVEN/EVEN6<br/>even.py/even6.py<br/>Event Logging"]
    end
    
    SAMR --> DCERPC
    LSAD --> DCERPC
    NRPC --> DCERPC
    SCMR --> DCERPC
    SRVS --> DCERPC
    DRSUAPI --> DCERPC
    RRP --> DCERPC
    EPM --> DCERPC
    
    DCERPC --> NDR
```

**Sources:** [impacket/dcerpc/v5/samr.py:1-45](), [impacket/dcerpc/v5/scmr.py:1-34](), [impacket/dcerpc/v5/nrpc.py:1-49](), [impacket/dcerpc/v5/epm.py:1-40](), [impacket/dcerpc/v5/srvs.py:1-36](), [impacket/dcerpc/v5/lsad.py:1-38](), [impacket/dcerpc/v5/rrp.py:1-37](), [impacket/dcerpc/v5/drsuapi.py:1-54]()

## Common Architecture Patterns

All protocol services follow a consistent implementation pattern:

| Component | Description | Example |
|-----------|-------------|---------|
| **Interface UUID** | Unique identifier registered with endpoint mapper | `MSRPC_UUID_SAMR`, `MSRPC_UUID_SCMR` |
| **Handle Type** | Context handle for server-side resources | `SAMPR_HANDLE`, `SC_RPC_HANDLE`, `RPC_HKEY` |
| **Constants** | Access masks, flags, enumeration values | `USER_ALL_ACCESS`, `SERVICE_ALL_ACCESS` |
| **Structures** | NDR-encoded data structures | `NDRSTRUCT` subclasses with `structure` tuple |
| **Operations** | RPC calls with request/response pairs | `NDRCALL` subclasses with `opnum` |
| **Error Handling** | Protocol-specific exception wrapper | `DCERPCSessionError` subclass |

### NDR Structure Definition Pattern

Each protocol defines structures using NDR base classes from `ndr.py` and data types from `dtypes.py`:

```mermaid
graph LR
    subgraph "Code Entity Space"
        NDRSTRUCT["NDRSTRUCT<br/>(ndr.py)"]
        NDRCALL["NDRCALL<br/>(ndr.py)"]
        RPC_UNICODE_STRING["RPC_UNICODE_STRING<br/>(dtypes.py)"]
    end

    subgraph "Natural Language Space"
        Structure["Data Structure"]
        Operation["RPC Function Call"]
        String["Unicode String"]
    end

    Structure --- NDRSTRUCT
    Operation --- NDRCALL
    String --- RPC_UNICODE_STRING
```

**Sources:** [impacket/dcerpc/v5/ndr.py:29-36](), [impacket/dcerpc/v5/dtypes.py:30-34](), [impacket/dcerpc/v5/samr.py:30-33]()

## Protocol Service Details

### SAMR - Security Account Manager Remote
**Interface UUID:** `12345778-1234-ABCD-EF00-0123456789AC` version 1.0 [impacket/dcerpc/v5/samr.py:45]()

**Purpose:** Provides remote access to the Security Account Manager (SAM) database for managing user accounts, groups, and domain objects.

*   **Key Operations:** `SamrConnect5` (opnum 64), `SamrOpenDomain` (opnum 7), `SamrEnumerateUsersInDomain` (opnum 13). [impacket/dcerpc/v5/samr.py:2210-2225]()
*   **Helper Functions:** Prefixed with `h`, e.g., `hSamrConnect5`, `hSamrOpenDomain`. [impacket/dcerpc/v5/samr.py:2400-2450]()

### SCMR - Service Control Manager Remote
**Interface UUID:** `367ABB81-9844-35F1-AD32-98F038001003` version 2.0 [impacket/dcerpc/v5/scmr.py:34]()

**Purpose:** Manages system services (Start, Stop, Create, Query).

*   **Key Operations:** `ROpenSCManagerW` (opnum 15), `RCreateServiceW` (opnum 12), `RStartServiceW` (opnum 19). [impacket/dcerpc/v5/scmr.py:748-780]()
*   **Constants:** `SERVICE_START` (0x10), `SERVICE_STOP` (0x20), `SERVICE_RUNNING` (0x04). [impacket/dcerpc/v5/scmr.py:54-120]()

### NRPC - Netlogon Remote Protocol
**Interface UUID:** `12345678-1234-ABCD-EF00-01234567CFFB` version 1.0 [impacket/dcerpc/v5/nrpc.py:49]()

**Purpose:** Secure channel maintenance and user authentication.

*   **Key Structures:** `NETLOGON_AUTHENTICATOR` (credential + timestamp). [impacket/dcerpc/v5/nrpc.py:185-190]()
*   **Operations:** `NetrServerReqChallenge` (opnum 4), `NetrServerAuthenticate3` (opnum 26). [impacket/dcerpc/v5/nrpc.py:2200-2250]()

### RRP - Remote Registry Protocol
**Interface UUID:** `338CD001-2244-31F1-AAAA-900038001003` version 1.0 [impacket/dcerpc/v5/rrp.py:37]()

**Purpose:** Remote registry manipulation.

*   **Handle Type:** `RPC_HKEY` [impacket/dcerpc/v5/rrp.py:108-112]()
*   **Key Operations:** `OpenLocalMachine` (opnum 2), `BaseRegOpenKey` (opnum 15), `BaseRegQueryValue` (opnum 17). [impacket/dcerpc/v5/rrp.py:193-250]()

### DRSUAPI - Directory Replication Service
**Interface UUID:** `E3514235-4B06-11D1-AB04-00C04FC2DCD2` version 4.0 [impacket/dcerpc/v5/drsuapi.py:54]()

**Purpose:** Active Directory replication. Used in "DCSync" attacks.

*   **Key Operations:** `DRSBind` (opnum 0), `DRSGetNCChanges` (opnum 3). [impacket/dcerpc/v5/drsuapi.py:1800-1900]()
*   **Constants:** `EXOP_REPL_SECRETS` (0x07) for secret replication. [impacket/dcerpc/v5/drsuapi.py:119]()

## Protocol Interaction Diagram

The following diagram illustrates how Impacket's `RemoteOperations` class (found in tools like `reg.py`) orchestrates multiple RPC services to enable the Remote Registry service if it is disabled.

```mermaid
sequenceDiagram
    participant App as "reg.py / RemoteOperations"
    participant SCMR as "SCMR (svcctl)"
    participant RRP as "RRP (winreg)"
    
    Note over App,SCMR: 1. Ensure RemoteRegistry is running
    App->>SCMR: hROpenSCManagerW()
    SCMR-->>App: lpScHandle
    App->>SCMR: hROpenServiceW("RemoteRegistry")
    SCMR-->>App: lpServiceHandle
    
    alt Service is Disabled
        App->>SCMR: hRChangeServiceConfigW(dwStartType=0x3)
    end
    
    App->>SCMR: hRStartServiceW()
    
    Note over App,RRP: 2. Perform Registry Operations
    App->>RRP: OpenLocalMachine()
    RRP-->>App: phKey
    App->>RRP: BaseRegOpenKey(phKey, "SYSTEM\...")
```

**Sources:** [examples/reg.py:51-138](), [impacket/dcerpc/v5/scmr.py:89-115](), [impacket/dcerpc/v5/rrp.py:193-200]()

## Protocol Summary Table

| Service | Protocol Sequence | Pipe Name | Implementation File |
| :--- | :--- | :--- | :--- |
| **SAMR** | `ncacn_np` | `\pipe\samr` | `samr.py` |
| **SCMR** | `ncacn_np` | `\pipe\svcctl` | `scmr.py` |
| **NRPC** | `ncacn_np` | `\pipe\netlogon` | `nrpc.py` |
| **SRVS** | `ncacn_np` | `\pipe\srvsvc` | `srvs.py` |
| **LSAD** | `ncacn_np` | `\pipe\lsarpc` | `lsad.py` |
| **RRP** | `ncacn_np` | `\pipe\winreg` | `rrp.py` |
| **EPM** | `ncacn_ip_tcp` | Port 135 | `epm.py` |
| **WKST** | `ncacn_np` | `\pipe\wkssvc` | `wkst.py` |

**Sources:** [impacket/dcerpc/v5/samr.py:45](), [impacket/dcerpc/v5/scmr.py:34](), [impacket/dcerpc/v5/nrpc.py:49](), [impacket/dcerpc/v5/srvs.py:36](), [impacket/dcerpc/v5/lsad.py:38](), [impacket/dcerpc/v5/rrp.py:37](), [examples/reg.py:56-67]()

## Error Handling

Each protocol implements a `DCERPCSessionError` that maps protocol-specific return codes to descriptive strings using `nt_errors.py`, `system_errors.py`, or `hresult_errors.py`.

*   **SAMR:** Uses `nt_errors`. [impacket/dcerpc/v5/samr.py:51-58]()
*   **SCMR:** Uses `system_errors`. [impacket/dcerpc/v5/scmr.py:40-47]()
*   **DRSUAPI:** Uses `hresult_errors` and `system_errors`. [impacket/dcerpc/v5/drsuapi.py:60-71]()

**Sources:** [impacket/dcerpc/v5/samr.py:47-59](), [impacket/dcerpc/v5/scmr.py:36-48](), [impacket/dcerpc/v5/drsuapi.py:56-72]()

---

# Page: DCOM and WMI

# DCOM and WMI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/wmiquery.py](examples/wmiquery.py)
- [impacket/dcerpc/v5/dcom/comev.py](impacket/dcerpc/v5/dcom/comev.py)
- [impacket/dcerpc/v5/dcom/oaut.py](impacket/dcerpc/v5/dcom/oaut.py)
- [impacket/dcerpc/v5/dcom/scmp.py](impacket/dcerpc/v5/dcom/scmp.py)
- [impacket/dcerpc/v5/dcom/vds.py](impacket/dcerpc/v5/dcom/vds.py)
- [impacket/dcerpc/v5/dcom/wmi.py](impacket/dcerpc/v5/dcom/wmi.py)
- [impacket/dcerpc/v5/dcomrt.py](impacket/dcerpc/v5/dcomrt.py)
- [impacket/dcerpc/v5/rpcrt.py](impacket/dcerpc/v5/rpcrt.py)
- [impacket/dcerpc/v5/transport.py](impacket/dcerpc/v5/transport.py)

</details>



This document covers Impacket's implementation of the Distributed Component Object Model (DCOM) protocol and Windows Management Instrumentation (WMI) remote protocol. These implementations provide object-oriented remote procedure call capabilities and comprehensive Windows system management functionality over the network.

For DCE/RPC transport mechanisms that underpin DCOM, see [DCE/RPC Infrastructure](#3.4). For remote execution tools that utilize WMI, see [Remote Execution Tools](#5.2).

## Architecture Overview

DCOM and WMI form a layered architecture where WMI operates as a specialized DCOM application protocol. The implementation builds upon the DCE/RPC foundation to provide object-oriented remote access to Windows management interfaces.

### Code-to-System Mapping: DCOM and WMI Layers

```mermaid
graph TB
    subgraph "WMI Client Applications"
        A1["wmiquery.py (WQL Query Tool)"]
        A2["wmipersist.py (WMI Persistence)"]
        A3["wmiexec.py (Remote Execution)"]
    end
    
    subgraph "WMI Protocol Layer [wmi.py]"
        B1["IWbemServices (WMI Service Interface)"]
        B2["IWbemLevel1Login (WMI Authentication)"]
        B3["IEnumWbemClassObject (Result Enumeration)"]
    end
    
    subgraph "DCOM Runtime Layer [dcomrt.py]"
        C1["DCOMConnection (Session Manager)"]
        C2["INTERFACE (Object Reference)"]
        C3["IRemUnknown (Object Lifecycle)"]
    end
    
    subgraph "WMI Object Model [wmi.py]"
        D1["OBJECT_BLOCK (WMI Object Parser)"]
        D2["CLASS_TYPE (Class Definitions)"]
        D3["INSTANCE_TYPE (Object Instances)"]
    end
    
    subgraph "DCOM Data Types [oaut.py]"
        E1["VARIANT (OLE Automation Data)"]
        E2["BSTR (String Handling)"]
        E3["PMInterfacePointer (Interface Marshaling)"]
    end
    
    A1 --> B1
    A2 --> B1
    A3 --> B1
    B1 --> C1
    B2 --> C1
    B3 --> C1
    C1 --> C3
    C2 --> C3
    B1 --> D1
    D1 --> D2
    D1 --> D3
    C1 --> E1
    C2 --> E3
    E1 --> E2
```

Sources: [impacket/dcerpc/v5/dcom/wmi.py:12-20](), [examples/wmiquery.py:36-40](), [impacket/dcerpc/v5/dcom/oaut.py:12-25]()

## DCOM Protocol Implementation

The DCOM implementation in `dcomrt.py` provides the foundational object-oriented RPC infrastructure. It handles object instantiation via the Remote Service Control Manager (SCM), interface marshaling, and reference counting.

### Core DCOM Components

The `DCOMConnection` class [impacket/dcerpc/v5/dcomrt.py:1145-1158]() serves as the primary manager for DCOM sessions. It handles the initial DCE/RPC bind to the `IRemoteSCMActivator` interface [impacket/dcerpc/v5/dcomrt.py:68]() (IID `000001A0-0000-0000-C000-000000000046`) to activate remote objects.

```mermaid
graph LR
    subgraph "DCOM Connection Management"
        A1["DCOMConnection (Primary Session)"]
        A2["COMVERSION (Protocol Version)"]
        A3["CoCreateInstanceEx (Object Factory)"]
    end
    
    subgraph "Interface Management"
        B1["INTERFACE (Object Wrapper)"]
        B2["IRemUnknown (Base Interface)"]
        B3["PMInterfacePointer (Interface Marshal)"]
    end
    
    subgraph "OLE Automation [oaut.py]"
        C1["IDispatch (Dynamic Invocation)"]
        C2["VARIANT (Universal Data Type)"]
        C3["BSTR (String Type)"]
    end
    
    A1 --> A3
    A3 --> B1
    B1 --> B2
    B2 --> B3
    C1 --> C2
    C2 --> C3
    B1 --> C1
```

### Object Activation and Lifecycle
1.  **Activation**: `CoCreateInstanceEx` [impacket/dcerpc/v5/dcomrt.py:1222-1240]() triggers a `RemoteCreateInstance` call to the SCM.
2.  **Reference Counting**: The `IRemUnknown` interface [impacket/dcerpc/v5/dcomrt.py:69]() (IID `00000131-0000-0000-C000-000000000046`) manages object lifetimes via `RemAddRef` and `RemRelease` [impacket/dcerpc/v5/dcomrt.py:910-940]().
3.  **Ping Mechanism**: Impacket implements a background ping mechanism [impacket/dcerpc/v5/dcomrt.py:29-31]() to prevent the server-side garbage collector from shutting down inactive objects, which would otherwise result in `RPC_E_DISCONNECTED`.

Sources: [impacket/dcerpc/v5/dcomrt.py:48-72](), [impacket/dcerpc/v5/dcomrt.py:1145-1250](), [impacket/dcerpc/v5/dcom/oaut.py:34-44]()

### OLE Automation Data Types
The `oaut.py` file implements [MS-OAUT], providing type-safe data marshaling through the `VARIANT` system.

| Type | DCOM Class | Purpose |
|------|------------|---------|
| `VARIANT` | `VARIANT` [impacket/dcerpc/v5/dcom/oaut.py:586]() | Universal container for automation-compatible data |
| `BSTR` | `BSTR` [impacket/dcerpc/v5/dcom/oaut.py:300]() | Unicode string with length prefix |
| `SAFEARRAY` | `SAFEARRAY` [impacket/dcerpc/v5/dcom/oaut.py:390]() | Type-safe arrays with bounds checking |
| `IDispatch` | `IDispatch` [impacket/dcerpc/v5/dcom/oaut.py:950]() | Late-bound method invocation (Opnum 3-6) |

Sources: [impacket/dcerpc/v5/dcom/oaut.py:124-186](), [impacket/dcerpc/v5/dcom/oaut.py:586-610]()

## WMI Protocol Implementation

The WMI implementation in `wmi.py` implements [MS-WMI] and [MS-WMIO], supporting WQL query execution and result enumeration.

### WMI Object Model [MS-WMIO]

WMI objects are serialized into complex binary structures. The `OBJECT_BLOCK` [impacket/dcerpc/v5/dcom/wmi.py:865]() is the top-level parser that uses `ObjectFlags` [impacket/dcerpc/v5/dcom/wmi.py:89-93]() to determine if the data represents a class or an instance.

```mermaid
graph TB
    subgraph "WMI Object Hierarchy"
        A1["OBJECT_BLOCK (Root Object Parser)"]
        A2["ObjectFlags (Type Discriminator)"]
    end
    
    subgraph "Class Objects"
        B1["CLASS_TYPE (Class Container)"]
        B2["CURRENT_CLASS (Class Definition)"]
        B3["PARENT_CLASS (Inheritance Chain)"]
    end
    
    subgraph "Instance Objects"  
        C1["INSTANCE_TYPE (Instance Container)"]
        C2["INSTANCE_HEAP (Property Storage)"]
        C3["NdTable_ValueTable (Property Values)"]
    end
    
    subgraph "Property System"
        D1["PROPERTY_LOOKUP_TABLE (Property Index)"]
        D2["PROPERTY_INFO (Type Information)"]
        D3["ENCODED_VALUE (Value Parser)"]
    end
    
    A1 --> A2
    A2 --> B1
    A2 --> C1
    B1 --> B2
    B1 --> B3
    C1 --> C2
    C1 --> C3
    B2 --> D1
    C1 --> D1
    D1 --> D2
    D2 --> D3
```

Sources: [impacket/dcerpc/v5/dcom/wmi.py:865-1000](), [impacket/dcerpc/v5/dcom/wmi.py:784-851]()

### WMI Service Interfaces
WMI interaction is handled through specific DCOM interfaces:

| Interface | Impacket Class | Role |
|-----------|----------------|------|
| `IWbemLevel1Login` | `IWbemLevel1Login` [impacket/dcerpc/v5/dcom/wmi.py:1366]() | Handles authentication via `NTLMLogin` [impacket/dcerpc/v5/dcom/wmi.py:1385]() |
| `IWbemServices` | `IWbemServices` [impacket/dcerpc/v5/dcom/wmi.py:1403]() | Core interface for `ExecQuery`, `GetObject`, `ExecMethod` |
| `IEnumWbemClassObject`| `IEnumWbemClassObject` [impacket/dcerpc/v5/dcom/wmi.py:1303]() | Enumerates query results via `Next` [impacket/dcerpc/v5/dcom/wmi.py:1316]() |

Sources: [impacket/dcerpc/v5/dcom/wmi.py:1300-1500]()

## Binary Data Parsing

### Instance Data Decoding
The `INSTANCE_TYPE` class [impacket/dcerpc/v5/dcom/wmi.py:784]() parses instance property values. It processes the `ValueTable` [impacket/dcerpc/v5/dcom/wmi.py:825]() by looking up property metadata in the `PROPERTY_LOOKUP_TABLE`.

1.  **Null Check**: The `NdTable` [impacket/dcerpc/v5/dcom/wmi.py:814]() determines if a property is NULL or uses a default value.
2.  **Value Decoding**: `ENCODED_VALUE.getValue()` [impacket/dcerpc/v5/dcom/wmi.py:335]() decodes the raw bytes based on the `CIM_TYPE` [impacket/dcerpc/v5/dcom/wmi.py:223]().
3.  **Heap Access**: Variable-length data like strings are stored in the `INSTANCE_HEAP` [impacket/dcerpc/v5/dcom/wmi.py:819]() and accessed via `HeapRef` offsets.

Sources: [impacket/dcerpc/v5/dcom/wmi.py:310-350](), [impacket/dcerpc/v5/dcom/wmi.py:825-851]()

## Client Usage Patterns

### WQL Query Workflow
Tools like `wmiquery.py` follow a standard sequence to retrieve system information:

```mermaid
sequenceDiagram
    participant "Client (wmiquery.py)" as C
    participant "DCOMConnection" as D
    participant "IWbemLevel1Login" as L
    participant "IWbemServices" as S
    participant "IEnumWbemClassObject" as E
    
    C->>D: DCOMConnection(target, auth)
    C->>D: CoCreateInstanceEx(CLSID_WbemLevel1Login)
    D->>L: Connect to Interface
    C->>L: NTLMLogin("//./root/cimv2")
    L->>S: Return IWbemServices
    C->>S: ExecQuery("SELECT * FROM Win32_Process")
    S->>E: Return Enumerator
    loop Every Record
        C->>E: Next()
        E->>C: Return OBJECT_BLOCK
    end
```

Sources: [examples/wmiquery.py:45-120](), [examples/wmiquery.py:192-215]()

## Specialized DCOM Interfaces

Impacket includes partial implementations of other DCOM-based protocols used for testing the runtime:

*   **COMEV**: Component Object Model Plus (COM+) Event System [impacket/dcerpc/v5/dcom/comev.py:12-14]().
*   **SCMP**: Shadow Copy Management Protocol [impacket/dcerpc/v5/dcom/scmp.py:12-14]().
*   **VDS**: Virtual Disk Service Protocol [impacket/dcerpc/v5/dcom/vds.py:12-14]().

## Error Handling

DCOM and WMI errors are encapsulated in `DCERPCSessionError` [impacket/dcerpc/v5/dcomrt.py:102](). WMI-specific errors are further resolved using `WBEMSTATUS` enumerations [impacket/dcerpc/v5/dcom/wmi.py:74]() and standard `hresult_errors`.

Sources: [impacket/dcerpc/v5/dcomrt.py:102-112](), [impacket/dcerpc/v5/dcom/wmi.py:62-77]()

---

# Page: LDAP Protocol

# LDAP Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/CheckLDAPStatus.py](examples/CheckLDAPStatus.py)
- [impacket/examples/ldap_shell.py](impacket/examples/ldap_shell.py)
- [impacket/examples/ntlmrelayx/attacks/ldapattack.py](impacket/examples/ntlmrelayx/attacks/ldapattack.py)
- [impacket/examples/ntlmrelayx/utils/shadow_credentials.py](impacket/examples/ntlmrelayx/utils/shadow_credentials.py)
- [impacket/examples/smbclient.py](impacket/examples/smbclient.py)
- [impacket/ldap/ldap.py](impacket/ldap/ldap.py)
- [impacket/ldap/ldapasn1.py](impacket/ldap/ldapasn1.py)
- [impacket/ldap/ldaptypes.py](impacket/ldap/ldaptypes.py)
- [requirements.txt](requirements.txt)

</details>



The LDAP (Lightweight Directory Access Protocol) implementation in Impacket provides client-side directory service access with support for multiple authentication methods, search operations, and secure communication. The implementation is built on RFC 4511 and includes Microsoft Active Directory-specific extensions as documented in [MS-ADTS].

## LDAP Implementation Architecture

```mermaid
graph TD
    subgraph "LDAP Client Layer"
        LDAPConnection["LDAPConnection
        Main client class
        ldap.py:77"]
        ConnectionMgmt["Connection Management
        TCP/TLS sockets
        ldap.py:128-151"]
        ChannelBinding["Channel Binding
        TLS certificate digest
        ldap.py:152-170"]
    end
    
    subgraph "Protocol Operations"
        SearchOps["search()
        LDAP search requests
        ldap.py:479-527"]
        SendReceive["sendReceive()
        Request/response handling
        ldap.py:619-621"]
        FilterParsing["_parseFilter()
        Filter string parsing
        ldap.py:623-694"]
    end
    
    subgraph "Authentication Methods"
        SimpleAuth["login() - simple
        Username/password
        ldap.py:333-341"]
        SASLAuth["login() - sasl
        NTLM via SPNEGO
        ldap.py:384-440"]
        KerberosAuth["kerberosLogin()
        Kerberos tickets
        ldap.py:172-315"]
    end
    
    subgraph "ASN.1 Protocol Layer"
        LDAPMessage["LDAPMessage
        Base message structure
        ldapasn1.py:667"]
        SearchRequest["SearchRequest
        Search operation
        ldapasn1.py:385"]
        BindRequest["BindRequest
        Authentication request
        ldapasn1.py:262"]
    end
    
    LDAPConnection --> ConnectionMgmt
    LDAPConnection --> ChannelBinding
    LDAPConnection --> SearchOps
    LDAPConnection --> SendReceive
    
    SearchOps --> FilterParsing
    SendReceive --> LDAPMessage
    
    LDAPConnection --> SimpleAuth
    LDAPConnection --> SASLAuth
    LDAPConnection --> KerberosAuth
    
    SimpleAuth --> BindRequest
    SASLAuth --> BindRequest
    KerberosAuth --> BindRequest
    
    SearchRequest --> LDAPMessage
    BindRequest --> LDAPMessage
```

Sources: [impacket/ldap/ldap.py:77-170](), [impacket/ldap/ldapasn1.py:262-707]()

## LDAPConnection Class

The `LDAPConnection` class is the primary interface for LDAP operations. It manages the underlying socket connection, handles TLS handshakes, and maintains session state for signed/sealed communication.

### Connection Establishment

```mermaid
graph LR
    URLParsing["URL Parsing
    ldap://, ldaps://, gc://
    ldap.py:96-111"]
    SocketConnect["Socket Connection
    TCP or TLS
    ldap.py:134-151"]
    TLSHandshake["TLS Handshake
    Certificate retrieval
    ldap.py:144-150"]
    ChannelBindCalc["Channel Binding
    SHA256 cert digest
    ldap.py:152-170"]
    
    URLParsing --> SocketConnect
    SocketConnect --> TLSHandshake
    TLSHandshake --> ChannelBindCalc
```

Sources: [impacket/ldap/ldap.py:77-170]()

The connection supports three URL schemes:
- `ldap://`: Standard LDAP over TCP (port 389) [impacket/ldap/ldap.py:96-99]()
- `ldaps://`: LDAP over TLS (port 636) [impacket/ldap/ldap.py:100-104]()
- `gc://`: Microsoft Global Catalog (port 3268) [impacket/ldap/ldap.py:105-109]()

### Channel Binding (CBT)

For `ldaps://` connections, Impacket computes the `tls-server-end-point` channel binding value. This is required by modern Active Directory environments to prevent NTLM relay attacks over TLS.

| Component | Implementation Detail |
|-----------|-----------------------|
| Digest Algorithm | SHA256 of the peer certificate [impacket/ldap/ldap.py:155]() |
| Struct Format | Initiator/Acceptor addresses + application data [impacket/ldap/ldap.py:158-169]() |
| Final Value | MD5 hash of the constructed struct [impacket/ldap/ldap.py:170]() |

Sources: [impacket/ldap/ldap.py:152-170]()

## Authentication Methods

### Simple Authentication
The `login()` method supports simple authentication by passing a username and password directly in the `BindRequest`. This is typically used over TLS.
Sources: [impacket/ldap/ldap.py:333-341]()

### SASL/NTLM Authentication
When using NTLM, `LDAPConnection` performs a SASL bind using the `GSS-SPNEGO` mechanism.
1. **Type 1**: Generates `NTLMSSP_NEGOTIATE` and wraps it in a `SPNEGO_NegTokenInit` [impacket/ldap/ldap.py:388-392]().
2. **Type 3**: Processes the server's Type 2 challenge, incorporates `channel_binding_value` [impacket/ldap/ldap.py:421](), and generates the `AUTHENTICATE` message.
3. **Integrity**: Calculates the `mechListMIC` to ensure the negotiation was not tampered with [impacket/ldap/ldap.py:429-431]().

Sources: [impacket/ldap/ldap.py:384-440]()

### Kerberos Authentication
The `kerberosLogin()` method enables authentication using Kerberos tickets (TGT/TGS) or passwords/hashes.
- **Credential Support**: Supports passwords, LM/NT hashes, AES keys, or existing TGT/TGS tickets [impacket/ldap/ldap.py:172-181]().
- **GSS-API**: Wraps the Kerberos `AP-REQ` in a GSS-API structure within the SASL bind [impacket/ldap/ldap.py:235-291]().
- **CBT**: Includes channel binding information in the Kerberos Authenticator checksum [impacket/ldap/ldap.py:273-278]().

Sources: [impacket/ldap/ldap.py:172-315]()

## Search Operations and Filter Parsing

### LDAP Search
The `search()` method handles the construction of `SearchRequest` objects. It supports:
- **Scope**: `baseObject`, `singleLevel`, or `wholeSubtree` [impacket/ldap/ldapasn1.py:110-116]().
- **Attributes**: Filtering specific attributes or returning all [impacket/ldap/ldap.py:489]().
- **Paging**: Automatic handling of large result sets using `SimplePagedResultsControl` [impacket/ldap/ldap.py:504-527]().

Sources: [impacket/ldap/ldap.py:479-527]()

### Filter Parsing Logic
Impacket includes a regex-based parser to convert natural language LDAP filters (e.g., `(sAMAccountName=admin)`) into ASN.1 structures.

```mermaid
graph TD
    Input["Filter String"]
    Parse["_parseFilter()
    ldap.py:623"]
    Comp["_consumeCompositeFilter()
    ldap.py:630"]
    Simple["_consumeSimpleFilter()
    ldap.py:664"]
    ASN1["Filter ASN.1 Object
    ldapasn1.py:336"]

    Input --> Parse
    Parse --> Comp
    Comp --> Simple
    Simple --> ASN1
    Comp --> Comp
```

Sources: [impacket/ldap/ldap.py:623-764](), [impacket/ldap/ldapasn1.py:336-382]()

## Signed and Sealed Communication

If integrity (signing) or confidentiality (sealing) is negotiated during SASL bind, `LDAPConnection` wraps all subsequent messages.

- **Encryption**: Uses `self.__gss.wrap()` or `self.__spnego_cipher.encrypt()` depending on the auth type [impacket/ldap/ldap.py:454-465]().
- **Decryption**: Messages are prefixed with a 4-byte length header when encrypted [impacket/ldap/ldap.py:578-581](). The `decrypt()` method unwraps the payload [impacket/ldap/ldap.py:467-476]().

Sources: [impacket/ldap/ldap.py:454-476](), [impacket/ldap/ldap.py:578-581]()

## LDAP Type Structures (ldaptypes.py)

The `ldaptypes.py` file defines complex structures used primarily in Active Directory LDAP attributes, such as security descriptors.

| Class | Purpose | Source |
|-------|---------|--------|
| `LDAP_SID` | Binary representation of a Windows SID | [impacket/ldap/ldaptypes.py:36]() |
| `SR_SECURITY_DESCRIPTOR` | Self-relative security descriptor | [impacket/ldap/ldaptypes.py:65]() |
| `ACL` | Access Control List (DACL/SACL) | [impacket/ldap/ldaptypes.py:214]() |
| `ACE` | Access Control Entry | [impacket/ldap/ldaptypes.py:140]() |

These structures allow tools like `ntlmrelayx` to parse and modify permissions (e.g., adding `GenericAll` rights) during a relay attack [impacket/examples/ntlmrelayx/attacks/ldapattack.py:110-117]().

Sources: [impacket/ldap/ldaptypes.py:36-214](), [impacket/examples/ntlmrelayx/attacks/ldapattack.py:110-117]()

---

# Page: Attack Tools and Techniques

# Attack Tools and Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/GetADUsers.py](examples/GetADUsers.py)
- [examples/GetNPUsers.py](examples/GetNPUsers.py)
- [examples/GetUserSPNs.py](examples/GetUserSPNs.py)
- [examples/findDelegation.py](examples/findDelegation.py)
- [examples/getPac.py](examples/getPac.py)
- [examples/getTGT.py](examples/getTGT.py)
- [examples/goldenPac.py](examples/goldenPac.py)
- [examples/karmaSMB.py](examples/karmaSMB.py)
- [examples/keylistattack.py](examples/keylistattack.py)
- [examples/ntlmrelayx.py](examples/ntlmrelayx.py)
- [examples/raiseChild.py](examples/raiseChild.py)
- [examples/rdp_check.py](examples/rdp_check.py)
- [examples/regsecrets.py](examples/regsecrets.py)
- [examples/rpcmap.py](examples/rpcmap.py)
- [examples/secretsdump.py](examples/secretsdump.py)
- [examples/ticketer.py](examples/ticketer.py)
- [impacket/examples/ntlmrelayx/servers/httprelayserver.py](impacket/examples/ntlmrelayx/servers/httprelayserver.py)
- [impacket/examples/ntlmrelayx/servers/smbrelayserver.py](impacket/examples/ntlmrelayx/servers/smbrelayserver.py)
- [impacket/examples/ntlmrelayx/utils/config.py](impacket/examples/ntlmrelayx/utils/config.py)
- [impacket/examples/ntlmrelayx/utils/targetsutils.py](impacket/examples/ntlmrelayx/utils/targetsutils.py)
- [impacket/examples/regsecrets.py](impacket/examples/regsecrets.py)
- [impacket/examples/rpcdatabase.py](impacket/examples/rpcdatabase.py)
- [impacket/examples/secretsdump.py](impacket/examples/secretsdump.py)
- [impacket/krb5/pac.py](impacket/krb5/pac.py)

</details>



This document covers the offensive security tools and attack frameworks built on Impacket's protocol implementations. These tools leverage Impacket's network protocol clients to perform credential relay attacks, credential extraction, and Active Directory exploitation techniques.

The attack tools are organized into four main categories:
- **NTLM Relay Framework**: Comprehensive credential relay attacks across multiple protocols.
- **Secret Extraction Tools**: Tools for extracting credentials from various Windows sources. For details, see [Secret Extraction Tools](#4.2).
- **Kerberos Attack Tools**: Kerberos-specific attacks including Kerberoasting and ticket manipulation. For details, see [Kerberos Attack Tools](#4.3).
- **Network Reconnaissance**: Tools for OS fingerprinting and Active Directory enumeration. For details, see [Network Reconnaissance](#4.4).

## NTLM Relay Framework Architecture

The NTLM relay framework is the most comprehensive attack tool in Impacket, implementing a multi-protocol credential relay system that can intercept NTLM authentication and relay it to target services.

### Framework Overview

```mermaid
graph TB
    subgraph "Main Orchestrator"
        A["ntlmrelayx.py<br/>Main Entry Point"]
        B["NTLMRelayxConfig<br/>Configuration Manager"]
        C["MiniShell<br/>Interactive Console"]
    end
    
    subgraph "Relay Servers"
        D["SMBRelayServer<br/>Port 445"]
        E["HTTPRelayServer<br/>Port 80/Custom"]
        F["WCFRelayServer<br/>Port 9389"]
        G["RAWRelayServer<br/>Port 6666"]
    end
    
    subgraph "Target Management"
        H["TargetsProcessor<br/>Target Selection"]
        I["TargetsFileWatcher<br/>Dynamic Updates"]
    end
    
    subgraph "Proxy Infrastructure"
        J["SOCKS<br/>Proxy Server"]
        K["activeConnections<br/>Connection Pool"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    A --> G
    A --> H
    A --> I
    A --> J
    
    D --> K
    E --> K
    F --> K
    G --> K
    J --> K
    
    H --> D
    H --> E
    H --> F
    H --> G
```

**Sources**: [examples/ntlmrelayx.py:1-550](), [impacket/examples/ntlmrelayx/utils/config.py:23-275](), [impacket/examples/ntlmrelayx/utils/targetsutils.py:46-189]()

### Core Components

The framework consists of several key components working together:

| Component | File | Purpose |
|-----------|------|---------|
| `ntlmrelayx.py` | [examples/ntlmrelayx.py]() | Main orchestrator and command-line interface |
| `NTLMRelayxConfig` | [impacket/examples/ntlmrelayx/utils/config.py:23-275]() | Centralized configuration management |
| `TargetsProcessor` | [impacket/examples/ntlmrelayx/utils/targetsutils.py:46-189]() | Target selection and tracking |
| `MiniShell` | [examples/ntlmrelayx.py:63-177]() | Interactive command interface |

### Relay Server Implementation

The framework supports multiple relay server types, each handling different incoming protocols and relaying NTLMSSP messages to target protocol clients.

```mermaid
graph LR
    subgraph "Incoming Connections"
        A["SMB Clients<br/>Port 445"]
        B["HTTP Clients<br/>Port 80+"]
        C["WCF Clients<br/>Port 9389"]
        D["RAW Clients<br/>Port 6666"]
    end
    
    subgraph "Relay Servers"
        E["SMBRelayServer<br/>NTLMSSP over SMB"]
        F["HTTPRelayServer<br/>NTLMSSP over HTTP"]
        G["WCFRelayServer<br/>NTLMSSP over WCF/ADWS"]
        H["RAWRelayServer<br/>Raw NTLMSSP"]
    end
    
    subgraph "Target Protocols"
        I["SMB Targets"]
        J["LDAP Targets"]
        K["MSSQL Targets"]
        L["HTTP Targets"]
    end
    
    A --> E
    B --> F
    C --> G
    D --> H
    
    E --> I
    E --> J
    E --> K
    F --> I
    F --> J
    F --> K
    F --> L
    G --> I
    G --> J
    H --> I
    H --> J
```

**Sources**: [impacket/examples/ntlmrelayx/servers/smbrelayserver.py:59-134](), [impacket/examples/ntlmrelayx/servers/httprelayserver.py:38-74](), [examples/ntlmrelayx.py:56-61]()

For deep technical details on relay servers, protocol clients, and SOCKS integration, see [NTLM Relay Framework](#4.1).

## Secret Extraction Tools

Impacket provides specialized tools for extracting credentials from Windows systems, primarily orchestrated through `secretsdump.py`.

### Secret Dumping Orchestration

The `DumpSecrets` class manages the lifecycle of credential extraction, supporting remote registry manipulation, VSS-based extraction, and DRSUAPI (DCSync) techniques.

```mermaid
graph TD
    subgraph "Extraction Orchestrator"
        A["DumpSecrets<br/>Main Class"]
        B["RemoteOperations<br/>Service & Registry Management"]
        C["LocalOperations<br/>Local Hive Parsing"]
    end
    
    subgraph "Extraction Methods"
        D["SAMHashes<br/>SAM Hive Extraction"]
        E["LSASecrets<br/>LSA Secrets Extraction"]
        F["NTDSHashes<br/>DRSUAPI/VSS Extraction"]
        G["KeyListSecrets<br/>RODC Key Extraction"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    A --> G
```

**Sources**: [examples/secretsdump.py:76-127](), [impacket/examples/secretsdump.py:12-30]()

Key features:
- **DRSUAPI Extraction**: Implements the DCSync technique to replicate domain hashes [examples/secretsdump.py:19-23]().
- **Registry Manipulation**: Uses `RemoteOperations` to enable the Remote Registry service and save hives to `%SYSTEMROOT%\Temp` [examples/secretsdump.py:15-31]().
- **VSS Support**: Extracts `NTDS.dit` via Volume Shadow Copy when requested [examples/secretsdump.py:24-27]().

For details on parsers, extraction methods, and DPAPI support, see [Secret Extraction Tools](#4.2).

## Kerberos Attack Tools

Impacket includes a suite of tools for Kerberos-specific exploitation, ranging from ticket creation to complex RODC attacks.

### Kerberos Attack Ecosystem

| Tool | Purpose | Code Entity |
|------|---------|-------------|
| `ticketer.py` | Golden/Silver ticket creation | `TICKETER` [examples/ticketer.py:92]() |
| `GetUserSPNs.py` | Kerberoasting (finding SPNs for user accounts) | `GetUserSPNs` [examples/GetUserSPNs.py:56]() |
| `GetNPUsers.py` | AS-REP Roasting (users with pre-auth disabled) | `GetUserNoPreAuth` [examples/GetNPUsers.py:52]() |
| `goldenPac.py` | MS14-068 exploit implementation | `PSEXEC` [examples/goldenPac.py:93]() |
| `raiseChild.py` | Child-to-Forest privilege escalation | `PSEXEC` [examples/raiseChild.py:138]() |

**Sources**: [examples/ticketer.py:1-46](), [examples/GetUserSPNs.py:1-31](), [examples/GetNPUsers.py:1-27](), [examples/goldenPac.py:1-35](), [examples/raiseChild.py:1-59]()

For details on ticket analysis, PAC parsing, and credential manipulation, see [Kerberos Attack Tools](#4.3).

## Network Reconnaissance

Impacket provides tools for identifying target operating systems and enumerating Active Directory objects.

### Reconnaissance Toolset

- **Active Directory Enumeration**: Tools like `GetADUsers.py`, `findDelegation.py`, and `GetUserSPNs.py` use LDAP and Kerberos to identify misconfigurations and high-value targets.
- **OS Fingerprinting**: Tools like `os_ident.py` utilize TCP/IP stack probing (ICMP, UDP, TCP) to identify remote operating systems.

For details on Nmap-style probing and AD enumeration patterns, see [Network Reconnaissance](#4.4).

Sources: [examples/GetUserSPNs.py:102-116](), [examples/GetNPUsers.py:90-97](), [examples/findDelegation.py]()

---

# Page: NTLM Relay Framework

# NTLM Relay Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/ntlmrelayx.py](examples/ntlmrelayx.py)
- [impacket/dcerpc/v5/icpr.py](impacket/dcerpc/v5/icpr.py)
- [impacket/examples/ldap_shell.py](impacket/examples/ldap_shell.py)
- [impacket/examples/ntlmrelayx/attacks/__init__.py](impacket/examples/ntlmrelayx/attacks/__init__.py)
- [impacket/examples/ntlmrelayx/attacks/dcsyncattack.py](impacket/examples/ntlmrelayx/attacks/dcsyncattack.py)
- [impacket/examples/ntlmrelayx/attacks/httpattacks/adcsattack.py](impacket/examples/ntlmrelayx/attacks/httpattacks/adcsattack.py)
- [impacket/examples/ntlmrelayx/attacks/imapattack.py](impacket/examples/ntlmrelayx/attacks/imapattack.py)
- [impacket/examples/ntlmrelayx/attacks/ldapattack.py](impacket/examples/ntlmrelayx/attacks/ldapattack.py)
- [impacket/examples/ntlmrelayx/attacks/rpcattack.py](impacket/examples/ntlmrelayx/attacks/rpcattack.py)
- [impacket/examples/ntlmrelayx/attacks/smbattack.py](impacket/examples/ntlmrelayx/attacks/smbattack.py)
- [impacket/examples/ntlmrelayx/attacks/winrmattack.py](impacket/examples/ntlmrelayx/attacks/winrmattack.py)
- [impacket/examples/ntlmrelayx/clients/__init__.py](impacket/examples/ntlmrelayx/clients/__init__.py)
- [impacket/examples/ntlmrelayx/clients/dcsyncclient.py](impacket/examples/ntlmrelayx/clients/dcsyncclient.py)
- [impacket/examples/ntlmrelayx/clients/httprelayclient.py](impacket/examples/ntlmrelayx/clients/httprelayclient.py)
- [impacket/examples/ntlmrelayx/clients/imaprelayclient.py](impacket/examples/ntlmrelayx/clients/imaprelayclient.py)
- [impacket/examples/ntlmrelayx/clients/ldaprelayclient.py](impacket/examples/ntlmrelayx/clients/ldaprelayclient.py)
- [impacket/examples/ntlmrelayx/clients/rpcrelayclient.py](impacket/examples/ntlmrelayx/clients/rpcrelayclient.py)
- [impacket/examples/ntlmrelayx/clients/smbrelayclient.py](impacket/examples/ntlmrelayx/clients/smbrelayclient.py)
- [impacket/examples/ntlmrelayx/clients/smtprelayclient.py](impacket/examples/ntlmrelayx/clients/smtprelayclient.py)
- [impacket/examples/ntlmrelayx/clients/winrmrelayclient.py](impacket/examples/ntlmrelayx/clients/winrmrelayclient.py)
- [impacket/examples/ntlmrelayx/servers/__init__.py](impacket/examples/ntlmrelayx/servers/__init__.py)
- [impacket/examples/ntlmrelayx/servers/httprelayserver.py](impacket/examples/ntlmrelayx/servers/httprelayserver.py)
- [impacket/examples/ntlmrelayx/servers/mssqlrelayserver.py](impacket/examples/ntlmrelayx/servers/mssqlrelayserver.py)
- [impacket/examples/ntlmrelayx/servers/rawrelayserver.py](impacket/examples/ntlmrelayx/servers/rawrelayserver.py)
- [impacket/examples/ntlmrelayx/servers/rdprelayserver.py](impacket/examples/ntlmrelayx/servers/rdprelayserver.py)
- [impacket/examples/ntlmrelayx/servers/rpcrelayserver.py](impacket/examples/ntlmrelayx/servers/rpcrelayserver.py)
- [impacket/examples/ntlmrelayx/servers/smbrelayserver.py](impacket/examples/ntlmrelayx/servers/smbrelayserver.py)
- [impacket/examples/ntlmrelayx/servers/socksplugins/__init__.py](impacket/examples/ntlmrelayx/servers/socksplugins/__init__.py)
- [impacket/examples/ntlmrelayx/servers/socksplugins/http.py](impacket/examples/ntlmrelayx/servers/socksplugins/http.py)
- [impacket/examples/ntlmrelayx/servers/socksplugins/imap.py](impacket/examples/ntlmrelayx/servers/socksplugins/imap.py)
- [impacket/examples/ntlmrelayx/servers/socksplugins/imaps.py](impacket/examples/ntlmrelayx/servers/socksplugins/imaps.py)
- [impacket/examples/ntlmrelayx/servers/socksplugins/mssql.py](impacket/examples/ntlmrelayx/servers/socksplugins/mssql.py)
- [impacket/examples/ntlmrelayx/servers/socksplugins/smb.py](impacket/examples/ntlmrelayx/servers/socksplugins/smb.py)
- [impacket/examples/ntlmrelayx/servers/socksplugins/smtp.py](impacket/examples/ntlmrelayx/servers/socksplugins/smtp.py)
- [impacket/examples/ntlmrelayx/servers/socksserver.py](impacket/examples/ntlmrelayx/servers/socksserver.py)
- [impacket/examples/ntlmrelayx/servers/wcfrelayserver.py](impacket/examples/ntlmrelayx/servers/wcfrelayserver.py)
- [impacket/examples/ntlmrelayx/servers/winrmrelayserver.py](impacket/examples/ntlmrelayx/servers/winrmrelayserver.py)
- [impacket/examples/ntlmrelayx/servers/winrmsrelayserver.py](impacket/examples/ntlmrelayx/servers/winrmsrelayserver.py)
- [impacket/examples/ntlmrelayx/utils/config.py](impacket/examples/ntlmrelayx/utils/config.py)
- [impacket/examples/ntlmrelayx/utils/enum.py](impacket/examples/ntlmrelayx/utils/enum.py)
- [impacket/examples/ntlmrelayx/utils/rdp_ssl.py](impacket/examples/ntlmrelayx/utils/rdp_ssl.py)
- [impacket/examples/ntlmrelayx/utils/shadow_credentials.py](impacket/examples/ntlmrelayx/utils/shadow_credentials.py)
- [impacket/examples/ntlmrelayx/utils/targetsutils.py](impacket/examples/ntlmrelayx/utils/targetsutils.py)
- [impacket/examples/smbclient.py](impacket/examples/smbclient.py)
- [impacket/ldap/ldaptypes.py](impacket/ldap/ldaptypes.py)
- [requirements.txt](requirements.txt)
- [tests/misc/test_socksserver.py](tests/misc/test_socksserver.py)
- [tests/misc/test_tds.py](tests/misc/test_tds.py)

</details>



## Purpose and Scope

The NTLM Relay Framework is a comprehensive system for intercepting NTLM authentication attempts and relaying them to target systems. It implements a man-in-the-middle attack where authentication credentials are captured from incoming connections and forwarded to specified targets, allowing attackers to authenticate to remote services without knowing the actual password.

This framework provides multiple relay servers (SMB, HTTP, WCF, RAW, RPC, WinRM, RDP) that intercept NTLM handshakes, a target management system for selecting and tracking victims, and integration points for protocol clients and attack modules. For information about the specific attack modules that execute after successful relay, see [4.1](). For details on protocol client implementations, see [3.1]() for SMB, [3.6]() for LDAP, and [3.4]() for RPC.

Sources: [examples/ntlmrelayx.py:12-32]()

## Architecture Overview

The NTLM Relay Framework consists of three primary layers: **Relay Servers** that listen for incoming NTLM authentication attempts, a **Configuration and Target Management** layer that coordinates relay operations, and **Protocol Clients** that forward authentication to targets.

```mermaid
graph TB
    subgraph "Main Orchestrator"
        NTLMRELAYX["ntlmrelayx.py<br/>Main Entry Point"]
        MINISHELL["MiniShell<br/>Interactive Console"]
    end
    
    subgraph "Relay Servers"
        SMBSERVER["SMBRelayServer<br/>Port 445"]
        HTTPSERVER["HTTPRelayServer<br/>Port 80+"]
        WCFSERVER["WCFRelayServer<br/>Port 9389"]
        RAWSERVER["RAWRelayServer<br/>Port 6666"]
        RPCSERVER["RPCRelayServer<br/>Port 135"]
        WINRMSERVER["WinRMRelayServer<br/>Port 5985/5986"]
        RDPSERVER["RDPRelayServer<br/>Port 3389"]
    end
    
    subgraph "Core Logic"
        CONFIG["NTLMRelayxConfig<br/>Configuration Store"]
        TARGETS["TargetsProcessor<br/>Target Selection"]
        FILEWATCHER["TargetsFileWatcher<br/>Dynamic Reload"]
    end
    
    subgraph "Output Systems"
        SOCKS["SOCKS<br/>Proxy Server"]
        ATTACKS["PROTOCOL_ATTACKS<br/>Attack Modules"]
        CLIENTS["PROTOCOL_CLIENTS<br/>SMB/LDAP/MSSQL/HTTP"]
    end
    
    NTLMRELAYX --> SMBSERVER
    NTLMRELAYX --> HTTPSERVER
    NTLMRELAYX --> WCFSERVER
    NTLMRELAYX --> RAWSERVER
    NTLMRELAYX --> RPCSERVER
    NTLMRELAYX --> WINRMSERVER
    NTLMRELAYX --> RDPSERVER
    
    NTLMRELAYX --> CONFIG
    NTLMRELAYX --> TARGETS
    NTLMRELAYX --> SOCKS
    NTLMRELAYX --> MINISHELL
    
    CONFIG --> CLIENTS
    CONFIG --> ATTACKS
    CONFIG --> SOCKS
    
    TARGETS --> FILEWATCHER
    
    SMBSERVER --> CONFIG
    HTTPSERVER --> CONFIG
    WCFSERVER --> CONFIG
    RAWSERVER --> CONFIG
    
    SMBSERVER --> CLIENTS
    HTTPSERVER --> CLIENTS
    WCFSERVER --> CLIENTS
    RAWSERVER --> CLIENTS
    
    CLIENTS --> ATTACKS
    CLIENTS --> SOCKS
```

Sources: [examples/ntlmrelayx.py:56-60](), [impacket/examples/ntlmrelayx/utils/config.py:23-115]()

## Main Orchestrator

The `ntlmrelayx.py` script serves as the main entry point and orchestrator. It is responsible for parsing command-line arguments, configuring relay servers, initializing the target system, and managing the lifecycle of all components.

### Startup Sequence

The main orchestrator follows this initialization sequence:

```mermaid
sequenceDiagram
    participant Main as "ntlmrelayx.py<br/>__main__"
    participant Parser as "argparse<br/>Parser"
    participant Config as "NTLMRelayxConfig"
    participant Targets as "TargetsProcessor"
    participant Servers as "RELAY_SERVERS"
    participant SOCKS as "SOCKS Server"
    participant Shell as "MiniShell"
    
    Main->>Parser: Parse command-line args
    Parser-->>Main: options object
    
    Main->>Main: Import PROTOCOL_CLIENTS
    Main->>Main: Import PROTOCOL_ATTACKS
    
    alt Target File Provided
        Main->>Targets: new TargetsProcessor(targetListFile)
    else Single Target
        Main->>Targets: new TargetsProcessor(singleTarget)
    else No Target
        Main->>Main: Set mode='REFLECTION'
    end
    
    alt SOCKS Enabled
        Main->>SOCKS: Start SOCKS proxy
    end
    
    Main->>Main: start_servers(options, threads)
    
    loop For Each Server Type
        Main->>Config: Create NTLMRelayxConfig
        Main->>Config: Set all configuration options
        Main->>Servers: Initialize server with config
        Servers->>Servers: start()
    end
    
    alt SOCKS Mode
        Main->>Shell: Launch MiniShell
        Shell->>Shell: cmdloop()
    else Standard Mode
        Main->>Main: Wait for keyboard interrupt
    end
```

Sources: [examples/ntlmrelayx.py:179-254]()

### Server Configuration

Each relay server is configured through `start_servers()` which creates an `NTLMRelayxConfig` instance.

| Configuration Method | Purpose | Example Values |
|---------------------|---------|----------------|
| `setProtocolClients()` | Register available protocol clients | SMB, LDAP, MSSQL, HTTP, IMAP |
| `setTargets()` | Set TargetsProcessor instance | TargetsProcessor object |
| `setRunSocks()` | Enable SOCKS proxy mode | True/False + SOCKS server |
| `setAttacks()` | Register attack modules | PROTOCOL_ATTACKS dict |
| `setMode()` | Set operation mode | 'RELAY', 'REFLECTION', 'REDIRECT' |
| `setDisableMulti()` | Control multi-relay feature | True/False |
| `setLDAPOptions()` | LDAP attack configuration | dump/ACL/DA options |
| `setRPCOptions()` | RPC attack configuration | icpr_ca_name, rpc_mode |

Sources: [examples/ntlmrelayx.py:179-254](), [impacket/examples/ntlmrelayx/utils/config.py:125-279]()

### Interactive Shell

When SOCKS mode is enabled, `MiniShell` (inheriting from `cmd.Cmd`) provides an interactive console for managing relay operations [examples/ntlmrelayx.py:63-65]().

**Commands:**
- `targets` - Display all configured targets [examples/ntlmrelayx.py:95-98]()
- `finished_attacks` - Show successfully relayed targets [examples/ntlmrelayx.py:100-103]()
- `socks` - List active SOCKS connections via API call to `http://{api_address}/ntlmrelayx/api/v1.0/relays` [examples/ntlmrelayx.py:105-154]()
- `startservers` / `stopservers` - Control relay servers [examples/ntlmrelayx.py:156-170]()
- `exit` - Shutdown the relay framework [examples/ntlmrelayx.py:172-174]()

Sources: [examples/ntlmrelayx.py:63-177]()

## Relay Servers

Relay servers listen on network ports for incoming NTLM authentication and intercept the three-way handshake.

### Server Types and Ports

```mermaid
graph LR
    subgraph "Relay Server Classes"
        SMB["SMBRelayServer<br/>smbrelayserver.py"]
        HTTP["HTTPRelayServer<br/>httprelayserver.py"]
        WCF["WCFRelayServer<br/>wcfrelayserver.py"]
        RAW["RAWRelayServer<br/>rawrelayserver.py"]
        RPC["RPCRelayServer<br/>rpcrelayserver.py"]
        WINRM["WinRMRelayServer<br/>winrmrelayserver.py"]
        MSSQL["MSSQLRelayServer<br/>mssqlrelayserver.py"]
        RDP["RDPRelayServer<br/>rdprelayserver.py"]
    end
    
    subgraph "Default Ports"
        P445["445<br/>SMB"]
        P80["80+<br/>HTTP"]
        P9389["9389<br/>WCF"]
        P6666["6666<br/>RAW"]
        P135["135<br/>RPC"]
        P5985["5985/5986<br/>WinRM"]
        P1433["1433<br/>MSSQL"]
        P3389["3389<br/>RDP"]
    end
    
    SMB --> P445
    HTTP --> P80
    WCF --> P9389
    RAW --> P6666
    RPC --> P135
    WINRM --> P5985
    MSSQL --> P1433
    RDP --> P3389
```

Sources: [examples/ntlmrelayx.py:56]()

### SMB Relay Server

`SMBRelayServer` implements an SMB server by wrapping `impacket.smbserver.SMBSERVER` [impacket/examples/ntlmrelayx/servers/smbrelayserver.py:115](). It hooks into negotiation and session setup commands to intercept NTLM authentication.

**Hooked Commands:** 
- SMBv1: `SMB_COM_NEGOTIATE`, `SMB_COM_SESSION_SETUP_ANDX`, `SMB_COM_TREE_CONNECT_ANDX` [impacket/examples/ntlmrelayx/servers/smbrelayserver.py:122-124]()
- SMBv2: `SMB2_NEGOTIATE`, `SMB2_SESSION_SETUP`, `SMB2_TREE_CONNECT` [impacket/examples/ntlmrelayx/servers/smbrelayserver.py:126-128]()

**Multi-Relay Logic:**
In multi-relay mode (when `disableMulti` is False), the server uses `auth_callback` to track incoming connections [impacket/examples/ntlmrelayx/servers/smbrelayserver.py:49-56](). It leverages `STATUS_NETWORK_SESSION_EXPIRED` to force clients to reconnect, allowing the framework to relay the same victim to multiple targets sequentially [impacket/examples/ntlmrelayx/servers/smbrelayserver.py:414-494]().

Sources: [impacket/examples/ntlmrelayx/servers/smbrelayserver.py:59-134]()

### HTTP Relay Server

`HTTPRelayServer` provides HTTP/HTTPS protocol interception. It handles WPAD file serving, WebDAV requests, and proxy authentication.

**Key Functions:**
- `serve_wpad()`: Serves proxy auto-config files [impacket/examples/ntlmrelayx/servers/httprelayserver.py:108-115]().
- `should_serve_wpad()`: Tracks authentication prompts per client to decide when to serve WPAD [impacket/examples/ntlmrelayx/servers/httprelayserver.py:117-128]().
- `strip_blob()`: Extracts NTLM blobs from `Authorization` or `Proxy-Authorization` headers [impacket/examples/ntlmrelayx/servers/httprelayserver.py:139-169]().

Sources: [impacket/examples/ntlmrelayx/servers/httprelayserver.py:38-170]()

## Target Management System

The `TargetsProcessor` class manages target selection and tracks completed attacks.

### Target Format

Targets use URI syntax: `scheme://[domain\username@]host[:port][/path]` [impacket/examples/ntlmrelayx/utils/targetsutils.py:15-21]().

**Examples:**
- `smb://192.168.1.10`
- `ldap://dc01.corp.local`
- `all://192.168.1.10` (Expands to all supported protocols) [impacket/examples/ntlmrelayx/utils/targetsutils.py:77-81]().

### Target Selection Logic

The `getTarget()` method implements the selection algorithm:

1. **Identity Match**: If a specific username is provided, it prioritizes `namedCandidates` that match that user [impacket/examples/ntlmrelayx/utils/targetsutils.py:132-145]().
2. **General Candidates**: If no specific identity match is found, it selects from `generalCandidates` [impacket/examples/ntlmrelayx/utils/targetsutils.py:148-159]().
3. **Multi-Relay Control**: If `multiRelay` is disabled, targets are only used once [impacket/examples/ntlmrelayx/utils/targetsutils.py:161-165]().

Sources: [impacket/examples/ntlmrelayx/utils/targetsutils.py:46-189]()

## SOCKS Proxy Integration

When SOCKS mode is enabled, successful relays are queued for the SOCKS server instead of executing automated attack modules.

**Data Flow:**
1. Relay server completes NTLM handshake.
2. If `runSocks` is True, it puts the session into `activeConnections` queue [impacket/examples/ntlmrelayx/servers/smbrelayserver.py:911-919]().
3. The `SOCKS` server (running as a thread) monitors this queue [impacket/examples/ntlmrelayx/servers/socksserver.py:210-215]().
4. `keepAliveTimer` periodically calls `protocolClient.keepAlive()` to maintain the relayed sessions [impacket/examples/ntlmrelayx/servers/socksserver.py:183-208]().

Sources: [impacket/examples/ntlmrelayx/servers/socksserver.py:115-215]()

## Protocol Clients and Attack Modules

Protocol clients (e.g., `SMBRelayClient`, `LDAPRelayClient`) handle the outgoing connection to the target system.

### LDAP Attack Module

`LDAPAttack` (inheriting from `ProtocolAttack`) implements sophisticated AD-specific attacks after a successful relay [impacket/examples/ntlmrelayx/attacks/ldapattack.py:102-108]().

**Key Capabilities:**
- **Domain Dumping**: Performs a full domain dump using `ldapdomaindump` [impacket/examples/ntlmrelayx/attacks/ldapattack.py:105]().
- **ACL Attacks**: Modifies Active Directory ACLs to grant privileges [impacket/examples/ntlmrelayx/attacks/ldapattack.py:110-117]().
- **Computer Addition**: Adds new machine accounts to the domain [impacket/examples/ntlmrelayx/attacks/ldapattack.py:127-170]().
- **ADCS / Shadow Credentials**: Leverages relayed credentials to perform PKI or Shadow Credential attacks [impacket/examples/ntlmrelayx/attacks/ldapattack.py:47-48]().

Sources: [impacket/examples/ntlmrelayx/attacks/ldapattack.py:102-170]()

### Protocol Client Security Modifications

Relay clients often modify NTLM flags to bypass security features like LDAP signing or MIC (Message Integrity Code) checks.

**CVE-2019-1040 / CVE-2025-33073 Mitigation Bypasses:**
The `LDAPRelayClient` can strip `NTLMSSP_NEGOTIATE_SIGN`, `NTLMSSP_NEGOTIATE_ALWAYS_SIGN`, and `NTLMSSP_NEGOTIATE_SEAL` flags if `remove_mic` or `remove_sign_seal` is configured [impacket/examples/ntlmrelayx/clients/ldaprelayclient.py:79-93](). It also zeroes out the `MIC` field in the `NTLMAuthChallengeResponse` [impacket/examples/ntlmrelayx/clients/ldaprelayclient.py:146-147]().

Sources: [impacket/examples/ntlmrelayx/clients/ldaprelayclient.py:75-151]()

---

# Page: Secret Extraction Tools

# Secret Extraction Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/badsuccessor.py](examples/badsuccessor.py)
- [examples/describeTicket.py](examples/describeTicket.py)
- [examples/dpapi.py](examples/dpapi.py)
- [examples/esentutl.py](examples/esentutl.py)
- [examples/keylistattack.py](examples/keylistattack.py)
- [examples/mssqlinstance.py](examples/mssqlinstance.py)
- [examples/ntfs-read.py](examples/ntfs-read.py)
- [examples/registry-read.py](examples/registry-read.py)
- [examples/regsecrets.py](examples/regsecrets.py)
- [examples/samedit.py](examples/samedit.py)
- [examples/secretsdump.py](examples/secretsdump.py)
- [impacket/crypto.py](impacket/crypto.py)
- [impacket/dcerpc/v5/drsuapi.py](impacket/dcerpc/v5/drsuapi.py)
- [impacket/dpapi.py](impacket/dpapi.py)
- [impacket/ese.py](impacket/ese.py)
- [impacket/examples/regsecrets.py](impacket/examples/regsecrets.py)
- [impacket/examples/secretsdump.py](impacket/examples/secretsdump.py)
- [impacket/krb5/__init__.py](impacket/krb5/__init__.py)
- [impacket/krb5/asn1.py](impacket/krb5/asn1.py)
- [impacket/krb5/constants.py](impacket/krb5/constants.py)
- [impacket/krb5/crypto.py](impacket/krb5/crypto.py)
- [impacket/krb5/types.py](impacket/krb5/types.py)
- [impacket/structure.py](impacket/structure.py)
- [impacket/winregistry.py](impacket/winregistry.py)
- [tests/misc/test_ntfs_read.py](tests/misc/test_ntfs_read.py)

</details>



The Secret Extraction Tools provide comprehensive capabilities for extracting credentials and secrets from Windows systems without deploying agents on target machines. These tools primarily focus on dumping password hashes, Kerberos keys, LSA secrets, and cached credentials from various Windows security databases and registries.

The main tool is `secretsdump.py`, which can extract credentials from SAM hives, SECURITY hives, and NTDS.dit databases using multiple techniques. For Kerberos-based attacks using the KERB-KEY-LIST-REQ method, see the specialized `keylistattack.py` tool.

## Core Architecture

The secret extraction system is built around several key orchestrator and extraction classes that coordinate remote operations and parse security databases.

### Secret Extraction Architecture

The following diagram illustrates how the main entry points interact with the core orchestrators and the specific extraction engines.

```mermaid
graph TB
    subgraph "Main_Tools"
        secretsdump["secretsdump.py<br/>Main CLI Tool"]
        keylistattack["keylistattack.py<br/>KERB-KEY-LIST Attack"]
    end
    
    subgraph "Core_Classes"
        DumpSecrets["DumpSecrets<br/>Main Orchestrator"]
        RemoteOperations["RemoteOperations<br/>Remote Protocol Handler"]
        KeyListSecrets["KeyListSecrets<br/>Kerberos Key Extraction"]
    end
    
    subgraph "Extraction_Engines"
        SAMHashes["SAMHashes<br/>Local Account Hashes"]
        LSASecrets["LSASecrets<br/>LSA Secrets & Cache"]
        NTDSHashes["NTDSHashes<br/>Domain Database"]
    end
    
    subgraph "Data_Sources"
        SAM["SAM Hive<br/>Local Users"]
        SECURITY["SECURITY Hive<br/>LSA Secrets"]
        NTDS["NTDS.dit<br/>AD Database"]
    end
    
    secretsdump --> DumpSecrets
    keylistattack --> KeyListSecrets
    DumpSecrets --> RemoteOperations
    DumpSecrets --> SAMHashes
    DumpSecrets --> LSASecrets
    DumpSecrets --> NTDSHashes
    KeyListSecrets --> RemoteOperations
    
    SAMHashes --> SAM
    LSASecrets --> SECURITY
    NTDSHashes --> NTDS
```

Sources: [examples/secretsdump.py:76-127](), [impacket/examples/secretsdump.py:370-2677](), [examples/keylistattack.py:121-176]()

### Extraction Methods

The tools support multiple extraction methods, each with different operational characteristics and requirements.

```mermaid
graph LR
    subgraph "NTDS_Extraction_Methods"
        DRSUAPI["DRSUAPI Method<br/>Default Approach"]
        VSS["VSS Method<br/>Volume Shadow Service"]
        KeyList["KERB-KEY-LIST Method<br/>Kerberos Attack"]
        RemoteSS["Remote Shadow Snapshot<br/>WMI-based"]
    end
    
    subgraph "Core_Operations"
        DRSGetNCChanges["DRSGetNCChanges<br/>Domain Replication"]
        vssadmin["vssadmin.exe<br/>Shadow Copy Creation"]
        TGS_REQ["TGS-REQ<br/>Kerberos Requests"]
        WMI_SS["Win32_ShadowCopy<br/>WMI Shadow Creation"]
    end
    
    subgraph "Transport_Mechanisms"
        DRSUAPI_RPC["DRSUAPI RPC<br/>Port 445/135"]
        SMB_Admin["SMB ADMIN$<br/>File Transfer"]
        Kerberos_KDC["Kerberos KDC<br/>Port 88"]
        WMI_DCOM["WMI/DCOM<br/>Port 135"]
    end
    
    DRSUAPI --> DRSGetNCChanges
    VSS --> vssadmin
    KeyList --> TGS_REQ
    RemoteSS --> WMI_SS
    
    DRSGetNCChanges --> DRSUAPI_RPC
    vssadmin --> SMB_Admin
    TGS_REQ --> Kerberos_KDC
    WMI_SS --> WMI_DCOM
```

Sources: [impacket/examples/secretsdump.py:448-469](), [impacket/examples/secretsdump.py:1163-1234](), [impacket/examples/secretsdump.py:1058-1092](), [impacket/dcerpc/v5/drsuapi.py:54-120]()

## Core Classes and Components

### DumpSecrets Class

The `DumpSecrets` class in `examples/secretsdump.py` serves as the main orchestrator, coordinating between different extraction methods and handling authentication. It manages the overall extraction workflow and delegates to specialized extraction classes.

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| Connection Management | SMB and LDAP connections | `connect()`, `ldapConnect()` |
| Method Selection | Choose extraction approach | `self.__useVSSMethod`, `self.__useKeyListMethod` |
| Extraction Coordination | Orchestrate data extraction | `dump()` |
| Cleanup Operations | Resource cleanup | `cleanup()` |

Sources: [examples/secretsdump.py:76-173]()

### RemoteOperations Class

The `RemoteOperations` class in `impacket/examples/secretsdump.py` handles all remote protocol operations, including registry access, service management, and domain replication services.

```mermaid
graph TB
    subgraph "RemoteOperations_Capabilities"
        Registry["Registry Operations<br/>enableRegistry()"]
        Services["Service Management<br/>SCM RPC"]
        DRSUAPI_Ops["DRSUAPI Operations<br/>Domain Replication"]
        SAMR_Ops["SAMR Operations<br/>User Enumeration"]
    end
    
    subgraph "RPC_Endpoints"
        WinReg["winreg<br/>ncacn_np:445[\\pipe\\winreg]"]
        SvcCtl["svcctl<br/>ncacn_np:445[\\pipe\\svcctl]"]
        DRSUAPI_EP["drsuapi<br/>ncacn_ip_tcp"]
        SAMR_EP["samr<br/>ncacn_np:445[\\pipe\\samr]"]
    end
    
    subgraph "Execution_Methods"
        smbexec["smbexec<br/>Service-based Execution"]
        wmiexec["wmiexec<br/>WMI-based Execution"]
        mmcexec["mmcexec<br/>MMC-based Execution"]
    end
    
    Registry --> WinReg
    Services --> SvcCtl
    DRSUAPI_Ops --> DRSUAPI_EP
    SAMR_Ops --> SAMR_EP
    
    Services --> smbexec
    Services --> wmiexec
    Services --> mmcexec
```

Sources: [impacket/examples/secretsdump.py:370-431](), [impacket/examples/secretsdump.py:940-1056](), [impacket/dcerpc/v5/drsuapi.py:54-72]()

### Extraction Engine Classes

#### SAMHashes Class

The `SAMHashes` class extracts local user account hashes from SAM registry hives using the system boot key for decryption. It uses `winregistry.py` to parse the hive format.

Key capabilities:
- Boot key calculation using registry classes [impacket/examples/secretsdump.py:1342-1375]()
- Password hash decryption for LM and NTLM hashes [impacket/examples/secretsdump.py:1380-1430]()
- Support for both old-style and new-style (AES) encryption via `SAM_KEY_DATA_AES` and `SAM_HASH_AES` structures [impacket/examples/secretsdump.py:137-154]()

Sources: [impacket/examples/secretsdump.py:1342-1482](), [impacket/winregistry.py:51-164]()

#### LSASecrets Class

The `LSASecrets` class handles extraction of LSA secrets and cached domain credentials from SECURITY registry hives.

Key features:
- LSA key derivation and secret decryption [impacket/examples/secretsdump.py:1530-1580]()
- Cached domain credential extraction (DCC/DCC2) [impacket/examples/secretsdump.py:1750-1810]()
- Service account password extraction [impacket/examples/secretsdump.py:1650-1690]()
- DPAPI key extraction via `DPAPI_SYSTEM` [impacket/examples/secretsdump.py:83-83]()

Sources: [impacket/examples/secretsdump.py:1483-1886](), [impacket/dpapi.py:62-64]()

#### NTDSHashes Class

The `NTDSHashes` class extracts user credentials from Active Directory NTDS.dit database files using multiple approaches, primarily utilizing the `ESENT_DB` parser in `impacket/ese.py`.

```mermaid
graph TB
    subgraph "NTDS_Extraction_Flow"
        ESE_DB["ESENT_DB<br/>impacket/ese.py"]
        PEK_Keys["PEK Keys<br/>Password Encryption Keys"]
        User_Records["User Records<br/>unicodePwd, dBCSPwd"]
        Kerberos_Keys["Kerberos Keys<br/>supplementalCredentials"]
    end
    
    subgraph "Decryption_Process"
        Boot_Key["Boot Key<br/>System Registry"]
        PEK_Decrypt["PEK Decryption<br/>AES/RC4"]
        Hash_Decrypt["Hash Decryption<br/>DES with PEK"]
        Supp_Decrypt["Supplemental Decryption<br/>Kerberos Key Material"]
    end
    
    ESE_DB --> User_Records
    ESE_DB --> PEK_Keys
    Boot_Key --> PEK_Decrypt
    PEK_Keys --> PEK_Decrypt
    PEK_Decrypt --> Hash_Decrypt
    User_Records --> Hash_Decrypt
    User_Records --> Supp_Decrypt
    PEK_Decrypt --> Supp_Decrypt
```

Sources: [impacket/examples/secretsdump.py:1939-2677](), [impacket/ese.py:182-253]()

## Extraction Methods Detail

### DRSUAPI Method

The default extraction method uses the Directory Replication Service API (`drsuapi.py`) to request password data directly from domain controllers.

| Component | Function | Implementation |
|-----------|----------|----------------|
| DRSBind | Establish replication context | `drsuapi.hDRSBind()` |
| DRSGetNCChanges | Request object changes | `drsuapi.DRSGetNCChanges()` |
| Attribute Filtering | Request specific attributes | `unicodePwd`, `supplementalCredentials` |
| Response Processing | Parse encrypted data | PEK-based decryption |

Sources: [impacket/examples/secretsdump.py:576-612](), [impacket/dcerpc/v5/drsuapi.py:54-120]()

### VSS Method

Uses Volume Shadow Service to create point-in-time copies of system files for offline analysis. This is orchestrated through `RemoteOperations.createShadowCopy()`.

Execution flow:
1. Create shadow copy using `vssadmin create shadow` [impacket/examples/secretsdump.py:1163-1180]()
2. Copy NTDS.dit from shadow volume to temp directory [impacket/examples/secretsdump.py:1185-1200]()
3. Parse copied database file locally using `NTDSHashes` [impacket/examples/secretsdump.py:1210-1220]()
4. Clean up shadow copy and temporary files [impacket/examples/secretsdump.py:1225-1234]()

Sources: [impacket/examples/secretsdump.py:1163-1234]()

### KERB-KEY-LIST Method

Leverages Kerberos protocol vulnerabilities to extract password data using TGS requests, implemented in `KeyListSecrets` and the `keylistattack.py` example.

```mermaid
graph LR
    subgraph "KeyList_Attack_Flow"
        Partial_TGT["createPartialTGT()<br/>RODC TGT Creation"]
        Full_TGT["getFullTGT()<br/>Complete TGT Request"]
        Key_Extract["getKey()<br/>Extract NT Hash"]
    end
    
    subgraph "Kerberos_Protocol"
        TGS_REQ_Partial["TGS-REQ<br/>Partial TGT"]
        TGS_REP["TGS-REP<br/>Full TGT"]
        KEY_LIST_REQ["KERB-KEY-LIST-REQ<br/>Key Material"]
    end
    
    Partial_TGT --> TGS_REQ_Partial
    TGS_REQ_Partial --> TGS_REP
    TGS_REP --> Full_TGT
    Full_TGT --> KEY_LIST_REQ
    KEY_LIST_REQ --> Key_Extract
```

Sources: [examples/keylistattack.py:49-131](), [impacket/examples/secretsdump.py:2678-2750](), [impacket/krb5/asn1.py:187-200]()

## Data Source Analysis

### Registry Hive Structure

The tools extract data from primary Windows registry hives using `winregistry.py`.

| Hive | Location | Content | Extraction Class |
|------|----------|---------|------------------|
| SAM | `%SystemRoot%\System32\config\SAM` | Local user accounts, password hashes | `SAMHashes` |
| SECURITY | `%SystemRoot%\System32\config\SECURITY` | LSA secrets, cached credentials | `LSASecrets` |
| SYSTEM | `%SystemRoot%\System32\config\SYSTEM` | Boot key, system configuration | `LocalOperations` |

Sources: [impacket/winregistry.py:51-164](), [impacket/examples/secretsdump.py:1342-1886]()

### NTDS.dit Database Schema

The Active Directory database (parsed by `impacket/ese.py`) contains user objects with encrypted password attributes.

| Attribute | Purpose | Format |
|-----------|---------|--------|
| `unicodePwd` | NT password hash | Encrypted with PEK [impacket/examples/secretsdump.py:2300-2350]() |
| `dBCSPwd` | LM password hash | Encrypted with PEK [impacket/examples/secretsdump.py:2300-2350]() |
| `supplementalCredentials` | Kerberos keys | Encrypted supplemental data [impacket/examples/secretsdump.py:2400-2450]() |
| `ntPwdHistory` | Password history | Array of encrypted hashes |
| `pwdLastSet` | Password timestamp | Windows FILETIME |

Sources: [impacket/examples/secretsdump.py:1945-2002](), [impacket/ese.py:83-103]()

## Authentication and Transport

### Authentication Methods

The tools support multiple authentication mechanisms for accessing target systems via `SMBConnection` and `LDAPConnection`.

```mermaid
graph TB
    subgraph "Authentication_Methods"
        NTLM_Auth["NTLM Authentication<br/>Username/Password"]
        Hash_Auth["Pass-the-Hash<br/>LM:NT Hashes"]
        Kerberos_Auth["Kerberos Authentication<br/>TGT/Service Tickets"]
        AES_Auth["AES Key Authentication<br/>Kerberos AES Keys"]
    end
    
    subgraph "Protocol_Bindings"
        SMB_Binding["SMB Connection<br/>File Access"]
        RPC_Binding["RPC Connections<br/>Service Calls"]
        LDAP_Binding["LDAP Connection<br/>Directory Queries"]
    end
    
    subgraph "Transport_Security"
        Signing["SMB Signing<br/>Message Integrity"]
        Encryption["RPC Encryption<br/>PKT_PRIVACY"]
        SASL["LDAP SASL<br/>Security Layer"]
    end
    
    NTLM_Auth --> SMB_Binding
    Hash_Auth --> SMB_Binding
    Kerberos_Auth --> RPC_Binding
    AES_Auth --> LDAP_Binding
    
    SMB_Binding --> Signing
    RPC_Binding --> Encryption
    LDAP_Binding --> SASL
```

Sources: [examples/secretsdump.py:128-135](), [examples/secretsdump.py:157-173](), [impacket/examples/secretsdump.py:454-462]()

### Registry and File Utilities

- **winregistry.py**: Provides the `Registry` and `saveRegistryParser` classes for parsing offline registry hives [impacket/winregistry.py:166-202]().
- **samedit.py**: An example tool for offline editing of SAM databases [examples/samedit.py:1-50]().
- **ntfs-read.py**: A mini-shell for browsing NTFS volumes directly, useful for manual extraction of locked files [examples/ntfs-read.py:1-40]().

Sources: [impacket/winregistry.py:166-253](), [examples/ntfs-read.py:172-248]()

---

# Page: Kerberos Attack Tools

# Kerberos Attack Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/GetADUsers.py](examples/GetADUsers.py)
- [examples/GetNPUsers.py](examples/GetNPUsers.py)
- [examples/GetUserSPNs.py](examples/GetUserSPNs.py)
- [examples/badsuccessor.py](examples/badsuccessor.py)
- [examples/describeTicket.py](examples/describeTicket.py)
- [examples/findDelegation.py](examples/findDelegation.py)
- [examples/getPac.py](examples/getPac.py)
- [examples/getTGT.py](examples/getTGT.py)
- [examples/goldenPac.py](examples/goldenPac.py)
- [examples/karmaSMB.py](examples/karmaSMB.py)
- [examples/keylistattack.py](examples/keylistattack.py)
- [examples/raiseChild.py](examples/raiseChild.py)
- [examples/rdp_check.py](examples/rdp_check.py)
- [examples/regsecrets.py](examples/regsecrets.py)
- [examples/rpcmap.py](examples/rpcmap.py)
- [examples/secretsdump.py](examples/secretsdump.py)
- [examples/ticketConverter.py](examples/ticketConverter.py)
- [examples/ticketer.py](examples/ticketer.py)
- [impacket/crypto.py](impacket/crypto.py)
- [impacket/dcerpc/v5/drsuapi.py](impacket/dcerpc/v5/drsuapi.py)
- [impacket/examples/regsecrets.py](impacket/examples/regsecrets.py)
- [impacket/examples/rpcdatabase.py](impacket/examples/rpcdatabase.py)
- [impacket/examples/secretsdump.py](impacket/examples/secretsdump.py)
- [impacket/krb5/__init__.py](impacket/krb5/__init__.py)
- [impacket/krb5/asn1.py](impacket/krb5/asn1.py)
- [impacket/krb5/constants.py](impacket/krb5/constants.py)
- [impacket/krb5/crypto.py](impacket/krb5/crypto.py)
- [impacket/krb5/pac.py](impacket/krb5/pac.py)
- [impacket/krb5/types.py](impacket/krb5/types.py)

</details>



This section documents Kerberos-specific attack tools in Impacket, focusing on credential extraction techniques (RODC key list attacks), ticket manipulation (Golden/Silver tickets), domain privilege escalation, and ticket analysis.

## Overview and Architecture

Impacket provides a comprehensive suite of tools for Kerberos exploitation. These tools leverage the underlying `impacket.krb5` implementation to perform operations ranging from standard authentication to complex cryptographic forging of tickets and PAC structures.

### KERB-KEY-LIST-REQ Attack Flow

The `keylistattack.py` tool implements an attack against Read-Only Domain Controllers (RODCs) by sending `KERB-KEY-LIST-REQ` messages to retrieve Kerberos encryption keys without executing code on the target.

```mermaid
graph TD
    KeyListDump["KeyListDump.run()"] --> Enum{"Enumerate Users?"}
    Enum -->|Yes| GetAllDomainUsers["getAllDomainUsers()"]
    Enum -->|No| ProvidedTargets["User-Provided Targets"]
    GetAllDomainUsers --> TargetList["Target User List"]
    ProvidedTargets --> TargetList
    TargetList --> Loop["For Each User"]
    Loop --> CreatePartialTGT["KeyListSecrets.createPartialTGT()"]
    CreatePartialTGT --> GetFullTGT["KeyListSecrets.getFullTGT()"]
    GetFullTGT --> GetKey["KeyListSecrets.getKey()"]
    GetKey --> Output["Print NT Hash"]
    
    subgraph "impacket.examples.secretsdump"
        KeyListSecrets["KeyListSecrets Class"]
        CreatePartialTGT
        GetFullTGT
        GetKey
    end
```

Sources: [examples/keylistattack.py:49-130](), [impacket/examples/secretsdump.py:3068-3114]()

## Kerberos Ticket Manipulation Tools

### ticketer.py: Golden and Silver Tickets
`ticketer.py` creates TGT/TGS tickets from scratch or based on templates. It allows customization of parameters inside the `PAC_LOGON_INFO` structure, such as group SIDs and ExtraSids, to forge administrative access.

*   **Golden Tickets**: Forged TGTs encrypted with the `krbtgt` hash.
*   **Silver Tickets**: Forged TGSs for specific services encrypted with the service account hash.

The tool constructs a `PACTYPE` structure [impacket/krb5/pac.py:168-196]() and populates it with `KERB_VALIDATION_INFO` [impacket/krb5/pac.py:343-417]().

**Ticket Forgery Process**
```mermaid
graph TD
    Ticketer["TICKETER.run()"] --> PAC["createBasicValidationInfo()"]
    PAC --> SID["Add Group SIDs (513, 512, 520, etc.)"]
    SID --> PAC_Build["pac.PACTYPE()"]
    PAC_Build --> Sign["Sign PAC (Server & PrivSvr Checksums)"]
    Sign --> Encrypt["EncTicketPart Construction"]
    Encrypt --> ASN1["Encode as KRB_CRED / .ccache"]
```

Sources: [examples/ticketer.py:92-159](), [examples/ticketer.py:383-500]()

### goldenPac.py: MS14-068 Exploit
`goldenPac.py` exploits the MS14-068 vulnerability where a KDC incorrectly validates a PAC provided in a TGS-REQ. It forges a high-privilege PAC and requests a TGT/TGS to gain administrative access to the target.

*   **Logic**: It creates a forged PAC, wraps it in a `PA-PAC-FORREST` padata element, and sends it to the KDC [examples/goldenPac.py:58-60]().
*   **Execution**: After obtaining the forged ticket, it uses a `PSEXEC` implementation [examples/goldenPac.py:93-176]() to gain a shell.

Sources: [examples/goldenPac.py:13-35](), [examples/goldenPac.py:465-550]()

### raiseChild.py: Child-to-Forest Escalation
This script implements a child-domain to forest privilege escalation using Golden Tickets with `ExtraSids`.

1.  **Recon**: Finds the Forest FQDN and Enterprise Admin SID via `LSAT` [examples/raiseChild.py:98-101]().
2.  **Extraction**: Gets child domain `krbtgt` credentials via `DRSUAPI` [examples/raiseChild.py:105]().
3.  **Forgery**: Creates a Golden Ticket with the Forest's Enterprise Admin SID in the `ExtraSids` array [examples/raiseChild.py:102-104]().

Sources: [examples/raiseChild.py:13-43](), [examples/raiseChild.py:490-580]()

## Key Extraction and Analysis

### keylistattack.py Implementation
This tool implements the RODC key extraction attack. It requires the RODC's `krbtgt` account number and AES key.

**Key Components in `impacket/examples/secretsdump.py`**:
*   `createPartialTGT()`: Builds a TGT encrypted with the RODC key [impacket/examples/secretsdump.py:3116-3210]().
*   `getFullTGT()`: Sends a `TGS-REQ` with `PA-KERB-KEY-LIST-REQ` [impacket/examples/secretsdump.py:3212-3238]().
*   `getKey()`: Parses the `KERB-KEY-LIST-REP` and extracts the NT hash [impacket/examples/secretsdump.py:3240-3268]().

Sources: [examples/keylistattack.py:49-93](), [impacket/examples/secretsdump.py:3116-3268]()

### describeTicket.py: Ticket Analysis
`describeTicket.py` is a diagnostic tool for analyzing Kerberos tickets (`.ccache` or `.kirbi`). It parses the ASN.1 structures and the PAC.

**PAC Parsing Logic**:
The tool iterates through `PAC_INFO_BUFFER` entries and decodes them based on their type (e.g., `PAC_LOGON_INFO`, `PAC_UPN_DNS_INFO`).

| PAC Buffer Type | Code Entity |
| :--- | :--- |
| Logon Info | `PAC_LOGON_INFO` [impacket/krb5/pac.py:343]() |
| Client Info | `PAC_CLIENT_INFO_TYPE` [impacket/krb5/pac.py:236]() |
| Signature | `PAC_SIGNATURE_DATA` [impacket/krb5/pac.py:198]() |
| UPN/DNS Info | `UPN_DNS_INFO` [impacket/krb5/pac.py:532]() |

Sources: [examples/describeTicket.py:43-150](), [impacket/krb5/pac.py:168-240]()

### ticketConverter.py
A utility to convert Kerberos tickets between Kirbi (mimikatz) and ccache (Impacket/Linux) formats. It leverages `CCache` and `Ticket` classes in `impacket.krb5`.

Sources: [examples/ticketConverter.py:1-60]()

## Credential Manipulation Techniques

### Reconnaissance and Target Identification
*   **GetUserSPNs.py**: Performs "Kerberoasting" by finding user accounts with Service Principal Names (SPNs) and requesting TGS tickets for offline cracking [examples/GetUserSPNs.py:13-31]().
*   **GetNPUsers.py**: Performs "AS-REP Roasting" by identifying users with `UF_DONT_REQUIRE_PREAUTH` set and requesting TGTs to crack offline [examples/GetNPUsers.py:13-24]().
*   **findDelegation.py**: Scans for Unconstrained, Constrained, and Resource-Based Constrained Delegation [examples/findDelegation.py:13-40]().

**Kerberoasting Logic Flow**
```mermaid
graph LR
    Start["GetUserSPNs"] --> LDAP["LDAP Query: (servicePrincipalName=*)"]
    LDAP --> Filter["Filter: !(UserAccountControl:1.2.840.113556.1.4.803:=2)"]
    Filter --> Request["getKerberosTGS()"]
    Request --> Format["Output JtR/Hashcat Format"]
```

Sources: [examples/GetUserSPNs.py:123-158](), [examples/GetNPUsers.py:104-175]()

### Implementation Details: PAC Signature Verification
In `ticketer.py`, forging a ticket requires calculating valid checksums for the PAC. The `PAC_SERVER_CHECKSUM` and `PAC_PRIVSVR_CHECKSUM` must be calculated using the appropriate key and salt.

```python
# From ticketer.py: Logic for PAC Signing
serverChecksum = PAC_SIGNATURE_DATA()
serverChecksum['SignatureType'] = checksumType
# ... calculate signature over PAC data ...
```

Sources: [examples/ticketer.py:440-470](), [impacket/krb5/pac.py:198-218]()

---

# Page: Network Reconnaissance

# Network Reconnaissance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/DumpNTLMInfo.py](examples/DumpNTLMInfo.py)
- [examples/Get-GPPPassword.py](examples/Get-GPPPassword.py)
- [examples/GetADComputers.py](examples/GetADComputers.py)
- [examples/GetADUsers.py](examples/GetADUsers.py)
- [examples/GetLAPSPassword.py](examples/GetLAPSPassword.py)
- [examples/GetNPUsers.py](examples/GetNPUsers.py)
- [examples/GetUserSPNs.py](examples/GetUserSPNs.py)
- [examples/changepasswd.py](examples/changepasswd.py)
- [examples/dacledit.py](examples/dacledit.py)
- [examples/findDelegation.py](examples/findDelegation.py)
- [examples/getPac.py](examples/getPac.py)
- [examples/getTGT.py](examples/getTGT.py)
- [examples/owneredit.py](examples/owneredit.py)
- [examples/rbcd.py](examples/rbcd.py)
- [examples/rpcmap.py](examples/rpcmap.py)
- [impacket/Dot11Crypto.py](impacket/Dot11Crypto.py)
- [impacket/Dot11KeyManager.py](impacket/Dot11KeyManager.py)
- [impacket/dcerpc/v5/gkdi.py](impacket/dcerpc/v5/gkdi.py)
- [impacket/dpapi_ng.py](impacket/dpapi_ng.py)
- [impacket/examples/os_ident.py](impacket/examples/os_ident.py)
- [impacket/examples/rpcdatabase.py](impacket/examples/rpcdatabase.py)
- [impacket/examples/utils.py](impacket/examples/utils.py)
- [impacket/krb5/kpasswd.py](impacket/krb5/kpasswd.py)
- [impacket/msada_guids.py](impacket/msada_guids.py)
- [tests/dot11/test_WEPEncoder.py](tests/dot11/test_WEPEncoder.py)

</details>



## Purpose and Scope

This document covers Impacket's network reconnaissance capabilities, ranging from low-level OS fingerprinting to high-level Active Directory (AD) enumeration. Reconnaissance in Impacket is divided into two main categories:
1.  **Network Stack Analysis**: OS fingerprinting through TCP/IP stack probing using `os_ident.py`.
2.  **Active Directory Enumeration**: Gathering information about users, Service Principal Names (SPNs), delegation relationships, and group policy passwords using LDAP and Kerberos protocols.

Sources: [impacket/examples/os_ident.py:1-1731](), [examples/GetUserSPNs.py:1-32](), [examples/findDelegation.py:1-23]()

---

## Active Directory Enumeration Tools

Impacket provides a suite of tools for enumerating Active Directory environments. These tools primarily utilize LDAP for querying the directory and Kerberos for authentication and ticket-based attacks.

### User and SPN Discovery
- **`GetUserSPNs.py`**: Locates Service Principal Names associated with normal user accounts. This is the primary tool for the "Kerberoasting" attack. It queries LDAP for accounts with a non-null `servicePrincipalName` and can request TGS tickets in formats compatible with John the Ripper or Hashcat. [examples/GetUserSPNs.py:13-31]()
- **`GetNPUsers.py`**: Identifies users with the `UF_DONT_REQUIRE_PREAUTH` flag set. It requests a TGT for these users and outputs the AS-REP data for offline cracking (AS-REP Roasting). [examples/GetNPUsers.py:13-22]()
- **`GetADUsers.py`**: Gathers detailed information about domain users, including email addresses, last logon times, and password set dates via LDAP. [examples/GetADUsers.py:13-18]()

### Delegation and Rights Analysis
- **`findDelegation.py`**: Scans for Unconstrained, Constrained, and Resource-Based Constrained Delegation (RBCD) relationships. It parses `userAccountControl` flags and `msDS-AllowedToDelegateTo` attributes. [examples/findDelegation.py:13-18]()
- **`rbcd.py`**: Specifically handles the `msDS-AllowedToActOnBehalfOfOtherIdentity` property to configure or exploit Resource-Based Constrained Delegation. [examples/rbcd.py:12-14]()
- **`dacledit.py`**: A comprehensive tool for reading and managing Discretionary Access Control Lists (DACLs) of AD objects, allowing for the identification of misconfigured permissions. [examples/dacledit.py:12-14]()

### AD Enumeration Flow

```mermaid
graph TD
    subgraph "Authentication"
        LDAP_LOGIN["ldap_login()"]
        GET_TGT["getKerberosTGT()"]
    end

    subgraph "Discovery Tools"
        GUS["GetUserSPNs"]
        GNU["GetNPUsers"]
        GAU["GetADUsers"]
        FD["findDelegation"]
    end

    subgraph "Protocol Interactions"
        LDAP_CONN["LDAPConnection"]
        KRB_SEND["sendReceive()"]
    end

    GUS --> LDAP_LOGIN
    GNU --> GET_TGT
    GAU --> LDAP_LOGIN
    FD --> LDAP_LOGIN

    LDAP_LOGIN --> LDAP_CONN
    GET_TGT --> KRB_SEND

    LDAP_CONN -- "Search Filter" --> TARGET["Domain Controller"]
    KRB_SEND -- "AS-REQ / TGS-REQ" --> TARGET
```

**Diagram: Active Directory Enumeration Flow**

Sources: [impacket/examples/utils.py:114-116](), [examples/GetUserSPNs.py:114-152](), [examples/GetNPUsers.py:104-153](), [examples/findDelegation.py:112-146]()

---

## OS Fingerprinting Architecture

The OS fingerprinting system (`os_ident.py`) implements Nmap-style OS detection. It sends crafted probes and analyzes responses to identify the target's TCP/IP stack implementation.

```mermaid
graph TB
    subgraph "Orchestration"
        OSID["OS_ID<br/>(impacket.examples.os_ident)"]
        PCAP["Pcapy Interface"]
    end
    
    subgraph "Probes"
        BASE["os_id_test"]
        TCP["tcp_probe"]
        UDP["udp_closed_probe"]
        ICMP["icmp_request"]
    end
    
    subgraph "Analysis"
        SEQ["nmap2_seq_container"]
        TESTS["nmap2_tcp_tests"]
    end
    
    OSID --> PCAP
    OSID --> BASE
    BASE --> TCP
    BASE --> UDP
    BASE --> ICMP
    
    TCP --> SEQ
    TCP --> TESTS
```

**Diagram: OS Fingerprinting Component Mapping**

The `OS_ID` class manages the lifecycle of probes. Each probe inherits from `os_id_test` and implements `is_mine()` to correlate responses with original probes. [impacket/examples/os_ident.py:54-90](), [impacket/examples/os_ident.py:989-1063]()

### Probe Types and Analysis

| Probe Category | Target Attribute | Implementation Class |
| :--- | :--- | :--- |
| **TCP Sequence** | Predictability of ISNs | `nmap2_seq` [impacket/examples/os_ident.py:1217]() |
| **TCP Flags** | Flag handling (ECN, etc.) | `nmap2_ecn_probe` [impacket/examples/os_ident.py:417]() |
| **UDP/ICMP** | Error message generation | `nmap2_port_unreachable` [impacket/examples/os_ident.py:813]() |
| **ICMP Echo** | ICMP implementation quirks | `nmap2_icmp_echo_probe_1` [impacket/examples/os_ident.py:138]() |

Sources: [impacket/examples/os_ident.py:138-177](), [impacket/examples/os_ident.py:417-486](), [impacket/examples/os_ident.py:813-987](), [impacket/examples/os_ident.py:1217-1324]()

---

## TCP Sequence and IP ID Analysis

A critical part of fingerprinting is analyzing how the OS increments sequence numbers and IP IDs.

### Sequence Predictability
The `nmap2_seq_container` calculates the Index of Sequence Predictability (**SP**). It uses a custom Greatest Common Divisor (`my_gcd`) function to find patterns in sequence differences. [impacket/examples/os_ident.py:36-46](), [impacket/examples/os_ident.py:1326-1520]()

### IP ID Classification
The system classifies IP ID generation into several categories:
- `IPID_SEQ_ZERO`: All IDs are zero. [impacket/examples/os_ident.py:1415]()
- `IPID_SEQ_INCR`: Incremental IDs. [impacket/examples/os_ident.py:1419]()
- `IPID_SEQ_BROKEN_INCR`: Increments by 256 (byte-swapping bug). [impacket/examples/os_ident.py:1422]()
- `IPID_SEQ_RD`: Random IDs. [impacket/examples/os_ident.py:1437]()

Sources: [impacket/examples/os_ident.py:1415-1440]()

---

## Group Policy Password Extraction

Impacket includes reconnaissance tools to extract credentials stored in Group Policy Preferences (GPP).

- **`Get-GPPPassword.py`**: Searches for XML files (e.g., `Groups.xml`, `ScheduledTasks.xml`) on the SYSVOL share. It uses a hardcoded AES key (provided by Microsoft) to decrypt `cpassword` attributes. [examples/Get-GPPPassword.py:13-16](), [examples/Get-GPPPassword.py:57-85]()

### GPP Extraction Workflow

```mermaid
sequenceDiagram
    participant Tool as GetGPPasswords
    participant SMB as SMBConnection
    participant DC as Domain Controller (SYSVOL)

    Tool->>SMB: listPath(share='SYSVOL', path='*')
    SMB->>DC: SMB2_QUERY_DIRECTORY
    DC-->>SMB: File List
    loop For each XML file
        Tool->>SMB: openFile(filename)
        SMB->>DC: SMB2_CREATE
        Tool->>SMB: readFile()
        SMB->>DC: SMB2_READ
        DC-->>Tool: XML Content
        Tool->>Tool: decrypt_password(cpassword)
    end
```

**Diagram: GPP Password Extraction Workflow**

Sources: [examples/Get-GPPPassword.py:57-85](), [examples/Get-GPPPassword.py:87-149]()

---

## Summary of Key Reconnaissance Tools

| Tool | Primary Protocol | Purpose | Key Function/Class |
| :--- | :--- | :--- | :--- |
| `os_ident.py` | TCP/UDP/ICMP | OS Fingerprinting | `OS_ID` [impacket/examples/os_ident.py:989]() |
| `GetUserSPNs.py` | LDAP/Kerberos | Kerberoasting | `GetUserSPNs.run()` [examples/GetUserSPNs.py:228]() |
| `GetNPUsers.py` | LDAP/Kerberos | AS-REP Roasting | `GetUserNoPreAuth.getTGT()` [examples/GetNPUsers.py:104]() |
| `findDelegation.py` | LDAP | Find Delegations | `FindDelegation.run()` [examples/findDelegation.py:112]() |
| `Get-GPPPassword.py` | SMB | Decrypt GPP Passwords | `GetGPPasswords.parse()` [examples/Get-GPPPassword.py:151]() |
| `rpcmap.py` | MSRPC | Map RPC Interfaces | `RPCMap.do()` [examples/rpcmap.py:122]() |

Sources: [impacket/examples/os_ident.py:989](), [examples/GetUserSPNs.py:228](), [examples/GetNPUsers.py:104](), [examples/findDelegation.py:112](), [examples/Get-GPPPassword.py:151](), [examples/rpcmap.py:122]()

---

# Page: Client Tools

# Client Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/lookupsid.py](examples/lookupsid.py)
- [examples/mssqlclient.py](examples/mssqlclient.py)
- [examples/netview.py](examples/netview.py)
- [examples/psexec.py](examples/psexec.py)
- [examples/rpcdump.py](examples/rpcdump.py)
- [examples/samrdump.py](examples/samrdump.py)
- [examples/services.py](examples/services.py)
- [examples/smbclient.py](examples/smbclient.py)
- [examples/smbexec.py](examples/smbexec.py)
- [examples/wmipersist.py](examples/wmipersist.py)
- [impacket/examples/ntlmrelayx/clients/mssqlrelayclient.py](impacket/examples/ntlmrelayx/clients/mssqlrelayclient.py)
- [impacket/tds.py](impacket/tds.py)

</details>



This section documents Impacket's client-side administrative and diagnostic tools for interacting with Windows network services. These command-line utilities provide practical implementations for SMB file operations, remote command execution, service management, database interaction, and network reconnaissance. The tools serve dual purposes: as operational utilities for system administration and penetration testing, and as reference implementations demonstrating protocol usage patterns.

Client tools are organized into four functional categories, each detailed in its own subsection:
- **SMB Client Tools** ([SMB Client Tools](#5.1)): Interactive file operations and SMB connection management via `smbclient.py`.
- **Remote Execution Tools** ([Remote Execution Tools](#5.2)): Command execution via service creation, named pipes, and WMI (e.g., `psexec.py`, `smbexec.py`, `wmiexec.py`).
- **Enumeration Tools** ([Enumeration Tools](#5.3)): Information gathering through RPC protocol services (e.g., `samrdump.py`, `rpcdump.py`, `lookupsid.py`).
- **MSSQL Client Tools** ([MSSQL Client Tools](#5.4)): Interaction with Microsoft SQL Servers using the TDS protocol via `mssqlclient.py`.

For offensive security frameworks built on these protocols, see [Attack Tools and Techniques](#4). For server-side protocol implementations, see [Server Implementations](#6).

## Client Tool Architecture

Client tools follow a three-layer architecture: command-line scripts instantiate implementation classes that utilize protocol client libraries. This separation enables code reuse across tools while maintaining consistent user interfaces.

### Layered Architecture: Scripts to Protocol Libraries

```mermaid
graph TB
    subgraph CLI["Command-Line Scripts (examples/)"]
        smbclient["smbclient.py"]
        smbexec["smbexec.py"]  
        psexec["psexec.py"]
        services["services.py"]
        samrdump["samrdump.py"]
        rpcdump["rpcdump.py"]
        lookupsid["lookupsid.py"]
        netview["netview.py"]
        mssqlclient["mssqlclient.py"]
    end
    
    subgraph IMPL["Implementation Classes"]
        MiniImpacketShell["MiniImpacketShell"]
        CMDEXEC["CMDEXEC"]
        PSEXEC["PSEXEC"]
        SVCCTL["SVCCTL"]
        SAMRDump["SAMRDump"]
        RPCDump["RPCDump"]
        LSALookupSid["LSALookupSid"]
        USERENUM["USERENUM"]
        SQLSHELL["SQLSHELL"]
    end
    
    subgraph PROTO["Protocol Client Libraries"]
        SMBConnection["SMBConnection<br/>(smbconnection.py)"]
        DCERPCTransport["DCERPCTransportFactory<br/>(transport.py)"]
        MSSQL["MSSQL<br/>(tds.py)"]
        scmr["scmr.py<br/>(MSRPC_UUID_SCMR)"]
        samr["samr.py<br/>(MSRPC_UUID_SAMR)"]
        srvs["srvs.py/wkst.py<br/>(MSRPC_UUID_SRVS/WKST)"]
        lsat["lsat.py/lsad.py<br/>(MSRPC_UUID_LSAT)"]
        epm["epm.py<br/>(hept_lookup)"]
    end
    
    smbclient --> MiniImpacketShell
    smbexec --> CMDEXEC
    psexec --> PSEXEC
    services --> SVCCTL
    samrdump --> SAMRDump
    rpcdump --> RPCDump
    lookupsid --> LSALookupSid
    netview --> USERENUM
    mssqlclient --> SQLSHELL
    
    MiniImpacketShell --> SMBConnection
    SQLSHELL --> MSSQL
    
    CMDEXEC --> DCERPCTransport
    CMDEXEC --> scmr
    
    PSEXEC --> DCERPCTransport
    PSEXEC --> scmr
    
    SVCCTL --> DCERPCTransport
    SVCCTL --> scmr
    
    SAMRDump --> DCERPCTransport
    SAMRDump --> samr
    
    RPCDump --> DCERPCTransport
    RPCDump --> epm
    
    LSALookupSid --> DCERPCTransport
    LSALookupSid --> lsat
    
    USERENUM --> DCERPCTransport
    USERENUM --> srvs
```

**Protocol Transport Abstraction**: Tools use `DCERPCTransportFactory` [impacket/dcerpc/v5/transport.py]() to create transports from string bindings (e.g., `ncacn_np:%s[\pipe\samr]`), abstracting whether communication occurs over TCP, SMB named pipes, or HTTP RPC Proxy. The factory pattern enables consistent authentication and connection management across all RPC-based tools.

Sources: [examples/smbclient.py:29-101](), [examples/smbexec.py:118-161](), [examples/psexec.py:67-100](), [examples/services.py:40-70](), [examples/samrdump.py:41-87](), [examples/rpcdump.py:38-93](), [examples/lookupsid.py:38-74](), [examples/netview.py:113-144](), [examples/mssqlclient.py:93-118]()

## Authentication Methods

All client tools support multiple authentication methods through a standardized credential processing flow. The `parse_target()` utility function extracts credentials from the target specification string, and tools apply these credentials to both SMB and DCE/RPC transports.

### Credential Processing and Application Flow

```mermaid
graph LR
    subgraph INPUT["Command-Line Input"]
        target["target parameter<br/>[[domain/]user[:pass]@]host"]
        hashes["-hashes LMHASH:NTHASH"]
        aesKey["-aesKey hex"]
        kflag["-k (Kerberos)"]
    end
    
    subgraph PARSE["Credential Extraction"]
        parse_target["parse_target(target)<br/>returns domain, username,<br/>password, address"]
        split_hashes["Split hashes into<br/>lmhash, nthash"]
    end
    
    subgraph APPLY["Credential Application"]
        set_credentials["rpctransport.set_credentials(<br/>username, password, domain,<br/>lmhash, nthash, aesKey)"]
        set_kerberos["rpctransport.set_kerberos(<br/>doKerberos, kdcHost)"]
        smb_login["smbClient.login() or<br/>smbClient.kerberosLogin()"]
        mssql_login["ms_sql.login() or<br/>ms_sql.kerberosLogin()"]
    end
    
    subgraph AUTH["Authentication Methods"]
        ntlm["NTLM Authentication<br/>(username + password or hashes)"]
        kerb["Kerberos Authentication<br/>(password, aesKey, or ccache)"]
    end
    
    target --> parse_target
    hashes --> split_hashes
    aesKey --> set_credentials
    kflag --> set_kerberos
    
    parse_target --> set_credentials
    split_hashes --> set_credentials
    set_credentials --> ntlm
    set_kerberos --> kerb
    
    ntlm --> smb_login
    kerb --> smb_login
    ntlm --> mssql_login
    kerb --> mssql_login
```

**Pass-the-Hash Support**: When `-hashes` is provided, tools split the `LMHASH:NTHASH` format and authenticate using hash values directly without requiring the plaintext password. This is implemented through methods like `SMBConnection.login()` [impacket/smbconnection.py]() or `MSSQL.login()` [impacket/tds.py:1044-1100]() accepting hash parameters.

**Kerberos Integration**: The `-k` flag enables Kerberos authentication. If `-aesKey` is provided, it's used for encryption. Otherwise, tools attempt to read tickets from the credential cache (CCACHE). The `-dc-ip` parameter specifies the KDC for ticket requests.

Sources: [examples/smbclient.py:73-99](), [examples/services.py:58-70](), [examples/samrdump.py:65-84](), [examples/psexec.py:89-99](), [examples/lookupsid.py:63-74](), [examples/mssqlclient.py:96-101]()

## Tool Inventory

Client tools are categorized by their primary function. Each tool implements a main class that encapsulates the core functionality and connects to specific RPC interfaces, SMB services, or database protocols.

### Tool Classification and Protocol Usage

| Category | Tool Script | Implementation Class | Primary Protocols | Subsection |
|----------|-------------|---------------------|-------------------|------------|
| **SMB Operations** | `smbclient.py` | `MiniImpacketShell` | `SMBConnection` (SMB2/SMB3) | [SMB Client Tools](#5.1) |
| **Remote Execution** | `smbexec.py` | `CMDEXEC` | DCE/RPC (`SCMR`), SMB shares | [Remote Execution Tools](#5.2) |
| **Remote Execution** | `psexec.py` | `PSEXEC` | DCE/RPC (`SCMR`), Named pipes | [Remote Execution Tools](#5.2) |
| **Persistence** | `wmipersist.py` | `WMIPERSISTENCE` | DCOM/WMI | [Remote Execution Tools](#5.2) |
| **Service Management** | `services.py` | `SVCCTL` | DCE/RPC (`SCMR`) | [Remote Execution Tools](#5.2) |
| **User Enumeration** | `samrdump.py` | `SAMRDump` | DCE/RPC (`SAMR`) | [Enumeration Tools](#5.3) |
| **Endpoint Discovery** | `rpcdump.py` | `RPCDump` | DCE/RPC (`EPM`) | [Enumeration Tools](#5.3) |
| **SID Enumeration** | `lookupsid.py` | `LSALookupSid` | DCE/RPC (`LSAT`/`LSAD`) | [Enumeration Tools](#5.3) |
| **Session Monitoring** | `netview.py` | `USERENUM` | DCE/RPC (`SRVS`/`WKST`) | [Enumeration Tools](#5.3) |
| **MSSQL Interaction** | `mssqlclient.py` | `SQLSHELL` | TDS ([MS-TDS]) | [MSSQL Client Tools](#5.4) |

**RPC Protocol Interfaces**: Tools using DCE/RPC connect to Windows RPC services through well-known named pipes. For example, `services.py` uses the string binding `ncacn_np:%s[\pipe\svcctl]` to connect to the Service Control Manager (`SCMR`) interface [examples/services.py:60-60]().

**Database Protocols**: `mssqlclient.py` utilizes the `tds.py` implementation of the Tabular Data Stream (TDS) protocol [impacket/tds.py:12-12](). It supports both standard SQL authentication and Windows Authentication (via NTLM or Kerberos).

Sources: [examples/smbclient.py:95-101](), [examples/smbexec.py:143-161](), [examples/psexec.py:89-100](), [examples/services.py:60-70](), [examples/samrdump.py:74-84](), [examples/rpcdump.py:68-70](), [examples/lookupsid.py:63-74](), [examples/netview.py:280-312](), [examples/mssqlclient.py:93-118]()

## Common Implementation Patterns

### Argument Processing
All tools use consistent command-line argument patterns with standardized authentication and connection groups via `argparse`.

Sources: [examples/smbclient.py:35-63](), [examples/services.py:258-324](), [examples/samrdump.py:205-231](), [examples/mssqlclient.py:35-68]()

### Error Handling
Tools implement consistent error handling for authentication failures, network issues, and RPC exceptions, often checking for specific status codes like `STATUS_MORE_ENTRIES` [examples/samrdump.py:168-172]() or `STATUS_ACCESS_DENIED`.

Sources: [examples/netview.py:240-270](), [examples/smbexec.py:165-173](), [examples/psexec.py:213-223](), [impacket/tds.py:112-113]()

### Transport and Session Management
Tools utilize factory patterns or dedicated connection classes to manage sessions. For example, `mssqlclient.py` uses the `tds.MSSQL` class to manage the socket and protocol state machine [examples/mssqlclient.py:93-94]().

Sources: [examples/services.py:60-69](), [examples/samrdump.py:74-84](), [examples/lookupsid.py:63-74](), [impacket/tds.py:596-620]()

---

# Page: SMB Client Tools

# SMB Client Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/psexec.py](examples/psexec.py)
- [examples/smbclient.py](examples/smbclient.py)
- [examples/smbexec.py](examples/smbexec.py)
- [examples/wmipersist.py](examples/wmipersist.py)
- [impacket/acl.py](impacket/acl.py)
- [impacket/examples/ldap_shell.py](impacket/examples/ldap_shell.py)
- [impacket/examples/ntlmrelayx/attacks/ldapattack.py](impacket/examples/ntlmrelayx/attacks/ldapattack.py)
- [impacket/examples/ntlmrelayx/utils/shadow_credentials.py](impacket/examples/ntlmrelayx/utils/shadow_credentials.py)
- [impacket/examples/smbclient.py](impacket/examples/smbclient.py)
- [impacket/ldap/ldaptypes.py](impacket/ldap/ldaptypes.py)
- [requirements.txt](requirements.txt)
- [tests/SMB_RPC/test_acl.py](tests/SMB_RPC/test_acl.py)

</details>



## Overview

This page documents the SMB client tools for interactive file system access and management. The primary tool is `smbclient.py`, which provides a mini-shell interface for browsing shares, transferring files, and executing basic operations on remote SMB servers. It also covers the underlying `MiniImpacketShell` and the `impacket/acl.py` module for managing NTFS security descriptors.

## Purpose and Architecture

The `smbclient.py` tool provides an interactive command-line interface similar to the traditional `smbclient` utility, allowing users to authenticate to Windows systems and perform file operations over SMB. It serves as a lightweight client for manual exploration and file transfer tasks.

### Tool Architecture

```mermaid
graph TB
    User["User"]
    CLI["smbclient.py<br/>Main Entry Point"]
    ArgParser["ArgumentParser<br/>Command-line Processing"]
    TargetParser["parse_target()<br/>Credential Parsing"]
    
    SMBConn["SMBConnection<br/>impacket.smbconnection"]
    Shell["MiniImpacketShell<br/>impacket/examples/smbclient.py"]
    ACL["SMBFileACL<br/>impacket/acl.py"]
    
    Auth["Authentication Layer"]
    NTLMAuth["login()<br/>NTLM Authentication"]
    KerbAuth["kerberosLogin()<br/>Kerberos Authentication"]
    
    SMBProto["SMB Protocol<br/>smb.py, smb3.py"]
    
    User --> CLI
    CLI --> ArgParser
    CLI --> TargetParser
    
    ArgParser --> SMBConn
    TargetParser --> SMBConn
    
    SMBConn --> Auth
    Auth --> NTLMAuth
    Auth --> KerbAuth
    
    SMBConn --> Shell
    Shell --> SMBProto
    Shell --> ACL
    
    NTLMAuth --> SMBProto
    KerbAuth --> SMBProto
```

**Sources:** [examples/smbclient.py:33-126](), [impacket/examples/smbclient.py:41-67]()

### Component Responsibilities

| Component | Purpose | Key Methods/Classes |
|-----------|---------|-------------|
| `smbclient.py` | CLI entry point, argument parsing, connection initialization | `main()` |
| `SMBConnection` | Core SMB protocol facade, connection management | `login()`, `kerberosLogin()`, `connectTree()` |
| `MiniImpacketShell` | Interactive shell interface (cmd.Cmd) | `do_ls()`, `do_put()`, `do_get()`, `do_acl()` |
| `SMBFileACL` | Logic for viewing and modifying NTFS permissions | `get_permissions()`, `set_permissions()` |

**Sources:** [examples/smbclient.py:1-127](), [impacket/examples/smbclient.py:41-67](), [impacket/acl.py:233-245]()

## MiniImpacketShell Implementation

The `MiniImpacketShell` class extends Python's `cmd.Cmd` to provide an interactive environment. It maintains the state of the current SMB connection, including the Tree ID (`tid`) and current working directory (`pwd`).

### Key Shell Commands and Data Flow

The shell translates high-level commands into SMB protocol operations via the `SMBConnection` object.

| Command | Function | Implementation Details |
|---------|----------|------------------------|
| `shares` | `do_shares` | Uses `srvs.hNetrShareEnum` via DCE/RPC or SMB enumeration [impacket/examples/smbclient.py:232-248]() |
| `use` | `do_use` | Calls `self.smb.connectTree(share)` and updates `self.tid` [impacket/examples/smbclient.py:255-275]() |
| `ls` | `do_ls` | Calls `self.smb.listPath` with current `tid` and `pwd` [impacket/examples/smbclient.py:321-365]() |
| `put` | `do_put` | Opens local file and calls `self.smb.putFile` [impacket/examples/smbclient.py:535-555]() |
| `get` | `do_get` | Calls `self.smb.getFile` and writes to local disk [impacket/examples/smbclient.py:557-585]() |
| `acl` | `do_acl` | Instantiates `SMBFileACL` to query or modify security descriptors [impacket/examples/smbclient.py:686-724]() |

**Sources:** [impacket/examples/smbclient.py:41-730]()

### Shell Redirection (TcpShell)
In scenarios like `ntlmrelayx.py`, the shell can be redirected to a TCP socket by passing a `tcpShell` parameter to the constructor. This redirects `stdin`, `stdout`, and `stderr` to the socket [impacket/examples/smbclient.py:46-52]().

## SMB File ACL Management

The `impacket/acl.py` module provides the `SMBFileACL` class for managing NTFS permissions over SMB. It uses both SMB file operations and DCE/RPC (LSAT/LSAD) for name-to-SID resolution.

### ACL Data Structures

| Class | Description | Fields |
|-------|-------------|--------|
| `FileNTUser` | Represents the DACL header | `Revision`, `Size`, `NumACEs` [impacket/acl.py:57-63]() |
| `FileNTACE` | Represents an Access Control Entry | `Type`, `NTACE_Flags`, `SpecificRights`, `SID` [impacket/acl.py:116-126]() |
| `ACL_SID` | Represents a Security Identifier | `Revision`, `Authority`, `Subauthorities` [impacket/acl.py:67-73]() |

**Sources:** [impacket/acl.py:57-126]()

### Permission Resolution Flow

When a user executes an `acl` command in the shell (e.g., `acl file.txt grant Administrator R`), the following flow occurs:

```mermaid
sequenceDiagram
    participant Shell as MiniImpacketShell
    participant ACLM as SMBFileACL
    participant LSA as LSAT/LSAD (RPC)
    participant SMB as SMBConnection

    Shell->>ACLM: set_permissions(share, path, user, perms, action)
    ACLM->>SMB: openFile(path)
    ACLM->>LSA: name_to_sid(user)
    LSA-->>ACLM: Returns SID bytes
    ACLM->>SMB: queryInfo(FileSecurityInformation)
    SMB-->>ACLM: Returns Security Descriptor Blob
    ACLM->>ACLM: insert_permission(ExistingSD, NewACE)
    ACLM->>SMB: setInfo(NewSD)
    ACLM->>SMB: closeFile()
```

**Sources:** [impacket/acl.py:233-550](), [impacket/examples/smbclient.py:686-724]()

### Supported Permissions
The module defines common Windows permission masks in the `SUPPORTED_PERMISSIONS` dictionary [impacket/acl.py:47-53]():
- `R` (Read): `0x00120089`
- `W` (Write): `0x00100116`
- `D` (Delete): `0x00110000`
- `X` (Execute): `0x00000020`
- `F` (Full Control): `0x001F01FF`

## Authentication Flows

`smbclient.py` supports multiple authentication mechanisms handled by the `SMBConnection` facade.

### NTLM Handshake
Standard NTLM authentication is performed via `smbClient.login()`.
- **Flow**: NEGOTIATE -> CHALLENGE -> AUTHENTICATE.
- **Implementation**: [examples/smbclient.py:99]() calls `login(username, password, domain, lmhash, nthash)`.

### Kerberos Authentication
Kerberos is triggered by the `-k` flag and handled via `smbClient.kerberosLogin()`.
- **Flow**: AS-REQ (TGT) -> TGS-REQ (Service Ticket) -> AP-REQ (Session Setup).
- **Parameters**: Requires `dc-ip` if the domain cannot be resolved via DNS [examples/smbclient.py:97]().

### Pass-the-Hash
If `-hashes` is provided, the tool splits the input into `lmhash` and `nthash` [examples/smbclient.py:88-92](). These are passed directly to the login methods, bypassing the need for a cleartext password.

## Command-Line Interface Reference

### Connection and Authentication Arguments

| Argument | Description |
|----------|-------------|
| `target` | `[[domain/]username[:password]@]<targetName or address>` [examples/smbclient.py:37]() |
| `-hashes` | `LMHASH:NTHASH` for Pass-the-Hash [examples/smbclient.py:45]() |
| `-k` | Use Kerberos authentication [examples/smbclient.py:47]() |
| `-aesKey` | AES key for Kerberos (128/256 bits) [examples/smbclient.py:51]() |
| `-dc-ip` | IP of the Domain Controller [examples/smbclient.py:56]() |
| `-target-ip` | IP of the target machine (overrides NetBIOS name) [examples/smbclient.py:59]() |

**Sources:** [examples/smbclient.py:35-69]()

### Interactive Shell Commands

The shell provides a variety of commands for remote file management [impacket/examples/smbclient.py:103-135]():
- `shares`: List available shares.
- `use {share}`: Connect to a share.
- `cd {path}` / `pwd`: Directory navigation.
- `ls {wildcard}`: List files.
- `get {file}` / `put {file}`: File transfer.
- `cat {file}`: Display file content.
- `mkdir` / `rmdir` / `rm`: File/Directory manipulation.
- `mount` / `umount`: Create/remove mount points (requires admin).
- `acl {file, action, perms, user}`: Manage NTFS ACLs.

**Sources:** [impacket/examples/smbclient.py:103-135]()

## Usage Patterns

### File Transfer with ACL Verification
A common workflow involves uploading a file and then verifying or modifying its permissions:
1. `use C$`
2. `put payload.exe`
3. `acl payload.exe display`
4. `acl payload.exe grant "Domain Users" R`

### Batch Command Execution
Commands can be executed from a file using the `-inputfile` argument. The shell processes each line sequentially, skipping lines starting with `#` [examples/smbclient.py:108-117]().

```bash
# commands.txt
use C$
ls
get config.ini
exit
```
Execution: `python smbclient.py -inputfile commands.txt admin@192.168.1.10`

**Sources:** [examples/smbclient.py:108-117]()

---

# Page: Remote Execution Tools

# Remote Execution Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/atexec.py](examples/atexec.py)
- [examples/dcomexec.py](examples/dcomexec.py)
- [examples/psexec.py](examples/psexec.py)
- [examples/smbclient.py](examples/smbclient.py)
- [examples/smbexec.py](examples/smbexec.py)
- [examples/wmiexec.py](examples/wmiexec.py)
- [examples/wmipersist.py](examples/wmipersist.py)
- [impacket/dcerpc/v5/atsvc.py](impacket/dcerpc/v5/atsvc.py)
- [impacket/dcerpc/v5/sasec.py](impacket/dcerpc/v5/sasec.py)
- [impacket/dcerpc/v5/tsch.py](impacket/dcerpc/v5/tsch.py)
- [impacket/examples/__init__.py](impacket/examples/__init__.py)
- [impacket/examples/remcomsvc.py](impacket/examples/remcomsvc.py)
- [impacket/examples/serviceinstall.py](impacket/examples/serviceinstall.py)

</details>



This document covers Impacket's remote execution utilities that enable command execution on remote Windows systems through service manipulation, WMI, DCOM, and the Task Scheduler. These tools provide semi-interactive shells for remote administration and security testing.

## Overview

Impacket provides multiple remote execution methods, each leveraging different Windows management protocols and interfaces.

```mermaid
graph TB
    subgraph "Execution Tools"
        SMBEXEC["smbexec.py<br/>Service-Based"]
        PSEXEC["psexec.py<br/>RemComSvc/Pipes"]
        WMIEXEC["wmiexec.py<br/>WMI Win32_Process"]
        ATEXEC["atexec.py<br/>Task Scheduler"]
        DCOMEXEC["dcomexec.py<br/>DCOM Objects"]
    end
    
    subgraph "Core Protocols"
        SCMR["SCMR Protocol<br/>(Services)"]
        WMI["WMI/DCOM<br/>(Management)"]
        TSCH["TSCH Protocol<br/>(Scheduler)"]
        SMB["SMB Protocol<br/>(Files/Pipes)"]
    end
    
    subgraph "Target Components"
        SCM["Service Control Manager"]
        WMI_PROV["WMI Provider"]
        TASK_SCHED["Task Scheduler"]
        ADMIN_SHARE["ADMIN$ / C$ Shares"]
    end
    
    SMBEXEC --> SCMR
    PSEXEC --> SCMR
    PSEXEC --> SMB
    WMIEXEC --> WMI
    WMIEXEC --> SMB
    ATEXEC --> TSCH
    ATEXEC --> SMB
    DCOMEXEC --> WMI
    
    SCMR --> SCM
    WMI --> WMI_PROV
    TSCH --> TASK_SCHED
    SMB --> ADMIN_SHARE
```

**Tool Comparison Matrix:**

| Tool | Primary Protocol | Interaction | Output Method | Requirements |
|------|------------------|-------------|---------------|--------------|
| `smbexec.py` | RPC (SCMR) | Semi-interactive | File redirect via SMB | Admin rights, SCM access |
| `psexec.py` | RPC + SMB Pipes | Fully interactive | Named Pipes | Admin rights, SCM + SMB |
| `wmiexec.py` | DCOM/WMI | Semi-interactive | File redirect via SMB | Admin rights, DCOM ports |
| `atexec.py` | RPC (TSCH) | Semi-interactive | File redirect via SMB | Admin rights, Task Scheduler |
| `dcomexec.py` | DCOM | Semi-interactive | File redirect via SMB | Admin rights, DCOM ports |

Sources: [examples/smbexec.py:13-21](), [examples/psexec.py:13-20](), [examples/wmiexec.py:13-18](), [examples/atexec.py:13-16](), [examples/dcomexec.py:13-21]()

## Service-Based Execution (smbexec.py)

The `CMDEXEC` class provides remote execution by creating temporary Windows services for each command. It does not require a persistent service binary on the target.

### Core Architecture

**Architecture: smbexec.py Execution Flow**

```mermaid
graph TD
    CMDEXEC["CMDEXEC class<br/>[examples/smbexec.py:118]"]
    SCM_RPC["SCMR Interface<br/>ncacn_np:\\pipe\\svcctl"]
    REMOTE_SHELL["RemoteShell<br/>[examples/smbexec.py:175]"]
    SMB_SERVER["SMBServer Thread<br/>[examples/smbexec.py:64]"]
    
    CMDEXEC --> SCM_RPC
    CMDEXEC --> REMOTE_SHELL
    CMDEXEC --> SMB_SERVER
    
    subgraph "Execution Cycle"
        SVC_CREATE["hRCreateServiceW"]
        SVC_START["hRStartServiceW"]
        SVC_DEL["hRDeleteService"]
    end
    
    REMOTE_SHELL --> SVC_CREATE
    SVC_CREATE --> SVC_START
    SVC_START --> SVC_DEL
```

### Key Components
- **CMDEXEC Class**: Orchestrates the connection and shell loop [examples/smbexec.py:118-174]().
- **SMBServer**: An optional local SMB server started when the target has no writable shares (SERVER mode) [examples/smbexec.py:64-117]().
- **RemoteShell**: Handles command construction, typically wrapping commands in `%COMSPEC% /Q /c` and redirecting output to a temporary file on a share [examples/smbexec.py:279-305]().

Sources: [examples/smbexec.py:64-316]()

## RemComSvc Execution (psexec.py)

The `PSEXEC` class mimics Sysinternals PsExec by uploading the `RemComSvc` binary and communicating via named pipes.

### Named Pipe Communication
`psexec.py` uses three distinct pipes for I/O:
1. `RemCom_stdin`: Sends input to the remote process [examples/psexec.py:62]().
2. `RemCom_stdout`: Receives standard output [examples/psexec.py:61]().
3. `RemCom_stderr`: Receives standard error [examples/psexec.py:63]().

**Sequence: psexec.py Pipe Initialization**

```mermaid
sequenceDiagram
    participant P as PSEXEC Class
    participant S as ServiceInstall
    participant T as Target SCM
    participant B as RemComSvc Binary
    
    P->>S: install()
    S->>T: Upload RemComSvc to ADMIN$
    S->>T: hRCreateServiceW()
    S->>T: hRStartServiceW()
    P->>T: Open Named Pipes (stdin/out/err)
    P->>B: Send RemComMessage via Control Pipe
```

### RemCom Structures
The tool uses `RemComMessage` to define the execution environment:
- `Command`: The executable and arguments [examples/psexec.py:47]().
- `WorkingDir`: The remote working directory [examples/psexec.py:48]().

Sources: [examples/psexec.py:45-120](), [impacket/examples/serviceinstall.py:30-162]()

## WMI-Based Execution (wmiexec.py)

`wmiexec.py` leverages the `Win32_Process` WMI class to execute commands. It is often preferred over `smbexec` because it does not create a service, reducing event log noise.

### Implementation Details
- **Interface**: Uses `IWbemServices` via DCOM [examples/wmiexec.py:97]().
- **Method**: Calls `GetObject('Win32_Process')` and uses the `Create` method [examples/wmiexec.py:100-102]().
- **Output**: Similar to `smbexec`, it redirects command output to a file on a share (default `ADMIN$`) and retrieves it via SMB [examples/wmiexec.py:127-142]().

Sources: [examples/wmiexec.py:51-122]()

## Task Scheduler Execution (atexec.py)

`atexec.py` executes commands by registering and immediately running a scheduled task via the `TSCH` (Task Scheduler Service) RPC interface.

### TSCH Workflow
1. **Register Task**: Calls `hSchRpcRegisterTask` with an XML task definition [examples/atexec.py:173]().
2. **Run Task**: Calls `hSchRpcRun` [examples/atexec.py:180]().
3. **Retrieve Output**: Reads the output file from the `Temp` directory via SMB [examples/atexec.py:203-216]().
4. **Cleanup**: Deletes the task using `hSchRpcDelete` [examples/atexec.py:242]().

Sources: [examples/atexec.py:45-247](), [impacket/dcerpc/v5/tsch.py:33-230]()

## DCOM Execution (dcomexec.py)

`dcomexec.py` provides lateral movement by instantiating specific DCOM objects known to allow command execution.

### Supported Objects
- **MMC20.Application**: `49B2791A-B1AE-4C90-9B8E-E860BA07F889` [examples/dcomexec.py:16]().
- **ShellWindows**: `9BA05972-F6A8-11CF-A442-00A0C90A8F39` [examples/dcomexec.py:17]().
- **ShellBrowserWindow**: `C08AFD90-F2A1-11D1-8455-00A0C91F3880` [examples/dcomexec.py:18]().

### Data Flow
The tool uses `IDispatch` to invoke methods on these objects (e.g., `ShellExecute`) [examples/dcomexec.py:52-53]().

Sources: [examples/dcomexec.py:67-157]()

## WMI Persistence (wmipersist.py)

Unlike the execution tools above, `wmipersist.py` creates permanent WMI Event Consumers and Filters to execute VBScript payloads based on triggers (e.g., a process starting or a timer) [examples/wmipersist.py:13-16]().

### WMI Objects Created
- **ActiveScriptEventConsumer**: Holds the VBScript payload [examples/wmipersist.py:116-123]().
- **__EventFilter**: Defines the WQL trigger (e.g., `Win32_Process` creation) [examples/wmipersist.py:126-134]().
- **__FilterToConsumerBinding**: Links the filter to the consumer [examples/wmipersist.py:155-160]().

Sources: [examples/wmipersist.py:66-160]()

## Service Management (serviceinstall.py)

The `ServiceInstall` helper class is a shared component used by `psexec.py` and `ntlmrelayx.py` to manage the remote service lifecycle.

### Key Functions
- `getShares()`: Enumerates remote shares via `srvsvc` [impacket/examples/serviceinstall.py:62-77]().
- `findWritableShare()`: Identifies a share where the user has write permissions [impacket/examples/serviceinstall.py:141-162]().
- `createService()`: Uses `scmr` to create the service on the target [impacket/examples/serviceinstall.py:80-106]().
- `copy_file()`: Uploads the service binary to the target share [impacket/examples/serviceinstall.py:124-139]().

Sources: [impacket/examples/serviceinstall.py:30-177]()

---

# Page: Enumeration Tools

# Enumeration Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/GetADUsers.py](examples/GetADUsers.py)
- [examples/GetNPUsers.py](examples/GetNPUsers.py)
- [examples/GetUserSPNs.py](examples/GetUserSPNs.py)
- [examples/findDelegation.py](examples/findDelegation.py)
- [examples/getPac.py](examples/getPac.py)
- [examples/getTGT.py](examples/getTGT.py)
- [examples/lookupsid.py](examples/lookupsid.py)
- [examples/netview.py](examples/netview.py)
- [examples/rpcdump.py](examples/rpcdump.py)
- [examples/rpcmap.py](examples/rpcmap.py)
- [examples/samrdump.py](examples/samrdump.py)
- [examples/services.py](examples/services.py)
- [impacket/dcerpc/v5/epm.py](impacket/dcerpc/v5/epm.py)
- [impacket/dcerpc/v5/nrpc.py](impacket/dcerpc/v5/nrpc.py)
- [impacket/dcerpc/v5/samr.py](impacket/dcerpc/v5/samr.py)
- [impacket/dcerpc/v5/scmr.py](impacket/dcerpc/v5/scmr.py)
- [impacket/dcerpc/v5/srvs.py](impacket/dcerpc/v5/srvs.py)
- [impacket/dcerpc/v5/wkst.py](impacket/dcerpc/v5/wkst.py)
- [impacket/examples/rpcdatabase.py](impacket/examples/rpcdatabase.py)

</details>



This document covers Impacket's information gathering tools that enumerate users, security identifiers, sessions, and RPC endpoints from remote Windows systems. These tools leverage DCE/RPC protocols (SAMR, LSAT, SRVS, WKST, EPM) to extract information without executing commands, making them useful for reconnaissance during security assessments.

For remote command execution tools, see page 5.2. For SMB client functionality, see page 5.1. For attack-focused tools like credential dumping, see page 4.2.

## Overview of Enumeration Tools

Impacket provides a collection of primary enumeration tools that gather information from Windows systems via DCE/RPC protocols:

```mermaid
graph TB
    subgraph "Enumeration Tools"
        samrdump["samrdump.py<br/>User Enumeration"]
        lookupsid["lookupsid.py<br/>SID Brute-forcing"]
        netview["netview.py<br/>Session Monitoring"]
        rpcdump["rpcdump.py<br/>Endpoint Discovery"]
        rpcmap["rpcmap.py<br/>Interface Scanning"]
    end
    
    subgraph "RPC Protocols Used"
        SAMR["SAMR Protocol<br/>Security Account Manager"]
        LSAT["LSAT Protocol<br/>LSA Translate"]
        SRVS["SRVS Protocol<br/>Server Service"]
        WKST["WKST Protocol<br/>Workstation Service"]
        EPM["EPM Protocol<br/>Endpoint Mapper"]
    end
    
    subgraph "Target Information"
        Users["User Accounts<br/>RIDs, Attributes"]
        SIDs["Security Identifiers<br/>User/Group Mapping"]
        Sessions["Active Sessions<br/>Logged-on Users"]
        Endpoints["RPC Endpoints<br/>UUIDs, Bindings"]
    end
    
    samrdump --> SAMR
    lookupsid --> LSAT
    netview --> SRVS
    netview --> WKST
    rpcdump --> EPM
    rpcmap --> EPM
    
    SAMR --> Users
    LSAT --> SIDs
    SRVS --> Sessions
    WKST --> Sessions
    EPM --> Endpoints
```

All enumeration tools follow a common pattern: establish DCE/RPC transport via `DCERPCTransportFactory` [impacket/dcerpc/v5/transport.py:59-107](), bind to the target protocol interface, execute enumeration operations, and format results for output. They support both NTLM and Kerberos authentication.

Sources: [examples/samrdump.py:1-150](), [examples/lookupsid.py:1-145](), [examples/rpcdump.py:1-167](), [examples/netview.py:1-499]()

## User Enumeration via SAMR

The `samrdump.py` tool enumerates user accounts from Windows systems using the Security Account Manager Remote (SAMR) protocol. It retrieves detailed user information including attributes, group memberships, and password policies.

### SAMR Protocol Flow

```mermaid
sequenceDiagram
    participant samrdump["samrdump.py"]
    participant Transport["DCERPCTransport<br/>ncacn_np:\\pipe\\samr"]
    participant SAMR["SAMR Protocol<br/>Interface"]
    participant Target["Target SAM Database"]
    
    samrdump->>Transport: "Create transport to \\pipe\\samr"
    samrdump->>Transport: "set_credentials()"
    samrdump->>SAMR: "bind(MSRPC_UUID_SAMR)"
    
    samrdump->>SAMR: "hSamrConnect()"
    SAMR-->>samrdump: "ServerHandle"
    
    samrdump->>SAMR: "hSamrEnumerateDomainsInSamServer()"
    SAMR-->>samrdump: "Domain list"
    
    samrdump->>SAMR: "hSamrLookupDomainInSamServer(domain)"
    SAMR-->>samrdump: "DomainId"
    
    samrdump->>SAMR: "hSamrOpenDomain(domainId)"
    SAMR-->>samrdump: "DomainHandle"
    
    loop "For each batch of users"
        samrdump->>SAMR: "hSamrEnumerateUsersInDomain()"
        SAMR-->>Target: "Query user list"
        Target-->>SAMR: "User records"
        SAMR-->>samrdump: "User names and RIDs"
        
        loop "For each user"
            samrdump->>SAMR: "hSamrOpenUser(RID)"
            SAMR-->>samrdump: "UserHandle"
            samrdump->>SAMR: "hSamrQueryInformationUser2()"
            SAMR-->>samrdump: "User details"
        end
    end
```

The `SAMRDump` class implements the enumeration workflow [examples/samrdump.py:41-142]():

| Method | RPC Call | Purpose |
|--------|----------|---------|
| `dump()` | - | Orchestrates enumeration process [examples/samrdump.py:65-140]() |
| `__fetchList()` | `hSamrConnect` | Opens SAM server connection [examples/samrdump.py:151-152]() |
| `__fetchList()` | `hSamrEnumerateDomainsInSamServer` | Lists available domains [examples/samrdump.py:154-155]() |
| `__fetchList()` | `hSamrOpenDomain` | Opens domain for enumeration [examples/samrdump.py:165-166]() |
| `__fetchList()` | `hSamrEnumerateUsersInDomain` | Retrieves user list in batches [examples/samrdump.py:172-177]() |
| `__fetchList()` | `hSamrQueryInformationUser2` | Retrieves detailed user attributes [examples/samrdump.py:181-182]() |

Sources: [examples/samrdump.py:41-194](), [impacket/dcerpc/v5/samr.py:1-46]()

### User Information Retrieved

The tool extracts comprehensive user attributes from the SAM database:

| Attribute | Description | Usage |
|-----------|-------------|-------|
| `Name` | User account name | Primary identifier [examples/samrdump.py:178-180]() |
| `RelativeId` | RID (Relative Identifier) | Unique numeric ID within domain [examples/samrdump.py:179-180]() |
| `FullName` | Display name | User's full name [examples/samrdump.py:121]() |
| `PrimaryGroupId` | Primary group RID | Default group membership [examples/samrdump.py:124]() |
| `BadPasswordCount` | Failed login attempts | Account lockout tracking [examples/samrdump.py:125]() |
| `LogonCount` | Successful logins | Activity monitoring [examples/samrdump.py:126]() |
| `PasswordLastSet` | Password change timestamp | Password age calculation [examples/samrdump.py:98-102]() |
| `UserAccountControl` | Account flags | Disabled/expired policies [examples/samrdump.py:104-112]() |
| `AdminComment` | Administrator notes | Administrative metadata [examples/samrdump.py:122]() |
| `ScriptPath` | Logon script path | Automation configuration [examples/samrdump.py:130]() |

Sources: [examples/samrdump.py:93-131](), [impacket/dcerpc/v5/samr.py:129-176]()

## SID Enumeration via LSAT

The `lookupsid.py` tool performs SID brute-forcing to enumerate users and groups by querying the Local Security Authority (LSA) translation service. It systematically attempts to resolve SIDs in the format `S-1-5-21-<domain>-<rid>` to discover valid accounts.

### LSAT Protocol Flow

```mermaid
sequenceDiagram
    participant lookupsid["lookupsid.py"]
    participant Transport["DCERPCTransport<br/>ncacn_np:\\pipe\\lsarpc"]
    participant LSAT["LSAT Protocol<br/>Interface"]
    participant LSA["Local Security Authority"]
    
    lookupsid->>Transport: "Create transport to \\pipe\\lsarpc"
    lookupsid->>LSAT: "bind(MSRPC_UUID_LSAT)"
    
    lookupsid->>LSAT: "hLsarOpenPolicy2(POLICY_LOOKUP_NAMES)"
    LSAT-->>lookupsid: "PolicyHandle"
    
    lookupsid->>LSAT: "hLsarQueryInformationPolicy2()"
    LSAT-->>LSA: "Query domain/host SID"
    LSA-->>LSAT: "Base SID"
    LSAT-->>lookupsid: "Domain SID (e.g., S-1-5-21-xxx-yyy-zzz)"
    
    loop "For each batch of 1000 RIDs"
        lookupsid->>lookupsid: "Generate SID list (base-0 to base-999)"
        lookupsid->>LSAT: "hLsarLookupSids(1000 SIDs)"
        LSAT-->>LSA: "Resolve SIDs"
        LSA-->>LSAT: "Translated names"
        
        alt "STATUS_NONE_MAPPED"
            LSAT-->>lookupsid: "No valid accounts in range"
        else "STATUS_SOME_NOT_MAPPED"
            LSAT-->>lookupsid: "Partial results with valid accounts"
            lookupsid->>lookupsid: "Display found users/groups"
        end
    end
```

The `LSALookupSid` class implements batched SID resolution [examples/lookupsid.py:38-145]():

| Method | Operation | Details |
|--------|-----------|---------|
| `dump()` | Setup transport | Creates binding to `\pipe\lsarpc` [examples/lookupsid.py:63-70]() |
| `__bruteForce()` | Open policy | Calls `hLsarOpenPolicy2` [examples/lookupsid.py:99-100]() |
| `__bruteForce()` | Get base SID | Queries domain/host SID via `hLsarQueryInformationPolicy2` [examples/lookupsid.py:102-107]() |
| `__bruteForce()` | Batch lookup | Resolves 1000 SIDs via `hLsarLookupSids` [examples/lookupsid.py:122-126]() |

Sources: [examples/lookupsid.py:85-145](), [impacket/dcerpc/v5/lsat.py:1-35]()

## RPC Endpoint Discovery

The `rpcdump.py` and `rpcmap.py` tools facilitate the discovery of RPC interfaces and services running on a target.

### Endpoint Mapper Discovery (rpcdump.py)
`rpcdump.py` queries the RPC Endpoint Mapper (EPM) service (typically on port 135) to list all registered RPC interfaces. It maps discovered UUIDs to known service names using a internal database [examples/rpcdump.py:122-132]().

Key function: `hept_lookup` in `impacket.dcerpc.v5.epm` is used to retrieve the list of endpoints [examples/rpcdump.py:162]().

### Interface Scanning (rpcmap.py)
`rpcmap.py` is used to scan for specific RPC interfaces or to brute-force available interfaces when the Endpoint Mapper is restricted. It can verify if a specific UUID is reachable via various protocol sequences (ncacn_ip_tcp, ncacn_np, etc.).

Sources: [examples/rpcdump.py:38-167](), [impacket/dcerpc/v5/epm.py:40-117]()

## Session Monitoring via SRVS/WKST

The `netview.py` tool monitors user sessions by querying the Server Service (SRVS) and Workstation Service (WKST) protocols.

### SRVS Protocol - Remote Session Enumeration
The tool uses `hNetrSessionEnum` [impacket/dcerpc/v5/srvs.py:1-49]() to query active SMB sessions on target systems. This retrieves the `SESSION_INFO_10` structure containing:
- `sesi10_username`: The name of the user [examples/netview.py:318]()
- `sesi10_cname`: The name of the computer from which the session was established [examples/netview.py:319]()

### WKST Protocol - Local Logon Enumeration
The tool uses `hNetrWkstaUserEnum` [impacket/dcerpc/v5/wkst.py:1-40]() to query users logged in locally. This requires administrative privileges on the target system.

Sources: [examples/netview.py:279-433](), [impacket/dcerpc/v5/srvs.py:36-49](), [impacket/dcerpc/v5/wkst.py:1-40]()

## Active Directory Enumeration Tools

Beyond basic RPC tools, Impacket includes specialized AD enumeration scripts:

| Tool | Purpose | Primary Protocol |
|------|---------|------------------|
| `GetUserSPNs.py` | Finds Service Principal Names for Kerberoasting [examples/GetUserSPNs.py:12-18]() | LDAP / Kerberos |
| `GetNPUsers.py` | Finds users with `UF_DONT_REQUIRE_PREAUTH` for AS-REP roasting [examples/GetNPUsers.py:12-19]() | LDAP / Kerberos |
| `GetADUsers.py` | Gathers domain user data including emails and logon times [examples/GetADUsers.py:12-18]() | LDAP |
| `findDelegation.py` | Finds constrained and unconstrained delegation settings | LDAP |

### Data Flow: GetADUsers.py
The `GetADUsers` class uses `ldap_login` to establish a connection [examples/GetADUsers.py:114]() and then performs a paged search using `ldap.SimplePagedResultsControl` [examples/GetADUsers.py:135]().

Sources: [examples/GetUserSPNs.py:56-158](), [examples/GetNPUsers.py:52-181](), [examples/GetADUsers.py:41-142]()

---

# Page: MSSQL Client Tools

# MSSQL Client Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/mssqlclient.py](examples/mssqlclient.py)
- [impacket/examples/logger.py](impacket/examples/logger.py)
- [impacket/examples/mssqlshell.py](impacket/examples/mssqlshell.py)
- [impacket/examples/ntlmrelayx/attacks/mssqlattack.py](impacket/examples/ntlmrelayx/attacks/mssqlattack.py)
- [impacket/examples/ntlmrelayx/clients/mssqlrelayclient.py](impacket/examples/ntlmrelayx/clients/mssqlrelayclient.py)
- [impacket/examples/ntlmrelayx/servers/mssqlrelayserver.py](impacket/examples/ntlmrelayx/servers/mssqlrelayserver.py)
- [impacket/examples/ntlmrelayx/servers/socksplugins/mssql.py](impacket/examples/ntlmrelayx/servers/socksplugins/mssql.py)
- [impacket/examples/ntlmrelayx/servers/socksplugins/smb.py](impacket/examples/ntlmrelayx/servers/socksplugins/smb.py)
- [impacket/examples/ntlmrelayx/servers/socksserver.py](impacket/examples/ntlmrelayx/servers/socksserver.py)
- [impacket/mssql/version.py](impacket/mssql/version.py)
- [impacket/tds.py](impacket/tds.py)
- [tests/misc/test_socksserver.py](tests/misc/test_socksserver.py)
- [tests/misc/test_tds.py](tests/misc/test_tds.py)

</details>



Impacket provides a comprehensive suite of tools and libraries for interacting with Microsoft SQL Server (MSSQL) using the **Tabular Data Stream (TDS)** protocol and the **SQL Server Resolution Service (MC-SQLR)**. The implementation supports multiple authentication methods (NTLM, Kerberos, SQL Auth), encrypted communication (TLS/TDS 8.0), and advanced offensive capabilities such as relaying and instance discovery.

## 1. Tabular Data Stream (TDS) Implementation

The core logic for MSSQL communication resides in `impacket/tds.py`. This file implements the [MS-TDS] and [MC-SQLR] specifications, providing the foundational classes for all MSSQL-related tools.

### Key Classes and Data Structures

| Class | Purpose | Reference |
| :--- | :--- | :--- |
| `MSSQL` | The primary client class for managing connections, authentication, and query execution. | [impacket/tds.py:465-466]() |
| `TDSPacket` | Structure representing the standard 8-byte TDS header followed by data. | [impacket/tds.py:381-388]() |
| `TDS_LOGIN7` | Structure used for the initial login negotiation in TDS 7.0+. | [impacket/tds.py:530-554]() |
| `SQLR` | Base structure for the SQL Server Resolution Service (UDP 1434). | [impacket/tds.py:79-80]() |

### Data Flow: Connection and Authentication
The connection process involves several stages, including encryption negotiation and multi-step authentication.

1.  **Negotiation**: The client calls `_negotiate_encryption()` to determine if the server requires SSL/TLS. This method handles TDS 8.0 detection by attempting a TLS-wrapped connection if the initial attempt fails [impacket/tds.py:1016-1050]().
2.  **Pre-Login**: `preLogin()` exchanges settings like encryption requirements and version info [impacket/tds.py:1125-1175]().
3.  **Login**: Depending on the method, `login()` (SQL/NTLM) [impacket/tds.py:1335-1336]() or `kerberosLogin()` [impacket/tds.py:1260-1261]() is used.
4.  **SSPI Exchange**: For Integrated Security (NTLM/Kerberos), the client and server exchange `TDS_SSPI` tokens until authentication is complete [impacket/tds.py:1367-1413]().

### Sources:
*   [impacket/tds.py:1-1413]()
*   [tests/misc/test_tds.py:22-170]()

---

## 2. Interactive Shell: mssqlclient.py

The `mssqlclient.py` example script provides a command-line interface to interact with MSSQL instances. It utilizes the `SQLSHELL` class to wrap a `tds.MSSQL` connection into an interactive session.

### Functional Capabilities
*   **Authentication**: Supports SQL Authentication, Windows Authentication (NTLM), and Kerberos via the `-k` and `-aesKey` flags [examples/mssqlclient.py:96-100]().
*   **Instance Discovery**: Uses `mssqlinstance.py` (via `tds.py` constants) to locate instances on non-standard ports.
*   **Interactive Commands**: The shell, defined in `impacket/examples/mssqlshell.py`, includes helper commands beyond raw SQL:
    *   `enable_xp_cmdshell` / `disable_xp_cmdshell`: Manages command execution features [impacket/examples/mssqlshell.py:58-59]().
    *   `xp_cmdshell`: Executes OS commands [impacket/examples/mssqlshell.py:68]().
    *   `upload` / `download`: Facilitates file transfer via SQL queries [impacket/examples/mssqlshell.py:75-76]().

### Code Entity Relationship: Shell Execution
The following diagram shows how `mssqlclient.py` initializes the `MSSQL` object and hands it to the `SQLSHELL` logic.

```mermaid
graph TD
    A["mssqlclient.py (Main)"] --> B["tds.MSSQL"]
    B --> C["MSSQL.connect()"]
    B --> D["MSSQL.login() / kerberosLogin()"]
    A --> E["mssqlshell.SQLSHELL"]
    E --> F["SQLSHELL.cmdloop()"]
    F --> G["SQLSHELL.sql_query()"]
    G --> H["MSSQL.batch()"]
    H --> I["TDS Protocol (TCP 1433)"]
```
**Sources:**
*   [examples/mssqlclient.py:93-118]()
*   [impacket/examples/mssqlshell.py:31-140]()

---

## 3. MSSQL Relay Framework

The MSSQL relay components allow for capturing and relaying NTLM authentication to or from MSSQL servers.

### MSSQL Relay Client
`MSSQLRelayClient` (in `mssqlrelayclient.py`) implements the `ProtocolClient` interface, allowing `ntlmrelayx.py` to target MSSQL servers. It uses a specialized `MYMSSQL` class to handle the TDS login handshake during a relay attack [impacket/examples/ntlmrelayx/clients/mssqlrelayclient.py:38-43]().

### MSSQL Relay Server
`MSSQLRelayServer` (in `mssqlrelayserver.py`) acts as a rogue MSSQL listener. It intercepts incoming TDS connections, extracts NTLM credentials (or relays them), and can provide a "fake" environment to the victim [impacket/examples/ntlmrelayx/servers/mssqlrelayserver.py:43-101]().

### MSSQL Attack Module
When a session is successfully relayed to an MSSQL target, the `MSSQLAttack` module executes. If the `--interactive` flag is used, it spawns a `TcpShell` and binds it to a `SQLSHELL` instance, allowing the attacker to interact with the database via the relayed session [impacket/examples/ntlmrelayx/attacks/mssqlattack.py:27-43]().

### Sources:
*   [impacket/examples/ntlmrelayx/clients/mssqlrelayclient.py:104-145]()
*   [impacket/examples/ntlmrelayx/servers/mssqlrelayserver.py:101-185]()
*   [impacket/examples/ntlmrelayx/attacks/mssqlattack.py:27-54]()

---

## 4. SOCKS Proxy Support

Impacket's SOCKS server supports proxying MSSQL connections through relayed sessions via the `MSSQLSocksRelay` plugin.

### Implementation Details
*   **Plugin Registration**: Defined in `impacket/examples/ntlmrelayx/servers/socksplugins/mssql.py` with `PLUGIN_CLASS = "MSSQLSocksRelay"` [impacket/examples/ntlmrelayx/servers/socksplugins/mssql.py:41-43]().
*   **Authentication Bypassing**: The `skipAuthentication()` method handles the initial `TDS_PRELOGIN` and `TDS_LOGIN7` packets from the local client, matching them against active relayed sessions in `self.activeRelays` [impacket/examples/ntlmrelayx/servers/socksplugins/mssql.py:101-181]().
*   **TDS 8.0 Compatibility**: The plugin can generate self-signed certificates on the fly to support TDS 8.0 (Encryption Strict) connections [impacket/examples/ntlmrelayx/servers/socksplugins/mssql.py:77-89]().

### Code Entity Space: SOCKS Proxying
The following diagram maps the SOCKS request handling to the specific MSSQL plugin entities.

```mermaid
graph LR
    subgraph "SOCKS Server Space"
        S1["socksserver.SocksRequestHandler"]
        S2["socksserver.SocksRelay (Base)"]
    end

    subgraph "MSSQL Plugin Space"
        P1["mssql.MSSQLSocksRelay"]
        P2["mssql.MSSQLSocksRelay.skipAuthentication()"]
        P3["mssql.MSSQLSocksRelay.tunnelConnection()"]
    end

    S1 -->|"instantiates"| P1
    P1 --|> S2
    S1 -->|"calls"| P2
    S1 -->|"calls"| P3
    P2 -->|"uses"| T1["tds.TDS_LOGIN"]
    P3 -->|"proxies to"| T2["tds.MSSQL (Relayed Session)"]
```

### Sources:
*   [impacket/examples/ntlmrelayx/servers/socksserver.py:150-181]()
*   [impacket/examples/ntlmrelayx/servers/socksplugins/mssql.py:43-185]()
*   [tests/misc/test_socksserver.py:35-72]()

---

## 5. Instance Discovery (MC-SQLR)

MSSQL instances often run on dynamic ports. Impacket uses the SQL Server Resolution Service (UDP 1434) to discover instance details.

*   **Logic**: Implemented in `tds.py` using `SQLR` structures.
*   **Functionality**: A client sends a `SQLR_CLNT_UCAST_INST` packet containing the instance name [impacket/tds.py:83-91](). The server responds with a `SQLR_Response` containing a string-formatted list of properties (e.g., `IsPrimary;Yes;tcp;1433;np;\\.\pipe\sql\query`) [impacket/tds.py:104-109]().

### Sources:
*   [impacket/tds.py:71-111]()

---

# Page: Server Implementations

# Server Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/smbserver.py](examples/smbserver.py)
- [impacket/smb3structs.py](impacket/smb3structs.py)
- [impacket/smbserver.py](impacket/smbserver.py)

</details>



## Purpose and Scope

This page provides an overview of server-side protocol implementations in Impacket. While Impacket is primarily known for its client-side tools and protocol implementations, it also includes server components that emulate Windows network services. These server implementations serve multiple purposes: credential capture during security assessments, protocol testing and development, and creating controlled testing environments.

The primary server implementation in Impacket is the SMB Server, which emulates SMB/SMB2/SMB3 protocol behavior for file sharing. For detailed information about the SMB Server implementation, including configuration, command dispatchers, and file system operations, see [SMB Server](#6.1).

For lower-level network service emulations such as DNS, DHCP, or MQTT, see [Network Protocol Implementations](#6.2).

**Sources:** [impacket/smbserver.py:1-64](), [examples/smbserver.py:1-112]()

## Server Components Overview

Impacket provides several server implementations for different layers of the network stack:

| Server | Protocol | Primary Use Cases | Main Module |
|--------|----------|-------------------|-------------|
| `SimpleSMBServer` | SMB/SMB2/SMB3 | Credential capture, file sharing, relay attacks, testing | [impacket/smbserver.py:648-650]() |
| `DNSServer` | DNS | Name resolution for testing/red teaming | [impacket/nameservers.py]() |
| `DHCPServer` | DHCP | Network configuration testing | [impacket/dhcp.py]() |

The SMB Server implementation is production-ready and widely used in penetration testing scenarios, particularly for capturing NTLM authentication attempts and serving files to Windows clients.

**Sources:** [impacket/smbserver.py:1-64](), [examples/smbserver.py:27-112]()

## High-Level Server Architecture

The server implementations in Impacket follow a layered architecture that separates protocol handling, authentication, and backend operations (like file system access):

### SMB Server Component Architecture
Title: SMB Server Entity Mapping
```mermaid
graph TB
    subgraph "Server Interface Layer"
        SimpleSMBServer["[class] SimpleSMBServer<br/>Configuration & Lifecycle"]
        ServerConfig["Server Configuration<br/>Shares, Credentials, Logging"]
    end
    
    subgraph "Protocol Handler Layer"
        PacketHandler["Packet Reception<br/>SMB/SMB2 Protocol Parsing"]
        CommandDispatch["[class] TRANSCommands<br/>[class] TRANS2Commands<br/>[class] NTTRANSCommands"]
    end
    
    subgraph "Authentication Layer"
        AuthHandler["[func] computeNTLMv2<br/>Challenge Generation"]
        CredCapture["[func] outputToJohnFormat<br/>[func] writeJohnOutputToFile"]
    end
    
    subgraph "File System Layer"
        FSOperations["[func] openFile<br/>[func] findFirst2"]
        SecurityCheck["[func] isInFileJail<br/>[func] normalize_path"]
    end
    
    SimpleSMBServer --> ServerConfig
    SimpleSMBServer --> PacketHandler
    PacketHandler --> CommandDispatch
    PacketHandler --> AuthHandler
    CommandDispatch --> FSOperations
    AuthHandler --> CredCapture
    FSOperations --> SecurityCheck
    
```

**Architecture Overview:**

1. **Server Interface Layer**: The `SimpleSMBServer` class provides the public API for server configuration and lifecycle management, including share definitions via `addShare()` [impacket/smbserver.py:87]().

2. **Protocol Handler Layer**: Receives and parses SMB packets, then dispatches them to appropriate command handlers based on the command type (TRANS, TRANS2, NTTRANS) [impacket/smbserver.py:654-861]().

3. **Authentication Layer**: Handles NTLM authentication negotiation, validates credentials, and captures authentication attempts for offline cracking via `computeNTLMv2()` [impacket/smbserver.py:88-140]().

4. **File System Layer**: Implements file and directory operations, mapping SMB commands to local filesystem operations while enforcing security boundaries via `isInFileJail()` [impacket/smbserver.py:276-318]().

**Sources:** [impacket/smbserver.py:648-861](), [examples/smbserver.py:72-108]()

## Server Command Processing Flow

The following diagram illustrates how an SMB client request flows through the server implementation, mapping protocol actions to specific code functions:

Title: SMB Server Request Processing Flow
```mermaid
sequenceDiagram
    participant Client as "SMB Client"
    participant Server as "SimpleSMBServer"
    participant Auth as "Authentication Logic"
    participant FS as "File System Layer"
    
    Client->>Server: "SMB SESSION_SETUP (NTLM)"
    Server->>Auth: "computeNTLMv2()"
    Auth->>Auth: "outputToJohnFormat()"
    Auth->>Auth: "writeJohnOutputToFile()"
    Auth-->>Server: "STATUS_SUCCESS"
    
    Client->>Server: "SMB TRANS2 FIND_FIRST2"
    Server->>FS: "findFirst2()"
    FS->>FS: "isInFileJail()"
    FS-->>Server: "Directory Results"
    
    Client->>Server: "SMB CREATE"
    Server->>FS: "openFile()"
    FS->>FS: "normalize_path()"
    FS->>FS: "isInFileJail()"
    FS-->>Server: "File ID (FID)"
```

**Request Processing Stages:**

1. **Authentication**: NTLM handshake is processed through `computeNTLMv2()`, with credentials captured via `outputToJohnFormat()` and written to disk for offline cracking [impacket/smbserver.py:88-191]().

2. **Command Dispatch**: SMB commands are routed to appropriate handlers (`TRANSCommands`, `TRANS2Commands`, `NTTRANSCommands`) based on command type [impacket/smbserver.py:654-861]().

3. **File Operations**: Commands are translated to filesystem operations with security validation via `isInFileJail()` to prevent path traversal attacks [impacket/smbserver.py:276-318]().

**Sources:** [impacket/smbserver.py:88-191](), [impacket/smbserver.py:276-318](), [impacket/smbserver.py:654-861]()

## Core Server Classes and Functions

### Server Configuration

The server implementation exposes the following primary classes and utility functions:

| Class/Function | Purpose | Location |
|----------------|---------|----------|
| `SimpleSMBServer` | Main server class for configuration and lifecycle | [impacket/smbserver.py:648-650]() |
| `getShares()` | Retrieve configured shares for a connection | [impacket/smbserver.py:217-225]() |
| `searchShare()` | Find specific share configuration | [impacket/smbserver.py:228-234]() |

### Authentication and Credential Capture

- **`computeNTLMv2()`**: Validates NTLMv2 authentication by computing the expected response and comparing it with the client's response. Returns `STATUS_SUCCESS` or `STATUS_LOGON_FAILURE` [impacket/smbserver.py:88-140]().
- **`outputToJohnFormat()`**: Formats captured NTLM authentication attempts into John the Ripper compatible hash strings [impacket/smbserver.py:143-178]().
- **`writeJohnOutputToFile()`**: Writes captured hashes to separate files for offline cracking [impacket/smbserver.py:181-191]().

**Sources:** [impacket/smbserver.py:88-191]()

### File System Operations and Security

The server implements file system operations with built-in security validation:

| Function | Purpose | Security Feature |
|----------|---------|------------------|
| `normalize_path()` | Canonicalize path separators | [impacket/smbserver.py:237-273]() |
| `isInFileJail()` | Validate file is within share boundary | [impacket/smbserver.py:276-318]() |
| `openFile()` | Open file with access control | [impacket/smbserver.py:375-504]() |

**Sources:** [impacket/smbserver.py:237-504]()

## Common Use Cases

### Credential Capture
The SMB Server's primary use in penetration testing is capturing authentication attempts. The `examples/smbserver.py` script demonstrates how to launch a server that automatically captures NTLM hashes in a format ready for password crackers like John the Ripper or Hashcat [examples/smbserver.py:81-112]().

### Testing and Development
Server implementations provide controlled environments for:
- **Protocol Testing**: Validate SMB client implementations against known server behavior.
- **Relay Targets**: Serve as relay destinations in NTLM relay attacks (see [NTLM Relay Framework](#4.1)).
- **File Sharing**: Provide temporary file shares during assessments via `addShare()` [examples/smbserver.py:87]().

## Next Steps

For detailed information about specific server implementations, see:
- [SMB Server](#6.1) — Detailed documentation on `SimpleSMBServer`, share configuration, and dispatchers.
- [Network Protocol Implementations](#6.2) — Documentation for lower-level protocol servers and packet crafting.

**Sources:** [impacket/smbserver.py:1-861](), [examples/smbserver.py:1-112]()

---

# Page: SMB Server

# SMB Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/psexec.py](examples/psexec.py)
- [examples/smbclient.py](examples/smbclient.py)
- [examples/smbexec.py](examples/smbexec.py)
- [examples/smbserver.py](examples/smbserver.py)
- [examples/wmipersist.py](examples/wmipersist.py)
- [impacket/smb3structs.py](impacket/smb3structs.py)
- [impacket/smbserver.py](impacket/smbserver.py)

</details>



This document describes the SMB server implementation in Impacket, specifically the `SimpleSMBServer` class and its underlying architecture. This server provides a working SMB/SMB2 file server implementation in Python that can be used for penetration testing, credential capture, file sharing, and protocol testing.

For client-side SMB tools (connecting to SMB servers), see [SMB Client Tools](5.1). For the client-side SMB protocol implementation, see [SMB Protocol Implementation](3.1).

## Overview

The SMB server implementation consists of several key components:

| Component | Purpose |
|-----------|---------|
| `SimpleSMBServer` | High-level server interface for easy deployment |
| `SMBSERVER` | Core server class managing connections and sessions |
| `SMBSERVERHandler` | Per-connection handler (socketserver-based) |
| `SMBCommands` / `SMB2Commands` | Command processors for SMB1 and SMB2/3 protocols |
| `TRANSCommands` / `TRANS2Commands` / `NTTRANSCommands` | Transaction command handlers |
| Configuration file | INI-style configuration for shares and settings |

The server supports both SMB1 and SMB2/SMB3 protocols (SMB2/3 support is experimental), handles NTLM authentication, provides file system operations with path traversal protection, and captures authentication credentials in formats compatible with password crackers like John the Ripper.

Sources: [impacket/smbserver.py:1-100](), [impacket/smbserver.py:2931-3077]()

## Architecture

```mermaid
graph TB
    Client["SMB Client"]
    
    subgraph SimpleSMBServer_Class["SimpleSMBServer (Convenience Wrapper)"]
        SSS["SimpleSMBServer<br/>addShare()<br/>addCredential()<br/>setSMBChallenge()<br/>start()"]
    end
    
    subgraph SMBSERVER_Class["SMBSERVER (Core)"]
        SRV["SMBSERVER<br/>Connection Management<br/>Session Management<br/>Share Configuration"]
        Handler["SMBSERVERHandler<br/>(per-connection thread)"]
        
        SRV -->|"spawns"| Handler
    end
    
    subgraph CommandProcessors["Command Processors"]
        SMB1["SMBCommands<br/>smbComNegotiate()<br/>smbComSessionSetupAndX()<br/>smbComTreeConnectAndX()<br/>smbComNtCreateAndX()"]
        SMB2["SMB2Commands<br/>smb2Negotiate()<br/>smb2SessionSetup()<br/>smb2TreeConnect()<br/>smb2Create()"]
    end
    
    subgraph TransactionHandlers["Transaction Handlers"]
        TRANS["TRANSCommands<br/>lanMan()<br/>transactNamedPipe()"]
        TRANS2["TRANS2Commands<br/>queryFileInformation()<br/>setFileInformation()<br/>findFirst2()"]
        NTTRANS["NTTRANSCommands<br/>default()"]
    end
    
    subgraph Utilities["File System & Security"]
        FSO["File Operations<br/>openFile()<br/>findFirst2()<br/>queryPathInformation()"]
        SEC["Security<br/>isInFileJail()<br/>normalize_path()"]
        AUTH["Authentication<br/>computeNTLMv2()<br/>outputToJohnFormat()"]
    end
    
    Client -->|"TCP Port 445"| SSS
    SSS --> SRV
    Handler --> SMB1
    Handler --> SMB2
    SMB1 --> TRANS
    SMB1 --> TRANS2
    SMB1 --> NTTRANS
    SMB2 --> TRANS2
    TRANS2 --> FSO
    TRANS2 --> SEC
    Handler --> AUTH
    AUTH -->|"captures credentials"| JohnOutput["John the Ripper<br/>output files"]
```

**Architecture Diagram**: Shows the layered structure from the `SimpleSMBServer` wrapper through the core `SMBSERVER`, per-connection handlers, command processors (SMB1/SMB2), transaction handlers, and utility functions for file operations and security.

Sources: [impacket/smbserver.py:2848-2929](), [impacket/smbserver.py:2931-3077](), [impacket/smbserver.py:2439-2847]()

## Server Classes

### SimpleSMBServer

The `SimpleSMBServer` class provides a high-level interface for quickly deploying an SMB server. It wraps the lower-level `SMBSERVER` class with convenient methods.

**Key Methods**:

| Method | Parameters | Purpose |
|--------|-----------|---------|
| `__init__()` | listenAddress, listenPort, configFile, ipv6 | Initialize server with bind address/port and optional config |
| `addShare()` | shareName, sharePath, shareComment | Add a file share programmatically |
| `removeShare()` | shareName | Remove a share |
| `addCredential()` | username, domain, lmhash, nthash | Add user credentials for authentication |
| `removeCredential()` | username | Remove user credentials |
| `setSMBChallenge()` | challenge | Set custom NTLM challenge (hex string) |
| `setLogFile()` | filename | Redirect logs to file |
| `setSMB2Support()` | enabled | Enable/disable SMB2 support |
| `setDropSSP()` | enabled | Drop NTLM ESS/SSP during negotiation |
| `start()` | - | Start the server (blocking) |

Sources: [impacket/smbserver.py:2931-3077]()

### SMBSERVER

The `SMBSERVER` class is the core server implementation that manages connections, sessions, and configuration.

**Key Responsibilities**:
- Parse and maintain share configuration (ConfigParser-based) [impacket/smbserver.py:2856-2865]()
- Manage connection data dictionary (keyed by connection ID) [impacket/smbserver.py:2852-2854]()
- Track open files, connected shares, credentials
- Provide server configuration to handlers
- Generate connection IDs and challenges

**Connection Data Structure**:
Each connection maintains a dictionary with:
- `Authenticated`: Boolean indicating auth status
- `ConnectedShares`: Dictionary of TID -> share info
- `OpenedFiles`: Dictionary of FID -> file handle info
- `Uid`: User ID for the session
- `Credentials`: Tuple of (username, domain, lmhash, nthash)

Sources: [impacket/smbserver.py:2848-2929]()

### SMBSERVERHandler

The `SMBSERVERHandler` class handles individual client connections in separate threads (using `socketserver.BaseRequestHandler`). Each instance:
- Receives SMB packets from the socket [impacket/smbserver.py:2451-2465]()
- Routes commands to appropriate processors (`SMBCommands` or `SMB2Commands`) [impacket/smbserver.py:2480-2510]()
- Maintains connection state
- Handles protocol negotiation

Sources: [impacket/smbserver.py:2439-2847]()

## Configuration and Share Management

### Configuration File Format

The server uses an INI-style configuration file with sections for each share:

```ini
[global]
server_name = FILESERVER
server_os = UNIX
server_domain = WORKGROUP
log_file = /var/log/smbserver.log
credentials_file = /tmp/smbserver.creds

[SHARENAME]
comment = My Share
read only = no
share type = 0
path = /path/to/share
```

**Configuration Keys**:

| Key | Section | Purpose |
|-----|---------|---------|
| `server_name` | global | NetBIOS name of the server |
| `server_os` | global | Operating system string |
| `server_domain` | global | Domain/workgroup name |
| `log_file` | global | Path to log file |
| `credentials_file` | global | Path to credential capture file |
| `comment` | share | Share comment/description |
| `read only` | share | Whether share is read-only |
| `share type` | share | Share type (0=disk, 1=printer, 2=device, 3=IPC) |
| `path` | share | Local filesystem path |

Sources: [impacket/smbserver.py:2848-2880](), [examples/smbserver.py:72-78]()

### Share Management

```mermaid
graph LR
    subgraph ShareManagement["Share Management Flow"]
        AddShare["addShare(name, path, comment)"]
        Config["ConfigParser<br/>Share Configuration"]
        GetShares["getShares(connId, smbServer)"]
        SearchShare["searchShare(connId, share, smbServer)"]
        
        AddShare -->|"creates section"| Config
        Config -->|"queries"| GetShares
        Config -->|"lookup"| SearchShare
        GetShares -->|"returns dict"| ClientList["Client receives<br/>share enumeration"]
        SearchShare -->|"returns share dict"| ClientAccess["Client accesses<br/>share by name"]
    end
```

**Share Management Diagram**: Shows how shares are added to the configuration and retrieved by clients through enumeration or direct access.

The `getShares()` function returns all configured shares (excluding the 'global' section), while `searchShare()` looks up a specific share by name.

Sources: [impacket/smbserver.py:217-234](), [impacket/smbserver.py:2931-2992]()

## Authentication and Credential Capture

### NTLM Authentication

The server implements NTLMv2 authentication through the `computeNTLMv2()` function [impacket/smbserver.py:82-141](), which:

1. Computes response keys from domain, username, and hashes [impacket/smbserver.py:91-92]()
2. Verifies the NT proof string from the client [impacket/smbserver.py:136-138]()
3. Derives the session base key [impacket/smbserver.py:98]()
4. Negotiates flags for extended security, encryption, and signing [impacket/smbserver.py:100-120]()
5. Returns authentication status and exported session key [impacket/smbserver.py:138-140]()

**Authentication Flow**:

```mermaid
sequenceDiagram
    participant Client
    participant Server as "SMBSERVERHandler"
    participant Auth as "computeNTLMv2()"
    participant Capture as "outputToJohnFormat()"
    
    Client->>Server: 1. NEGOTIATE_PROTOCOL
    Server-->>Client: 2. NEGOTIATE_RESPONSE<br/>(with challenge)
    Client->>Server: 3. SESSION_SETUP<br/>(NTLM Type 1)
    Server-->>Client: 4. SESSION_SETUP_RESPONSE<br/>(NTLM Type 2 + challenge)
    Client->>Server: 5. SESSION_SETUP<br/>(NTLM Type 3 + response)
    Server->>Auth: 6. computeNTLMv2(<br/>credentials, challenge,<br/>response)
    Auth-->>Server: 7. STATUS_SUCCESS/<br/>STATUS_LOGON_FAILURE
    Server->>Capture: 8. outputToJohnFormat(<br/>challenge, username,<br/>domain, response)
    Capture-->>Server: 9. hash_string<br/>for cracking
    Server->>File: 10. writeJohnOutputToFile()
    Server-->>Client: 11. SESSION_SETUP_RESPONSE<br/>(success/failure)
```

**NTLM Authentication Sequence**: Shows the three-way NTLM handshake with credential capture for offline cracking.

Sources: [impacket/smbserver.py:82-134]()

### Credential Capture

The server captures authentication attempts in John the Ripper compatible format through two functions:

**`outputToJohnFormat(challenge, username, domain, lmresponse, ntresponse)`** [impacket/smbserver.py:143-191]():
- Detects NTLMv1 vs NTLMv2 based on response length (>24 bytes = NTLMv2) [impacket/smbserver.py:152-153]()
- Formats credentials as: `username::domain:challenge:ntresponse[:lmresponse]` [impacket/smbserver.py:154-157]()
- Returns dictionary with `hash_string` and `hash_version` keys [impacket/smbserver.py:154-157]()

**`writeJohnOutputToFile(hash_string, hash_version, file_name)`** [impacket/smbserver.py:194-215]():
- Appends hash to file with appropriate suffix (`_ntlm` or `_ntlmv2`) [impacket/smbserver.py:201-204]()
- Creates separate files for different hash types

**Example Output**:
```
# NTLMv2 format
user::DOMAIN:1122334455667788:0101000000000000...:...

# NTLMv1 format  
user::DOMAIN:lmresponse:ntresponse:1122334455667788
```

Sources: [impacket/smbserver.py:137-191]()

## Command Dispatchers

The server implements three levels of transaction command handlers:

### TRANSCommands

Handles legacy TRANS (Transaction) commands [impacket/smbserver.py:654-748]():

| Method | RAPOpcode | Purpose |
|--------|-----------|---------|
| `lanMan()` | 0x00 | NetShareEnum - enumerate shares [impacket/smbserver.py:674]() |
| `lanMan()` | 0x0D | NetrServerGetInfo - get server info [impacket/smbserver.py:663]() |
| `lanMan()` | 0x01 | NetrShareGetInfo - get share info [impacket/smbserver.py:706]() |
| `transactNamedPipe()` | - | Pipe I/O operations [impacket/smbserver.py:734]() |

The `lanMan()` method implements minimal RAP (Remote Administration Protocol) functionality for share enumeration.

Sources: [impacket/smbserver.py:654-748]()

### TRANS2Commands

Handles TRANS2 (Transaction 2) commands for file/directory operations [impacket/smbserver.py:751-1088]():

| Method | Command | Purpose |
|--------|---------|---------|
| `setPathInformation()` | TRANS2_SET_PATH_INFORMATION | Modify file/directory metadata by path [impacket/smbserver.py:843]() |
| `setFileInformation()` | TRANS2_SET_FILE_INFORMATION | Modify file metadata by FID [impacket/smbserver.py:868]() |
| `queryFileInformation()` | TRANS2_QUERY_FILE_INFORMATION | Query file metadata by FID [impacket/smbserver.py:890]() |
| `queryPathInformation()` | TRANS2_QUERY_PATH_INFORMATION | Query file/directory metadata by path [impacket/smbserver.py:910]() |
| `queryFsInformation()` | TRANS2_QUERY_FS_INFORMATION | Query filesystem information [impacket/smbserver.py:935]() |
| `findFirst2()` | TRANS2_FIND_FIRST2 | Begin directory search [impacket/smbserver.py:961]() |
| `findNext2()` | TRANS2_FIND_NEXT2 | Continue directory search [impacket/smbserver.py:1062]() |

**Information Levels Supported**:
- `SMB_QUERY_FILE_BASIC_INFO` / `SMB2_FILE_BASIC_INFO`: Creation, access, write times and attributes [impacket/smbserver.py:530]()
- `SMB_QUERY_FILE_STANDARD_INFO` / `SMB2_FILE_STANDARD_INFO`: File size, link count, directory flag [impacket/smbserver.py:553]()
- `SMB_QUERY_FILE_ALL_INFO` / `SMB2_FILE_ALL_INFO`: Combined basic + standard + name [impacket/smbserver.py:575]()
- `SMB_SET_FILE_BASIC_INFO`: Set timestamps and attributes [impacket/smbserver.py:851]()
- `SMB_SET_FILE_DISPOSITION_INFO`: Mark file for deletion [impacket/smbserver.py:856]()
- `SMB_SET_FILE_END_OF_FILE_INFO`: Truncate/extend file [impacket/smbserver.py:861]()

Sources: [impacket/smbserver.py:751-1088]()

### NTTRANSCommands

Placeholder for NT transaction commands (not fully implemented) [impacket/smbserver.py:647-651]().

Sources: [impacket/smbserver.py:647-651]()

## File System Operations

### Path Normalization and Security

**`normalize_path(file_name, path=None)`** [impacket/smbserver.py:237-257]():
- Replaces backslashes with forward slashes [impacket/smbserver.py:241]()
- Normalizes path (resolves `.` and `..`) [impacket/smbserver.py:242]()
- Strips leading slashes (except when path is empty) [impacket/smbserver.py:243-247]()

**`isInFileJail(path, file_name)`** [impacket/smbserver.py:259-273]():
- Critical security function preventing path traversal attacks
- Joins base path with file name [impacket/smbserver.py:263]()
- Uses `os.path.realpath()` to resolve symbolic links and relative paths [impacket/smbserver.py:265]()
- Checks if resolved path has common prefix with base path [impacket/smbserver.py:267-271]()
- Returns `False` if file would escape the share directory

```mermaid
graph TD
    Request["Client requests file:<br/>../../etc/passwd"]
    Normalize["normalize_path()<br/>removes leading slashes,<br/>normalizes separators"]
    Join["os.path.join(share_path, filename)<br/>e.g., /srv/share/../../etc/passwd"]
    Resolve["os.path.realpath()<br/>/etc/passwd"]
    Check["os.path.commonprefix()<br/>check vs. /srv/share"]
    Result{"Common prefix<br/>matches?"}
    Allow["Return True<br/>Allow access"]
    Deny["Return False<br/>Deny access"]
    
    Request --> Normalize
    Normalize --> Join
    Join --> Resolve
    Resolve --> Check
    Check --> Result
    Result -->|"Yes"| Allow
    Result -->|"No"| Deny
```

**Path Traversal Protection**: Shows how `isInFileJail()` prevents escaping the share directory.

Sources: [impacket/smbserver.py:237-273]()

### File Operations

**`openFile(path, fileName, accessMode, fileAttributes, openMode)`** [impacket/smbserver.py:276-318]():
- Normalizes and validates path with `isInFileJail()` [impacket/smbserver.py:281-283]()
- Handles file creation (`openMode & 0x10`) [impacket/smbserver.py:291]()
- Checks directory vs file mismatch [impacket/smbserver.py:301-306]()
- Maps SMB access modes to OS flags:
  - Access mode 1 → `O_WRONLY` [impacket/smbserver.py:311]()
  - Access mode 2 → `O_RDWR` [impacket/smbserver.py:313]()
  - Default → `O_RDONLY` [impacket/smbserver.py:315]()
- Returns tuple: `(fid, mode, pathName, errorCode)` [impacket/smbserver.py:318]()

**Directory Enumeration with `findFirst2()`** [impacket/smbserver.py:375-504]():
- Supports wildcard patterns (`*`, `?`) [impacket/smbserver.py:404-405]()
- Always includes `.` and `..` for `*` pattern [impacket/smbserver.py:408-410]()
- Filters by search attributes (directory/file) [impacket/smbserver.py:421-424]()
- Returns file information at various levels (e.g., `SMB_FIND_FILE_BOTH_DIRECTORY_INFO`) [impacket/smbserver.py:440-496]()

Sources: [impacket/smbserver.py:276-318](), [impacket/smbserver.py:375-504]()

### Metadata Query Functions

```mermaid
graph TB
    subgraph QueryFunctions["Query Functions"]
        QPInfo["queryPathInformation()<br/>(by path)"]
        QFInfo["queryFileInformation()<br/>(by FID, calls queryPathInformation)"]
        QFsInfo["queryFsInformation()<br/>(filesystem level)"]
    end
    
    subgraph InformationLevels["Information Levels"]
        Basic["SMB_QUERY_FILE_BASIC_INFO<br/>SMB2_FILE_BASIC_INFO<br/>(times + attributes)"]
        Standard["SMB_QUERY_FILE_STANDARD_INFO<br/>SMB2_FILE_STANDARD_INFO<br/>(size + directory flag)"]
        All["SMB_QUERY_FILE_ALL_INFO<br/>SMB2_FILE_ALL_INFO<br/>(comprehensive)"]
        Network["SMB2_FILE_NETWORK_OPEN_INFO<br/>(network optimized)"]
        FsAttr["SMB_QUERY_FS_ATTRIBUTE_INFO<br/>(filesystem capabilities)"]
        FsVol["SMB_QUERY_FS_VOLUME_INFO<br/>(volume info)"]
    end
    
    subgraph OSOperations["OS Operations"]
        Stat["os.stat()<br/>get file metadata"]
        IsDir["os.path.isdir()<br/>check if directory"]
        IsFile["os.path.isfile()<br/>check if file"]
    end
    
    QPInfo --> Basic
    QPInfo --> Standard
    QPInfo --> All
    QPInfo --> Network
    QFInfo --> QPInfo
    QFsInfo --> FsAttr
    QFsInfo --> FsVol
    
    Basic --> Stat
    Standard --> Stat
    All --> Stat
    Stat --> IsDir
    Stat --> IsFile
```

**Metadata Query Architecture**: Shows the hierarchy of query functions and information levels they support.

Sources: [impacket/smbserver.py:507-637]()

## Command Processing

### SMB1 Commands (SMBCommands class)

The `SMBCommands` class implements SMB1/CIFS protocol commands [impacket/smbserver.py:1092-1764]():

**Core Commands**:
- `smbComNegotiate()`: Protocol negotiation, returns capabilities and challenge [impacket/smbserver.py:1093]()
- `smbComSessionSetupAndX()`: NTLM authentication, credential capture [impacket/smbserver.py:1143]()
- `smbComTreeConnectAndX()`: Connect to share, returns TID [impacket/smbserver.py:1267]()
- `smbComNtCreateAndX()`: Open/create file, returns FID [impacket/smbserver.py:1339]()
- `smbComClose()`: Close file by FID [impacket/smbserver.py:1417]()
- `smbComWrite()`, `smbComRead()`: File I/O [impacket/smbserver.py:1460, 1431]()
- `smbComDelete()`: Delete file [impacket/smbserver.py:1516]()
- `smbComRename()`: Rename file/directory [impacket/smbserver.py:1546]()
- `smbComQueryInformation()`, `smbComQueryInformation2()`: Query file metadata [impacket/smbserver.py:1584, 1617]()
- `smbComTransaction()`, `smbComTransaction2()`: Dispatch to transaction handlers [impacket/smbserver.py:1685, 1722]()

Sources: [impacket/smbserver.py:1092-1764]()

### SMB2 Commands (SMB2Commands class)

The `SMB2Commands` class implements SMB2/SMB3 protocol commands [impacket/smbserver.py:1765-2438]():

**Core Commands**:
- `smb2Negotiate()`: Protocol negotiation with dialect selection [impacket/smbserver.py:1766]()
- `smb2SessionSetup()`: NTLM/Kerberos authentication [impacket/smbserver.py:1838]()
- `smb2TreeConnect()`: Connect to share [impacket/smbserver.py:2020]()
- `smb2Create()`: Open/create file [impacket/smbserver.py:2066]()
- `smb2Close()`: Close file [impacket/smbserver.py:2146]()
- `smb2Read()`, `smb2Write()`: File I/O [impacket/smbserver.py:2171, 2216]()
- `smb2QueryInfo()`: Query file/directory/filesystem information [impacket/smbserver.py:2287]()
- `smb2SetInfo()`: Set file/directory information [impacket/smbserver.py:2344]()
- `smb2QueryDirectory()`: Directory enumeration [impacket/smbserver.py:2367]()
- `smb2Echo()`: Keepalive [impacket/smbserver.py:2416]()

Sources: [impacket/smbserver.py:1765-2438]()

## Usage Example

### Basic Server Setup

```python
from impacket import smbserver

# Create server listening on all interfaces, port 445
server = smbserver.SimpleSMBServer(listenAddress='0.0.0.0', listenPort=445)

# Add a share pointing to local directory
server.addShare('SHARE', '/tmp/share', 'My Test Share')

# Add credentials for authentication (optional)
server.addCredential('testuser', 0, 'lmhash_hex', 'nthash_hex')

# Set custom NTLM challenge for credential capture (optional)
server.setSMBChallenge('1122334455667788')

# Enable SMB2 support (experimental)
server.setSMB2Support(True)

# Start server (blocking)
server.start()
```

### Command-Line Tool Usage

The `examples/smbserver.py` script provides a command-line interface:

```bash
# Basic anonymous share
smbserver.py SHARENAME /path/to/share

# With authentication
smbserver.py -username user -password pass SHARENAME /path/to/share

# Using NTLM hashes
smbserver.py -username user -hashes lm:nt SHARENAME /path/to/share

# With SMB2 support and credential capture
smbserver.py -smb2support -outputfile creds.txt SHARENAME /path/to/share
```

Sources: [examples/smbserver.py:1-112]()

## Connection Data Management

Each active connection is tracked in a connection data dictionary maintained by the `SMBSERVER` class [impacket/smbserver.py:2852-2854]():

**Key Connection State Fields**:

| Field | Type | Purpose |
|-------|------|---------|
| `Authenticated` | bool | Whether client has authenticated |
| `ConnectedShares` | dict | Maps TID to share configuration |
| `OpenedFiles` | dict | Maps FID to file handle and metadata |
| `Uid` | int | User ID for SMB1 |
| `SessionID` | int | Session ID for SMB2/3 |
| `Credentials` | tuple | (username, domain, lmhash, nthash) |
| `SigningActivated` | bool | Whether message signing is active |
| `SigningKey` | bytes | Key for SMB2/3 message signing |

Sources: [impacket/smbserver.py:2848-2929]()

## Error Handling

The server uses Windows NT status codes for error responses:

| Status Code | Constant | Usage |
|-------------|----------|-------|
| `0x00000000` | `STATUS_SUCCESS` | Operation succeeded |
| `0xC000006D` | `STATUS_LOGON_FAILURE` | Authentication failed |
| `0xC0000022` | `STATUS_ACCESS_DENIED` | Insufficient permissions |
| `0xC0000034` | `STATUS_OBJECT_NAME_NOT_FOUND` | File/directory not found |
| `0xC000003A` | `STATUS_OBJECT_PATH_NOT_FOUND` | Path component not found |
| `0x00050002` | `STATUS_SMB_BAD_TID` | Invalid Tree ID |
| `0x005B0002` | `STATUS_SMB_BAD_UID` | Invalid User ID |

Sources: [impacket/smbserver.py:55-67, 72-73]()

## Security Considerations

### Path Traversal Prevention

The `isInFileJail()` function is the primary security mechanism preventing directory traversal attacks:

1. **Called on all file operations**: Every `openFile()`, `findFirst2()`, and path-based query validates paths [impacket/smbserver.py:281, 381, 513]()
2. **Uses real path resolution**: `os.path.realpath()` resolves symlinks and `..` sequences [impacket/smbserver.py:265]()
3. **Checks common prefix**: Ensures resolved path stays within share directory [impacket/smbserver.py:267-271]()
4. **Returns error on violation**: Returns `STATUS_OBJECT_PATH_SYNTAX_BAD` if path escapes jail [impacket/smbserver.py:273]()

Sources: [impacket/smbserver.py:259-273]()

### Credential Capture Security

The captured hashes are suitable for John the Ripper (`john --format=netntlmv2 captured_hashes.txt`) or Hashcat (`hashcat -m 5600 captured_hashes.txt wordlist.txt`).

Sources: [impacket/smbserver.py:137-191]()

## Protocol Structure References

The server uses protocol structure definitions from `impacket.smb3structs`:

**SMB2/3 Packet Structure** (`SMB2Packet` / `SMB3Packet`) [impacket/smb3structs.py:458-546]():
- 64-byte fixed header
- Protocol ID: `\xfeSMB`
- Command, Status, Flags, MessageID fields

**Common Structure Classes**:
- `SMB2Negotiate` [impacket/smb3structs.py:572]()
- `SMB2SessionSetup` [impacket/smb3structs.py:656]()
- `SMB2TreeConnect` [impacket/smb3structs.py:734]()
- `SMB2Create` [impacket/smb3structs.py:772]()

Sources: [impacket/smb3structs.py:458-546](), [impacket/smb3structs.py:572-621]()

---

# Page: Network Protocol Implementations

# Network Protocol Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/mqtt_check.py](examples/mqtt_check.py)
- [examples/ping.py](examples/ping.py)
- [examples/ping6.py](examples/ping6.py)
- [examples/sniff.py](examples/sniff.py)
- [examples/sniffer.py](examples/sniffer.py)
- [examples/split.py](examples/split.py)
- [impacket/ICMP6.py](impacket/ICMP6.py)
- [impacket/IP6.py](impacket/IP6.py)
- [impacket/IP6_Address.py](impacket/IP6_Address.py)
- [impacket/IP6_Extension_Headers.py](impacket/IP6_Extension_Headers.py)
- [impacket/ImpactDecoder.py](impacket/ImpactDecoder.py)
- [impacket/ImpactPacket.py](impacket/ImpactPacket.py)
- [impacket/NDP.py](impacket/NDP.py)
- [impacket/cdp.py](impacket/cdp.py)
- [impacket/dhcp.py](impacket/dhcp.py)
- [impacket/dns.py](impacket/dns.py)
- [impacket/dot11.py](impacket/dot11.py)
- [impacket/mqtt.py](impacket/mqtt.py)
- [impacket/nmb.py](impacket/nmb.py)
- [impacket/pcapfile.py](impacket/pcapfile.py)
- [impacket/uuid.py](impacket/uuid.py)
- [tests/SMB_RPC/test_ndr.py](tests/SMB_RPC/test_ndr.py)
- [tests/SMB_RPC/test_nmb.py](tests/SMB_RPC/test_nmb.py)
- [tests/dot11/test_Dot11Decoder.py](tests/dot11/test_Dot11Decoder.py)

</details>



Impacket provides a comprehensive suite of Python classes for low-level network protocol manipulation, ranging from physical layer abstractions (802.11) to application layer protocols (DNS, DHCP, MQTT). These implementations allow for fine-grained packet crafting, dissection, and network analysis, serving as the foundation for many of the higher-level tools in the library.

## Packet Crafting and Dissection (ImpactPacket)

The core of Impacket's lower-level networking capabilities resides in `ImpactPacket` and `ImpactDecoder`. These modules provide a hierarchical approach to building and parsing network packets.

### Core Architecture

*   **PacketBuffer**: The base class for all packet objects, providing raw buffer operations such as getting/setting bytes, words, longs, and IP addresses with index validation `[impacket/ImpactPacket.py:57-64]()`.
*   **ProtocolPacket**: An abstract class that inherits from `PacketBuffer`, representing a specific protocol layer. It manages the relationship between parent and child protocol headers `[impacket/ImpactPacket.py:388-392]()`.
*   **ImpactDecoder**: A collection of classes used to transform raw byte buffers back into a hierarchy of `ImpactPacket` objects. The decoder determines the protocol of the current layer and recursively calls the appropriate decoder for the encapsulated data `[impacket/ImpactDecoder.py:42-67]()`.

### Data Flow: From Bytes to Protocol Objects

The following diagram illustrates how a raw buffer is transformed into a structured object hierarchy using `EthDecoder`.

**ImpactDecoder Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        RAW["Raw Network Bytes"]
        HIER["Protocol Hierarchy"]
    end

    subgraph "Code Entity Space"
        BUF["aBuffer (bytes)"]
        ED["EthDecoder.decode()"]
        IPD["IPDecoder.decode()"]
        UDPD["UDPDecoder.decode()"]
        
        ETH_OBJ["ImpactPacket.Ethernet"]
        IP_OBJ["ImpactPacket.IP"]
        UDP_OBJ["ImpactPacket.UDP"]
    end

    BUF --> ED
    ED --> ETH_OBJ
    ETH_OBJ -- "get_ether_type()" --> IPD
    IPD --> IP_OBJ
    IP_OBJ -- "get_ip_p()" --> UDPD
    UDPD --> UDP_OBJ
    
    ETH_OBJ -- "contains()" --> IP_OBJ
    IP_OBJ -- "contains()" --> UDP_OBJ
```
Sources: `[impacket/ImpactDecoder.py:69-98]()`, `[impacket/ImpactDecoder.py:126-157]()`, `[impacket/ImpactPacket.py:41-49]()`

## Wireless Networking (802.11)

The `dot11.py` module implements the IEEE 802.11 wireless standard. It includes definitions for management, control, and data frames, as well as support for WEP encryption.

### Key Components
*   **Dot11Types**: Defines constants for management subtypes such as Association Requests, Probe Requests, and Beacons `[impacket/dot11.py:86-104]()`.
*   **Dot11ManagementCapabilities**: Handles the bitmask for capability information in management frames (e.g., ESS, IBSS, Privacy) `[impacket/dot11.py:35-84]()`.
*   **Dot11**: The base class for 802.11 frames, managing the Frame Control field and MAC addresses `[impacket/dot11.py:341-350]()`.

Sources: `[impacket/dot11.py:12-32]()`

## IPv6 Stack and ICMPv6

Impacket provides a robust IPv6 implementation, including extension headers and Neighbor Discovery Protocol (NDP).

*   **IP6**: Implements the base IPv6 header, supporting source/destination addresses and flow labeling `[impacket/IP6.py:32-45]()`.
*   **ICMP6**: Implements ICMPv6 messages, including Echo Request/Reply and specialized error messages `[impacket/ICMP6.py:34-50]()`.
*   **NDP**: Implements the Neighbor Discovery Protocol, defining structures for Router Solicitations, Neighbor Advertisements, and Redirect messages `[impacket/NDP.py:25-40]()`.

**Example: ICMPv6 Echo Request Construction**
```python
# Constructing a ping6 packet
ip = IP6.IP6()
ip.set_ip_src(src)
ip.set_ip_dst(dst)
icmp = ICMP6.ICMP6.Echo_Request(1, seq_id, payload)
ip.contains(icmp)
icmp.calculate_checksum()
```
Sources: `[examples/ping6.py:49-72]()`, `[impacket/IP6.py:23-30]()`

## Application Layer Protocols

### DNS (Domain Name System)
The `dns.py` module supports RFC 1035 and related specifications. It defines:
*   **DNSFlags**: Bitmaps for Query/Response, Opcodes (Standard, Notify, Update), and Return Codes (RCODE) `[impacket/dns.py:41-81]()`.
*   **DNSType**: Constants for Resource Record types including A, AAAA, MX, SRV, and DNSSEC types like RRSIG `[impacket/dns.py:83-134]()`.

### DHCP (Dynamic Host Configuration Protocol)
The `dhcp.py` module provides classes for BOOTP and DHCP packet manipulation.
*   **BootpPacket**: Base BOOTP structure `[impacket/dhcp.py:15-31]()`.
*   **DhcpPacket**: Extends BOOTP with a comprehensive list of DHCP options (Subnet Mask, Router, Domain Name, etc.) and helper methods like `packOptions` and `unpackOptions` `[impacket/dhcp.py:36-161]()`.

### MQTT (Message Queuing Telemetry Transport)
The `mqtt.py` module implements the MQTT protocol for IoT communication.
*   **MQTT**: Base class for MQTT packets.
*   **CONNECT / PUBLISH / SUBSCRIBE**: Specialized classes for different MQTT control packet types.

Sources: `[impacket/dns.py:11-29]()`, `[impacket/dhcp.py:37-52]()`, `[impacket/mqtt.py:1-20]()`

## NetBIOS Name Service (NMB)

The `nmb.py` module implements NetBIOS over TCP/IP (NBT). It is critical for legacy Windows networking and name resolution.

*   **NetBIOS**: The primary class for sending name queries, registration requests, and node status requests `[impacket/nmb.py:702-715]()`.
*   **encode_name / decode_name**: Implements the RFC 1001 first and second level encoding required for NetBIOS names (transforming a 16-byte name into a 32-byte ASCII string) `[impacket/nmb.py:166-199]()`.

**NetBIOS Entity Mapping**
```mermaid
graph LR
    subgraph "Network Operations"
        QUERY["Name Query"]
        STATUS["Node Status"]
    end

    subgraph "nmb.py Entities"
        NB_CLASS["class NetBIOS"]
        ENC_FUNC["encode_name()"]
        NS_PKT["NAME_SERVICE_PACKET"]
    end

    QUERY --> NB_CLASS
    STATUS --> NB_CLASS
    NB_CLASS -- "Uses" --> ENC_FUNC
    NB_CLASS -- "Returns" --> NS_PKT
```
Sources: `[impacket/nmb.py:166-184]()`, `[tests/SMB_RPC/test_nmb.py:26-44]()`

## PCAP File Handling

Impacket provides native support for reading and writing PCAP files without requiring external binary dependencies like `libpcap`.

*   **PcapFile**: The main interface for file operations `[impacket/pcapfile.py:50-56]()`.
*   **PCAPFileHeader**: Defines the global header of a pcap file, including magic numbers and link types `[impacket/pcapfile.py:25-35]()`.
*   **PCAPFilePacket**: Represents an individual packet entry within the file, including timestamps and captured length `[impacket/pcapfile.py:37-44]()`.

Sources: `[impacket/pcapfile.py:12-23]()`, `[examples/split.py:12-25]()`

---

# Page: Development and Contribution

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build_and_test.yml](.github/workflows/build_and_test.yml)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [impacket/version.py](impacket/version.py)
- [setup.py](setup.py)
- [tests/SMB_RPC/test_smbserver.py](tests/SMB_RPC/test_smbserver.py)
- [tests/__init__.py](tests/__init__.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/dot11/__init__.py](tests/dot11/__init__.py)
- [tests/misc/__init__.py](tests/misc/__init__.py)
- [tests/walkmodules.py](tests/walkmodules.py)
- [tox.ini](tox.ini)

</details>



This page provides guidance for developers who want to contribute to the Impacket project. It covers setting up the development environment, understanding the codebase structure, testing procedures, and contribution guidelines.

## Setting Up the Development Environment

For detailed instructions on installation, dependencies, and environment management, see [Setting Up the Repository](#7.1).

### Prerequisites

Before you start contributing to Impacket, ensure your system meets these requirements:

- Python 3.9 or newer (supported versions: 3.9, 3.10, 3.11, 3.12, 3.13) [setup.py:79-83]()
- Git

**Development Workflow**

The following diagram illustrates the standard process for setting up a development environment and submitting contributions.

```mermaid
flowchart TD
    A["git clone"] --> B["python -m pip install -r requirements.txt"]
    B --> C["python -m pip install -e ."]
    C --> D["tox -- -m 'not remote'"]
    D --> E["Edit Python Files"]
    E --> F["pytest tests/"]
    F --> G["git commit & push"]
    G --> H["Open Pull Request"]
```
Sources: [README.md:73-82](), [setup.py:1-86](), [.github/workflows/build_and_test.yml:69-76]()

### Installation and Dependencies

Impacket requires several cryptographic and protocol-specific libraries. The core dependencies defined in `setup.py` include `pycryptodomex` for cryptography, `pyasn1` for ASN.1 structures, and `ldap3` for directory services [setup.py:74-75](). Developers should install these via `requirements.txt`.

For development, it is recommended to install the package in "editable" mode:
```bash
python3 -m pip install -e .
```
This ensures that changes made to the source code in the `impacket/` directory are immediately available to the scripts in `examples/` without requiring a reinstall [README.md:82-84]().

## Repository Structure

The Impacket repository is organized to separate core library logic from example tools and testing infrastructure.

**Package Structure and Entity Mapping**

```mermaid
flowchart TD
    root["Root Directory"] --> setup["setup.py<br/>(Package Definition)"]
    root --> impacket["impacket/<br/>(Core Library)"]
    root --> examples["examples/*.py<br/>(Scripts)"]
    root --> tests["tests/<br/>(Test Suite)"]
    
    impacket --> dcerpc["dcerpc/v5/<br/>(RPC Interfaces)"]
    impacket --> krb5["krb5/<br/>(Kerberos)"]
    impacket --> ldap["ldap/<br/>(LDAP)"]
    impacket --> mssql["mssql/<br/>(TDS/MSSQL)"]
    impacket --> ntlmrelayx["examples/ntlmrelayx/<br/>(Relay Framework)"]
```
Sources: [setup.py:66-71](), [MANIFEST.in:11-12]()

| Directory | Purpose |
|-----------|---------|
| `impacket/` | Core library code (smb.py, ntlm.py, etc.) [setup.py:66]() |
| `impacket/dcerpc/v5/` | RPC service interfaces (SAMR, SCMR, LSAD, etc.) [setup.py:66]() |
| `impacket/krb5/` | Kerberos protocol implementation [setup.py:67]() |
| `impacket/examples/ntlmrelayx/` | NTLM relay framework (clients/, servers/, attacks/) [setup.py:68-70]() |
| `examples/` | Command-line tools (e.g., `secretsdump.py`, `psexec.py`) [setup.py:71]() |
| `tests/` | Test suite organized by protocol [MANIFEST.in:12]() |

## Testing Framework

For a deep dive into test organization, pytest markers, and integration testing, see [Test Infrastructure](#7.2).

Impacket uses `pytest` for test execution, `tox` for multi-version automation, and `coverage` for reporting [README.md:99-102]().

**Testing Stack Architecture**

```mermaid
flowchart TB
    tox["tox<br/>(tox.ini)"] --> pytest["pytest<br/>(Test Runner)"]
    tox --> coverage["coverage.py<br/>(Code Coverage)"]
    
    pytest --> local["@pytest.mark.local<br/>(Local Tests)"]
    pytest --> remote["@pytest.mark.remote<br/>(Remote Tests)"]
    
    local --> test_smb["tests/SMB_RPC/test_smbserver.py"]
    remote --> remote_cfg["tests/dcetests.cfg"]
    
    coverage --> report["coverage report<br/>htmlcov/"]
```
Sources: [tox.ini:2-19](), [tests/SMB_RPC/test_smbserver.py:117](), [tests/__init__.py:100-110]()

### Running Tests
Local unit tests (which do not require a live Windows target) are typically run via `tox` or `pytest`. To skip tests that require a remote environment, use the `remote` marker:
```bash
tox -- -m 'not remote'
```
Sources: [.github/workflows/build_and_test.yml:76](), [tox.ini:43-44]()

## CI/CD and Automation

Impacket utilizes GitHub Actions for continuous integration. The workflow `build_and_test.yml` performs linting via `flake8` and runs the test suite across a matrix of Python versions (3.9 through 3.12, with experimental 3.13 support) [.github/workflows/build_and_test.yml:12-58]().

The pipeline also validates the Docker build process using the project's `Dockerfile` [.github/workflows/build_and_test.yml:82-97]().

## Versioning and Release Process

Impacket uses a dynamic versioning scheme in `setup.py` that incorporates Git metadata for development builds [setup.py:24-42]().

**Version Construction**

```mermaid
flowchart LR
    base["VER_MAJOR.MINOR.MAINT<br/>(0.14.0)"] --> prerel["+ VER_PREREL<br/>('dev')"]
    prerel --> git["+ Git Metadata<br/>(commit date/hash)"]
    git --> final["impacket/version.py<br/>(BANNER)"]
```
Sources: [setup.py:24-42](), [impacket/version.py:12-22]()

The runtime version is retrieved via `importlib.metadata` in `impacket/version.py` [impacket/version.py:12-17](). If the package is not installed, it defaults to a "?" version and warns the user to run `setup.py egg_info` [impacket/version.py:18-21]().

## Security and Contributions

Contributors should adhere to the following:
- **Coding Standards**: Linting is enforced via `flake8` in CI [.github/workflows/build_and_test.yml:32-38]().
- **Licensing**: All contributions are under the modified Apache Software License [setup.py:9-10]().
- **Security**: Vulnerabilities should be reported according to the policy in `SECURITY.md` [SECURITY.md:1-8]().

Sources: [setup.py:1-10](), [SECURITY.md:1-8](), [README.md:139-140]()

---

# Page: Setting Up the Repository

# Setting Up the Repository

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build_and_test.yml](.github/workflows/build_and_test.yml)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [impacket/version.py](impacket/version.py)
- [requirements-test.txt](requirements-test.txt)
- [setup.py](setup.py)
- [tests/SMB_RPC/test_smbserver.py](tests/SMB_RPC/test_smbserver.py)
- [tests/walkmodules.py](tests/walkmodules.py)
- [tox.ini](tox.ini)

</details>



This page provides instructions for installing Impacket for development purposes, managing dependencies, configuring virtual environments, running tests, and using Docker. This guide focuses on setting up a development environment rather than end-user installation.

## Overview

Setting up Impacket for development involves cloning the repository, installing in editable mode, and configuring the development toolchain. The setup process handles:

- Obtaining source code from the repository.
- Installing in development mode with editable installation.
- Managing Python dependencies via `setup.py` and `requirements.txt`.
- Version determination from git metadata via [setup.py:28-42]().
- Running the test suite with `pytest` and `tox`.
- Using Docker for isolated development environments.
- Verifying installation via [impacket/version.py:16-22]().

For information about the testing framework itself, see page 7.2.

Sources: [setup.py:1-86](), [README.md:66-103](), [impacket/version.py:16-22]()

## Prerequisites

Development setup requires the following components:

| Requirement | Version/Details | Purpose |
|:--- |:--- |:--- |
| **Python** | 3.9, 3.10, 3.11, 3.12, 3.13 | Runtime environment ([setup.py:79-84]()) |
| **Git** | Any recent version | Source control and version determination ([setup.py:29-36]()) |
| **pip** | Latest recommended | Package installation |
| **pipx** | Latest recommended | Isolated tool installation ([README.md:73]()) |

The supported Python versions are explicitly defined in the `classifiers` list in [setup.py:78-85](). The current development branch (0.14.0-dev) targets Python 3.9 and above ([README.md:63-65]()).

Sources: [setup.py:78-85](), [README.md:63-75]()

## Getting the Source Code

### Cloning the Repository

For development work, clone the master branch which contains the unreleased changes for version 0.14.0-dev ([README.md:61-63]()):

```bash
git clone https://github.com/fortra/impacket.git
cd impacket
```

The git repository is required for proper version determination during development. The [setup.py:29-36]() script executes git commands to extract commit metadata:

```python
p = Popen("git log -1 --format=%cd --date=format:%Y%m%d.%H%M%S", shell=True, ...)
p = Popen("git rev-parse --short HEAD", shell=True, ...)
```

### Stable Releases

For stable releases (not development), users typically install via PyPI. The current stable release is v0.13.0 ([README.md:55]()).

Sources: [README.md:48-82](), [setup.py:28-42]()

## Repository Structure

### Package Organization

The repository contains the following structure defined in [setup.py:66-71]():

Title: Impacket Package Hierarchy
```mermaid
graph TB
    subgraph "Core Package: impacket"
        A["impacket/"]
        A --> B["dcerpc/"]
        A --> C["examples/"]
        A --> D["krb5/"]
        A --> E["ldap/"]
        A --> F["mssql/"]
        
        B --> G["v5/"]
        G --> H["dcom/"]
        
        C --> I["ntlmrelayx/"]
        I --> J["clients/"]
        I --> K["servers/"]
        I --> L["utils/"]
        I --> M["attacks/"]
        
        K --> N["socksplugins/"]
        M --> O["httpattacks/"]
    end
    
    subgraph "Configuration Files"
        P["setup.py"]
        Q["requirements.txt"]
        R["MANIFEST.in"]
        S[".gitignore"]
    end
    
    subgraph "Example Scripts"
        T["examples/*.py"]
    end
```

The package list in [setup.py:66-70]() defines the subpackages included in the distribution. Example scripts in the `examples/` directory are installed as executable commands via the `scripts` parameter in [setup.py:71]().

Sources: [setup.py:66-71](), [MANIFEST.in:1-12](), [.gitignore:1-75]()

## Installation Methods

### Development Installation (Recommended)

For development work, install the package in editable mode. This allows changes to the source code to be reflected immediately without a reinstall ([README.md:79-84]()):

```bash
python3 -m pip install -e .
```

This process triggers [setup.py:54-86](), which:
1.  **Calculates Version**: Uses git tags and hashes to build `VER_LOCAL` ([setup.py:38]()).
2.  **Resolves Dependencies**: Checks `install_requires` for mandatory libraries ([setup.py:74-75]()).
3.  **Maps Scripts**: Globs all `.py` files in the `examples/` directory to be installed as system-wide scripts ([setup.py:71]()).

### Virtual Environment Setup (pipx)

Impacket recommends using `pipx` for system-wide installations to avoid dependency conflicts ([README.md:73]()):

```bash
# Install from the current directory (local repo)
python3 -m pipx install .
```

### Docker Support

A `Dockerfile` is provided for containerized development and execution. It uses a multi-stage build starting from `python:3.13-alpine` ([Dockerfile:1-10]()).

**Build the image:**
```bash
docker build -t "impacket:latest" .
```

**Run the container:**
```bash
docker run -it --rm "impacket:latest"
```

The Dockerfile installs necessary system dependencies like `gcc`, `musl-dev`, and `openssl-dev` to compile cryptographic extensions ([Dockerfile:3]()).

Sources: [README.md:71-94](), [setup.py:54-86](), [Dockerfile:1-14]()

## Dependencies

### Runtime Dependencies

Dependencies are managed via `install_requires` in [setup.py:74-75]().

| Package | Version | Purpose |
|:--- |:--- |:--- |
| `pyasn1` | >=0.2.3 | ASN.1 structures for Kerberos/LDAP |
| `pycryptodomex` | (any) | Core cryptographic primitives |
| `pyOpenSSL` | (any) | TLS/SSL transport security |
| `ldap3` | >=2.5, !=2.5.0, !=2.5.2, !=2.6 | LDAP protocol communication |
| `flask` | >=1.0 | Web server for NTLM relaying |

On Windows, the `extras_require` block adds `pyreadline3` for enhanced terminal interaction ([setup.py:76-77]()).

Sources: [setup.py:74-77](), [requirements.txt:1-11]()

## Version Management During Development

### Version String Construction

The version is dynamically generated during the setup process to include build metadata ([setup.py:24-42]()):

Title: Version String Generation Logic
```mermaid
graph TD
    subgraph "Code Entities"
        S["setup.py"]
        V["impacket/version.py"]
    end

    subgraph "Logic Flow"
        S1["VER_MAJOR=0<br/>VER_MINOR=14<br/>VER_MAINT=0"]
        S2["git log -1 --format=%cd"]
        S3["git rev-parse --short HEAD"]
        S4["VER_LOCAL = +Date.Time.Hash"]
        S5["version = Major.Minor.Maint.Prerel.Local"]
    end

    S --> S1
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> S5
    S5 -- "Written to egg_info" --> V
```

The final version string format is defined in [setup.py:57]():
`version="{}.{}.{}.{}{}".format(VER_MAJOR, VER_MINOR, VER_MAINT, VER_PREREL, VER_LOCAL)`

### Version Introspection

The `impacket/version.py` file uses `importlib.metadata` to retrieve the installed version ([impacket/version.py:12-17]()). If the package is not installed (e.g., running raw source), it prompts the user to run `egg_info` ([impacket/version.py:21]()).

It also defines a standard `BANNER` used by most Impacket tools ([impacket/version.py:22]()):
```python
BANNER = "Impacket v{} - Copyright Fortra, LLC and its affiliated companies \n".format(version)
```

Sources: [setup.py:24-57](), [impacket/version.py:12-29]()

## Testing and Quality Assurance

### Test Suite Execution

Impacket uses `pytest` for unit testing and `tox` for environment orchestration ([README.md:99-101]()).

**Running tests with tox:**
The `tox.ini` file defines environments for Python versions 3.6 through 3.11 ([tox.ini:3]()).

```bash
# Run tests across all configured environments
tox
```

The test environment installs dependencies from `requirements-test.txt` ([tox.ini:15]()) and executes `pytest` with coverage reporting ([tox.ini:19]()):
```ini
commands =
    {envpython} -m pip check
    pytest --cov --cov-append --cov-context=test --cov-config=tox.ini {posargs}
```

### Continuous Integration

The repository includes a GitHub Action workflow [build_and_test.yml]() that automates:
1.  **Linting**: Uses `flake8` to check for syntax errors and PEP8 compliance ([.github/workflows/build_and_test.yml:32-38]()).
2.  **Unit Tests**: Runs the test suite against Python 3.9 through 3.13-dev ([.github/workflows/build_and_test.yml:51-55]()).
3.  **Artifact Building**: Generates a wheel artifact using `python setup.py bdist_wheel` ([.github/workflows/build_and_test.yml:80]()).

Sources: [tox.ini:1-42](), [README.md:96-104](), [.github/workflows/build_and_test.yml:1-98]()

---

# Page: Test Infrastructure

# Test Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build_and_test.yml](.github/workflows/build_and_test.yml)
- [Dockerfile](Dockerfile)
- [tests/SMB_RPC/test_ldap.py](tests/SMB_RPC/test_ldap.py)
- [tests/SMB_RPC/test_rpch.py](tests/SMB_RPC/test_rpch.py)
- [tests/SMB_RPC/test_rpcrt.py](tests/SMB_RPC/test_rpcrt.py)
- [tests/SMB_RPC/test_secretsdump.py](tests/SMB_RPC/test_secretsdump.py)
- [tests/SMB_RPC/test_smb.py](tests/SMB_RPC/test_smb.py)
- [tests/SMB_RPC/test_smbserver.py](tests/SMB_RPC/test_smbserver.py)
- [tests/SMB_RPC/test_spnego.py](tests/SMB_RPC/test_spnego.py)
- [tests/SMB_RPC/test_wmi.py](tests/SMB_RPC/test_wmi.py)
- [tests/__init__.py](tests/__init__.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/dcerpc/test_even.py](tests/dcerpc/test_even.py)
- [tests/dcerpc/test_par.py](tests/dcerpc/test_par.py)
- [tests/dcerpc/test_rprn.py](tests/dcerpc/test_rprn.py)
- [tests/dcerpc/test_tsch.py](tests/dcerpc/test_tsch.py)
- [tests/dot11/__init__.py](tests/dot11/__init__.py)
- [tests/misc/__init__.py](tests/misc/__init__.py)
- [tests/misc/test_crypto.py](tests/misc/test_crypto.py)
- [tests/misc/test_dcerpc_v5_ndr.py](tests/misc/test_dcerpc_v5_ndr.py)
- [tests/misc/test_dns.py](tests/misc/test_dns.py)
- [tests/misc/test_dpapi.py](tests/misc/test_dpapi.py)
- [tests/misc/test_ip6_address.py](tests/misc/test_ip6_address.py)
- [tests/misc/test_krb5_crypto.py](tests/misc/test_krb5_crypto.py)
- [tests/misc/test_structure.py](tests/misc/test_structure.py)
- [tests/walkmodules.py](tests/walkmodules.py)
- [tox.ini](tox.ini)

</details>



The Impacket test infrastructure is designed to validate protocol implementations across multiple Python versions and against live Windows targets. It utilizes `pytest` as the primary test runner, `tox` for environment orchestration, and a custom configuration system for integration testing.

### Test Suite Organization

The test suite is partitioned into several directories based on the protocol or functional area being tested:

*   **tests/SMB_RPC**: Contains integration and unit tests for SMB (v1/v2/v3) and higher-level RPC services. These tests often require a live target for full coverage. [tests/SMB_RPC/test_smb.py:35-46](), [tests/SMB_RPC/test_wmi.py:62-75]().
*   **tests/dcerpc**: Focuses on DCE/RPC runtime and specific protocol service interfaces (e.g., `PAR`, `EVEN`, `TSCH`). [tests/dcerpc/test_par.py:32-37]().
*   **tests/misc**: Houses unit tests for foundational components such as binary structure parsing, NDR serialization, and cryptographic primitives. [tests/misc/test_structure.py:17-22](), [tests/misc/test_dcerpc_v5_ndr.py]().
*   **tests/dot11**: Dedicated tests for 802.11 wireless protocol implementations. [tests/dot11/__init__.py]().
*   **tests/ImpactPacket**: Tests for the legacy packet crafting and dissection engine.

#### Test Class Hierarchy
Most integration tests inherit from `RemoteTestCase`, which provides a standardized way to load credentials and connection parameters from configuration files.

**Test Class Relationships**
```mermaid
graph TD
    subgraph "Base Test Classes"
        A["RemoteTestCase (tests/__init__.py)"]
        B["unittest.TestCase"]
    end

    subgraph "Implementation Classes"
        C["SMBTests (tests/SMB_RPC/test_smb.py)"]
        D["WMITests (tests/SMB_RPC/test_wmi.py)"]
        E["LDAPTests (tests/SMB_RPC/test_ldap.py)"]
        F["PARTests (tests/dcerpc/test_par.py)"]
    end

    A --> C
    A --> D
    A --> E
    B --> C
    B --> D
    B --> E
    B --> F
```
Sources: [tests/__init__.py:100-116](), [tests/SMB_RPC/test_smb.py:35-36](), [tests/SMB_RPC/test_wmi.py:62-64](), [tests/dcerpc/test_par.py:32-37]().

---

### Pytest Configuration and Markers

Impacket uses `pytest` markers to differentiate between local unit tests and tests requiring a network connection.

*   **remote**: This marker identifies tests that interact with a live Windows environment. By default, CI runs skip these unless specified. [tox.ini:43-44](), [.github/workflows/build_and_test.yml:74-76]().
*   **xfail**: Used for known issues or protocol features that are partially implemented. [tests/SMB_RPC/test_wmi.py:78-79]().

#### Tox Environments
The `tox.ini` file defines the execution matrix, covering Python versions from 3.6 to 3.11, and handles coverage reporting. [tox.ini:2-13]().

| Environment | Purpose |
| :--- | :--- |
| `py3x` | Runs `pytest` with coverage for a specific Python version. |
| `clean` | Erases previous coverage data. |
| `report` | Generates HTML and terminal coverage reports. |

Sources: [tox.ini:14-38](), [.github/workflows/build_and_test.yml:48-58]().

---

### Running Integration Tests

Integration tests require a configuration file (typically `tests/dcetests.cfg`) to define target parameters. The `RemoteTestCase` class reads this file to populate object attributes like `self.username`, `self.password`, and `self.machine`. [tests/__init__.py:58-63](), [tests/__init__.py:112-116]().

#### Configuration Parameters
The infrastructure expects the following parameters in the `[TCPTransport]` section:
*   `servername`: NetBIOS name of the target.
*   `machine`: IP or hostname of the target.
*   `hashes`: NTLM hashes in `LM:NT` format.
*   `aesKey128`/`aesKey256`: Kerberos keys for authenticated RPC/LDAP tests.

Sources: [tests/__init__.py:25-36](), [tests/__init__.py:66-98]().

#### Execution Workflow
To run only local tests:
```bash
pytest -m "not remote"
```
To run integration tests against a live target:
```bash
export REMOTE_CONFIG=path/to/my_target.cfg
pytest -m "remote" tests/SMB_RPC/test_smb.py
```

**Remote Test Data Flow**
```mermaid
sequenceDiagram
    participant U as User/CI
    participant T as Tox/Pytest
    participant C as ConfigParser (tests/__init__.py)
    participant S as TestSuite (e.g., SMBTests)
    participant W as Windows Target

    U->>T: Run tests with REMOTE_CONFIG
    T->>C: get_remote_config()
    C->>C: Read dcetests.cfg
    T->>S: setUp() / set_transport_config()
    S->>C: Retrieve credentials
    S->>W: Establish SMBConnection (self.machine)
    W-->>S: Auth Success
    S->>W: Perform Protocol Operation (e.g., listPath)
    W-->>S: Response
    S->>S: assertEqual()
```
Sources: [tests/__init__.py:46-56](), [tests/__init__.py:66-83](), [tests/SMB_RPC/test_smb.py:48-53]().

---

### Continuous Integration (GitHub Actions)

The repository uses GitHub Actions to automate linting and testing across multiple platforms.

1.  **Linting**: Uses `flake8` to check for syntax errors and PEP8 compliance. [.github/workflows/build_and_test.yml:12-39]().
2.  **Unit Testing**: Executes `tox` for Python versions 3.9 through 3.12, specifically excluding `remote` tests in the CI environment. [.github/workflows/build_and_test.yml:50-51](), [.github/workflows/build_and_test.yml:74-76]().
3.  **Docker Build**: Validates that the `Dockerfile` builds correctly to ensure containerized deployment remains functional. [.github/workflows/build_and_test.yml:82-98]().

Sources: [.github/workflows/build_and_test.yml:1-98](), [Dockerfile:1-14]().

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/keylistattack.py](examples/keylistattack.py)
- [examples/ntlmrelayx.py](examples/ntlmrelayx.py)
- [examples/regsecrets.py](examples/regsecrets.py)
- [examples/secretsdump.py](examples/secretsdump.py)
- [impacket/dcerpc/v5/dcomrt.py](impacket/dcerpc/v5/dcomrt.py)
- [impacket/dcerpc/v5/dtypes.py](impacket/dcerpc/v5/dtypes.py)
- [impacket/dcerpc/v5/ndr.py](impacket/dcerpc/v5/ndr.py)
- [impacket/dcerpc/v5/rpcrt.py](impacket/dcerpc/v5/rpcrt.py)
- [impacket/dcerpc/v5/transport.py](impacket/dcerpc/v5/transport.py)
- [impacket/examples/ldap_shell.py](impacket/examples/ldap_shell.py)
- [impacket/examples/ntlmrelayx/attacks/ldapattack.py](impacket/examples/ntlmrelayx/attacks/ldapattack.py)
- [impacket/examples/ntlmrelayx/servers/httprelayserver.py](impacket/examples/ntlmrelayx/servers/httprelayserver.py)
- [impacket/examples/ntlmrelayx/servers/smbrelayserver.py](impacket/examples/ntlmrelayx/servers/smbrelayserver.py)
- [impacket/examples/ntlmrelayx/utils/config.py](impacket/examples/ntlmrelayx/utils/config.py)
- [impacket/examples/ntlmrelayx/utils/shadow_credentials.py](impacket/examples/ntlmrelayx/utils/shadow_credentials.py)
- [impacket/examples/ntlmrelayx/utils/targetsutils.py](impacket/examples/ntlmrelayx/utils/targetsutils.py)
- [impacket/examples/regsecrets.py](impacket/examples/regsecrets.py)
- [impacket/examples/secretsdump.py](impacket/examples/secretsdump.py)
- [impacket/examples/smbclient.py](impacket/examples/smbclient.py)
- [impacket/krb5/ccache.py](impacket/krb5/ccache.py)
- [impacket/krb5/gssapi.py](impacket/krb5/gssapi.py)
- [impacket/krb5/kerberosv5.py](impacket/krb5/kerberosv5.py)
- [impacket/ldap/ldaptypes.py](impacket/ldap/ldaptypes.py)
- [impacket/ntlm.py](impacket/ntlm.py)
- [impacket/smb.py](impacket/smb.py)
- [impacket/smb3.py](impacket/smb3.py)
- [impacket/smbconnection.py](impacket/smbconnection.py)
- [impacket/spnego.py](impacket/spnego.py)
- [requirements.txt](requirements.txt)
- [tests/ImpactPacket/test_IP.py](tests/ImpactPacket/test_IP.py)
- [tests/ImpactPacket/test_LinuxSLL.py](tests/ImpactPacket/test_LinuxSLL.py)
- [tests/SMB_RPC/test_ntlm.py](tests/SMB_RPC/test_ntlm.py)

</details>



This glossary provides definitions for codebase-specific terms, domain concepts, and technical jargon used throughout the Impacket library. It serves as a reference for onboarding engineers to understand the relationship between network protocol theory and the specific Python implementations within the project.

## Protocol & Domain Concepts

### NTLM (NT LAN Manager)
A suite of Microsoft security protocols that provides authentication, integrity, and confidentiality. Impacket implements the three-way handshake: `NEGOTIATE`, `CHALLENGE`, and `AUTHENTICATE`.
*   **NetNTLMv1/v2**: These are the network-based challenge-response protocols. Impacket's `ntlm.py` handles the derivation of response keys.
*   **Key Derivation**: Impacket manages the complex chain of keys (Key Exchange Key, Exported Session Key) used for signing and sealing.
*   **Source**: [impacket/ntlm.py:37-128]()

### Kerberos
A ticket-based authentication protocol. Impacket provides low-level ASN.1 structures for Kerberos messages and high-level functions for interacting with a Key Distribution Center (KDC).
*   **AS-REQ / AS-REP**: Exchange used to obtain a Ticket Granting Ticket (TGT). [impacket/krb5/kerberosv5.py:97-190]()
*   **TGS-REQ / TGS-REP**: Exchange used to obtain service tickets using a TGT.
*   **PAC (Privilege Attribute Certificate)**: An extension in Kerberos tickets containing group memberships and SIDs. Impacket's `secretsdump.py` and `lookupsid.py` frequently parse these structures.

### DCE/RPC (Distributed Computing Environment / Remote Procedure Call)
The foundation for most Windows administrative protocols. Impacket implements the RPC runtime, including fragmentation, bind operations, and various transport bindings.
*   **NDR (Network Data Representation)**: The serialization format used by RPC. [impacket/dcerpc/v5/ndr.py:38-50]()
*   **String Binding**: A string representation of the transport and endpoint (e.g., `ncacn_np:192.168.1.1[\pipe\samr]`). [impacket/dcerpc/v5/transport.py]()

### SMB (Server Message Block)
The primary file-sharing protocol for Windows. Impacket supports SMB1, SMB2, and SMB3.
*   **Dialect**: The version of the protocol negotiated between client and server (e.g., `NT LM 0.12` for SMB1, `0x0311` for SMB3.1.1). [impacket/smb.py:77](), [impacket/smb3structs.py:28]()
*   **Tree Connect**: The process of connecting to a specific share (e.g., `C$` or `IPC$`). [impacket/smb3.py:66-78]()

---

## Impacket-Specific Terminology

### Structure
The base class for almost all protocol packet definitions in Impacket. It allows developers to define binary structures using a declarative tuple-based syntax.
*   **Implementation**: `impacket.structure.Structure`. It handles the packing and unpacking of Python types into binary data.
*   **Usage**: See [impacket/smb.py:65]() or [impacket/examples/secretsdump.py:118-126]().

### NDR Serialization
The mechanism for marshaling complex data structures for DCE/RPC.
*   **Class**: `NDR` in `impacket/dcerpc/v5/ndr.py`. [impacket/dcerpc/v5/ndr.py:38-50]()
*   **Alignment**: NDR requires specific padding (alignment gaps) between primitives, managed by the `align` attribute. [impacket/dcerpc/v5/ndr.py:47]()

### Relay Server / Client
Components of the `ntlmrelayx.py` framework used to perform Man-in-the-Middle (MitM) attacks.
*   **Relay Server**: Listens for incoming NTLM authentications (SMB, HTTP). [impacket/examples/ntlmrelayx/servers/smbrelayserver.py:59-134]()
*   **Relay Client**: The component that takes the captured credentials and initiates a new session against a target (LDAP, MSSQL, SMB).

### String to Key (s2k)
The process of converting a cleartext password into a cryptographic key for Kerberos.
*   **Location**: `impacket/krb5/crypto.py`. [impacket/examples/secretsdump.py:94]()

---

## Technical Architecture Diagrams

### From Protocol Concept to Code Entity: RPC Execution
This diagram shows how a high-level RPC call is translated into Impacket classes and NDR serialization.

Title: RPC Call Data Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Invoke 'SamrConnect'"] --> B["Serialize Arguments"]
        B --> C["Transport via Named Pipe"]
    end

    subgraph "Code Entity Space"
        B -- "Implemented by" --> D["ndr.NDR class"]
        D -- "defines" --> E["samr.SamrConnect structure"]
        C -- "Handled by" --> F["transport.DCERPCTransport"]
        F -- "specializes to" --> G["transport.SMBTransport"]
        G -- "uses" --> H["smbconnection.SMBConnection"]
    end
    
    E -- "serializes via" --> D
    D -- "passed to" --> F
```
**Sources**: [impacket/dcerpc/v5/ndr.py:38-113](), [impacket/dcerpc/v5/transport.py](), [impacket/smbconnection.py:46-94]()

### NTLM Relay Framework Mapping
Mapping the "Relay Attack" concept to the specific classes in `ntlmrelayx`.

Title: NTLM Relay Architecture
```mermaid
graph LR
    subgraph "Attack Concept"
        Victim["Victim Client"] -- "Auth" --> Attacker["Attacker MitM"]
        Attacker -- "Relay" --> Target["Target Server"]
    end

    subgraph "Impacket Code Entities"
        Attacker -- "is" --> Server["SMBRelayServer / HTTPRelayServer"]
        Server -- "config via" --> Config["NTLMRelayxConfig"]
        Server -- "dispatches to" --> Processor["TargetsProcessor"]
        Processor -- "instantiates" --> Client["LDAPRelayClient / SMBRelayClient"]
        Client -- "performs" --> Attack["LDAPAttack / SMBAttack"]
    end
```
**Sources**: [examples/ntlmrelayx.py:179-200](), [impacket/examples/ntlmrelayx/servers/smbrelayserver.py:59-134](), [impacket/examples/ntlmrelayx/attacks/ldapattack.py:102-122]()

---

## Key Class & Function Reference

| Term | Code Pointer | Description |
| :--- | :--- | :--- |
| `SMBConnection` | [impacket/smbconnection.py:46]() | A facade class that abstracts SMB1 and SMB2/3 versions for the user. |
| `getKerberosTGT` | [impacket/krb5/kerberosv5.py:97]() | Helper function to perform an `AS-REQ` and return a TGT. |
| `Structure` | [impacket/structure.py]() | The core engine for binary data parsing and crafting. |
| `NTDSHashes` | [impacket/examples/secretsdump.py:67]() | Class responsible for parsing the `ntds.dit` file and extracting domain hashes. |
| `DCERPC_v5` | [impacket/dcerpc/v5/rpcrt.py]() | The main class for managing DCE/RPC version 5 sessions. |
| `SPNEGO_NegTokenInit`| [impacket/spnego.py]() | Handles GSS-API negotiation for multi-protocol authentication. |
| `computeResponse` | [impacket/ntlm.py:42]() | Entry point for calculating NTLMv1/v2 responses. |

**Sources**: [impacket/smbconnection.py:46](), [impacket/krb5/kerberosv5.py:97](), [impacket/ntlm.py:42](), [impacket/examples/secretsdump.py:67-68]()