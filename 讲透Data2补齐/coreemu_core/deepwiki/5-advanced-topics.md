<!-- source: DeepWiki mcp.deepwiki.com · repo coreemu/core · page 5 Advanced Topics · fetched 2026-11-22 -->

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

