<!-- source: DeepWiki mcp.deepwiki.com · repo coreemu/core · page 1 Overview · fetched 2026-11-22 -->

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

