<!-- source: DeepWiki mcp.deepwiki.com · repo coreemu/core · page 4 Developer Guide · fetched 2026-11-22 -->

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

