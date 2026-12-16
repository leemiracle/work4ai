<!-- source: DeepWiki mcp.deepwiki.com · repo fortra/impacket · page 4 Attack Tools and Techniques · fetched 2026-11-16 -->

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

