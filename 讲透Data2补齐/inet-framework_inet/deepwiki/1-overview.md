<!-- source: DeepWiki mcp.deepwiki.com · repo inet-framework/inet · page 1 Overview · fetched 2026-11-22 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cproject](.cproject)
- [.gitignore](.gitignore)
- [.nedfolders](.nedfolders)
- [.oppbuildspec](.oppbuildspec)
- [.oppfeatures](.oppfeatures)
- [Makefile](Makefile)
- [setenv](setenv)
- [showcases/index.rst](showcases/index.rst)
- [showcases/quic/index.rst](showcases/quic/index.rst)
- [showcases/quic/linksharing/LinkSharing.anf](showcases/quic/linksharing/LinkSharing.anf)
- [showcases/quic/linksharing/QuicLinkSharingShowcase.ned](showcases/quic/linksharing/QuicLinkSharingShowcase.ned)
- [showcases/quic/linksharing/doc/index.rst](showcases/quic/linksharing/doc/index.rst)
- [showcases/quic/linksharing/omnetpp.ini](showcases/quic/linksharing/omnetpp.ini)
- [showcases/wireless/index.rst](showcases/wireless/index.rst)
- [src/inet/common/Compat.h](src/inet/common/Compat.h)
- [src/inet/common/INETDefs.h](src/inet/common/INETDefs.h)
- [src/inet/common/Protocol.cc](src/inet/common/Protocol.cc)
- [src/inet/common/Protocol.h](src/inet/common/Protocol.h)
- [src/inet/common/ProtocolGroup.cc](src/inet/common/ProtocolGroup.cc)
- [src/inet/common/TagBase.cc](src/inet/common/TagBase.cc)
- [src/inet/common/TagBase.h](src/inet/common/TagBase.h)
- [src/inet/common/TagBase.msg](src/inet/common/TagBase.msg)
- [src/inet/common/Units.h](src/inet/common/Units.h)
- [src/inet/common/precompiled_debug.h](src/inet/common/precompiled_debug.h)
- [src/inet/common/precompiled_release.h](src/inet/common/precompiled_release.h)
- [src/inet/common/socket/SocketBase.cc](src/inet/common/socket/SocketBase.cc)
- [src/inet/common/socket/SocketBase.h](src/inet/common/socket/SocketBase.h)
- [src/inet/common/socket/SocketCommand.msg](src/inet/common/socket/SocketCommand.msg)
- [src/inet/linklayer/common/EtherType.msg](src/inet/linklayer/common/EtherType.msg)
- [src/inet/linklayer/common/MacAddress.cc](src/inet/linklayer/common/MacAddress.cc)
- [src/inet/linklayer/common/MacAddress.h](src/inet/linklayer/common/MacAddress.h)
- [src/inet/linklayer/ieee80211/mac/protectionmechanism/OriginatorProtectionMechanism.cc](src/inet/linklayer/ieee80211/mac/protectionmechanism/OriginatorProtectionMechanism.cc)
- [src/inet/linklayer/ieee80211/mac/protectionmechanism/SingleProtectionMechanism.cc](src/inet/linklayer/ieee80211/mac/protectionmechanism/SingleProtectionMechanism.cc)
- [src/inet/linklayer/ieee80211/mgmt/Ieee80211AgentSta.cc](src/inet/linklayer/ieee80211/mgmt/Ieee80211AgentSta.cc)
- [src/inet/linklayer/ieee80211/mgmt/Ieee80211AgentSta.h](src/inet/linklayer/ieee80211/mgmt/Ieee80211AgentSta.h)
- [src/inet/linklayer/ieee80211/mgmt/Ieee80211AgentSta.ned](src/inet/linklayer/ieee80211/mgmt/Ieee80211AgentSta.ned)
- [src/inet/networklayer/common/IpProtocolId.msg](src/inet/networklayer/common/IpProtocolId.msg)
- [src/inet/networklayer/rsvpte/RsvpTe.cc](src/inet/networklayer/rsvpte/RsvpTe.cc)
- [src/inet/networklayer/ted/LinkStateRouting.cc](src/inet/networklayer/ted/LinkStateRouting.cc)
- [src/inet/networklayer/ted/Ted.cc](src/inet/networklayer/ted/Ted.cc)
- [src/inet/networklayer/ted/Ted.h](src/inet/networklayer/ted/Ted.h)
- [src/inet/networklayer/wiseroute/WiseRoute.h](src/inet/networklayer/wiseroute/WiseRoute.h)
- [src/inet/protocolelement/fragmentation/policy/LengthBasedFragmenterPolicy.cc](src/inet/protocolelement/fragmentation/policy/LengthBasedFragmenterPolicy.cc)
- [src/inet/transportlayer/sctp/SctpSendStream.cc](src/inet/transportlayer/sctp/SctpSendStream.cc)
- [src/makefrag](src/makefrag)
- [tests/features/FeatureTest.ned](tests/features/FeatureTest.ned)
- [tests/features/featuretest](tests/features/featuretest)
- [tests/features/omnetpp.ini](tests/features/omnetpp.ini)
- [tests/fingerprint/TenBase-T1S-CSMACD.csv](tests/fingerprint/TenBase-T1S-CSMACD.csv)
- [tests/fingerprint/TenBase-T1S-HalfDuplex.csv](tests/fingerprint/TenBase-T1S-HalfDuplex.csv)
- [tests/fingerprint/TenBase-T1S-PLCA.csv](tests/fingerprint/TenBase-T1S-PLCA.csv)
- [tests/fingerprint/TenBase-T1S.csv](tests/fingerprint/TenBase-T1S.csv)
- [tests/fingerprint/eigrp.csv](tests/fingerprint/eigrp.csv)
- [tests/fingerprint/ethernet.csv](tests/fingerprint/ethernet.csv)
- [tests/fingerprint/examples-TODO.csv_off](tests/fingerprint/examples-TODO.csv_off)
- [tests/fingerprint/examples.csv](tests/fingerprint/examples.csv)
- [tests/fingerprint/examples.csv.unstable](tests/fingerprint/examples.csv.unstable)
- [tests/fingerprint/external-tcpip.csv](tests/fingerprint/external-tcpip.csv)
- [tests/fingerprint/showcases.csv](tests/fingerprint/showcases.csv)
- [tests/fingerprint/tutorials.csv](tests/fingerprint/tutorials.csv)
- [tests/fingerprint/voipstream.csv](tests/fingerprint/voipstream.csv)
- [tutorials/index.rst](tutorials/index.rst)

