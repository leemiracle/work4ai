<!-- source: DeepWiki mcp.deepwiki.com · repo ainfosec/FISSURE · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Archive/TPMS_Good_315_1MSps_padding.iq](Archive/TPMS_Good_315_1MSps_padding.iq)
- [CHANGELOG.md](CHANGELOG.md)
- [Installer/installer](Installer/installer)
- [Logs/event.log](Logs/event.log)
- [README.md](README.md)
- [UI/FissureDashboard.ui](UI/FissureDashboard.ui)
- [UI/dashboard.ui](UI/dashboard.ui)
- [UI/options.ui](UI/options.ui)
- [YAML/User Configs/default.yaml](YAML/User Configs/default.yaml)
- [YAML/fissure_config.yaml](YAML/fissure_config.yaml)
- [fissure/Dashboard/Frontend.py](fissure/Dashboard/Frontend.py)
- [fissure/Dashboard/Slots/MenuBarSlots.py](fissure/Dashboard/Slots/MenuBarSlots.py)
- [fissure/Dashboard/UI_Components/Qt5.py](fissure/Dashboard/UI_Components/Qt5.py)
- [fissure/Sensor_Node/SensorNode.py](fissure/Sensor_Node/SensorNode.py)
- [fissure/callbacks/DashboardCallbacks.py](fissure/callbacks/DashboardCallbacks.py)
- [fissure/callbacks/HiprFisrCallbacks.py](fissure/callbacks/HiprFisrCallbacks.py)
- [fissure/utils/alert_sender.py](fissure/utils/alert_sender.py)

</details>



FISSURE (Frequency Independent SDR-based Signal Understanding and Reverse Engineering) is an open-source framework designed for RF signal analysis, detection, classification, protocol discovery, attack execution, and reverse engineering. This page provides a high-level overview of FISSURE's architecture, core components, and their interactions. For more detailed information about specific components like Target Signal Identification, see [Target Signal Identification](#4.1), or for Protocol Discovery, see [Protocol Discovery](#4.2).

## System Architecture

FISSURE implements a distributed architecture with clear separation between the user interface (Dashboard), server component (HiprFisr), and hardware interfacing components (Sensor Nodes). This design enables flexible deployments ranging from a single workstation setup to distributed networks with remote sensors.

### High-Level Component Architecture

```mermaid
graph TD
    User[User] -->|"interacts with"| Dashboard["Dashboard (fissure/Dashboard/__main__.py)"]
    
    Dashboard <-->|"ZMQ/IPC"| HiprFisr["HiprFisr Server"]
    
    HiprFisr <-->|"ZMQ"| PD["Protocol Discovery (PD)"]
    HiprFisr <-->|"ZMQ"| TSI["Target Signal Identifier (TSI)"]
    
    HiprFisr <-->|"ZMQ/IPC/TCP/Meshtastic"| SensorNode1["SensorNode (id: 1)"]
    HiprFisr <-->|"ZMQ/TCP/Meshtastic"| SensorNode2["SensorNode (id: 2-5)"]
    
    SensorNode1 <-->|"Controls"| Hardware1["SDR Hardware"]
    SensorNode2 <-->|"Controls"| Hardware2["SDR Hardware"]
    
    Database[(PostgreSQL Database)] <--> HiprFisr
    Database <--> Dashboard
    
    TAK["TAK Server"] <--> HiprFisr
    
    style Dashboard fill:#f9f,stroke:#333,stroke-width:2px
    style HiprFisr fill:#f9f,stroke:#333,stroke-width:2px
    style SensorNode1 fill:#f9f,stroke:#333,stroke-width:2px
    style SensorNode2 fill:#f9f,stroke:#333,stroke-width:2px
```

Sources: [README.md](), [fissure/Dashboard/Frontend.py](), [fissure/callbacks/HiprFisrCallbacks.py](), [fissure/Sensor_Node/SensorNode.py]()

## Core Components

### Dashboard

The Dashboard is the primary user interface for FISSURE, implemented as a PyQt5 application. It manages user interactions, displays results, and communicates with the HiprFisr server.

