<!-- source: DeepWiki mcp.deepwiki.com · repo ainfosec/FISSURE · page 2 System Architecture · fetched 2026-11-16 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fissure/Dashboard/Slots/ArchiveTabSlots.py](fissure/Dashboard/Slots/ArchiveTabSlots.py)
- [fissure/Sensor_Node/SensorNode.py](fissure/Sensor_Node/SensorNode.py)
- [fissure/Sensor_Node/Sensor_Node_Config/default.yaml](fissure/Sensor_Node/Sensor_Node_Config/default.yaml)
- [fissure/Server/HiprFisr.py](fissure/Server/HiprFisr.py)
- [fissure/callbacks/DashboardCallbacks.py](fissure/callbacks/DashboardCallbacks.py)
- [fissure/callbacks/DashboardCallbacksLT.py](fissure/callbacks/DashboardCallbacksLT.py)
- [fissure/callbacks/HiprFisrCallbacks.py](fissure/callbacks/HiprFisrCallbacks.py)
- [fissure/callbacks/HiprFisrCallbacksLT.py](fissure/callbacks/HiprFisrCallbacksLT.py)
- [fissure/comms/FissureMeshtasticNode.py](fissure/comms/FissureMeshtasticNode.py)
- [fissure/utils/alert_sender.py](fissure/utils/alert_sender.py)

</details>



This document provides a technical overview of FISSURE's system architecture, explaining how the major components interact to provide RF signal understanding and reverse engineering capabilities. For installation instructions, see [Installation and Setup](#3), and for hardware requirements, see [Hardware Requirements](#3.1).

## 1. Architectural Overview

FISSURE employs a distributed architecture with a clear separation of concerns between components. The system is designed to support both local and remote operation, providing flexibility for various deployment scenarios.

```mermaid
graph TD
    subgraph "Frontend"
        Dashboard["Dashboard UI"]
    end

    subgraph "Backend Components"
        HiprFisr["HiprFisr Server"]
        PD["Protocol Discovery"]
        TSI["Target Signal Identifier"]
    end

    subgraph "Hardware Interface"
        SN1["Sensor Node 1"]
        SN2["Sensor Node 2"]
        SNN["Sensor Node N..."]
    end

    subgraph "Hardware"
        SD1["SDR Device"]
        SD2["SDR Device"]
        SDN["SDR Device"]
    end

    Dashboard <--"ZMQ PAIR"--> HiprFisr
    HiprFisr <--"ZMQ ROUTER/DEALER"--> PD
    HiprFisr <--"ZMQ ROUTER/DEALER"--> TSI
    HiprFisr <--"ZMQ/Meshtastic"--> SN1
    HiprFisr <--"ZMQ/Meshtastic"--> SN2
    HiprFisr <--"ZMQ/Meshtastic"--> SNN

    SN1 --- SD1
    SN2 --- SD2
    SNN --- SDN

    DB[(Database)] --- HiprFisr
    DB --- Dashboard
    
    TAK["TAK Server"] --- HiprFisr
```

The architecture consists of:

1. **Dashboard UI**: The frontend user interface, providing controls and visualizations.
2. **HiprFisr Server**: The central component coordinating all system activities.
3. **Protocol Discovery (PD)**: Analysis component for identifying and examining RF protocols.
4. **Target Signal Identifier (TSI)**: Component for detecting and characterizing RF signals.
5. **Sensor Nodes**: Interface to physical SDR hardware, which can be local or remote.
6. **Database**: Stores protocol information, device configurations, and attack templates.
7. **TAK Server**: Integration with Tactical Assault Kit for geographical visualization.

Sources:
- [fissure/Server/HiprFisr.py:100-106]()
- [fissure/callbacks/HiprFisrCallbacks.py:36-42]()
- [fissure/Sensor_Node/SensorNode.py:144-162]()

## 2. Component Relationships

