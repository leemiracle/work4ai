<!-- source: DeepWiki mcp.deepwiki.com · repo fortra/impacket · page 5 Client Tools · fetched 2026-11-16 -->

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

