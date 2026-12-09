<!-- source: DeepWiki mcp.deepwiki.com · repo tf-encrypted/tf-encrypted · page 3 Core Architecture · fetched 2026-11-28 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/RELEASING.md](docs/RELEASING.md)
- [docs/source/conf.py](docs/source/conf.py)
- [meta.yaml](meta.yaml)
- [setup.py](setup.py)
- [tf_encrypted/__init__.py](tf_encrypted/__init__.py)
- [tf_encrypted/config.py](tf_encrypted/config.py)
- [tf_encrypted/protocol/__init__.py](tf_encrypted/protocol/__init__.py)
- [tf_encrypted/protocol/protocol.py](tf_encrypted/protocol/protocol.py)

</details>



This document provides an overview of the core architectural components that form the foundation of tf-encrypted: the protocol management system, tensor factories, and configuration management. These three pillars work together to enable secure multi-party computation across different deployment scenarios.

For detailed information about specific MPC protocol implementations, see [MPC Protocols](#3.1). For information about the tensor type system and numerical representations, see [Tensor System](#3.2).

## Architectural Overview

The tf-encrypted framework is built around a global protocol state management system that coordinates between three main architectural components:

```mermaid
graph TB
    subgraph "Global State Management"
        GlobalProtocol["__protocol__<br/>Global Protocol Instance"]
        SetProtocol["set_protocol()<br/>Protocol Switching"]
        GetProtocol["get_protocol()<br/>Protocol Access"]
    end
    
    subgraph "Protocol Layer"
        ProtocolBase["Protocol<br/>Abstract Base Class"]
        PondProtocol["Pond<br/>2-party + helper"]
        ABY3Protocol["ABY3<br/>3-party replicated"]
        SecureNNProtocol["SecureNN<br/>3-party neural networks"]
    end
    
    subgraph "Configuration Layer"
        ConfigBase["Config<br/>Abstract Base"]
        LocalConfig["LocalConfig<br/>Thread-based simulation"]
        RemoteConfig["RemoteConfig<br/>Network-based distributed"]
        PlayerMgmt["Player Management<br/>server0, server1, server2"]
    end
    
    subgraph "Tensor Factory Layer"
        TensorFactories["Tensor Factories<br/>native, int100, bool, odd"]
        BackingTensors["Backing Tensors<br/>tf.Tensor wrappers"]
        CustomOps["Custom TF Operations<br/>.so libraries"]
    end
    
    GlobalProtocol --> ProtocolBase
    SetProtocol --> GlobalProtocol
    GetProtocol --> GlobalProtocol
    
    ProtocolBase --> PondProtocol
    ProtocolBase --> ABY3Protocol
    ProtocolBase --> SecureNNProtocol
    
    ConfigBase --> LocalConfig
    ConfigBase --> RemoteConfig
    PlayerMgmt --> LocalConfig
    PlayerMgmt --> RemoteConfig
    
    PondProtocol --> TensorFactories
    ABY3Protocol --> TensorFactories
    SecureNNProtocol --> TensorFactories
    
    TensorFactories --> BackingTensors
    BackingTensors --> CustomOps
    
    LocalConfig --> PlayerMgmt
    RemoteConfig --> PlayerMgmt
```

Sources: [tf_encrypted/__init__.py:39-98](), [tf_encrypted/protocol/protocol.py:19-43](), [tf_encrypted/config.py:51-83]()

## Global Protocol Management

The tf-encrypted framework uses a global state pattern to manage the active protocol instance. This design allows users to switch between different MPC protocols seamlessly while maintaining a consistent API.

### Protocol State Management

The global protocol state is managed through several key functions in the main module:

| Function | Purpose | Location |
|----------|---------|----------|
| `set_protocol()` | Sets the active global protocol and updates function bindings | [tf_encrypted/__init__.py:63-84]() |
| `get_protocol()` | Returns the current active protocol instance | [tf_encrypted/__init__.py:54-61]() |
| `_update_protocol()` | Internal function to update the global protocol reference | [tf_encrypted/__init__.py:48-52]() |

The protocol switching mechanism works by:
1. Resetting all protocol function names to a not-implemented placeholder
2. Inspecting the new protocol instance for public methods
3. Binding those methods to the global namespace
4. Updating the global `__protocol__` reference

```mermaid
graph LR
    SetProtocol["set_protocol(aby3_instance)"]
    ResetFuncs["Reset all function names<br/>to _prot_func_not_implemented"]
    InspectMethods["Inspect protocol methods<br/>using inspect.getmembers()"]
    BindGlobals["Bind public methods<br/>to globals() namespace"]
    UpdateRef["Update __protocol__<br/>global reference"]
    
    SetProtocol --> ResetFuncs
    ResetFuncs --> InspectMethods
    InspectMethods --> BindGlobals
    BindGlobals --> UpdateRef
```

Sources: [tf_encrypted/__init__.py:63-84](), [tf_encrypted/protocol/__init__.py:21-32]()

### Protocol Context Management

The base `Protocol` class provides context manager functionality, allowing protocols to be used with Python's `with` statement for temporary protocol switching:

```mermaid
graph TD
    WithStatement["with Protocol():"]
    EnterMethod["__enter__()<br/>Save current protocol"]
    SetNewProtocol["set_protocol(self)<br/>Activate new protocol"]
    ExecuteCode["Execute code block<br/>with new protocol"]
    ExitMethod["__exit__()<br/>Restore previous protocol"]
    
    WithStatement --> EnterMethod
    EnterMethod --> SetNewProtocol
    SetNewProtocol --> ExecuteCode
    ExecuteCode --> ExitMethod
```

Sources: [tf_encrypted/protocol/protocol.py:28-40]()

## Configuration Management

The configuration management system provides abstractions for different deployment scenarios, from local development to distributed production environments.

### Configuration Hierarchy

The configuration system is built on an abstract base class that defines the interface for player management:

```mermaid
graph TB
    ConfigABC["Config<br/>Abstract Base Class"]
    LocalConfigImpl["LocalConfig<br/>Thread-based Players"]
    RemoteConfigImpl["RemoteConfig<br/>Network-based Players"]
    
    PlayerInterface["Player Interface<br/>get_player(), players property"]
    DebugInterface["Debug Interface<br/>debug property, set_debug_mode()"]
    
    ConfigABC --> LocalConfigImpl
    ConfigABC --> RemoteConfigImpl
    
    ConfigABC --> PlayerInterface
    ConfigABC --> DebugInterface
    
    LocalConfigImpl --> ThreadPlayers["Thread Players<br/>CPU:0 devices"]
    RemoteConfigImpl --> NetworkPlayers["Network Players<br/>Host + port mapping"]
```

Sources: [tf_encrypted/config.py:51-83](), [tf_encrypted/config.py:84-149](), [tf_encrypted/config.py:151-256]()

### Player Management

Both configuration types manage `Player` objects that represent the parties in the secure computation:

| Configuration | Player Creation | Device Assignment | Use Case |
|---------------|-----------------|-------------------|----------|
| `LocalConfig` | Auto-created threads | `/job:localhost/replica:0/task:0/device:CPU:0` | Development, testing |
| `RemoteConfig` | Network hosts from hostmap | `/job:tfe/replica:0/task:{index}/device:CPU:0` | Production deployment |

The `LocalConfig` supports automatic player discovery for development convenience, while `RemoteConfig` requires explicit host mapping for production security.

Sources: [tf_encrypted/config.py:115-124](), [tf_encrypted/config.py:170-181]()

## Component Integration

The three architectural layers integrate through well-defined interfaces that allow for flexible composition:

```mermaid
graph TD
    subgraph "Application Layer"
        UserCode["User Code<br/>tfe.function decorated"]
        KerasAPI["tfe.keras API<br/>High-level interface"]
    end
    
    subgraph "Protocol Coordination Layer"
        GlobalState["Global Protocol State<br/>__protocol__, set_protocol()"]
        ProtocolMethods["Protocol Methods<br/>add(), mul(), conv2d()"]
        FunctionDecorator["@tfe.function<br/>Graph compilation"]
    end
    
    subgraph "Execution Layer"
        TensorOps["Tensor Operations<br/>Factory-created tensors"]
        ConfigPlayers["Configuration Players<br/>LocalConfig/RemoteConfig"]
        TFGraphs["TensorFlow Graphs<br/>Compiled operations"]
    end
    
    UserCode --> GlobalState
    KerasAPI --> ProtocolMethods
    
    GlobalState --> ProtocolMethods
    ProtocolMethods --> FunctionDecorator
    
    FunctionDecorator --> TensorOps
    ProtocolMethods --> ConfigPlayers
    TensorOps --> TFGraphs
    ConfigPlayers --> TFGraphs
```

Sources: [tf_encrypted/__init__.py:86-98](), [tf_encrypted/protocol/protocol.py:165-194](), [tf_encrypted/config.py:258-273]()

The architecture enables several key capabilities:

1. **Protocol Agnostic Programming**: Users write code against the global protocol interface, allowing easy switching between Pond, ABY3, and SecureNN
2. **Flexible Deployment**: The same code can run locally for development or distributed across networks for production
3. **Graph Compilation**: The `@tfe.function` decorator compiles secure computations into optimized TensorFlow graphs
4. **Resource Management**: Configuration objects manage the lifecycle of distributed TensorFlow servers and device placement

This layered architecture provides both flexibility for development and optimization for production deployment of secure multi-party computations.

---