The FISSURE architecture is based on a message-passing system that enables asynchronous communication between all components. The HiprFisr server acts as the central hub, facilitating communication between the Dashboard, processing components (PD/TSI), and Sensor Nodes.

```mermaid
sequenceDiagram
    participant Dashboard
    participant HiprFisr
    participant PD as Protocol Discovery
    participant TSI as Target Signal Identifier
    participant SensorNode
    participant Hardware

    Note over Dashboard,Hardware: System Initialization
    Dashboard->>HiprFisr: Connect
    HiprFisr->>PD: Initialize
    HiprFisr->>TSI: Initialize
    Dashboard->>HiprFisr: Configure Sensor Node
    HiprFisr->>SensorNode: Connect
    SensorNode->>Hardware: Configure

    Note over Dashboard,Hardware: Heartbeat Mechanism
    loop Every heartbeat_interval
        HiprFisr->>Dashboard: Heartbeat
        HiprFisr->>PD: Heartbeat
        HiprFisr->>TSI: Heartbeat
        HiprFisr->>SensorNode: Heartbeat
        SensorNode->>HiprFisr: Heartbeat
    end

    Note over Dashboard,Hardware: Typical Operation Flow
    Dashboard->>HiprFisr: Command (e.g., startTSI_Detector)
    HiprFisr->>TSI: Forward Command
    TSI->>HiprFisr: Result
    HiprFisr->>Dashboard: Forward Result
```

Sources:
- [fissure/Server/HiprFisr.py:290-312]()
- [fissure/Server/HiprFisr.py:329-342]()
- [fissure/Sensor_Node/SensorNode.py:329-349]()

## 3. Communication Architecture

FISSURE's components communicate using various messaging patterns implemented through ZeroMQ (ZMQ) and custom protocols for remote connections.

### 3.1 Message Types and Channels

The system uses distinct message types for different purposes:

```mermaid
graph LR
    subgraph "Message Types"
        CMDS["COMMANDS"]
        STATUS["STATUS"]
        HB["HEARTBEATS"]
    end

    subgraph "Transport Protocols"
        ZMQ["ZeroMQ"]
        MT["Meshtastic"]
        IPC["IPC"]
        TCP["TCP"]
    end

    CMDS --- ZMQ
    STATUS --- ZMQ
    HB --- ZMQ
    
    ZMQ --- IPC
    ZMQ --- TCP
    TCP --- MT
```

Messages generally include:
- **Identifier**: Component identifier (e.g., "hiprfisr", "pd", "tsi", "sensor node")
- **Message Name**: Function to execute (e.g., "startTSI_Detector", "flowGraphFinished")
- **Parameters**: Data needed for the operation

### 3.2 Socket Configurations

Each component establishes connections with specific socket types:

| Component | Socket Type with HiprFisr | Purpose |
|-----------|---------------------------|---------|
| Dashboard | PAIR | User interface communication |
| PD | ROUTER/DEALER | Protocol analysis operations |
| TSI | ROUTER/DEALER | Signal detection operations |
| Sensor Nodes | PAIR or Meshtastic | Hardware interface communication |

Sources:
- [fissure/Server/HiprFisr.py:205-224]()
- [fissure/Sensor_Node/SensorNode.py:261-288]()
- [fissure/comms/FissureMeshtasticNode.py:21-62]()

## 4. Component Details

### 4.1 HiprFisr Server

The HiprFisr server is the central component that coordinates all system activities. It maintains connections to all other components and routes messages between them.

Key responsibilities include:
- Managing connections to all components
- Routing messages between components
- Maintaining heartbeat monitoring for all components
- Managing the database connection
- Starting and coordinating TAK server integration

