<!-- source: DeepWiki mcp.deepwiki.com · repo secdev/scapy · page 5 Advanced Features · fetched 2026-11-16 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/scapy/layers/ldap.rst](doc/scapy/layers/ldap.rst)
- [scapy/ansmachine.py](scapy/ansmachine.py)
- [scapy/automaton.py](scapy/automaton.py)
- [scapy/layers/ldap.py](scapy/layers/ldap.py)
- [scapy/layers/netbios.py](scapy/layers/netbios.py)
- [scapy/layers/smb.py](scapy/layers/smb.py)
- [scapy/modules/p0f.py](scapy/modules/p0f.py)
- [scapy/modules/p0fv2.py](scapy/modules/p0fv2.py)
- [scapy/pipetool.py](scapy/pipetool.py)
- [scapy/scapypipes.py](scapy/scapypipes.py)
- [test/answering_machines.uts](test/answering_machines.uts)
- [test/p0f.uts](test/p0f.uts)
- [test/p0fv2.uts](test/p0fv2.uts)
- [test/pipetool.uts](test/pipetool.uts)
- [test/scapy/layers/ldap.uts](test/scapy/layers/ldap.uts)
- [test/scapy/layers/netbios.uts](test/scapy/layers/netbios.uts)
- [test/scapy/layers/smb.uts](test/scapy/layers/smb.uts)

</details>



Scapy provides several advanced features that extend its core packet manipulation capabilities. This page offers a high-level overview of these sophisticated tools, enabling complex network operations, stateful protocol implementations, pipeline-based packet processing, and in-depth network analysis. Each feature area is linked to detailed child pages for in-depth explanations and examples.

---

## Automaton State Machine Framework

Scapy’s **Automaton** framework empowers users to build network protocol state machines that encapsulate complex, stateful interactions. It provides an elegant decorator-based API to define states, transitions, conditions, and actions, suitable for implementing dynamic network protocols or attack simulation.

- **State Definitions** use the `@ATMT.state` decorator.
- **Transition Conditions** can be time-based (`@ATMT.timeout`), data-driven (`@ATMT.receive_condition`), or custom (`@ATMT.condition`).
- **Actions** are triggered functions executed upon state transitions.
- **I/O is handled via the `ObjectPipe` abstraction**, enabling event-driven asynchronous interaction.

Additionally, real-world automata like TLS handshake machines and KRACK vulnerability testers utilize this system. For packet forwarding, the `ForwardMachine` class in `scapy/fwdmachine.py` supports transparent layer-4 proxying and TPROXY features.

### Code Entity Mapping: Automaton Framework

```mermaid
classDiagram
    class Automaton {
        <<scapy.automaton.Automaton>>
        +start()
        +stop()
        +run()
        +runbg()
        +states : Dict
        +conditions : Dict
        +actions : Dict
    }
    class ATMT {
        <<scapy.automaton.ATMT>>
        +state()
        +condition()
        +receive_condition()
        +timeout()
        +action()
    }
    class ObjectPipe {
        <<scapy.automaton.ObjectPipe>>
        +send(obj)
        +recv()
        +fileno()
    }
    
    Automaton --> ATMT : "Defines decorators for states, conditions, actions"
    Automaton --> ObjectPipe : "Uses for I/O event management"
```

