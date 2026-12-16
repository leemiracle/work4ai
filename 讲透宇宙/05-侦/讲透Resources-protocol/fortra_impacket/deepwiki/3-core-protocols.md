<!-- source: DeepWiki mcp.deepwiki.com · repo fortra/impacket · page 3 Core Protocols · fetched 2026-11-16 -->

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