```mermaid
classDiagram
    class HiprFisr {
        +identifier: str
        +logger: Logger
        +ip_address: str
        +dashboard_socket: Server
        +backend_router: Server
        +sensor_nodes: List[SensorNode]
        +heartbeats: Dict
        +callbacks: Dict
        +initialize_comms()
        +initialize_sensor_nodes()
        +register_callbacks()
        +heartbeat_loop()
        +begin()
        +connect_components()
        +read_messages()
    }
    
    class SensorNode {
        +listener: Listener
        +connected: bool
        +UUID: str
        +last_heartbeat: float
        +terminated: bool
        +close()
    }
    
    HiprFisr "1" --> "*" SensorNode : contains
```

Sources:
- [fissure/Server/HiprFisr.py:100-204]()
- [fissure/Server/HiprFisr.py:46-98]()

### 4.2 Sensor Node

The Sensor Node component interfaces with physical SDR hardware. It can operate locally (on the same machine as other components) or remotely (on a separate machine).

```mermaid
classDiagram
    class SensorNode {
        +identifier: str
        +logger: Logger
        +hiprfisr_socket: Server
        +settings_dict: Dict
        +network_type: str
        +callbacks: Dict
        +initialize_comms()
        +register_callbacks()
        +shutdown_comms()
        +heartbeat_loop()
        +begin()
        +read_hiprfisr_messages()
        +runPythonScriptThread()
        +flowGraphStarted()
        +flowGraphFinished()
    }
    
    class Alert_Sender {
        +proc: Process
        +logger: Logger
        +cmd: str
        +identifier: str
        +hiprfisr_socket: Server
        +gps_position: Dict
        +stop()
    }
    
    SensorNode "1" --> "*" Alert_Sender : manages
```

Sensor Nodes can be connected via:
- **IP-based connections**: For local or networked operation
- **Meshtastic**: For remote RF mesh network operation
- **Serial**: For direct device connections

Sources:
- [fissure/Sensor_Node/SensorNode.py:144-288]()
- [fissure/Sensor_Node/SensorNode.py:351-394]()
- [fissure/utils/alert_sender.py:212-296]()

### 4.3 Callback System

FISSURE extensively uses a callback mechanism to handle message processing and command execution across components. Callbacks are registered during initialization and executed when matching messages are received.

```mermaid
graph TD
    subgraph "Message Flow"
        A["Incoming Message"] --> B["Message Parsing"]
        B --> C["Callback Lookup"]
        C --> D["Callback Execution"]
        D --> E["Result Processing"]
    end
    
    subgraph "Callback Registration"
        F["Component Initialization"] --> G["Load Callback Modules"]
        G --> H["Register Callback Functions"]
        H --> I["Store in Callbacks Dictionary"]
    end
```

Example callback flow:
1. Dashboard sends "startTSI_Detector" command to HiprFisr
2. HiprFisr finds the "startTSI_Detector" callback and executes it
3. The callback forwards the command to TSI
4. TSI executes the operation and returns results
5. Results flow back to Dashboard via HiprFisr

Sources:
- [fissure/Server/HiprFisr.py:261-272]()
- [fissure/Sensor_Node/SensorNode.py:290-301]()
- [fissure/callbacks/HiprFisrCallbacks.py:704-756]()

## 5. Heartbeat and Health Monitoring

FISSURE implements a heartbeat mechanism to monitor the health of all components. Each component sends periodic heartbeat messages, and components track the timestamps of received heartbeats to detect failures.

```mermaid
graph TD
    subgraph "Heartbeat Flow"
        A["Component A"] -->|"Send Heartbeat"| B["Component B"]
        B -->|"Send Heartbeat"| A
        
        C["Current Time"] -->|"Compare With"| D["Last Heartbeat Time"]
        D -->|"If Difference > Threshold"| E["Mark Component as Disconnected"]
        D -->|"If Difference <= Threshold"| F["Mark Component as Connected"]
    end
```

The heartbeat system enables:
- Automatic detection of component failures
- Status updates in the Dashboard UI
- Graceful handling of component disconnections

Sources:
- [fissure/Server/HiprFisr.py:290-312]()
- [fissure/Sensor_Node/SensorNode.py:329-349]()
- [fissure/callbacks/DashboardCallbacks.py:245-308]()

