<!-- source: DeepWiki mcp.deepwiki.com · repo fortra/impacket · page 8 Glossary · fetched 2026-11-16 -->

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