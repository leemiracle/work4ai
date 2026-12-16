<!-- source: DeepWiki mcp.deepwiki.com · repo coreemu/core · page 2 Architecture · fetched 2026-11-22 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [daemon/core/api/__init__.py](daemon/core/api/__init__.py)
- [daemon/core/api/grpc/client.py](daemon/core/api/grpc/client.py)
- [daemon/core/api/grpc/events.py](daemon/core/api/grpc/events.py)
- [daemon/core/api/grpc/grpcutils.py](daemon/core/api/grpc/grpcutils.py)
- [daemon/core/api/grpc/server.py](daemon/core/api/grpc/server.py)
- [daemon/core/api/grpc/wrappers.py](daemon/core/api/grpc/wrappers.py)
- [daemon/core/emulator/coreemu.py](daemon/core/emulator/coreemu.py)
- [daemon/core/emulator/data.py](daemon/core/emulator/data.py)
- [daemon/core/emulator/session.py](daemon/core/emulator/session.py)
- [daemon/core/location/mobility.py](daemon/core/location/mobility.py)
- [daemon/core/nodes/base.py](daemon/core/nodes/base.py)
- [daemon/core/nodes/docker.py](daemon/core/nodes/docker.py)
- [daemon/core/nodes/interface.py](daemon/core/nodes/interface.py)
- [daemon/core/nodes/netclient.py](daemon/core/nodes/netclient.py)
- [daemon/core/nodes/network.py](daemon/core/nodes/network.py)
- [daemon/core/nodes/physical.py](daemon/core/nodes/physical.py)
- [daemon/core/nodes/podman.py](daemon/core/nodes/podman.py)
- [daemon/core/plugins/sdt.py](daemon/core/plugins/sdt.py)
- [daemon/core/utils.py](daemon/core/utils.py)
- [daemon/core/xml/corexml.py](daemon/core/xml/corexml.py)
- [daemon/proto/core/api/grpc/core.proto](daemon/proto/core/api/grpc/core.proto)
- [daemon/tests/test_grpc.py](daemon/tests/test_grpc.py)
- [daemon/tests/test_services.py](daemon/tests/test_services.py)

</details>



This document provides a comprehensive overview of CORE's system architecture, including its layered design, major subsystems, and component interactions. It focuses on the technical structure and key code entities that implement network emulation functionality.