## 6. Sensor Node Configuration

Sensor Nodes can be configured in multiple ways to support various deployment scenarios:

```mermaid
graph TD
    subgraph "Sensor Node Configuration"
        A["Network Type"] -->|"IP-based"| B["Local/Remote over IP"]
        A -->|"Meshtastic"| C["Mesh Network Connection"]
        
        D["Hardware Type"] --> E["SDR Selection"]
        E --> F["Hardware Configuration"]
        
        G["GPS Configuration"] --> H["Position Tracking"]
        H --> I["TAK Integration"]
        
        J["Autorun Configuration"] --> K["Automatic Execution"]
    end
```

Configuration settings are stored in YAML files and include:
- Network settings (IP address, port, connection type)
- Hardware settings
- GPS configuration
- Logging settings
- Autorun settings

Sources:
- [fissure/Sensor_Node/Sensor_Node_Config/default.yaml:1-43]()
- [fissure/Sensor_Node/SensorNode.py:161-193]()
- [fissure/callbacks/HiprFisrCallbacks.py:857-902]()

## 7. Alert and Notification System

FISSURE implements an alert system that allows Sensor Nodes to send notifications to the Dashboard through HiprFisr. This is particularly useful for remote deployments.

```mermaid
sequenceDiagram
    participant SN as Sensor Node
    participant AS as Alert Sender
    participant HF as HiprFisr
    participant DB as Dashboard
    
    Note over SN,AS: Alert triggered (e.g., detected signal)
    SN->>AS: Create alert sender with command
    AS->>AS: Execute command and monitor output
    AS->>HF: Send alertReturn message
    HF->>DB: Forward alertReturn message
    DB->>DB: Display alert in UI
```

The alert system supports:
- Text alerts for operator notification
- GPS position updates for TAK integration
- Exploit notifications for identified vulnerabilities

Sources:
- [fissure/utils/alert_sender.py:16-211]()
- [fissure/callbacks/DashboardCallbacksLT.py:161-254]()
- [fissure/callbacks/HiprFisrCallbacks.py:291-328]()

## 8. Integration with External Systems

FISSURE integrates with external systems to extend its capabilities:

### 8.1 TAK (Tactical Assault Kit) Integration

```mermaid
graph TD
    SN["Sensor Node"] -->|"GPS Updates"| HF["HiprFisr"]
    HF -->|"CoT Messages"| TAK["TAK Server"]
    
    TAK -->|"Geographical Display"| TAK_Client["TAK Clients"]
```

### 8.2 Database Integration

```mermaid
graph TD
    subgraph "Database Components"
        DB[(Database)] 
        
        PT["Protocol Table"]
        MT["Modulation Types"]
        AT["Attack Templates"]
        DT["Demodulation Flows"]
        SOI["SOI Records"]
    end
    
    DB --- PT
    DB --- MT
    DB --- AT
    DB --- DT
    DB --- SOI
    
    HF["HiprFisr"] <-->|"Query/Update"| DB
    Dashboard <-->|"Query/Display"| DB
```

Sources:
- [fissure/Server/HiprFisr.py:183-184]()
- [fissure/callbacks/HiprFisrCallbacks.py:308-342]()
- [fissure/callbacks/HiprFisrCallbacksLT.py:307-361]()

## Conclusion

FISSURE's distributed architecture provides a flexible framework for RF signal understanding and reverse engineering. The system's modular design allows for deployment in various configurations, from a single workstation to distributed networks with remote sensors.

The communication infrastructure, based on ZMQ messaging and custom protocols, enables asynchronous operation between components. The callback system provides a flexible mechanism for command execution and event handling across the system.

This architecture supports FISSURE's key capabilities:
- Signal detection and identification
- Protocol discovery and analysis
- Attack execution against vulnerable wireless systems
- Remote sensor deployment and monitoring

---