</details>



## Purpose and Scope

The INET Framework is a comprehensive network simulation library for the OMNeT++ discrete event simulator. It provides validated implementations of communication protocols and network infrastructure for simulating wired, wireless, and mixed networks. This document provides a high-level overview of INET's architecture, core subsystems, and organization.

For detailed information about specific subsystems, see:
- Network protocol implementations: [Network Protocol Stack](#2)
- Automatic network configuration: [Network Configuration and Topology](#4)
- Testing methodologies: [Testing and Validation](#6)
- Build and feature management: [Building and Extending INET](#7)

Sources: [src/inet/common/INETDefs.h:1-50](), [.oppfeatures:1-20](), [README]()

## Framework Architecture

INET is organized into three major architectural tiers that support network simulation development, validation, and execution:

```mermaid
graph TB
    subgraph "Development Infrastructure"
        FEATURES["Feature Management<br/>opp_featuretool<br/>.oppfeatures"]
        BUILD["Build System<br/>Makefile<br/>src/makefrag"]
        CONFIG["Network Configurator<br/>Ipv4NetworkConfigurator"]
    end
    
    subgraph "Validation Infrastructure"
        FINGERPRINT["Fingerprint Tests<br/>713+ test cases<br/>examples.csv<br/>showcases.csv<br/>tutorials.csv"]
        PYTHON["Python Framework<br/>SimulationTask<br/>MultipleSimulationTasks"]
        RESULTS["Result Processing<br/>ResultFilters<br/>ResultRecorders"]
    end
    
    subgraph "Protocol Implementation"
        APP["Application Layer<br/>NetPerfMeter<br/>TcpGenericServerApp<br/>VoIP Applications"]
        TRANSPORT["Transport Layer<br/>Udp<br/>Tcp<br/>Sctp"]
        NETWORK["Network Layer<br/>Ipv4<br/>Ipv6<br/>Routing Protocols"]
        LINK["Link Layer<br/>EtherMac<br/>Ieee80211Mac<br/>MacProtocolBase"]
        PHY["Physical Layer<br/>Radio Models<br/>Path Loss Models"]
    end
    
    FEATURES -->|"configures"| BUILD
    BUILD -->|"compiles"| LINK
    BUILD -->|"compiles"| NETWORK
    
    FINGERPRINT -->|"validates"| NETWORK
    PYTHON -->|"executes"| FINGERPRINT
    PYTHON -->|"analyzes"| RESULTS
    
    CONFIG -->|"configures"| NETWORK
    
    APP --> TRANSPORT
    TRANSPORT --> NETWORK
    NETWORK --> LINK
    LINK --> PHY
```

**Figure 1: INET Framework Three-Tier Architecture**

The framework separates concerns into:
1. **Development Infrastructure**: Tools for building customized INET configurations with selective protocol inclusion
2. **Validation Infrastructure**: Automated testing systems ensuring correctness across 713+ test scenarios
3. **Protocol Implementation**: Full network stack from physical to application layers

Sources: [.oppfeatures:1-100](), [tests/fingerprint/examples.csv:1-50](), [Makefile:1-48]()

## Protocol Stack and Core Classes

INET implements a complete network protocol stack with clearly defined layer boundaries and protocol identification:

```mermaid
graph TB
    subgraph "Application Layer Classes"
        APP_PERF["inet::NetPerfMeter"]
        APP_VOIP["inet::VoipStream"]
        APP_TCP["inet::TcpGenericServerApp"]
    end
    
    subgraph "Transport Layer Classes"
        UDP["inet::Udp<br/>socketsByIdMap<br/>socketsByPortMap"]
        TCP["inet::Tcp<br/>Connection state management"]
        SCTP["inet::Sctp<br/>Multi-streaming support"]
    end
    
    subgraph "Network Layer Classes"
        IPV4["inet::Ipv4<br/>Ipv4Header<br/>Ipv4FragBuf"]
        IPV6["inet::Ipv6<br/>Ipv6Header<br/>Ipv6NeighborDiscovery"]
        NETFILTER["inet::INetfilter<br/>Hook points:<br/>PREROUTING, LOCAL_IN,<br/>FORWARD, LOCAL_OUT,<br/>POSTROUTING"]
    end
    
    subgraph "Link Layer Classes"
        ETHERMAC["inet::EtherMac<br/>CSMA/CD implementation"]
        IEEE80211["inet::Ieee80211Mac<br/>DCF, HCF, PCF, MCF"]
        MACBASE["inet::MacProtocolBase<br/>txQueue<br/>NetworkInterface"]
    end
    
    subgraph "Cross-Layer Services"
        PROTOCOL["inet::Protocol<br/>Registry of protocol IDs<br/>getProtocol(name)"]
        PROTOCOLGROUP["inet::ProtocolGroup<br/>ethertype<br/>ipProtocol<br/>pppProtocol"]
    end
    
    APP_PERF --> UDP
    APP_TCP --> TCP
    
    UDP --> IPV4
    TCP --> IPV4
    
    IPV4 --> NETFILTER
    NETFILTER --> ETHERMAC
    NETFILTER --> IEEE80211
    
    ETHERMAC -.->|"extends"| MACBASE
    IEEE80211 -.->|"extends"| MACBASE
    
    PROTOCOL -.->|"identifies"| UDP
    PROTOCOL -.->|"identifies"| TCP
    PROTOCOL -.->|"identifies"| IPV4
    
    PROTOCOLGROUP -.->|"maps protocol IDs"| PROTOCOL
```

**Figure 2: Core Protocol Classes and Relationships**

Key entry points for each layer:
- **Application**: `inet::cApplicationBase` base class for applications
- **Transport**: `inet::Udp` ([src/inet/transportlayer/udp/Udp.h]()), `inet::Tcp` ([src/inet/transportlayer/tcp/Tcp.h]())
- **Network**: `inet::Ipv4` ([src/inet/networklayer/ipv4/Ipv4.h]()), `inet::Ipv6` ([src/inet/networklayer/ipv6/Ipv6.h]())
- **Link**: `inet::MacProtocolBase` ([src/inet/linklayer/base/MacProtocolBase.h]())

Sources: [src/inet/common/Protocol.h:15-150](), [src/inet/common/Protocol.cc:88-178](), [src/inet/common/ProtocolGroup.cc:1-70]()

## Protocol Identification System

INET uses a centralized protocol registry for identifying protocols across different contexts:

```mermaid
graph LR
    subgraph "Protocol Registration"
        PROTOCOL_CLASS["inet::Protocol<br/>id: uint64_t<br/>name: string<br/>layer: enum"]
        ID_MAP["idToProtocol<br/>map&lt;int, Protocol*&gt;"]
        NAME_MAP["nameToProtocol<br/>map&lt;string, Protocol*&gt;"]
    end
    
    subgraph "Protocol Instances"
        UDP_PROTO["Protocol::udp"]
        TCP_PROTO["Protocol::tcp"]
        IPV4_PROTO["Protocol::ipv4"]
        ETH_PROTO["Protocol::ethernetMac"]
    end
    
    subgraph "Protocol Groups"
        ETHERTYPE["ProtocolGroup::ethertype<br/>ETHERTYPE_IPv4 -> ipv4<br/>ETHERTYPE_IPv6 -> ipv6<br/>ETHERTYPE_ARP -> arp"]
        IPPROTO["ProtocolGroup::ipProtocol<br/>IP_PROT_TCP -> tcp<br/>IP_PROT_UDP -> udp<br/>IP_PROT_ICMP -> icmpv4"]
        PPPPROTO["ProtocolGroup::pppProtocol<br/>0x0021 -> ipv4<br/>0x0057 -> ipv6"]
    end
    
    PROTOCOL_CLASS -->|"registers"| ID_MAP
    PROTOCOL_CLASS -->|"registers"| NAME_MAP
    
    UDP_PROTO -.->|"static instance"| PROTOCOL_CLASS
    TCP_PROTO -.->|"static instance"| PROTOCOL_CLASS
    IPV4_PROTO -.->|"static instance"| PROTOCOL_CLASS
    ETH_PROTO -.->|"static instance"| PROTOCOL_CLASS
    
    ETHERTYPE -->|"maps to"| IPV4_PROTO
    IPPROTO -->|"maps to"| UDP_PROTO
    IPPROTO -->|"maps to"| TCP_PROTO
```

**Figure 3: Protocol Identification and Registry System**

The `Protocol` class provides:
- Auto-incrementing unique IDs via `getNextId()`
- Name-based lookup: `Protocol::findProtocol("tcp")`
- ID-based lookup: `Protocol::getProtocol(id)`
- Layer association (PhysicalLayer, LinkLayer, NetworkLayer, TransportLayer)

`ProtocolGroup` classes map context-specific protocol numbers (EtherType, IP protocol ID, PPP protocol ID) to `Protocol` instances.

Sources: [src/inet/common/Protocol.h:15-150](), [src/inet/common/Protocol.cc:11-86](), [src/inet/common/ProtocolGroup.h:1-80](), [src/inet/common/ProtocolGroup.cc:14-70]()

## Testing Infrastructure

INET employs a multi-layered testing approach with 713+ test cases covering examples, showcases, and tutorials:

```mermaid
graph TB
    subgraph "Test Manifests"
        EXAMPLES["examples.csv<br/>463 test cases"]
        SHOWCASES["showcases.csv<br/>197 test cases"]
        TUTORIALS["tutorials.csv<br/>53 test cases"]
    end
    
    subgraph "Test Execution"
        PYTHON_MAIN["inet.main.py<br/>Command-line entry point"]
        MULTI_TASK["MultipleSimulationTasks<br/>Thread/Process/Cluster<br/>scheduling"]
        FP_TASK["FingerprintTestTask<br/>ingredients: tplx, tNl, tND, tyf"]
    end
    
    subgraph "Test Types"
        FINGERPRINT["Fingerprint Tests<br/>SHA-1 based trajectory<br/>validation"]
        STATISTICAL["Statistical Tests<br/>Compare .sca results<br/>pandas DataFrames"]
        CHART["Chart Tests<br/>PNG comparison<br/>RMSE metric"]
    end
    
    subgraph "Simulation Execution"
        SUBPROCESS["SubprocessRunner<br/>opp_run execution"]
        RESULT_FILES[".sca, .vec, .elog files"]
    end
    
    EXAMPLES --> PYTHON_MAIN
    SHOWCASES --> PYTHON_MAIN
    TUTORIALS --> PYTHON_MAIN
    
    PYTHON_MAIN --> MULTI_TASK
    MULTI_TASK --> FP_TASK
    
    FP_TASK --> FINGERPRINT
    FP_TASK --> STATISTICAL
    FP_TASK --> CHART
    
    FINGERPRINT --> SUBPROCESS
    SUBPROCESS --> RESULT_FILES
```

**Figure 4: Testing Infrastructure Organization**

Test execution workflow:
1. CSV manifests define test cases with working directory, command-line args, time limit, and expected fingerprint
2. Python framework (`inet.main.py`) orchestrates test execution
3. `MultipleSimulationTasks` schedules parallel execution (local, thread pool, process pool, or dask cluster)
4. Each test produces a fingerprint (4-component hash) representing simulation trajectory
5. Fingerprints are compared against baselines to detect regressions

Fingerprint components:
- **tplx**: Packet sequence and timing
- **tNl**: Network-level events  
- **tND**: Node-level events
- **tyf**: Additional simulation events

Sources: [tests/fingerprint/examples.csv:1-50](), [tests/fingerprint/showcases.csv:1-50](), [tests/fingerprint/tutorials.csv:1-50](), [python/inet/test/fingerprint.py]()

## Feature Management System

INET provides fine-grained control over which protocols and features are included in the build through the feature management system:

```mermaid
graph TB
    subgraph "Feature Definition"
        OPPFEATURES[".oppfeatures<br/>XML feature definitions<br/>dependencies<br/>recommendations"]
        FEATURESTATE[".oppfeaturestate<br/>Current enabled features"]
    end
    
    subgraph "Feature Tool"
        FEATURETOOL["opp_featuretool<br/>list<br/>enable/disable<br/>isenabled<br/>defines<br/>options"]
    end
    
    subgraph "Build Configuration"
        FEATURES_H["src/inet/features.h<br/>#define INET_WITH_IPv4<br/>#define INET_WITH_TCP<br/>etc."]
        MAKEFILE["src/Makefile<br/>Generated by opp_makemake<br/>Feature-specific options"]
    end
    
    subgraph "Example Features"
        IPV4["IPv4 Feature<br/>requires: none<br/>recommends: Udp, Tcp"]
        IEEE80211["IEEE 802.11 Feature<br/>requires: PhysicalLayerWirelessCommon<br/>recommends: Mobility"]
        VOIP["VoipStream Feature<br/>requires: FFmpeg libraries<br/>libavcodec, libavformat"]
    end
    
    subgraph "Conditional Compilation"
        CPP_CODE["C++ Source Files<br/>#ifdef INET_WITH_IPv4<br/>#ifdef INET_WITH_IEEE80211"]
    end
    
    OPPFEATURES --> FEATURETOOL
    FEATURETOOL --> FEATURESTATE
    FEATURETOOL --> FEATURES_H
    FEATURETOOL --> MAKEFILE
    
    OPPFEATURES -.->|"defines"| IPV4
    OPPFEATURES -.->|"defines"| IEEE80211
    OPPFEATURES -.->|"defines"| VOIP
    
    FEATURES_H --> CPP_CODE
```

**Figure 5: Feature Management and Build System**

The feature system enables:
- **Modular builds**: Include only needed protocols (e.g., IPv4-only, no wireless)
- **Dependency tracking**: Features specify `requires` and `recommends` relationships
- **External library detection**: Automatic detection of FFmpeg, OSG, Z3, OpenMP via `src/makefrag`
- **Conditional compilation**: `INET_WITH_*` macros control code inclusion

Common feature management commands:
```bash
opp_featuretool list                    # List all features
opp_featuretool enable Ipv4             # Enable IPv4 feature
opp_featuretool disable Ieee80211       # Disable IEEE 802.11
opp_featuretool isenabled Udp           # Check if UDP enabled
```

Sources: [.oppfeatures:1-600](), [src/makefrag:1-192](), [src/inet/features.h](), [Makefile:1-48]()

## Network Configuration Automation

INET provides automatic IP address assignment and routing table configuration through the `Ipv4NetworkConfigurator`:

```mermaid
graph TB
    subgraph "Configuration Input"
        USER_XML["XML Configuration<br/>interface elements<br/>route elements<br/>autoroute elements"]
        INI_PARAMS["INI Parameters<br/>assignAddresses<br/>addStaticRoutes<br/>optimizeRoutes"]
    end
    
    subgraph "Configuration Phases"
        PHASE1["Phase 1: Topology Extraction<br/>extractTopology()<br/>Build network graph<br/>InterfaceInfo nodes"]
        PHASE2["Phase 2: Address Assignment<br/>collectCompatibleInterfaces()<br/>assignAddresses()<br/>Templates: 10.0.x.x"]
        PHASE3["Phase 3: Route Generation<br/>Dijkstra shortest path<br/>optimizeRoutes()<br/>Merge routes"]
        PHASE4["Phase 4: Application<br/>Ipv4NodeConfigurator<br/>configureInterface()<br/>configureRoutingTable()"]
    end
    
    subgraph "Runtime Components"
        IFT["IInterfaceTable<br/>Per-node interfaces"]
        RT["Ipv4RoutingTable<br/>Per-node routes<br/>Ipv4Route objects"]
    end
    
    USER_XML --> PHASE1
    INI_PARAMS --> PHASE1
    
    PHASE1 --> PHASE2
    PHASE2 --> PHASE3
    PHASE3 --> PHASE4
    
    PHASE4 --> IFT
    PHASE4 --> RT
```

**Figure 6: Network Configuration Process**

The `Ipv4NetworkConfigurator` operates as a centralized orchestrator:
1. **Topology Extraction**: Traverses OMNeT++ module hierarchy to build network graph
2. **Address Assignment**: Groups interfaces by constraints, assigns addresses with templates
3. **Route Generation**: Computes shortest paths using Dijkstra, optimizes routing tables
4. **Application**: Distributes configuration to per-node `Ipv4NodeConfigurator` agents

Key classes:
- `inet::Ipv4NetworkConfigurator` ([src/inet/networklayer/ipv4/Ipv4NetworkConfigurator.h]()): Global configurator
- `inet::Ipv4NodeConfigurator` ([src/inet/networklayer/configurator/ipv4/Ipv4NodeConfigurator.h]()): Per-node agent
- `inet::Topology` ([src/inet/common/Topology.h]()): Network graph representation

Sources: [src/inet/networklayer/configurator/ipv4/Ipv4NetworkConfigurator.h](), [src/inet/networklayer/configurator/ipv4/Ipv4NetworkConfigurator.cc]()

## Type-Safe Units System

INET provides compile-time type safety for physical quantities through a units template library:

```mermaid
graph LR
    subgraph "Unit Types"
        BASIC["Basic Units<br/>unit (dimensionless)<br/>m (meter)<br/>s (second)<br/>Hz (hertz)<br/>W (watt)"]
        DERIVED["Derived Units<br/>mW (milliwatt)<br/>dBm (decibel-milliwatt)<br/>bps (bits per second)<br/>MHz, GHz"]
    end
    
    subgraph "Value Template"
        VALUE["value&lt;double, Unit&gt;<br/>Stores value with units<br/>Automatic conversions<br/>Type-safe arithmetic"]
    end
    
    subgraph "Operations"
        CONVERT["Unit Conversions<br/>mW to W<br/>Hz to MHz<br/>dBm to W"]
        ARITHMETIC["Type-Safe Math<br/>m + m = m<br/>m * m = m²<br/>W / s = J"]
    end
    
    BASIC --> VALUE
    DERIVED --> VALUE
    VALUE --> CONVERT
    VALUE --> ARITHMETIC
```

**Figure 7: Type-Safe Units System**

The units system prevents errors like adding meters to seconds:
```cpp
// Compile-time type safety
W power = W(10);              // 10 watts
mW power_mw = mW(10000);      // 10000 milliwatts
W total = power + power_mw;   // Automatic conversion: 20 watts

// Compilation error:
// W invalid = W(10) + m(5);  // Cannot add watts to meters
```

Common unit types:
- **Length**: `m`, `km`, `cm`, `mm`
- **Time**: `s`, `ms`, `us`, `ns`
- **Frequency**: `Hz`, `kHz`, `MHz`, `GHz`
- **Power**: `W`, `mW`, `dBm`, `dBW`
- **Data rate**: `bps`, `Kbps`, `Mbps`, `Gbps`

Sources: [src/inet/common/Units.h:1-500](), [src/inet/common/INETMath.h]()

## Key Directories and Entry Points

INET's source tree is organized by functionality:

| Directory | Purpose | Key Classes |
|-----------|---------|-------------|
| `src/inet/applications/` | Application layer protocols | `NetPerfMeter`, `TcpGenericServerApp`, `UdpBasicApp` |
| `src/inet/transportlayer/` | Transport protocols | `Udp`, `Tcp`, `Sctp` |
| `src/inet/networklayer/` | Network layer protocols | `Ipv4`, `Ipv6`, routing protocols |
| `src/inet/linklayer/` | Link layer protocols | `EtherMac`, `Ieee80211Mac`, `MacProtocolBase` |
| `src/inet/physicallayer/` | Physical layer models | Radio models, path loss, antenna models |
| `src/inet/common/` | Framework infrastructure | `Protocol`, `Units`, `INETDefs.h` |
| `src/inet/networklayer/configurator/` | Network configuration | `Ipv4NetworkConfigurator` |
| `tests/fingerprint/` | Validation tests | CSV test manifests, fingerprint baselines |
| `examples/` | Example simulations | 463 tested scenarios |
| `showcases/` | Feature demonstrations | 197 tested scenarios |
| `tutorials/` | Step-by-step guides | 53 tested scenarios |

Primary entry points for developers:
- **Framework initialization**: `src/inet/common/INETDefs.h` - version, macros, core definitions
- **Protocol registration**: `src/inet/common/Protocol.cc:88-178` - static protocol instances
- **Build configuration**: `.oppfeatures`, `src/makefrag` - feature and dependency management
- **Test execution**: `python/inet/main.py` - test orchestration

Sources: [src/inet/common/INETDefs.h:1-50](), [.oppfeatures:1-100](), [src/inet/common/Protocol.cc:88-178](), [Makefile:1-48]()

## Framework Statistics

INET Framework version 4.6.0 includes:

| Component | Count/Size |
|-----------|------------|
| Fingerprint test cases | 713+ (examples: 463, showcases: 197, tutorials: 53) |
| Protocol features | 50+ (configurable via `.oppfeatures`) |
| Network layers | 5 (Physical, Link, Network, Transport, Application) |
| MAC protocols | 10+ (Ethernet, IEEE 802.11, 802.15.4, X-MAC, B-MAC, etc.) |
| Routing protocols | 8+ (AODV, DSDV, GPSR, OSPF, BGP, EIGRP, etc.) |
| Lines of code | ~500,000+ |
| Supported OMNeT++ version | 6.2+ |

The framework is licensed under LGPL-3.0 and is actively maintained with continuous integration validating all test cases.

Sources: [src/inet/common/INETDefs.h:39-40](), [tests/fingerprint/examples.csv:1-10](), [tests/fingerprint/showcases.csv:1-10](), [tests/fingerprint/tutorials.csv:1-10]()

---