For information about specific subsystems, see [Core Emulation Engine](#2.1), [API Layer](#2.2), [GUI System](#2.3), [EMANE Integration](#2.4), and [Service System](#2.5).

## System Overview

CORE implements a layered architecture that separates client interfaces, API services, core emulation logic, and system-level network primitives. The design enables distributed emulation, multiple client types, and extensible node and network models.

```mermaid
graph TB
    subgraph "Client Layer"
        GUI["CoreApp<br/>(Tkinter GUI)"]
        CLI["Command Line<br/>Tools"]
        PYTHON["Python Scripts<br/>(CoreGrpcClient)"]
    end
    
    subgraph "API Layer"
        GRPC_SERVER["CoreGrpcServer<br/>(core_pb2_grpc)"]
        PROTO_DEFS["Protocol Definitions<br/>(core.proto, services.proto)"]
        WRAPPERS["Data Wrappers<br/>(grpcutils.py)"]
    end
    
    subgraph "Core Engine"
        COREEMU["CoreEmu<br/>(session factory)"]
        SESSION["Session<br/>(emulation state)"]
        NODE_MGR["Node Management<br/>(NodeBase hierarchy)"]
        NET_MGR["Network Management<br/>(CoreNetwork, links)"]
    end
    
    subgraph "Backend Services"
        SERVICE_MGR["ServiceManager<br/>(process templates)"]
        EMANE_MGR["EmaneManager<br/>(wireless models)"]
        MOBILITY_MGR["MobilityManager<br/>(node movement)"]
        DISTRIBUTED["DistributedController<br/>(multi-host)"]
    end
    
    subgraph "System Layer"
        NETNS["Network Namespaces<br/>(vnoded/vcmd)"]
        BRIDGES["Linux Bridges<br/>(LinuxNetClient)"]
        TC["Traffic Control<br/>(netem/QoS)"]
    end
    
    GUI --> GRPC_SERVER
    CLI --> GRPC_SERVER
    PYTHON --> GRPC_SERVER
    
    GRPC_SERVER --> PROTO_DEFS
    GRPC_SERVER --> WRAPPERS
    WRAPPERS --> COREEMU
    
    COREEMU --> SESSION
    SESSION --> NODE_MGR
    SESSION --> NET_MGR
    SESSION --> SERVICE_MGR
    SESSION --> EMANE_MGR
    SESSION --> MOBILITY_MGR
    SESSION --> DISTRIBUTED
    
    NODE_MGR --> NETNS
    NET_MGR --> BRIDGES
    NET_MGR --> TC
```

**Sources:** [daemon/core/emulator/coreemu.py:16-57](), [daemon/core/emulator/session.py:88-147](), [daemon/core/api/grpc/server.py:98-123]()

## Core Components

### Session Management Architecture

The `Session` class serves as the central coordinator for all emulation activities. It maintains the complete state of an emulation including nodes, links, configuration, and lifecycle management.

```mermaid
graph TB
    subgraph "Session Lifecycle"
        DEFINITION["DEFINITION_STATE<br/>(add nodes/links)"]
        CONFIGURATION["CONFIGURATION_STATE<br/>(configure settings)"]
        INSTANTIATION["INSTANTIATION_STATE<br/>(start containers)"]
        RUNTIME["RUNTIME_STATE<br/>(active emulation)"]
        DATACOLLECT["DATACOLLECT_STATE<br/>(gather results)"]
        SHUTDOWN["SHUTDOWN_STATE<br/>(cleanup)"]
    end
    
    subgraph "Session State Management"
        SESSION_CLASS["Session"]
        STATE_HOOKS["HookManager<br/>(state transitions)"]
        BROADCAST_MGR["BroadcastManager<br/>(event distribution)"]
        OPTIONS["SessionConfig<br/>(emulation options)"]
    end
    
    subgraph "Component Managers"
        LINK_MGR["LinkManager<br/>(topology tracking)"]
        CTRL_NET_MGR["ControlNetManager<br/>(management networks)"]
        DISTRIBUTED_CTRL["DistributedController<br/>(multi-host coordination)"]
    end
    
    DEFINITION --> CONFIGURATION
    CONFIGURATION --> INSTANTIATION
    INSTANTIATION --> RUNTIME
    RUNTIME --> DATACOLLECT
    DATACOLLECT --> SHUTDOWN
    
    SESSION_CLASS --> STATE_HOOKS
    SESSION_CLASS --> BROADCAST_MGR
    SESSION_CLASS --> OPTIONS
    SESSION_CLASS --> LINK_MGR
    SESSION_CLASS --> CTRL_NET_MGR
    SESSION_CLASS --> DISTRIBUTED_CTRL
```

**Sources:** [daemon/core/emulator/session.py:125-147](), [daemon/core/emulator/session.py:695-750](), [daemon/core/emulator/session.py:983-1012]()

### Node Hierarchy

CORE implements a sophisticated node type hierarchy that supports various emulation scenarios from lightweight network containers to complex wireless networks.

```mermaid
graph TB
    subgraph "Node Base Classes"
        NODEBASE["NodeBase<br/>(abstract base)"]
        CORENETWORKBASE["CoreNetworkBase<br/>(network infrastructure)"]
        CORENODEBASE["CoreNodeBase<br/>(compute nodes)"]
    end
    
    subgraph "Compute Node Types"
        CORENODE["CoreNode<br/>(namespace container)"]
        DOCKERNODE["DockerNode<br/>(Docker container)"]
        PODMANNODE["PodmanNode<br/>(Podman container)"]
        PHYSICALNODE["PhysicalNode<br/>(real hardware)"]
        RJ45NODE["Rj45Node<br/>(physical interface)"]
    end
    
    subgraph "Network Node Types"
        CORENETWORK["CoreNetwork<br/>(Linux bridge)"]
        SWITCHNODE["SwitchNode<br/>(L2 switch)"]
        HUBNODE["HubNode<br/>(L1 hub)"]
        WLANNODE["WlanNode<br/>(wireless LAN)"]
        EMANENET["EmaneNet<br/>(EMANE network)"]
        WIRELESSNODE["WirelessNode<br/>(basic wireless)"]
        PTPNET["PtpNet<br/>(point-to-point)"]
        CTRLNET["CtrlNet<br/>(control network)"]
        GRETAPBRIDGE["GreTapBridge<br/>(GRE tunnel)"]
    end
    
    NODEBASE --> CORENETWORKBASE
    NODEBASE --> CORENODEBASE
    
    CORENODEBASE --> CORENODE
    CORENODEBASE --> DOCKERNODE
    CORENODEBASE --> PODMANNODE
    CORENODEBASE --> PHYSICALNODE
    CORENODEBASE --> RJ45NODE
    
    CORENETWORKBASE --> CORENETWORK
    CORENETWORK --> SWITCHNODE
    CORENETWORK --> HUBNODE
    CORENETWORK --> WLANNODE
    CORENETWORK --> EMANENET
    CORENETWORK --> WIRELESSNODE
    CORENETWORK --> PTPNET
    CORENETWORK --> CTRLNET
    CORENETWORK --> GRETAPBRIDGE
```

**Sources:** [daemon/core/nodes/base.py:120-173](), [daemon/core/nodes/base.py:377-448](), [daemon/core/nodes/network.py:190-224]()

## API Layer Architecture

The gRPC API provides the primary interface for all CORE interactions, supporting both synchronous operations and real-time event streaming.

```mermaid
graph LR
    subgraph "Client Side"
        GRPC_CLIENT["CoreGrpcClient<br/>(client.py)"]
        CLIENT_WRAPPERS["Client Wrappers<br/>(wrappers.py)"]
        STREAMERS["Event Streamers<br/>(MoveNodesStreamer, etc.)"]
    end
    
    subgraph "Protocol Layer"
        CORE_PROTO["core.proto<br/>(main service)"]
        SERVICES_PROTO["services.proto<br/>(service management)"]
        EMANE_PROTO["emane.proto<br/>(EMANE config)"]
        MOBILITY_PROTO["mobility.proto<br/>(movement)"]
        WLAN_PROTO["wlan.proto<br/>(wireless)"]
    end
    
    subgraph "Server Side"
        GRPC_SERVER["CoreGrpcServer<br/>(server.py)"]
        GRPC_UTILS["grpcutils<br/>(conversion logic)"]
        EVENT_STREAMER["EventStreamer<br/>(real-time events)"]
        XML_BRIDGE["XML Integration<br/>(session persistence)"]
    end
    
    subgraph "Core Integration"
        COREEMU_CLASS["CoreEmu<br/>(session factory)"]
        SESSION_INSTANCES["Session Instances<br/>(active emulations)"]
        BROADCAST_SYSTEM["BroadcastManager<br/>(event distribution)"]
    end
    
    GRPC_CLIENT --> CLIENT_WRAPPERS
    CLIENT_WRAPPERS --> CORE_PROTO
    CLIENT_WRAPPERS --> SERVICES_PROTO
    CLIENT_WRAPPERS --> EMANE_PROTO
    
    CORE_PROTO --> GRPC_SERVER
    SERVICES_PROTO --> GRPC_SERVER
    EMANE_PROTO --> GRPC_SERVER
    
    GRPC_SERVER --> GRPC_UTILS
    GRPC_SERVER --> EVENT_STREAMER
    GRPC_SERVER --> XML_BRIDGE
    
    GRPC_UTILS --> COREEMU_CLASS
    EVENT_STREAMER --> BROADCAST_SYSTEM
    COREEMU_CLASS --> SESSION_INSTANCES
    SESSION_INSTANCES --> BROADCAST_SYSTEM
```

**Sources:** [daemon/core/api/grpc/server.py:98-156](), [daemon/core/api/grpc/client.py:237-252](), [daemon/proto/core/api/grpc/core.proto:11-131]()

## Network Emulation Layer

CORE's network emulation capabilities are built on Linux networking primitives, providing scalable and realistic network simulation.

```mermaid
graph TB
    subgraph "Interface Management"
        CORE_INTERFACE["CoreInterface<br/>(virtual interfaces)"]
        VETH_PAIRS["VethPair<br/>(namespace links)"]
        TUNTAP["TunTap<br/>(EMANE interfaces)"]
        GRETAP["GreTap<br/>(tunnel interfaces)"]
    end
    
    subgraph "Bridge Infrastructure"
        LINUX_NET_CLIENT["LinuxNetClient<br/>(bridge commands)"]
        OVS_NET_CLIENT["OvsNetClient<br/>(OpenVSwitch)"]
        BRIDGE_MANAGEMENT["Bridge Management<br/>(attach/detach logic)"]
    end
    
    subgraph "Traffic Control"
        LINK_OPTIONS["LinkOptions<br/>(delay, loss, bandwidth)"]
        TC_COMMANDS["TC Commands<br/>(netem qdisc)"]
        NFTABLES_QUEUE["NftablesQueue<br/>(filtering rules)"]
    end
    
    subgraph "Link Management"
        LINK_MANAGER["LinkManager<br/>(topology tracking)"]
        CORE_LINK["CoreLink<br/>(link representation)"]
        LINK_DATA["LinkData<br/>(configuration state)"]
    end
    
    CORE_INTERFACE --> VETH_PAIRS
    CORE_INTERFACE --> TUNTAP
    CORE_INTERFACE --> GRETAP
    
    LINUX_NET_CLIENT --> BRIDGE_MANAGEMENT
    OVS_NET_CLIENT --> BRIDGE_MANAGEMENT
    
    LINK_OPTIONS --> TC_COMMANDS
    TC_COMMANDS --> NFTABLES_QUEUE
    
    LINK_MANAGER --> CORE_LINK
    CORE_LINK --> LINK_DATA
    CORE_LINK --> CORE_INTERFACE
```

**Sources:** [daemon/core/nodes/interface.py:74-132](), [daemon/core/nodes/netclient.py:12-24](), [daemon/core/emulator/links.py](), [daemon/core/nodes/network.py:32-177]()

## Service Management System

CORE's service system provides process lifecycle management within emulated nodes, supporting both built-in and custom services.

| Component | Purpose | Key Classes |
|-----------|---------|-------------|
| Service Manager | Service discovery and instantiation | `ServiceManager` |
| Service Base | Abstract service interface | `CoreService`, `CustomCoreService` |
| Service Dependencies | Dependency resolution and startup ordering | `ServiceDependencies` |
| Service Templates | Configuration file generation | Template rendering system |
| Service Validation | Health checking and monitoring | Validation modes and timers |

**Sources:** [daemon/core/services/manager.py](), [daemon/core/services/base.py](), [daemon/core/services/dependencies.py]()

## Data Flow Patterns

CORE implements several key data flow patterns for different operational aspects:

### Event Broadcasting

```mermaid
sequenceDiagram
    participant S as "Session"
    participant BM as "BroadcastManager"
    participant ES as "EventStreamer"
    participant GC as "gRPC Client"
    
    S->>BM: broadcast_node(node_data)
    BM->>ES: send(event_data)
    ES->>GC: yield Event
    
    S->>BM: broadcast_link(link_data)
    BM->>ES: send(event_data)
    ES->>GC: yield Event
    
    S->>BM: broadcast_alert(alert_data)
    BM->>ES: send(event_data)
    ES->>GC: yield Event
```

### Node Creation Flow

```mermaid
sequenceDiagram
    participant GS as "CoreGrpcServer"
    participant S as "Session"
    participant NC as "Node Class"
    participant SM as "ServiceManager"
    
    GS->>S: add_node(class, options)
    S->>NC: __init__(session, options)
    NC->>NC: startup()
    NC->>SM: start_services()
    S->>S: broadcast_node(node)
```

**Sources:** [daemon/core/emulator/session.py:457-508](), [daemon/core/emulator/broadcast.py](), [daemon/core/api/grpc/events.py:13-26]()

---