```mermaid
graph TD
    Dashboard["Dashboard Class (fissure/Dashboard/Frontend.py)"] -->|"creates"| DashboardBackend["DashboardBackend Class"]
    Dashboard -->|"initializes"| TabWidgets["Specialized Tab Widgets"]
    Dashboard -->|"manages"| Signals["DashboardSignals"]
    
    TabWidgets --> TSITab["TSI Tab"]
    TabWidgets --> PDTab["Protocol Discovery Tab"]
    TabWidgets --> AttackTab["Attack Tab"]
    TabWidgets --> IQTab["IQ Data Tab"]
    TabWidgets --> ArchiveTab["Archive Tab"]
    TabWidgets --> SensorNodesTab["Sensor Nodes Tab"]
    TabWidgets --> LibraryTab["Library Tab"]
    
    Dashboard -->|"uses"| Slots["DashboardSlots"]
    Slots --> TSITabSlots["TSITabSlots"]
    Slots --> PDTabSlots["PDTabSlots"]
    Slots --> AttackTabSlots["AttackTabSlots"]
    Slots --> StatusBarSlots["StatusBarSlots"]
    
    StatusBarSlots -->|"startLocalSession()"| HiprFisr["HiprFisr Server"]
```

Sources: [fissure/Dashboard/Frontend.py](), [UI/dashboard.ui](), [UI/FissureDashboard.ui](), [fissure/Dashboard/Slots]()

The Dashboard initializes with a modular architecture, where each tab provides specialized functionality. The `Frontend.py` file establishes the Dashboard class that creates the user interface and initializes the backend components. The Dashboard connects to the HiprFisr server through a ZeroMQ socket managed by the `DashboardBackend` class.

### Dashboard Tab Structure

Each tab in the Dashboard UI provides specialized functionality:

| Tab Name | Purpose | Primary Files |
|----------|---------|---------------|
| TSI (Target Signal Identification) | Signal detection, isolation, feature extraction | [fissure/Dashboard/Slots/TSITabSlots.py]() |
| Protocol Discovery | Protocol analysis, demodulation, bit extraction | [fissure/Dashboard/Slots/PDTabSlots.py]() |
| Attack | Attack execution, packet crafting, multi-stage attacks | [fissure/Dashboard/Slots/AttackTabSlots.py]() |
| IQ Data | Recording, playback, and manipulation of IQ samples | [fissure/Dashboard/Slots/IQDataTabSlots.py]() |
| Archive | Signal file management and playback | [fissure/Dashboard/Slots/ArchiveTabSlots.py]() |
| Sensor Nodes | Configuration and management of sensor nodes | [fissure/Dashboard/Slots/SensorNodesTabSlots.py]() |
| Library | Database management for protocols, attacks, etc. | [fissure/Dashboard/Slots/LibraryTabSlots.py]() |

Sources: [fissure/Dashboard/Frontend.py:__init2__](), [UI/dashboard.ui]()

### HiprFisr Server

The HiprFisr server acts as the central communication hub for FISSURE, managing connections between the Dashboard, Protocol Discovery, Target Signal Identification, and Sensor Nodes components.

```mermaid
graph TD
    HiprFisr["HiprFisr Server"] <-->|"ZMQ Socket"| Dashboard["Dashboard"]
    HiprFisr <-->|"ZMQ Socket"| PD["Protocol Discovery"]
    HiprFisr <-->|"ZMQ Socket"| TSI["Target Signal Identification"]
    HiprFisr <-->|"ZMQ/TCP/Meshtastic"| SensorNodes["Sensor Nodes"]
    
    HiprFisr -->|"registers"| Callbacks["Callback Functions"]
    
    Callbacks --> RetrieveDatabaseCache["retrieveDatabaseCache()"]
    Callbacks --> AddToLibrary["addToLibrary()"]
    Callbacks --> RemoveFromLibrary["removeFromLibrary()"]
    Callbacks --> EnableDisableListener["enableDisableListener()"]
    Callbacks --> SendAlert["alertReturn()"]
    
    HiprFisr -->|"manages"| AlertListeners["Alert Listeners"]
    AlertListeners --> MeshtasticListener["MeshtasticListener"]
    AlertListeners --> ZMQSubscriberListener["ZMQSubscriberListener"]
    AlertListeners --> FilesystemListener["FilesystemListener"]
    AlertListeners --> WebsitePollerListener["WebsitePollerListener"]
```

Sources: [fissure/callbacks/HiprFisrCallbacks.py](), [YAML/fissure_config.yaml](), [YAML/User Configs/default.yaml]()

