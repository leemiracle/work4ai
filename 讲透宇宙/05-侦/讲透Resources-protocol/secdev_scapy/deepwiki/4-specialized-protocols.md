<!-- source: DeepWiki mcp.deepwiki.com · repo secdev/scapy · page 4 Specialized Protocols · fetched 2026-11-16 -->

# Specialized Protocols

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/scapy/layers/automotive.rst](doc/scapy/layers/automotive.rst)
- [scapy/contrib/automotive/gm/gmlan.py](scapy/contrib/automotive/gm/gmlan.py)
- [scapy/contrib/automotive/kwp.py](scapy/contrib/automotive/kwp.py)
- [scapy/contrib/automotive/obd/obd.py](scapy/contrib/automotive/obd/obd.py)
- [scapy/contrib/automotive/uds.py](scapy/contrib/automotive/uds.py)
- [scapy/contrib/gtp.py](scapy/contrib/gtp.py)
- [scapy/contrib/gtp_v2.py](scapy/contrib/gtp_v2.py)
- [scapy/contrib/tacacs.py](scapy/contrib/tacacs.py)
- [scapy/layers/ipsec.py](scapy/layers/ipsec.py)
- [scapy/libs/rfc3961.py](scapy/libs/rfc3961.py)
- [test/contrib/automotive/gm/gmlan.uts](test/contrib/automotive/gm/gmlan.uts)
- [test/contrib/automotive/kwp.uts](test/contrib/automotive/kwp.uts)
- [test/contrib/automotive/obd/obd.uts](test/contrib/automotive/obd/obd.uts)
- [test/contrib/automotive/uds.uts](test/contrib/automotive/uds.uts)
- [test/contrib/gtp.uts](test/contrib/gtp.uts)
- [test/contrib/gtp_v2.uts](test/contrib/gtp_v2.uts)
- [test/scapy/layers/ipsec.uts](test/scapy/layers/ipsec.uts)

</details>



This document provides a high-level overview of specialized network protocol implementations in Scapy. These protocols, primarily located in `scapy/contrib/` or specific `scapy/layers/` modules, extend Scapy's capabilities into automotive, mobile telecommunications, industrial, and infrastructure domains.

## Overview of Specialized Families

Scapy's architecture allows for the seamless integration of non-standard or domain-specific protocols. While core protocols (TCP/IP, DNS, etc.) reside in `scapy/layers/`, many specialized or experimental protocols are maintained in `scapy/contrib/`. These modules are loaded dynamically via `load_contrib()` or the `conf.load_layers` list [scapy/layers/all.py:24-27]().

### Protocol Domain Mapping

The following diagram bridges high-level network domains to specific Scapy code entities in the specialized protocol space:

```mermaid
graph LR
    subgraph "Code Entities (scapy/contrib/ & scapy/layers/)"
        SOMEIP_P["SOMEIP (contrib/automotive/someip.py)"]
        GTP_P["GTP, GTPv2 (contrib/gtp.py, contrib/gtp_v2.py)"]
        UDS_P["UDS (contrib/automotive/uds.py)"]
        GMLAN_P["GMLAN (contrib/automotive/gm/gmlan.py)"]
        IPSEC_P["AH, ESP (layers/ipsec.py)"]
        SMB_P["SMB/SMB2, Kerberos (contrib/smb, kerberos files)"]
        ASN1_P["ASN.1, X.509, CBOR (contrib/asn1 modules)"]
        ROUTING_P["BGP, OSPF, IS-IS, etc. (contrib and layers)"]
    end

    subgraph "Natural Language Space"
        Wireless["Wireless & Mobile Networks"]
        Automotive["Automotive Protocols"]
        SecurityProtocols["Security & Cryptography Protocols"]
        WindowsInfra["Windows Network & AD Protocols"]
        TunnelingVPN["Tunneling & VPN Protocols"]
        RoutingInfra["Routing & Network Infrastructure"]
    end

    GTP_P -- "Mobile Core Network Tunneling" --> Wireless
    SOMEIP_P --> Automotive
    UDS_P --> Automotive
    GMLAN_P --> Automotive
    IPSEC_P --> SecurityProtocols
    SMB_P --> WindowsInfra
    ASN1_P --> SecurityProtocols
    ROUTING_P --> RoutingInfra
```

