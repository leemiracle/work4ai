<!-- source: DeepWiki mcp.deepwiki.com · repo fortra/impacket · extra page RPC Protocol Services · fetched 2026-11-16 -->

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