Key HiprFisr callbacks include:
- `retrieveDatabaseCache()`: Retrieves cached data from the PostgreSQL database
- `addToLibrary()`: Adds new data to the database (protocols, packet types, etc.)
- `removeFromLibrary()`: Removes data from the database
- `enableDisableListener()`: Manages alert listeners
- `takPlot()`: Sends plot data to the TAK server
- `alertReturn()`: Processes and forwards alerts from sensor nodes

### Sensor Nodes

Sensor Nodes interface with radio hardware to capture and analyze RF signals. The `SensorNode` class in `SensorNode.py` provides core functionality for hardware control and signal processing.

```mermaid
graph TD
    SensorNode["SensorNode Class (SensorNode.py)"] -->|"initialize_comms()"| Connection["Network Connection"]
    Connection --> IPConnection["IP (ZMQ Socket)"]
    Connection --> MeshtasticConnection["Meshtastic (Serial)"]
    
    SensorNode -->|"runs"| FlowGraphs["GNU Radio Flow Graphs"]
    SensorNode -->|"executes"| Scripts["Python Attack Scripts"]
    
    SensorNode -->|"creates"| AlertSender["alertSender Class"]
    AlertSender -->|"sends"| AlertMessages["alert messages"]
    AlertSender -->|"sends"| TAKPlots["TAK plot messages"]
    AlertSender -->|"sends"| ExploitReports["exploit reports"]
    
    SensorNode -->|"manages"| Heartbeat["heartbeat_loop()"]
    SensorNode -->|"manages"| GPS["GPSManager"]
    
    SensorNode -->|"supports"| Autorun["autorunPlaylistStart()"]
```

Sources: [fissure/Sensor_Node/SensorNode.py](), [fissure/utils/alert_sender.py](), [YAML/User Configs/default.yaml]()

The `SensorNode` class initializes communications with the HiprFisr server via `initialize_comms()` and can use either high-bandwidth IP connections or low-bandwidth Meshtastic connections for remote operation. It executes GNU Radio flowgraphs for signal processing and Python scripts for attacks, sending alerts back to the HiprFisr server using the `alertSender` class.

### Communication Architecture

FISSURE uses ZeroMQ (ZMQ) for messaging between components, with support for different network types including IP, IPC, and Meshtastic.

```mermaid
graph TD
    subgraph "Messaging System"
        MessageTypes["Message Types (fissure.comms)"]
        MessageTypes --> Commands["COMMANDS"]
        MessageTypes --> Status["STATUS"]
        MessageTypes --> Heartbeat["HEARTBEAT"]
        
        MessageFields["Message Fields"]
        MessageFields --> Identifier["IDENTIFIER"]
        MessageFields --> MessageName["MESSAGE_NAME"]
        MessageFields --> Parameters["PARAMETERS"]
    end
    
    subgraph "Frontend to Backend Communication"
        DashboardSocket["Dashboard Socket"] <-->|"ZMQ DEALER/ROUTER"| HiprFisrSocket["HiprFisr Socket"]
        HiprFisrSocket <-->|"ZMQ DEALER/ROUTER"| PDSocket["Protocol Discovery Socket"]
        HiprFisrSocket <-->|"ZMQ DEALER/ROUTER"| TSISocket["TSI Socket"]
    end
    
    subgraph "Backend to Sensor Node Communication"
        HiprFisrSocket <-->|"ZMQ/IPC (local)"| LocalSensorNode["Local Sensor Node"]
        HiprFisrSocket <-->|"ZMQ/TCP (remote)"| RemoteSensorNode["Remote Sensor Node (IP)"]
        HiprFisrSocket <-->|"Meshtastic"| MeshtasticSensorNode["Remote Sensor Node (Meshtastic)"]
    end
    
    subgraph "Low Throughput Communication"
        MeshtasticSensorNode -->|"alertReturnLT()"| LTCallbacks["Low Throughput Callbacks"]
        MeshtasticSensorNode -->|"takPlotLT()"| LTCallbacks
        MeshtasticSensorNode -->|"exploitLT()"| LTCallbacks
    end
```

Sources: [fissure/comms/__init__.py](), [fissure/callbacks/HiprFisrCallbacks.py](), [fissure/Dashboard/Frontend.py](), [fissure/Sensor_Node/SensorNode.py]()

The communication system uses structured messages with fields for `IDENTIFIER`, `MESSAGE_NAME`, and `PARAMETERS`. For low-bandwidth connections like Meshtastic, special low-throughput (LT) callbacks are used that compress messages.