Sources:
- [scapy/contrib/gtp.py:1-80]()
- [scapy/contrib/gtp_v2.py:1-110]()
- [scapy/contrib/automotive/uds.py:1-200]()
- [scapy/contrib/automotive/gm/gmlan.py:1-190]()
- [scapy/layers/ipsec.py:1-200]()
- [doc/scapy/layers/automotive.rst:3-90]()
- [scapy/contrib/automotive/someip.py:1-62]()
- [scapy/contrib/cdp.py:191-205]()
- [scapy/contrib/vtp.py:150-178]()
- [scapy/contrib/skinny.py:28-40]()
- [scapy/contrib/enipTCP.py:154-160]()

---

## GTP and GTPv2

GPRS Tunneling Protocol (GTP) is a fundamental protocol in mobile networks, enabling data tunneling for user and control traffic within the core network infrastructure. Scapy provides comprehensive support for both GTPv1 and GTPv2:

- **GTPv1**: Implements tunnels for both data (GTP-U) and control (GTP-C) planes following 3GPP TS 29.060.
- **GTPv2**: Supports GTP-C signaling elaborated in 3GPP TS 29.274, including message and Information Element (IE) parsing.

The implementation includes detailed packet structures, enumeration of message types, and individual IEs crucial for mobile packet forwarding and session management [scapy/contrib/gtp.py:10-160](), [scapy/contrib/gtp_v2.py:1-200]().