For a complete guide, see the child page [Automaton State Machines](#5.1).

Sources: [scapy/automaton.py:446-893](), [scapy/automaton.py:159-235]()

---

## Packet Processing Pipelines

The **PipeEngine** framework facilitates building modular packet processing graphs, enabling complex workflows such as sniffing, transforming, and injecting packets via composable pipeline elements:

- **Sources** generate data (e.g., `SniffSource` captures live packets).
- **Drains** manipulate or transform packets (e.g., `TransformDrain` applies functions).
- **Sinks** consume packets (e.g., `WrpcapSink` writes packets to PCAP files, `WiresharkSink` streams packets to Wireshark).

Pipelines are composed using operator overloading (`>`, `>>`, `%`, `//`), supporting explicit data flow.

The engine internally uses `select_objects` to multiplex and manage asynchronous I/O between active sources, driving data through the pipeline graph efficiently.

### Code Entity Mapping: Packet Processing Pipelines

```mermaid
flowchart TD
    subgraph "PipeEngine (scapy/pipetool.py)"
        Src["Source\n(e.g., SniffSource)"]
        Drn["Drain\n(e.g., TransformDrain)"]
        Sk["Sink\n(e.g., WrpcapSink, WiresharkSink)"]
    end
    
    Src --> |">  (low canal)"| Drn
    Drn --> |">> (high canal)"| Sk

    Src -.-> |"Methods deliver()"| "scapy/scapypipes.py[28..88]"
    Sk -.-> |"Method push()"| "scapy/scapypipes.py[168..250]"
```

For detailed usage and class references, see the child page [Packet Processing Pipelines](#5.2).

Sources: [scapy/pipetool.py:37-125](), [scapy/scapypipes.py:28-250]()

---

## OS Fingerprinting and Network Analysis

Scapy bundles powerful network reconnaissance tools and responders, combining passive and active fingerprinting with answering machine frameworks and network protocol responders:

- **Passive OS Fingerprinting (`p0f`)**: Scapy integrates a clone of p0f v3 for analyzing TCP/IP packets to infer OS family and version. It leverages detailed TCP signatures based on header quirks, options layout, and timing [scapy/modules/p0f.py:7-430]().
- **Legacy p0f v2 Support**: Includes database-driven identification for SYN, SYN/ACK, RST, and ACK packets [scapy/modules/p0fv2.py:7-100]().
- **Active Fingerprinting**: Nmap-like approaches are included to probe remote hosts.
- **Answering Machines**: The `AnsweringMachine` class automates network service emulation by responding automatically to specific query packets, including NetBIOS and LLMNR responders, enabling stealthy and controlled test environments [scapy/ansmachine.py:5-290]().
- **Network Responders and Analysis Utilities**: Support for NetBIOS, LLMNR, VoIP, and AS resolver tooling is included for comprehensive analysis.

### Conceptual Overview Diagram: OS Fingerprinting and Answering Machines

```mermaid
flowchart TD
    P0FModule["p0f v3 module\n(scapy/modules/p0f.py)"]
    P0FV2Module["p0f v2 module\n(scapy/modules/p0fv2.py)"]
    AnsweringMachine["AnsweringMachine class\n(scapy/ansmachine.py)"]
    NetbiosResponder["NetBIOS/LLMNR Responders\n(contrib & layers/netbios.py)"]
    NmapFingerprint["Nmap-like active fingerprinting utilities"]
    VoIPTools["VoIP Analysis tools"]
    ASNResolver["AS Resolver utilities"]
    
    P0FModule & P0FV2Module --> |"Passive OS Fingerprinting"| OSFingerprinting["OS Fingerprinting"]
    OSFingerprinting --> AnsweringMachine
    OSFingerprinting --> NmapFingerprint
    AnsweringMachine --> NetbiosResponder
    AnsweringMachine --> VoIPTools
    NetbiosResponder --> ASNResolver
```

For comprehensive details on all these tools and their APIs, see the child page [OS Fingerprinting and Network Analysis](#5.3).

Sources: [scapy/modules/p0f.py:7-430](), [scapy/modules/p0fv2.py:7-100](), [scapy/ansmachine.py:5-290](), [scapy/layers/netbios.py:7-237]()

---

## Related Higher-Level Capabilities

Other advanced infrastructure includes:

- **ForwardMachine (Layer 4 Proxy Automaton)**: Enables transparent TCP forwarding and intercept proxying, with support for both normal and TLS-encrypted streams (covered under Automaton in the child pages).
- **Complex Automata Examples**: Including protocol state machines for TLS and KRACK vulnerability testing, demonstrating how the automaton framework can power real-world network protocol implementations.

---

## Summary Table of Advanced Features

| Feature Area                | Description                              | Location / Main Classes                      | Child Page ID |
|----------------------------|------------------------------------------|---------------------------------------------|--------------|
| Automaton State Machines   | Stateful network protocol modeling       | `Automaton`, `ATMT`, `ObjectPipe`           | 5.1          |
| Packet Processing Pipelines | Modular pipeline architecture for packets | `PipeEngine`, `Source`, `Drain`, `Sink`     | 5.2          |
| OS Fingerprinting & Analysis| Passive/active OS fingerprinting, responders | `p0f` module, `p0fv2`, `AnsweringMachine`   | 5.3          |

---

This overview provides the foundational context for Scapy’s advanced features offering building blocks for complex network toolchains, automated emulations, and fingerprinting analytics.

For full technical details, configurations, and example usage, please consult the dedicated child pages linked in each section.

---

# References

- Automaton framework: [scapy/automaton.py:159-235,446-893]()
- Packet Pipelines: [scapy/pipetool.py:37-125](), [scapy/scapypipes.py:28-250]()
- OS Fingerprinting and Answering Machines: [scapy/modules/p0f.py:7-430](), [scapy/modules/p0fv2.py:7-100](), [scapy/ansmachine.py:5-290](), [scapy/layers/netbios.py:7-237]()

---