### Database Integration

FISSURE uses a PostgreSQL database to store protocol information, attack templates, and signal characteristics:

```mermaid
graph TD
    Database[(PostgreSQL Database)] --> Tables["Database Tables"]
    
    Tables --> Protocols["protocols"]
    Tables --> PacketTypes["packet_types"]
    Tables --> Fields["fields"]
    Tables --> ModulationTypes["modulation_types"]
    Tables --> SOI["signals_of_interest"]
    Tables --> Attacks["attacks"]
    Tables --> DemodulationFlowGraphs["demodulation_flow_graphs"]
    
    HiprFisr["HiprFisr Server"] -->|"retrieveDatabaseCache()"| Database
    HiprFisr -->|"addToLibrary()"| Database
    HiprFisr -->|"removeFromLibrary()"| Database
    
    Dashboard["Dashboard"] -->|"caches"| DatabaseCache["Database Cache"]
```

Sources: [fissure/callbacks/HiprFisrCallbacks.py](), [YAML/fissure_config.yaml]()

## Deployment Models

FISSURE supports multiple deployment models to accommodate various operational needs:

```mermaid
graph TD
    subgraph "Deployment Models"
        Standalone["Standalone Workstation"]
        Distributed["Distributed Sensor Network"]
        Remote["Remote Sensor Operation"]
    end
    
    Standalone -->|"Dashboard + Local SensorNode"| LocalSetup["Local Setup"]
    Distributed -->|"Dashboard + Remote SensorNodes"| NetworkedSetup["Networked Setup"]
    Remote -->|"Dashboard + Meshtastic SensorNode"| MeshtasticSetup["Low Bandwidth Setup"]
    
    LocalSetup -->|"auto_connect_hiprfisr: true"| Config1["fissure_config.yaml settings"]
    NetworkedSetup -->|"ip_address: 192.168.x.x"| Config2["sensor node config"]
    MeshtasticSetup -->|"network_type: Meshtastic"| Config3["sensor node config"]
```

Sources: [README.md](), [fissure/Sensor_Node/SensorNode.py](), [YAML/User Configs/default.yaml]()

The flexible deployment architecture in FISSURE allows it to be used in various scenarios:
- **Standalone**: All components run on a single workstation
- **Distributed**: Central Dashboard with multiple IP-connected Sensor Nodes
- **Remote**: Central Dashboard with Meshtastic-connected Sensor Nodes for low-bandwidth communication

## Key Features

### Target Signal Identification (TSI)

The TSI component provides capabilities for detecting, isolating, and analyzing RF signals:

```mermaid
graph TD
    TSI["TSI Tab (__init_TSI__())"] --> Detector["Signal Detector"]
    TSI --> Conditioner["Signal Conditioner"]
    TSI --> FeatureExtractor["Feature Extractor"]
    TSI --> Classifier["Signal Classifier"]
    TSI --> SOIAggregator["SOI Aggregator"]
    
    Detector -->|"Finds signals"| DetectionResults["Detection Results Table"]
    Conditioner -->|"Isolates signals"| IsolatedSignals["Isolated Signal Files"]
    FeatureExtractor -->|"Extracts features"| FeatureTable["Feature Table"]
    Classifier -->|"Identifies signals"| Classification["Classification Results"]
    
    Detector --> DetectorTypes["Detector Types"]
    DetectorTypes --> Wideband["Wideband Detector"]
    DetectorTypes --> Narrowband["Narrowband Detector"]
    DetectorTypes --> Simulator["Simulator"]
```

Sources: [fissure/Dashboard/Frontend.py:__init_TSI__](), [fissure/callbacks/DashboardCallbacks.py](), [UI/dashboard.ui]()

### Protocol Discovery (PD)

The Protocol Discovery component enables analysis and understanding of communication protocols:

```mermaid
graph TD
    PD["PD Tab (__init_PD__())"] --> Demodulation["Demodulation Tab"]
    PD --> Status["Status Tab"]
    PD --> FlowGraphs["Flow Graphs Tab"]
    PD --> Sniffer["Sniffer Tab"]
    
    Demodulation -->|"Selects protocol"| Protocol["Protocol Selection"]
    Demodulation -->|"Demodulates signal"| Bits["Bit Stream"]
    Status -->|"Monitors"| FlowGraphStatus["Flow Graph Status"]
    FlowGraphs -->|"Configures"| GNURadioFlowGraphs["GNU Radio Flow Graphs"]
    Sniffer -->|"Captures packets"| PacketCapture["Wireshark Integration"]
```