For practical usage scenarios such as constructing or dissecting GTP tunnels in LTE/5G networks, see [GTP and GTPv2](#4.1).

Sources:
- [scapy/contrib/gtp.py:10-160]()
- [scapy/contrib/gtp_v2.py:1-200]()

---

## Automotive Protocols

Scapy’s automotive stack is rich and multifaceted, covering physical layer interfaces to diagnostic and middleware protocols. Key components include:

- **ISO-TP and CAN**: Support for ISO-TP protocol is provided both as native Linux socket integration and software socket implementations. CAN and CAN-FD socket support is also provided.
- **UDS (Unified Diagnostic Services)**: A diagnostic protocol suite for automotive ECUs, implemented comprehensively with support for request/response semantics, sub-service dispatching, and state tracking within the `contrib/automotive/uds.py` module.
- **GMLAN**: General Motors Local Area Network protocol with custom handling of addressing and diagnostic messages.
- **SOME/IP**: Automotive middleware protocol providing service-oriented communication, including support for fragmentation and reassembly.
- **OBD-II, KWP2000, DoIP, HSFZ, XCP**: Various layers supporting on-board diagnostics, diagnostic message transport over IP, and vehicle communication protocols.

These protocols enable test, analysis, and simulation of automotive networks often reliant on Linux kernel CAN socket drivers [scapy/contrib/automotive/uds.py:1-200](), [scapy/contrib/automotive/gm/gmlan.py:1-190](), [doc/scapy/layers/automotive.rst:10-90]().

For an in-depth discussion, see [Automotive Protocols](#4.2).

Sources:
- [scapy/contrib/automotive/uds.py:1-200]()
- [scapy/contrib/automotive/gm/gmlan.py:1-190]()
- [doc/scapy/layers/automotive.rst:9-90]()
- [scapy/contrib/automotive/someip.py:1-62]()

---

## ASN.1, X.509, and CBOR

Scapy includes powerful elements supporting ASN.1 encoded data essential for modern cryptographic protocols and network management:

- **ASN.1 Object Model**: Provides a robust object system with BER encoding/decoding capabilities.
- **MIB and OID Management**: Facilities for Management Information Base (MIB) OID parsing.
- **X.509 Certificates**: Structures for certificates, certificate requests (CSRs), and certificate revocation lists (CRLs), which are fundamental to TLS and other PKI-based protocols.
- **CBOR (Concise Binary Object Representation)**: A lightweight binary data format implementation, modeled similarly to ASN.1.

This infrastructure underpins many security-related dissections involving certificates and cryptographic material [scapy/all.py:22-45]().

For full details, see [ASN.1, X.509, and CBOR](#4.3).

Sources:
- [scapy/all.py:22-45]()

---

## Windows Protocols and Active Directory

This family encompasses a broad set of Windows and Active Directory protocols, addressing enterprise security and network communications:

- **SMB/SMB2**: Client and server implementations for Windows file sharing.
- **Kerberos and NTLM**: Authentication protocols integrated for network login and ticketing.
- **LDAP, DCE/RPC, GSSAPI/SPNEGO**: Protocol: layers for directory access and remote procedure calls.
- **Windows PCP (Port Control Protocol)** and TPM 2.0 structures are supported for secure hardware-backed computations [scapy/layers/tpm.py].

Advanced tools like `ticketer` and `ldaphero` assist Active Directory interaction and reconnaissance.

For expanded coverage, see [Windows Protocols and Active Directory](#4.4).

Sources:
- [scapy/layers/tpm.py:1-120]()
- [scapy/contrib/smb.py:1-300]()
- [scapy/contrib/kerberos.py:1-350]()

---

## IPsec, IKE, and VPN Protocols

Scapy supports several encrypted tunneling and VPN protocols, including:

- **IPsec Security Protocols**: Implementations of Authentication Header (AH) and Encapsulating Security Payload (ESP) with options for null and cryptographic modes.
- **IKEv1 and IKEv2**: Key exchange protocols that establish and manage IPsec Security Associations.
- **Cryptographic support**: Integrates with Python cryptography libraries to support modern encryption and authentication algorithms such as AES-CBC, 3DES, AES-CTR, and authentication algorithms.

The IPsec layers are implemented in `scapy/layers/ipsec.py` which supports creating, encrypting, and decrypting IPsec packets, transparent integration with IP and UDP layers [scapy/layers/ipsec.py:1-200]().

For details, see [IPsec, IKE, and VPN Protocols](#4.5).

Sources:
- [scapy/layers/ipsec.py:1-200]()
- [test/scapy/layers/ipsec.uts:1-250]()

---

## Routing and Network Infrastructure Protocols

Routing and network infrastructure protocols are covered by a diverse set of Scapy modules, including:

- **Routing Protocols**: BGP, OSPF, IS-IS, EIGRP, RIP, LDP, and MPLS.
- **Network Infrastructure Services**: NTP, RADIUS, EAP authentication, VRRP, HSRP.
- **Overlay Network and Tunneling**: VXLAN, GENEVE, NSH, OpenFlow.
- **Transport and Link Layer Protocols**: SCTP, PPP, L2TP.

Many of these protocols are found in `scapy/contrib/` and `scapy/layers/` directories and are usable for simulating, dissecting, and fuzzing network infrastructure traffic. For example, CDP and VTP protocols for Cisco network discovery and VLAN management are implemented and bound over SNAP and TCP layers, respectively [scapy/contrib/cdp.py:191-205](), [scapy/contrib/vtp.py:150-178]().

```mermaid
graph TD
    subgraph "Infrastructure Layers"
        L2["Layer 2 (CDP, VTP)"]
        L4["Layer 4/5 (SCCP, ENIP)"]
        L7["Layer 7 (HTTP/2)"]
    end

    SNAP["SNAP (scapy/layers/l2.py)"] --> L2
    TCP["TCP (scapy/layers/inet.py)"] --> L4
    L4 --> L7

    VTP_Bind["bind_layers(SNAP, VTP)"]
    SCCP_Bind["bind_layers(TCP, Skinny)"]
```

For further details, see [Routing and Network Infrastructure Protocols](#4.6).

Sources:
- [scapy/contrib/cdp.py:191-205]()
- [scapy/contrib/vtp.py:150-178]()
- [scapy/contrib/skinny.py:28-40]()
- [scapy/contrib/enipTCP.py:154-160]()
- [test/contrib/http2.uts:15-17]()

---

This page provides the gateway to Scapy's specialized domain protocol pages, where each family is explored in technical depth with usage examples, protocol semantics, and code structure. Use the links to drill down into the specific protocol families that align with your project needs.

---

