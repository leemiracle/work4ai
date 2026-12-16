# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [daemon/core/api/grpc/client.py](daemon/core/api/grpc/client.py)
- [daemon/core/api/grpc/events.py](daemon/core/api/grpc/events.py)
- [daemon/core/api/grpc/grpcutils.py](daemon/core/api/grpc/grpcutils.py)
- [daemon/core/api/grpc/server.py](daemon/core/api/grpc/server.py)
- [daemon/core/api/grpc/wrappers.py](daemon/core/api/grpc/wrappers.py)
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
- [docs/devguide.md](docs/devguide.md)
- [docs/grpc.md](docs/grpc.md)
- [docs/gui.md](docs/gui.md)
- [docs/hitl.md](docs/hitl.md)
- [docs/index.md](docs/index.md)
- [docs/python.md](docs/python.md)

</details>



## Purpose and Scope

CORE (Common Open Research Emulator) is a network emulation platform that creates virtual networks using Linux containers and network namespaces. This document provides an architectural overview of the CORE system, covering the core emulation engine, API layers, node hierarchy, and session management. 

For information about specific GUI development, see [GUI Development](#4.3). For details about testing frameworks, see [Testing Framework](#4.2). For advanced deployment topics, see [Distributed Emulation](#5.1).

## System Architecture

CORE follows a layered client-server architecture where multiple clients can connect to a central daemon that manages network emulation sessions. The system is implemented primarily in Python with protocol buffer-based gRPC communication.

```mermaid
graph TB
    subgraph "Client Layer"
        GUI["CoreGUI<br/>Tkinter Application"]
        CLI["Python Scripts<br/>Direct API Usage"]
        GRPC_CLIENT["CoreGrpcClient<br/>API Wrapper"]
    end
    
    subgraph "API Layer"
        GRPC_SERVER["CoreGrpcServer<br/>core/api/grpc/server.py"]
        PROTO["core.proto<br/>Protocol Definitions"]
        UTILS["grpcutils<br/>Data Conversion"]
    end
    
    subgraph "Core Engine"
        COREEMU["CoreEmu<br/>core/emulator/coreemu.py"]
        SESSION["Session<br/>core/emulator/session.py"]
        NODES["Node Management<br/>core/nodes/"]
        NETWORKS["Network Management<br/>Linux Bridges/OVS"]
    end
    
    subgraph "System Layer"
        NAMESPACES["Network Namespaces<br/>vnoded/vcmd"]
        CONTAINERS["Containers<br/>Docker/Podman"]
        EMANE["EMANE<br/>Wireless Emulation"]
    end
    
    GUI --> GRPC_CLIENT
    CLI --> GRPC_CLIENT
    GRPC_CLIENT --> GRPC_SERVER
    GRPC_SERVER --> UTILS
    GRPC_SERVER --> COREEMU
    COREEMU --> SESSION
    SESSION --> NODES
    SESSION --> NETWORKS
    NODES --> NAMESPACES
    NODES --> CONTAINERS
    SESSION --> EMANE
```

**Sources:** [daemon/core/api/grpc/server.py:98-123](), [daemon/core/emulator/session.py:88-147](), [daemon/core/api/grpc/client.py:237-252]()

## Core Components

The CORE system consists of several key components that work together to provide network emulation capabilities:

### Session Management

The `Session` class serves as the central coordinator for network emulation instances. Each session maintains its own isolated network topology and manages the complete lifecycle from definition through runtime to shutdown.

```mermaid
graph LR
    subgraph "Session Core"
        SESSION["Session<br/>session.py:88"]
        NODES_DICT["nodes: dict[int, NodeBase]<br/>session.py:118"]
        LINK_MGR["LinkManager<br/>session.py:122"]
        STATE["state: EventTypes<br/>session.py:125"]
    end
    
    subgraph "Session Managers"
        MOBILITY["MobilityManager<br/>session.py:143"]
        EMANE_MGR["EmaneManager<br/>session.py:144"]
        SERVICE_MGR["ServiceManager<br/>session.py:145"]
        BROADCAST["BroadcastManager<br/>session.py:137"]
    end
    
    subgraph "External Systems"
        DISTRIBUTED["DistributedController<br/>session.py:133"]
        SDT["Sdt<br/>session.py:146"]
        CONTROL_NET["ControlNetManager<br/>session.py:136"]
    end
    
    SESSION --> NODES_DICT
    SESSION --> LINK_MGR
    SESSION --> STATE
    SESSION --> MOBILITY
    SESSION --> EMANE_MGR
    SESSION --> SERVICE_MGR
    SESSION --> BROADCAST
    SESSION --> DISTRIBUTED
    SESSION --> SDT
    SESSION --> CONTROL_NET
```

**Sources:** [daemon/core/emulator/session.py:88-147](), [daemon/core/emulator/links.py](), [daemon/core/emulator/broadcast.py]()

### Node Hierarchy

CORE implements a comprehensive node hierarchy supporting different types of network elements:

```mermaid
graph TB
    subgraph "Base Classes"
        NODEBASE["NodeBase<br/>nodes/base.py:120"]
        CORE_NODE_BASE["CoreNodeBase<br/>nodes/base.py:377"]
        CORE_NETWORK_BASE["CoreNetworkBase<br/>nodes/base.py"]
    end
    
    subgraph "Compute Nodes"
        CORE_NODE["CoreNode<br/>nodes/base.py:560"]
        DOCKER_NODE["DockerNode<br/>nodes/docker.py:64"]
        PODMAN_NODE["PodmanNode<br/>nodes/podman.py"]
        PHYSICAL_NODE["PhysicalNode<br/>nodes/physical.py"]
    end
    
    subgraph "Network Nodes"
        CORE_NETWORK["CoreNetwork<br/>nodes/network.py:190"]
        SWITCH_NODE["SwitchNode<br/>nodes/network.py"]
        HUB_NODE["HubNode<br/>nodes/network.py"]
        WLAN_NODE["WlanNode<br/>nodes/network.py"]
        EMANE_NET["EmaneNet<br/>emane/nodes.py"]
    end
    
    NODEBASE --> CORE_NODE_BASE
    NODEBASE --> CORE_NETWORK_BASE
    CORE_NODE_BASE --> CORE_NODE
    CORE_NODE_BASE --> DOCKER_NODE
    CORE_NODE_BASE --> PODMAN_NODE
    CORE_NODE_BASE --> PHYSICAL_NODE
    CORE_NETWORK_BASE --> CORE_NETWORK
    CORE_NETWORK --> SWITCH_NODE
    CORE_NETWORK --> HUB_NODE
    CORE_NETWORK --> WLAN_NODE
    CORE_NETWORK_BASE --> EMANE_NET
```

**Sources:** [daemon/core/nodes/base.py:120-190](), [daemon/core/nodes/network.py:190-225](), [daemon/core/nodes/docker.py:64-98]()

## Session Lifecycle

CORE sessions follow a well-defined state machine that governs the emulation lifecycle:

```mermaid
stateDiagram-v2
    [*] --> DEFINITION
    DEFINITION --> CONFIGURATION: add_node()/add_link()
    CONFIGURATION --> INSTANTIATION: set_state(INSTANTIATION_STATE)
    INSTANTIATION --> RUNTIME: instantiate()
    RUNTIME --> DATACOLLECT: data_collect()
    DATACOLLECT --> SHUTDOWN: shutdown()
    SHUTDOWN --> [*]
    
    note right of DEFINITION
        EventTypes.DEFINITION_STATE
        session.py:538
    end note
    
    note right of RUNTIME
        EventTypes.RUNTIME_STATE
        session.py:1011
    end note
```

**Sources:** [daemon/core/emulator/session.py:695-711](), [daemon/core/emulator/session.py:983-1012](), [daemon/core/emulator/enumerations.py]()

## gRPC API Layer

The gRPC API provides the primary interface for external clients to interact with CORE:

```mermaid
graph TB
    subgraph "Client Side"
        CLIENT_WRAPPER["CoreGrpcClient<br/>api/grpc/client.py:237"]
        CLIENT_STREAM["Event Streaming<br/>client.py:370-391"]
        WRAPPERS["Data Wrappers<br/>api/grpc/wrappers.py"]
    end
    
    subgraph "Protocol Layer"
        CORE_PROTO["core.proto<br/>proto/core/api/grpc/core.proto"]
        SERVICE_DEFS["CoreApi Service<br/>core.proto:11-131"]
        MESSAGE_TYPES["Request/Response Messages<br/>core.proto:133-704"]
    end
    
    subgraph "Server Side"
        GRPC_SERVER["CoreGrpcServer<br/>api/grpc/server.py:98"]
        HANDLERS["RPC Method Handlers<br/>server.py:234-850"]
        GRPC_UTILS["grpcutils<br/>api/grpc/grpcutils.py"]
    end
    
    subgraph "Core Integration"
        COREEMU["CoreEmu<br/>server.py:107"]
        SESSION_MGR["Session Management<br/>server.py:142-156"]
        EVENT_STREAM["EventStreamer<br/>api/grpc/events.py"]
    end
    
    CLIENT_WRAPPER --> WRAPPERS
    WRAPPERS --> CORE_PROTO
    CORE_PROTO --> SERVICE_DEFS
    SERVICE_DEFS --> GRPC_SERVER
    GRPC_SERVER --> HANDLERS
    HANDLERS --> GRPC_UTILS
    GRPC_UTILS --> COREEMU
    COREEMU --> SESSION_MGR
    GRPC_SERVER --> EVENT_STREAM
```

**Sources:** [daemon/core/api/grpc/server.py:98-156](), [daemon/proto/core/api/grpc/core.proto:11-131](), [daemon/core/api/grpc/client.py:237-268]()

## Node Creation and Management

The system uses a factory pattern for node creation with type-specific options and configuration:

```mermaid
graph LR
    subgraph "Node Factory"
        NODE_TYPES["NODES: dict[NodeTypes, type[NodeBase]]<br/>session.py:63-76"]
        GET_NODE_CLASS["get_node_class()<br/>session.py:148-159"]
        CREATE_NODE["create_node()<br/>session.py:879-926"]
    end
    
    subgraph "Node Options"
        NODE_OPTIONS["NodeOptions<br/>nodes/base.py:98"]
        CORE_NODE_OPTIONS["CoreNodeOptions<br/>nodes/base.py:110"]
        DOCKER_OPTIONS["DockerOptions<br/>nodes/docker.py:27"]
    end
    
    subgraph "Node Instance"
        STARTUP["node.startup()<br/>nodes/base.py:174"]
        INTERFACES["node.ifaces: dict[int, CoreInterface]<br/>nodes/base.py:148"]
        SERVICES["node.services: dict[str, CoreService]<br/>nodes/base.py:400"]
    end
    
    NODE_TYPES --> GET_NODE_CLASS
    GET_NODE_CLASS --> CREATE_NODE
    NODE_OPTIONS --> CREATE_NODE
    CORE_NODE_OPTIONS --> CREATE_NODE
    DOCKER_OPTIONS --> CREATE_NODE
    CREATE_NODE --> STARTUP
    STARTUP --> INTERFACES
    STARTUP --> SERVICES
```

**Sources:** [daemon/core/emulator/session.py:63-76](), [daemon/core/emulator/session.py:879-926](), [daemon/core/nodes/base.py:98-118]()

## Network Interface Management

CORE manages network connectivity through a sophisticated interface system that supports various Linux networking constructs:

```mermaid
graph TB
    subgraph "Interface Creation"
        CREATE_IFACE["node.create_iface()<br/>nodes/base.py:259-308"]
        CORE_INTERFACE["CoreInterface<br/>nodes/interface.py:74"]
        IFACE_DATA["InterfaceData<br/>emulator/data.py:99"]
    end
    
    subgraph "Network Attachment"
        ADOPT_IFACE["node.adopt_iface()<br/>nodes/base.py:192"]
        NET_CLIENT["LinuxNetClient<br/>nodes/netclient.py:12"]
        BRIDGE_ATTACH["net.attach()<br/>nodes/network.py:298"]
    end
    
    subgraph "Link Configuration"
        LINK_OPTIONS["LinkOptions<br/>emulator/data.py:134"]
        TC_CMD["tc_cmd()<br/>nodes/interface.py:40"]
        SET_CONFIG["iface.set_config()<br/>nodes/interface.py"]
    end
    
    CREATE_IFACE --> CORE_INTERFACE
    IFACE_DATA --> CREATE_IFACE
    CORE_INTERFACE --> ADOPT_IFACE
    ADOPT_IFACE --> NET_CLIENT
    NET_CLIENT --> BRIDGE_ATTACH
    LINK_OPTIONS --> TC_CMD
    TC_CMD --> SET_CONFIG
```

**Sources:** [daemon/core/nodes/base.py:259-308](), [daemon/core/nodes/interface.py:74-132](), [daemon/core/nodes/netclient.py:12-24]()

---

# Page: Architecture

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

# Page: Core Emulation Engine

# Core Emulation Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [daemon/core/api/__init__.py](daemon/core/api/__init__.py)
- [daemon/core/emulator/coreemu.py](daemon/core/emulator/coreemu.py)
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
- [daemon/tests/test_services.py](daemon/tests/test_services.py)

</details>



The Core Emulation Engine is the central orchestration system that manages CORE network emulation sessions. It handles the creation, configuration, and lifecycle of virtual network topologies consisting of nodes, links, and interfaces. The engine provides session state management, node instantiation across multiple container technologies, network topology control, and distributed emulation capabilities.

For information about the gRPC API that communicates with this engine, see [API Layer](#2.2). For GUI interactions with the engine, see [GUI System](#2.3). For EMANE wireless integration, see [EMANE Integration](#2.4).

## Architecture Overview

The Core Emulation Engine follows a layered architecture with clear separation between session management, node hierarchies, and network topology control.

```mermaid
graph TB
    subgraph "CoreEmu Factory"
        COREEMU["CoreEmu"]
        SVCMGR["ServiceManager"]
        EMANEMGR["EmaneModelManager"]
    end
    
    subgraph "Session Layer"
        SESSION["Session"]
        SESSIONCONFIG["SessionConfig"]
        HOOKS["HookManager"]
        BROADCAST["BroadcastManager"]
    end
    
    subgraph "Node Management"
        NODEBASE["NodeBase"]
        CORENODE["CoreNode"]
        CORENETBASE["CoreNetworkBase"]
        DOCKERNODE["DockerNode"]
        PHYSNODE["PhysicalNode"]
    end
    
    subgraph "Network Infrastructure"
        LINKMGR["LinkManager"]
        CORELINK["CoreLink"]
        IFACE["CoreInterface"]
        NETCLIENT["LinuxNetClient"]
    end
    
    subgraph "State Management"
        EVENTTYPES["EventTypes"]
        MOBILITY["MobilityManager"]
        LOCATION["GeoLocation"]
        EVENTLOOP["EventLoop"]
    end
    
    COREEMU --> SESSION
    SESSION --> SESSIONCONFIG
    SESSION --> HOOKS
    SESSION --> BROADCAST
    SESSION --> NODEBASE
    SESSION --> LINKMGR
    SESSION --> MOBILITY
    SESSION --> LOCATION
    SESSION --> EVENTLOOP
    
    NODEBASE --> CORENODE
    NODEBASE --> CORENETBASE
    NODEBASE --> DOCKERNODE
    NODEBASE --> PHYSNODE
    
    LINKMGR --> CORELINK
    CORELINK --> IFACE
    IFACE --> NETCLIENT
    
    style SESSION fill:#e8f5e8
    style NODEBASE fill:#e1f5fe
    style LINKMGR fill:#f3e5f5
```

**Core Emulation Engine Component Architecture**

Sources: [daemon/core/emulator/coreemu.py:16-146](), [daemon/core/emulator/session.py:88-147](), [daemon/core/nodes/base.py:120-176]()

## Session Management

The `Session` class serves as the primary container for all emulation state and provides the main interface for managing network topologies.

```mermaid
graph TB
    subgraph "Session Components"
        SESSION["Session"]
        NODES["nodes: dict[int, NodeBase]"]
        PTPNODES["ptp_nodes: dict[int, PtpNet]"]
        CTRLNODES["control_nodes: dict[int, CtrlNet]"]
        LINKMGR["link_manager: LinkManager"]
        STATE["state: EventTypes"]
    end
    
    subgraph "Management Systems"
        DISTRIBUTED["distributed: DistributedController"]
        CTRLNETMGR["control_net_manager: ControlNetManager"]
        MOBILITY["mobility: MobilityManager"]
        EMANE["emane: EmaneManager"]
        SVCMGR["service_manager: ServiceManager"]
    end
    
    subgraph "Utilities"
        BROADCAST["broadcast_manager: BroadcastManager"]
        HOOKS["hook_manager: HookManager"]
        LOCATION["location: GeoLocation"]
        EVENTLOOP["event_loop: EventLoop"]
    end
    
    SESSION --> NODES
    SESSION --> PTPNODES
    SESSION --> CTRLNODES
    SESSION --> LINKMGR
    SESSION --> STATE
    SESSION --> DISTRIBUTED
    SESSION --> CTRLNETMGR
    SESSION --> MOBILITY
    SESSION --> EMANE
    SESSION --> SVCMGR
    SESSION --> BROADCAST
    SESSION --> HOOKS
    SESSION --> LOCATION
    SESSION --> EVENTLOOP
    
    style SESSION fill:#e8f5e8
    style NODES fill:#fff2cc
    style LINKMGR fill:#f3e5f5
```

**Session Internal Structure**

The session maintains several key data structures:

| Component | Type | Purpose |
|-----------|------|---------|
| `nodes` | `dict[int, NodeBase]` | All nodes and network devices |
| `ptp_nodes` | `dict[int, PtpNet]` | Point-to-point network bridges |
| `control_nodes` | `dict[int, CtrlNet]` | Control network interfaces |
| `link_manager` | `LinkManager` | Network topology and link state |
| `state` | `EventTypes` | Current session lifecycle state |

Sources: [daemon/core/emulator/session.py:103-147](), [daemon/core/emulator/session.py:117-123]()

## Node Hierarchy

The engine supports multiple node types through a class hierarchy that provides different virtualization technologies and network device emulation.

```mermaid
graph TB
    subgraph "Base Classes"
        NODEBASE["NodeBase<br/>(Abstract)"]
        CORENODEBASE["CoreNodeBase<br/>(Abstract)"]
        CORENETBASE["CoreNetworkBase<br/>(Abstract)"]
    end
    
    subgraph "Compute Nodes"
        CORENODE["CoreNode<br/>(vnoded)"]
        DOCKERNODE["DockerNode<br/>(Docker)"]
        PODMANNODE["PodmanNode<br/>(Podman)"]
        PHYSNODE["PhysicalNode<br/>(Remote)"]
    end
    
    subgraph "Network Devices"
        SWITCHNODE["SwitchNode<br/>(L2 Switch)"]
        HUBNODE["HubNode<br/>(L1 Hub)"]
        WLANNODE["WlanNode<br/>(Wireless)"]
        PTPNET["PtpNet<br/>(Point-to-Point)"]
        CTRLNET["CtrlNet<br/>(Control)"]
    end
    
    subgraph "Physical Interfaces"
        RJ45NODE["Rj45Node<br/>(Physical Interface)"]
        TUNNELNODE["TunnelNode<br/>(GRE Tunnel)"]
    end
    
    NODEBASE --> CORENODEBASE
    NODEBASE --> CORENETBASE
    NODEBASE --> RJ45NODE
    
    CORENODEBASE --> CORENODE
    CORENODEBASE --> DOCKERNODE
    CORENODEBASE --> PODMANNODE
    CORENODEBASE --> PHYSNODE
    
    CORENETBASE --> SWITCHNODE
    CORENETBASE --> HUBNODE
    CORENETBASE --> WLANNODE
    CORENETBASE --> PTPNET
    CORENETBASE --> CTRLNET
    CORENETBASE --> TUNNELNODE
    
    style NODEBASE fill:#e1f5fe
    style CORENODE fill:#e8f5e8
    style SWITCHNODE fill:#f3e5f5
```

**Node Type Hierarchy**

The `NODES` mapping in `Session` associates `NodeTypes` enum values with concrete classes:

```python
NODES: dict[NodeTypes, type[NodeBase]] = {
    NodeTypes.DEFAULT: CoreNode,
    NodeTypes.PHYSICAL: PhysicalNode,
    NodeTypes.SWITCH: SwitchNode,
    NodeTypes.HUB: HubNode,
    NodeTypes.WIRELESS_LAN: WlanNode,
    NodeTypes.DOCKER: DockerNode,
    NodeTypes.PODMAN: PodmanNode,
    # ... additional mappings
}
```

Sources: [daemon/core/emulator/session.py:63-76](), [daemon/core/nodes/base.py:120-190](), [daemon/core/nodes/network.py:190-297]()

## State Machine and Lifecycle

The emulation engine follows a defined state machine for session lifecycle management, transitioning through distinct phases from topology definition to runtime execution.

```mermaid
graph LR
    DEFINITION["DEFINITION_STATE<br/>Topology Building"]
    CONFIGURATION["CONFIGURATION_STATE<br/>Parameter Setup"]
    INSTANTIATION["INSTANTIATION_STATE<br/>Node Bootstrap"]
    RUNTIME["RUNTIME_STATE<br/>Active Emulation"]
    DATACOLLECT["DATACOLLECT_STATE<br/>Cleanup Start"]
    SHUTDOWN["SHUTDOWN_STATE<br/>Session End"]
    
    DEFINITION --> CONFIGURATION
    CONFIGURATION --> INSTANTIATION
    INSTANTIATION --> RUNTIME
    RUNTIME --> DATACOLLECT
    DATACOLLECT --> SHUTDOWN
    
    RUNTIME -.-> RUNTIME
    CONFIGURATION -.-> DEFINITION
    
    style DEFINITION fill:#fff2cc
    style RUNTIME fill:#e8f5e8
    style SHUTDOWN fill:#ffebee
```

**Session State Transitions**

State transitions trigger hooks and broadcast events:

| State | Node Behavior | Network Behavior |
|-------|---------------|------------------|
| `DEFINITION_STATE` | Nodes created but not started | Links defined but not configured |
| `CONFIGURATION_STATE` | Services configured | Link parameters set |
| `INSTANTIATION_STATE` | Node containers launched | Interfaces created and connected |
| `RUNTIME_STATE` | Services running | Network fully operational |
| `DATACOLLECT_STATE` | Services stopping | Links being torn down |
| `SHUTDOWN_STATE` | Containers destroyed | All network state cleared |

Sources: [daemon/core/emulator/session.py:695-711](), [daemon/core/emulator/session.py:983-1012]()

## Network Topology Management

The engine manages network topology through the `LinkManager` and `CoreLink` classes, which handle the creation and configuration of virtual network connections.

```mermaid
graph TB
    subgraph "Link Management"
        LINKMGR["LinkManager"]
        CORELINK["CoreLink"]
        LINKDATA["LinkData"]
        LINKOPTIONS["LinkOptions"]
    end
    
    subgraph "Interface Layer"
        IFACE1["CoreInterface<br/>(node1)"]
        IFACE2["CoreInterface<br/>(node2)"]
        PTP["PtpNet<br/>(bridge)"]
    end
    
    subgraph "Network Client"
        NETCLIENT["LinuxNetClient"]
        OVSNETCLIENT["OvsNetClient"]
        VETH["veth pair"]
        BRIDGE["Linux bridge"]
    end
    
    LINKMGR --> CORELINK
    CORELINK --> LINKDATA
    CORELINK --> LINKOPTIONS
    CORELINK --> IFACE1
    CORELINK --> IFACE2
    CORELINK --> PTP
    
    IFACE1 --> NETCLIENT
    IFACE2 --> NETCLIENT
    PTP --> NETCLIENT
    
    NETCLIENT --> VETH
    NETCLIENT --> BRIDGE
    NETCLIENT -.-> OVSNETCLIENT
    
    style LINKMGR fill:#f3e5f5
    style CORELINK fill:#e8f5e8
    style NETCLIENT fill:#e1f5fe
```

**Network Topology Components**

The `Session.add_link()` method orchestrates link creation:

1. **Interface Creation**: `node.create_iface()` creates `CoreInterface` objects
2. **Bridge Assignment**: `PtpNet` provides L2 connectivity between interfaces  
3. **Network Configuration**: `LinuxNetClient` executes system network commands
4. **Link Tracking**: `LinkManager.add()` maintains topology state

Sources: [daemon/core/emulator/session.py:217-281](), [daemon/core/emulator/session.py:324-355](), [daemon/core/nodes/interface.py:74-355]()

## Interface and Link Management

Network interfaces provide the connection points between nodes and implement traffic shaping and network emulation features.

```mermaid
graph TB
    subgraph "Interface Types"
        COREIFACE["CoreInterface<br/>(Standard)"]
        GRETAP["GreTap<br/>(Tunnel)"]
        TUNTAP["TunTap<br/>(EMANE)"]
    end
    
    subgraph "Interface Properties"
        IP4S["ip4s: list[IPNetwork]"]
        IP6S["ip6s: list[IPNetwork]"]
        MAC["mac: EUI"]
        MTU["mtu: int"]
        OPTIONS["options: LinkOptions"]
    end
    
    subgraph "Traffic Control"
        BANDWIDTH["bandwidth"]
        DELAY["delay"]
        LOSS["loss"]
        JITTER["jitter"]
        TC["tc command"]
    end
    
    COREIFACE --> IP4S
    COREIFACE --> IP6S
    COREIFACE --> MAC
    COREIFACE --> MTU
    COREIFACE --> OPTIONS
    
    OPTIONS --> BANDWIDTH
    OPTIONS --> DELAY
    OPTIONS --> LOSS
    OPTIONS --> JITTER
    
    BANDWIDTH --> TC
    DELAY --> TC
    LOSS --> TC
    JITTER --> TC
    
    style COREIFACE fill:#e8f5e8
    style OPTIONS fill:#f3e5f5
    style TC fill:#e1f5fe
```

**Interface Configuration and Traffic Control**

The `CoreInterface.set_config()` method applies traffic control using Linux `tc` commands:

```python
def tc_cmd(name: str, options: LinkOptions, mtu: int) -> str:
    netem = ""
    if options.bandwidth is not None:
        bw = options.bandwidth / 1000
        netem += f" rate {bw}kbit"
    if options.delay is not None:
        netem += f" delay {options.delay}us"
    # ... additional netem parameters
    return f"{TC} qdisc replace dev {name} root handle 10: netem {netem}"
```

Sources: [daemon/core/nodes/interface.py:40-72](), [daemon/core/nodes/interface.py:296-332](), [daemon/core/nodes/interface.py:74-132]()

## Container and Distributed Support

The engine supports multiple container technologies and distributed emulation across multiple physical hosts.

```mermaid
graph TB
    subgraph "Container Technologies"
        VNODED["vnoded<br/>(Network Namespaces)"]
        DOCKER["Docker<br/>(Containers)"]
        PODMAN["Podman<br/>(Containers)"]
    end
    
    subgraph "Node Implementation"
        CORENODE["CoreNode"]
        DOCKERNODE["DockerNode"]
        PODMANNODE["PodmanNode"]
        PHYSNODE["PhysicalNode"]
    end
    
    subgraph "Distributed System"
        DISTCTRL["DistributedController"]
        DISTSERVER["DistributedServer"]
        GRETUNNEL["GRE Tunnels"]
    end
    
    subgraph "Command Execution"
        VCMD["vcmd<br/>(namespace)"]
        DOCKEREXEC["docker exec"]
        PODMANEXEC["podman exec"]
        REMOTECMD["ssh + remote_cmd"]
    end
    
    CORENODE --> VNODED
    DOCKERNODE --> DOCKER
    PODMANNODE --> PODMAN
    PHYSNODE --> DISTSERVER
    
    CORENODE --> VCMD
    DOCKERNODE --> DOCKEREXEC
    PODMANNODE --> PODMANEXEC
    PHYSNODE --> REMOTECMD
    
    DISTCTRL --> DISTSERVER
    DISTSERVER --> GRETUNNEL
    
    style CORENODE fill:#e8f5e8
    style DISTCTRL fill:#f3e5f5
    style VNODED fill:#e1f5fe
```

**Container Command Execution Patterns**

Each node type implements different command execution strategies:

| Node Type | Execution Method | Implementation |
|-----------|------------------|----------------|
| `CoreNode` | `vcmd` + namespace | `VCMD -c {ctrlchnlname} -- {args}` |
| `DockerNode` | Docker exec | `docker exec {name} {args}` |
| `PodmanNode` | Podman exec | `podman exec {name} {args}` |
| `PhysicalNode` | SSH remote | `server.remote_cmd(args)` |

Sources: [daemon/core/nodes/base.py:700-728](), [daemon/core/nodes/docker.py:108-135](), [daemon/core/nodes/podman.py:106-128](), [daemon/core/nodes/physical.py:255-284]()

---

# Page: API Layer

# API Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [daemon/core/api/grpc/client.py](daemon/core/api/grpc/client.py)
- [daemon/core/api/grpc/events.py](daemon/core/api/grpc/events.py)
- [daemon/core/api/grpc/grpcutils.py](daemon/core/api/grpc/grpcutils.py)
- [daemon/core/api/grpc/server.py](daemon/core/api/grpc/server.py)
- [daemon/core/api/grpc/wrappers.py](daemon/core/api/grpc/wrappers.py)
- [daemon/core/emulator/data.py](daemon/core/emulator/data.py)
- [daemon/core/xml/corexml.py](daemon/core/xml/corexml.py)
- [daemon/proto/core/api/grpc/core.proto](daemon/proto/core/api/grpc/core.proto)
- [daemon/tests/test_grpc.py](daemon/tests/test_grpc.py)
- [docs/devguide.md](docs/devguide.md)
- [docs/grpc.md](docs/grpc.md)
- [docs/gui.md](docs/gui.md)
- [docs/hitl.md](docs/hitl.md)
- [docs/index.md](docs/index.md)
- [docs/python.md](docs/python.md)

</details>



## Purpose and Scope

The API Layer provides the primary interface for external clients to interact with the CORE emulation engine. It serves as the communication bridge between client applications (such as the GUI, CLI tools, and custom scripts) and the core emulation functionality. The API Layer handles request processing, data serialization, event streaming, and session persistence through multiple interface protocols.

For information about the core emulation engine that this API controls, see [Core Emulation Engine](#2.1). For details about GUI-specific functionality, see [GUI System](#2.3).

## Architecture Overview

The API Layer consists of several interconnected components that work together to provide comprehensive access to CORE's functionality:

### API Layer Component Architecture

```mermaid
graph TB
    subgraph "Client Interfaces"
        GRPC_CLIENT["CoreGrpcClient"]
        GUI_CLIENT["GUI Backend"]
        PYTHON_SCRIPTS["Python Scripts"]
    end
    
    subgraph "Protocol Layer"
        CORE_PROTO["core.proto<br/>Main Service"]
        SERVICES_PROTO["services.proto<br/>Service Management"]
        EMANE_PROTO["emane.proto<br/>EMANE Config"]
        MOBILITY_PROTO["mobility.proto<br/>Mobility Control"]
        WLAN_PROTO["wlan.proto<br/>Wireless Config"]
    end
    
    subgraph "Server Implementation"
        GRPC_SERVER["CoreGrpcServer<br/>Main API Service"]
        EVENT_STREAMER["EventStreamer<br/>Real-time Events"]
        GRPC_UTILS["grpcutils<br/>Data Conversion"]
    end
    
    subgraph "Persistence Layer"
        XML_WRITER["CoreXmlWriter<br/>Session Export"]
        XML_READER["CoreXmlReader<br/>Session Import"]
    end
    
    subgraph "Core Integration"
        COREEMU["CoreEmu<br/>Session Factory"]
        SESSION["Session<br/>Emulation State"]
    end
    
    GRPC_CLIENT --> CORE_PROTO
    GUI_CLIENT --> CORE_PROTO
    PYTHON_SCRIPTS --> CORE_PROTO
    
    CORE_PROTO --> GRPC_SERVER
    SERVICES_PROTO --> GRPC_SERVER
    EMANE_PROTO --> GRPC_SERVER
    MOBILITY_PROTO --> GRPC_SERVER
    WLAN_PROTO --> GRPC_SERVER
    
    GRPC_SERVER --> EVENT_STREAMER
    GRPC_SERVER --> GRPC_UTILS
    GRPC_SERVER --> XML_WRITER
    XML_READER --> GRPC_SERVER
    
    GRPC_SERVER --> COREEMU
    COREEMU --> SESSION
    SESSION --> EVENT_STREAMER
```

Sources: [daemon/core/api/grpc/server.py:98-156](), [daemon/proto/core/api/grpc/core.proto:11-131](), [daemon/core/api/grpc/client.py:237-252]()

## gRPC Service Implementation

The `CoreGrpcServer` class implements the main API service, inheriting from the auto-generated `core_pb2_grpc.CoreApiServicer`. It provides comprehensive access to all CORE functionality through a standardized gRPC interface.

### Core Service Methods

```mermaid
graph LR
    subgraph "Session Management"
        CREATE_SESSION["CreateSession"]
        START_SESSION["StartSession"] 
        STOP_SESSION["StopSession"]
        DELETE_SESSION["DeleteSession"]
        GET_SESSIONS["GetSessions"]
    end
    
    subgraph "Node Operations"
        ADD_NODE["AddNode"]
        GET_NODE["GetNode"]
        EDIT_NODE["EditNode"]
        DELETE_NODE["DeleteNode"]
        MOVE_NODE["MoveNode"]
        NODE_COMMAND["NodeCommand"]
    end
    
    subgraph "Link Management"
        ADD_LINK["AddLink"]
        EDIT_LINK["EditLink"]
        DELETE_LINK["DeleteLink"]
    end
    
    subgraph "Configuration APIs"
        GET_CONFIG["GetConfig"]
        SERVICE_ACTION["ServiceAction"]
        MOBILITY_CONFIG["MobilityAction"]
        WLAN_CONFIG["SetWlanConfig"]
        EMANE_CONFIG["SetEmaneModelConfig"]
    end
    
    subgraph "Streaming Services"
        EVENTS["Events<br/>Stream"]
        THROUGHPUTS["Throughputs<br/>Stream"]
        CPU_USAGE["CpuUsage<br/>Stream"]
    end
    
    CORE_GRPC_SERVER["CoreGrpcServer"] --> CREATE_SESSION
    CORE_GRPC_SERVER --> ADD_NODE
    CORE_GRPC_SERVER --> ADD_LINK
    CORE_GRPC_SERVER --> GET_CONFIG
    CORE_GRPC_SERVER --> EVENTS
```

The server implementation handles request validation, session management, and delegates actual emulation operations to the underlying `CoreEmu` instance. Key methods include:

- **Session Lifecycle**: `CreateSession`, `StartSession`, `StopSession` manage emulation sessions
- **Node Management**: `AddNode`, `DeleteNode`, `MoveNode` control virtual network nodes  
- **Link Operations**: `AddLink`, `EditLink`, `DeleteLink` manage network connections
- **Configuration**: Various methods for configuring services, mobility, wireless, and EMANE settings
- **Streaming**: Real-time event, throughput, and CPU usage monitoring

Sources: [daemon/core/api/grpc/server.py:98-156](), [daemon/core/api/grpc/server.py:234-327](), [daemon/core/api/grpc/server.py:529-659]()

## Protocol Definitions

The API protocols are defined using Protocol Buffers in several `.proto` files that specify message formats and service interfaces:

### Protocol Structure

| Protocol File | Purpose | Key Messages |
|--------------|---------|--------------|
| `core.proto` | Main API service | `Session`, `Node`, `Link`, `Interface` |
| `services.proto` | Service management | `Service`, `ServiceConfig`, `ServiceAction` |
| `emane.proto` | EMANE configuration | `EmaneModelConfig`, `EmaneEvents` |
| `mobility.proto` | Mobility control | `MobilityConfig`, `MobilityAction` |
| `wlan.proto` | Wireless configuration | `WlanConfig`, `WlanLink` |
| `common.proto` | Shared data types | `ConfigOption`, `Position`, `Geo` |

The main `CoreApi` service definition includes over 30 RPC methods organized into logical groups:

- **Session RPCs**: Session lifecycle management
- **Node RPCs**: Virtual node operations  
- **Link RPCs**: Network link management
- **Configuration RPCs**: System and model configuration
- **Streaming RPCs**: Real-time data streams

Sources: [daemon/proto/core/api/grpc/core.proto:11-131](), [daemon/proto/core/api/grpc/core.proto:133-704]()

## Client Libraries

The `CoreGrpcClient` provides a Python wrapper around the raw gRPC stub, offering convenience methods and handling common operations:

### Client Implementation

```mermaid
graph TB
    subgraph "Client Wrapper Layer"
        CORE_CLIENT["CoreGrpcClient<br/>Main Client"]
        IFACE_HELPER["InterfaceHelper<br/>IP Address Generation"]
        MOVE_STREAMER["MoveNodesStreamer<br/>Bulk Node Movement"]
        EMANE_STREAMER["EmanePathlossesStreamer<br/>EMANE Events"]
    end
    
    subgraph "Wrapper Classes"
        SESSION_WRAPPER["Session"]
        NODE_WRAPPER["Node"] 
        LINK_WRAPPER["Link"]
        INTERFACE_WRAPPER["Interface"]
        LINK_OPTIONS["LinkOptions"]
    end
    
    subgraph "Event Listeners"
        EVENT_LISTENER["event_listener<br/>Session Events"]
        THROUGHPUT_LISTENER["throughput_listener<br/>Performance Data"]
        CPU_LISTENER["cpu_listener<br/>System Metrics"]
    end
    
    CORE_CLIENT --> SESSION_WRAPPER
    CORE_CLIENT --> NODE_WRAPPER
    CORE_CLIENT --> LINK_WRAPPER
    IFACE_HELPER --> INTERFACE_WRAPPER
    
    CORE_CLIENT --> EVENT_LISTENER
    CORE_CLIENT --> THROUGHPUT_LISTENER
    CORE_CLIENT --> CPU_LISTENER
```

Key client features include:

- **Convenience Methods**: High-level operations like `start_session()`, `add_node()`, `add_link()`
- **Data Wrappers**: Python dataclasses that encapsulate protobuf messages
- **Interface Helper**: Automatic IP address assignment for network interfaces
- **Streaming Support**: Threaded listeners for real-time events and metrics
- **Error Handling**: Proper exception handling and gRPC error translation

Sources: [daemon/core/api/grpc/client.py:237-252](), [daemon/core/api/grpc/client.py:133-174](), [daemon/core/api/grpc/client.py:176-235]()

## Event Streaming System

The event streaming system provides real-time notifications about emulation state changes through the `EventStreamer` class and related event handlers:

### Event Processing Architecture

```mermaid
graph LR
    subgraph "Event Sources"
        NODE_EVENTS["NodeData<br/>Node Changes"]
        LINK_EVENTS["LinkData<br/>Link Changes"] 
        SESSION_EVENTS["EventData<br/>Session State"]
        ALERT_EVENTS["AlertData<br/>System Alerts"]
    end
    
    subgraph "Event Processing"
        EVENT_STREAMER["EventStreamer<br/>Queue Management"]
        BROADCAST_MGR["BroadcastManager<br/>Event Distribution"]
        EVENT_QUEUE["Queue<br/>Thread-Safe Buffer"]
    end
    
    subgraph "Event Handlers"
        HANDLE_NODE["handle_node_event"]
        HANDLE_LINK["handle_link_event"]
        HANDLE_SESSION["handle_session_event"]
        HANDLE_ALERT["handle_alert_event"]
    end
    
    subgraph "Client Delivery"
        GRPC_STREAM["gRPC Stream<br/>Events()"]
        CLIENT_HANDLER["Client Handler<br/>User Callback"]
    end
    
    NODE_EVENTS --> BROADCAST_MGR
    LINK_EVENTS --> BROADCAST_MGR
    SESSION_EVENTS --> BROADCAST_MGR
    ALERT_EVENTS --> BROADCAST_MGR
    
    BROADCAST_MGR --> EVENT_QUEUE
    EVENT_QUEUE --> EVENT_STREAMER
    
    EVENT_STREAMER --> HANDLE_NODE
    EVENT_STREAMER --> HANDLE_LINK
    EVENT_STREAMER --> HANDLE_SESSION
    EVENT_STREAMER --> HANDLE_ALERT
    
    HANDLE_NODE --> GRPC_STREAM
    HANDLE_LINK --> GRPC_STREAM
    HANDLE_SESSION --> GRPC_STREAM
    HANDLE_ALERT --> GRPC_STREAM
    
    GRPC_STREAM --> CLIENT_HANDLER
```

The event system supports filtering by event type and provides different event categories:

- **Node Events**: Node creation, deletion, movement, and property changes
- **Link Events**: Link creation, deletion, and configuration updates
- **Session Events**: Session state transitions and mobility events  
- **Alert Events**: System alerts and error notifications

Sources: [daemon/core/api/grpc/events.py:81-154](), [daemon/core/api/grpc/events.py:13-78](), [daemon/core/api/grpc/server.py:439-452]()

## Data Conversion and Utilities

The `grpcutils` module provides essential data conversion functions between Python objects and protobuf messages, along with utility functions for common operations:

### Key Conversion Functions

| Function | Purpose | Input Type | Output Type |
|----------|---------|------------|-------------|
| `add_node_data()` | Convert node protobuf to creation data | `core_pb2.Node` | `Position`, `NodeOptions` |
| `add_link_data()` | Convert link protobuf to creation data | `core_pb2.Link` | `InterfaceData`, `LinkOptions` |
| `get_node_proto()` | Convert CORE node to protobuf | `NodeBase` | `core_pb2.Node` |
| `convert_core_link()` | Convert CORE link to protobuf | `CoreLink` | `core_pb2.Link` |
| `get_config_options()` | Convert config to protobuf options | `dict`, `ConfigurableOptions` | `ConfigOption` |

The utilities also include specialized functions for:

- **Network Statistics**: `get_net_stats()` for interface throughput monitoring
- **CPU Usage**: `CpuUsage` class for system performance tracking  
- **Session Location**: `session_location()` for coordinate system management
- **Interface Conversion**: `iface_to_proto()` for network interface serialization

Sources: [daemon/core/api/grpc/grpcutils.py:59-140](), [daemon/core/api/grpc/grpcutils.py:281-374](), [daemon/core/api/grpc/grpcutils.py:586-618]()

## XML Bridge for Persistence

The XML bridge provides session persistence capabilities through the `CoreXmlWriter` and `CoreXmlReader` classes, enabling save and load operations:

### XML Persistence Architecture

```mermaid
graph LR
    subgraph "Session Export"
        SESSION_DATA["Session<br/>Live State"]
        XML_WRITER["CoreXmlWriter<br/>Serialization"]
        XML_FILE["XML File<br/>Persistent Storage"]
    end
    
    subgraph "Session Import"
        XML_READER["CoreXmlReader<br/>Deserialization"]
        SESSION_RESTORE["Session<br/>Restored State"]
    end
    
    subgraph "XML Elements"
        SCENARIO["scenario<br/>Root Element"]
        NETWORKS["networks<br/>Network Nodes"]
        DEVICES["devices<br/>Compute Nodes"]
        LINKS["links<br/>Connections"]
        CONFIGS["*_configurations<br/>Model Settings"]
    end
    
    SESSION_DATA --> XML_WRITER
    XML_WRITER --> SCENARIO
    SCENARIO --> NETWORKS
    SCENARIO --> DEVICES  
    SCENARIO --> LINKS
    SCENARIO --> CONFIGS
    
    NETWORKS --> XML_FILE
    DEVICES --> XML_FILE
    LINKS --> XML_FILE
    CONFIGS --> XML_FILE
    
    XML_FILE --> XML_READER
    XML_READER --> SESSION_RESTORE
```

The XML persistence system handles:

- **Complete Session State**: Nodes, links, configurations, and metadata
- **EMANE Configurations**: Model-specific settings and parameters
- **Service Configurations**: Custom service templates and configurations
- **Mobility Settings**: Movement models and mobility configurations
- **Session Metadata**: User-defined session information and options

XML serialization is integrated into the gRPC API through the `SaveXml` and `OpenXml` RPC methods, allowing clients to persist and restore session state programmatically.

Sources: [daemon/core/xml/corexml.py:215-486](), [daemon/core/xml/corexml.py:488-659](), [daemon/core/api/grpc/server.py:1238-1261]()

---

# Page: GUI System

# GUI System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [daemon/core/gui/app.py](daemon/core/gui/app.py)
- [daemon/core/gui/coreclient.py](daemon/core/gui/coreclient.py)
- [daemon/core/gui/dialogs/alerts.py](daemon/core/gui/dialogs/alerts.py)
- [daemon/core/gui/dialogs/canvaswallpaper.py](daemon/core/gui/dialogs/canvaswallpaper.py)
- [daemon/core/gui/dialogs/colorpicker.py](daemon/core/gui/dialogs/colorpicker.py)
- [daemon/core/gui/dialogs/emaneconfig.py](daemon/core/gui/dialogs/emaneconfig.py)
- [daemon/core/gui/dialogs/linkconfig.py](daemon/core/gui/dialogs/linkconfig.py)
- [daemon/core/gui/dialogs/mobilityconfig.py](daemon/core/gui/dialogs/mobilityconfig.py)
- [daemon/core/gui/dialogs/mobilityplayer.py](daemon/core/gui/dialogs/mobilityplayer.py)
- [daemon/core/gui/dialogs/nodeconfig.py](daemon/core/gui/dialogs/nodeconfig.py)
- [daemon/core/gui/dialogs/nodeservice.py](daemon/core/gui/dialogs/nodeservice.py)
- [daemon/core/gui/dialogs/serviceconfig.py](daemon/core/gui/dialogs/serviceconfig.py)
- [daemon/core/gui/dialogs/sessionoptions.py](daemon/core/gui/dialogs/sessionoptions.py)
- [daemon/core/gui/dialogs/sessions.py](daemon/core/gui/dialogs/sessions.py)
- [daemon/core/gui/dialogs/shapemod.py](daemon/core/gui/dialogs/shapemod.py)
- [daemon/core/gui/dialogs/throughput.py](daemon/core/gui/dialogs/throughput.py)
- [daemon/core/gui/dialogs/wlanconfig.py](daemon/core/gui/dialogs/wlanconfig.py)
- [daemon/core/gui/graph/edges.py](daemon/core/gui/graph/edges.py)
- [daemon/core/gui/graph/graph.py](daemon/core/gui/graph/graph.py)
- [daemon/core/gui/graph/manager.py](daemon/core/gui/graph/manager.py)
- [daemon/core/gui/graph/node.py](daemon/core/gui/graph/node.py)
- [daemon/core/gui/graph/shape.py](daemon/core/gui/graph/shape.py)
- [daemon/core/gui/graph/tags.py](daemon/core/gui/graph/tags.py)
- [daemon/core/gui/images.py](daemon/core/gui/images.py)
- [daemon/core/gui/interface.py](daemon/core/gui/interface.py)
- [daemon/core/gui/menubar.py](daemon/core/gui/menubar.py)
- [daemon/core/gui/nodeutils.py](daemon/core/gui/nodeutils.py)
- [daemon/core/gui/statusbar.py](daemon/core/gui/statusbar.py)
- [daemon/core/gui/task.py](daemon/core/gui/task.py)
- [daemon/core/gui/toolbar.py](daemon/core/gui/toolbar.py)
- [daemon/core/gui/validation.py](daemon/core/gui/validation.py)
- [daemon/core/gui/widgets.py](daemon/core/gui/widgets.py)
- [daemon/proto/core/api/grpc/services.proto](daemon/proto/core/api/grpc/services.proto)

</details>



## Purpose and Scope

The GUI System provides CORE's graphical user interface, enabling users to create, configure, and manage network emulation topologies through an interactive Tkinter-based application. This system handles the visual representation of network nodes and links, user interactions for topology editing, and communication with the core daemon through gRPC protocols.

For information about the underlying emulation engine that the GUI controls, see [Core Emulation Engine](#2.1). For details about the gRPC API that facilitates GUI-daemon communication, see [API Layer](#2.2).

## Architecture Overview

The GUI system follows a layered architecture with clear separation between presentation, interaction handling, and communication components.

### Main Application Structure

```mermaid
graph TB
    subgraph "Main Application"
        APP["Application<br/>(app.py)"]
        MENUBAR["Menubar<br/>(menubar.py)"]
        TOOLBAR["Toolbar<br/>(toolbar.py)"]
        STATUSBAR["StatusBar<br/>(statusbar.py)"]
    end
    
    subgraph "Canvas System"
        MANAGER["CanvasManager<br/>(manager.py)"]
        CANVAS["CanvasGraph<br/>(graph.py)"]
        NODES["CanvasNode<br/>(node.py)"]
        EDGES["CanvasEdge<br/>(edges.py)"]
    end
    
    subgraph "Communication Layer"
        CORECLIENT["CoreClient<br/>(coreclient.py)"]
        INTERFACE["InterfaceManager<br/>(interface.py)"]
    end
    
    subgraph "Dialog System"
        NODECONFIG["NodeConfigDialog"]
        SERVICECONFIG["ServiceConfigDialog"] 
        LINKCONFIG["LinkConfigDialog"]
        SESSIONS["SessionsDialog"]
    end
    
    APP --> MENUBAR
    APP --> TOOLBAR
    APP --> STATUSBAR
    APP --> MANAGER
    
    MANAGER --> CANVAS
    CANVAS --> NODES
    CANVAS --> EDGES
    
    APP --> CORECLIENT
    CORECLIENT --> INTERFACE
    
    MENUBAR --> NODECONFIG
    MENUBAR --> SERVICECONFIG
    MENUBAR --> LINKCONFIG
    MENUBAR --> SESSIONS
    
    CORECLIENT -.-> CANVAS
```

**Sources:** [daemon/core/gui/app.py:30-62](), [daemon/core/gui/graph/manager.py:70-122](), [daemon/core/gui/coreclient.py:62-100]()

### Core Components Integration

```mermaid
graph LR
    subgraph "GUI Components"
        GUIAPP["Application"]
        CANVASMGR["CanvasManager"] 
        TOOLBAR["Toolbar"]
        MENUBAR["Menubar"]
    end
    
    subgraph "Communication"
        CORECLIENT["CoreClient"]
        GRPCCLIENT["CoreGrpcClient"]
    end
    
    subgraph "Core Daemon"
        COREEMU["CoreEmu"]
        SESSION["Session"]
    end
    
    GUIAPP --> CANVASMGR
    GUIAPP --> TOOLBAR
    GUIAPP --> MENUBAR
    GUIAPP --> CORECLIENT
    
    CORECLIENT --> GRPCCLIENT
    GRPCCLIENT -->|"gRPC"| COREEMU
    COREEMU --> SESSION
    
    CORECLIENT -.->|"Events"| CANVASMGR
```

**Sources:** [daemon/core/gui/app.py:58-61](), [daemon/core/gui/coreclient.py:69-71]()

## Main Application Components

### Application Class

The `Application` class serves as the main GUI controller, inheriting from `ttk.Frame` and coordinating all GUI subsystems.

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `app.py:Application` | Main GUI coordinator | `setup_app()`, `draw()`, `center()` |
| `coreclient.py:CoreClient` | gRPC communication manager | `setup()`, `join_session()`, `handle_events()` |
| `graph/manager.py:CanvasManager` | Multi-canvas management | `add_canvas()`, `join()`, `draw_session()` |

**Sources:** [daemon/core/gui/app.py:30-62](), [daemon/core/gui/coreclient.py:62-100]()

### Toolbar System

The toolbar provides mode-based interaction tools for topology creation and editing.

```mermaid
graph TB
    subgraph "Toolbar Modes"
        DESIGN["DesignFrame<br/>toolbar.py:212-242"]
        RUNTIME["RuntimeFrame<br/>toolbar.py:244-260"]
    end
    
    subgraph "Design Tools"
        SELECT["SelectButton<br/>GraphMode.SELECT"]
        LINK["LinkButton<br/>GraphMode.EDGE"] 
        NODE["NodeButton<br/>GraphMode.NODE"]
        NETWORK["NetworkButton<br/>GraphMode.NODE"]
        ANNOTATION["AnnotationButton<br/>GraphMode.ANNOTATION"]
    end
    
    subgraph "Runtime Tools"
        RSELECT["RuntimeSelectButton"]
        MARKER["MarkerButton"]
        OBSERVE["ObserveButton"]
        RUN["RunButton"]
    end
    
    DESIGN --> SELECT
    DESIGN --> LINK
    DESIGN --> NODE 
    DESIGN --> NETWORK
    DESIGN --> ANNOTATION
    
    RUNTIME --> RSELECT
    RUNTIME --> MARKER
    RUNTIME --> OBSERVE
    RUNTIME --> RUN
```

**Sources:** [daemon/core/gui/toolbar.py:212-260](), [daemon/core/gui/graph/enums.py]()

## Canvas System

### Canvas Management

The canvas system supports multiple drawing surfaces for complex topologies using a notebook-based interface.

```mermaid
graph TB
    subgraph "CanvasManager"
        NOTEBOOK["ttk.Notebook<br/>manager.py:139"]
        CANVASES["canvases: dict[int, CanvasGraph]<br/>manager.py:82"]
        EDGES["edges: dict[str, CanvasEdge]<br/>manager.py:85"]
    end
    
    subgraph "Individual Canvas"
        CANVASGRAPH["CanvasGraph<br/>graph.py:36"]
        CANVASNODES["nodes: dict[int, CanvasNode]<br/>graph.py:54"]
        CANVASSHAPES["shapes: dict[int, Shape]<br/>graph.py:56"]
    end
    
    subgraph "Visual Elements"
        CANVASNODE["CanvasNode<br/>node.py:35"]
        CANVASEDGE["CanvasEdge<br/>edges.py:529"]
        SHAPE["Shape<br/>shape.py"]
    end
    
    NOTEBOOK --> CANVASES
    CANVASES --> CANVASGRAPH
    CANVASGRAPH --> CANVASNODES
    CANVASGRAPH --> CANVASSHAPES
    
    CANVASNODES --> CANVASNODE
    EDGES --> CANVASEDGE
    CANVASSHAPES --> SHAPE
```

**Sources:** [daemon/core/gui/graph/manager.py:70-122](), [daemon/core/gui/graph/graph.py:36-85]()

### Node Visualization

Node visualization handles different node types with customizable icons and interaction behaviors.

```mermaid
graph TB
    subgraph "Node Hierarchy"
        CANVASNODE["CanvasNode<br/>node.py:35-73"]
        SHADOWNODE["ShadowNode<br/>node.py:507-546"]
    end
    
    subgraph "Node Properties"
        CORENODE["core_node: Node<br/>node.py:48"]
        IMAGE["image: PhotoImage<br/>node.py:47"]
        IFACES["ifaces: dict[int, Interface]<br/>node.py:65"]
        EDGES["edges: set[CanvasEdge]<br/>node.py:64"]
    end
    
    subgraph "Interaction Handlers"
        DOUBLECLICK["double_click()<br/>node.py:210-215"]
        SHOWCONTEXT["show_context()<br/>node.py:220-332"]
        MOTION["motion()<br/>node.py:160-191"]
    end
    
    CANVASNODE --> CORENODE
    CANVASNODE --> IMAGE
    CANVASNODE --> IFACES
    CANVASNODE --> EDGES
    
    CANVASNODE --> DOUBLECLICK
    CANVASNODE --> SHOWCONTEXT
    CANVASNODE --> MOTION
```

**Sources:** [daemon/core/gui/graph/node.py:35-73](), [daemon/core/gui/graph/node.py:507-546]()

### Edge Visualization

The edge system handles both wired and wireless link visualization with configurable properties.

```mermaid
graph TB
    subgraph "Edge Types"
        EDGE["Edge<br/>edges.py:97-482"]
        CANVASEDGE["CanvasEdge<br/>edges.py:529-803"]
        WIRELESSEDGE["CanvasWirelessEdge<br/>edges.py:484-527"]
    end
    
    subgraph "Edge Properties"
        LINK["link: Link<br/>edges.py:111"]
        TOKEN["token: str<br/>edges.py:113"]
        ARC["arc: int<br/>edges.py:112"]
        COLOR["color: str<br/>edges.py:120"]
        WIDTH["width: int<br/>edges.py:121"]
    end
    
    subgraph "Visual Management"
        DRAW["draw()<br/>edges.py:170-194"]
        REDRAW["redraw()<br/>edges.py:217-224"]
        ARCING["arc_common_edges()<br/>edges.py:159-162"]
    end
    
    EDGE --> CANVASEDGE
    EDGE --> WIRELESSEDGE
    
    CANVASEDGE --> LINK
    CANVASEDGE --> TOKEN
    CANVASEDGE --> ARC
    CANVASEDGE --> COLOR
    CANVASEDGE --> WIDTH
    
    CANVASEDGE --> DRAW
    CANVASEDGE --> REDRAW
    CANVASEDGE --> ARCING
```

**Sources:** [daemon/core/gui/graph/edges.py:97-482](), [daemon/core/gui/graph/edges.py:529-803]()

## Dialog System

### Configuration Dialogs

The dialog system provides specialized configuration interfaces for different network components.

| Dialog Class | Purpose | Key Configuration |
|--------------|---------|------------------|
| `NodeConfigDialog` | Node properties and interfaces | Name, image, server, interface IPs |
| `ServiceConfigDialog` | Service templates and commands | Startup/shutdown commands, file templates |
| `LinkConfigDialog` | Link characteristics | Bandwidth, delay, loss, jitter |
| `SessionsDialog` | Session management | Join, create, delete sessions |
| `EmaneConfigDialog` | EMANE model parameters | Model-specific radio parameters |

**Sources:** [daemon/core/gui/dialogs/nodeconfig.py:177-202](), [daemon/core/gui/dialogs/serviceconfig.py:28-75](), [daemon/core/gui/dialogs/linkconfig.py:35]()

### Dialog Architecture

```mermaid
graph TB
    subgraph "Dialog Base"
        DIALOG["Dialog<br/>(dialog.py)"]
    end
    
    subgraph "Configuration Dialogs"
        NODECONFIG["NodeConfigDialog<br/>nodeconfig.py:177"]
        SERVICECONFIG["ServiceConfigDialog<br/>serviceconfig.py:28"]
        LINKCONFIG["LinkConfigDialog<br/>linkconfig.py:35"]
        EMANECONFIG["EmaneConfigDialog<br/>emaneconfig.py:82"]
    end
    
    subgraph "Management Dialogs"
        SESSIONS["SessionsDialog<br/>sessions.py:21"]
        PREFERENCES["PreferencesDialog"]
        SERVERS["ServersDialog"]
    end
    
    subgraph "Widget Framework"
        CONFIGFRAME["ConfigFrame<br/>widgets.py"]
        LISTBOXSCROLL["ListboxScroll<br/>widgets.py"]
        CODETEXT["CodeText<br/>widgets.py"]
    end
    
    DIALOG --> NODECONFIG
    DIALOG --> SERVICECONFIG  
    DIALOG --> LINKCONFIG
    DIALOG --> EMANECONFIG
    DIALOG --> SESSIONS
    DIALOG --> PREFERENCES
    DIALOG --> SERVERS
    
    SERVICECONFIG --> CONFIGFRAME
    NODECONFIG --> LISTBOXSCROLL
    SERVICECONFIG --> CODETEXT
```

**Sources:** [daemon/core/gui/dialogs/](), [daemon/core/gui/widgets.py]()

## Communication with Core Daemon

### Event-Driven Architecture

The GUI maintains real-time synchronization with the core daemon through event streaming and state management.

```mermaid
graph LR
    subgraph "GUI Client"
        CORECLIENT["CoreClient<br/>coreclient.py:62"]
        EVENTHANDLER["handle_events()<br/>coreclient.py:158-198"]
    end
    
    subgraph "gRPC Communication"
        GRPCCLIENT["CoreGrpcClient<br/>client.py"]
        EVENTSTREAM["events()<br/>streaming"]
        THROUGHPUTSTREAM["throughputs()<br/>streaming"]
    end
    
    subgraph "Core Daemon"
        COREEMU["CoreEmu"]
        BROADCAST["Broadcast Manager"]
    end
    
    subgraph "Event Types"
        LINKEVENT["LinkEvent<br/>coreclient.py:200-235"]
        NODEEVENT["NodeEvent<br/>coreclient.py:236-254"]
        SESSIONEVENT["SessionEvent"]
        ALERTEVENT["AlertEvent<br/>coreclient.py:301-303"]
    end
    
    CORECLIENT --> GRPCCLIENT
    GRPCCLIENT --> EVENTSTREAM
    GRPCCLIENT --> THROUGHPUTSTREAM
    
    EVENTSTREAM --> EVENTHANDLER
    THROUGHPUTSTREAM --> EVENTHANDLER
    
    BROADCAST --> EVENTSTREAM
    COREEMU --> BROADCAST
    
    EVENTHANDLER --> LINKEVENT
    EVENTHANDLER --> NODEEVENT
    EVENTHANDLER --> SESSIONEVENT
    EVENTHANDLER --> ALERTEVENT
```

**Sources:** [daemon/core/gui/coreclient.py:158-303]()

### Session Management

The `CoreClient` manages session lifecycle and coordinates GUI state with daemon state.

```mermaid
graph TB
    subgraph "Session Operations"
        CREATE["create_new_session()<br/>coreclient.py:330-349"]
        JOIN["join_session()<br/>coreclient.py:309-326"]
        START["start_session()<br/>coreclient.py:426-446"]
        STOP["stop_session()<br/>coreclient.py:448-457"]
    end
    
    subgraph "State Synchronization"
        RESET["reset()<br/>coreclient.py:123-134"]
        HANDLENODEEVENT["handle_node_event()<br/>coreclient.py:236-254"]
        HANDLELINKEVENT["handle_link_event()<br/>coreclient.py:200-235"]
    end
    
    subgraph "Topology Management"
        CREATENODE["create_node()<br/>coreclient.py:583-633"]
        ADDLINK["add_link()<br/>coreclient.py:752-756"]
        EDITLINK["edit_link()<br/>coreclient.py:758-761"]
    end
    
    CREATE --> RESET
    JOIN --> HANDLENODEEVENT
    JOIN --> HANDLELINKEVENT
    
    START --> CREATENODE
    START --> ADDLINK
    
    STOP --> RESET
```

**Sources:** [daemon/core/gui/coreclient.py:309-457](), [daemon/core/gui/coreclient.py:583-761]()

---

# Page: EMANE Integration

# EMANE Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [daemon/core/emane/emanemanager.py](daemon/core/emane/emanemanager.py)
- [daemon/core/emane/emanemanifest.py](daemon/core/emane/emanemanifest.py)
- [daemon/core/emane/emanemodel.py](daemon/core/emane/emanemodel.py)
- [daemon/core/emane/nodes.py](daemon/core/emane/nodes.py)
- [daemon/core/xml/emanexml.py](daemon/core/xml/emanexml.py)
- [docs/architecture.md](docs/architecture.md)
- [docs/ctrlnet.md](docs/ctrlnet.md)
- [docs/distributed.md](docs/distributed.md)
- [docs/emane.md](docs/emane.md)
- [docs/emane/antenna.md](docs/emane/antenna.md)
- [docs/emane/eel.md](docs/emane/eel.md)
- [docs/emane/files.md](docs/emane/files.md)
- [docs/emane/gpsd.md](docs/emane/gpsd.md)
- [docs/emane/precomputed.md](docs/emane/precomputed.md)
- [docs/performance.md](docs/performance.md)
- [docs/services.md](docs/services.md)

</details>



This document covers CORE's integration with the Extendable Mobile Ad-hoc Network Emulator (EMANE). EMANE provides high-fidelity wireless network emulation using pluggable PHY and MAC layer models. CORE integrates with EMANE to create sophisticated wireless networks that emulate layers 1 and 2 (physical and data link) while CORE handles layers 3 and above.

For information about EMANE configuration and usage examples, see the EMANE documentation in the main documentation. For details about the service system used to manage EMANE processes, see [Service System](#2.5).

## Architecture Overview

CORE's EMANE integration centers around the `EmaneManager` class, which coordinates between CORE's session management and EMANE's network emulation modules (NEMs). The integration uses TAP devices as the interface between CORE's network namespaces and EMANE processes.

**EMANE Integration Architecture**

```mermaid
graph TB
    subgraph "Session Management"
        SESSION["Session"]
        NODES["session.nodes"]
        EMANE_MGR["session.emane<br/>EmaneManager"]
    end
    
    subgraph "EMANE Networks"
        EMANE_NET["EmaneNet<br/>CoreNetworkBase"]
        WIRELESS_MODEL["wireless_model<br/>EmaneModel"]
        TUNTAP["TunTap<br/>CoreInterface"]
    end
    
    subgraph "Configuration & Events"
        XML_GEN["emanexml module<br/>build_platform_xml"]
        EVENT_MGR["EmaneEventManager<br/>event_manager"]
        LINK_MON["EmaneLinkMonitor<br/>link_monitor"]
        MODEL_MGR["EmaneModelManager"]
    end
    
    subgraph "EMANE Processes"
        EMANE_DAEMON["emane daemon"]
        NEM["NEM<br/>Network Emulation Module"]
        CONTROL_NET["Control Network<br/>OTA/Event Traffic"]
    end
    
    SESSION --> EMANE_MGR
    EMANE_MGR --> EMANE_NET
    EMANE_NET --> WIRELESS_MODEL
    EMANE_NET --> TUNTAP
    
    EMANE_MGR --> XML_GEN
    EMANE_MGR --> EVENT_MGR
    EMANE_MGR --> LINK_MON
    WIRELESS_MODEL --> MODEL_MGR
    
    XML_GEN --> EMANE_DAEMON
    TUNTAP --> NEM
    EVENT_MGR --> CONTROL_NET
    NEM --> CONTROL_NET
```

Sources: [daemon/core/emane/emanemanager.py:46-87](), [daemon/core/emane/nodes.py:149-172](), [daemon/core/emane/emanemodel.py:20-25]()

## Core Components

### EmaneManager

The `EmaneManager` class serves as the central coordinator for all EMANE-related functionality within a CORE session. It manages the lifecycle of EMANE networks, assigns NEM IDs, handles configuration, and coordinates event services.

**EmaneManager Component Relationships**

```mermaid
graph TB
    subgraph "EmaneManager Core"
        MANAGER["EmaneManager"]
        NEMS_TO_IFACES["nems_to_ifaces<br/>dict[int, CoreInterface]"]
        IFACES_TO_NEMS["ifaces_to_nems<br/>dict[CoreInterface, int]"]
        EMANE_NETS["_emane_nets<br/>dict[int, EmaneNet]"]
        NODE_CONFIGS["node_configs<br/>dict[int, dict[str, dict[str, str]]]"]
    end
    
    subgraph "Managers"
        LINK_MONITOR["link_monitor<br/>EmaneLinkMonitor"]
        EVENT_MANAGER["event_manager<br/>EmaneEventManager"]
        MODEL_MANAGER["EmaneModelManager<br/>.get()"]
    end
    
    subgraph "Key Methods"
        NEXT_NEM_ID["next_nem_id()"]
        START_IFACE["start_iface()"]
        GET_IFACE_CONFIG["get_iface_config()"]
        SET_NEM_POSITION["set_nem_position()"]
        STARTUP_NODES["startup_nodes()"]
    end
    
    MANAGER --> NEMS_TO_IFACES
    MANAGER --> IFACES_TO_NEMS
    MANAGER --> EMANE_NETS
    MANAGER --> NODE_CONFIGS
    
    MANAGER --> LINK_MONITOR
    MANAGER --> EVENT_MANAGER
    MANAGER --> MODEL_MANAGER
    
    MANAGER --> NEXT_NEM_ID
    MANAGER --> START_IFACE
    MANAGER --> GET_IFACE_CONFIG
    MANAGER --> SET_NEM_POSITION
    MANAGER --> STARTUP_NODES
```

Sources: [daemon/core/emane/emanemanager.py:55-87](), [daemon/core/emane/emanemanager.py:88-95](), [daemon/core/emane/emanemanager.py:252-271]()

### EmaneNet and TunTap Interfaces

`EmaneNet` nodes represent wireless networks using EMANE models. Unlike traditional CORE networks that use virtual Ethernet pairs, EMANE networks create `TunTap` interfaces that connect to EMANE NEMs through TAP devices.

The `TunTap` class extends `CoreInterface` to provide EMANE-specific functionality, including device waiting logic and IP address configuration that coordinates with EMANE's initialization sequence.

```mermaid
graph LR
    subgraph "Network Hierarchy"
        CORE_NET_BASE["CoreNetworkBase"]
        EMANE_NET["EmaneNet"]
        CORE_INTERFACE["CoreInterface"] 
        TUNTAP["TunTap"]
    end
    
    subgraph "EMANE Specifics"
        WIRELESS_MODEL["wireless_model<br/>EmaneModel"]
        MOBILITY["mobility<br/>WayPointMobility"]
        EMANE_OPTIONS["EmaneOptions<br/>emane_model"]
    end
    
    subgraph "TAP Operations"
        SET_IPS["set_ips()"]
        WAIT_FOR_DEVICE["waitfordevicenode()"]
        NODE_DEV_EXISTS["nodedevexists()"]
        STARTUP["startup()"]
    end
    
    CORE_NET_BASE --> EMANE_NET
    CORE_INTERFACE --> TUNTAP
    
    EMANE_NET --> WIRELESS_MODEL
    EMANE_NET --> MOBILITY
    EMANE_NET --> EMANE_OPTIONS
    
    TUNTAP --> SET_IPS
    TUNTAP --> WAIT_FOR_DEVICE
    TUNTAP --> NODE_DEV_EXISTS
    TUNTAP --> STARTUP
```

Sources: [daemon/core/emane/nodes.py:149-172](), [daemon/core/emane/nodes.py:35-51](), [daemon/core/emane/nodes.py:132-141]()

## EMANE Models and Configuration

### Model Architecture

EMANE models in CORE inherit from the `EmaneModel` base class, which provides a framework for configuring EMANE's pluggable MAC and PHY components. Each model defines platform, MAC, and PHY configurations that are parsed from EMANE manifest files.

**EMANE Model Configuration Hierarchy**

```mermaid
graph TB
    subgraph "Model Definition"
        EMANE_MODEL["EmaneModel<br/>WirelessModel"]
        MAC_CONFIG["mac_config<br/>list[Configuration]"]
        PHY_CONFIG["phy_config<br/>list[Configuration]"]
        PLATFORM_CONFIG["platform_config<br/>list[Configuration]"]
        EXTERNAL_CONFIG["external_config<br/>list[Configuration]"]
    end
    
    subgraph "Model Loading"
        LOAD["load(emane_prefix)"]
        LOAD_PLATFORM["_load_platform_config()"]
        MANIFEST_PARSE["emanemanifest.parse()"]
        MODEL_MANAGER["EmaneModelManager.get()"]
    end
    
    subgraph "Configuration Sources"
        MAC_XML["mac_xml<br/>rfpipemaclayer.xml"]
        PHY_XML["phy_xml<br/>emanephy.xml"]
        PLATFORM_XML["platform_xml<br/>nemmanager.xml"]
        MAC_DEFAULTS["mac_defaults"]
        PHY_DEFAULTS["phy_defaults"]
    end
    
    subgraph "XML Generation"
        BUILD_XML["build_xml_files()"]
        CREATE_NEM["emanexml.create_nem_xml()"]
        CREATE_MAC["emanexml.create_mac_xml()"]
        CREATE_PHY["emanexml.create_phy_xml()"]
    end
    
    EMANE_MODEL --> MAC_CONFIG
    EMANE_MODEL --> PHY_CONFIG
    EMANE_MODEL --> PLATFORM_CONFIG
    EMANE_MODEL --> EXTERNAL_CONFIG
    
    LOAD --> LOAD_PLATFORM
    LOAD --> MANIFEST_PARSE
    MODEL_MANAGER --> LOAD
    
    MAC_XML --> MANIFEST_PARSE
    PHY_XML --> MANIFEST_PARSE
    PLATFORM_XML --> MANIFEST_PARSE
    MAC_DEFAULTS --> MANIFEST_PARSE
    PHY_DEFAULTS --> MANIFEST_PARSE
    
    EMANE_MODEL --> BUILD_XML
    BUILD_XML --> CREATE_NEM
    BUILD_XML --> CREATE_MAC
    BUILD_XML --> CREATE_PHY
```

Sources: [daemon/core/emane/emanemodel.py:20-61](), [daemon/core/emane/emanemodel.py:63-78](), [daemon/core/emane/emanemodel.py:124-137]()

### Configuration Management

The `EmaneManager` maintains a hierarchical configuration system that allows settings at the network, node, and interface levels. Configuration precedence follows: interface-specific → node-specific → network-specific → default values.

Sources: [daemon/core/emane/emanemanager.py:147-174](), [daemon/core/emane/emanemanager.py:119-135]()

## Event Handling and Mobility

### Location Events

CORE integrates with EMANE's event system to provide location-based wireless modeling. When nodes move in CORE, location events are generated and sent to EMANE NEMs to update their geographic positions for propagation calculations.

```mermaid
graph TB
    subgraph "Location Event Flow"
        NODE_MOVE["Node Position Change"]
        POSITION_HOOK["iface.poshook<br/>set_nem_position"]
        GET_NEM_POS["get_nem_position()"]
        LOCATION_CONVERSION["session.location.getgeo()"]
        EVENT_PUBLISH["event_manager.publish_location()"]
    end
    
    subgraph "Event Manager"
        EMANE_EVENT_MGR["EmaneEventManager"]
        CREATE_SERVICE["create_service()"]
        PUBLISH_LOCATION["publish_location()"]
        PUBLISH_LOCATIONS["publish_locations()"]
        LOCATION_EVENT["LocationEvent"]
    end
    
    subgraph "Reverse Events"
        HANDLE_LOCATION["handlelocationevent()"]
        LOCATION_TO_XYZ["handlelocationeventtoxyz()"]
        BROADCAST_NODE["session.broadcast_node()"]
    end
    
    NODE_MOVE --> POSITION_HOOK
    POSITION_HOOK --> GET_NEM_POS
    GET_NEM_POS --> LOCATION_CONVERSION
    LOCATION_CONVERSION --> EVENT_PUBLISH
    
    EVENT_PUBLISH --> EMANE_EVENT_MGR
    EMANE_EVENT_MGR --> CREATE_SERVICE
    EMANE_EVENT_MGR --> PUBLISH_LOCATION
    EMANE_EVENT_MGR --> PUBLISH_LOCATIONS
    PUBLISH_LOCATION --> LOCATION_EVENT
    
    LOCATION_EVENT --> HANDLE_LOCATION
    HANDLE_LOCATION --> LOCATION_TO_XYZ
    LOCATION_TO_XYZ --> BROADCAST_NODE
```

Sources: [daemon/core/emane/emanemanager.py:362-388](), [daemon/core/emane/emanemanager.py:558-635](), [daemon/core/emane/eventmanager.py]()

### Link Monitoring

The `EmaneLinkMonitor` tracks wireless connectivity between EMANE NEMs by monitoring signal strength and other radio characteristics. This information is used to provide visual feedback in the GUI and for network analysis.

Sources: [daemon/core/emane/emanemanager.py:82](), [daemon/core/emane/linkmonitor.py]()

## XML Configuration Generation

CORE generates comprehensive XML configuration files that drive EMANE daemon processes. The `emanexml` module handles the creation of platform, NEM, MAC, PHY, and transport configuration files.

**XML Generation Process**

```mermaid
graph LR
    subgraph "Configuration Input"
        EMANE_NET["EmaneNet"]
        WIRELESS_MODEL["wireless_model"]
        CONFIG_DICT["config<br/>dict[str, str]"]
        IFACE["CoreInterface"]
    end
    
    subgraph "XML Generation"
        BUILD_PLATFORM["build_platform_xml()"]
        CREATE_NEM_XML["create_nem_xml()"]
        CREATE_MAC_XML["create_mac_xml()"]
        CREATE_PHY_XML["create_phy_xml()"]
        CREATE_TRANSPORT["create_transport_xml()"]
    end
    
    subgraph "Generated Files"
        PLATFORM_FILE["n1-platform.xml"]
        NEM_FILE["eth0-nem.xml"]
        MAC_FILE["eth0-mac.xml"]
        PHY_FILE["eth0-phy.xml"]
        TRANSPORT_FILE["eth0-trans-virtual.xml"]
    end
    
    subgraph "File Operations"
        CREATE_NODE_FILE["create_node_file()"]
        ADD_PARAM["add_param()"]
        ADD_CONFIGURATIONS["add_configurations()"]
    end
    
    EMANE_NET --> BUILD_PLATFORM
    WIRELESS_MODEL --> CREATE_NEM_XML
    CONFIG_DICT --> CREATE_MAC_XML
    IFACE --> CREATE_PHY_XML
    
    BUILD_PLATFORM --> PLATFORM_FILE
    CREATE_NEM_XML --> NEM_FILE
    CREATE_MAC_XML --> MAC_FILE
    CREATE_PHY_XML --> PHY_FILE
    CREATE_TRANSPORT --> TRANSPORT_FILE
    
    CREATE_NEM_XML --> CREATE_NODE_FILE
    CREATE_MAC_XML --> ADD_PARAM
    CREATE_PHY_XML --> ADD_CONFIGURATIONS
```

Sources: [daemon/core/xml/emanexml.py:132-195](), [daemon/core/xml/emanexml.py:271-293](), [daemon/core/xml/emanexml.py:52-85]()

## Session Lifecycle Integration

EMANE integration follows CORE's session state machine, with specific setup, startup, and shutdown phases that coordinate EMANE daemon lifecycle with session management.

```mermaid
graph TB
    subgraph "Session States"
        DEFINITION["DEFINITION<br/>Add nodes/configure"]
        CONFIGURATION["CONFIGURATION<br/>Set EMANE models"]
        INSTANTIATION["INSTANTIATION<br/>Create interfaces"]
        RUNTIME["RUNTIME<br/>Active emulation"]
        DATA_COLLECT["DATA_COLLECT<br/>Gather results"]
        SHUTDOWN["SHUTDOWN<br/>Cleanup"]
    end
    
    subgraph "EMANE Lifecycle"
        EMANE_SETUP["setup()<br/>Check models/bindings"]
        EMANE_STARTUP["startup()<br/>Start daemons"]
        STARTUP_NODES["startup_nodes()"]
        POST_STARTUP["poststartup()<br/>Location events"]
        EMANE_SHUTDOWN["shutdown()<br/>Stop daemons"]
    end
    
    subgraph "Per-Interface Operations"
        START_IFACE["start_iface()"]
        NEXT_NEM_ID["next_nem_id()"]
        BUILD_XML["build_platform_xml()"]
        START_DAEMON["start_daemon()"]
        INSTALL_IFACE["install_iface()"]
    end
    
    DEFINITION --> CONFIGURATION
    CONFIGURATION --> INSTANTIATION
    INSTANTIATION --> RUNTIME
    RUNTIME --> DATA_COLLECT
    DATA_COLLECT --> SHUTDOWN
    
    CONFIGURATION --> EMANE_SETUP
    INSTANTIATION --> EMANE_STARTUP
    EMANE_STARTUP --> STARTUP_NODES
    RUNTIME --> POST_STARTUP
    SHUTDOWN --> EMANE_SHUTDOWN
    
    STARTUP_NODES --> START_IFACE
    START_IFACE --> NEXT_NEM_ID
    START_IFACE --> BUILD_XML
    START_IFACE --> START_DAEMON
    START_IFACE --> INSTALL_IFACE
```

Sources: [daemon/core/emane/emanemanager.py:210-250](), [daemon/core/emane/emanemanager.py:252-271](), [daemon/core/emane/emanemanager.py:401-416](), [daemon/core/emane/emanemanager.py:429-452]()

---

# Page: Service System

# Service System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [daemon/core/api/__init__.py](daemon/core/api/__init__.py)
- [daemon/core/emulator/coreemu.py](daemon/core/emulator/coreemu.py)
- [daemon/core/gui/graph/tooltip.py](daemon/core/gui/graph/tooltip.py)
- [daemon/core/gui/tooltip.py](daemon/core/gui/tooltip.py)
- [daemon/tests/test_services.py](daemon/tests/test_services.py)
- [docs/architecture.md](docs/architecture.md)
- [docs/ctrlnet.md](docs/ctrlnet.md)
- [docs/distributed.md](docs/distributed.md)
- [docs/emane.md](docs/emane.md)
- [docs/emane/antenna.md](docs/emane/antenna.md)
- [docs/emane/eel.md](docs/emane/eel.md)
- [docs/emane/files.md](docs/emane/files.md)
- [docs/emane/gpsd.md](docs/emane/gpsd.md)
- [docs/emane/precomputed.md](docs/emane/precomputed.md)
- [docs/performance.md](docs/performance.md)
- [docs/services.md](docs/services.md)

</details>



## Purpose and Scope

The Service System in CORE provides a framework for defining and managing processes that run on emulated nodes during network simulations. This system allows users to specify what applications, daemons, and scripts should be automatically started, validated, and stopped on nodes when they boot up or shut down. The service system uses a templating engine for dynamic configuration file generation and supports various validation modes to ensure services start correctly.

For information about EMANE-specific service integration, see [EMANE Integration](#2.4). For details about the core emulation engine that orchestrates services, see [Core Emulation Engine](#2.1).

## Service System Architecture

The Service System is implemented as a centralized manager that coordinates service definitions, templates, and execution across all nodes in an emulation session.

```mermaid
graph TB
    subgraph "Service Management Layer"
        SM["ServiceManager"]
        SVC_BASE["CoreService (Base Class)"]
        SVC_IMPL["Service Implementations"]
    end
    
    subgraph "Configuration System"
        TEMPLATES["Service Templates"]
        CONFIGS["Configuration Values"]
        MODES["Service Modes"]
    end
    
    subgraph "Execution Environment"
        NODES["Node Instances"]
        FILES["Generated Files"]
        PROCESSES["Running Processes"]
    end
    
    subgraph "Lifecycle Management"
        CREATE["Create Directories"]
        GENERATE["Generate Files"]
        STARTUP["Execute Startup"]
        VALIDATE["Run Validation"]
        SHUTDOWN["Execute Shutdown"]
    end
    
    SM --> SVC_BASE
    SVC_BASE --> SVC_IMPL
    SVC_IMPL --> TEMPLATES
    SVC_IMPL --> CONFIGS
    CONFIGS --> MODES
    
    SVC_IMPL --> CREATE
    CREATE --> GENERATE
    GENERATE --> STARTUP
    STARTUP --> VALIDATE
    VALIDATE --> SHUTDOWN
    
    GENERATE --> FILES
    STARTUP --> PROCESSES
    FILES --> NODES
    PROCESSES --> NODES
```

**Service System Architecture Overview**

Sources: [daemon/core/emulator/coreemu.py:9](), [daemon/core/emulator/coreemu.py:38-40](), [docs/services.md:13-18]()

## Service Lifecycle and State Management

Services follow a well-defined lifecycle with multiple validation modes to ensure proper startup and operation.

```mermaid
stateDiagram-v2
    [*] --> ConfigurationPhase
    ConfigurationPhase --> DirectoryCreation: service.start()
    DirectoryCreation --> FileGeneration: create_dirs()
    FileGeneration --> StartupExecution: create_files()
    StartupExecution --> ValidationMode: run_startup()
    
    ValidationMode --> BlockingValidation: BLOCKING mode
    ValidationMode --> NonBlockingValidation: NON_BLOCKING mode  
    ValidationMode --> TimerValidation: TIMER mode
    
    BlockingValidation --> Running: startup completes
    NonBlockingValidation --> ValidationExecution: run_validation()
    TimerValidation --> TimerWait: wait_validation()
    
    ValidationExecution --> Running: validation success
    TimerWait --> ValidationExecution: timer expires
    ValidationExecution --> ServiceBootError: validation fails
    TimerWait --> ServiceBootError: validation timeout
    
    Running --> Shutdown: service.stop()
    Shutdown --> [*]: cleanup complete
    ServiceBootError --> [*]: error state
```

**Service Lifecycle State Machine**

Sources: [daemon/tests/test_services.py:23](), [daemon/tests/test_services.py:154](), [docs/services.md:191-196]()

## Service Template and Configuration System

The service system uses a sophisticated templating engine that allows dynamic generation of configuration files and scripts based on node context and user-defined parameters.

```mermaid
graph TB
    subgraph "Service Definition"
        SERVICE_CLASS["CoreService Subclass"]
        SERVICE_NAME["name: str"]
        SERVICE_GROUP["group: str"] 
        SERVICE_FILES["files: list[str]"]
        SERVICE_STARTUP["startup: list[str]"]
    end
    
    subgraph "Template System"
        GET_TEXT_TEMPLATE["get_text_template()"]
        CUSTOM_TEMPLATES["custom_templates: dict"]
        TEMPLATE_ENGINE["Template Rendering"]
    end
    
    subgraph "Configuration Framework"
        DEFAULT_CONFIGS["default_configs: list[Configuration]"]
        CONFIG_STRING["ConfigString"]
        CONFIG_BOOL["ConfigBool"]
        SERVICE_MODES["modes: dict[str, dict]"]
        CUSTOM_CONFIG["custom_config: dict"]
    end
    
    subgraph "Runtime Context"
        NODE_CONTEXT["node: NodeBase"]
        CONFIG_VALUES["config: dict"]
        RENDERED_FILES["Generated Files"]
    end
    
    SERVICE_CLASS --> SERVICE_NAME
    SERVICE_CLASS --> SERVICE_GROUP
    SERVICE_CLASS --> SERVICE_FILES
    SERVICE_CLASS --> SERVICE_STARTUP
    
    SERVICE_CLASS --> GET_TEXT_TEMPLATE
    GET_TEXT_TEMPLATE --> CUSTOM_TEMPLATES
    CUSTOM_TEMPLATES --> TEMPLATE_ENGINE
    
    SERVICE_CLASS --> DEFAULT_CONFIGS
    DEFAULT_CONFIGS --> CONFIG_STRING
    DEFAULT_CONFIGS --> CONFIG_BOOL
    SERVICE_CLASS --> SERVICE_MODES
    SERVICE_MODES --> CUSTOM_CONFIG
    
    TEMPLATE_ENGINE --> NODE_CONTEXT
    TEMPLATE_ENGINE --> CONFIG_VALUES
    NODE_CONTEXT --> RENDERED_FILES
    CONFIG_VALUES --> RENDERED_FILES
```

**Service Template and Configuration Architecture**

Sources: [daemon/tests/test_services.py:13-39](), [docs/services.md:127-188](), [docs/services.md:155-167]()

## Service Manager and Registration System

The `ServiceManager` handles service discovery, loading, and lifecycle management across the entire CORE system.

```mermaid
graph TB
    subgraph "CoreEmu Initialization"
        COREEMU["CoreEmu.__init__()"]
        LOAD_SERVICES["_load_services()"]
        SERVICE_ERRORS["service_errors: list[str]"]
    end
    
    subgraph "ServiceManager"
        SM_INSTANCE["ServiceManager()"]
        LOAD_LOCALS["load_locals()"]
        LOAD_CUSTOM["load(custom_dir)"]
        SERVICE_REGISTRY["Service Registry"]
    end
    
    subgraph "Service Discovery"
        DEFAULT_SERVICES["Built-in Services"]
        CUSTOM_DIR["custom_services_dir"]
        PYTHON_MODULES["Python Service Modules"]
    end
    
    subgraph "Session Integration"
        SESSION["Session Instance"]
        NODE_SERVICES["Node Service Instances"]
        SERVICE_EXECUTION["Service Execution"]
    end
    
    COREEMU --> LOAD_SERVICES
    LOAD_SERVICES --> SM_INSTANCE
    LOAD_SERVICES --> SERVICE_ERRORS
    
    SM_INSTANCE --> LOAD_LOCALS
    SM_INSTANCE --> LOAD_CUSTOM
    LOAD_LOCALS --> DEFAULT_SERVICES
    LOAD_CUSTOM --> CUSTOM_DIR
    
    DEFAULT_SERVICES --> SERVICE_REGISTRY
    CUSTOM_DIR --> PYTHON_MODULES
    PYTHON_MODULES --> SERVICE_REGISTRY
    
    COREEMU --> SESSION
    SESSION --> NODE_SERVICES
    SERVICE_REGISTRY --> NODE_SERVICES
    NODE_SERVICES --> SERVICE_EXECUTION
```

**Service Manager Architecture and Loading Process**

Sources: [daemon/core/emulator/coreemu.py:60-72](), [daemon/core/emulator/coreemu.py:123](), [docs/services.md:84-99]()

## Service Types and Built-in Categories

CORE provides several categories of built-in services organized by functionality, with each service group targeting specific networking and system administration tasks.

| Service Group | Services | Purpose |
|---------------|----------|---------|
| **BIRD** | BGP, OSPF, RADV, RIP, Static | Routing protocol implementations using BIRD |
| **FRR** | BABEL, BGP, OSPFv2, OSPFv3, PIMD, RIP, RIPNG, Zebra | Free Range Routing suite protocols |
| **Quagga** | BABEL, BGP, OSPFv2, OSPFv3, OSPFv3 MDR, RIP, RIPNG, XPIMD, Zebra | Legacy routing protocol suite |
| **Utility** | ATD, Routing Utils, DHCP, FTP, IP Forward, PCAP, RADVD, SSF, UCARP | System and network utilities |
| **Security** | Firewall, IPsec, NAT, VPN Client, VPN Server | Security and network protection services |
| **SDN** | OVS, RYU | Software-defined networking components |
| **NRL** | arouted, MGEN Sink, MGEN Actor, NHDP, OLSR, OLSRORG, OLSRv2, SMF | Naval Research Laboratory protocols |
| **EMANE** | Transport Service | EMANE wireless emulation integration |

Sources: [docs/services.md:25-37]()

## Service Validation Modes

Services support three validation modes that determine how CORE verifies successful service startup:

```mermaid
graph LR
    subgraph "ServiceMode Enumeration"
        BLOCKING["BLOCKING"]
        NON_BLOCKING["NON_BLOCKING"] 
        TIMER["TIMER"]
    end
    
    subgraph "Validation Behavior"
        BLOCK_WAIT["Wait for startup completion<br/>Expect 0 exit code"]
        NON_BLOCK_RUN["Run startup commands<br/>Execute validation immediately"]
        TIMER_WAIT["Run startup commands<br/>Wait arbitrary time period"]
    end
    
    subgraph "Error Handling"
        SUCCESS["Service Running"]
        BOOT_ERROR["ServiceBootError"]
    end
    
    BLOCKING --> BLOCK_WAIT
    NON_BLOCKING --> NON_BLOCK_RUN
    TIMER --> TIMER_WAIT
    
    BLOCK_WAIT --> SUCCESS
    BLOCK_WAIT --> BOOT_ERROR
    NON_BLOCK_RUN --> SUCCESS
    NON_BLOCK_RUN --> BOOT_ERROR
    TIMER_WAIT --> SUCCESS
    TIMER_WAIT --> BOOT_ERROR
```

**Service Validation Mode Behavior**

Sources: [docs/services.md:191-196](), [daemon/tests/test_services.py:154-188]()

## Custom Service Development

Custom services can be developed by subclassing `CoreService` and implementing the required methods and class variables.

```mermaid
graph TB
    subgraph "Service Class Definition"
        CUSTOM_SERVICE["CustomService(CoreService)"]
        NAME_ATTR["name: str = 'ServiceName'"]
        GROUP_ATTR["group: str = 'ServiceGroup'"]
        FILES_ATTR["files: list[str]"]
        EXECUTABLES_ATTR["executables: list[str]"]
        DEPENDENCIES_ATTR["dependencies: list[str]"]
    end
    
    subgraph "Command Definitions"
        STARTUP_CMDS["startup: list[str]"]
        VALIDATE_CMDS["validate: list[str]"]
        SHUTDOWN_CMDS["shutdown: list[str]"]
    end
    
    subgraph "Template Implementation"
        GET_TEMPLATE["get_text_template(name: str) -> str"]
        TEMPLATE_CONTENT["Template String with Variables"]
        NODE_VARIABLES["${node.name}, ${node.id}"]
        CONFIG_VARIABLES["${config}"]
    end
    
    subgraph "Configuration Setup"
        DEFAULT_CONFIGS_LIST["default_configs: list[Configuration]"]
        CONFIG_OPTIONS["ConfigString, ConfigBool, etc."]
        MODES_DICT["modes: dict[str, dict[str, str]]"]
    end
    
    subgraph "Directory Management"
        DIRECTORIES_ATTR["directories: list[str]"]
        SHADOW_DIRS["shadow_directories: list[ShadowDir]"]
    end
    
    CUSTOM_SERVICE --> NAME_ATTR
    CUSTOM_SERVICE --> GROUP_ATTR  
    CUSTOM_SERVICE --> FILES_ATTR
    CUSTOM_SERVICE --> EXECUTABLES_ATTR
    CUSTOM_SERVICE --> DEPENDENCIES_ATTR
    
    CUSTOM_SERVICE --> STARTUP_CMDS
    CUSTOM_SERVICE --> VALIDATE_CMDS
    CUSTOM_SERVICE --> SHUTDOWN_CMDS
    
    CUSTOM_SERVICE --> GET_TEMPLATE
    GET_TEMPLATE --> TEMPLATE_CONTENT
    TEMPLATE_CONTENT --> NODE_VARIABLES
    TEMPLATE_CONTENT --> CONFIG_VARIABLES
    
    CUSTOM_SERVICE --> DEFAULT_CONFIGS_LIST
    DEFAULT_CONFIGS_LIST --> CONFIG_OPTIONS
    CUSTOM_SERVICE --> MODES_DICT
    
    CUSTOM_SERVICE --> DIRECTORIES_ATTR
    CUSTOM_SERVICE --> SHADOW_DIRS
```

**Custom Service Development Framework**

The minimum required implementation for a custom service includes:

```python
from core.services.base import CoreService

class ExampleService(CoreService):
    name: str = "Node Name"
    group: str = "ExampleGroup"
    files: list[str] = ["node_name.sh"]
    startup: list[str] = [f"bash {files[0]}"]

    def get_text_template(self, name: str) -> str:
        return """
        echo '${node.name}' > node_name.log
        """
```

Sources: [docs/services.md:111-124](), [docs/services.md:127-188](), [docs/services.md:198-210]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/daemon-checks.yml](.github/workflows/daemon-checks.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [Makefile.am](Makefile.am)
- [README.md](README.md)
- [configure.ac](configure.ac)
- [daemon/.pre-commit-config.yaml](daemon/.pre-commit-config.yaml)
- [daemon/core/constants.py.in](daemon/core/constants.py.in)
- [daemon/poetry.lock](daemon/poetry.lock)
- [daemon/pyproject.toml](daemon/pyproject.toml)
- [docs/install.md](docs/install.md)
- [setup.sh](setup.sh)
- [tasks.py](tasks.py)

</details>



This document covers the complete build and installation process for CORE (Common Open Research Emulator). It explains the build system architecture, available installation methods, and post-installation configuration steps needed to deploy CORE in various environments.

For information about the Docker-specific deployment strategies, see [Docker Deployment](#3.3). For details about the underlying build infrastructure and component compilation, see [Build System](#3.1).

## Build System Architecture

CORE uses a multi-component build system that combines autotools for C components with Poetry for Python dependency management. The build process is orchestrated through Python invoke tasks that handle system dependencies, compilation, and installation.

```mermaid
graph TB
    subgraph "Build Configuration"
        CONFIGURE["configure.ac<br/>Autotools Configuration"]
        MAKEFILE["Makefile.am<br/>Build Rules"]
        PYPROJECT["pyproject.toml<br/>Poetry Dependencies"]
        TASKS["tasks.py<br/>Invoke Automation"]
    end
    
    subgraph "Component Builds"
        NETNS_BUILD["C Components<br/>vnoded/vcmd"]
        DAEMON_BUILD["Python Daemon<br/>core-daemon"]
        PROTO_BUILD["gRPC Stubs<br/>Protocol Buffers"]
        GUI_BUILD["GUI Application<br/>core-gui"]
    end
    
    subgraph "Package Targets"
        DEB["Debian Package<br/>.deb"]
        RPM["RPM Package<br/>.rpm"]
        WHEEL["Python Wheel<br/>.whl"]
        VENV["Virtual Environment<br/>/opt/core/venv"]
    end
    
    CONFIGURE --> NETNS_BUILD
    MAKEFILE --> NETNS_BUILD
    PYPROJECT --> DAEMON_BUILD
    PYPROJECT --> GUI_BUILD
    TASKS --> PROTO_BUILD
    
    NETNS_BUILD --> DEB
    NETNS_BUILD --> RPM
    DAEMON_BUILD --> WHEEL
    DAEMON_BUILD --> VENV
    GUI_BUILD --> VENV
    PROTO_BUILD --> DAEMON_BUILD
    
    TASKS -.-> CONFIGURE
    TASKS -.-> MAKEFILE
    TASKS -.-> PYPROJECT
```

**Build System Components**

The build system consists of four main configuration files that control different aspects of compilation and packaging:

| Component | Purpose | Key Functions |
|-----------|---------|---------------|
| `configure.ac` | Autotools configuration | System dependency checks, C compiler setup |
| `Makefile.am` | Build rules and targets | Component compilation, package generation |
| `pyproject.toml` | Python dependencies | Poetry-managed virtual environment |
| `tasks.py` | Installation automation | Orchestrates entire build process |

Sources: [configure.ac:1-246](), [Makefile.am:1-197](), [daemon/pyproject.toml:1-64](), [tasks.py:1-573]()

## Installation Methods

CORE supports three primary installation approaches, each suited for different deployment scenarios and user requirements.

```mermaid
graph LR
    subgraph "Installation Methods"
        PACKAGE["Package Install<br/>Pre-built deb/rpm"]
        SCRIPT["Script Install<br/>Source compilation"]
        DOCKER["Docker Install<br/>Container deployment"]
    end
    
    subgraph "System Requirements"
        PYTHON["Python 3.10+<br/>pip, venv, tk"]
        NETTOOLS["Network Tools<br/>iproute2, nftables"]
        BUILDTOOLS["Build Tools<br/>gcc, make, autotools"]
    end
    
    subgraph "Output Locations"
        BINARIES["/usr/bin/<br/>vnoded, vcmd"]
        VENV_LOC["/opt/core/venv<br/>Python environment"]
        CONFIG["/opt/core/etc<br/>Configuration"]
        DATA["/opt/core/share<br/>Examples, templates"]
    end
    
    PACKAGE --> BINARIES
    PACKAGE --> VENV_LOC
    SCRIPT --> BINARIES
    SCRIPT --> VENV_LOC
    DOCKER --> VENV_LOC
    
    PYTHON --> PACKAGE
    PYTHON --> SCRIPT
    NETTOOLS --> PACKAGE
    NETTOOLS --> SCRIPT
    BUILDTOOLS --> SCRIPT
    
    PACKAGE --> CONFIG
    SCRIPT --> CONFIG
    PACKAGE --> DATA
    SCRIPT --> DATA
```

**Package-Based Installation**

Pre-built packages are available for supported distributions and handle all system dependencies automatically. The packages include post-install scripts that configure the Python virtual environment.

```bash
# Download from releases page
sudo apt install -y ./core_9.2.1_amd64.deb
# or
sudo yum install -y ./core-9.2.1-1.x86_64.rpm
```

Package installation variables control the installation behavior:

| Variable | Effect | Default |
|----------|--------|---------|
| `NO_VENV=1` | Install to system Python instead of venv | venv install |
| `PYTHON=python3.x` | Specify Python executable | python3 |
| `NO_PYTHON=1` | Skip Python installation entirely | install Python |

**Script-Based Installation**

The script-based method builds from source and provides maximum flexibility for customization. It uses invoke tasks to automate the complex build process.

```bash
git clone https://github.com/coreemu/core.git
cd core
./setup.sh                    # Install build dependencies
source ~/.bashrc              # Reload PATH for pipx tools
inv install                   # Build and install CORE
```

The `install` task in [tasks.py:350-391]() orchestrates the entire process including system dependency installation, compilation, and configuration.

Sources: [docs/install.md:100-168](), [tasks.py:350-391](), [setup.sh:1-38]()

## Installation Workflow

The installation process follows a structured sequence that ensures all dependencies are satisfied before building and installing components.

```mermaid
graph TB
    START[("Start Installation")]
    
    subgraph "Dependency Phase"
        CHECK_DEPS["check_existing_core()<br/>Verify clean system"]
        INSTALL_SYS["install_system()<br/>Package manager deps"]
        SETUP_TOOLS["Setup Build Tools<br/>pipx, poetry, invoke"]
    end
    
    subgraph "Build Phase"
        BUILD_CORE["build_core()<br/>autotools compilation"]
        BUILD_PROTO["Build gRPC Stubs<br/>protoc generation"]
        BUILD_POETRY["install_poetry()<br/>Python environment"]
    end
    
    subgraph "Install Phase"
        INSTALL_CORE["install_core()<br/>make install"]
        INSTALL_FILES["install_core_files()<br/>configs, examples"]
        INSTALL_SERVICE["install_service()<br/>systemd unit"]
        INSTALL_OSPF["install_ospf_mdr()<br/>routing daemon"]
    end
    
    END[("Installation Complete")]
    
    START --> CHECK_DEPS
    CHECK_DEPS --> INSTALL_SYS
    INSTALL_SYS --> SETUP_TOOLS
    SETUP_TOOLS --> BUILD_CORE
    BUILD_CORE --> BUILD_PROTO
    BUILD_PROTO --> BUILD_POETRY
    BUILD_POETRY --> INSTALL_CORE
    INSTALL_CORE --> INSTALL_FILES
    INSTALL_FILES --> INSTALL_SERVICE
    INSTALL_SERVICE --> INSTALL_OSPF
    INSTALL_OSPF --> END
```

**Dependency Verification**

The installation process begins with comprehensive dependency checking implemented in [tasks.py:153-163](). This includes verifying that no conflicting CORE installations exist and that all required system tools are available.

**Build Configuration**

The autotools configuration in [configure.ac:48-134]() performs extensive system capability detection:

- Python 3.10+ with grpc-tools in virtual environment
- Network utilities: `sysctl`, `nft`, `ip`, `tc`, `ethtool`
- Mount utilities for namespace management
- Optional tools: ImageMagick, Open vSwitch

**Component Installation**

Each component has specific installation requirements managed by dedicated functions:

| Component | Function | Purpose |
|-----------|----------|---------|
| C binaries | `install_core()` | vnoded/vcmd to system paths |
| Python environment | `install_poetry()` | Virtual environment at `/opt/core/venv` |
| Configuration | `install_core_files()` | Default configs and examples |
| System service | `install_service()` | systemd unit for daemon |

Sources: [tasks.py:153-163](), [configure.ac:48-134](), [tasks.py:196-244]()

## File System Layout

After installation, CORE components are distributed across the system following standard filesystem hierarchy conventions with a centralized installation under `/opt/core`.

```mermaid
graph TB
    subgraph "System Binaries"
        USR_BIN["/usr/bin/<br/>vnoded, vcmd"]
        USR_LOCAL["/usr/local/bin/<br/>symlinks to venv"]
    end
    
    subgraph "CORE Installation"
        CORE_ROOT["/opt/core/"]
        VENV["/opt/core/venv/<br/>Python environment"]
        ETC["/opt/core/etc/<br/>core.conf, logging.conf"]
        SHARE["/opt/core/share/<br/>examples, tutorials"]
    end
    
    subgraph "Virtual Environment"
        VENV_BIN["/opt/core/venv/bin/<br/>core-daemon, core-gui"]
        VENV_LIB["/opt/core/venv/lib/<br/>Python packages"]
        CORE_PYTHON["/opt/core/venv/bin/python<br/>CORE Python interpreter"]
    end
    
    subgraph "System Integration"
        SYSTEMD["/lib/systemd/system/<br/>core-daemon.service"]
        BIN_HELPER["/usr/local/bin/core-python<br/>venv helper script"]
    end
    
    CORE_ROOT --> VENV
    CORE_ROOT --> ETC
    CORE_ROOT --> SHARE
    VENV --> VENV_BIN
    VENV --> VENV_LIB
    VENV --> CORE_PYTHON
    
    USR_LOCAL -.-> VENV_BIN
    BIN_HELPER -.-> CORE_PYTHON
```

**Installation Paths**

The file layout is configured during the autotools build process and can be customized with prefix options:

| Path | Contents | Configurable |
|------|----------|-------------|
| `/usr/bin` | vnoded, vcmd binaries | No (system path) |
| `/opt/core/venv` | Python virtual environment | No (fixed location) |
| `/opt/core/etc` | Configuration files | Via `CORE_CONF_DIR` |
| `/opt/core/share` | Examples and data files | Via `CORE_DATA_DIR` |
| `/usr/local/bin` | Script symlinks | Via `--prefix` |

**Configuration Files**

The primary configuration files are installed to `/opt/core/etc/`:

- `core.conf` - Main daemon configuration
- `logging.conf` - Python logging configuration

These locations are defined in [configure.ac:20-27]() and substituted throughout the build system.

**Script Integration**

The installation creates a helper script `core-python` that provides access to the CORE virtual environment from system scripts, implemented in [tasks.py:291-304]().

Sources: [configure.ac:20-27](), [tasks.py:283-309](), [tasks.py:291-304]()

## Post-Installation Configuration

After successful installation, several configuration steps ensure CORE operates correctly in the target environment.

### Service Management

CORE includes a systemd service unit for daemon management. The service configuration is generated during installation based on the installation prefix.

```bash
# Enable and start the CORE daemon service
sudo systemctl enable core-daemon
sudo systemctl start core-daemon

# Check service status
sudo systemctl status core-daemon
```

The service unit is created by [tasks.py:246-281]() and installed to the appropriate systemd directory based on the distribution type.

### Docker Integration Issues

Docker's default iptables configuration conflicts with CORE networking. This requires manual resolution:

```bash
# Temporary fix
sudo iptables --policy FORWARD ACCEPT

# Permanent fix - add to /etc/docker/daemon.json
{
  "iptables": false
}
```

### Environment Setup

For script-based installations, the shell environment may need updates to include the pipx-installed tools:

```bash
# Reload shell to pick up pipx PATH changes
source ~/.bashrc

# Verify invoke is available
which inv
```

### Verification

Confirm installation success by checking component availability:

```bash
# Check daemon can start
core-daemon --help

# Check GUI can launch
core-gui --help

# Verify C utilities are installed
which vnoded vcmd
```

Sources: [tasks.py:246-281](), [docs/install.md:310-353]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [.github/workflows/daemon-checks.yml](.github/workflows/daemon-checks.yml)
- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [Makefile.am](Makefile.am)
- [configure.ac](configure.ac)
- [daemon/.pre-commit-config.yaml](daemon/.pre-commit-config.yaml)
- [daemon/Makefile.am](daemon/Makefile.am)
- [daemon/core/constants.py.in](daemon/core/constants.py.in)
- [daemon/poetry.lock](daemon/poetry.lock)
- [daemon/proto/Makefile.am](daemon/proto/Makefile.am)
- [daemon/pyproject.toml](daemon/pyproject.toml)
- [daemon/setup.cfg](daemon/setup.cfg)
- [netns/Makefile.am](netns/Makefile.am)
- [netns/setup.py.in](netns/setup.py.in)

</details>



This document covers CORE's build system infrastructure, including autotools configuration, Python packaging with Poetry, protocol buffer generation, and package creation workflows. The build system supports multiple deployment scenarios from development setups to production packages.

For information about installation methods and deployment, see [Installation Methods](#3.2). For Docker-specific build processes, see [Docker Deployment](#3.3).

## Build System Architecture

CORE uses a hybrid build system combining autotools for system configuration and C components with Poetry for Python dependency management. This architecture supports both development workflows and production packaging.

```mermaid
graph TB
    subgraph "Configuration Layer"
        CONFIGURE["configure.ac<br/>Autotools Configuration"]
        MAKEFILE_TOP["Makefile.am<br/>Top-level Build Rules"]
    end
    
    subgraph "Python Components"
        PYPROJECT["pyproject.toml<br/>Poetry Configuration"]
        POETRY_LOCK["poetry.lock<br/>Dependency Lock"]
        DAEMON_MAKE["daemon/Makefile.am<br/>Python Build Rules"]
    end
    
    subgraph "C Components"  
        NETNS_MAKE["netns/Makefile.am<br/>C Extension Build"]
        LIBEV["libev<br/>Event Library"]
    end
    
    subgraph "Protocol Generation"
        PROTO_MAKE["daemon/proto/Makefile.am<br/>gRPC Generation"]
        PROTO_FILES["*.proto<br/>Service Definitions"]
    end
    
    subgraph "Package Generation"
        FPM_DEB["FPM DEB Generation"]
        FPM_RPM["FPM RPM Generation"] 
        POETRY_WHEEL["Poetry Wheel Build"]
    end
    
    CONFIGURE --> MAKEFILE_TOP
    MAKEFILE_TOP --> DAEMON_MAKE
    MAKEFILE_TOP --> NETNS_MAKE
    DAEMON_MAKE --> PROTO_MAKE
    
    PYPROJECT --> POETRY_LOCK
    PYPROJECT --> POETRY_WHEEL
    
    NETNS_MAKE --> LIBEV
    PROTO_MAKE --> PROTO_FILES
    
    DAEMON_MAKE --> FPM_DEB
    DAEMON_MAKE --> FPM_RPM
    NETNS_MAKE --> FPM_DEB
    NETNS_MAKE --> FPM_RPM
```

Sources: [configure.ac:1-246](), [Makefile.am:1-197](), [daemon/pyproject.toml:1-64](), [daemon/Makefile.am:1-29](), [netns/Makefile.am:1-26]()

## Autotools Configuration System

The `configure.ac` file defines the primary build configuration using autoconf/automake. It establishes version information, build options, and system dependencies required for CORE installation.

```mermaid
graph LR
    subgraph "Core Configuration"
        AC_INIT["AC_INIT(core, 9.2.1)<br/>Version Definition"]
        AM_INIT["AM_INIT_AUTOMAKE<br/>Automake Setup"]
        CONFIG_VARS["CORE_CONF_DIR<br/>CORE_DATA_DIR<br/>Path Variables"]
    end
    
    subgraph "Build Options"
        ENABLE_DAEMON["--enable-daemon<br/>Python Components"]
        ENABLE_PYTHON["--enable-python<br/>Python Bindings"]
        ENABLE_DOCS["--enable-docs<br/>Documentation"]
        ENABLE_VNODED["--enable-vnodedonly<br/>C Utils Only"]
    end
    
    subgraph "System Checks"
        PYTHON_CHECK["AM_PATH_PYTHON(3.10)<br/>Python Version"]
        TOOL_CHECKS["sysctl, nftables, ip<br/>tc, ethtool, mount<br/>System Dependencies"]
        LIBEV_CHECK["PKG_CHECK_MODULES(libev)<br/>Event Library"]
        GRPC_CHECK["grpc_tools.protoc<br/>gRPC Tools"]
    end
    
    subgraph "Conditional Builds"
        WANT_DAEMON["WANT_DAEMON<br/>Automake Conditional"]
        WANT_NETNS["WANT_NETNS<br/>Network Namespace"]
        WANT_DOCS["WANT_DOCS<br/>Documentation Build"]
    end
    
    AC_INIT --> AM_INIT
    AM_INIT --> CONFIG_VARS
    
    ENABLE_DAEMON --> PYTHON_CHECK
    ENABLE_DAEMON --> TOOL_CHECKS
    ENABLE_DAEMON --> GRPC_CHECK
    
    ENABLE_DAEMON --> WANT_DAEMON
    ENABLE_VNODED --> WANT_NETNS
    ENABLE_DOCS --> WANT_DOCS
    
    PYTHON_CHECK --> LIBEV_CHECK
```

The configuration system performs extensive dependency validation, checking for required system tools and libraries. Key configuration variables include `CORE_CONF_DIR="/opt/core/etc"` and `CORE_DATA_DIR="/opt/core/share"` which define installation paths.

Sources: [configure.ac:4-5](), [configure.ac:19-27](), [configure.ac:36-61](), [configure.ac:78-134](), [configure.ac:195-199]()

## Python Package Management

CORE uses Poetry for Python dependency management and packaging. The `pyproject.toml` file defines the package structure, dependencies, and executable scripts.

```mermaid
graph TB
    subgraph "Package Definition"
        PACKAGE_META["name: core<br/>version: 9.2.1<br/>description<br/>authors<br/>license"]
        INCLUDE_FILES["core/api/grpc/*<br/>core/services/defaults/*/templates<br/>core/constants.py<br/>core/gui/data/**/*"]
    end
    
    subgraph "Script Entries"
        DAEMON_SCRIPT["core-daemon<br/>core.scripts.daemon:main"]
        CLI_SCRIPT["core-cli<br/>core.scripts.cli:main"] 
        GUI_SCRIPT["core-gui<br/>core.scripts.gui:main"]
        PLAYER_SCRIPT["core-player<br/>core.scripts.player:main"]
        UTILS["core-route-monitor<br/>core-service-update<br/>core-cleanup"]
    end
    
    subgraph "Dependencies"
        RUNTIME_DEPS["fabric: 3.2.2<br/>grpcio: 1.69.0<br/>lxml: 5.2.2<br/>protobuf: 5.29.3<br/>PyYAML: 6.0.1"]
        DEV_DEPS["pytest: 8.3.4<br/>grpcio-tools: 1.69.0<br/>black: 22.12.0<br/>flake8: 7.1.1<br/>pre-commit: 4.1.0"]
    end
    
    subgraph "Build Configuration"
        BUILD_SYSTEM["poetry>=0.12<br/>poetry.masonry.api"]
        TOOL_CONFIG["isort<br/>black<br/>line_length: 88"]
    end
    
    PACKAGE_META --> INCLUDE_FILES
    PACKAGE_META --> SCRIPT_ENTRIES
    
    SCRIPT_ENTRIES --> DAEMON_SCRIPT
    SCRIPT_ENTRIES --> CLI_SCRIPT
    SCRIPT_ENTRIES --> GUI_SCRIPT
    SCRIPT_ENTRIES --> PLAYER_SCRIPT
    SCRIPT_ENTRIES --> UTILS
    
    DEPENDENCIES --> RUNTIME_DEPS
    DEPENDENCIES --> DEV_DEPS
    
    BUILD_SYSTEM --> TOOL_CONFIG
```

The Poetry configuration manages version locking through `poetry.lock` and provides development tools integration including code formatting (`black`), import sorting (`isort`), and linting (`flake8`).

Sources: [daemon/pyproject.toml:1-25](), [daemon/pyproject.toml:26-38](), [daemon/pyproject.toml:39-47](), [daemon/pyproject.toml:48-63]()

## Component Build Structure

The build system is organized into distinct components, each with specific responsibilities and build targets.

```mermaid
graph LR
    subgraph "Top Level"
        MAKEFILE_TOP["Makefile.am<br/>SUBDIRS Control"]
        CONFIGURE_AC["configure.ac<br/>Configuration"]
    end
    
    subgraph "Daemon Component"
        DAEMON_BUILD["daemon/Makefile.am<br/>Python Package"]
        PROTO_BUILD["daemon/proto/Makefile.am<br/>gRPC Generation"]
        POETRY_FILES["pyproject.toml<br/>poetry.lock"]
    end
    
    subgraph "NetNS Component" 
        NETNS_BUILD["netns/Makefile.am<br/>C Extensions"]
        NETNS_SOURCES["vnoded, vcmd, netns<br/>C Programs"]
        LIBEV_LINK["libev_LIBS<br/>Event Library Linking"]
    end
    
    subgraph "Documentation"
        DOCS_BUILD["docs/Makefile<br/>Sphinx Documentation"]
        DOC_DEPS["sphinx-apidoc<br/>sphinx-rtd-theme"]
    end
    
    MAKEFILE_TOP --> DAEMON_BUILD
    MAKEFILE_TOP --> NETNS_BUILD
    MAKEFILE_TOP --> DOCS_BUILD
    
    DAEMON_BUILD --> PROTO_BUILD
    DAEMON_BUILD --> POETRY_FILES
    
    PROTO_BUILD --> "grpc_tools.protoc<br/>Protocol Generation"
    
    NETNS_BUILD --> NETNS_SOURCES
    NETNS_BUILD --> LIBEV_LINK
    
    DOCS_BUILD --> DOC_DEPS
```

The `SUBDIRS` variable in the top-level `Makefile.am` controls build order: `SUBDIRS = $(DAEMON) $(NETNS) $(DOCS)` with docs built last due to dependencies on binaries.

Sources: [Makefile.am:5-18](), [daemon/Makefile.am:6-11](), [netns/Makefile.am:6-23](), [daemon/proto/Makefile.am:1-7]()

## Protocol Buffer Generation

gRPC protocol buffers are generated during the build process using `grpc_tools.protoc`. The generation creates both Python stubs and type information.

```mermaid
graph TB
    subgraph "Protocol Sources"
        CORE_PROTO["core/api/grpc/core.proto<br/>Main Service Definition"]
        OTHER_PROTOS["services.proto<br/>emane.proto<br/>mobility.proto<br/>Additional Services"]
    end
    
    subgraph "Generation Process"
        PROTOC_PYTHON["grpc_tools.protoc<br/>--python_out<br/>Python Stub Generation"]
        PROTOC_GRPC["grpc_tools.protoc<br/>--grpc_python_out<br/>gRPC Service Generation"]
        PROTOC_PYI["grpc_tools.protoc<br/>--pyi_out<br/>Type Information"]
    end
    
    subgraph "Generated Files"
        PB2_FILES["*_pb2.py<br/>Protocol Buffer Classes"]
        GRPC_FILES["*_pb2_grpc.py<br/>gRPC Service Classes"]
        PYI_FILES["*_pb2.pyi<br/>Type Definitions"]
    end
    
    subgraph "Build Integration"
        VENV_PYTHON["../../venv/bin/python<br/>Virtual Environment"]
        MAKEFILE_PROTO["daemon/proto/Makefile.am<br/>Generation Rules"]
        GITIGNORE_RULE["*_pb2.py<br/>*_pb2_grpc.py<br/>Ignore Generated Files"]
    end
    
    CORE_PROTO --> PROTOC_PYTHON
    OTHER_PROTOS --> PROTOC_PYTHON
    
    PROTOC_PYTHON --> PB2_FILES
    PROTOC_GRPC --> GRPC_FILES  
    PROTOC_PYI --> PYI_FILES
    
    VENV_PYTHON --> PROTOC_PYTHON
    VENV_PYTHON --> PROTOC_GRPC
    VENV_PYTHON --> PROTOC_PYI
    
    MAKEFILE_PROTO --> VENV_PYTHON
    PB2_FILES --> GITIGNORE_RULE
    GRPC_FILES --> GITIGNORE_RULE
```

The protocol generation uses the virtual environment Python installation and generates files that are excluded from version control via `.gitignore`.

Sources: [daemon/proto/Makefile.am:1-7](), [.gitignore:24-26](), [.github/workflows/daemon-checks.yml:34-37]()

## Package Generation Workflows

CORE supports multiple packaging formats using FPM (Effing Package Management) for creating distribution packages.

| Package Type | Target | Dependencies | Components |
|--------------|--------|--------------|------------|
| `core-distributed` DEB | Remote nodes | `ethtool`, `nftables`, `iproute2`, `libev4` | `vnoded`, `vcmd` |
| `core-distributed` RPM | Remote nodes | `ethtool`, `nftables`, `iproute`, `libev` | `vnoded`, `vcmd` |
| `core` DEB | Full installation | All distributed deps + `tk`, `libtk-img` | Full CORE + wheel |
| `core` RPM | Full installation | All distributed deps + `tk` | Full CORE + wheel |

```mermaid
graph TB
    subgraph "Package Sources"
        POETRY_WHEEL["daemon/dist/<br/>core-VERSION-py3-none-any.whl"]
        NETNS_BINS["netns/vnoded<br/>netns/vcmd<br/>C Executables"]
        CONFIG_FILES["package/etc/core.conf<br/>package/etc/logging.conf<br/>Configuration Files"]
        SERVICE_FILE["package/core-daemon.service<br/>Systemd Service"]
    end
    
    subgraph "FPM Generation"
        FPM_DEB_FULL["fpm-deb<br/>Full Package"]
        FPM_RPM_FULL["fpm-rpm<br/>Full Package"] 
        FPM_DEB_DIST["fpm-distributed-deb<br/>Remote Package"]
        FPM_RPM_DIST["fpm-distributed-rpm<br/>Remote Package"]
    end
    
    subgraph "Build Process"
        POETRY_BUILD["cd daemon && poetry build -f wheel<br/>Wheel Generation"]
        FPM_TARGET["make fpm<br/>Package Generation"]
        CLEAN_TARGET["clean-local-fpm<br/>Package Cleanup"]
    end
    
    subgraph "Package Outputs"
        DEB_FILES["core_VERSION_ARCH.deb<br/>core-distributed_VERSION_ARCH.deb"]
        RPM_FILES["core_VERSION_ARCH.rpm<br/>core-distributed_VERSION_ARCH.rpm"]
    end
    
    POETRY_BUILD --> POETRY_WHEEL
    POETRY_WHEEL --> FPM_DEB_FULL
    POETRY_WHEEL --> FPM_RPM_FULL
    
    NETNS_BINS --> FPM_DEB_DIST
    NETNS_BINS --> FPM_RPM_DIST
    NETNS_BINS --> FPM_DEB_FULL
    NETNS_BINS --> FPM_RPM_FULL
    
    CONFIG_FILES --> FPM_DEB_FULL
    CONFIG_FILES --> FPM_RPM_FULL
    SERVICE_FILE --> FPM_DEB_FULL
    SERVICE_FILE --> FPM_RPM_FULL
    
    FPM_TARGET --> FPM_DEB_FULL
    FPM_TARGET --> FPM_RPM_FULL
    FPM_TARGET --> FPM_DEB_DIST
    FPM_TARGET --> FPM_RPM_DIST
    
    FPM_DEB_FULL --> DEB_FILES
    FPM_RPM_FULL --> RPM_FILES
    FPM_DEB_DIST --> DEB_FILES
    FPM_RPM_DIST --> RPM_FILES
```

The FPM package generation includes post-install and post-remove scripts for proper system integration, with different dependency sets for full versus distributed installations.

Sources: [Makefile.am:44-86](), [Makefile.am:88-144](), [Makefile.am:146-158]()

## Development and Testing Integration

The build system integrates with development tools and continuous integration workflows.

```mermaid
graph LR
    subgraph "Code Quality"
        PRECOMMIT[".pre-commit-config.yaml<br/>Git Hooks"]
        ISORT_CHECK["isort --atomic<br/>Import Sorting"]
        BLACK_CHECK["black .<br/>Code Formatting"]
        FLAKE8_CHECK["flake8 .<br/>Linting"]
    end
    
    subgraph "Testing"
        PYTEST_CONFIG["setup.cfg<br/>pytest Configuration"]
        TEST_RUNNER["poetry run pytest --mock tests<br/>Test Execution"]
        MOCK_DEPS["mock: 4.0.2<br/>Test Dependencies"]
    end
    
    subgraph "CI Integration"
        GITHUB_WORKFLOW[".github/workflows/daemon-checks.yml<br/>CI Pipeline"]
        PYTHON_SETUP["Python 3.10.17<br/>Environment Setup"]
        POETRY_INSTALL["poetry install<br/>Dependency Installation"]
        GRPC_GEN["Protocol Generation<br/>CI Verification"]
    end
    
    subgraph "Editor Support"
        EDITORCONFIG[".editorconfig<br/>Editor Configuration"]
        VSCODE_IGNORE[".vscode<br/>Editor Exclusions"]
        PY_SETTINGS["indent_size: 4<br/>max_line_length: 88"]
    end
    
    PRECOMMIT --> ISORT_CHECK
    PRECOMMIT --> BLACK_CHECK  
    PRECOMMIT --> FLAKE8_CHECK
    
    PYTEST_CONFIG --> TEST_RUNNER
    TEST_RUNNER --> MOCK_DEPS
    
    GITHUB_WORKFLOW --> PYTHON_SETUP
    PYTHON_SETUP --> POETRY_INSTALL
    POETRY_INSTALL --> TEST_RUNNER
    POETRY_INSTALL --> GRPC_GEN
    
    EDITORCONFIG --> PY_SETTINGS
    EDITORCONFIG --> VSCODE_IGNORE
```

The development workflow includes pre-commit hooks for code quality, automated testing with pytest, and GitHub Actions for continuous integration verification.

Sources: [daemon/.pre-commit-config.yaml:1-24](), [daemon/setup.cfg:1-10](), [.github/workflows/daemon-checks.yml:1-42](), [.editorconfig:1-19]()

---

# Page: Installation Methods

# Installation Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/daemon-checks.yml](.github/workflows/daemon-checks.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [Makefile.am](Makefile.am)
- [README.md](README.md)
- [configure.ac](configure.ac)
- [daemon/.pre-commit-config.yaml](daemon/.pre-commit-config.yaml)
- [daemon/core/constants.py.in](daemon/core/constants.py.in)
- [daemon/poetry.lock](daemon/poetry.lock)
- [daemon/pyproject.toml](daemon/pyproject.toml)
- [docs/install.md](docs/install.md)
- [setup.sh](setup.sh)
- [tasks.py](tasks.py)

</details>



This document covers the different approaches available for installing CORE on a system, including script-based installation, package installation, and development setup. For information about CORE's build system and compilation process, see [Build System](#3.1). For Docker-based deployment options, see [Docker Deployment](#3.3).

## Overview of Installation Methods

CORE provides three primary installation methods, each targeting different use cases and user requirements. The installation architecture supports both traditional system installations and isolated virtual environment deployments.

### Installation Methods Architecture

```mermaid
graph TB
    subgraph "Installation Methods"
        SCRIPT["Script-Based<br/>install task"]
        PACKAGE["Package-Based<br/>rpm/deb files"]
        DEV["Development Setup<br/>poetry workflow"]
    end
    
    subgraph "Installation Targets"
        VENV["/opt/core/venv<br/>Virtual Environment"]
        SYSTEM["System Python<br/>Local Installation"]
        DIST["Distributed<br/>Multi-host Setup"]
    end
    
    subgraph "Components Installed"
        VNODED["vnoded/vcmd<br/>C Binaries"]
        PYTHON["Python Package<br/>core daemon/gui"]
        CONFIGS["Configuration Files<br/>/opt/core/etc"]
        SYSTEMD["systemd Service<br/>core-daemon.service"]
        OSPF["OSPF MDR<br/>Routing Protocol"]
    end
    
    SCRIPT --> VENV
    SCRIPT --> SYSTEM
    PACKAGE --> VENV
    PACKAGE --> SYSTEM
    DEV --> VENV
    DEV --> SYSTEM
    
    SCRIPT --> VNODED
    SCRIPT --> PYTHON
    SCRIPT --> CONFIGS
    SCRIPT --> SYSTEMD
    SCRIPT --> OSPF
    
    PACKAGE --> VNODED
    PACKAGE --> PYTHON
    PACKAGE --> CONFIGS
    PACKAGE --> SYSTEMD
    
    DEV --> PYTHON
```

Sources: [tasks.py:350-391](), [docs/install.md:100-149](), [Makefile.am:88-144]()

## Script-Based Installation

The script-based installation method uses the `invoke` task runner with Python tasks defined in `tasks.py`. This approach provides the most flexibility and automatically handles system dependencies, building, and configuration.

### Installation Tools and Dependencies

| Tool | Purpose | Version |
|------|---------|---------|
| `pipx` | Isolated Python tool installation | 1.7.1 |
| `invoke` | Task execution framework | 2.2.0 |
| `poetry` | Python dependency management | 1.2.1 |
| `grpcio-tools` | Protocol buffer compilation | 1.69.0 |

### Script Installation Flow

```mermaid
graph TB
    START["setup.sh"]
    DEPS["install_system()<br/>System Dependencies"]
    BUILD["build_core()<br/>C Components"]
    INSTALL_C["install_core()<br/>vnoded/vcmd"]
    INSTALL_PY["install_poetry()<br/>Python Components"]
    INSTALL_FILES["install_core_files()<br/>Scripts & Configs"]
    INSTALL_SVC["install_service()<br/>systemd Service"]
    INSTALL_OSPF["install_ospf_mdr()<br/>Routing Protocol"]
    
    START --> DEPS
    DEPS --> BUILD
    BUILD --> INSTALL_C
    INSTALL_C --> INSTALL_PY
    INSTALL_PY --> INSTALL_FILES
    INSTALL_FILES --> INSTALL_SVC
    INSTALL_SVC --> INSTALL_OSPF
    
    subgraph "build_core() Steps"
        BOOTSTRAP["./bootstrap.sh"]
        CONFIGURE["./configure --prefix"]
        MAKE["make -j$(nproc)"]
        BOOTSTRAP --> CONFIGURE --> MAKE
    end
    
    subgraph "install_poetry() Modes"
        VENV_MODE["Virtual Environment<br/>/opt/core/venv"]
        LOCAL_MODE["Local Installation<br/>System Python"]
    end
    
    BUILD --> BOOTSTRAP
    INSTALL_PY --> VENV_MODE
    INSTALL_PY --> LOCAL_MODE
```

Sources: [tasks.py:350-391](), [tasks.py:196-204](), [tasks.py:206-220](), [setup.sh:1-38]()

The installation process begins with `setup.sh`, which establishes the required tools in a temporary virtual environment. The main installation is then controlled by the `install` task in `tasks.py`, which coordinates multiple installation phases.

### System Dependency Installation

The `install_system()` function handles platform-specific system dependencies:

```mermaid
graph LR
    subgraph "Debian-like Systems"
        DEB_DEPS["automake<br/>pkg-config<br/>gcc<br/>libev-dev<br/>nftables<br/>iproute2<br/>ethtool<br/>tk<br/>bash"]
    end
    
    subgraph "RedHat-like Systems"  
        RH_DEPS["automake<br/>pkgconf-pkg-config<br/>gcc<br/>gcc-c++<br/>libev-devel<br/>nftables<br/>iproute<br/>tk<br/>ethtool<br/>make<br/>bash"]
    end
    
    subgraph "OS Detection"
        OS_INFO["OsInfo.get()<br/>/etc/os-release"]
    end
    
    OS_INFO --> DEB_DEPS
    OS_INFO --> RH_DEPS
```

Sources: [tasks.py:165-194](), [tasks.py:133-150]()

### Python Component Installation

The `install_poetry()` function supports two installation modes controlled by the `local` parameter:

**Virtual Environment Mode (default):**
- Creates `/opt/core/venv` using `python -m venv`
- Installs dependencies with `poetry install`
- Creates `core-python` wrapper script at `/usr/local/bin/core-python`

**Local Mode:**
- Builds wheel with `poetry build -f wheel`
- Installs directly to system Python with `pip install`

Sources: [tasks.py:206-220](), [tasks.py:283-309]()

## Package Installation

Pre-built rpm and deb packages provide a streamlined installation option. These packages are generated using the `fpm` tool and include post-installation scripts to handle Python component setup.

### Package Build Process

```mermaid
graph TB
    subgraph "Package Generation"
        POETRY_BUILD["poetry build -f wheel<br/>daemon/dist/"]
        FPM_DEB["fpm-deb<br/>core_VERSION_ARCH.deb"]
        FPM_RPM["fpm-rpm<br/>core_VERSION_ARCH.rpm"]
        FPM_DIST["fpm-distributed<br/>Minimal Packages"]
    end
    
    subgraph "Package Contents"
        WHEEL["Python Wheel<br/>/opt/core/core-VERSION.whl"]
        BINARIES["vnoded/vcmd<br/>/usr/bin/"]
        SERVICE["systemd Service<br/>/usr/lib/systemd/system/"]
        CONFIGS_PKG["Configuration<br/>/opt/core/etc/"]
        EXAMPLES["Examples<br/>/opt/core/share/"]
    end
    
    POETRY_BUILD --> FPM_DEB
    POETRY_BUILD --> FPM_RPM
    
    FPM_DEB --> WHEEL
    FPM_DEB --> BINARIES
    FPM_DEB --> SERVICE
    FPM_DEB --> CONFIGS_PKG
    FPM_DEB --> EXAMPLES
    
    FPM_RPM --> WHEEL
    FPM_RPM --> BINARIES
    FPM_RPM --> SERVICE
    FPM_RPM --> CONFIGS_PKG
    FPM_RPM --> EXAMPLES
```

Sources: [Makefile.am:146-153](), [Makefile.am:88-144]()

### Package Installation Options

Package installation supports several environment variables to control behavior:

| Environment Variable | Effect |
|---------------------|--------|
| `NO_VENV=1` | Install to system Python instead of virtual environment |
| `PYTHON=python3.9` | Specify Python executable |
| `NO_PYTHON=1` | Skip Python installation entirely |

**Example installations:**
```bash
# Standard virtual environment installation
sudo apt install -y ./core_VERSION_ARCH.deb

# Local system installation
sudo NO_VENV=1 apt install -y ./core_VERSION_ARCH.deb

# Custom Python version with virtual environment  
sudo PYTHON=python3.9 apt install -y ./core_VERSION_ARCH.deb
```

Sources: [docs/install.md:114-134]()

### Post-Installation Scripts

The packages include post-installation scripts that handle Python component setup:

- **Debian:** `package/after-install-deb.sh` and `package/after-remove-deb.sh`
- **RPM:** `package/after-install-rpm.sh` and `package/after-remove-rpm.sh`

These scripts respect the environment variables to determine installation mode and handle Python wheel installation or virtual environment creation.

Sources: [Makefile.am:97-98](), [Makefile.am:127-128]()

## Development Setup

Development installation targets contributors and advanced users who need to modify CORE or access development tools.

### Poetry Development Environment

The development setup uses Poetry for dependency management and includes additional development tools:

```mermaid
graph TB
    subgraph "Development Dependencies"
        PYTEST["pytest 8.3.4<br/>Testing Framework"]
        GRPC_TOOLS["grpcio-tools 1.69.0<br/>Protocol Compilation"]
        BLACK["black 22.12.0<br/>Code Formatting"]
        FLAKE8["flake8 7.1.1<br/>Linting"]
        ISORT["isort 5.13.2<br/>Import Sorting"]
        PRECOMMIT["pre-commit 4.1.0<br/>Git Hooks"]
    end
    
    subgraph "Development Workflow"
        POETRY_INSTALL["poetry install<br/>--with dev"]
        PRECOMMIT_INSTALL["pre-commit install<br/>Git Hooks Setup"]
        PROTO_GEN["Protocol Generation<br/>grpc_tools.protoc"]
    end
    
    POETRY_INSTALL --> PYTEST
    POETRY_INSTALL --> GRPC_TOOLS  
    POETRY_INSTALL --> BLACK
    POETRY_INSTALL --> FLAKE8
    POETRY_INSTALL --> ISORT
    POETRY_INSTALL --> PRECOMMIT
    
    PRECOMMIT_INSTALL --> PRECOMMIT
    GRPC_TOOLS --> PROTO_GEN
```

Sources: [daemon/pyproject.toml:39-46](), [daemon/.pre-commit-config.yaml:1-24]()

### Development Installation Process

Development installation is initiated by passing the `--dev` flag to the install task:

```bash
inv install --dev
```

This triggers development-specific behavior in `install_poetry()`:
- Installs all dependency groups including development tools
- Sets up pre-commit hooks with `poetry run pre-commit install`
- Enables code quality checks (isort, black, flake8)

The development environment also includes testing capabilities:
- `inv test` - Run full test suite with sudo privileges
- `inv test-mock` - Run tests with mocking to avoid sudo requirements
- `inv test-emane` - Run EMANE-specific tests

Sources: [tasks.py:206-220](), [tasks.py:546-573]()

### File Installation Locations

All installation methods result in a consistent file layout:

| Component | Virtual Environment | Local Installation |
|-----------|-------------------|-------------------|
| Python Scripts | `/opt/core/venv/bin/core-*` | `/usr/local/bin/core-*` |
| C Binaries | `/usr/local/bin/vnoded,vcmd` | `/usr/local/bin/vnoded,vcmd` |
| Configuration | `/opt/core/etc/` | `/opt/core/etc/` |
| Examples | `/opt/core/share/` | `/opt/core/share/` |
| Python Packages | `/opt/core/venv/lib/python*/site-packages/` | System site-packages |

For virtual environment installations, symbolic links are created from `/usr/local/bin/` to the scripts in the virtual environment, ensuring they are available on the system PATH.

Sources: [tasks.py:283-309](), [docs/install.md:34-54]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dockerfiles/Dockerfile.emane-python](dockerfiles/Dockerfile.emane-python)
- [dockerfiles/Dockerfile.ubuntu](dockerfiles/Dockerfile.ubuntu)
- [docs/install_docker.md](docs/install_docker.md)

</details>



This page covers CORE's Docker deployment architecture, including container image building, multi-stage build processes, and runtime container configuration. For information about general installation methods, see [Installation Methods](#3.2). For build system details, see [Build System](#3.1).

## Overview

CORE provides a comprehensive Docker deployment solution that packages the complete emulation environment into containers. The Docker implementation supports both headless daemon operations and GUI applications through X11 forwarding, enabling flexible deployment scenarios from development to production environments.

## Docker Architecture

CORE's Docker deployment follows a multi-stage build architecture that separates dependency compilation from runtime image creation, optimizing both build time and final image size.

```mermaid
graph TB
    subgraph "Build Dependencies"
        EMANE_PYTHON["emane-python"]
        OSPF_DEB["ospf-deb"]
    end
    
    subgraph "Base Images"
        UBUNTU_BASE["ubuntu:22.04"]
        ROCKY_BASE["rockylinux:8"]
    end
    
    subgraph "Core Build Stages"
        SYSTEM_DEPS["System Dependencies<br/>python3, iproute2, tcpdump"]
        CORE_INSTALL["CORE Installation<br/>GitHub Release Package"]
        OSPF_INSTALL["OSPF MDR Installation<br/>Source Compilation"]
        EMANE_INSTALL["EMANE Installation<br/>Pre-built Packages"]
        PYTHON_BINDINGS["EMANE Python Bindings<br/>Wheel Installation"]
    end
    
    subgraph "Runtime Container"
        CORE_DAEMON["core-daemon<br/>/opt/core/venv/bin/core-daemon"]
        CORE_GUI["core-gui<br/>X11 Forwarded"]
        VENV["Virtual Environment<br/>/opt/core/venv"]
    end
    
    UBUNTU_BASE --> EMANE_PYTHON
    UBUNTU_BASE --> OSPF_DEB
    UBUNTU_BASE --> SYSTEM_DEPS
    
    SYSTEM_DEPS --> CORE_INSTALL
    CORE_INSTALL --> OSPF_INSTALL
    OSPF_INSTALL --> EMANE_INSTALL
    EMANE_PYTHON --> PYTHON_BINDINGS
    EMANE_INSTALL --> PYTHON_BINDINGS
    
    PYTHON_BINDINGS --> CORE_DAEMON
    PYTHON_BINDINGS --> CORE_GUI
    PYTHON_BINDINGS --> VENV
    
    OSPF_DEB --> OSPF_INSTALL
```

**Docker Multi-Stage Build Architecture**

Sources: [dockerfiles/Dockerfile.ubuntu:1-108](), [dockerfiles/Dockerfile.emane-python:1-41](), [docs/install_docker.md:15-19]()

## Build Process

### EMANE Python Bindings Stage

The first stage builds EMANE Python bindings from source, creating a wheel package for later installation.

```mermaid
graph LR
    subgraph "Dockerfile.emane-python"
        UBUNTU["ubuntu:22.04"]
        BUILD_DEPS["Build Dependencies<br/>automake, g++, git<br/>libprotobuf-dev"]
        PROTOC["Protocol Buffers<br/>protoc-3.19.6"]
        EMANE_SRC["EMANE Source<br/>v1.5.2 checkout"]
        WHEEL_BUILD["Python Wheel<br/>setup.py bdist_wheel"]
        WHEEL_OUTPUT["emane-*.whl<br/>/opt/"]
    end
    
    UBUNTU --> BUILD_DEPS
    BUILD_DEPS --> PROTOC
    PROTOC --> EMANE_SRC
    EMANE_SRC --> WHEEL_BUILD
    WHEEL_BUILD --> WHEEL_OUTPUT
```

**EMANE Python Bindings Build Process**

Sources: [dockerfiles/Dockerfile.emane-python:3-22](), [dockerfiles/Dockerfile.emane-python:24-40]()

### OSPF MDR Build Stage

The OSPF MDR stage compiles the Multi-radio Dynamic Routing protocol implementation and packages it as a Debian package.

| Build Phase | Command | Output |
|-------------|---------|---------|
| Source Clone | `git clone https://github.com/USNavalResearchLaboratory/ospf-mdr.git` | Source tree |
| Bootstrap | `./bootstrap.sh` | Configure scripts |
| Configure | `./configure` | Build configuration |
| Package Build | `make -f quagga.deb.mk build` | `quagga-mr_0.99*.deb` |

Sources: [dockerfiles/Dockerfile.ubuntu:23-32]()

### Main Build Stage

The main build stage assembles the complete CORE environment by installing system dependencies, CORE packages, and compiled components.

```mermaid
graph TB
    subgraph "System Installation"
        SYSTEM_DEPS["System Dependencies<br/>ca-certificates, xterm<br/>python3, python3-tk<br/>iproute2, tcpdump"]
        CORE_PKG["CORE Package<br/>core_9.2.0_amd64.deb<br/>GitHub Release"]
        BUILD_TOOLS["Build Tools<br/>automake, make<br/>g++, git"]
    end
    
    subgraph "Source Builds"
        OSPF_BUILD["OSPF MDR Build<br/>./configure --disable-doc<br/>--enable-user=root"]
        EMANE_PKG["EMANE Installation<br/>emane-1.5.1-release-1<br/>Pre-built Packages"]
    end
    
    subgraph "Final Assembly"
        PYTHON_WHEEL["EMANE Python Wheel<br/>pip install emane-*.whl"]
        VENV_SETUP["Virtual Environment<br/>/opt/core/venv"]
        WORKDIR["Working Directory<br/>/root"]
    end
    
    SYSTEM_DEPS --> CORE_PKG
    CORE_PKG --> BUILD_TOOLS
    BUILD_TOOLS --> OSPF_BUILD
    OSPF_BUILD --> EMANE_PKG
    EMANE_PKG --> PYTHON_WHEEL
    PYTHON_WHEEL --> VENV_SETUP
    VENV_SETUP --> WORKDIR
```

**Main Build Stage Assembly**

Sources: [dockerfiles/Dockerfile.ubuntu:38-53](), [dockerfiles/Dockerfile.ubuntu:55-63](), [dockerfiles/Dockerfile.ubuntu:77-86](), [dockerfiles/Dockerfile.ubuntu:88-101]()

## Container Configuration

### Runtime Parameters

CORE containers require specific runtime parameters to function properly with network namespaces and GUI applications.

| Parameter | Purpose | Value |
|-----------|---------|-------|
| `--privileged` | Network namespace access | Required for vnoded/vcmd |
| `--init` | Process management | Handles zombie processes |
| `-e DISPLAY` | X11 forwarding | GUI application support |
| `-v /tmp/.X11-unix:/tmp/.X11-unix:rw` | X11 socket | GUI display access |

```mermaid
graph LR
    subgraph "Host System"
        X11_SOCKET["/tmp/.X11-unix"]
        DISPLAY_VAR["DISPLAY Environment"]
        XHOST["xhost +local:root"]
    end
    
    subgraph "Container Runtime"
        PRIVILEGED["--privileged<br/>Network Capabilities"]
        VOLUME_MOUNT["-v /tmp/.X11-unix<br/>X11 Socket Access"]
        ENV_DISPLAY["-e DISPLAY<br/>Display Variable"]
        INIT_PROCESS["--init<br/>Process Management"]
    end
    
    subgraph "CORE Processes"
        CORE_DAEMON["core-daemon<br/>Background Service"]
        CORE_GUI["core-gui<br/>X11 Application"]
        VNODED["vnoded<br/>Namespace Management"]
    end
    
    X11_SOCKET --> VOLUME_MOUNT
    DISPLAY_VAR --> ENV_DISPLAY
    XHOST --> CORE_GUI
    
    PRIVILEGED --> VNODED
    VOLUME_MOUNT --> CORE_GUI
    ENV_DISPLAY --> CORE_GUI
    INIT_PROCESS --> CORE_DAEMON
```

**Container Runtime Configuration**

Sources: [docs/install_docker.md:33-44]()

### Entry Point Configuration

The container uses the CORE daemon as the default entry point, enabling immediate emulation capability upon container startup.

```mermaid
graph TB
    subgraph "Container Startup"
        ENTRYPOINT["/opt/core/venv/bin/core-daemon"]
        VENV_PATH["/opt/core/venv"]
        PYTHON_ENV["Python Virtual Environment"]
    end
    
    subgraph "Daemon Services"
        GRPC_SERVER["gRPC Server<br/>API Endpoint"]
        SESSION_MGR["Session Manager<br/>Emulation Control"]
        NODE_MGR["Node Manager<br/>Container Lifecycle"]
    end
    
    subgraph "System Integration"
        NETNS["Network Namespaces<br/>vnoded/vcmd"]
        BRIDGES["Linux Bridges<br/>Network Topology"]
        INTERFACES["Virtual Interfaces<br/>Link Management"]
    end
    
    ENTRYPOINT --> VENV_PATH
    VENV_PATH --> PYTHON_ENV
    PYTHON_ENV --> GRPC_SERVER
    GRPC_SERVER --> SESSION_MGR
    SESSION_MGR --> NODE_MGR
    NODE_MGR --> NETNS
    NETNS --> BRIDGES
    BRIDGES --> INTERFACES
```

**Container Entry Point and Service Architecture**

Sources: [dockerfiles/Dockerfile.ubuntu:103-107](), [docs/install_docker.md:38-39]()

## Deployment Workflow

### Image Building

The complete image building process requires sequential construction of dependency images before the main CORE image.

```bash
# Build EMANE Python bindings
sudo docker build -t emane-python -f dockerfiles/Dockerfile.emane-python .

# Build CORE image with dependencies
sudo docker build -t core -f dockerfiles/Dockerfile.ubuntu .
```

### Container Execution

Container deployment follows a pattern of background daemon startup followed by GUI access through exec commands.

```bash
# Start daemon container
sudo docker run -itd --name core -e DISPLAY \
    -v /tmp/.X11-unix:/tmp/.X11-unix:rw \
    --privileged --init \
    --entrypoint /opt/core/venv/bin/core-daemon core

# Enable X11 access
xhost +local:root

# Launch GUI
sudo docker exec -it core core-gui
```

Sources: [docs/install_docker.md:21-29](), [docs/install_docker.md:36-44]()

## Integration Points

### Virtual Environment Structure

The Docker deployment maintains CORE's virtual environment structure, ensuring consistent Python package management and isolation.

```mermaid
graph TB
    subgraph "Virtual Environment"
        VENV_ROOT["/opt/core/venv"]
        BIN_DIR["/opt/core/venv/bin"]
        LIB_DIR["/opt/core/venv/lib"]
        SITE_PACKAGES["/opt/core/venv/lib/python3.10/site-packages"]
    end
    
    subgraph "CORE Executables"
        CORE_DAEMON_BIN["core-daemon"]
        CORE_GUI_BIN["core-gui"]
        PYTHON_BIN["python"]
        PIP_BIN["pip"]
    end
    
    subgraph "Python Packages"
        CORE_PKG["core package"]
        EMANE_PKG["emane wheel"]
        GRPC_PKG["grpcio packages"]
        PROTOBUF_PKG["protobuf packages"]
    end
    
    VENV_ROOT --> BIN_DIR
    VENV_ROOT --> LIB_DIR
    LIB_DIR --> SITE_PACKAGES
    
    BIN_DIR --> CORE_DAEMON_BIN
    BIN_DIR --> CORE_GUI_BIN
    BIN_DIR --> PYTHON_BIN
    BIN_DIR --> PIP_BIN
    
    SITE_PACKAGES --> CORE_PKG
    SITE_PACKAGES --> EMANE_PKG
    SITE_PACKAGES --> GRPC_PKG
    SITE_PACKAGES --> PROTOBUF_PKG
```

**Virtual Environment Package Structure**

Sources: [dockerfiles/Dockerfile.ubuntu:103-105](), [docs/install_docker.md:39](), [docs/install_docker.md:43]()

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [daemon/core/api/grpc/client.py](daemon/core/api/grpc/client.py)
- [daemon/core/api/grpc/events.py](daemon/core/api/grpc/events.py)
- [daemon/core/api/grpc/grpcutils.py](daemon/core/api/grpc/grpcutils.py)
- [daemon/core/api/grpc/server.py](daemon/core/api/grpc/server.py)
- [daemon/core/api/grpc/wrappers.py](daemon/core/api/grpc/wrappers.py)
- [daemon/core/emulator/data.py](daemon/core/emulator/data.py)
- [daemon/core/xml/corexml.py](daemon/core/xml/corexml.py)
- [daemon/proto/core/api/grpc/core.proto](daemon/proto/core/api/grpc/core.proto)
- [daemon/tests/conftest.py](daemon/tests/conftest.py)
- [daemon/tests/emane/test_emane.py](daemon/tests/emane/test_emane.py)
- [daemon/tests/test_core.py](daemon/tests/test_core.py)
- [daemon/tests/test_distributed.py](daemon/tests/test_distributed.py)
- [daemon/tests/test_grpc.py](daemon/tests/test_grpc.py)
- [daemon/tests/test_xml.py](daemon/tests/test_xml.py)
- [docs/devguide.md](docs/devguide.md)
- [docs/grpc.md](docs/grpc.md)
- [docs/gui.md](docs/gui.md)
- [docs/hitl.md](docs/hitl.md)
- [docs/index.md](docs/index.md)
- [docs/python.md](docs/python.md)

</details>



This document provides essential information for developers working on or extending CORE (Common Open Research Emulator). It covers the core APIs, development patterns, testing frameworks, and architectural guidelines necessary for contributing to the project.

This guide focuses on the programmatic interfaces and development workflows. For installation and setup information, see [Installation and Setup](#3). For detailed API usage examples, see [Core APIs](#4.1). For GUI-specific development, see [GUI Development](#4.3).

## Development Environment

CORE development centers around Python modules and the core daemon. The primary development entry points are through the gRPC API system and direct Python module usage.

**Key Development Files:**
- `daemon/core/api/grpc/server.py` - Main gRPC server implementation
- `daemon/core/api/grpc/client.py` - Client wrapper for gRPC communications  
- `daemon/core/emulator/session.py` - Core session management
- `daemon/tests/` - Comprehensive test suite
- `daemon/proto/core/api/grpc/` - Protocol buffer definitions

Sources: daemon/core/api/grpc/server.py, daemon/core/api/grpc/client.py, docs/devguide.md

## gRPC API Architecture

### API System Overview

```mermaid
graph TB
    subgraph "Client Interfaces"
        CoreGrpcClient["CoreGrpcClient<br/>daemon/core/api/grpc/client.py"]
        InterfaceHelper["InterfaceHelper<br/>IP address generation"]
        Wrappers["Wrappers<br/>daemon/core/api/grpc/wrappers.py"]
    end
    
    subgraph "Protocol Layer"
        CoreProto["core.proto<br/>Main service definitions"]
        ServicesProto["services.proto<br/>Service management"]
        EmaneProto["emane.proto<br/>EMANE configuration"]
        MobilityProto["mobility.proto<br/>Node movement"]
    end
    
    subgraph "Server Implementation"
        CoreGrpcServer["CoreGrpcServer<br/>daemon/core/api/grpc/server.py"]
        GrpcUtils["grpcutils<br/>Data conversion utilities"]
        EventStreamer["EventStreamer<br/>Real-time event streaming"]
    end
    
    subgraph "Core Engine Integration"
        CoreEmu["CoreEmu<br/>Session factory"]
        Session["Session<br/>Emulation state manager"]
        BroadcastManager["BroadcastManager<br/>Event distribution"]
    end
    
    CoreGrpcClient --> Wrappers
    Wrappers --> CoreProto
    CoreProto --> CoreGrpcServer
    CoreGrpcServer --> GrpcUtils
    CoreGrpcServer --> EventStreamer
    GrpcUtils --> Session
    EventStreamer --> BroadcastManager
    CoreEmu --> Session
```

The gRPC API serves as CORE's primary interface, providing comprehensive access to session management, node creation, link configuration, and real-time event streaming. The `CoreGrpcServer` class implements all service methods defined in the protocol buffer files.

Sources: daemon/core/api/grpc/server.py, daemon/core/api/grpc/client.py, daemon/proto/core/api/grpc/core.proto

### Core Service Methods

The `CoreGrpcServer` class provides these primary service categories:

| Service Category | Key Methods | Purpose |
|-----------------|------------|---------|
| Session Management | `CreateSession`, `StartSession`, `StopSession` | Session lifecycle control |
| Node Operations | `AddNode`, `GetNode`, `EditNode`, `DeleteNode` | Node manipulation |
| Link Management | `AddLink`, `EditLink`, `DeleteLink` | Network topology |
| Service Control | `ServiceAction`, `GetNodeService` | Process management |
| Event Streaming | `Events`, `Throughputs`, `CpuUsage` | Real-time monitoring |

**Core Implementation Pattern:**
```python
# Example from CoreGrpcServer.AddNode
def AddNode(self, request: core_pb2.AddNodeRequest, context: ServicerContext) -> core_pb2.AddNodeResponse:
    session = self.get_session(request.session_id, context)
    _type = NodeTypes(request.node.type)
    _class = session.get_node_class(_type)
    position, options = grpcutils.add_node_data(_class, request.node)
    node = session.add_node(_class, request.node.id or None, ...)
```

Sources: daemon/core/api/grpc/server.py:529-555

## Development Workflow Architecture

### Core Development Components

```mermaid
graph TB
    subgraph "Development Entry Points"
        PythonScripts["Python Scripts<br/>Direct API usage"]
        GrpcClient["gRPC Client Development<br/>CoreGrpcClient"]
        TestSuite["Test Development<br/>pytest framework"]
    end
    
    subgraph "Core Implementation"
        Session["Session<br/>daemon/core/emulator/session.py"]
        NodeBase["NodeBase<br/>daemon/core/nodes/base.py"]
        CoreNode["CoreNode<br/>Network namespace containers"]
        ServiceManager["ServiceManager<br/>Process templates"]
    end
    
    subgraph "Extension Points"
        CustomServices["Custom Services<br/>daemon/core/services/"]
        EmaneModels["EMANE Models<br/>daemon/core/emane/models/"]
        NodeTypes["Custom Node Types<br/>NodeBase inheritance"]
    end
    
    subgraph "Testing Infrastructure"
        ConfTest["conftest.py<br/>pytest fixtures"]
        GrpcTests["test_grpc.py<br/>API testing"]
        MockFramework["Mock Framework<br/>PatchManager"]
    end
    
    PythonScripts --> Session
    GrpcClient --> Session
    TestSuite --> ConfTest
    Session --> NodeBase
    NodeBase --> CoreNode
    Session --> ServiceManager
    
    CustomServices --> ServiceManager
    EmaneModels --> Session
    NodeTypes --> NodeBase
    
    ConfTest --> MockFramework
    GrpcTests --> ConfTest
```

The development workflow centers around the `Session` class as the primary orchestrator. Developers can extend CORE through custom services, EMANE models, or new node types. The testing framework provides comprehensive fixtures for development validation.

Sources: daemon/core/emulator/session.py, daemon/tests/conftest.py, daemon/tests/test_grpc.py

## Key Developer Interfaces

### Session Management

The `Session` class provides the core interface for emulation control:

```python
# Primary session operations
session = Session(session_id, config)
session.set_state(EventTypes.CONFIGURATION_STATE)
node = session.add_node(CoreNode, position=position, options=options)
session.add_link(node1_id, node2_id, iface1_data, iface2_data, options)
session.instantiate()  # Start emulation
session.shutdown()     # Clean up
```

Key methods in [daemon/core/emulator/session.py:200-300]():
- `add_node()` - Create nodes with specified types and options
- `add_link()` - Establish network connections between nodes  
- `instantiate()` - Boot all services and activate the emulation
- `broadcast_node()`, `broadcast_link()` - Event distribution

Sources: daemon/core/emulator/session.py

### gRPC Client Development

The `CoreGrpcClient` provides a Python wrapper for gRPC operations:

```python
client = CoreGrpcClient("localhost:50051")
with client.context_connect():
    session = client.create_session()
    node = wrappers.Node(name="n1", type=NodeType.DEFAULT, position=position)
    node_id = client.add_node(session.id, node)
    client.start_session(session)
```

Essential wrapper classes in [daemon/core/api/grpc/wrappers.py:100-700]():
- `Node` - Node configuration data
- `Link` - Link configuration with options
- `Interface` - Network interface definitions
- `Position` - Spatial coordinates

Sources: daemon/core/api/grpc/client.py, daemon/core/api/grpc/wrappers.py

### Data Conversion Layer

The `grpcutils` module handles conversion between protobuf messages and CORE internal data structures:

```python
# Key conversion functions
def add_node_data(_class: type[NodeBase], node_proto: core_pb2.Node) -> tuple[Position, NodeOptions]
def create_nodes(session: Session, node_protos: list[core_pb2.Node]) -> tuple[list[NodeBase], list[Exception]]
def get_node_proto(session: Session, node: NodeBase, emane_configs: list) -> core_pb2.Node
```

Critical for developers implementing custom node types or extending the API.

Sources: daemon/core/api/grpc/grpcutils.py:59-86, daemon/core/api/grpc/grpcutils.py:142-170

## Testing Framework

### Test Infrastructure

The testing system uses pytest with comprehensive fixtures:

```python
# Key fixtures from conftest.py
@pytest.fixture(scope="session")
def global_coreemu(patcher):
    coreemu = CoreEmu(config={"emane_prefix": "/usr"})
    yield coreemu

@pytest.fixture
def grpc_server(module_grpc):
    yield module_grpc
    module_grpc.coreemu.shutdown()

@pytest.fixture
def session(global_session):
    global_session.set_state(EventTypes.CONFIGURATION_STATE)
    yield global_session
```

Mock management through `PatchManager` class enables testing without system dependencies.

Sources: daemon/tests/conftest.py:23-76

### API Testing Patterns

Standard test patterns for gRPC functionality:

```python
def test_add_node(self, grpc_server: CoreGrpcServer):
    client = CoreGrpcClient()
    session = grpc_server.coreemu.create_session()
    
    with client.context_connect():
        position = Position(x=0, y=0)
        node = Node(id=1, name="n1", type=NodeType.DEFAULT, position=position)
        node_id = client.add_node(session.id, node)
    
    assert node_id is not None
    assert session.get_node(node_id, CoreNode) is not None
```

Tests validate both gRPC server responses and internal state consistency.

Sources: daemon/tests/test_grpc.py:215-228

## Event System and Streaming

### Real-time Event Architecture

```mermaid
graph LR
    subgraph "Event Sources"
        NodeEvents["Node Events<br/>Position/state changes"]
        LinkEvents["Link Events<br/>Configuration updates"]
        SessionEvents["Session Events<br/>State transitions"]
        AlertEvents["Alert Events<br/>Error notifications"]
    end
    
    subgraph "Event Processing"
        BroadcastManager["BroadcastManager<br/>Event distribution hub"]
        EventStreamer["EventStreamer<br/>gRPC stream processor"]
        EventHandlers["Event Handlers<br/>Custom listeners"]
    end
    
    subgraph "Client Delivery"
        GrpcStream["gRPC Event Stream"]
        EventQueue["Event Queue<br/>Buffered delivery"]
    end
    
    NodeEvents --> BroadcastManager
    LinkEvents --> BroadcastManager
    SessionEvents --> BroadcastManager
    AlertEvents --> BroadcastManager
    
    BroadcastManager --> EventStreamer
    BroadcastManager --> EventHandlers
    
    EventStreamer --> EventQueue
    EventQueue --> GrpcStream
```

The event system provides real-time updates for all emulation state changes. Developers can register custom event handlers or consume events through gRPC streams.

Sources: daemon/core/api/grpc/events.py

### Event Handler Registration

```python
# Register event handlers
session.broadcast_manager.add_handler(NodeData, node_event_handler)
session.broadcast_manager.add_handler(LinkData, link_event_handler)

# gRPC event streaming
def event_listener(event):
    print(f"Event: {event}")

client.events(session.id, event_listener, [EventType.NODE, EventType.LINK])
```

Event types defined in [daemon/core/api/grpc/events.py:13-78](): `NodeData`, `LinkData`, `EventData`, `AlertData`.

Sources: daemon/core/api/grpc/events.py:81-153, daemon/core/api/grpc/client.py:370-391

## Extension and Customization

### Service Development

Custom services extend the `CoreService` base class:

```python
class CustomService(CoreService):
    name: str = "CustomService"
    group: str = "Custom"
    executables: list[str] = ["custom_daemon"]
    startup: list[str] = ["custom_daemon -d"]
    validate: list[str] = ["pidof custom_daemon"]
    shutdown: list[str] = ["killall custom_daemon"]
```

Services are automatically discovered and integrated into the service management system.

Sources: daemon/core/services/base.py

### Node Type Extension

Custom node types inherit from `NodeBase` or its subclasses:

```python
class CustomNode(CoreNode):
    def __init__(self, session, _id, name, server=None):
        super().__init__(session, _id, name, server)
        # Custom initialization
        
    def startup(self):
        # Custom startup logic
        super().startup()
```

Node types integrate with the session management and gRPC API automatically.

Sources: daemon/core/nodes/base.py

This developer guide provides the foundation for extending CORE's functionality through its well-defined API interfaces and extension points. The gRPC system offers comprehensive access to all emulation capabilities, while the Python API enables direct integration for advanced use cases.

---

# Page: Core APIs

# Core APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [daemon/core/api/grpc/client.py](daemon/core/api/grpc/client.py)
- [daemon/core/api/grpc/events.py](daemon/core/api/grpc/events.py)
- [daemon/core/api/grpc/grpcutils.py](daemon/core/api/grpc/grpcutils.py)
- [daemon/core/api/grpc/server.py](daemon/core/api/grpc/server.py)
- [daemon/core/api/grpc/wrappers.py](daemon/core/api/grpc/wrappers.py)
- [daemon/core/emulator/data.py](daemon/core/emulator/data.py)
- [daemon/core/xml/corexml.py](daemon/core/xml/corexml.py)
- [daemon/proto/core/api/grpc/core.proto](daemon/proto/core/api/grpc/core.proto)
- [daemon/tests/test_grpc.py](daemon/tests/test_grpc.py)
- [docs/devguide.md](docs/devguide.md)
- [docs/grpc.md](docs/grpc.md)
- [docs/gui.md](docs/gui.md)
- [docs/hitl.md](docs/hitl.md)
- [docs/index.md](docs/index.md)
- [docs/python.md](docs/python.md)

</details>



This document covers the programming interfaces available for interacting with CORE (Common Open Research Emulator). These APIs provide programmatic access to CORE's network emulation capabilities, including session management, node creation, topology configuration, and real-time monitoring.

For information about using CORE's graphical interface, see [GUI System](#2.3). For details about CORE's service management system, see [Service System](#2.5).

## gRPC API Architecture

CORE's primary API is built on gRPC (Google Remote Procedure Call), providing a high-performance, language-agnostic interface between clients and the CORE daemon. The gRPC API serves as the communication layer for all external interactions with CORE, including the GUI, command-line tools, and custom scripts.

### API Component Overview

```mermaid
graph TB
    subgraph "Client Applications"
        GUI["core-gui<br/>Tkinter Application"]
        CLI["core-cli<br/>Command Line Tool"]
        SCRIPTS["Custom Python Scripts<br/>User Applications"]
    end
    
    subgraph "gRPC API Layer"
        CLIENT["CoreGrpcClient<br/>Python Client Library"]
        WRAPPERS["wrappers.py<br/>Data Wrapper Classes"]
        PROTO["Protocol Buffers<br/>core.proto, services.proto"]
    end
    
    subgraph "Server Components"
        SERVER["CoreGrpcServer<br/>API Implementation"]
        UTILS["grpcutils.py<br/>Data Conversion"]
        EVENTS["EventStreamer<br/>Real-time Updates"]
    end
    
    subgraph "Core Engine Integration"
        COREEMU["CoreEmu<br/>Session Factory"]
        SESSION["Session<br/>Emulation State"]
        XML["CoreXmlWriter/Reader<br/>Persistence"]
    end
    
    GUI --> CLIENT
    CLI --> CLIENT
    SCRIPTS --> CLIENT
    
    CLIENT --> WRAPPERS
    WRAPPERS --> PROTO
    
    PROTO --> SERVER
    SERVER --> UTILS
    SERVER --> EVENTS
    
    UTILS --> COREEMU
    EVENTS --> SESSION
    XML --> SESSION
    COREEMU --> SESSION
```

The gRPC architecture provides a clean separation between client applications and the CORE daemon, enabling distributed deployments and language-independent client development.

Sources: [daemon/core/api/grpc/server.py:98-141](), [daemon/core/api/grpc/client.py:237-252](), [daemon/proto/core/api/grpc/core.proto:11-131]()

### Protocol Buffer Definitions

The API interface is defined using Protocol Buffers, which provide type-safe, cross-platform message definitions. The main service definition includes comprehensive session, node, and link management capabilities:

```mermaid
graph LR
    subgraph "Core Protocol Buffers"
        CORE["core.proto<br/>CoreApi Service"]
        SERVICES["services.proto<br/>Service Management"]
        EMANE["emane.proto<br/>EMANE Models"]
        MOBILITY["mobility.proto<br/>Node Movement"]
        WLAN["wlan.proto<br/>Wireless Config"]
        COMMON["common.proto<br/>Shared Types"]
    end
    
    subgraph "Generated Classes"
        STUBS["*_pb2_grpc.py<br/>Service Stubs"]
        MESSAGES["*_pb2.py<br/>Message Classes"]
    end
    
    CORE --> STUBS
    SERVICES --> STUBS
    EMANE --> STUBS
    MOBILITY --> STUBS
    WLAN --> STUBS
    COMMON --> MESSAGES
    
    CORE --> MESSAGES
    SERVICES --> MESSAGES
    EMANE --> MESSAGES
```

The `CoreApi` service provides 30+ RPC methods organized into functional groups: session management, node operations, link management, service control, and configuration.

Sources: [daemon/proto/core/api/grpc/core.proto:11-131](), [daemon/core/api/grpc/wrappers.py:1-7]()

## gRPC Server Implementation

The `CoreGrpcServer` class implements the complete gRPC service interface, handling all client requests and managing interactions with the underlying CORE emulation engine.

### Server Architecture

```mermaid
graph TB
    subgraph "CoreGrpcServer Methods"
        SESSION_METHODS["Session Management<br/>CreateSession, StartSession<br/>StopSession, DeleteSession"]
        NODE_METHODS["Node Operations<br/>AddNode, GetNode, EditNode<br/>DeleteNode, NodeCommand"]
        LINK_METHODS["Link Management<br/>AddLink, EditLink, DeleteLink"]
        SERVICE_METHODS["Service Control<br/>ServiceAction, GetServiceDefaults"]
        STREAM_METHODS["Event Streaming<br/>Events, Throughputs, CpuUsage"]
    end
    
    subgraph "Core Integration"
        COREEMU_INSTANCE["self.coreemu<br/>CoreEmu Instance"]
        SESSION_LOOKUP["get_session()<br/>Session Retrieval"]
        NODE_LOOKUP["get_node()<br/>Node Validation"]
    end
    
    subgraph "Data Processing"
        GRPCUTILS["grpcutils.py<br/>Data Conversion"]
        VALIDATION["Request Validation<br/>Error Handling"]
        BROADCAST["Event Broadcasting<br/>Real-time Updates"]
    end
    
    SESSION_METHODS --> SESSION_LOOKUP
    NODE_METHODS --> NODE_LOOKUP
    LINK_METHODS --> SESSION_LOOKUP
    
    SESSION_LOOKUP --> COREEMU_INSTANCE
    NODE_LOOKUP --> SESSION_LOOKUP
    
    GRPCUTILS --> VALIDATION
    VALIDATION --> BROADCAST
```

The server provides centralized request handling with consistent error reporting and automatic event broadcasting for topology changes.

Sources: [daemon/core/api/grpc/server.py:98-123](), [daemon/core/api/grpc/server.py:142-155](), [daemon/core/api/grpc/server.py:157-173]()

### Key Server Methods

| Method Category | Key Methods | Purpose |
|----------------|-------------|---------|
| Session Control | `CreateSession`, `StartSession`, `StopSession` | Session lifecycle management |
| Node Management | `AddNode`, `GetNode`, `MoveNode`, `DeleteNode` | Node creation and manipulation |
| Link Operations | `AddLink`, `EditLink`, `DeleteLink` | Network topology management |
| Service Control | `ServiceAction`, `GetNodeService` | Service lifecycle and configuration |
| Real-time Data | `Events`, `Throughputs`, `CpuUsage` | Live monitoring and event streams |

The server implements comprehensive input validation and error handling, using gRPC status codes to communicate failures to clients.

Sources: [daemon/core/api/grpc/server.py:234-327](), [daemon/core/api/grpc/server.py:529-580](), [daemon/core/api/grpc/server.py:698-826]()

## gRPC Client Library

The `CoreGrpcClient` class provides a Python client library that simplifies interaction with the CORE daemon, handling connection management, data conversion, and error handling.

### Client Architecture

```mermaid
graph TB
    subgraph "CoreGrpcClient Features"
        CONNECTION["Connection Management<br/>context_connect(), address"]
        SESSION_API["Session API<br/>create_session(), start_session()<br/>stop_session(), get_sessions()"]
        NODE_API["Node API<br/>add_node(), get_node()<br/>move_node(), delete_node()"]
        LINK_API["Link API<br/>add_link(), edit_link()<br/>delete_link()"]
        STREAM_API["Streaming API<br/>events(), throughputs()<br/>cpu_usage()"]
    end
    
    subgraph "Helper Classes"
        IFACE_HELPER["InterfaceHelper<br/>IP Address Generation"]
        STREAMERS["Move/Emane Streamers<br/>Bulk Operations"]
        LISTENERS["Event Listeners<br/>Background Processing"]
    end
    
    subgraph "Data Wrappers"
        WRAPPER_CLASSES["Session, Node, Link<br/>Interface, Position, Geo"]
        CONFIG_OPTIONS["ConfigOption<br/>LinkOptions, ServiceData"]
        ENUMS["NodeType, SessionState<br/>AlertLevel, EventType"]
    end
    
    CONNECTION --> SESSION_API
    SESSION_API --> NODE_API
    NODE_API --> LINK_API
    LINK_API --> STREAM_API
    
    IFACE_HELPER --> WRAPPER_CLASSES
    STREAMERS --> WRAPPER_CLASSES
    WRAPPER_CLASSES --> CONFIG_OPTIONS
    CONFIG_OPTIONS --> ENUMS
```

The client library provides both synchronous method calls and asynchronous event streaming, with automatic data conversion between Python objects and Protocol Buffer messages.

Sources: [daemon/core/api/grpc/client.py:237-252](), [daemon/core/api/grpc/client.py:133-174](), [daemon/core/api/grpc/client.py:57-95]()

### Client Usage Patterns

The client supports several usage patterns through context managers and helper classes:

```mermaid
graph LR
    subgraph "Connection Patterns"
        CONTEXT["context_connect()<br/>Automatic Management"]
        MANUAL["connect()/disconnect()<br/>Manual Control"]
    end
    
    subgraph "Data Helpers"
        IP_HELPER["InterfaceHelper<br/>ip4_prefix, ip6_prefix"]
        STREAMERS["MoveNodesStreamer<br/>Bulk Node Movement"]
    end
    
    subgraph "Event Handling"
        EVENT_LISTENERS["event_listener()<br/>throughput_listener()<br/>cpu_listener()"]
        THREADING["Background Threads<br/>Non-blocking Processing"]
    end
    
    CONTEXT --> IP_HELPER
    MANUAL --> IP_HELPER
    IP_HELPER --> STREAMERS
    STREAMERS --> EVENT_LISTENERS
    EVENT_LISTENERS --> THREADING
```

The `InterfaceHelper` class simplifies IP address assignment for network interfaces, while streaming classes enable efficient bulk operations.

Sources: [daemon/core/api/grpc/client.py:133-174](), [daemon/core/api/grpc/client.py:57-95](), [daemon/core/api/grpc/client.py:176-235]()

## Core Data Structures

CORE defines a comprehensive set of data structures for representing network topology, configuration, and state information. These structures serve as the foundation for all API interactions.

### Primary Data Classes

```mermaid
graph TB
    subgraph "Node Data"
        NODE_DATA["NodeData<br/>node, message_type, source"]
        NODE_OPTIONS["NodeOptions<br/>name, model, services<br/>position, server"]
        POSITION["Position<br/>x, y, z, lat, lon, alt"]
    end
    
    subgraph "Interface Data"
        IFACE_DATA["InterfaceData<br/>id, name, mac<br/>ip4, ip4_mask, ip6, ip6_mask"]
        IP_PREFIXES["IpPrefixes<br/>ip4, ip6 networks<br/>gen_iface(), create_iface()"]
    end
    
    subgraph "Link Data"
        LINK_DATA["LinkData<br/>node1_id, node2_id<br/>iface1, iface2, options"]
        LINK_OPTIONS["LinkOptions<br/>delay, bandwidth, loss<br/>jitter, dup, burst"]
    end
    
    subgraph "Event Data"
        EVENT_DATA["EventData<br/>node, event_type, name, data"]
        ALERT_DATA["AlertData<br/>level, source, text, date"]
    end
    
    NODE_DATA --> NODE_OPTIONS
    NODE_OPTIONS --> POSITION
    
    IFACE_DATA --> IP_PREFIXES
    
    LINK_DATA --> LINK_OPTIONS
    LINK_DATA --> IFACE_DATA
    
    EVENT_DATA --> ALERT_DATA
```

These data structures provide type safety and validation for all network topology operations, with automatic conversion between Python objects and Protocol Buffer messages.

Sources: [daemon/core/emulator/data.py:16-333](), [daemon/core/emulator/data.py:100-138](), [daemon/core/emulator/data.py:140-218]()

### Configuration and State Classes

| Class | Purpose | Key Attributes |
|-------|---------|----------------|
| `NodeOptions` | Node creation parameters | `name`, `model`, `services`, `position` |
| `InterfaceData` | Network interface definition | `ip4`, `ip4_mask`, `ip6`, `ip6_mask`, `mac` |
| `LinkOptions` | Link characteristics | `delay`, `bandwidth`, `loss`, `jitter` |
| `LinkData` | Complete link specification | `node1_id`, `node2_id`, `iface1`, `iface2` |
| `EventData` | Session event information | `event_type`, `node`, `name`, `data` |

The `IpPrefixes` helper class automates IP address assignment within specified subnets, supporting both IPv4 and IPv6 addressing.

Sources: [daemon/core/emulator/data.py:52-98](), [daemon/core/emulator/data.py:239-333]()

## Event System

CORE provides a comprehensive event system for real-time monitoring of emulation state changes, supporting both internal coordination and external client notifications.

### Event Architecture

```mermaid
graph TB
    subgraph "Event Types"
        SESSION_EVENTS["SessionEvent<br/>State Changes<br/>Mobility Control"]
        NODE_EVENTS["NodeEvent<br/>Position Updates<br/>Icon Changes"]
        LINK_EVENTS["LinkEvent<br/>Configuration Changes<br/>Add/Delete Operations"]
        ALERT_EVENTS["AlertEvent<br/>Error Notifications<br/>Warning Messages"]
    end
    
    subgraph "Event Processing"
        EVENT_STREAMER["EventStreamer<br/>Queue Management<br/>Handler Registration"]
        BROADCAST_MANAGER["BroadcastManager<br/>Event Distribution<br/>Handler Coordination"]
    end
    
    subgraph "Client Integration"
        GRPC_STREAMING["gRPC Event Stream<br/>Real-time Delivery"]
        EVENT_HANDLERS["Client Event Handlers<br/>Custom Processing"]
        THREADING["Background Threads<br/>Non-blocking Processing"]
    end
    
    SESSION_EVENTS --> EVENT_STREAMER
    NODE_EVENTS --> EVENT_STREAMER
    LINK_EVENTS --> EVENT_STREAMER
    ALERT_EVENTS --> EVENT_STREAMER
    
    EVENT_STREAMER --> BROADCAST_MANAGER
    BROADCAST_MANAGER --> GRPC_STREAMING
    GRPC_STREAMING --> EVENT_HANDLERS
    EVENT_HANDLERS --> THREADING
```

The event system supports selective subscription, allowing clients to receive only the event types they need for optimal performance.

Sources: [daemon/core/api/grpc/events.py:81-154](), [daemon/core/api/grpc/events.py:13-78]()

### Event Handler Implementation

The `EventStreamer` class manages event queues and handler registration, providing thread-safe event processing with configurable timeout handling:

```mermaid
graph LR
    subgraph "Event Flow"
        CORE_ENGINE["Core Engine<br/>State Changes"]
        BROADCAST["BroadcastManager<br/>add_handler()"]
        QUEUE["Event Queue<br/>Timeout: 1 second"]
        PROCESS["process()<br/>Event Conversion"]
        STREAM["gRPC Stream<br/>Client Delivery"]
    end
    
    CORE_ENGINE --> BROADCAST
    BROADCAST --> QUEUE
    QUEUE --> PROCESS
    PROCESS --> STREAM
```

Event handlers are automatically registered and deregistered based on client subscription preferences, ensuring efficient resource usage.

Sources: [daemon/core/api/grpc/events.py:100-139](), [daemon/core/api/grpc/events.py:140-154]()

## XML Configuration API

CORE provides XML-based configuration and persistence through the `CoreXmlWriter` and `CoreXmlReader` classes, enabling session serialization, configuration templates, and integration with external tools.

### XML Structure and Components

```mermaid
graph TB
    subgraph "XML Document Structure"
        SCENARIO["scenario<br/>Root Element"]
        METADATA["session_metadata<br/>Custom Attributes"]
        OPTIONS["session_options<br/>Configuration Parameters"]
        ORIGIN["session_origin<br/>Geographic Reference"]
    end
    
    subgraph "Network Elements"
        NETWORKS["networks<br/>Switch/Hub/WLAN Nodes"]
        DEVICES["devices<br/>Router/Host/PC Nodes"]
        LINKS["links<br/>Network Connections"]
    end
    
    subgraph "Configuration Data"
        SERVICES["service_configurations<br/>Custom Service Templates"]
        MOBILITY["mobility_configurations<br/>Movement Models"]
        EMANE["emane_configurations<br/>Radio Models"]
        HOOKS["session_hooks<br/>Lifecycle Scripts"]
    end
    
    SCENARIO --> METADATA
    SCENARIO --> OPTIONS
    SCENARIO --> ORIGIN
    
    SCENARIO --> NETWORKS
    SCENARIO --> DEVICES
    SCENARIO --> LINKS
    
    SCENARIO --> SERVICES
    SCENARIO --> MOBILITY
    SCENARIO --> EMANE
    SCENARIO --> HOOKS
```

The XML format provides complete session representation, including topology, configuration, and metadata, enabling session sharing and automated deployment.

Sources: [daemon/core/xml/corexml.py:215-381](), [daemon/core/xml/corexml.py:488-650]()

### XML Processing Classes

| Class | Purpose | Key Methods |
|-------|---------|-------------|
| `CoreXmlWriter` | Session serialization | `write_session()`, `get_data()`, `write()` |
| `CoreXmlReader` | Session deserialization | `read()`, `read_nodes()`, `read_links()` |
| `NodeElement` | Node XML generation | `add_position()`, `add_services()` |
| `DeviceElement` | Device-specific XML | `add_class()`, `add_services()` |
| `NetworkElement` | Network node XML | `add_type()`, `add_wireless_config()` |

The XML system supports incremental reading and writing, allowing selective processing of large configuration files.

Sources: [daemon/core/xml/corexml.py:125-213](), [daemon/core/xml/corexml.py:383-485]()

## Data Conversion and Utilities

The `grpcutils` module provides essential data conversion functions between CORE's internal data structures and gRPC Protocol Buffer messages, ensuring type safety and consistent data representation.

### Utility Function Categories

```mermaid
graph TB
    subgraph "Node Conversion"
        ADD_NODE["add_node_data()<br/>Proto to NodeOptions"]
        GET_NODE["get_node_proto()<br/>Node to Proto"]
        CREATE_NODES["create_nodes()<br/>Batch Processing"]
    end
    
    subgraph "Link Conversion"
        ADD_LINK["add_link_data()<br/>Proto to LinkData"]
        CONVERT_LINK["convert_core_link()<br/>CoreLink to Proto"]
        CONVERT_IFACE["convert_iface()<br/>Interface Conversion"]
    end
    
    subgraph "Configuration Utilities"
        CONFIG_OPTIONS["get_config_options()<br/>Config to Proto"]
        SESSION_LOCATION["session_location()<br/>Location Setup"]
        NET_STATS["get_net_stats()<br/>Network Statistics"]
    end
    
    subgraph "Threading Support"
        THREADPOOL["utils.threadpool()<br/>Parallel Processing"]
        BATCH_OPS["Bulk Operations<br/>Exception Handling"]
    end
    
    ADD_NODE --> CREATE_NODES
    GET_NODE --> CREATE_NODES
    
    ADD_LINK --> CONVERT_LINK
    CONVERT_LINK --> CONVERT_IFACE
    
    CONFIG_OPTIONS --> SESSION_LOCATION
    SESSION_LOCATION --> NET_STATS
    
    CREATE_NODES --> THREADPOOL
    THREADPOOL --> BATCH_OPS
```

These utilities handle the complex data transformations required for seamless communication between clients and the CORE engine.

Sources: [daemon/core/api/grpc/grpcutils.py:59-170](), [daemon/core/api/grpc/grpcutils.py:221-279](), [daemon/core/api/grpc/grpcutils.py:377-565]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [daemon/tests/conftest.py](daemon/tests/conftest.py)
- [daemon/tests/emane/test_emane.py](daemon/tests/emane/test_emane.py)
- [daemon/tests/test_core.py](daemon/tests/test_core.py)
- [daemon/tests/test_distributed.py](daemon/tests/test_distributed.py)
- [daemon/tests/test_xml.py](daemon/tests/test_xml.py)

</details>



This document covers CORE's testing infrastructure, including pytest fixtures, test organization patterns, and integration testing approaches. The testing framework provides comprehensive coverage of CORE's emulation capabilities through unit tests, integration tests, and end-to-end scenarios.

For information about CORE's API development, see [Core APIs](#4.1). For GUI testing and development patterns, see [GUI Development](#4.3).

## Test Infrastructure Overview

CORE's testing framework is built on pytest and provides a sophisticated fixture system for managing test dependencies, mocking system interactions, and creating reproducible emulation scenarios.

### Test Infrastructure Architecture

```mermaid
graph TB
    subgraph "Test Configuration"
        CONFTEST["conftest.py<br/>Pytest Configuration"]
        PATCHMGR["PatchManager<br/>Mock Management"]
        MOCKSERVER["MockServer<br/>Test Server"]
    end
    
    subgraph "Core Fixtures"
        GLOBALEMU["global_coreemu<br/>CoreEmu Instance"]
        GLOBALSESSION["global_session<br/>Session Instance"]
        GRPCSERVER["grpc_server<br/>gRPC Test Server"]
        IPPREFIXES["ip_prefixes<br/>IP Address Helper"]
        IFACEHELPER["iface_helper<br/>Interface Helper"]
    end
    
    subgraph "Test Categories"
        CORETEST["test_core.py<br/>Basic Network Tests"]
        XMLTEST["test_xml.py<br/>Persistence Tests"]
        EMANETEST["test_emane.py<br/>Wireless Tests"]
        DISTTEST["test_distributed.py<br/>Distributed Tests"]
    end
    
    subgraph "Test Patterns"
        PARAMTEST["Parametrized Tests<br/>Multiple Scenarios"]
        FIXTURES["Fixture Isolation<br/>Clean State"]
        MOCKING["Mock Strategy<br/>System Isolation"]
        CLEANUP["Automatic Cleanup<br/>Resource Management"]
    end
    
    CONFTEST --> PATCHMGR
    CONFTEST --> MOCKSERVER
    CONFTEST --> GLOBALEMU
    CONFTEST --> GLOBALSESSION
    CONFTEST --> GRPCSERVER
    CONFTEST --> IPPREFIXES
    CONFTEST --> IFACEHELPER
    
    GLOBALEMU --> CORETEST
    GLOBALSESSION --> CORETEST
    GLOBALSESSION --> XMLTEST
    GLOBALSESSION --> EMANETEST
    GLOBALSESSION --> DISTTEST
    
    CORETEST --> PARAMTEST
    XMLTEST --> FIXTURES
    EMANETEST --> MOCKING
    DISTTEST --> CLEANUP
```

Sources: [daemon/tests/conftest.py:1-126](), [daemon/tests/test_core.py:1-144](), [daemon/tests/test_xml.py:1-470](), [daemon/tests/emane/test_emane.py:1-333](), [daemon/tests/test_distributed.py:1-40]()

## Pytest Fixtures and Configuration

The testing framework provides a comprehensive set of fixtures that manage CORE emulation instances, network configuration, and test isolation.

### Core Fixture Hierarchy

```mermaid
graph TD
    subgraph "Session-Scoped Fixtures"
        PATCHER["patcher<br/>PatchManager"]
        GLOBALEMU["global_coreemu<br/>CoreEmu"]
        GLOBALSESSION["global_session<br/>Session"]
        IPPREFIXES["ip_prefixes<br/>IpPrefixes"]
        IFACEHELPER["iface_helper<br/>InterfaceHelper"]
    end
    
    subgraph "Module-Scoped Fixtures"
        MODULEGRPC["module_grpc<br/>CoreGrpcServer"]
    end
    
    subgraph "Function-Scoped Fixtures"
        GRPCSERVER["grpc_server<br/>gRPC Server"]
        SESSION["session<br/>Clean Session"]
    end
    
    subgraph "Configuration"
        PYTESTOPTS["pytest_addoption<br/>CLI Options"]
        TESTGEN["pytest_generate_tests<br/>Parameterization"]
    end
    
    PATCHER --> GLOBALEMU
    PATCHER --> GLOBALSESSION
    GLOBALEMU --> MODULEGRPC
    MODULEGRPC --> GRPCSERVER
    GLOBALSESSION --> SESSION
    
    PYTESTOPTS --> TESTGEN
    TESTGEN --> GLOBALSESSION
```

Sources: [daemon/tests/conftest.py:48-126]()

### PatchManager and Mocking Strategy

The `PatchManager` class provides centralized mock management for system-level operations that should not execute during testing:

```python
class PatchManager:
    def __init__(self):
        self.patches = []

    def patch_obj(self, _cls, attribute, return_value=None):
        p = mock.patch.object(_cls, attribute, return_value=return_value)
        p.start()
        self.patches.append(p)

    def patch(self, func):
        p = mock.patch(func)
        p.start()
        self.patches.append(p)

    def shutdown(self):
        for p in self.patches:
            p.stop()
```

The patcher fixture applies strategic mocks when the `--mock` option is used:

| Mock Target | Purpose |
|-------------|---------|
| `core.utils.cmd` | Prevents actual system command execution |
| `core.utils.which` | Mocks executable detection |
| `core.emulator.hooks._run_callback` | Prevents hook execution |
| `core.emulator.hooks._run_script` | Prevents script execution |
| `core.nodes.netclient.get_net_client` | Mocks network client |
| `CoreNode.create_file` | Prevents file system operations |

Sources: [daemon/tests/conftest.py:23-61]()

## Test Organization and Patterns

CORE's tests are organized into focused test classes that cover specific functional areas using consistent patterns.

### Test Class Structure

```mermaid
graph LR
    subgraph "Basic Network Tests"
        TESTCORE["TestCore"]
        WIREDPING["test_wired_ping<br/>Parametrized"]
        WLANPING["test_wlan_ping"]
        MOBILITY["test_mobility"]
    end
    
    subgraph "Persistence Tests"
        TESTXML["TestXml"]
        HOOKS["test_xml_hooks"]
        PTP["test_xml_ptp"]
        SERVICES["test_xml_ptp_services"]
        XMLMOBILITY["test_xml_mobility"]
        LINKOPTS["test_link_options"]
    end
    
    subgraph "Wireless Tests"
        TESTEMANE["TestEmane"]
        MULTIFACE["test_two_emane_interfaces"]
        MODELS["test_models<br/>Parametrized"]
        EMANEXML["test_xml_emane"]
    end
    
    subgraph "Distributed Tests"
        TESTDIST["TestDistributed"]
        REMOTENODE["test_remote_node"]
        REMOTEBRIDGE["test_remote_bridge"]
    end
    
    TESTCORE --> WIREDPING
    TESTCORE --> WLANPING
    TESTCORE --> MOBILITY
    
    TESTXML --> HOOKS
    TESTXML --> PTP
    TESTXML --> SERVICES
    TESTXML --> XMLMOBILITY
    TESTXML --> LINKOPTS
    
    TESTEMANE --> MULTIFACE
    TESTEMANE --> MODELS
    TESTEMANE --> EMANEXML
    
    TESTDIST --> REMOTENODE
    TESTDIST --> REMOTEBRIDGE
```

Sources: [daemon/tests/test_core.py:33-144](), [daemon/tests/test_xml.py:17-470](), [daemon/tests/emane/test_emane.py:47-333](), [daemon/tests/test_distributed.py:6-40]()

### Parametrized Testing Pattern

CORE extensively uses pytest parametrization to test multiple scenarios with the same test logic:

```python
_WIRED = [HubNode, SwitchNode]
_EMANE_MODELS = [
    EmaneIeee80211abgModel,
    EmaneRfPipeModel,
    EmaneBypassModel,
    EmaneCommEffectModel,
    EmaneTdmaModel,
]

@pytest.mark.parametrize("net_type", _WIRED)
def test_wired_ping(self, session: Session, net_type: Type[NodeBase], ip_prefixes: IpPrefixes):
    # Test logic that works with any wired network type

@pytest.mark.parametrize("model", _EMANE_MODELS)
def test_models(self, session: Session, model: Type[EmaneModel], ip_prefixes: IpPrefixes):
    # Test logic that works with any EMANE model
```

Sources: [daemon/tests/test_core.py:20-21, 34-44](), [daemon/tests/emane/test_emane.py:24-30, 92-96]()

## Integration Testing Approach

CORE's integration tests create complete emulation scenarios and verify end-to-end functionality through actual network communication.

### Network Connectivity Testing

The testing framework includes a standardized ping utility for verifying network connectivity:

```python
def ping(from_node: CoreNode, to_node: CoreNode, ip_prefixes: IpPrefixes):
    address = ip_prefixes.ip4_address(to_node.id)
    try:
        from_node.cmd(f"ping -c 1 {address}")
        status = 0
    except CoreCommandError as e:
        status = e.returncode
    return status
```

### Test Execution Flow

```mermaid
graph TD
    subgraph "Test Setup"
        CREATENET["Create Network Topology"]
        ADDNODES["Add CoreNode/Network Nodes"]
        ADDLINKS["Add Links with IP Configuration"]
        SETCONFIG["Set Model/Service Configuration"]
    end
    
    subgraph "Test Execution"
        INSTANTIATE["session.instantiate()"]
        VALIDATE["Validate Connectivity"]
        TESTLOGIC["Execute Test Logic"]
    end
    
    subgraph "Test Cleanup"
        DATACOLLECT["session.data_collect()"]
        CLEAR["session.clear()"]
        SHUTDOWN["Resource Cleanup"]
    end
    
    CREATENET --> ADDNODES
    ADDNODES --> ADDLINKS
    ADDLINKS --> SETCONFIG
    SETCONFIG --> INSTANTIATE
    INSTANTIATE --> VALIDATE
    VALIDATE --> TESTLOGIC
    TESTLOGIC --> DATACOLLECT
    DATACOLLECT --> CLEAR
    CLEAR --> SHUTDOWN
```

Sources: [daemon/tests/test_core.py:46-63](), [daemon/tests/conftest.py:108-114]()

## XML Persistence Testing

A significant portion of CORE's test suite validates XML serialization and deserialization functionality, ensuring session state can be reliably saved and restored.

### XML Test Pattern

```mermaid
graph LR
    subgraph "Create Scenario"
        SETUP["Setup Network"]
        CONFIG["Configure Components"]
        INSTANTIATE["Instantiate Session"]
    end
    
    subgraph "Persistence"
        SAVEXML["session.save_xml()"]
        SHUTDOWN["session.shutdown()"]
        VERIFY["Verify Clean State"]
    end
    
    subgraph "Restoration"
        OPENXML["session.open_xml()"]
        VALIDATE["Validate Restoration"]
        TESTSTATE["Test Restored State"]
    end
    
    SETUP --> CONFIG
    CONFIG --> INSTANTIATE
    INSTANTIATE --> SAVEXML
    SAVEXML --> SHUTDOWN
    SHUTDOWN --> VERIFY
    VERIFY --> OPENXML
    OPENXML --> VALIDATE
    VALIDATE --> TESTSTATE
```

The XML tests cover multiple aspects of session persistence:

| Test Category | Coverage |
|---------------|----------|
| Basic Topology | Node creation, link establishment |
| Service Configuration | Custom service templates and commands |
| EMANE Configuration | Wireless model parameters |
| Mobility Settings | Movement models and parameters |
| Link Options | Bandwidth, delay, loss, jitter settings |
| Hook Scripts | Runtime and instantiation hooks |

Sources: [daemon/tests/test_xml.py:18-470]()

## EMANE Integration Testing

EMANE tests validate wireless network emulation functionality across multiple radio models and configuration scenarios.

### EMANE Test Components

```mermaid
graph TB
    subgraph "EMANE Models Tested"
        IEEE80211["EmaneIeee80211abgModel"]
        RFPIPE["EmaneRfPipeModel"]
        BYPASS["EmaneBypassModel"]
        COMMEFFECT["EmaneCommEffectModel"]
        TDMA["EmaneTdmaModel"]
    end
    
    subgraph "Configuration Levels"
        GLOBALCONFIG["Global Model Config"]
        NODECONFIG["Node-Specific Config"]
        IFACECONFIG["Interface-Specific Config"]
    end
    
    subgraph "Test Scenarios"
        MULTIFACE["Multiple EMANE Interfaces"]
        CONNECTIVITY["Wireless Connectivity"]
        PERSISTENCE["Configuration Persistence"]
    end
    
    IEEE80211 --> GLOBALCONFIG
    RFPIPE --> NODECONFIG
    BYPASS --> IFACECONFIG
    COMMEFFECT --> MULTIFACE
    TDMA --> CONNECTIVITY
    
    GLOBALCONFIG --> PERSISTENCE
    NODECONFIG --> PERSISTENCE
    IFACECONFIG --> PERSISTENCE
```

Sources: [daemon/tests/emane/test_emane.py:24-30, 48-333]()

## Test Configuration and Execution

The testing framework provides command-line options for controlling test behavior and enabling different testing modes.

### Command Line Options

| Option | Purpose | Usage |
|--------|---------|--------|
| `--distributed` | Specify distributed server address | `pytest --distributed=127.0.0.1` |
| `--mock` | Enable mock mode for system isolation | `pytest --mock` |

### Distributed Testing Configuration

```python
def pytest_generate_tests(metafunc):
    distributed_param = "distributed_address"
    if distributed_param in metafunc.fixturenames:
        distributed_address = metafunc.config.getoption("distributed")
        metafunc.parametrize(distributed_param, [distributed_address])
```

This allows distributed tests to be parameterized with the target server address, enabling testing across multiple CORE instances.

Sources: [daemon/tests/conftest.py:116-126](), [daemon/tests/test_distributed.py:1-40]()

The testing framework provides comprehensive coverage of CORE's functionality while maintaining clean test isolation and efficient resource management through its sophisticated fixture system.

---

# Page: GUI Development

# GUI Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [daemon/core/gui/app.py](daemon/core/gui/app.py)
- [daemon/core/gui/coreclient.py](daemon/core/gui/coreclient.py)
- [daemon/core/gui/dialogs/alerts.py](daemon/core/gui/dialogs/alerts.py)
- [daemon/core/gui/dialogs/canvaswallpaper.py](daemon/core/gui/dialogs/canvaswallpaper.py)
- [daemon/core/gui/dialogs/colorpicker.py](daemon/core/gui/dialogs/colorpicker.py)
- [daemon/core/gui/dialogs/emaneconfig.py](daemon/core/gui/dialogs/emaneconfig.py)
- [daemon/core/gui/dialogs/linkconfig.py](daemon/core/gui/dialogs/linkconfig.py)
- [daemon/core/gui/dialogs/mobilityconfig.py](daemon/core/gui/dialogs/mobilityconfig.py)
- [daemon/core/gui/dialogs/mobilityplayer.py](daemon/core/gui/dialogs/mobilityplayer.py)
- [daemon/core/gui/dialogs/nodeconfig.py](daemon/core/gui/dialogs/nodeconfig.py)
- [daemon/core/gui/dialogs/nodeservice.py](daemon/core/gui/dialogs/nodeservice.py)
- [daemon/core/gui/dialogs/serviceconfig.py](daemon/core/gui/dialogs/serviceconfig.py)
- [daemon/core/gui/dialogs/sessionoptions.py](daemon/core/gui/dialogs/sessionoptions.py)
- [daemon/core/gui/dialogs/sessions.py](daemon/core/gui/dialogs/sessions.py)
- [daemon/core/gui/dialogs/shapemod.py](daemon/core/gui/dialogs/shapemod.py)
- [daemon/core/gui/dialogs/throughput.py](daemon/core/gui/dialogs/throughput.py)
- [daemon/core/gui/dialogs/wlanconfig.py](daemon/core/gui/dialogs/wlanconfig.py)
- [daemon/core/gui/graph/edges.py](daemon/core/gui/graph/edges.py)
- [daemon/core/gui/graph/graph.py](daemon/core/gui/graph/graph.py)
- [daemon/core/gui/graph/manager.py](daemon/core/gui/graph/manager.py)
- [daemon/core/gui/graph/node.py](daemon/core/gui/graph/node.py)
- [daemon/core/gui/graph/shape.py](daemon/core/gui/graph/shape.py)
- [daemon/core/gui/graph/tags.py](daemon/core/gui/graph/tags.py)
- [daemon/core/gui/images.py](daemon/core/gui/images.py)
- [daemon/core/gui/interface.py](daemon/core/gui/interface.py)
- [daemon/core/gui/menubar.py](daemon/core/gui/menubar.py)
- [daemon/core/gui/nodeutils.py](daemon/core/gui/nodeutils.py)
- [daemon/core/gui/statusbar.py](daemon/core/gui/statusbar.py)
- [daemon/core/gui/task.py](daemon/core/gui/task.py)
- [daemon/core/gui/toolbar.py](daemon/core/gui/toolbar.py)
- [daemon/core/gui/validation.py](daemon/core/gui/validation.py)
- [daemon/core/gui/widgets.py](daemon/core/gui/widgets.py)
- [daemon/proto/core/api/grpc/services.proto](daemon/proto/core/api/grpc/services.proto)

</details>



This document provides a comprehensive guide for developing and extending the CORE GUI. It covers the Tkinter-based graphical user interface architecture, component relationships, dialog frameworks, and extension patterns. For information about the underlying emulation engine, see [Core Emulation Engine](#2.1). For details about the gRPC API that the GUI communicates with, see [API Layer](#2.2).

## Architecture Overview

The CORE GUI is built using Python's Tkinter framework with a modular architecture that separates concerns between visualization, communication, and user interaction. The system follows a Model-View-Controller pattern where the `CoreClient` acts as the controller, canvas components handle visualization, and dialogs manage user interactions.

## GUI Application Architecture

```mermaid
graph TB
    subgraph "Main Application"
        APP["Application<br/>(ttk.Frame)"]
        MASTER["tk.Tk<br/>Master Window"]
    end
    
    subgraph "Core Components"
        CLIENT["CoreClient<br/>gRPC Communication"]
        MANAGER["CanvasManager<br/>Multi-Canvas Control"]
        MENUBAR["Menubar<br/>File/Edit/Tools"]
        TOOLBAR["Toolbar<br/>Design/Runtime Tools"]
        STATUSBAR["StatusBar<br/>Status/Alerts"]
    end
    
    subgraph "Canvas System"
        CANVAS["CanvasGraph<br/>Drawing Surface"]
        NODES["CanvasNode<br/>Visual Nodes"]
        EDGES["CanvasEdge<br/>Visual Links"]
        SHAPES["Shape<br/>Annotations"]
    end
    
    subgraph "Dialog Framework"
        NODECONFIG["NodeConfigDialog"]
        SERVICECONFIG["ServiceConfigDialog"]
        LINKCONFIG["LinkConfigurationDialog"]
        SESSIONS["SessionsDialog"]
    end
    
    subgraph "Widget System"
        CONFIGFRAME["ConfigFrame<br/>Config Management"]
        WIDGETS["Custom Widgets<br/>Validation/Input"]
        THEMES["Theme System<br/>Styling/Scaling"]
    end
    
    MASTER --> APP
    APP --> CLIENT
    APP --> MANAGER
    APP --> MENUBAR
    APP --> TOOLBAR
    APP --> STATUSBAR
    
    MANAGER --> CANVAS
    CANVAS --> NODES
    CANVAS --> EDGES
    CANVAS --> SHAPES
    
    APP --> NODECONFIG
    APP --> SERVICECONFIG
    APP --> LINKCONFIG
    APP --> SESSIONS
    
    NODECONFIG --> CONFIGFRAME
    SERVICECONFIG --> CONFIGFRAME
    LINKCONFIG --> WIDGETS
    CONFIGFRAME --> WIDGETS
    WIDGETS --> THEMES
```

**Sources:** [daemon/core/gui/app.py:30-62](), [daemon/core/gui/coreclient.py:62-100](), [daemon/core/gui/graph/manager.py:70-122]()

## Core Application Components

### Application Class

The `Application` class serves as the main container and coordinator for all GUI components. It inherits from `ttk.Frame` and manages the overall application lifecycle.

```mermaid
graph TB
    subgraph "Application Initialization"
        INIT["__init__<br/>Setup proxy, session_id"]
        SETUP_SCALING["setup_scaling<br/>Configure fonts and scale"]
        SETUP_THEME["setup_theme<br/>Load themes and styles"]
        SETUP_APP["setup_app<br/>Window configuration"]
        DRAW["draw<br/>Create UI components"]
    end
    
    subgraph "Component Management"
        MENUBAR_COMP["self.menubar: Menubar"]
        TOOLBAR_COMP["self.toolbar: Toolbar"]
        MANAGER_COMP["self.manager: CanvasManager"]
        STATUSBAR_COMP["self.statusbar: StatusBar"]
        CORE_COMP["self.core: CoreClient"]
    end
    
    subgraph "Display System"
        INFOBAR["self.infobar: ttk.Frame"]
        INFO_FRAME["self.info_frame: InfoFrameBase"]
        SHOW_INFO["display_info()<br/>Show component details"]
        CLEAR_INFO["clear_info()<br/>Clear display"]
    end
    
    INIT --> SETUP_SCALING
    SETUP_SCALING --> SETUP_THEME
    SETUP_THEME --> SETUP_APP
    SETUP_APP --> DRAW
    
    DRAW --> MENUBAR_COMP
    DRAW --> TOOLBAR_COMP
    DRAW --> MANAGER_COMP
    DRAW --> STATUSBAR_COMP
    DRAW --> CORE_COMP
    
    SHOW_INFO --> INFO_FRAME
    CLEAR_INFO --> INFOBAR
```

**Sources:** [daemon/core/gui/app.py:30-62](), [daemon/core/gui/app.py:111-129](), [daemon/core/gui/app.py:148-164]()

### CoreClient Communication Layer

The `CoreClient` manages all communication with the CORE daemon through gRPC, handling session state, node management, and event streaming.

```mermaid
graph TB
    subgraph "CoreClient Core"
        CLIENT["CoreClient"]
        GRPC_CLIENT["_client: CoreGrpcClient"]
        SESSION["session: Session"]
        APP_REF["app: Application"]
    end
    
    subgraph "Data Management"
        CANVAS_NODES["canvas_nodes: dict[int, CanvasNode]"]
        LINKS["links: dict[str, CanvasEdge]"]
        SERVICES["services: dict[str, Service]"]
        CUSTOM_NODES["custom_nodes: dict[str, NodeDraw]"]
    end
    
    subgraph "Event Handling"
        HANDLE_EVENTS["handle_events()<br/>Process daemon events"]
        HANDLE_LINK["handle_link_event()<br/>Link changes"]
        HANDLE_NODE["handle_node_event()<br/>Node changes"]
        HANDLE_THROUGHPUT["handle_throughputs()<br/>Traffic data"]
    end
    
    subgraph "Session Management"
        CREATE_SESSION["create_new_session()"]
        JOIN_SESSION["join_session()"]
        START_SESSION["start_session()"]
        STOP_SESSION["stop_session()"]
    end
    
    CLIENT --> GRPC_CLIENT
    CLIENT --> SESSION
    CLIENT --> APP_REF
    
    CLIENT --> CANVAS_NODES
    CLIENT --> LINKS
    CLIENT --> SERVICES
    CLIENT --> CUSTOM_NODES
    
    GRPC_CLIENT --> HANDLE_EVENTS
    HANDLE_EVENTS --> HANDLE_LINK
    HANDLE_EVENTS --> HANDLE_NODE
    HANDLE_EVENTS --> HANDLE_THROUGHPUT
    
    CLIENT --> CREATE_SESSION
    CLIENT --> JOIN_SESSION
    CLIENT --> START_SESSION
    CLIENT --> STOP_SESSION
```

**Sources:** [daemon/core/gui/coreclient.py:62-100](), [daemon/core/gui/coreclient.py:158-199](), [daemon/core/gui/coreclient.py:309-350]()

## Canvas and Visualization System

### CanvasGraph Component

The `CanvasGraph` provides the main drawing surface for network topology visualization with support for nodes, links, shapes, and background images.

```mermaid
graph TB
    subgraph "CanvasGraph Structure"
        CANVAS["CanvasGraph<br/>(tk.Canvas)"]
        DIMENSIONS["current_dimensions: tuple[int, int]"]
        RATIO["ratio: float<br/>Zoom level"]
        OFFSET["offset: tuple[int, int]<br/>Pan position"]
    end
    
    subgraph "Content Management"
        NODES_DICT["nodes: dict[int, CanvasNode]"]
        SHAPES_DICT["shapes: dict[int, Shape]"]
        SHADOW_NODES["shadow_nodes: dict[int, ShadowNode]"]
        WIRELESS_NET["wireless_network: dict[int, set[int]]"]
    end
    
    subgraph "Interaction Handling"
        CLICK_PRESS["click_press()<br/>Start interactions"]
        CLICK_RELEASE["click_release()<br/>Complete actions"]
        CLICK_MOTION["click_motion()<br/>Handle dragging"]
        GET_SELECTED["get_selected()<br/>Find objects"]
    end
    
    subgraph "Drawing Operations"
        ADD_NODE["add_node()<br/>Create node visuals"]
        DRAW_GRID["draw_grid()<br/>Background grid"]
        DRAW_WALLPAPER["draw_wallpaper()<br/>Background image"]
        ZOOM["zoom()<br/>Scale view"]
    end
    
    CANVAS --> DIMENSIONS
    CANVAS --> RATIO
    CANVAS --> OFFSET
    
    CANVAS --> NODES_DICT
    CANVAS --> SHAPES_DICT
    CANVAS --> SHADOW_NODES
    CANVAS --> WIRELESS_NET
    
    CANVAS --> CLICK_PRESS
    CANVAS --> CLICK_RELEASE
    CANVAS --> CLICK_MOTION
    CANVAS --> GET_SELECTED
    
    CANVAS --> ADD_NODE
    CANVAS --> DRAW_GRID
    CANVAS --> DRAW_WALLPAPER
    CANVAS --> ZOOM
```

**Sources:** [daemon/core/gui/graph/graph.py:36-85](), [daemon/core/gui/graph/graph.py:191-231](), [daemon/core/gui/graph/graph.py:348-420]()

### CanvasManager Multi-Canvas Control

The `CanvasManager` coordinates multiple canvas instances and manages global settings for visualization and interaction modes.

```mermaid
graph TB
    subgraph "CanvasManager Core"
        MANAGER["CanvasManager"]
        NOTEBOOK["notebook: ttk.Notebook"]
        CANVASES["canvases: dict[int, CanvasGraph]"]
        MODE["mode: GraphMode"]
    end
    
    subgraph "Global Settings"
        SHOW_NODE_LABELS["show_node_labels: ShowNodeLabels"]
        SHOW_LINK_LABELS["show_link_labels: ShowLinkLabels"]
        SHOW_LINKS["show_links: ShowLinks"]
        SHOW_WIRELESS["show_wireless: ShowVar"]
    end
    
    subgraph "Edge Management"
        EDGES["edges: dict[str, CanvasEdge]"]
        WIRELESS_EDGES["wireless_edges: dict[str, CanvasWirelessEdge]"]
        ADD_WIRED["add_wired_edge()"]
        ADD_WIRELESS["add_wireless_edge()"]
    end
    
    subgraph "Canvas Operations"
        ADD_CANVAS["add_canvas()<br/>Create new canvas"]
        DELETE_CANVAS["delete_canvas()<br/>Remove canvas"]
        CURRENT["current()<br/>Get active canvas"]
        JOIN["join()<br/>Load session data"]
    end
    
    MANAGER --> NOTEBOOK
    MANAGER --> CANVASES
    MANAGER --> MODE
    
    MANAGER --> SHOW_NODE_LABELS
    MANAGER --> SHOW_LINK_LABELS
    MANAGER --> SHOW_LINKS
    MANAGER --> SHOW_WIRELESS
    
    MANAGER --> EDGES
    MANAGER --> WIRELESS_EDGES
    MANAGER --> ADD_WIRED
    MANAGER --> ADD_WIRELESS
    
    MANAGER --> ADD_CANVAS
    MANAGER --> DELETE_CANVAS
    MANAGER --> CURRENT
    MANAGER --> JOIN
```

**Sources:** [daemon/core/gui/graph/manager.py:70-122](), [daemon/core/gui/graph/manager.py:163-192](), [daemon/core/gui/graph/manager.py:211-276]()

## Node and Edge Visualization

### CanvasNode Implementation

The `CanvasNode` class provides visual representation and interaction handling for network nodes.

```mermaid
graph TB
    subgraph "CanvasNode Structure"
        CANVAS_NODE["CanvasNode"]
        CORE_NODE["core_node: Node"]
        IMAGE["image: PhotoImage"]
        CANVAS_REF["canvas: CanvasGraph"]
        NODE_ID["id: int<br/>Canvas object ID"]
    end
    
    subgraph "Visual Components"
        TEXT_ID["text_id: int<br/>Label canvas ID"]
        ANTENNAS["antennas: list[int]<br/>Wireless indicators"]
        TOOLTIP["tooltip: CanvasTooltip"]
        HIDDEN["hidden: bool"]
    end
    
    subgraph "Connections"
        EDGES["edges: set[CanvasEdge]"]
        WIRELESS_EDGES["wireless_edges: set[CanvasWirelessEdge]"]
        IFACES["ifaces: dict[int, Interface]"]
    end
    
    subgraph "Interaction Methods"
        DOUBLE_CLICK["double_click()<br/>Open terminal/config"]
        SHOW_CONTEXT["show_context()<br/>Right-click menu"]
        MOTION["motion()<br/>Handle dragging"]
        SETUP_BINDINGS["setup_bindings()<br/>Event handlers"]
    end
    
    CANVAS_NODE --> CORE_NODE
    CANVAS_NODE --> IMAGE
    CANVAS_NODE --> CANVAS_REF
    CANVAS_NODE --> NODE_ID
    
    CANVAS_NODE --> TEXT_ID
    CANVAS_NODE --> ANTENNAS
    CANVAS_NODE --> TOOLTIP
    CANVAS_NODE --> HIDDEN
    
    CANVAS_NODE --> EDGES
    CANVAS_NODE --> WIRELESS_EDGES
    CANVAS_NODE --> IFACES
    
    CANVAS_NODE --> DOUBLE_CLICK
    CANVAS_NODE --> SHOW_CONTEXT
    CANVAS_NODE --> MOTION
    CANVAS_NODE --> SETUP_BINDINGS
```

**Sources:** [daemon/core/gui/graph/node.py:35-73](), [daemon/core/gui/graph/node.py:83-89](), [daemon/core/gui/graph/node.py:153-191]()

## Dialog Framework

### Configuration Dialog System

The GUI uses a comprehensive dialog system for configuring nodes, services, links, and sessions. All dialogs inherit from a base `Dialog` class.

```mermaid
graph TB
    subgraph "Dialog Base Class"
        DIALOG["Dialog<br/>Base dialog class"]
        APP_REF["app: Application"]
        TOP["top: tk.Toplevel"]
        MODAL["Modal behavior"]
    end
    
    subgraph "Node Configuration"
        NODE_CONFIG["NodeConfigDialog"]
        CANVAS_NODE_REF["canvas_node: CanvasNode"]
        IFACE_DATA["ifaces: dict[int, InterfaceData]"]
        IMAGE_BUTTON["image_button: ttk.Button"]
    end
    
    subgraph "Service Configuration"
        SERVICE_CONFIG["ServiceConfigDialog"]
        SERVICE_NAME["service_name: str"]
        CONFIG_FRAME["config_frame: ConfigFrame"]
        TEMPLATE_TEXT["template_text: CodeText"]
    end
    
    subgraph "Link Configuration"
        LINK_CONFIG["LinkConfigurationDialog"]
        EDGE_REF["edge: CanvasEdge"]
        LINK_OPTIONS["Link options widgets"]
        COLOR_PICKER["Color selection"]
    end
    
    subgraph "Session Management"
        SESSIONS_DIALOG["SessionsDialog"]
        TREE["tree: ttk.Treeview"]
        SESSION_LIST["Session listing"]
    end
    
    DIALOG --> APP_REF
    DIALOG --> TOP
    DIALOG --> MODAL
    
    NODE_CONFIG --> DIALOG
    NODE_CONFIG --> CANVAS_NODE_REF
    NODE_CONFIG --> IFACE_DATA
    NODE_CONFIG --> IMAGE_BUTTON
    
    SERVICE_CONFIG --> DIALOG
    SERVICE_CONFIG --> SERVICE_NAME
    SERVICE_CONFIG --> CONFIG_FRAME
    SERVICE_CONFIG --> TEMPLATE_TEXT
    
    LINK_CONFIG --> DIALOG
    LINK_CONFIG --> EDGE_REF
    LINK_CONFIG --> LINK_OPTIONS
    LINK_CONFIG --> COLOR_PICKER
    
    SESSIONS_DIALOG --> DIALOG
    SESSIONS_DIALOG --> TREE
    SESSIONS_DIALOG --> SESSION_LIST
```

**Sources:** [daemon/core/gui/dialogs/nodeconfig.py:177-202](), [daemon/core/gui/dialogs/serviceconfig.py:28-75](), [daemon/core/gui/dialogs/linkconfig.py:35-50](), [daemon/core/gui/dialogs/sessions.py:21-32]()

## Widget System and Validation

### ConfigFrame Widget

The `ConfigFrame` provides a reusable component for displaying and editing configuration options with validation.

```mermaid
graph TB
    subgraph "ConfigFrame Structure"
        CONFIG_FRAME["ConfigFrame<br/>(FrameScroll)"]
        CONFIG["config: dict[str, ConfigOption]"]
        ENABLED["enabled: bool"]
        FRAME["frame: ttk.Frame"]
    end
    
    subgraph "Widget Types"
        STRING_WIDGET["String entry widgets"]
        INT_WIDGET["Integer entry widgets"]
        FLOAT_WIDGET["Float entry widgets"]
        BOOL_WIDGET["Boolean checkboxes"]
        FILE_WIDGET["File selection widgets"]
    end
    
    subgraph "Validation System"
        VALIDATION_ENTRY["ValidationEntry"]
        POSITIVE_INT["PositiveIntEntry"]
        POSITIVE_FLOAT["PositiveFloatEntry"]
        HEX_ENTRY["HexEntry"]
    end
    
    subgraph "Methods"
        DRAW_CONFIG["draw_config()<br/>Create widgets"]
        PARSE_CONFIG["parse_config()<br/>Extract values"]
        RESET["reset()<br/>Restore defaults"]
    end
    
    CONFIG_FRAME --> CONFIG
    CONFIG_FRAME --> ENABLED
    CONFIG_FRAME --> FRAME
    
    CONFIG_FRAME --> STRING_WIDGET
    CONFIG_FRAME --> INT_WIDGET
    CONFIG_FRAME --> FLOAT_WIDGET
    CONFIG_FRAME --> BOOL_WIDGET
    CONFIG_FRAME --> FILE_WIDGET
    
    STRING_WIDGET --> VALIDATION_ENTRY
    INT_WIDGET --> POSITIVE_INT
    FLOAT_WIDGET --> POSITIVE_FLOAT
    STRING_WIDGET --> HEX_ENTRY
    
    CONFIG_FRAME --> DRAW_CONFIG
    CONFIG_FRAME --> PARSE_CONFIG
    CONFIG_FRAME --> RESET
```

**Sources:** [daemon/core/gui/widgets.py:300-350](), [daemon/core/gui/widgets.py:380-420](), [daemon/core/gui/validation.py:15-80]()

## Event Handling and Mode Management

### Toolbar Mode Control

The `Toolbar` manages different interaction modes (design/runtime) and tool selection.

```mermaid
graph TB
    subgraph "Toolbar Modes"
        DESIGN_FRAME["design_frame: ButtonBar"]
        RUNTIME_FRAME["runtime_frame: ButtonBar"]
        CURRENT_MODE["Current active mode"]
    end
    
    subgraph "Design Tools"
        SELECT_BUTTON["select_button<br/>Selection tool"]
        LINK_BUTTON["link_button<br/>Link creation"]
        NODE_BUTTON["node_button<br/>Node placement"]
        ANNOTATION_BUTTON["annotation_button<br/>Shapes/markers"]
    end
    
    subgraph "Runtime Tools"
        STOP_BUTTON["stop_button<br/>Stop session"]
        RUNTIME_SELECT["runtime_select_button"]
        OBSERVE_BUTTON["Observer tools"]
        RUN_COMMAND["run_command_button"]
    end
    
    subgraph "Mode Switching"
        SET_DESIGN["set_design()<br/>Switch to design"]
        SET_RUNTIME["set_runtime()<br/>Switch to runtime"]
        START_CALLBACK["start_callback()<br/>Session started"]
        STOP_CALLBACK["stop_callback()<br/>Session stopped"]
    end
    
    DESIGN_FRAME --> SELECT_BUTTON
    DESIGN_FRAME --> LINK_BUTTON
    DESIGN_FRAME --> NODE_BUTTON
    DESIGN_FRAME --> ANNOTATION_BUTTON
    
    RUNTIME_FRAME --> STOP_BUTTON
    RUNTIME_FRAME --> RUNTIME_SELECT
    RUNTIME_FRAME --> OBSERVE_BUTTON
    RUNTIME_FRAME --> RUN_COMMAND
    
    CURRENT_MODE --> SET_DESIGN
    CURRENT_MODE --> SET_RUNTIME
    START_CALLBACK --> SET_RUNTIME
    STOP_CALLBACK --> SET_DESIGN
```

**Sources:** [daemon/core/gui/toolbar.py:159-203](), [daemon/core/gui/toolbar.py:212-242](), [daemon/core/gui/toolbar.py:315-326]()

## Extending the GUI

### Adding Custom Dialogs

To create new configuration dialogs, extend the base `Dialog` class and implement the required methods:

1. **Inherit from Dialog**: Create a class that inherits from `Dialog`
2. **Initialize components**: Set up the dialog's widgets and data structures
3. **Implement draw()**: Create the user interface layout
4. **Add validation**: Implement input validation and error handling
5. **Handle apply/cancel**: Process user input and update the model

### Custom Widget Development

Custom widgets should follow the established patterns:

1. **Validation**: Use or extend `ValidationEntry` classes for input validation
2. **Configuration**: Use `ConfigFrame` for configuration option displays
3. **Theming**: Apply appropriate theme styles using the `themes` module
4. **Scaling**: Support GUI scaling through the app's `app_scale` property

### Event Handler Integration

When adding new interactive elements:

1. **Bind events**: Use appropriate Tkinter event bindings
2. **Update model**: Ensure changes are reflected in the core data model
3. **Handle modes**: Respect design vs runtime mode restrictions
4. **Provide feedback**: Update status bar and visual indicators appropriately

**Sources:** [daemon/core/gui/dialogs/dialog.py:15-45](), [daemon/core/gui/widgets.py:1-50](), [daemon/core/gui/themes.py:1-30]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [daemon/setup.cfg](daemon/setup.cfg)
- [docs/tutorials/common/grpc.md](docs/tutorials/common/grpc.md)
- [docs/tutorials/setup.md](docs/tutorials/setup.md)
- [docs/tutorials/tutorial1.md](docs/tutorials/tutorial1.md)
- [docs/tutorials/tutorial2.md](docs/tutorials/tutorial2.md)
- [docs/tutorials/tutorial3.md](docs/tutorials/tutorial3.md)
- [docs/tutorials/tutorial5.md](docs/tutorials/tutorial5.md)
- [docs/tutorials/tutorial6.md](docs/tutorials/tutorial6.md)
- [docs/tutorials/tutorial7.md](docs/tutorials/tutorial7.md)
- [mkdocs.yml](mkdocs.yml)
- [netns/setup.py.in](netns/setup.py.in)

</details>



This document provides guidelines for contributing to the CORE (Common Open Research Emulator) project, including development environment setup, code style requirements, testing procedures, and contribution workflow. This covers the technical aspects of making code and documentation contributions to the project.

For information about using CORE's APIs programmatically, see [Core APIs](#4.1). For details about the testing framework from a user perspective, see [Testing Framework](#4.2).

## Development Environment Requirements

Contributing to CORE requires setting up a development environment that supports multiple components including the Python daemon, C extensions for network namespaces, the Tkinter GUI, and comprehensive documentation.

### Core Components for Development

```mermaid
graph TB
    subgraph "Development Environment"
        PYTHON["Python 3.8+<br/>Virtual Environment"]
        AUTOTOOLS["Autotools<br/>configure.ac / Makefile.am"]
        CCOMPILER["C Compiler<br/>GCC/Clang"]
        POETRY["Poetry<br/>Dependency Management"]
    end
    
    subgraph "Core Components"
        DAEMON["core-daemon<br/>Python Package"]
        NETNS["netns Extensions<br/>C Modules"]
        GUI["core-gui<br/>Tkinter Application"]
        DOCS["Documentation<br/>MkDocs"]
    end
    
    subgraph "Build Outputs"
        WHEELFILE["core.whl<br/>Python Wheel"]
        SOFILES["netns.so / vcmd.so<br/>Compiled Extensions"]
        SCRIPTS["vnoded / vcmd<br/>Executable Scripts"]
        HTMLDOCS["Static HTML<br/>Documentation Site"]
    end
    
    PYTHON --> DAEMON
    POETRY --> DAEMON
    CCOMPILER --> NETNS
    AUTOTOOLS --> NETNS
    PYTHON --> GUI
    PYTHON --> DOCS
    
    DAEMON --> WHEELFILE
    NETNS --> SOFILES
    NETNS --> SCRIPTS
    DOCS --> HTMLDOCS
    
    style PYTHON fill:#e1f5fe
    style DAEMON fill:#f3e5f5
    style NETNS fill:#e8f5e8
```

**Development Environment Components**

The CORE development environment consists of multiple build systems and runtime requirements that contributors must understand to make effective contributions.

Sources: [netns/setup.py.in:1-44](), [mkdocs.yml:1-87]()

## Code Style and Quality Standards

CORE enforces specific code style standards using automated tools to maintain consistency across the codebase. All contributions must adhere to these standards before being accepted.

### Python Code Standards

CORE uses `flake8` for Python code linting with specific configuration settings that define the project's coding standards:

| Setting | Value | Purpose |
|---------|-------|---------|
| `max-line-length` | 88 | Line length limit matching Black formatter |
| `max-complexity` | 26 | Cyclomatic complexity threshold |
| `ignore` | E501,W503,E203 | Specific error codes to ignore |
| `select` | B,C,E,F,W,T4 | Error categories to check |
| `exclude` | *_pb2*.py,doc,build | Files to skip during linting |

The configuration excludes generated protobuf files (`*_pb2*.py`) and build artifacts from style checking, focusing enforcement on manually written code.

Sources: [daemon/setup.cfg:1-6]()

### Testing Configuration

CORE uses `pytest` as its testing framework with specific directory exclusions for distributed and EMANE testing components:

```mermaid
graph LR
    subgraph "Testing Infrastructure"
        PYTEST["pytest<br/>Test Runner"]
        TESTCONFIG["setup.cfg<br/>Test Configuration"]
        EXCLUDED["distributed / emane<br/>Excluded Directories"]
    end
    
    subgraph "Test Categories"
        UNIT["Unit Tests<br/>Core Functionality"]
        INTEGRATION["Integration Tests<br/>System Components"]
        TUTORIAL["Tutorial Tests<br/>Example Scenarios"]
    end
    
    subgraph "Test Execution"
        DAEMON_TESTS["daemon Tests<br/>Python Components"]
        NETNS_TESTS["netns Tests<br/>C Extension Tests"]
        GUI_TESTS["GUI Tests<br/>Tkinter Interface"]
    end
    
    PYTEST --> TESTCONFIG
    TESTCONFIG --> EXCLUDED
    
    PYTEST --> UNIT
    PYTEST --> INTEGRATION
    PYTEST --> TUTORIAL
    
    UNIT --> DAEMON_TESTS
    INTEGRATION --> NETNS_TESTS
    TUTORIAL --> GUI_TESTS
    
    style PYTEST fill:#e1f5fe
    style TESTCONFIG fill:#f3e5f5
```

**Testing Standards and Exclusions**

The testing configuration specifically excludes `distributed` and `emane` directories from recursive test discovery, indicating these components require special test handling or have separate testing procedures.

Sources: [daemon/setup.cfg:8-9]()

## Documentation Contribution Guidelines

CORE uses MkDocs with the Material theme to generate comprehensive documentation. Contributors must follow specific documentation standards and organization patterns.

### Documentation Structure

The documentation follows a hierarchical structure defined in the MkDocs navigation configuration:

| Section | Purpose | Key Files |
|---------|---------|-----------|
| Overview | Architecture and performance | `architecture.md`, `performance.md` |
| Installation | Setup procedures | `install_ubuntu.md`, `install_rocky.md`, `install_docker.md` |
| Tutorials | Step-by-step guides | `tutorials/tutorial1.md` through `tutorials/tutorial7.md` |
| Detailed Topics | Advanced features | `gui.md`, `services.md`, `python.md`, `grpc.md` |
| Developer Guide | Contribution guidelines | `devguide.md` |

### Documentation Standards

Contributors must follow these documentation requirements:

- **Tutorial Consistency**: All tutorials must include both XML scenario files and gRPC Python scripts as alternatives
- **Code Examples**: Include working code snippets with proper syntax highlighting
- **Image Assets**: Store images in `/core/static/` directory with descriptive paths
- **Cross-References**: Use consistent linking between related documentation sections
- **Common Sections**: Reuse common content using MkDocs snippets (e.g., `--8<-- "tutorials/common/grpc.md"`)

Sources: [mkdocs.yml:35-86](), [docs/tutorials/tutorial1.md:252](), [docs/tutorials/tutorial7.md:236]()

## Testing and Validation Requirements

Contributors must ensure their changes pass all existing tests and include appropriate test coverage for new functionality.

### Tutorial Testing Standards

CORE maintains comprehensive tutorial examples that serve as both documentation and integration tests. Each tutorial must demonstrate:

- **Scenario Creation**: Both XML-based and gRPC script-based approaches
- **Network Functionality**: Connectivity testing using ping and tcpdump
- **Software Integration**: Running applications within emulated nodes
- **Advanced Features**: Link modification, mobility, and service configuration

Example tutorial components that must be maintained:

```mermaid
graph TB
    subgraph "Tutorial Components"
        XML["scenario.xml<br/>GUI-based Configuration"]
        GRPC["scenario.py<br/>Programmatic Creation"]
        CHATAPP["Chat Application<br/>Example Software"]
        MOBILITY["Mobility Scripts<br/>Movement Examples"]
    end
    
    subgraph "Test Scenarios"
        WIRED["Tutorial 1<br/>Wired Networks"]
        WIRELESS["Tutorial 2<br/>Wireless Networks"] 
        BASIC_MOB["Tutorial 3<br/>Basic Mobility"]
        RJ45["Tutorial 5<br/>RJ45 Integration"]
        VISUALS["Tutorial 6<br/>Visual Enhancements"]
        EMANE["Tutorial 7<br/>EMANE Integration"]
    end
    
    subgraph "Validation Requirements"
        PING["Connectivity Testing<br/>ping / tcpdump"]
        SOFTWARE["Application Testing<br/>chatapp-server/client"]
        MOBILITY_TEST["Movement Testing<br/>NS2 / gRPC mobility"]
        INTEGRATION["System Integration<br/>Multi-component Tests"]
    end
    
    XML --> WIRED
    XML --> WIRELESS
    XML --> EMANE
    GRPC --> WIRED
    GRPC --> WIRELESS
    GRPC --> EMANE
    
    CHATAPP --> SOFTWARE
    MOBILITY --> MOBILITY_TEST
    
    WIRED --> PING
    WIRELESS --> PING
    BASIC_MOB --> MOBILITY_TEST
    RJ45 --> INTEGRATION
    
    style XML fill:#e1f5fe
    style GRPC fill:#f3e5f5
    style PING fill:#e8f5e8
```

**Tutorial Testing Requirements**

All tutorial modifications must maintain compatibility with existing test scenarios and demonstrate proper functionality across different usage patterns.

Sources: [docs/tutorials/tutorial1.md:1-252](), [docs/tutorials/tutorial2.md:1-148](), [docs/tutorials/tutorial3.md:1-160](), [docs/tutorials/tutorial7.md:1-237]()

## Build System Integration

Contributors working on core components must understand the multi-language build system that combines Python packaging with C extension compilation.

### NetNS C Extension Build

The network namespace extensions require specific build configuration for proper integration:

The `netns` setup defines two critical C extensions:
- **netns module**: Core namespace manipulation (`netnsmodule.c`, `netns.c`)
- **vcmd module**: Virtual command execution with multiple source files and libev dependency

### Extension Configuration

```python
# netns Extension
netns = Extension(
    "netns",
    sources=["netnsmodule.c", "netns.c"]
)

# vcmd Extension  
vcmd = Extension(
    "vcmd",
    sources=[
        "vcmdmodule.c", "vnode_client.c", "vnode_chnl.c",
        "vnode_io.c", "vnode_msg.c", "vnode_cmd.c"
    ],
    library_dirs=["build/lib"],
    libraries=["ev"]
)
```

The build produces executable scripts (`vcmd`, `vnoded`, `netns`) that must be properly installed and accessible for CORE's network namespace operations.

Sources: [netns/setup.py.in:8-43]()

## Contribution Workflow

Contributors must follow a structured workflow that ensures code quality, documentation consistency, and proper testing coverage.

### Pre-Contribution Checklist

Before submitting contributions, ensure:

1. **Code Style Compliance**: Run `flake8` with project configuration
2. **Test Coverage**: Execute `pytest` excluding distributed/emane directories if not applicable
3. **Documentation Updates**: Update relevant tutorial files and API documentation
4. **Build Verification**: Verify both Python and C extension builds complete successfully
5. **Tutorial Validation**: Test any modified tutorials for correct functionality

### Integration Testing

For contributions affecting core functionality, validate against multiple tutorial scenarios:

- **Basic Connectivity**: Tutorial 1 wired scenarios
- **Wireless Functionality**: Tutorial 2 WLAN configurations  
- **Mobility Features**: Tutorial 3 movement capabilities
- **External Integration**: Tutorial 5 RJ45 connectivity
- **EMANE Integration**: Tutorial 7 wireless emulation

Sources: [docs/tutorials/tutorial1.md:23-252](), [docs/tutorials/tutorial2.md:18-148](), [docs/tutorials/tutorial3.md:21-160](), [docs/tutorials/tutorial5.md:18-172](), [docs/tutorials/tutorial7.md:28-237]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [daemon/core/emane/__init__.py](daemon/core/emane/__init__.py)
- [daemon/core/emane/eventmanager.py](daemon/core/emane/eventmanager.py)
- [daemon/core/emulator/distributed.py](daemon/core/emulator/distributed.py)
- [daemon/core/emulator/sessionconfig.py](daemon/core/emulator/sessionconfig.py)
- [daemon/core/gui/appconfig.py](daemon/core/gui/appconfig.py)
- [daemon/core/gui/dialogs/find.py](daemon/core/gui/dialogs/find.py)
- [daemon/core/gui/dialogs/ipdialog.py](daemon/core/gui/dialogs/ipdialog.py)
- [daemon/core/gui/dialogs/nodecommands.py](daemon/core/gui/dialogs/nodecommands.py)
- [daemon/core/gui/dialogs/observers.py](daemon/core/gui/dialogs/observers.py)
- [daemon/core/gui/dialogs/preferences.py](daemon/core/gui/dialogs/preferences.py)
- [daemon/core/gui/dialogs/servers.py](daemon/core/gui/dialogs/servers.py)
- [daemon/core/gui/frames/link.py](daemon/core/gui/frames/link.py)
- [daemon/core/gui/themes.py](daemon/core/gui/themes.py)
- [daemon/core/nodes/wireless.py](daemon/core/nodes/wireless.py)

</details>



This document covers specialized features and advanced use cases of CORE's emulation capabilities. The topics include distributed emulation across multiple hosts, wireless network simulation, configuration management systems, and low-level network namespace operations. For information about basic CORE architecture and core emulation concepts, see [Architecture](#2). For API usage and development, see [Developer Guide](#4).

## Distributed Emulation

CORE supports distributed emulation where network topologies span multiple physical machines connected via GRE tunnels. This capability is managed through the `DistributedController` class which coordinates remote servers and tunnel management.

### Distributed Architecture

```mermaid
graph TB
    subgraph "Local Host"
        DC["DistributedController"]
        SESSION["Session"]
        LT["Local GreTap"]
    end
    
    subgraph "Remote Host 1"
        DS1["DistributedServer"]
        RT1["Remote GreTap"] 
        RN1["Remote Nodes"]
    end
    
    subgraph "Remote Host 2"  
        DS2["DistributedServer"]
        RT2["Remote GreTap"]
        RN2["Remote Nodes"]
    end
    
    DC --> SESSION
    DC --> DS1
    DC --> DS2
    DS1 --> RT1
    DS2 --> RT2
    LT <--> RT1
    LT <--> RT2
    RT1 --> RN1
    RT2 --> RN2
    
    DC --> LT
```

**Distributed Emulation Control Flow**

The `DistributedController` maintains connections to multiple `DistributedServer` instances, each representing a remote CORE daemon. GRE tunnels provide layer-2 connectivity between distributed network segments.

Sources: [daemon/core/emulator/distributed.py:114-267]()

### Server Management

The distributed system validates remote servers during registration by checking for required executables and creating session directories:

```mermaid
graph LR
    subgraph "Server Validation"
        ADS["add_server()"]
        VAL["validate_requirements()"]
        CMD["remote_cmd()"]
        DIR["create_session_dir()"]
    end
    
    subgraph "Tunnel Management" 
        CGT["create_gre_tunnel()"]
        TK["tunnel_key()"]
        GT["GreTap"]
        BM["bridge_management()"]
    end
    
    ADS --> VAL
    VAL --> CMD  
    CMD --> DIR
    CGT --> TK
    TK --> GT
    GT --> BM
```

**Distributed Server Operations**

Each `DistributedServer` instance provides remote command execution via Fabric SSH connections and file transfer capabilities for configuration synchronization.

Sources: [daemon/core/emulator/distributed.py:33-112](), [daemon/core/emulator/distributed.py:130-151]()

### GRE Tunnel Implementation

The system creates bidirectional GRE tunnels using `GreTap` interfaces with computed tunnel keys based on node IDs and session information:

| Component | Purpose | Key Method |
|-----------|---------|------------|
| `DistributedController.create_gre_tunnel()` | Creates tunnel pairs | [daemon/core/emulator/distributed.py:214-248]() |
| `DistributedController.tunnel_key()` | Generates unique keys | [daemon/core/emulator/distributed.py:250-266]() |
| `DistributedController.create_gre_tunnels()` | Handles CoreLink tunnels | [daemon/core/emulator/distributed.py:197-212]() |

Sources: [daemon/core/emulator/distributed.py:183-248]()

## Wireless and Mobility

CORE provides programmable wireless networking through the `WirelessNode` class, which implements dynamic link connectivity, mobility simulation, and range-based networking effects.

### Wireless Node Architecture  

```mermaid
graph TB
    subgraph "WirelessNode System"
        WN["WirelessNode"]
        WL["WirelessLink"]
        CFG["wireless_config"]
        POS["position_callback()"]
    end
    
    subgraph "Bridge Infrastructure"
        NB["node_bridges"]
        BR["bridge_rules"]
        NFT["nftables_config"]
    end
    
    subgraph "Link Management"
        LC["link_control()"]
        CALC["calc_link()"]
        CD["calc_distance()"]
        LO["LinkOptions"]
    end
    
    WN --> WL
    WN --> CFG
    WN --> POS
    WN --> NB
    NB --> BR
    BR --> NFT
    WL --> LC
    LC --> CALC
    CALC --> CD
    CALC --> LO
    POS --> CALC
```

**Wireless Node Component Structure**

The `WirelessNode` creates individual bridges for each connected node and manages dynamic link states based on position and range calculations.

Sources: [daemon/core/nodes/wireless.py:67-124](), [daemon/core/nodes/wireless.py:140-218]()

### Position-Based Link Control

The wireless system implements automatic link management based on node positions and configurable parameters:

```mermaid
graph LR
    subgraph "Position Updates"
        PC["position_callback()"]
        CD["calc_distance()"]
        CHK["range_check"]
    end
    
    subgraph "Link Control"
        CTRL["link_control()"]
        CONN["connect_bridges()"]
        DISC["disconnect_bridges()"]
    end
    
    subgraph "Link Configuration"
        LC["link_config()"]  
        LOSS["loss_calculation()"]
        LO["LinkOptions"]
        BC["broadcast_link()"]
    end
    
    PC --> CD
    CD --> CHK
    CHK --> CTRL
    CTRL --> CONN
    CTRL --> DISC
    CTRL --> LC
    LC --> LOSS
    LOSS --> LO
    LC --> BC
```

**Position-Based Wireless Link Management**

The system calculates distances between nodes and dynamically creates or destroys links based on configurable range parameters, with automatic loss calculation for active links.

Sources: [daemon/core/nodes/wireless.py:289-317](), [daemon/core/nodes/wireless.py:219-259]()

### Wireless Configuration Options

The `WirelessNode` supports extensive configuration for realistic wireless simulation:

| Configuration | Purpose | Default Value |
|---------------|---------|---------------|
| `max_range` | Maximum communication range | 400.0 pixels |
| `bandwidth` | Link bandwidth capacity | 54,000,000 bps |
| `delay` | Propagation delay | 5000 μs |
| `loss_range` | Range where loss begins | 300.0 pixels |
| `loss_factor` | Loss calculation multiplier | 1.0 |

Sources: [daemon/core/nodes/wireless.py:68-89](), [daemon/core/nodes/wireless.py:322-343]()

## Configuration Management

CORE implements a hierarchical configuration system spanning session-level parameters, GUI preferences, and runtime options through multiple configuration classes.

### Session Configuration System

```mermaid
graph TB
    subgraph "SessionConfig"
        SC["SessionConfig"]
        OPTS["options[]"]
        CFG["_config{}"]
    end
    
    subgraph "Configuration Types"
        CB["ConfigBool"]
        CI["ConfigInt"] 
        CS["ConfigString"]
    end
    
    subgraph "Access Methods"
        GET["get()"]
        GETB["get_bool()"]
        GETI["get_int()"]
        SET["set()"]
        UPD["update()"]
    end
    
    SC --> OPTS
    SC --> CFG
    OPTS --> CB
    OPTS --> CI
    OPTS --> CS
    SC --> GET
    SC --> GETB
    SC --> GETI
    SC --> SET
    SC --> UPD
```

**Session Configuration Architecture**

The `SessionConfig` class manages emulation-wide parameters including control networks, EMANE settings, and system options with type-safe access methods.

Sources: [daemon/core/emulator/sessionconfig.py:6-114]()

### GUI Configuration Hierarchy

```mermaid
graph TB
    subgraph "GuiConfig Structure"
        GC["GuiConfig"]
        PREF["PreferencesConfig"]
        LOC["LocationConfig"]
        IPS["IpConfigs"]
    end
    
    subgraph "Preferences Management"
        THEME["theme"]
        EDITOR["editor"]
        TERM["terminal"]
        SCALE["scaling"]
    end
    
    subgraph "Custom Objects"
        SERVERS["CoreServer[]"]
        NODES["CustomNode[]"]
        OBS["Observer[]"]
        CMDS["NodeCommand[]"]
    end
    
    GC --> PREF
    GC --> LOC
    GC --> IPS
    GC --> SERVERS
    GC --> NODES
    GC --> OBS
    GC --> CMDS
    
    PREF --> THEME
    PREF --> EDITOR
    PREF --> TERM
    PREF --> SCALE
```

**GUI Configuration Object Model**

The GUI configuration system uses YAML-serializable objects to persist user preferences, server definitions, and custom configuration elements.

Sources: [daemon/core/gui/appconfig.py:145-191](), [daemon/core/gui/appconfig.py:83-143]()

### Configuration Dialog System

The GUI provides specialized dialogs for managing different configuration aspects:

| Dialog Class | Purpose | Configuration Target |
|-------------|---------|---------------------|
| `PreferencesDialog` | GUI preferences and scaling | `PreferencesConfig` |
| `ServersDialog` | Distributed server management | `CoreServer` objects |
| `IpConfigDialog` | IP address pool configuration | `IpConfigs` |
| `ObserverDialog` | Custom observer definitions | `Observer` objects |
| `NodeCommandsDialog` | Custom node commands | `NodeCommand` objects |

Sources: [daemon/core/gui/dialogs/preferences.py:20-154](), [daemon/core/gui/dialogs/servers.py:18-155](), [daemon/core/gui/dialogs/ipdialog.py:15-171]()

## EMANE Integration

CORE integrates with EMANE (Extendable Mobile Ad-hoc Network Emulator) through event services that handle location updates, link effects, and wireless model parameters.

### EMANE Event Management

```mermaid
graph TB
    subgraph "EmaneEventManager"
        EEM["EmaneEventManager"]
        SERVICES["services{}"]
        NEMSERV["nem_service{}"]
        LOCH["location_handler"]
    end
    
    subgraph "EmaneEventService"
        EES["EmaneEventService"]
        EVENTS["EventService"] 
        THREAD["event_thread"]
        DEV["device"]
    end
    
    subgraph "Event Types"
        LOC["LocationEvent"]
        COMM["CommEffectEvent"]
        PATH["PathlossEvent"]
        ANT["AntennaProfileEvent"]
        FADE["FadingSelectionEvent"]
    end
    
    EEM --> SERVICES
    EEM --> NEMSERV
    EEM --> LOCH
    SERVICES --> EES
    EES --> EVENTS
    EES --> THREAD
    EES --> DEV
    
    EEM --> LOC
    EEM --> COMM
    EEM --> PATH
    EEM --> ANT
    EEM --> FADE
```

**EMANE Event Service Architecture**

The `EmaneEventManager` coordinates multiple `EmaneEventService` instances, each managing event publication for specific network devices and NEM (Network Emulation Module) associations.

Sources: [daemon/core/emane/eventmanager.py:93-246](), [daemon/core/emane/eventmanager.py:41-91]()

### Event Publishing Workflow

```mermaid
graph LR
    subgraph "Location Publishing"
        PL["publish_location()"]
        PLS["publish_locations()"] 
        LE["LocationEvent"]
        APPEND["event.append()"]
    end
    
    subgraph "Link Effect Publishing"
        PCE["publish_comm_effect()"]
        CE["CommEffectEvent"]
        PP["publish_pathloss()"]
        PE["PathlossEvent"]
    end
    
    subgraph "Event Delivery"
        PE_PUB["_publish_event()"]
        GS["get_service()"]
        SERV["service.events.publish()"]
    end
    
    PL --> LE
    PLS --> LE
    LE --> APPEND
    PCE --> CE
    PP --> PE
    APPEND --> PE_PUB
    CE --> PE_PUB
    PE --> PE_PUB
    PE_PUB --> GS
    GS --> SERV
```

**EMANE Event Publishing Flow**

Event publication involves creating EMANE event objects, populating them with relevant data, and routing them through the appropriate `EmaneEventService` based on NEM ID associations.

Sources: [daemon/core/emane/eventmanager.py:134-246](), [daemon/core/emane/eventmanager.py:160-172]()

## Network Namespace Management

CORE's low-level networking relies on Linux network namespaces managed through the `vnoded` and `vcmd` utilities, providing isolated network stacks for emulated nodes. While specific implementation details are not extensively covered in the provided files, the namespace system integrates with the broader node and interface management framework.

The namespace management enables:
- Isolated network stacks per emulated node
- Virtual interface creation and management  
- Process execution within specific network contexts
- Bridge and routing table isolation

Sources: [daemon/core/emulator/distributed.py:21](), [daemon/core/nodes/wireless.py:18]()

---

# Page: Distributed Emulation

# Distributed Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [daemon/core/emulator/distributed.py](daemon/core/emulator/distributed.py)
- [daemon/core/emulator/sessionconfig.py](daemon/core/emulator/sessionconfig.py)
- [docs/architecture.md](docs/architecture.md)
- [docs/ctrlnet.md](docs/ctrlnet.md)
- [docs/distributed.md](docs/distributed.md)
- [docs/emane.md](docs/emane.md)
- [docs/emane/antenna.md](docs/emane/antenna.md)
- [docs/emane/eel.md](docs/emane/eel.md)
- [docs/emane/files.md](docs/emane/files.md)
- [docs/emane/gpsd.md](docs/emane/gpsd.md)
- [docs/emane/precomputed.md](docs/emane/precomputed.md)
- [docs/performance.md](docs/performance.md)
- [docs/services.md](docs/services.md)

</details>



## Purpose and Scope

Distributed emulation in CORE enables running large-scale network emulations across multiple physical machines while being controlled from a single interface. This capability allows scenarios to scale beyond the limitations of a single server by distributing nodes across multiple emulation servers connected via network tunnels.

This document covers the architecture, configuration, and management of distributed CORE emulations. For basic CORE architecture concepts, see [Architecture](#2). For EMANE-specific distributed functionality, see [EMANE Integration](#2.4). For control network configuration details, see [Advanced Topics](#5).

## Architecture Overview

Distributed CORE uses a master-slave architecture where one machine acts as the master controller and additional machines serve as distributed emulation servers. The master coordinates the entire emulation while slaves execute assigned nodes and maintain network connectivity through automated tunneling.

### Distributed System Architecture

```mermaid
graph TB
    subgraph "Master Server"
        MASTER["CoreEmu Master"]
        GUI["core-gui"]
        MASTER_DAEMON["core-daemon"]
        DIST_CTRL["DistributedController"]
    end
    
    subgraph "Slave Server 1"
        SLAVE1_DAEMON["core-daemon"]
        SLAVE1_NODES["Assigned Nodes"]
        SLAVE1_BRIDGES["Network Bridges"]
    end
    
    subgraph "Slave Server 2"
        SLAVE2_DAEMON["core-daemon"]
        SLAVE2_NODES["Assigned Nodes"]
        SLAVE2_BRIDGES["Network Bridges"]
    end
    
    subgraph "Network Infrastructure"
        CTRL_NET["Control Network"]
        GRE_TUNNELS["GRE Tunnels"]
        SSH_FABRIC["SSH/Fabric Connections"]
    end
    
    GUI --> MASTER_DAEMON
    MASTER_DAEMON --> DIST_CTRL
    DIST_CTRL --> SSH_FABRIC
    SSH_FABRIC --> SLAVE1_DAEMON
    SSH_FABRIC --> SLAVE2_DAEMON
    
    SLAVE1_BRIDGES -.-> GRE_TUNNELS
    SLAVE2_BRIDGES -.-> GRE_TUNNELS
    GRE_TUNNELS -.-> MASTER
    
    CTRL_NET --> SLAVE1_DAEMON
    CTRL_NET --> SLAVE2_DAEMON
    CTRL_NET --> MASTER_DAEMON
```

**Sources:** [daemon/core/emulator/distributed.py:114-267](), [docs/distributed.md:1-202]()

## Core Components

### DistributedServer Class

The `DistributedServer` class manages communication with individual remote servers through SSH connections using the Python Fabric library.

```mermaid
graph LR
    subgraph "DistributedServer"
        SERVER["DistributedServer"]
        CONN["fabric.Connection"]
        REMOTE_CMD["remote_cmd()"]
        REMOTE_PUT["remote_put()"]
        REMOTE_PUT_TEMP["remote_put_temp()"]
    end
    
    subgraph "Remote Operations"
        SSH_EXEC["SSH Command Execution"]
        FILE_TRANSFER["File Transfer"]
        VALIDATION["Server Validation"]
    end
    
    SERVER --> CONN
    REMOTE_CMD --> SSH_EXEC
    REMOTE_PUT --> FILE_TRANSFER
    REMOTE_PUT_TEMP --> FILE_TRANSFER
    CONN --> VALIDATION
```

Key responsibilities of `DistributedServer`:
- Establishing SSH connections to remote hosts
- Executing commands remotely with proper error handling
- Transferring files to remote servers
- Managing connection lifecycle and threading locks

**Sources:** [daemon/core/emulator/distributed.py:33-112]()

### DistributedController Class

The `DistributedController` orchestrates the entire distributed emulation by managing multiple `DistributedServer` instances and creating network tunnels between them.

```mermaid
graph TB
    subgraph "DistributedController"
        CONTROLLER["DistributedController"]
        SERVERS["servers: dict[str, DistributedServer]"]
        TUNNELS["tunnels: dict[int, tuple[GreTap, GreTap]]"]
        ADDRESS["address: str"]
    end
    
    subgraph "Core Operations"
        ADD_SERVER["add_server()"]
        CREATE_TUNNELS["create_gre_tunnels()"]
        TUNNEL_KEY["tunnel_key()"]
        SHUTDOWN["shutdown()"]
    end
    
    subgraph "Network Components"
        GRE_LOCAL["GreTap (Local)"]
        GRE_REMOTE["GreTap (Remote)"]
        CORE_LINK["CoreLink"]
    end
    
    CONTROLLER --> SERVERS
    CONTROLLER --> TUNNELS
    ADD_SERVER --> SERVERS
    CREATE_TUNNELS --> TUNNELS
    CREATE_TUNNELS --> GRE_LOCAL
    CREATE_TUNNELS --> GRE_REMOTE
    CORE_LINK --> CREATE_TUNNELS
```

The controller maintains server validation through executable requirements checking and coordinates tunnel creation for cross-server connectivity.

**Sources:** [daemon/core/emulator/distributed.py:114-267]()

## Network Tunneling

Distributed CORE creates GRE (Generic Routing Encapsulation) tunnels to connect network segments across different physical servers. Each tunnel consists of a pair of `GreTap` interfaces that bridge local and remote network segments.

### GRE Tunnel Architecture

```mermaid
graph LR
    subgraph "Server A"
        NODE_A["Node A"]
        BRIDGE_A["Linux Bridge"]
        LOCAL_TAP["GreTap Local"]
    end
    
    subgraph "Physical Network"
        GRE_TUNNEL["GRE Tunnel"]
    end
    
    subgraph "Server B"
        REMOTE_TAP["GreTap Remote"]
        BRIDGE_B["Linux Bridge"]
        NODE_B["Node B"]
    end
    
    NODE_A --> BRIDGE_A
    BRIDGE_A --> LOCAL_TAP
    LOCAL_TAP --> GRE_TUNNEL
    GRE_TUNNEL --> REMOTE_TAP
    REMOTE_TAP --> BRIDGE_B
    BRIDGE_B --> NODE_B
```

### Tunnel Key Generation

The `tunnel_key()` method generates unique 32-bit keys for GRE tunnels using session ID and node ID hashing:

```python
key = (
    (self.session.id << 16)
    ^ utils.hashkey(node1_id)
    ^ (utils.hashkey(node2_id) << 8)
)
return key & 0xFFFFFFFF
```

This ensures tunnel uniqueness across sessions and node pairs while providing deterministic key generation.

**Sources:** [daemon/core/emulator/distributed.py:197-267](), [daemon/core/nodes/interface.py]()

## Configuration Requirements

### SSH Configuration

Distributed CORE requires passwordless SSH access between the master and all slave servers. The configuration involves:

- Installing OpenSSH server on all distributed servers
- Generating SSH key pairs for authentication
- Configuring Fabric library with appropriate SSH keys
- Setting proper SSH daemon configurations for root access

### Server Registration

Servers are registered through the GUI's server management dialog or configuration files. Each server requires:

- Unique name identifier
- Host address for SSH connection
- Validation of required executables (determined by `get_requirements()`)
- Session directory creation on remote hosts

**Sources:** [docs/distributed.md:34-131](), [daemon/core/emulator/distributed.py:130-151]()

## Session Management

### Node Assignment Process

```mermaid
graph TB
    subgraph "Node Assignment"
        UNASSIGNED["Unassigned Nodes"]
        MASTER_LOCAL["Master Server (Local)"]
        DISTRIBUTED["Distributed Servers"]
    end
    
    subgraph "Assignment Methods"
        GUI_DIALOG["GUI Server Dialog"]
        NODE_CONFIG["Node Configuration"]
        BULK_ASSIGN["Bulk Assignment"]
    end
    
    subgraph "Execution"
        LOCAL_EXEC["Local Execution"]
        REMOTE_EXEC["Remote Execution via SSH"]
        TUNNEL_CREATE["Tunnel Creation"]
    end
    
    UNASSIGNED --> GUI_DIALOG
    UNASSIGNED --> NODE_CONFIG
    GUI_DIALOG --> BULK_ASSIGN
    
    MASTER_LOCAL --> LOCAL_EXEC
    DISTRIBUTED --> REMOTE_EXEC
    REMOTE_EXEC --> TUNNEL_CREATE
```

Nodes without server assignments execute on the master server, while assigned nodes are deployed to their designated distributed servers during session instantiation.

**Sources:** [docs/distributed.md:144-167]()

## Control Networks in Distributed Mode

### Primary Control Network

When activated, the primary control network creates bridges on each distributed server with GRE tunnels connecting back to the master server's bridge. This provides unified network access across all servers.

### Multiple Control Network Configuration

For complex scenarios, multiple control networks can be configured using server-specific prefixes:

```
controlnet = core1:172.16.1.0/24 core2:172.16.2.0/24 core3:172.16.3.0/24
```

This assigns specific control network ranges to each server while maintaining tunnel connectivity.

**Sources:** [docs/ctrlnet.md:64-92](), [daemon/core/emulator/sessionconfig.py:11-35]()

## EMANE Integration

### Distributed EMANE Architecture

```mermaid
graph TB
    subgraph "EMANE Distributed Components"
        OTA_MGR["OTA Manager"]
        EVENT_SVC["Event Service"]
        CTRL_NET["Control Networks"]
    end
    
    subgraph "Server Coordination"
        NEM_IDS["NEM ID Coordination"]
        PLATFORM_XML["Platform XML Generation"]
        EVENT_SYNC["Event Synchronization"]
    end
    
    subgraph "Network Separation"
        DATA_TRAFFIC["Data Traffic (eth1)"]
        CONTROL_TRAFFIC["Control Traffic (eth0)"]
        OTA_TRAFFIC["OTA Traffic"]
    end
    
    OTA_MGR --> OTA_TRAFFIC
    EVENT_SVC --> CONTROL_TRAFFIC
    CTRL_NET --> EVENT_SYNC
    NEM_IDS --> PLATFORM_XML
```

Distributed EMANE requires careful coordination of NEM IDs across servers and proper control network configuration for event synchronization. The system automatically manages NEM ID assignment to prevent conflicts between servers.

**Sources:** [docs/emane.md:254-315](), [docs/distributed.md:24-33]()

## Limitations and Considerations

### Wireless Network Constraints

Basic wireless models (WLAN nodes) do not support distributed emulation due to their reliance on Linux bridging and local nftables rules. EMANE models must be used for wireless networks spanning multiple servers.

### Performance Factors

Tunnel overhead and network latency between servers can impact emulation fidelity. The number of inter-server links should be minimized through careful topology design to reduce tunnel requirements.

**Sources:** [docs/distributed.md:173-191](), [docs/performance.md:1-44]()

---

# Page: Network Namespace Management

# Network Namespace Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [.gitignore](.gitignore)
- [daemon/Makefile.am](daemon/Makefile.am)
- [daemon/core/emane/__init__.py](daemon/core/emane/__init__.py)
- [daemon/proto/Makefile.am](daemon/proto/Makefile.am)
- [netns/Makefile.am](netns/Makefile.am)

</details>



This document covers CORE's low-level network namespace management system, specifically the `vnoded`/`vcmd` components that provide isolated execution environments for emulated nodes. This system forms the foundation layer that enables CORE to create and manage virtual network containers.

For broader information about CORE's node management and emulation engine, see [Core Emulation Engine](#2.1). For distributed emulation capabilities that extend namespace management across multiple hosts, see [Distributed Emulation](#5.1).

## Overview

Network namespace management in CORE is implemented through a client-server architecture using the `vnoded` daemon and `vcmd` client utility. This system provides the fundamental isolation mechanisms that allow multiple virtual nodes to coexist on a single physical machine while maintaining separate network stacks, process spaces, and file systems.

The namespace management system operates below CORE's main daemon and session management layers, providing the low-level primitives needed to create, configure, and manage the execution environments for emulated network nodes.

**Network Namespace Management Architecture**
```mermaid
graph TB
    subgraph "CORE Daemon Layer"
        CoreEmu["CoreEmu"]
        Session["Session"]
        CoreNode["CoreNode"]
    end
    
    subgraph "Namespace Management Layer"
        vnoded["vnoded<br/>(daemon)"]
        vcmd["vcmd<br/>(client)"]
        netns["netns<br/>(utility)"]
    end
    
    subgraph "Linux Kernel Layer"
        NetNS["Network Namespaces"]
        PidNS["PID Namespaces"]
        MountNS["Mount Namespaces"]
        Bridges["Linux Bridges"]
    end
    
    subgraph "Communication Components"
        vnode_server["vnode_server"]
        vnode_client["vnode_client"]
        vnode_msg["vnode_msg"]
        vnode_chnl["vnode_chnl"]
    end
    
    CoreNode --> vnoded
    CoreNode --> vcmd
    
    vnoded --> vnode_server
    vcmd --> vnode_client
    
    vnode_server --> vnode_msg
    vnode_client --> vnode_msg
    vnode_msg --> vnode_chnl
    
    vnoded --> NetNS
    vnoded --> PidNS
    vnoded --> MountNS
    netns --> NetNS
    
    NetNS --> Bridges
```

Sources: [netns/Makefile.am:1-26]()

## vnoded/vcmd System Architecture

The network namespace management system consists of three primary executables built from modular C source components:

### Core Components

| Component | Purpose | Source Files |
|-----------|---------|--------------|
| `vnoded` | Server daemon managing namespace lifecycles | `vnoded_main.c`, `vnode_server.c`, `netns.c` |
| `vcmd` | Client for executing commands in namespaces | `vcmd_main.c`, `vnode_client.c` |
| `netns` | Direct namespace manipulation utility | `netns_main.c`, `netns.c` |

### Shared Infrastructure

The system uses a common set of modules for communication and I/O operations:

- **`vnode_msg`**: Message protocol implementation for client-server communication
- **`vnode_cmd`**: Command processing and execution logic
- **`vnode_chnl`**: Channel management for inter-process communication
- **`vnode_io`**: Input/output operations for namespace interactions

**vnoded/vcmd Communication Flow**
```mermaid
sequenceDiagram
    participant CoreNode
    participant vcmd
    participant vnoded
    participant NetNS as "Network Namespace"
    
    CoreNode->>vcmd: execute command in namespace
    vcmd->>vnoded: send command via vnode_msg
    vnoded->>vnoded: process via vnode_server
    vnoded->>NetNS: enter namespace and execute
    NetNS->>vnoded: return execution result
    vnoded->>vcmd: send result via vnode_msg
    vcmd->>CoreNode: return command output
```

Sources: [netns/Makefile.am:8-22]()

## Namespace Management Operations

The network namespace management system provides several key capabilities:

### Namespace Creation and Management
- Creation of isolated network namespaces for virtual nodes
- Management of namespace lifecycle (creation, configuration, teardown)
- Association of network interfaces with specific namespaces

### Command Execution
- Remote command execution within namespace contexts
- Process management and monitoring within namespaces
- I/O redirection and result collection

### Network Interface Management  
- Assignment of virtual network interfaces to namespaces
- Configuration of namespace networking stack
- Integration with Linux bridge infrastructure

**Namespace Operation Architecture**
```mermaid
graph LR
    subgraph "Command Flow"
        CMD_INPUT["Command Request"]
        CMD_PROC["vnode_cmd<br/>Processing"]
        CMD_EXEC["Namespace<br/>Execution"]
        CMD_OUTPUT["Command Result"]
    end
    
    subgraph "Channel Management"
        CHNL_IN["vnode_chnl<br/>Input Channel"]
        CHNL_OUT["vnode_chnl<br/>Output Channel"]
    end
    
    subgraph "I/O Operations"
        IO_READ["vnode_io<br/>Read Operations"]
        IO_WRITE["vnode_io<br/>Write Operations"]
    end
    
    CMD_INPUT --> CHNL_IN
    CHNL_IN --> CMD_PROC
    CMD_PROC --> CMD_EXEC
    CMD_EXEC --> CMD_OUTPUT
    CMD_OUTPUT --> CHNL_OUT
    
    CHNL_IN --> IO_READ
    CHNL_OUT --> IO_WRITE
    IO_READ --> CMD_PROC
    CMD_PROC --> IO_WRITE
```

Sources: [netns/Makefile.am:8-11]()

## Integration with CORE Daemon

The namespace management system integrates with CORE's higher-level components through well-defined interfaces:

### Node Management Integration
CORE's `CoreNode` instances utilize `vnoded` and `vcmd` to:
- Initialize namespace environments for virtual nodes
- Execute service startup scripts and commands
- Monitor and manage node processes
- Handle node shutdown and cleanup

### Session Lifecycle Integration
During session state transitions, the namespace system:
- Creates namespaces during node instantiation
- Configures network interfaces and routing
- Manages process execution during runtime
- Performs cleanup during session teardown

### Service System Integration
CORE's service management system leverages namespace capabilities for:
- Starting services within appropriate node contexts
- Managing service dependencies and lifecycle
- Collecting service logs and status information

**CORE Integration Points**
```mermaid
graph TB
    subgraph "CORE Session Management"
        SessionState["Session State Machine"]
        NodeFactory["Node Factory"]
        ServiceManager["Service Manager"]
    end
    
    subgraph "Namespace Interface Layer"
        NamespaceAPI["Namespace API"]
        CommandAPI["Command API"]
        ProcessAPI["Process API"]
    end
    
    subgraph "vnoded/vcmd System"
        vnoded_daemon["vnoded"]
        vcmd_client["vcmd"]
        netns_util["netns"]
    end
    
    SessionState --> NamespaceAPI
    NodeFactory --> CommandAPI
    ServiceManager --> ProcessAPI
    
    NamespaceAPI --> vnoded_daemon
    CommandAPI --> vcmd_client
    ProcessAPI --> vcmd_client
    
    vnoded_daemon --> netns_util
```

Sources: [netns/Makefile.am:17-22](), [daemon/Makefile.am:23]()

## Build Configuration and Dependencies

The network namespace management system is built as native C executables with specific dependencies:

### Build Dependencies
- **libev**: Event loop library for asynchronous I/O operations
- **Standard C libraries**: For system calls and namespace manipulation

### Compilation Configuration
The build system uses aggressive optimization (`-O3`) and debugging symbols (`-g`) for production deployments while maintaining wall warnings (`-Wall`) for code quality.

The build generates three separate executables:
- `vnoded` with libev linking for event-driven server operations
- `vcmd` with libev linking for client communication
- `netns` as a standalone utility for direct namespace operations

Sources: [netns/Makefile.am:6](), [netns/Makefile.am:18-22]()

## Protocol and Communication

The `vnoded`/`vcmd` system implements a custom message-based protocol for reliable communication between the CORE daemon and namespace operations:

### Message Protocol
- **TLV-based messaging**: Type-Length-Value protocol for structured communication
- **Channel abstraction**: Reliable communication channels with error handling
- **Asynchronous I/O**: Event-driven processing for scalable operation

### Error Handling
The system includes comprehensive error handling through the `myerr.h` framework, providing structured error reporting and recovery mechanisms for namespace operations.

Sources: [netns/Makefile.am:8-10]()

---

# Page: Configuration Management

# Configuration Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [daemon/core/__init__.py](daemon/core/__init__.py)
- [daemon/core/emane/eventmanager.py](daemon/core/emane/eventmanager.py)
- [daemon/core/gui/appconfig.py](daemon/core/gui/appconfig.py)
- [daemon/core/gui/dialogs/find.py](daemon/core/gui/dialogs/find.py)
- [daemon/core/gui/dialogs/ipdialog.py](daemon/core/gui/dialogs/ipdialog.py)
- [daemon/core/gui/dialogs/nodecommands.py](daemon/core/gui/dialogs/nodecommands.py)
- [daemon/core/gui/dialogs/observers.py](daemon/core/gui/dialogs/observers.py)
- [daemon/core/gui/dialogs/preferences.py](daemon/core/gui/dialogs/preferences.py)
- [daemon/core/gui/dialogs/servers.py](daemon/core/gui/dialogs/servers.py)
- [daemon/core/gui/frames/link.py](daemon/core/gui/frames/link.py)
- [daemon/core/gui/themes.py](daemon/core/gui/themes.py)
- [daemon/core/nodes/wireless.py](daemon/core/nodes/wireless.py)
- [daemon/tests/test_conf.py](daemon/tests/test_conf.py)

</details>



This document covers CORE's configuration management system, which handles persistent storage and runtime management of settings across multiple domains including GUI preferences, node configurations, network models, and system parameters. Configuration management in CORE operates at several layers, from user interface preferences to emulation model parameters.

For information about service-specific configuration templates, see [Service System](#2.5). For details on EMANE model configuration, see [EMANE Integration](#2.4).

## Configuration Framework Architecture

CORE implements a hierarchical configuration management system that separates GUI preferences, runtime node configurations, and model parameters into distinct but integrated subsystems.

```mermaid
graph TB
    subgraph "Configuration Persistence Layer"
        YAML[YAML Config Files<br/>~/.coregui/config.yaml]
        XML[Session XML Files<br/>Topology Persistence]
        DEFAULTS[Default Values<br/>Built-in Configuration]
    end
    
    subgraph "Configuration Management Layer"
        GUICONFIG[GuiConfig<br/>GUI Settings Container]
        CONFMGR[ConfigurableManager<br/>Runtime Configuration]
        MODELMGR[ModelManager<br/>Model-specific Settings]
    end
    
    subgraph "Configuration Domain Objects"
        PREFS[PreferencesConfig<br/>UI Preferences]
        LOCATION[LocationConfig<br/>Geographic Settings]
        IPCONFIG[IpConfigs<br/>Network Configuration]
        SERVERS[CoreServer<br/>Server Definitions]
        CUSTOMNODES[CustomNode<br/>Node Templates]
        OBSERVERS[Observer<br/>Widget Commands]
        NODECOMMANDS[NodeCommand<br/>Custom Commands]
    end
    
    subgraph "Configuration Sources"
        OPTIONS[Configuration Options<br/>ConfigString/ConfigInt/etc]
        NODECONFIG[Node Configuration<br/>Wireless/Service Settings]
        MODELCONFIG[Model Configuration<br/>Mobility/EMANE Models]
    end
    
    YAML --> GUICONFIG
    XML --> CONFMGR
    DEFAULTS --> OPTIONS
    
    GUICONFIG --> PREFS
    GUICONFIG --> LOCATION
    GUICONFIG --> IPCONFIG
    GUICONFIG --> SERVERS
    GUICONFIG --> CUSTOMNODES
    GUICONFIG --> OBSERVERS
    GUICONFIG --> NODECOMMANDS
    
    CONFMGR --> NODECONFIG
    MODELMGR --> MODELCONFIG
    
    OPTIONS --> NODECONFIG
    OPTIONS --> MODELCONFIG
```

**Configuration Framework Components**

| Component | Purpose | Storage Format |
|-----------|---------|----------------|
| `GuiConfig` | GUI preferences and user settings | YAML file |
| `ConfigurableManager` | Runtime node/model configurations | In-memory with XML persistence |
| `ModelManager` | Model-specific parameter management | In-memory |
| `Configuration` classes | Type-safe configuration options | Class-based definitions |

Sources: [daemon/core/gui/appconfig.py:145-191](), [daemon/tests/test_conf.py:82-97]()

## GUI Configuration Management

The GUI configuration system manages user preferences, server definitions, and customizations through a YAML-based persistence mechanism centered on the `GuiConfig` class.

```mermaid
graph LR
    subgraph "Configuration Components"
        GUICONFIG[GuiConfig<br/>Main Container]
        PREFS[PreferencesConfig<br/>theme, editor, terminal]
        LOCATION[LocationConfig<br/>lat, lon, scale]
        IPCONFIG[IpConfigs<br/>ip4s, ip6s, enable flags]
        SERVERS[CoreServer List<br/>name, address]
        CUSTOMNODES[CustomNode List<br/>name, image, services]
        OBSERVERS[Observer List<br/>name, cmd]
        NODECOMMANDS[NodeCommand List<br/>name, cmd]
    end
    
    subgraph "Configuration Dialogs"
        PREFSDLG[PreferencesDialog<br/>Theme/Editor Settings]
        SERVERSDLG[ServersDialog<br/>Server Management]
        IPDLG[IpConfigDialog<br/>IP Configuration]
        OBSERVERSDLG[ObserverDialog<br/>Observer Management]
        CMDSDLG[NodeCommandsDialog<br/>Command Management]
    end
    
    subgraph "File System"
        CONFIGYAML[~/.coregui/config.yaml<br/>YAML Persistence]
        HOMEDIRS[~/.coregui/*<br/>User Data Directories]
    end
    
    GUICONFIG --> PREFS
    GUICONFIG --> LOCATION
    GUICONFIG --> IPCONFIG
    GUICONFIG --> SERVERS
    GUICONFIG --> CUSTOMNODES
    GUICONFIG --> OBSERVERS
    GUICONFIG --> NODECOMMANDS
    
    PREFSDLG --> PREFS
    SERVERSDLG --> SERVERS
    IPDLG --> IPCONFIG
    OBSERVERSDLG --> OBSERVERS
    CMDSDLG --> NODECOMMANDS
    
    GUICONFIG --> CONFIGYAML
    HOMEDIRS --> CONFIGYAML
```

**GUI Configuration Domains**

| Configuration Class | Purpose | Key Properties |
|-------------------|---------|----------------|
| `PreferencesConfig` | UI appearance and tools | `theme`, `editor`, `terminal`, `gui3d` |
| `LocationConfig` | Geographic reference | `lat`, `lon`, `alt`, `scale` |
| `IpConfigs` | Network addressing | `ip4s`, `ip6s`, `enable_ip4`, `enable_ip6` |
| `CoreServer` | Remote server definitions | `name`, `address` |
| `CustomNode` | Node templates | `name`, `image`, `services` |
| `Observer` | Monitoring widgets | `name`, `cmd` |
| `NodeCommand` | Custom node commands | `name`, `cmd` |

The configuration system automatically creates the `~/.coregui` directory structure and copies default assets on first run.

Sources: [daemon/core/gui/appconfig.py:83-191](), [daemon/core/gui/dialogs/preferences.py:20-154](), [daemon/core/gui/dialogs/servers.py:18-155]()

## Node and Model Configuration

CORE implements a flexible configuration system for nodes and models using the `Configuration` class hierarchy and management interfaces that support both default and per-node customization.

```mermaid
graph TB
    subgraph "Configuration Definition"
        CONFIGBASE[Configuration<br/>Base Class]
        CONFIGSTRING[ConfigString<br/>Text Values]
        CONFIGINT[ConfigInt<br/>Integer Values]
        CONFIGFLOAT[ConfigFloat<br/>Float Values]
        CONFIGBOOL[ConfigBool<br/>Boolean Values]
    end
    
    subgraph "Configuration Management"
        CONFMGR[ConfigurableManager<br/>set_configs/get_configs]
        MODELMGR[ModelManager<br/>Model-specific Configuration]
        CONFIGURABLE[ConfigurableOptions<br/>default_values/options]
    end
    
    subgraph "Implementation Examples"
        WIRELESSOPTS[WirelessNode.options<br/>Range/Bandwidth/Delay]
        SERVICEOPTS[Service Configuration<br/>Commands/Files/Directories]
        MOBILITYOPTS[Mobility Model Options<br/>Range/Movement Parameters]
        EMANEOPTS[EMANE Model Options<br/>Radio Parameters]
    end
    
    subgraph "Storage and Persistence"
        NODECONFIGS[node_configurations<br/>Per-node Settings]
        DEFAULTCONFIGS[Default Configurations<br/>Global Settings]
        SESSIONXML[Session XML<br/>Configuration Persistence]
    end
    
    CONFIGBASE --> CONFIGSTRING
    CONFIGBASE --> CONFIGINT
    CONFIGBASE --> CONFIGFLOAT
    CONFIGBASE --> CONFIGBOOL
    
    CONFIGURABLE --> CONFMGR
    CONFIGURABLE --> MODELMGR
    
    CONFIGSTRING --> WIRELESSOPTS
    CONFIGINT --> WIRELESSOPTS
    CONFIGFLOAT --> WIRELESSOPTS
    CONFIGBOOL --> WIRELESSOPTS
    
    WIRELESSOPTS --> SERVICEOPTS
    SERVICEOPTS --> MOBILITYOPTS
    MOBILITYOPTS --> EMANEOPTS
    
    CONFMGR --> NODECONFIGS
    CONFMGR --> DEFAULTCONFIGS
    MODELMGR --> SESSIONXML
```

**Configuration Option Types**

| Configuration Type | Purpose | Example Usage |
|-------------------|---------|---------------|
| `ConfigString` | Text-based parameters | Service commands, file paths |
| `ConfigInt` | Integer values | Delays, bandwidth, port numbers |
| `ConfigFloat` | Floating point values | Ranges, loss percentages, coordinates |
| `ConfigBool` | Boolean flags | Enable/disable features |

**Example: Wireless Node Configuration**

The `WirelessNode` class demonstrates the configuration pattern with options for movement, range, and link characteristics:

```python
options: list[Configuration] = [
    ConfigBool(id="movement", default="1", label="Enabled?"),
    ConfigFloat(id="max-range", default="400.0", label="Max Range (pixels)"),
    ConfigInt(id="bandwidth", default="54000000", label="Bandwidth (bps)"),
    ConfigInt(id="delay", default="5000", label="Delay (usec)")
]
```

Sources: [daemon/core/nodes/wireless.py:68-89](), [daemon/tests/test_conf.py:14-19](), [daemon/tests/test_conf.py:115-125]()

## Configuration Persistence and Loading

CORE's configuration persistence operates through multiple mechanisms depending on the configuration domain, with YAML for GUI settings and XML for session-specific configurations.

```mermaid
graph LR
    subgraph "Configuration Loading"
        STARTUP[Application Startup]
        CHECKDIR[check_directory<br/>Create ~/.coregui]
        READCONFIG[read<br/>Load YAML Config]
        COPYFILES[copy_files<br/>Default Assets]
    end
    
    subgraph "Configuration Sources"
        YAMLFILE[config.yaml<br/>User Settings]
        DEFAULTS[Default Values<br/>Built-in Configuration]
        LOCALDATA[Local Data Files<br/>icons, backgrounds, xmls]
        SESSIONFILE[Session XML<br/>Topology Configuration]
    end
    
    subgraph "Configuration Saving"
        SAVECONFIG[save<br/>Write YAML Config]
        INDENTDUMPER[IndentDumper<br/>Formatted YAML Output]
        SESSIONPERSIST[Session Persistence<br/>XML Generation]
    end
    
    subgraph "Runtime Management"
        CONFIGMGR[ConfigurableManager<br/>Runtime State]
        SETCONFIGS[set_configs<br/>Update Configuration]
        GETCONFIGS[get_configs<br/>Retrieve Configuration]
        CONFIGRESET[config_reset<br/>Clear Configuration]
    end
    
    STARTUP --> CHECKDIR
    CHECKDIR --> READCONFIG
    CHECKDIR --> COPYFILES
    
    READCONFIG --> YAMLFILE
    COPYFILES --> LOCALDATA
    DEFAULTS --> CONFIGMGR
    SESSIONFILE --> CONFIGMGR
    
    CONFIGMGR --> SETCONFIGS
    CONFIGMGR --> GETCONFIGS
    CONFIGMGR --> CONFIGRESET
    
    SETCONFIGS --> SAVECONFIG
    SAVECONFIG --> INDENTDUMPER
    CONFIGMGR --> SESSIONPERSIST
```

**Configuration File Locations**

| Path | Purpose | Format |
|------|---------|--------|
| `~/.coregui/config.yaml` | GUI preferences and user settings | YAML |
| `~/.coregui/backgrounds/` | Custom background images | Image files |
| `~/.coregui/icons/` | Custom node icons | Image files |
| `~/.coregui/custom_services/` | User-defined service templates | Service files |
| `~/.coregui/xmls/` | Saved session configurations | XML |

**Configuration Management Methods**

| Method | Purpose | Scope |
|--------|---------|-------|
| `set_configs(config, node_id=None)` | Set configuration dictionary | Global or per-node |
| `get_configs(node_id=None)` | Retrieve configuration dictionary | Global or per-node |
| `set_config(name, value, node_id=None)` | Set single configuration value | Global or per-node |
| `get_config(name, node_id=None)` | Get single configuration value | Global or per-node |
| `config_reset(node_id=None)` | Clear configurations | Global or per-node |

The system automatically creates missing directories and copies default assets during initialization, ensuring consistent configuration availability across deployments.

Sources: [daemon/core/gui/appconfig.py:193-240](), [daemon/tests/test_conf.py:53-81](), [daemon/tests/test_conf.py:98-114]()

## Configuration Dialogs and User Interface

CORE provides specialized dialog interfaces for managing different configuration domains, each implementing consistent patterns for listing, editing, and persisting configuration changes.

```mermaid
graph TB
    subgraph "Dialog Base Classes"
        DIALOG[Dialog<br/>Base Dialog Class]
        LISTBOXSCROLL[ListboxScroll<br/>Scrollable List Widget]
        DETAILSFRAME[DetailsFrame<br/>Configuration Details]
    end
    
    subgraph "Configuration Dialogs"
        PREFSDIALOG[PreferencesDialog<br/>theme_change, scale_adjust]
        SERVERSDIALOG[ServersDialog<br/>click_create, click_save, click_delete]
        IPDIALOG[IpConfigDialog<br/>click_add_ip4, click_add_ip6]
        OBSERVERSDIALOG[ObserverDialog<br/>handle_observer_change]
        NODECOMMANDSDIALOG[NodeCommandsDialog<br/>handle_change]
        FINDDIALOG[FindDialog<br/>find_node, click_select]
    end
    
    subgraph "Configuration Operations"
        LISTMGMT[List Management<br/>Insert, Delete, Select]
        VALIDATION[Input Validation<br/>IP Address, Names]
        PERSISTENCE[Configuration Save<br/>app.save_config]
        REALTIME[Real-time Updates<br/>Theme Changes, Scaling]
    end
    
    subgraph "Configuration State"
        STRINGVARS[StringVar Variables<br/>Form Field Binding]
        BOOLVARS[BooleanVar Variables<br/>Checkbox States]
        SELECTEDSTATE[Selection State<br/>selected_index, selected]
        BUTTONSTATE[Button States<br/>DISABLED/NORMAL]
    end
    
    DIALOG --> PREFSDIALOG
    DIALOG --> SERVERSDIALOG
    DIALOG --> IPDIALOG
    DIALOG --> OBSERVERSDIALOG
    DIALOG --> NODECOMMANDSDIALOG
    DIALOG --> FINDDIALOG
    
    LISTBOXSCROLL --> LISTMGMT
    DETAILSFRAME --> VALIDATION
    
    LISTMGMT --> STRINGVARS
    VALIDATION --> BOOLVARS
    PERSISTENCE --> SELECTEDSTATE
    REALTIME --> BUTTONSTATE
    
    PREFSDIALOG --> REALTIME
    SERVERSDIALOG --> PERSISTENCE
    IPDIALOG --> VALIDATION
    OBSERVERSDIALOG --> LISTMGMT
    NODECOMMANDSDIALOG --> LISTMGMT
```

**Dialog Pattern Implementation**

Each configuration dialog follows a consistent pattern with these common methods:

| Method Pattern | Purpose | Example Implementation |
|---------------|---------|----------------------|
| `draw()` | Main UI layout | Calls `draw_*()` submethods |
| `draw_listbox()` | Configuration list display | Uses `ListboxScroll` widget |
| `draw_form_fields()` | Input field layout | `StringVar` bound to `Entry` widgets |
| `draw_config_buttons()` | Create/Save/Delete operations | State management for buttons |
| `click_create()` | Add new configuration | Validation and list insertion |
| `click_save()` | Update existing configuration | Modify selected item |
| `click_delete()` | Remove configuration | List removal and state cleanup |
| `handle_*_change()` | Selection event handler | Update form fields and button states |

**Configuration Dialog Features**

| Dialog | Key Features | Validation |
|--------|-------------|------------|
| `PreferencesDialog` | Theme selection, scaling, external tools | Scale bounds checking |
| `ServersDialog` | Server name/address management | Name uniqueness |
| `IpConfigDialog` | IPv4/IPv6 subnet management | `netaddr` validation |
| `ObserverDialog` | Custom observer widget definition | Command validation |
| `NodeCommandsDialog` | Custom node command templates | Name uniqueness |
| `FindDialog` | Node search and navigation | Real-time filtering |

The dialogs integrate with the application's configuration persistence through `app.save_config()` and provide immediate feedback for configuration changes like theme switching and UI scaling.

Sources: [daemon/core/gui/dialogs/preferences.py:20-154](), [daemon/core/gui/dialogs/servers.py:18-155](), [daemon/core/gui/dialogs/ipdialog.py:15-171](), [daemon/core/gui/dialogs/observers.py:14-154](), [daemon/core/gui/dialogs/nodecommands.py:14-148](), [daemon/core/gui/dialogs/find.py:15-161]()

---

# Page: Wireless and Mobility

# Wireless and Mobility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [daemon/core/emane/emanemanager.py](daemon/core/emane/emanemanager.py)
- [daemon/core/emane/emanemanifest.py](daemon/core/emane/emanemanifest.py)
- [daemon/core/emane/emanemodel.py](daemon/core/emane/emanemodel.py)
- [daemon/core/emane/eventmanager.py](daemon/core/emane/eventmanager.py)
- [daemon/core/emane/nodes.py](daemon/core/emane/nodes.py)
- [daemon/core/gui/appconfig.py](daemon/core/gui/appconfig.py)
- [daemon/core/gui/dialogs/find.py](daemon/core/gui/dialogs/find.py)
- [daemon/core/gui/dialogs/ipdialog.py](daemon/core/gui/dialogs/ipdialog.py)
- [daemon/core/gui/dialogs/nodecommands.py](daemon/core/gui/dialogs/nodecommands.py)
- [daemon/core/gui/dialogs/observers.py](daemon/core/gui/dialogs/observers.py)
- [daemon/core/gui/dialogs/preferences.py](daemon/core/gui/dialogs/preferences.py)
- [daemon/core/gui/dialogs/servers.py](daemon/core/gui/dialogs/servers.py)
- [daemon/core/gui/frames/link.py](daemon/core/gui/frames/link.py)
- [daemon/core/gui/themes.py](daemon/core/gui/themes.py)
- [daemon/core/nodes/wireless.py](daemon/core/nodes/wireless.py)
- [daemon/core/xml/emanexml.py](daemon/core/xml/emanexml.py)

</details>



This document covers CORE's wireless network simulation capabilities and mobility management systems. CORE provides two primary approaches to wireless networking: integration with EMANE (Extendable Mobile Ad-hoc Network Emulator) for sophisticated wireless modeling, and built-in `WirelessNode` for simpler range-based connectivity simulation. The mobility system enables dynamic node positioning with real-time location event propagation.

For information about network namespace management and low-level networking primitives, see [Network Namespace Management](#5.2). For details about EMANE model configuration and service management, see [Service System](#2.5).

## EMANE Integration Architecture

CORE's primary wireless simulation capability is provided through integration with EMANE. The `EmaneManager` serves as the central coordinator, managing EMANE networks, interfaces, and the lifecycle of EMANE daemons across the emulation.

### EMANE System Architecture

```mermaid
graph TB
    subgraph "Session Management"
        Session["Session"]
        EmaneManager["EmaneManager"]
    end
    
    subgraph "Network Nodes"
        EmaneNet["EmaneNet"]
        TunTap["TunTap"]
        WirelessModel["WirelessModel"]
    end
    
    subgraph "Configuration System"
        EmaneModel["EmaneModel"]
        EmaneXML["emanexml"]
        EmaneManifest["emanemanifest"]
    end
    
    subgraph "Event Management"
        EmaneEventManager["EmaneEventManager"]
        LocationEvent["LocationEvent"]
        CommEffectEvent["CommEffectEvent"]
    end
    
    subgraph "EMANE Daemons"
        EmanePlatform["emane platform"]
        EmaneTransport["transport"]
        EmaneMac["MAC layer"]
        EmanePhy["PHY layer"]
    end
    
    Session --> EmaneManager
    EmaneManager --> EmaneNet
    EmaneNet --> TunTap
    EmaneNet --> WirelessModel
    
    EmaneManager --> EmaneEventManager
    EmaneEventManager --> LocationEvent
    EmaneEventManager --> CommEffectEvent
    
    WirelessModel --> EmaneModel
    EmaneModel --> EmaneXML
    EmaneXML --> EmaneManifest
    
    EmaneManager --> EmanePlatform
    TunTap --> EmaneTransport
    EmaneModel --> EmaneMac
    EmaneModel --> EmanePhy
```

Sources: [daemon/core/emane/emanemanager.py:46-87](), [daemon/core/emane/nodes.py:149-172](), [daemon/core/emane/emanemodel.py:20-61]()

The `EmaneManager` class coordinates all EMANE-related functionality within a session. It maintains mappings between Network Element Module (NEM) IDs and interfaces, manages EMANE network nodes, and handles the startup/shutdown lifecycle of EMANE daemons.

### EMANE Node Types and Interfaces

```mermaid
graph TB
    subgraph "Node Hierarchy"
        CoreNetworkBase["CoreNetworkBase"]
        EmaneNet["EmaneNet"]
        WirelessNode["WirelessNode"]
    end
    
    subgraph "Interface Types"
        CoreInterface["CoreInterface"]
        TunTap["TunTap"]
        VethPair["Virtual Ethernet"]
    end
    
    subgraph "EMANE Components"
        EmaneModel["EmaneModel"]
        WayPointMobility["WayPointMobility"]
        EmaneOptions["EmaneOptions"]
    end
    
    CoreNetworkBase --> EmaneNet
    CoreNetworkBase --> WirelessNode
    
    CoreInterface --> TunTap
    CoreInterface --> VethPair
    
    EmaneNet --> TunTap
    WirelessNode --> VethPair
    
    EmaneNet --> EmaneModel
    EmaneNet --> WayPointMobility
    EmaneNet --> EmaneOptions
```

Sources: [daemon/core/emane/nodes.py:35-51](), [daemon/core/emane/nodes.py:149-172](), [daemon/core/nodes/wireless.py:67-124]()

## Wireless Network Types

CORE supports two distinct wireless networking approaches, each suited for different simulation requirements and complexity levels.

### EMANE Networks

`EmaneNet` nodes provide sophisticated wireless network simulation through EMANE integration. Each `EmaneNet` represents a wireless network with configurable radio models and can connect multiple nodes through `TunTap` interfaces.

Key components:
- **NEM Management**: Each interface gets a unique NEM ID managed by `EmaneManager.next_nem_id()`
- **Model Assignment**: Wireless models are assigned via `setmodel()` method supporting both wireless and mobility models
- **XML Generation**: Configuration files are generated for platform, NEM, MAC, PHY, and transport layers
- **Event Integration**: Location and communication effect events propagate through the EMANE event system

Sources: [daemon/core/emane/nodes.py:149-227](), [daemon/core/emane/emanemanager.py:88-96](), [daemon/core/emane/emanemanager.py:213-227]()

### Basic Wireless Networks

`WirelessNode` provides range-based wireless connectivity simulation without EMANE overhead. It creates dynamic links between nodes based on distance calculations and configurable parameters.

Configuration parameters:
- **Range Control**: `max_range` defines maximum connectivity distance
- **Link Quality**: Bandwidth, delay, jitter, and loss parameters
- **Loss Modeling**: Distance-based packet loss with configurable factors
- **Movement Detection**: Position callback system for real-time link updates

Sources: [daemon/core/nodes/wireless.py:67-124](), [daemon/core/nodes/wireless.py:295-317]()

## Mobility and Location Management

CORE's mobility system enables dynamic node positioning with real-time event propagation to wireless models and external systems.

### Location Event Flow

```mermaid
graph TB
    subgraph "Position Updates"
        NodePosition["node.position.set()"]
        PositionCallback["iface.poshook()"]
        MobilityModel["MobilityModel"]
    end
    
    subgraph "EMANE Event System"
        EmaneEventManager["EmaneEventManager"]
        LocationEvent["LocationEvent"]
        EventService["EventService"]
    end
    
    subgraph "Coordinate Systems"
        XYZCoords["X,Y,Z Coordinates"]
        GeoCoords["Lat,Lon,Alt Coordinates"]
        SessionLocation["session.location"]
    end
    
    subgraph "Wireless Models"
        EmaneModel["EmaneModel.update()"]
        WirelessNode["WirelessNode.calc_link()"]
        DistanceCalc["calc_distance()"]
    end
    
    NodePosition --> PositionCallback
    MobilityModel --> PositionCallback
    
    PositionCallback --> EmaneEventManager
    PositionCallback --> WirelessNode
    
    EmaneEventManager --> LocationEvent
    LocationEvent --> EventService
    
    XYZCoords --> GeoCoords
    GeoCoords --> SessionLocation
    SessionLocation --> LocationEvent
    
    EmaneEventManager --> EmaneModel
    WirelessNode --> DistanceCalc
    DistanceCalc --> WirelessNode
```

Sources: [daemon/core/emane/emanemanager.py:362-388](), [daemon/core/nodes/wireless.py:289-317](), [daemon/core/emane/emanemanager.py:578-635]()

### Position Hook System

The position hook system enables automatic wireless model updates when nodes move. When a node's position changes, registered callbacks are invoked to:

1. **Update EMANE Locations**: `EmaneManager.set_nem_position()` publishes location events to EMANE
2. **Recalculate Wireless Links**: `WirelessNode.position_callback()` updates link connectivity and quality
3. **Coordinate Conversion**: Transform between Cartesian and geographic coordinate systems

Sources: [daemon/core/emane/emanemanager.py:362-372](), [daemon/core/nodes/wireless.py:289-294](), [daemon/core/emane/emanemanager.py:578-635]()

## Configuration and XML Generation

EMANE requires extensive XML configuration files for platform, NEM, MAC, PHY, and transport components. CORE automates this generation through the `emanexml` module.

### XML Configuration Hierarchy

```mermaid
graph TB
    subgraph "Configuration Sources"
        EmaneModel["EmaneModel"]
        EmaneManifest["emanemanifest.parse()"]
        PlatformConfig["platform_config"]
        MacConfig["mac_config"]
        PhyConfig["phy_config"]
    end
    
    subgraph "XML Generation"
        BuildPlatformXml["build_platform_xml()"]
        CreateNemXml["create_nem_xml()"]
        CreateMacXml["create_mac_xml()"]
        CreatePhyXml["create_phy_xml()"]
        CreateTransportXml["create_transport_xml()"]
    end
    
    subgraph "Generated Files"
        PlatformXml["platform.xml"]
        NemXml["nem.xml"]
        MacXml["mac.xml"]
        PhyXml["phy.xml"]
        TransportXml["transport.xml"]
    end
    
    EmaneModel --> PlatformConfig
    EmaneModel --> MacConfig
    EmaneModel --> PhyConfig
    EmaneManifest --> EmaneModel
    
    PlatformConfig --> BuildPlatformXml
    EmaneModel --> CreateNemXml
    MacConfig --> CreateMacXml
    PhyConfig --> CreatePhyXml
    EmaneModel --> CreateTransportXml
    
    BuildPlatformXml --> PlatformXml
    CreateNemXml --> NemXml
    CreateMacXml --> MacXml
    CreatePhyXml --> PhyXml
    CreateTransportXml --> TransportXml
```

Sources: [daemon/core/xml/emanexml.py:132-196](), [daemon/core/xml/emanexml.py:227-293](), [daemon/core/emane/emanemodel.py:124-137]()

### Configuration Inheritance

EMANE configuration follows a hierarchical inheritance pattern:

| Level | Priority | Description | Method |
|-------|----------|-------------|---------|
| Interface | Highest | Per-interface configuration | `utils.iface_config_id()` |
| Node | High | Per-node configuration | `node.id` |
| Network | Medium | Per-network configuration | `emane_net.id` |
| Default | Lowest | Model default values | `model.default_values()` |

Sources: [daemon/core/emane/emanemanager.py:147-174](), [daemon/core/emane/emanemodel.py:95-104]()

## Event Management

The EMANE event system enables real-time communication of mobility, link quality, and other dynamic network conditions between CORE and EMANE.

### Event Service Architecture

```mermaid
graph TB
    subgraph "Event Publishers"
        EmaneEventManager["EmaneEventManager"]
        PublishLocation["publish_location()"]
        PublishCommEffect["publish_comm_effect()"]
        PublishPathloss["publish_pathloss()"]
    end
    
    subgraph "Event Services"
        EmaneEventService["EmaneEventService"]
        EventService["EventService"]
        EventChannel["eventchannel"]
    end
    
    subgraph "Event Handlers"
        LocationHandler["handlelocationevent()"]
        LocationToXYZ["handlelocationeventtoxyz()"]
        SessionBroadcast["session.broadcast_node()"]
    end
    
    subgraph "Event Types"
        LocationEvent["LocationEvent"]
        CommEffectEvent["CommEffectEvent"]
        PathlossEvent["PathlossEvent"]
        AntennaProfileEvent["AntennaProfileEvent"]
    end
    
    EmaneEventManager --> PublishLocation
    EmaneEventManager --> PublishCommEffect
    EmaneEventManager --> PublishPathloss
    
    PublishLocation --> LocationEvent
    PublishCommEffect --> CommEffectEvent
    PublishPathloss --> PathlossEvent
    
    EmaneEventService --> EventService
    EventService --> EventChannel
    
    EventService --> LocationHandler
    LocationHandler --> LocationToXYZ
    LocationToXYZ --> SessionBroadcast
```

Sources: [daemon/core/emane/eventmanager.py:93-127](), [daemon/core/emane/eventmanager.py:134-172](), [daemon/core/emane/emanemanager.py:558-635]()

### Control Channel Setup

EMANE requires dedicated control channels for Over-The-Air (OTA) and event communication. The `EmaneManager.setup_control_channels()` method:

1. **OTA Channel**: Configures multicast group for radio communication using `otamanagergroup` and `otamanagerdevice`
2. **Event Channel**: Sets up event service communication using `eventservicegroup` and `eventservicedevice`  
3. **Route Configuration**: Establishes multicast routes in node namespaces
4. **Service Registration**: Creates event services for NEM location tracking

Sources: [daemon/core/emane/emanemanager.py:291-327]()