Sources: [fissure/Dashboard/Frontend.py:__init_PD__](), [fissure/callbacks/DashboardCallbacks.py](), [UI/dashboard.ui]()

### Attack Execution

FISSURE provides capabilities for executing attacks against wireless systems:

```mermaid
graph TD
    Attack["Attack Tab (__init_Attack__())"] --> SingleStage["Single-Stage Tab"]
    Attack --> MultiStage["Multi-Stage Tab"]
    Attack --> Fuzzing["Fuzzing Tab"]
    Attack --> PacketCrafter["Packet Crafter Tab"]
    
    SingleStage -->|"Executes flow graph"| RadioAttack["Radio Transmission Attack"]
    MultiStage -->|"Sequences attacks"| AttackChain["Attack Chain"]
    Fuzzing -->|"Varies parameters"| ParameterFuzzing["Parameter Fuzzing"]
    PacketCrafter -->|"Creates packets"| CustomPackets["Custom Protocol Packets"]
    
    AttackExecution["Attack Execution"] --> TriggerSystem["Trigger System"]
    TriggerSystem --> TimeTrigger["Time-based Trigger"]
    TriggerSystem --> EventTrigger["Event-based Trigger"]
    TriggerSystem --> SignalTrigger["Signal-based Trigger"]
```

Sources: [fissure/Dashboard/Frontend.py:__init_Attack__](), [fissure/callbacks/DashboardCallbacks.py](), [UI/dashboard.ui]()

## Alert System

FISSURE includes a sophisticated alert system that allows Sensor Nodes to report events, detection results, and exploit information:

```mermaid
graph TD
    SensorNode["SensorNode Class"] -->|"creates"| AlertSender["alertSender Class"]
    
    AlertSender -->|"alert message type"| AlertMessages["Alert Messages"]
    AlertSender -->|"tak message type"| TAKPlots["TAK Plot Messages"]
    AlertSender -->|"exploit message type"| ExploitReports["Exploit Reports"]
    
    HiprFisr["HiprFisr Server"] -->|"creates"| Listeners["Alert Listeners"]
    
    Listeners --> MeshtasticListener["MeshtasticListener"]
    Listeners --> FilesystemListener["FilesystemListener"]
    Listeners --> ZMQSubscriberListener["ZMQSubscriberListener"]
    Listeners --> WebsitePollerListener["WebsitePollerListener"]
    Listeners --> SerialPortListener["SerialPortListener"]
    Listeners --> TCPUDPListener["TCPUDPListener"]
    Listeners --> MQTTListener["MQTTListener"]
    
    AlertMessages -->|"processed by"| AlertReturn["alertReturn() callback"]
    TAKPlots -->|"processed by"| TAKPlot["takPlot() callback"]
    ExploitReports -->|"processed by"| Exploit["exploit() callback"]
```

Sources: [fissure/utils/alert_sender.py](), [fissure/callbacks/HiprFisrCallbacks.py](), [fissure/callbacks/DashboardCallbacks.py]()

## Configuration System

FISSURE uses YAML configuration files to store settings for the Dashboard, HiprFisr, and Sensor Nodes:

| Configuration File | Purpose | Key Settings |
|-------------------|---------|--------------|
| fissure_config.yaml | Main configuration | `auto_connect_hiprfisr`, `heartbeat_interval`, ports, logging levels |
| default.yaml (Dashboard) | User configuration | Color scheme, automation mode, sensor node configs |
| default.yaml (Sensor Node) | Sensor node configuration | `network_type`, `ip_address`, `local_remote`, GPS settings |

Sources: [YAML/fissure_config.yaml](), [YAML/User Configs/default.yaml](), [fissure/Sensor_Node/Sensor_Node_Config/default.yaml]()

## Conclusion

FISSURE provides a comprehensive framework for RF signal analysis, protocol discovery, and wireless system exploitation. Its modular architecture, flexible deployment options, and rich feature set make it a powerful tool for security research, signal intelligence, and RF reverse engineering. For more detailed information about components, refer to the specialized pages in this wiki such as [Key Features and Capabilities](#1.1), [Communication Architecture](#2.1), or [Database Integration](#2.2).

---

