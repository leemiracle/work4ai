# Page: Overview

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

# Page: Key Features and Capabilities

# Key Features and Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Installer/installer](Installer/installer)
- [Logs/event.log](Logs/event.log)
- [README.md](README.md)
- [UI/dashboard.ui](UI/dashboard.ui)
- [YAML/fissure_config.yaml](YAML/fissure_config.yaml)
- [docs/RTD/_build/doctrees/environment.pickle](docs/RTD/_build/doctrees/environment.pickle)
- [docs/RTD/_build/doctrees/pages/operation.doctree](docs/RTD/_build/doctrees/pages/operation.doctree)
- [docs/RTD/_build/html/_sources/pages/operation.rst.txt](docs/RTD/_build/html/_sources/pages/operation.rst.txt)
- [docs/RTD/_build/html/pages/operation.html](docs/RTD/_build/html/pages/operation.html)
- [docs/RTD/_build/html/searchindex.js](docs/RTD/_build/html/searchindex.js)
- [docs/RTD/pages/operation.rst](docs/RTD/pages/operation.rst)

</details>



This document provides an overview of the core features and capabilities of the FISSURE framework. It focuses on the technical aspects of the system's functionality, highlighting how different components interact to enable RF signal detection, analysis, and exploitation. For detailed information about the system architecture, see [System Architecture](#2).

## System Architecture Overview

FISSURE follows a distributed architecture pattern that enables flexible deployment configurations, from a single workstation to distributed networks with remote sensors.

```mermaid
graph TD
    Dashboard["Dashboard UI"] <-->|"ZMQ/IPC"| HiprFisr["HiprFisr Server"]
    
    HiprFisr <-->|"ZMQ"| PD["Protocol Discovery"]
    HiprFisr <-->|"ZMQ"| TSI["Target Signal Identifier"]
    
    HiprFisr <-->|"ZMQ/TCP/Meshtastic"| SensorNodes["Sensor Nodes"]
    
    SensorNodes <-->|"Controls"| SDRHardware["SDR Hardware"]
    
    Database[(Database)] <--> HiprFisr
    Database <--> Dashboard
    
    subgraph "Dashboard Components"
        TSITab["TSI Tab"]
        PDTab["PD Tab"]
        AttackTab["Attack Tab"]
        IQTab["IQ Data Tab"]
        ArchiveTab["Archive Tab"]
        SensorNodesTab["Sensor Nodes Tab"]
        LibraryTab["Library Tab"]
    end
    
    Dashboard --- TSITab
    Dashboard --- PDTab
    Dashboard --- AttackTab
    Dashboard --- IQTab
    Dashboard --- ArchiveTab
    Dashboard --- SensorNodesTab
    Dashboard --- LibraryTab
```

Sources: CHANGELOG.md, README.md, UI/dashboard.ui

## Signal Detection and Analysis

FISSURE provides robust capabilities for detecting, identifying, and analyzing RF signals across the spectrum.

### Target Signal Identification (TSI)

The TSI component performs wideband spectrum scanning to detect signals of interest.

- **Detector/Sweep**: Conducts scheduled or on-demand spectrum scans using configurable search bands
- **Conditioner**: Processes raw signals through filtering, downsampling, and isolation techniques
- **Feature Extraction**: Extracts meaningful statistical features from signal data
- **Signal Classification**: Uses machine learning models to classify detected signals

```mermaid
flowchart LR
    A["Hardware\nSDR Device"] -->|"Raw IQ Data"| B["Detector/Sweep\nSpectrum Scanning"]
    B -->|"Signal Detections"| C["Conditioner\nSignal Processing"]
    C -->|"Processed Signals"| D["Feature Extractor\nStatistical Analysis"]
    D -->|"Feature Sets"| E["Classifier\nML Models"]
    E -->|"Classification Results"| F["FISSURE Library\nSignal Database"]
```

Sources: docs/RTD/pages/operation.rst, UI/dashboard.ui

### Protocol Discovery (PD)

Protocol Discovery provides tools to analyze signals and identify their underlying protocols.

| Feature | Description | Capability |
|---------|-------------|------------|
| Demodulation | Processes raw signals to extract digital data | Supports AM, FM, PSK, FSK and custom demodulators |
| Bit Slicing | Identifies bit patterns in demodulated data | Preamble detection, packet delineation |
| Data Viewer | Analyzes binary/hex data | Binary operations, pattern matching |
| Dissectors | Wireshark integration | Lua-based protocol dissectors |
| CRC Calculator | Calculates and verifies checksums | Finds polynomials from known CRCs |

Sources: docs/RTD/pages/operation.rst, README.md

## Signal Exploitation

FISSURE includes multiple methods for attacking and exploiting wireless systems.

### Attack Execution

```mermaid
flowchart TD
    A["Attack Tab"] --> B["Single-Stage\nAttacks"]
    A --> C["Multi-Stage\nAttacks"]
    A --> D["Packet Crafter"]
    A --> E["Fuzzing"]
    
    B --> F["WiFi Attacks"]
    B --> G["TPMS Attacks"]
    B --> H["Bluetooth Attacks"]
    
    E --> I["Field Fuzzing"]
    E --> J["Variable Fuzzing"]
    
    D --> K["Protocol Selection"]
    D --> L["Field Editing"]
    D --> M["CRC Calculation"]
    
    F --> N["WiFi Exploit Finder"]
    F --> O["D-Link DIR-815 Exploit"]
    F --> P["TP-Link Archer A7 Exploit"]
```

Sources: CHANGELOG.md, docs/RTD/pages/operation.rst

- **Single-Stage Attacks**: Execute attacks against specific protocols/targets
  - Configured with protocol, modulation type, and hardware parameters
  - Supports real-time variable adjustments during attack execution
  
- **Multi-Stage Attacks**: Chain multiple attacks in sequence
  - Configurable durations and ordering
  - Can repeat sequences or trigger based on conditions
  
- **Packet Crafting**: Create custom packets/payloads
  - Protocol-specific field editing
  - Automatic CRC calculation
  - Binary manipulation capabilities
  
- **Fuzzing**: Test target systems with generated variations
  - Field Fuzzing: Modifies specific protocol fields
  - Variable Fuzzing: Tests GNU Radio flow graph variables

Sources: docs/RTD/pages/operation.rst, README.md, CHANGELOG.md

## IQ Data Management

FISSURE provides comprehensive tools for handling IQ signal data files.

| Function | Description |
|----------|-------------|
| Record | Configure and record IQ data from SDR hardware |
| Playback | Transmit recorded IQ files |
| Inspection | Analyze and visualize signal properties |
| Manipulation | Crop, convert, append, normalize, and resample signals |
| Timeslot | Extract segments based on time criteria |
| OFDM | Process OFDM signal components |
| Signal Generation | Generate OOK signals with custom parameters |

Sources: docs/RTD/pages/operation.rst, CHANGELOG.md

## Hardware Integration

FISSURE supports a wide range of SDR hardware platforms with varying levels of integration:

- USRP (X3xx, B2xx, B20xmini, USRP2, N2xx, X410)
- HackRF
- RTL2832U
- 802.11 Adapters
- LimeSDR
- bladeRF, bladeRF 2.0 micro
- PlutoSDR
- SDRplay (RSPduo, RSPdx, RSPdx R2)

The framework includes a hardware abstraction layer that normalizes the differences between SDR platforms, allowing seamless operation across different hardware configurations.

```mermaid
flowchart LR
    A["Dashboard\nHardware Selection"] --> B["Sensor Node\nHardware Configuration"]
    B --> C["Hardware Abstraction Layer"]
    
    C --> D["USRP Devices"]
    C --> E["HackRF Devices"]
    C --> F["RTL-SDR Devices"]
    C --> G["LimeSDR Devices"]
    C --> H["bladeRF Devices"]
    C --> I["PlutoSDR Devices"]
    C --> J["SDRplay Devices"]
    
    D --> K["GNU Radio\nFlow Graphs"]
    E --> K
    F --> K
    G --> K
    H --> K
    I --> K
    J --> K
```

Sources: README.md, Installer/installer

## Remote Sensor Node Capabilities

FISSURE enables distributed sensor deployment through remote sensor node functionality.

- **Deployment Options**: Supports up to five connected sensor nodes
- **Network Types**: IP-based, Meshtastic, and Serial connections
- **Autorun Playlists**: Configure sensor nodes to execute predefined sequences of operations
- **Location Services**: GPS integration for geospatial tracking
- **TAK Integration**: Position reporting to Tactical Assault Kit (TAK) servers

Sources: CHANGELOG.md, README.md, YAML/fissure_config.yaml

## Automation and Triggers

FISSURE includes sophisticated automation capabilities through its trigger system.

- **Trigger Types**: Environmental, acoustic, RF-based, time-based, visual, filesystem, and network
- **Applications**: Can trigger autorun playlists, single/multi-stage attacks, and archive replay
- **Configuration**: Customizable trigger parameters and conditions

The trigger system enables autonomous operation based on various conditions, allowing unattended deployments and automated responses to detected events.

Sources: CHANGELOG.md, README.md

## Database and Library

FISSURE maintains a comprehensive database of protocols, attacks, signal information, and other resources.

- **PostgreSQL Database**: Stores protocol definitions, attack templates, and signal characteristics
- **Browse Functionality**: Search and retrieve items from the database
- **Gallery View**: Visual representation of signals and devices
- **Import/Export**: Add new items to the library or share configurations

The migration from YAML-based libraries to a PostgreSQL database allows more robust data management and sharing capabilities.

Sources: CHANGELOG.md, Installer/installer

## Communication Infrastructure

FISSURE employs a flexible messaging architecture based on ZeroMQ (ZMQ) for robust asynchronous communication.

- **IPC Communication**: Local components communicate via Inter-Process Communication
- **TCP/IP Networking**: Remote sensor nodes connect over standard network protocols
- **Meshtastic Integration**: Low-bandwidth mesh networking for remote sensor nodes
- **Message Types**: Command, data, heartbeat, and status messages
- **Event-Driven Architecture**: Components respond to messages rather than polling

Sources: CHANGELOG.md, README.md, YAML/fissure_config.yaml

## User Interface Components

The Dashboard UI is modular and organized into specialized tabs for different aspects of RF analysis and exploitation:

- **Automation Tab**: Configure automation settings and modes
- **TSI Tab**: Signal detection and classification
- **PD Tab**: Protocol discovery and analysis
- **Attack Tab**: Execute and manage attacks
- **IQ Data Tab**: Record, playback, and manipulate signal data
- **Archive Tab**: Access online repositories of signal data
- **Sensor Nodes Tab**: Configure and manage remote sensor nodes
- **Library Tab**: Browse and manage the signal and protocol database
- **Log Tab**: View system events and maintain session notes

The UI is designed with both beginners and advanced users in mind, providing intuitive workflows with visual aids while maintaining access to powerful features.

Sources: UI/dashboard.ui, docs/RTD/pages/operation.rst

## Plugin System

FISSURE includes a plugin architecture that allows extending its capabilities without modifying the core codebase.

- **Plugin Editor**: Create and modify plugins through the Library tab
- **Import/Export**: Share plugins with other FISSURE users
- **Password Protection**: Secure sensitive plugins with encryption
- **Custom Database Tables**: Plugins can extend the database schema

Sources: CHANGELOG.md

## Integration with Third-Party Tools

FISSURE acts as a hub for numerous third-party tools related to RF analysis and security testing:

- **Wireshark Integration**: Custom dissectors and packet analysis
- **IQEngine**: Signal data visualization and analysis
- **TAK Server**: Tactical mapping and position reporting
- **GNU Radio Integration**: Custom blocks and flow graphs
- **Scapy Integration**: Network packet manipulation

This integration streamlines workflows by providing a central interface to many specialized tools.

Sources: README.md, Installer/installer, CHANGELOG.md

---

# Page: System Architecture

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

# Page: Communication Architecture

# Communication Architecture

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



This page details the communication mechanisms used throughout the FISSURE framework, explaining how different components exchange data, commands, and status information. For information about the overall system architecture, see [System Architecture](#2).

## Core Communication Model

FISSURE employs a distributed architecture with multiple components that need to communicate efficiently. The system uses a message-passing architecture primarily built on ZeroMQ (ZMQ) for local communication, with additional protocols for remote sensor nodes.

```mermaid
graph TD
    subgraph "Local System Communication"
        Dashboard["Dashboard UI"] <-->|"ZMQ PAIR\n(IPC or TCP)"| HiprFisr["HiprFisr Server"]
        HiprFisr <-->|"ZMQ ROUTER-DEALER\n(TCP)"| PD["Protocol Discovery"]
        HiprFisr <-->|"ZMQ ROUTER-DEALER\n(TCP)"| TSI["Target Signal Identifier"]
    end

    subgraph "Sensor Node Communication"
        HiprFisr <-->|"ZMQ PAIR\n(TCP/IP)"| LocalSN["Local Sensor Node"]
        HiprFisr <-->|"Meshtastic\n(Serial)"| RemoteSN["Remote Sensor Node"]
        HiprFisr <-.->|"Other Protocols"| OtherSN["Other Sensor Nodes"]
    end

    subgraph "Additional Communication"
        SensorNode["Sensor Node"] -->|"ZMQ PUB"| PDSub["PD Subscriber"]
        SensorNode -->|"Alert Listeners"| HiprFisr
        HiprFisr -->|"TAK Server"| TAK["TAK"]
    end

    classDef hiprfisr fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class HiprFisr hiprfisr;
```

Sources:
- [fissure/Server/HiprFisr.py:204-259](https://github.com/ainfosec/FISSURE)
- [fissure/callbacks/HiprFisrCallbacks.py:33-56](https://github.com/ainfosec/FISSURE)
- [fissure/Sensor_Node/SensorNode.py:261-289](https://github.com/ainfosec/FISSURE)

## Message Types and Structure

FISSURE components exchange several types of messages through the messaging system:

| Message Type | Purpose | Example |
|-------------|---------|---------|
| COMMANDS | Operational instructions | Start a flow graph, scan hardware |
| HEARTBEATS | Connection monitoring | Periodic signals to verify components are alive |
| STATUS | Component state information | Connected, Shutting Down, Processing |

Each message contains several standard fields:

```mermaid
classDiagram
    class Message {
        IDENTIFIER: str
        MESSAGE_NAME: str
        TYPE: str
        PARAMETERS: dict
        TIME: float (for heartbeats)
    }
    
    class HeartbeatMessage {
        IDENTIFIER: str
        MESSAGE_NAME: "Heartbeat"
        TYPE: "HEARTBEATS"
        TIME: float
        IP: str (optional)
    }
    
    class CommandMessage {
        IDENTIFIER: str
        MESSAGE_NAME: str
        TYPE: "COMMANDS"
        PARAMETERS: dict
    }
    
    class StatusMessage {
        IDENTIFIER: str
        MESSAGE_NAME: str
        TYPE: "STATUS"
        PARAMETERS: dict
    }
    
    Message <|-- HeartbeatMessage
    Message <|-- CommandMessage
    Message <|-- StatusMessage
```

Sources:
- [fissure/Server/HiprFisr.py:392-407](https://github.com/ainfosec/FISSURE)
- [fissure/Server/HiprFisr.py:473-513](https://github.com/ainfosec/FISSURE)
- [fissure/Sensor_Node/SensorNode.py:426-434](https://github.com/ainfosec/FISSURE)

## HiprFisr Server Communication

The HiprFisr server acts as the central communication hub in the FISSURE architecture. It manages connections to the Dashboard, backend components (PD and TSI), and Sensor Nodes.

```mermaid
sequenceDiagram
    participant Dashboard
    participant HiprFisr
    participant BackendComponent as "PD/TSI"
    participant SensorNode

    Note over Dashboard,HiprFisr: Connection Establishment
    Dashboard->>HiprFisr: Connect
    HiprFisr->>Dashboard: OK
    
    Note over HiprFisr,BackendComponent: Backend Communication
    HiprFisr->>BackendComponent: Command/Request
    BackendComponent->>HiprFisr: Response
    
    Note over HiprFisr,SensorNode: Sensor Node Communication
    HiprFisr->>SensorNode: Command (e.g., scanHardware)
    SensorNode->>HiprFisr: Response (e.g., hardwareScanResults)
    SensorNode->>HiprFisr: Alert (alertReturn)
    HiprFisr->>Dashboard: Forward Alert
    
    Note over Dashboard,SensorNode: Heartbeat Loop
    loop Every heartbeat_interval seconds
        Dashboard->>HiprFisr: Heartbeat
        HiprFisr->>BackendComponent: Heartbeat
        HiprFisr->>SensorNode: Heartbeat
        SensorNode->>HiprFisr: Heartbeat
        BackendComponent->>HiprFisr: Heartbeat
        HiprFisr->>Dashboard: Heartbeat
    end
```

Sources:
- [fissure/Server/HiprFisr.py:297-343](https://github.com/ainfosec/FISSURE)
- [fissure/Server/HiprFisr.py:377-407](https://github.com/ainfosec/FISSURE)
- [fissure/Server/HiprFisr.py:412-447](https://github.com/ainfosec/FISSURE)

## Callback Mechanism

FISSURE uses a callback system to handle incoming messages. Each component registers callback functions for specific message types, allowing for asynchronous processing of commands and requests.

```mermaid
graph TD
    subgraph "Callback Registration"
        register["register_callbacks(ctx)"] --> collect["Collect functions from context"]
        collect --> add["Add to callbacks dictionary"]
    end
    
    subgraph "Message Processing"
        recv["recv_msg()"] --> parse["Parse message"]
        parse --> check["Check message type"]
        check -->|"COMMANDS"| run["run_callback(component, message)"]
        check -->|"HEARTBEATS"| heart["Update heartbeat timestamp"]
        check -->|"STATUS"| status["Process status message"]
    end
    
    subgraph "Callback Execution"
        run --> find["Look up callback in dictionary"]
        find --> extract["Extract parameters"]
        extract --> execute["Execute callback with component and parameters"]
    end
```

The callback system follows these steps:
1. Components register callback functions during initialization
2. When a message is received, the message type is checked
3. For command messages, the appropriate callback is found and executed
4. The callback function receives the component object and any parameters from the message

Sources:
- [fissure/Server/HiprFisr.py:261-271](https://github.com/ainfosec/FISSURE)
- [fissure/Sensor_Node/SensorNode.py:290-300](https://github.com/ainfosec/FISSURE)
- [fissure/comms/FissureMeshtasticNode.py:192-244](https://github.com/ainfosec/FISSURE)

## Heartbeat System

The heartbeat system ensures that all components remain connected and responsive. Each component sends periodic heartbeat messages, and disconnections are detected when heartbeats are missed.

```mermaid
graph TD
    subgraph "Heartbeat Loop"
        hb_loop["heartbeat_loop()"] --> sleep["asyncio.sleep(DELAY)"]
        sleep --> check_connected["Check if connected"]
        check_connected -->|"Yes"| send_hb["send_heartbeat()"]
        send_hb --> recv_hb["recv_heartbeats()"]
        recv_hb --> check_hb["check_heartbeats()"]
        check_hb --> sleep
    end
    
    subgraph "Checking Heartbeats"
        check_hb --> current["Get current time"]
        current --> cutoff["Calculate cutoff time"]
        cutoff --> compare["Compare with last heartbeat"]
        compare -->|"Heartbeat < cutoff"| disconnect["Set disconnected"]
        compare -->|"Heartbeat > cutoff"| connect["Set connected"]
    end
```

Heartbeat parameters:
- Default interval: Configured in settings (typically 5 seconds)
- Failure threshold: Multiple of the heartbeat interval (typically 3x)
- Components monitored: Dashboard, PD, TSI, and all connected Sensor Nodes

Sources:
- [fissure/Server/HiprFisr.py:287-349](https://github.com/ainfosec/FISSURE)
- [fissure/Sensor_Node/SensorNode.py:329-348](https://github.com/ainfosec/FISSURE)
- [fissure/Sensor_Node/SensorNode.py:419-455](https://github.com/ainfosec/FISSURE)

## Sensor Node Communication Methods

FISSURE supports different communication methods for sensor nodes, depending on whether they are local or remote.

```mermaid
graph TD
    subgraph "Sensor Node Communication Types"
        SN["SensorNode Class"] --> IP["IP-based (ZMQ)"]
        SN --> Mesh["Meshtastic"]
        SN --> Other["Other Methods"]
        
        IP --> TCP["TCP"]
        IP --> IPC["IPC (Local)"]
        
        Mesh --> Serial["Serial Port Connection"]
        
        Other --> SerialP["Serial Port Listener"]
        Other --> ZMQSub["ZMQ Subscriber Listener"]
        Other --> TCPUDP["TCP/UDP Listener"]
        Other --> MQTT["MQTT Listener"]
        Other --> FileSystem["Filesystem Listener"]
        Other --> WebsitePoller["Website Poller Listener"]
    end
```

### Local vs. Remote Sensor Nodes

| Feature | Local Sensor Node | Remote Sensor Node |
|---------|-------------------|-------------------|
| Connection Type | ZMQ over IPC | ZMQ over TCP or Meshtastic |
| Configuration | Simplified settings | Full hardware configuration |
| Operation | Direct process control | Command forwarding |
| Flow Graphs | Direct execution | Remote execution |
| File Transfer | Direct access | Requires transfer protocol |

Sources:
- [fissure/Sensor_Node/SensorNode.py:261-289](https://github.com/ainfosec/FISSURE)
- [fissure/callbacks/HiprFisrCallbacks.py:269-328](https://github.com/ainfosec/FISSURE)
- [fissure/Sensor_Node/Sensor_Node_Config/default.yaml:1-43](https://github.com/ainfosec/FISSURE)

## Meshtastic Communication for Remote Nodes

For remote sensor nodes that cannot use direct IP connectivity, FISSURE implements Meshtastic communication over serial connections.

```mermaid
graph TD
    subgraph "Meshtastic Communication"
        HiprFisr --> FMN["FissureMeshtasticNode"]
        FMN -->|"send_msg()"| Format["Format message\nwith source, destination, code, ID"]
        Format --> Encode["Encode parameters\nwith msgpack"]
        Encode --> Send["Send via Meshtastic\ninterface"]
        
        Meshtastic["Meshtastic Radio"] --> HandleMsg["_handle_message()"]
        HandleMsg --> Parse["Parse message components"]
        Parse --> CheckID["Check for duplicate message ID"]
        CheckID --> Decode["Decode binary payload"]
        Decode --> Enqueue["Enqueue message\nfor processing"]
        Enqueue --> RunCB["run_callback()"]
    end
```

The Meshtastic communication system:
1. Transforms standard FISSURE messages into a compact format suitable for Meshtastic's limited bandwidth
2. Uses message IDs to prevent processing of duplicate messages (important in mesh networks)
3. Encodes complex parameters with msgpack to efficiently transmit binary data
4. Provides an asynchronous message queue to prevent blocking operations

Sources:
- [fissure/comms/FissureMeshtasticNode.py:21-289](https://github.com/ainfosec/FISSURE)
- [fissure/callbacks/HiprFisrCallbacksLT.py:34-390](https://github.com/ainfosec/FISSURE)
- [fissure/Server/HiprFisr.py:237-259](https://github.com/ainfosec/FISSURE)

## Alert System

FISSURE includes an alert system that allows sensor nodes to send status updates, notifications, and other alerts back to the HiprFisr server and ultimately to the Dashboard.

```mermaid
graph TD
    subgraph "Alert System Flow"
        Script["External Script/Process"] -->|"stdout JSON"| AlertSender["alert_sender Thread"]
        AlertSender -->|"Parse JSON"| Process["Process message type"]
        Process -->|"alert"| Alert["Create alertReturn message"]
        Process -->|"tak"| TAK["Create takPlot message"]
        Process -->|"exploit"| Exploit["Create exploit message"]
        Process -->|"snreport"| Report["Create snreport message"]
        
        Alert --> Send["Send to HiprFisr"]
        TAK --> Send
        Exploit --> Send
        Report --> Send
        
        Send --> HiprFisr["HiprFisr"]
        HiprFisr --> Forward["Forward to Dashboard"]
        HiprFisr -->|"For TAK messages"| TAKServer["TAK Server"]
    end
```

The Alert System supports several message types:
- `alert`: Basic text alerts displayed in the Dashboard
- `tak`: Location information for TAK (Tactical Assault Kit) integration
- `exploit`: Information about successful exploits against targets
- `snreport`: Detailed sensor node reporting data

Sources:
- [fissure/utils/alert_sender.py:16-296](https://github.com/ainfosec/FISSURE)
- [fissure/callbacks/HiprFisrCallbacks.py:331-352](https://github.com/ainfosec/FISSURE)
- [fissure/callbacks/DashboardCallbacksLT.py:163-191](https://github.com/ainfosec/FISSURE)

## Connection Management

The connection management system in FISSURE ensures that components can establish and maintain connections, and handle reconnections gracefully.

```mermaid
graph TD
    subgraph "Connection Loop"
        Connect["connect_components()"] --> WaitHeartbeats["Wait for heartbeats"]
        WaitHeartbeats --> RecvHeartbeats["recv_heartbeats()"]
        RecvHeartbeats --> SendHeartbeats["send_heartbeat()"]
        SendHeartbeats --> CheckHeartbeats["check_heartbeats()"]
        CheckHeartbeats --> ReadDashboard["read_dashboard_messages()"]
        ReadDashboard --> ReadBackend["read_backend_messages()"]
        ReadBackend --> CheckAllConnected["Check if all components connected"]
        CheckAllConnected -->|"Yes"| ExitLoop["Exit connect loop"]
        CheckAllConnected -->|"No"| WaitHeartbeats
        
        ExitLoop --> MainLoop["Begin main event loop"]
    end
```

The connection management process:
1. HiprFisr enters a connect loop waiting for all components to connect
2. Heartbeats and messages are processed during the connect loop
3. Once all required components are connected, HiprFisr exits the connect loop
4. If a component disconnects during operation, the heartbeat system detects it
5. Components can reconnect at any time and resume normal operation

Sources:
- [fissure/Server/HiprFisr.py:345-374](https://github.com/ainfosec/FISSURE)
- [fissure/callbacks/DashboardCallbacks.py:245-343](https://github.com/ainfosec/FISSURE)
- [fissure/Server/HiprFisr.py:514-564](https://github.com/ainfosec/FISSURE)

## Communication Patterns and Message Flow

The FISSURE system incorporates several communication patterns to support different interaction models between components:

```mermaid
flowchart TD
    subgraph "Message Flow for Commands"
        Dashboard["Dashboard"] -->|"1. Command Request"| HiprFisr["HiprFisr"]
        HiprFisr -->|"2. Forward Command"| Component["PD/TSI/SensorNode"]
        Component -->|"3. Command Response"| HiprFisr
        HiprFisr -->|"4. Forward Response"| Dashboard
    end
```

### Example: Flow Graph Execution

This flow demonstrates how a command to start a flow graph travels through the system:

```mermaid
sequenceDiagram
    participant Dashboard
    participant HiprFisr
    participant SensorNode
    
    Dashboard->>HiprFisr: startPD(sensor_node_id)
    HiprFisr->>SensorNode: startPD(sensor_node_id)
    SensorNode->>SensorNode: Start flow graph thread
    SensorNode->>HiprFisr: flowGraphStarted(sensor_node_id, "PD")
    HiprFisr->>Dashboard: flowGraphStarted(sensor_node_id, "PD")
    Note over Dashboard: UI updates to show running status
    
    SensorNode->>HiprFisr: pdBitsReturn(bits_message)
    HiprFisr->>PD: pdBitsReturn(bits_message)
    
    SensorNode->>HiprFisr: flowGraphFinished(sensor_node_id, "PD")
    HiprFisr->>Dashboard: flowGraphFinished(sensor_node_id, "PD")
    Note over Dashboard: UI updates to show stopped status
```

Sources:
- [fissure/callbacks/HiprFisrCallbacks.py:394-426](https://github.com/ainfosec/FISSURE)
- [fissure/callbacks/DashboardCallbacks.py:50-151](https://github.com/ainfosec/FISSURE)
- [fissure/Sensor_Node/SensorNode.py:617-644](https://github.com/ainfosec/FISSURE)

## Implementation Details

### ZMQ Socket Types and Purpose

| Socket Type | Purpose | Used Between |
|-------------|---------|-------------|
| PAIR | One-to-one bidirectional connection | Dashboard ↔ HiprFisr, HiprFisr ↔ Sensor Node |
| ROUTER-DEALER | Many-to-one, with addressing | HiprFisr ↔ Backend Components (PD, TSI) |
| PUB-SUB | One-to-many broadcast | Sensor Node → PD (for bit streams) |

### Network Communications Options

| Communication Type | Pros | Cons | Use Case |
|-------------------|------|------|----------|
| IPC | Fast, efficient for local processes | Local machine only | Local sensor node |
| TCP | Works over network | Higher overhead than IPC | Remote components with IP connectivity |
| Meshtastic | Works with constrained connectivity | Lower bandwidth, higher latency | Remote field deployments |
| Serial | Direct hardware connection | Limited range | Local specialized hardware |
| TCP/UDP Listeners | Standard protocols | Implementation complexity | Integration with other systems |
| MQTT | Message broker support | Requires broker infrastructure | IoT integration |

Sources:
- [fissure/Server/HiprFisr.py:205-225](https://github.com/ainfosec/FISSURE)
- [fissure/Sensor_Node/SensorNode.py:261-289](https://github.com/ainfosec/FISSURE)
- [fissure/callbacks/HiprFisrCallbacks.py:269-328](https://github.com/ainfosec/FISSURE)

---

# Page: Database Integration

# Database Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Flow Graph Library/maint-3.8/Single-Stage Flow Graphs/Wifi_Exploit_Finder.py](Flow Graph Library/maint-3.8/Single-Stage Flow Graphs/Wifi_Exploit_Finder.py)
- [Flow Graph Library/maint-3.8/Single-Stage Flow Graphs/Wifi_Scan_and_Alert.py](Flow Graph Library/maint-3.8/Single-Stage Flow Graphs/Wifi_Scan_and_Alert.py)
- [Installer/disk_usage.txt](Installer/disk_usage.txt)
- [Installer/password_prompt_exceptions.txt](Installer/password_prompt_exceptions.txt)
- [db/fissure_db_dump.sql](db/fissure_db_dump.sql)
- [fissure/Dashboard/Slots/IQDataTabSlots.py](fissure/Dashboard/Slots/IQDataTabSlots.py)
- [fissure/Dashboard/Slots/TSITabSlots.py](fissure/Dashboard/Slots/TSITabSlots.py)
- [fissure/utils/library.py](fissure/utils/library.py)
- [fissure/utils/tak_yaml_key_insert.py](fissure/utils/tak_yaml_key_insert.py)

</details>



This document explains how the FISSURE database system stores and manages protocol information, attacks, signal data, and other essential system information. The database serves as a central repository for the FISSURE framework, enabling components to share information about radio protocols, detected signals, and available attack methods.

## Overview

FISSURE uses a PostgreSQL database to store various types of information required for RF signal understanding and reverse engineering. The database integration enables persistent storage of radio protocol definitions, attack templates, signal of interest (SOI) data, and flow graph configurations used throughout the system.

```mermaid
graph TD
    Dashboard["Dashboard UI"] <-->|"Query/Update\nSignals & Attacks"| DB[(PostgreSQL Database)]
    HiprFisr["HiprFisr Server"] <-->|"Cache Table Data\nQuery Protocols"| DB
    PD["Protocol Discovery"] <-->|"Query Protocol Info\nStore Discoveries"| DB
    TSI["Target Signal Identifier"] <-->|"Store Signal Data\nQuery Definitions"| DB
    Attack["Attack Modules"] <-->|"Fetch Attack Templates\nProtocol Info"| DB
    SensorNode["Sensor Nodes"] <-->|"Indirect Access\nvia HiprFisr"| DB
    
    subgraph "Database Tables"
        protocols["protocols"]
        attacks["attacks & attack_categories"]
        modulation["modulation_types"]
        packets["packet_types"]
        soi["soi_data"]
        archives["archive_collection & archive_favorites"]
        flow_graphs["flow_graph tables"]
    end
    
    DB --- protocols
    DB --- attacks
    DB --- modulation
    DB --- packets
    DB --- soi
    DB --- archives
    DB --- flow_graphs
```

Sources: [db/fissure_db_dump.sql:10-323](fissure_db_dump.sql:10-323), [fissure/utils/library.py:1-57]()

## Database Schema

The FISSURE database contains multiple tables that store different categories of information. Each table has a specific purpose in the overall system architecture.

### Key Tables

| Table Name | Purpose | Key Fields |
|------------|---------|------------|
| `protocols` | Stores protocol definitions | protocol_name, data_rates, median_packet_lengths |
| `attacks` | Stores attack definitions | protocol, attack_name, attack_type, hardware, filename |
| `attack_categories` | Categorizes attacks | category_name, parent |
| `modulation_types` | Links protocols to modulation schemes | protocol, modulation_type |
| `packet_types` | Defines packet structures for protocols | protocol, packet_name, dissector, fields |
| `soi_data` | Stores signal of interest information | protocol, center_frequency, bandwidth |
| `conditioner_flow_graphs` | Stores signal conditioning configurations | isolation_method, hardware, parameter_values |
| `detector_flow_graphs` | Stores signal detection configurations | detector_type, hardware, filename |
| `demodulation_flow_graphs` | Stores protocol demodulation settings | protocol, modulation_type, hardware, filename |
| `archive_collection` | Organizes IQ data archives | name, file_list, filepath, size |
| `archive_favorites` | Bookmarks favorite IQ data files | file_name, format, protocol, sample_rate |

Sources: [db/fissure_db_dump.sql:55-224](fissure_db_dump.sql:55-224)

### Table Relationships

```mermaid
erDiagram
    protocols ||--o{ modulation_types : "has"
    protocols ||--o{ packet_types : "defines"
    protocols ||--o{ attacks : "vulnerable_to"
    protocols ||--o{ soi_data : "identified_as"
    attacks }o--|| attack_categories : "categorized_by"
    protocols ||--o{ demodulation_flow_graphs : "demodulated_by"
    archive_collection ||--o{ archive_collection : "parent_of"
```

Sources: [db/fissure_db_dump.sql:375-380](fissure_db_dump.sql:375-380), [fissure/utils/library.py:58-196]()

## Database Connection Management

The database connection is managed through utility functions in the `library.py` file. This provides a consistent way for components to access the database, with built-in retry logic to handle connection issues.

### Connection Establishment

```mermaid
sequenceDiagram
    participant Component as "FISSURE Component"
    participant Library as "library.py"
    participant DB as "PostgreSQL Database"
    participant ENV as ".env File"

    Component->>Library: openDatabaseConnection()
    Library->>ENV: load_dotenv()
    ENV-->>Library: Return db credentials
    
    loop Until connection successful or max retries
        Library->>DB: psycopg2.connect()
        alt Connection Successful
            DB-->>Library: Return connection
            Library-->>Component: Return connection
        else Connection Failed
            DB-->>Library: OperationalError
            Library->>Library: Wait and retry
        end
    end
    
    Note over Library,DB: Connection parameters:<br>dbname, user, password, host, port
```

Sources: [fissure/utils/library.py:18-56](fissure/utils/library.py:18-56)

### Data Caching

For performance reasons, FISSURE caches database information in memory to reduce database queries. The `cacheTableData` function loads relevant tables based on which component needs the data.

```mermaid
flowchart TD
    start["cacheTableData() called"] --> loadEnv["Load environment variables"]
    loadEnv --> connect["Connect to database"]
    connect --> selectTables["Select tables based on source parameter"]
    
    selectTables -->|"Dashboard"| dashboardTables["Load all tables"]
    selectTables -->|"Protocol Discovery"| pdTables["Load protocol-related tables"]
    
    dashboardTables --> fetchData["Fetch data for each table"]
    pdTables --> fetchData
    
    fetchData --> convertTypes["Convert data types for JSON compatibility"]
    convertTypes --> returnData["Return table_data dictionary"]
    
    convertTypes --> handleDecimal["Convert Decimal to float"]
    convertTypes --> handleDate["Convert date/datetime to ISO string"]
```

Sources: [fissure/utils/library.py:59-141](fissure/utils/library.py:59-141)

## Data Access Patterns

FISSURE uses two main patterns for database access:

1. **Direct Access** - Functions that directly query the database
2. **Indirect Access** - Functions that work with cached data from the database

### Direct Database Access

Direct database access functions are used within the HiprFisr server component, which maintains active database connections. These functions include:

- `getProtocolsDirect` - Get all protocol records
- `getProtocolNamesDirect` - Get a sorted list of protocol names
- `getModulationTypesDirect` - Get modulation types for a protocol
- `getPacketTypesDirect` - Get packet types for a protocol

These functions take a database connection as a parameter and execute SQL queries directly.

Sources: [fissure/utils/library.py:146-246](fissure/utils/library.py:146-246)

### Indirect Database Access

Indirect access functions work with cached data and are used by components that don't maintain their own database connections, such as the Dashboard UI. These functions include:

- `getProtocols` - Get all protocols from the cache
- `getModulations` - Get modulation types for a protocol from the cache
- `getAttackNames` - Get attack names for a protocol from the cache
- `getPacketTypes` - Get packet types for a protocol from the cache

These functions take a library object (containing cached data) as a parameter instead of a database connection.

```mermaid
sequenceDiagram
    participant Dashboard as "Dashboard UI"
    participant Library as "library.py"
    participant HiprFisr as "HiprFisr Server"
    participant DB as "PostgreSQL Database"
    
    Note over Dashboard,DB: Startup Process
    HiprFisr->>Library: openDatabaseConnection()
    Library-->>HiprFisr: Return DB connection
    HiprFisr->>Library: cacheTableData("Dashboard")
    Library->>DB: Query tables
    DB-->>Library: Return data
    Library-->>HiprFisr: Return cached tables
    HiprFisr-->>Dashboard: Send cached data
    
    Note over Dashboard,DB: Runtime Access
    Dashboard->>Dashboard: library.getProtocols(cached_data)
    Dashboard->>Dashboard: library.getModulations(cached_data, protocol)
    
    Note over Dashboard,DB: Direct Access (via HiprFisr)
    Dashboard->>HiprFisr: Request specific DB data
    HiprFisr->>Library: getProtocolsDirect(connection)
    Library->>DB: Execute SQL query
    DB-->>Library: Return results
    Library-->>HiprFisr: Return results
    HiprFisr-->>Dashboard: Forward results
```

Sources: [fissure/utils/library.py:247-726](fissure/utils/library.py:247-726)

## Integration with System Components

The database is integrated with various FISSURE components, each using database information for different purposes.

### Dashboard Integration

The Dashboard UI uses database information to populate dropdown menus, configure hardware settings, and manage IQ data files. For example, the IQ Data Tab uses database information to set appropriate hardware parameters when recording IQ data.

```mermaid
flowchart TD
    IQDataTab["IQ Data Tab"] -- "Query" --> DB[(Database)]
    DB -- "Hardware Settings" --> IQDataTab
    
    subgraph "Hardware Settings"
        freqRange["Frequency Range"]
        antennas["Antenna Options"]
        gains["Gain Settings"]
        sampleRates["Sample Rates"]
    end
    
    DB --> freqRange
    DB --> antennas
    DB --> gains
    DB --> sampleRates
    
    IQDataTab -- "Adjust UI Based on Hardware" --> UIControls["UI Controls"]
    freqRange --> UIControls
    antennas --> UIControls
    gains --> UIControls
    sampleRates --> UIControls
```

Sources: [fissure/Dashboard/Slots/IQDataTabSlots.py:116-176](fissure/Dashboard/Slots/IQDataTabSlots.py:116-176)

### Target Signal Identification Integration

The TSI (Target Signal Identification) tab uses database information to configure signal detection, conditioning, and feature extraction settings. When a user selects a detector type, the system queries the database for appropriate configuration parameters.

```mermaid
flowchart TB
    TSITab["TSI Tab"] --> DetectorSettings["Detector Settings"]
    TSITab --> ConditionerSettings["Conditioner Settings"]
    TSITab --> FeatureExtraction["Feature Extraction"]
    
    DetectorSettings <--> DB[(Database)]
    ConditionerSettings <--> DB
    FeatureExtraction <--> DB
    
    DB -- "detector_flow_graphs table" --> DetectorSettings
    DB -- "conditioner_flow_graphs table" --> ConditionerSettings
    
    subgraph "Detector Configuration"
        direction LR
        thresholds["Thresholds"]
        sampleRates["Sample Rates"]
        frequencies["Frequencies"]
        antennas["Antennas"]
    end
    
    DetectorSettings --> thresholds
    DetectorSettings --> sampleRates
    DetectorSettings --> frequencies
    DetectorSettings --> antennas
```

Sources: [fissure/Dashboard/Slots/TSITabSlots.py:44-98](fissure/Dashboard/Slots/TSITabSlots.py:44-98), [fissure/Dashboard/Slots/TSITabSlots.py:392-721](fissure/Dashboard/Slots/TSITabSlots.py:392-721)

### Attack Module Integration

Attack modules use database information to identify vulnerable devices and configure attacks. For example, the Wifi Exploit Finder uses protocol and attack information from the database to identify vulnerable devices and suggest appropriate exploits.

```mermaid
flowchart TD
    WifiExploitFinder["Wifi_Exploit_Finder.py"] -- "Scan WiFi Networks" --> DetectedAP["Detected Access Point"]
    DetectedAP -- "MAC/Vendor Match" --> VendorIdentification["Vendor Identification"]
    VendorIdentification -- "Lookup in attacks table" --> ExploitLookup["Exploit Lookup"]
    
    ExploitLookup -- "Found vulnerable device" --> ExploitMessage["Generate Exploit Message"]
    ExploitMessage -- "attack_name, hardware, variables" --> HiprFisr["HiprFisr Server"]
    
    DB[(Database)] -- "attacks table" --> ExploitLookup
    DB -- "attack_categories table" --> ExploitLookup
    
    HiprFisr -- "Launch Attack" --> AttackExecution["Attack Execution"]
```

Sources: [Flow Graph Library/maint-3.8/Single-Stage Flow Graphs/Wifi_Exploit_Finder.py:147-202](Wifi_Exploit_Finder.py:147-202)

## Database Configuration

### Environment Setup

The database connection parameters are stored in a `.env` file in the FISSURE root directory. These parameters include:

```
POSTGRES_DB=mydb
POSTGRES_USER=myuser
POSTGRES_PASSWORD=password
POSTGRES_HOST=localhost
POSTGRES_EXTERNAL_PORT=5431
```

The `load_dotenv()` function loads these parameters when a database connection is needed.

Sources: [fissure/utils/library.py:30-37](fissure/utils/library.py:30-37)

### Database Connection API

The key API functions for database access are:

| Function | Purpose | 
|----------|---------|
| `openDatabaseConnection()` | Establishes a connection to the database with retry logic |
| `cacheTableData(source)` | Loads database tables into memory based on the requesting component |
| `convert_data_types(row)` | Converts database types for JSON compatibility |
| `get*Direct()` functions | Direct database queries (requires connection) |
| `get*()` functions | Cached data access (works with library object) |

Sources: [fissure/utils/library.py:18-56](fissure/utils/library.py:18-56), [fissure/utils/library.py:132-141](fissure/utils/library.py:132-141)

## Database Flow in System Operations

This diagram illustrates how database information flows through the system during typical operations:

```mermaid
flowchart TD
    User["User"] --> Dashboard["Dashboard UI"]
    
    Dashboard -- "1. Request Protocols" --> HiprFisr["HiprFisr Server"]
    HiprFisr -- "2. Query protocols table" --> DB[(PostgreSQL)]
    DB -- "3. Return protocol list" --> HiprFisr
    HiprFisr -- "4. Send protocol list" --> Dashboard
    
    Dashboard -- "5. User selects protocol" --> ProtocolSelected["Protocol Selected"]
    ProtocolSelected -- "6. Request modulation types" --> HiprFisr
    HiprFisr -- "7. Query modulation_types table" --> DB
    DB -- "8. Return modulation types" --> HiprFisr
    HiprFisr -- "9. Send modulation types" --> Dashboard
    
    Dashboard -- "10. Configure hardware" --> SensorNode["Sensor Node"]
    SensorNode -- "11. Capture signal" --> SignalData["Signal Data"]
    SignalData -- "12. Process signal" --> Dashboard
    
    Dashboard -- "13. Store SOI" --> HiprFisr
    HiprFisr -- "14. Insert into soi_data table" --> DB
    
    Dashboard -- "15. Request attacks" --> HiprFisr
    HiprFisr -- "16. Query attacks table" --> DB
    DB -- "17. Return attack definitions" --> HiprFisr
    HiprFisr -- "18. Send attack definitions" --> Dashboard
    
    Dashboard -- "19. Execute attack" --> SensorNode
```

Sources: [fissure/utils/library.py:153-196](fissure/utils/library.py:153-196), [fissure/utils/library.py:453-494](fissure/utils/library.py:453-494)

## Summary

The database integration in FISSURE serves as a central repository for various types of information needed by the different components. The use of both direct database access and cached data provides flexibility and performance, allowing components to access shared data efficiently. This architecture supports the dynamic nature of RF analysis and exploitation, with components able to store and retrieve information about protocols, signals, and attacks as needed.

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Installer/installer](Installer/installer)
- [Logs/event.log](Logs/event.log)
- [README.md](README.md)
- [UI/dashboard.ui](UI/dashboard.ui)
- [UI/install.ui](UI/install.ui)
- [UI/install2.ui](UI/install2.ui)
- [YAML/fissure_config.yaml](YAML/fissure_config.yaml)
- [install](install)

</details>



This page provides comprehensive instructions for installing and configuring the FISSURE framework. It covers the initial installation process, system requirements, configuration options, and post-installation steps to get FISSURE running properly on supported platforms. For hardware-specific configuration details, see [Hardware Requirements](#3.1).

## System Requirements

### Supported Operating Systems

FISSURE has been tested on various Linux distributions with different GNU Radio versions. The main development branch (Python3) supports GNU Radio versions 3.8 and 3.10, while the legacy Python2_maint-3.7 branch is deprecated.

| Operating System | FISSURE Branch | Default GNU Radio Version |
|------------------|----------------|--------------------------|
| BackBox Linux 8 (amd64) | Python3 | maint-3.10 |
| DragonOS FocalX (x86_64) | Python3 | maint-3.10 |
| Kali 2024.3 (x64) | Python3 | maint-3.10 |
| KDE neon 5.25 (x64) | Python3 | maint-3.8 |
| Parrot Security 6.1 (amd64) | Python3 | maint-3.10 |
| Raspberry Pi OS (bookworm) | Python3 | maint-3.10 |
| Ubuntu 20.04 (x64) | Python3 | maint-3.8 |
| Ubuntu 22.04 (x64) | Python3 | maint-3.10 |
| Ubuntu 22.04 (ARM/Orange Pi) | Python3 | maint-3.10 |
| Ubuntu 24.04 (x86) | Python3 | maint-3.10 |
| Windows 11 WSL2 | See Supported Linux Version | See Supported Linux Version |

Sources: [README.md:219-240](), [install:1-104]()

### Hardware Support

FISSURE supports various SDR hardware platforms with different levels of integration. Hardware-specific installation instructions can be found in the installer itself, which contains dedicated sections for each supported hardware type.

Sources: [README.md:204-216](), [Installer/installer:281-476]()

## Installation Process

### Installation Architecture

The FISSURE installation process is managed through a multi-stage system that guides users through selecting their operating system and desired components.

**Installation Process Flow**

```mermaid
graph TD
    A["Clone Repository"] --> B["git checkout Python3"]
    B --> C["git submodule update --init"]
    C --> D["./install Script"]
    D --> E["OS Detection"]
    E --> F["Qt5 Dependency Check"]
    F --> G["OS Selection Dialog (install.ui)"]
    G --> H["Component Selection Dialog (install2.ui)"]
    H --> I["Install Selected Components"]
    I --> J["Create FISSURE Commands"]
    J --> K["Generate Certificates"]
    K --> L["Reboot System"]
    L --> M["Launch FISSURE with 'fissure' command"]
```

Sources: [install:1-170](), [Installer/installer:1-110](), [README.md:252-296]()

### Step 1: Repository Setup

First, clone the FISSURE repository and select the appropriate branch:

```bash
# Using SSH (recommended for contributing)
git clone git@github.com:ainfosec/FISSURE.git

# OR using HTTPS
git clone https://github.com:ainfosec/FISSURE.git

cd FISSURE
git checkout Python3  # For modern systems (recommended)
git submodule update --init
```

The `git submodule update --init` command is crucial as it downloads all the required GNU Radio out-of-tree modules from their respective repositories.

Sources: [README.md:255-271]()

### Step 2: Running the Installer

Execute the main installer script:

```bash
./install
```

This script performs initial setup:
1. Detects your operating system using `lsb_release` or by reading system files
2. Checks if Qt5 is installed (required for the installation GUI)
3. Offers to install Qt5 if it's missing
4. Launches the graphical installer

Sources: [install:1-170]()

### Step 3: Operating System Selection

The first installer dialog prompts you to select your operating system:

```mermaid
graph TD
    OSDlg["OS Selection Dialog"] --> OSOptions["Operating System Options"]
    OSOptions --> BackBox["BackBox Linux 8"]
    OSOptions --> DragonOS["DragonOS FocalX"]
    OSOptions --> Kali["Kali 2024.3"]
    OSOptions --> KDENeon["KDE neon 5.25"]
    OSOptions --> Parrot["Parrot OS 6.1"]
    OSOptions --> RaspberryPi["Raspberry Pi OS"]
    OSOptions --> Ubuntu2004["Ubuntu 20.04"]
    OSOptions --> Ubuntu2204["Ubuntu 22.04"]
    OSOptions --> Ubuntu2204ARM["Ubuntu 22.04 ARM"]
    OSOptions --> Ubuntu2404["Ubuntu 24.04"]
    OSOptions --> ArchLinux["Arch Linux (Disabled)"]
```

The installer attempts to auto-detect your operating system and pre-selects the appropriate option. Select the correct option and click "OK" to proceed.

Sources: [UI/install.ui:1-257](), [Installer/installer:15-187]()

### Step 4: Component Selection

The second installer dialog presents a tree view of available software components:

```mermaid
graph TD
    CompDlg["Component Selection Dialog"] --> Categories["Software Categories"]
    Categories --> MinimumInstall["Minimum Install"]
    Categories --> Hardware["Hardware"]
    Categories --> OOTModules["Out-of-Tree Modules"]
    Categories --> ProtocolModules["Protocol-Specific Modules"]
    
    MinimumInstall --> Dependencies["Misc. Dependencies"]
    MinimumInstall --> GNURadio["GNU Radio"]
    MinimumInstall --> Scapy["Scapy"]
    MinimumInstall --> Wireshark["Wireshark"]
    MinimumInstall --> PostgreSQL["PostgreSQL Database"]
    MinimumInstall --> Meshtastic["Meshtastic"]
    MinimumInstall --> Certificates["Network Certificates"]
    MinimumInstall --> GrAinfosec["gr-ainfosec"]
    MinimumInstall --> Commands["fissure Commands"]
    
    Hardware --> LimeSDR["LimeSDR"]
    Hardware --> HackRF["HackRF, RTL-SDR"]
    Hardware --> BladeRF["BladeRF"]
    Hardware --> USRP["USRP X300 Series"]
    Hardware --> PlutoSDR["PlutoSDR"]
    
    OOTModules --> GrAcars["gr-acars"]
    OOTModules --> GrAdsb["gr-adsb"]
    OOTModules --> GrAis["gr-ais"]
    OOTModules --> GrBluetooth["gr-bluetooth"]
    OOTModules --> GrFuzzer["gr-fuzzer"]
    OOTModules --> GrIeee80211["gr-ieee802-11"]
```

You can select:
- Individual components by checking their checkboxes
- The recommended set with the "Default" button
- Deselect all with the "Deselect All" button
- Save/load component selections with "Export" and "Import" buttons

The installer shows the installation commands for selected components in the right panel.

Sources: [UI/install2.ui:1-296](), [Installer/installer:188-2000]()

### Step 5: Installation

After selecting components, click "Install" to begin the installation process. The installer will:

1. Execute the installation commands for selected components
2. Show progress in the progress bar
3. Highlight successful/failed installations in green/red

Installation may take significant time depending on the components selected. Some third-party tools may prompt for user input during installation.

Sources: [README.md:282-296]()

### Step 6: Post-Installation

After installation completes:

1. Reboot your system or log out and back in to ensure user group changes take effect
2. Verify installation by running the `fissure` command

The installer creates:
- `~/.local/bin/fissure` command to launch the FISSURE Dashboard
- `~/.local/bin/fissure-sensor-node` command to launch a remote sensor node
- `/usr/share/applications/fissure.desktop` for desktop environment integration

Sources: [Installer/installer:113-141]()

## Configuration

### Configuration Files Structure

FISSURE uses a multi-layered configuration system:

```mermaid
graph TD
    ConfigRoot["FISSURE Configuration"] --> MainConfig["YAML/fissure_config.yaml"]
    ConfigRoot --> SensorNodeConfigs["Sensor Node Configs"]
    ConfigRoot --> NetworkCerts["certificates/"]
    
    MainConfig --> CoreSettings["Core Settings"]
    CoreSettings --> LoggingLevels["Logging Levels"]
    CoreSettings --> NetworkPorts["Network Ports"]
    CoreSettings --> UISettings["UI Settings"]
    
    MainConfig --> SensorNodeEntries["Sensor Node Entries"]
    SensorNodeEntries --> SensorNode1["sensor_node1: {...}"]
    SensorNodeEntries --> SensorNode2["sensor_node2: {...}"]
    SensorNodeEntries --> SensorNode3["sensor_node3: {...}"]
    SensorNodeEntries --> SensorNode4["sensor_node4: {...}"]
    SensorNodeEntries --> SensorNode5["sensor_node5: {...}"]
    
    SensorNodeConfigs --> DefaultYAML["default.yaml"]
    
    NetworkCerts --> ServerKeySecret["server.key_secret"]
    NetworkCerts --> ClientKey["client.key"]
    NetworkCerts --> ServerKey["server.key"]
    NetworkCerts --> ClientKeySecret["client.key_secret"]
```

Sources: [YAML/fissure_config.yaml:1-180]()

### Main Configuration

The main configuration file is `YAML/fissure_config.yaml`, which contains:

- Logging configuration:
  ```yaml
  console_logging_level: INFO
  file_logging_level: DEBUG
  ```

- Network ports:
  ```yaml
  dashboard_hiprfisr_dealer_port: 5051
  dashboard_pub_port: 5057
  hiprfisr_pub_port: 5055
  ```

- UI settings:
  ```yaml
  color_mode: Light Mode
  qt_scale_factor: 1.0
  ```

- Sensor node entries (for each of the 5 possible sensor nodes):
  ```yaml
  sensor_node1:
    archive: ''
    attack: ''
    hb_port: ''
    ip_address: ''
    iq: ''
    local_remote: ''
    location: ''
    meshtastic_serial_baud_rate: ''
    meshtastic_serial_port: ''
    msg_port: ''
    network_type: ''
    nickname: ''
    notes: ''
    pd: ''
    tsi: ''
  ```

Sources: [YAML/fissure_config.yaml:1-180]()

### Sensor Node Configuration

Sensor nodes are configured using YAML files in the `fissure/Sensor_Node/Sensor_Node_Config/` directory. The main file is `default.yaml`, which contains settings such as:

- Basic information:
  ```yaml
  nickname: "Local Sensor Node"  # Change for remote nodes
  notes: "Default configuration"
  ```

- Network settings:
  ```yaml
  network_type: "tcp"  # tcp, meshtastic, or serial
  ip_address: "192.168.1.100"  # Remote node IP
  meshtastic_serial_port: "/dev/ttyUSB0"
  meshtastic_serial_baud_rate: 115200
  ```

- Location:
  ```yaml
  location: "42.3601,-71.0589"
  ```

- Autorun configuration:
  ```yaml
  autorun: false  # Set to true for autonomous operation
  autorun_delay_seconds: 5
  ```

For remote sensor nodes, you must edit this configuration file to set a unique nickname and provide the appropriate IP address or serial port.

Sources: [README.md:307-315]()

### Network Certificates

FISSURE uses ZeroMQ with certificates for secure communication between the Dashboard and sensor nodes. The certificates are generated during installation and stored in the `certificates` directory:

- Server (remote sensor node) needs:
  - `server.key_secret` (server's private key)
  - `client.key` (client's public key)

- Client (Dashboard) needs:
  - `client.key_secret` (client's private key)
  - `server.key` (server's public key)

If you manually set up certificates, ensure they match between client and server.

Sources: [README.md:316-321](), [Installer/installer:271-278]()

## Launching FISSURE

### Dashboard

To launch the FISSURE Dashboard:

```bash
fissure
```

This command:
1. Sets the PYTHONPATH to include the FISSURE directory
2. Changes to the FISSURE directory
3. Runs `python3 fissure/Dashboard/__main__.py`

The Dashboard is the central control interface for FISSURE, providing access to all functionality through a tabbed interface.

Sources: [Installer/installer:123-124](), [README.md:323-328]()

### Remote Sensor Nodes

To launch a remote sensor node:

```bash
fissure-sensor-node
```

This command:
1. Sets the PYTHONPATH to include the FISSURE directory
2. Changes to the FISSURE directory
3. Runs `python3 fissure/Sensor_Node/SensorNode.py`

Remote sensor nodes can be configured to run autonomously by setting `autorun: true` in their configuration file.

Sources: [Installer/installer:127-128](), [README.md:337-340]()

### Database Setup

FISSURE uses a PostgreSQL database for storing protocol information, attacks, and other data. The database is automatically launched when FISSURE starts. If the database is not running, FISSURE will attempt to start it.

The database configuration is stored in the `.env` file in the FISSURE root directory, which is created during installation from `example.env`.

Sources: [Installer/installer:223-254]()

## Troubleshooting

### Common Issues

If you encounter issues with FISSURE:

1. Verify that all required dependencies are installed
2. Check logs in the Log tab of the FISSURE Dashboard
3. Ensure hardware is properly connected and recognized

### Processes Management

If FISSURE freezes or hangs:

```bash
sudo ps -aux | grep fissure
sudo pkill python3
sudo kill -9 <PID of __main__.py>
```

### Updating FISSURE

To update FISSURE:

```bash
cd FISSURE
git pull
git submodule update --init
./install  # Run the installer again to update components
```

You can select only the components you want to update rather than reinstalling everything.

Sources: [README.md:330-335]()

## Windows 11 WSL2 Installation

FISSURE can be installed on Windows 11 using WSL2 (Windows Subsystem for Linux). Follow these steps:

1. Install WSL2 on Windows 11
2. Install a supported Linux distribution (Ubuntu recommended)
3. Follow the standard installation instructions for that Linux distribution
4. Be aware that direct hardware access may be limited in WSL2

To remove a WSL2 distribution:
```powershell
wsl --unregister <DistributionName>
```

Sources: [README.md:240]()

---

# Page: Hardware Requirements

# Hardware Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/TPMS_HackRF_Receive.py](Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/TPMS_HackRF_Receive.py)
- [UI/hardware_select.ui](UI/hardware_select.ui)
- [fissure/Dashboard/Backend.py](fissure/Dashboard/Backend.py)
- [fissure/Dashboard/Slots/HardwareSelectSlots.py](fissure/Dashboard/Slots/HardwareSelectSlots.py)
- [fissure/Dashboard/UI_Components/HardwareSelectDialog.py](fissure/Dashboard/UI_Components/HardwareSelectDialog.py)
- [fissure/callbacks/SensorNodeCallbacks.py](fissure/callbacks/SensorNodeCallbacks.py)
- [fissure/callbacks/SensorNodeCallbacksLT.py](fissure/callbacks/SensorNodeCallbacksLT.py)
- [fissure/utils/codes.py](fissure/utils/codes.py)
- [fissure/utils/hardware.py](fissure/utils/hardware.py)

</details>



This page documents the hardware requirements for the FISSURE framework, specifically focusing on supported Software-Defined Radio (SDR) devices, their configuration, and usage within the system. For information about installation and software dependencies, see [Installation and Setup](#3.0).

## Supported SDR Hardware

FISSURE is designed to work with a wide range of SDR hardware to provide flexibility for different RF analysis and attack scenarios. The system abstracts hardware details, enabling users to utilize various devices without changing core functionality.

### Supported Devices

The following table lists all SDR hardware officially supported by FISSURE:

| Hardware Type | Frequency Range (MHz) | Use Cases | Notes |
|---------------|------------------------|-----------|-------|
| USRP X3x0     | 10-6000 (varies by daughterboard) | General purpose, high performance | Requires daughterboard (CBX-120, SBX-120, UBX-160, WBX-120, TwinRX) |
| USRP B2x0     | 70-6000 | General purpose | Popular for most applications |
| HackRF        | 1-6000 | Portable applications | Half-duplex operation |
| RTL2832U      | 64-1700 | Low-cost reception | Receive-only |
| 802.11x Adapter | Varies | WiFi-specific applications | For monitoring/injecting 802.11 traffic |
| USRP B20xmini | 70-6000 | Portable applications | Compact USRP |
| LimeSDR       | 1-3800 | General purpose | Full-duplex operation |
| bladeRF       | 280-3800 | General purpose | Good mid-range option |
| PlutoSDR      | 325-3800 | Educational, portable | Affordable full-duplex option |
| USRP2         | Varies by daughterboard | Legacy applications | Older USRP model |
| USRP N2xx     | Varies by daughterboard | Network-based applications | Requires daughterboard |
| bladeRF 2.0   | 70-6000 | High-performance applications | Advanced bladeRF model |
| USRP X410     | 1-7200 | High-performance applications | Requires ZBX daughterboard |
| RSPduo        | 0.001-2000 | Receive-only applications | SDRplay device |
| RSPdx         | 0.001-2000 | Receive-only applications | SDRplay device |
| RSPdx R2      | 0.001-2000 | Receive-only applications | SDRplay device |

Sources: [fissure/utils/hardware.py:16-35](), [fissure/utils/hardware.py:247-447]()

### Hardware Identification Flow

The following diagram illustrates how FISSURE identifies and manages hardware in the system:

```mermaid
flowchart TD
    SN["Sensor Node"] -->|"1. Scan"| HW["Hardware Scanner"]
    
    HW -->|"2. Detect"| USRP["USRP Devices"]
    HW -->|"2. Detect"| HackRF["HackRF Devices"]
    HW -->|"2. Detect"| RTL["RTL2832U Devices"]
    HW -->|"2. Detect"| Other["Other SDR Devices"]
    
    USRP -->|"3. Identify"| USRP_ID["findX310()
    findB2x0()
    findB205mini()
    findUSRP2()
    findUSRP_N2xx()
    findX410()"]
    
    HackRF -->|"3. Identify"| HackRF_ID["findHackRF()"]
    RTL -->|"3. Identify"| RTL_ID["findRTL2832U()"]
    Other -->|"3. Identify"| Other_ID["findLimeSDR()
    find_bladeRF()
    find_bladeRF2()
    findPlutoSDR()
    findRSPduo()
    findRSPdx()
    findRSPdxR2()"]
    
    USRP_ID -->|"4. Return"| HDW_ID["Hardware Information
    - Type
    - UID
    - Radio Name
    - Serial
    - Network Interface
    - IP Address
    - Daughterboard"]
    
    HackRF_ID -->|"4. Return"| HDW_ID
    RTL_ID -->|"4. Return"| HDW_ID
    Other_ID -->|"4. Return"| HDW_ID
    
    HDW_ID -->|"5. Configure"| SYSTEM["FISSURE System"]
```

Sources: [fissure/Dashboard/Slots/HardwareSelectSlots.py:810-887](), [fissure/utils/hardware.py:450-494]()

## Sensor Node Hardware Configuration

In FISSURE, hardware is configured through Sensor Nodes, which can be local or remote. Each sensor node can have multiple hardware devices configured for different functions.

### Sensor Node Architecture

```mermaid
flowchart TD
    DB["Dashboard UI"] <-->|"ZMQ/TCP"| HF["HiprFisr Server"]
    
    HF <-->|"ZMQ/TCP/Meshtastic"| SN1["Sensor Node 1"]
    HF <-->|"ZMQ/TCP/Meshtastic"| SN2["Sensor Node 2"]
    HF <-->|"ZMQ/TCP/Meshtastic"| SN3["Sensor Node N..."]
    
    SN1 <-->|"Controls"| HW1["SDR Hardware
    (TSI Function)"]
    SN1 <-->|"Controls"| HW2["SDR Hardware
    (PD Function)"]
    SN1 <-->|"Controls"| HW3["SDR Hardware
    (Attack Function)"]
    SN1 <-->|"Controls"| HW4["SDR Hardware
    (IQ Function)"]
    
    SN2 <-->|"Controls"| HW5["SDR Hardware"]
    SN3 <-->|"Controls"| HW6["SDR Hardware"]
    
    subgraph "Hardware Configuration"
        HW1
        HW2
        HW3
        HW4
        HW5
        HW6
    end
```

Sources: [fissure/Dashboard/UI_Components/HardwareSelectDialog.py:93-155](), [fissure/Dashboard/Slots/HardwareSelectSlots.py:35-141]()

### Function-Specific Hardware

FISSURE allows configuring hardware for specific functions:

1. **TSI (Target Signal Identification)** - Hardware used for signal detection and identification
2. **PD (Protocol Discovery)** - Hardware dedicated to protocol analysis
3. **Attack** - Hardware used for executing attacks against RF systems
4. **IQ** - Hardware for recording and playing back IQ data samples
5. **Archive** - Hardware for accessing archived data

Each sensor node can have different hardware configured for these functions, or the same hardware can be used for multiple functions.

Sources: [fissure/Dashboard/UI_Components/HardwareSelectDialog.py:121-155](), [fissure/Dashboard/Slots/HardwareSelectSlots.py:244-433]()

## Hardware Connectivity Options

FISSURE supports different connectivity options for hardware, which are configured in the Sensor Node Configuration dialog.

### Local vs. Remote Hardware

Hardware can be configured as either:

1. **Local** - Connected directly to the computer running the sensor node
2. **Remote** - Connected to a different computer and accessed over the network

Note that only one sensor node can be configured as local, while multiple remote sensor nodes can be used simultaneously.

### Network Connectivity Types

For remote sensor nodes, FISSURE supports multiple network connectivity options:

```mermaid
flowchart TD
    SN["Sensor Node"] --> NT["Network Type"]
    
    NT --> IP["IP-Based"]
    NT --> MS["Meshtastic"]
    NT --> SR["Serial"]
    
    IP --> IPConfig["Configuration:
    - IP Address
    - Message Port
    - Heartbeat Port"]
    
    MS --> MSConfig["Configuration:
    - Serial Port
    - Baud Rate"]
    
    SR --> SRConfig["Configuration:
    - Serial Port
    - Baud Rate"]
    
    IPConfig --> Connect["Connect to Sensor Node"]
    MSConfig --> Connect
    SRConfig --> Connect
```

Sources: [fissure/Dashboard/UI_Components/HardwareSelectDialog.py:184-204](), [fissure/Dashboard/Backend.py:459-477]()

## Hardware Discovery Process

### Scanning for Hardware

FISSURE includes a hardware discovery process that scans for connected SDR devices. The scanning process is initiated from the Sensor Node Configuration dialog and populates tables with detected hardware.

The hardware scanning process works as follows:

```mermaid
sequenceDiagram
    participant User
    participant UI as "Hardware Select Dialog"
    participant Scanner as "Hardware Scanner"
    participant SDR as "SDR Hardware"
    
    User->>UI: Click "Scan" button
    UI->>Scanner: scanHardware()
    Scanner->>SDR: probe for hardware
    Scanner->>Scanner: findX310()
    Scanner->>Scanner: findB2x0()
    Scanner->>Scanner: findHackRF()
    Scanner->>Scanner: findRTL2832U()
    Scanner->>Scanner: findLimeSDR()
    Scanner->>Scanner: find_bladeRF()
    Scanner->>Scanner: findPlutoSDR()
    Scanner->>Scanner: (other hardware types)
    SDR-->>Scanner: return device information
    Scanner-->>UI: return scan results
    UI-->>User: display scan results in table
    
    Note over User,SDR: User can then select hardware and assign it to specific functions (TSI, PD, Attack, IQ, Archive)
```

Sources: [fissure/Dashboard/Slots/HardwareSelectSlots.py:810-887](), [fissure/callbacks/SensorNodeCallbacksLT.py:280-333]()

### Hardware Probing

After hardware is detected, users can probe specific devices to get detailed information:

```mermaid
flowchart TD
    User["User"] -->|"1. Select Device"| Table["Scan Results Table"]
    Table -->|"2. Click Probe"| Probe["probeHardware()"]
    
    Probe -->|"3. Probe by Type"| USRP_X3["probeUSRP_X3x0()"]
    Probe -->|"3. Probe by Type"| USRP_B2["probeUSRP_B2x0()"]
    Probe -->|"3. Probe by Type"| HackRF["probeHackRF()"]
    Probe -->|"3. Probe by Type"| Others["(other probe functions)"]
    
    USRP_X3 -->|"4. Return Details"| Results["Hardware Details"]
    USRP_B2 -->|"4. Return Details"| Results
    HackRF -->|"4. Return Details"| Results
    Others -->|"4. Return Details"| Results
    
    Results -->|"5. Display"| Output["Dialog with Hardware Information"]
```

Sources: [fissure/callbacks/SensorNodeCallbacksLT.py:190-278](), [fissure/utils/hardware.py:534-563]()

## Hardware Requirements by Function

Different FISSURE functions have specific hardware requirements:

### Target Signal Identification (TSI)

TSI functionality uses SDR hardware to sweep across frequency ranges looking for signals of interest. For optimal TSI performance:

- **Recommended Hardware**: USRP X3x0, USRP B2x0, or HackRF
- **Frequency Range**: Should cover the bands of interest
- **Sample Rate**: Higher sample rates provide better detection of short-duration signals

### Protocol Discovery (PD)

Protocol Discovery uses SDR hardware to capture and analyze protocol details. For optimal PD performance:

- **Recommended Hardware**: Any SDR with appropriate frequency coverage
- **Frequency Accuracy**: Stable frequency reference is important
- **Sample Rate**: Must be sufficient to capture the full bandwidth of the protocol

### Attack Execution

Attack functionality may require specific hardware depending on the target:

- **WiFi Attacks**: 802.11x adapter or compatible SDR
- **TPMS Attacks**: RTL2832U, HackRF, or other SDR covering 315/433 MHz
- **General RF Attacks**: Hardware with transmit capability (not RTL2832U or RSP devices)

Example TPMS hardware configuration from the codebase:

```
Frequency: 315e6 (or 433920000/433e6)
Hardware: HackRF or RTL2832U
Gain: 76
Sample Rate: 1e6
```

Sources: [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/TPMS_HackRF_Receive.py:20-22]()

### IQ Data Operations

IQ data recording and playback requires:

- **Hardware**: Any supported SDR with receive capability
- **Storage**: Sufficient disk space for IQ sample files
- **Performance**: Computer with adequate RAM and CPU for real-time processing

## Recommended Hardware Setups

Based on the codebase and hardware capabilities, here are the recommended setups for different use cases:

### Basic Setup

- 1x HackRF or RTL2832U for basic RF exploration
- Local sensor node configuration
- Computer meeting minimum system requirements

### Standard Setup

- 1x USRP B210 for general-purpose RF work
- 1x HackRF for portable/field operations
- 1x 802.11x adapter for WiFi-specific operations
- Mix of local and remote sensor nodes

### Advanced Setup

- 1x USRP X310 with UBX-160 daughterboard for wide frequency coverage
- 1x bladeRF 2.0 for secondary operations
- 1x HackRF for portable operations
- 1x RTL2832U for dedicated monitoring
- 1x 802.11x adapter for WiFi operations
- Multiple remote sensor nodes with Meshtastic connectivity

## Hardware Configuration Process

The typical workflow for configuring hardware in FISSURE is:

1. Open the Sensor Node Configuration dialog
2. Select Local or Remote mode for the sensor node
3. Configure network settings (for remote nodes)
4. Click Scan to discover hardware
5. Select hardware from scan results and assign to specific functions (TSI, PD, Attack, IQ, Archive)
6. Connect to the sensor node
7. Verify hardware functionality through the FISSURE dashboard

This process enables FISSURE to establish connections to the hardware and use it for the various RF analysis and attack functions.

Sources: [fissure/Dashboard/UI_Components/HardwareSelectDialog.py:30-46](), [fissure/Dashboard/UI_Components/HardwareSelectDialog.py:457-550]()

---

# Page: Configuration Files

# Configuration Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UI/Style_Sheets/custom.css](UI/Style_Sheets/custom.css)
- [UI/Style_Sheets/dark.css](UI/Style_Sheets/dark.css)
- [UI/Style_Sheets/light.css](UI/Style_Sheets/light.css)
- [UI/custom_color.ui](UI/custom_color.ui)
- [fissure/Dashboard/Slots/ArchiveTabSlots.py](fissure/Dashboard/Slots/ArchiveTabSlots.py)
- [fissure/Sensor_Node/Import_Export_Files/test.yaml](fissure/Sensor_Node/Import_Export_Files/test.yaml)
- [fissure/Sensor_Node/Sensor_Node_Config/default.yaml](fissure/Sensor_Node/Sensor_Node_Config/default.yaml)
- [fissure/Server/HiprFisr.py](fissure/Server/HiprFisr.py)
- [fissure/callbacks/DashboardCallbacksLT.py](fissure/callbacks/DashboardCallbacksLT.py)
- [fissure/callbacks/HiprFisrCallbacksLT.py](fissure/callbacks/HiprFisrCallbacksLT.py)
- [fissure/comms/FissureMeshtasticNode.py](fissure/comms/FissureMeshtasticNode.py)

</details>



This page documents the configuration file system in FISSURE, covering their purpose, format, location, and how they are used by different components of the framework. For information about setting up specific components, refer to [Hardware Requirements](#3.1).

## Overview

FISSURE uses YAML configuration files to define settings for the entire framework, including the HiprFisr server, sensor nodes, communication protocols, hardware interfaces, and component behavior. These configurations allow FISSURE to be highly customizable while maintaining a consistent structure across deployments.

```mermaid
graph TD
    subgraph "Configuration Sources"
        YAMLConfig["YAML Configuration Files"]
        DefaultConfig["Default Configuration"]
        UISettings["UI-Generated Settings"]
    end

    subgraph "Components"
        HiprFisr["HiprFisr Server"]
        SensorNodes["Sensor Nodes"]
        Dashboard["Dashboard UI"]
    end

    YAMLConfig --> HiprFisr
    DefaultConfig --> HiprFisr
    HiprFisr --> SensorNodes
    UISettings --> Dashboard --> HiprFisr
    HiprFisr -- "Configuration Updates" --> SensorNodes
```

Sources: [fissure/Server/HiprFisr.py:170-178](), [fissure/Sensor_Node/Sensor_Node_Config/default.yaml]()

## Configuration File Structure

FISSURE configuration files use YAML format with a hierarchical structure. The primary configuration categories include:

1. **Sensor Node Configuration**: Settings for each sensor node
2. **Server Configuration**: Settings for the HiprFisr server
3. **Communication Settings**: Network parameters for component communication
4. **Hardware Settings**: Radio device configurations
5. **Logging Configuration**: Console and file logging settings

### Sensor Node Configuration Format

The default sensor node configuration defines all parameters needed for operation:

```mermaid
graph TD
    SensorNode["Sensor Node"] --> MainSettings
    SensorNode --> HardwareConfigs
    SensorNode --> NetworkSettings
    SensorNode --> OperationalSettings

    MainSettings --> Nickname["Nickname"]
    MainSettings --> Location["Location"]
    MainSettings --> Notes["Notes"]
    MainSettings --> EnabledStatus["Enabled/Disabled Status"]

    HardwareConfigs --> IQSettings["IQ Hardware Settings"]
    HardwareConfigs --> TSISettings["TSI Hardware"]
    HardwareConfigs --> PDSettings["PD Hardware"]
    HardwareConfigs --> AttackSettings["Attack Hardware"]
    HardwareConfigs --> ArchiveSettings["Archive Hardware"]

    NetworkSettings --> IPAddress["IP Address"]
    NetworkSettings --> NetworkType["Network Type"]
    NetworkSettings --> Ports["Heartbeat/Message Ports"]
    NetworkSettings --> MeshtasticSettings["Meshtastic Settings"]

    OperationalSettings --> Autorun["Autorun Settings"]
    OperationalSettings --> GPSSettings["GPS Configuration"]
    OperationalSettings --> LoggingSettings["Logging Levels"]
```

Sources: [fissure/Sensor_Node/Sensor_Node_Config/default.yaml](), [fissure/Sensor_Node/Import_Export_Files/test.yaml]()

## Key Configuration Files

### Default Sensor Node Configuration

The default sensor node configuration file (`default.yaml`) provides the template for all sensor nodes. It contains all required parameters with default values:

```yaml
Sensor Node:
     archive: ''
     attack: ''
     autorun: false
     autorun_delay_seconds: 3
     console_logging_level: 'INFO'     
     enabled_disabled: enabled
     file_logging_level: 'DEBUG'
     gps:
          gps_autostart: false
          gps_tak_beacon: false            # Beacons to HIPRFISR, forwards to TAK
          gps_position:                    # Default starting position
               latitude: 40.712776
               longitude: -74.005974
               altitude: 10.5
          gps_source: Meshtastic           # gpsd or Meshtastic
          gps_update_interval_seconds: 20  # 300
          gpsd_serial_port: '/dev/ttyACM0'
     hb_port: '5051'     
     ip_address: '127.0.0.1'               # '127.0.0.1' for local, anything else for remote
     iq:
          0:
               daughterboard: ''
               ip_address: ''
               network_interface: ''
               radio_name: ''
               serial: ''
               type: ''
               uid: ''
     local_remote: local                   # Does not need to be set, updated during init, "remote" or "local"
     location: Location text
     msg_port: '5052'
     network_type: IP                      # "IP" or "Meshtastic"
     nickname: Local Sensor Node           # "Local Sensor Node" for local, anything else for remote
     notes: Notes text
     pd: ''
     meshtastic_serial_port: '/dev/ttyACM0'
     meshtastic_serial_baud_rate: '115200'
     tsi: ''
```

Sources: [fissure/Sensor_Node/Sensor_Node_Config/default.yaml]()

### Sensor Node Configuration Structure

Each sensor node can have individual settings. These are typically defined in a hierarchical structure as seen in the test configuration file:

```yaml
Sensor Node 1:
     archive:
          0:
               daughterboard: ''
               ip_address: ''
               network_interface: ''
               radio_name: ''
               serial: 30AD2E1
               type: USRP B2x0
               uid: ''
     attack:
          # Similar structure as archive
     autorun: true
     autorun_delay_seconds: 3.0
     console_logging_level: true
     # ...other settings
```

Sources: [fissure/Sensor_Node/Import_Export_Files/test.yaml]()

## Configuration Parameter Groups

### Network Configuration

| Parameter | Description | Default |
|-----------|-------------|---------|
| `ip_address` | IP address for network communication | '127.0.0.1' |
| `hb_port` | Port for heartbeat messages | '5051' |
| `msg_port` | Port for command messages | '5052' |
| `network_type` | Type of network connection (IP or Meshtastic) | 'IP' |
| `local_remote` | Specifies if node is local or remote | 'local' |

Sources: [fissure/Sensor_Node/Sensor_Node_Config/default.yaml:20-37]()

### Hardware Configuration

Hardware settings are defined for each function (IQ, TSI, PD, Attack, Archive) with the following structure:

| Parameter | Description |
|-----------|-------------|
| `type` | Type of hardware (e.g., "USRP B2x0") |
| `serial` | Serial number of the device |
| `ip_address` | IP address for network-connected hardware |
| `radio_name` | Name of the radio device |
| `daughterboard` | Daughterboard configuration |
| `network_interface` | Network interface name |
| `uid` | Unique identifier for the device |

Sources: [fissure/Sensor_Node/Sensor_Node_Config/default.yaml:22-31](), [fissure/Sensor_Node/Import_Export_Files/test.yaml:3-57]()

### GPS Configuration

| Parameter | Description | Default |
|-----------|-------------|---------|
| `gps_autostart` | Whether GPS should start automatically | false |
| `gps_tak_beacon` | Enables beaconing to TAK | false |
| `gps_position` | Default position (latitude, longitude, altitude) | 40.712776, -74.005974, 10.5 |
| `gps_source` | Source of GPS data (gpsd or Meshtastic) | 'Meshtastic' |
| `gps_update_interval_seconds` | Interval between GPS updates | 20 |
| `gpsd_serial_port` | Serial port for gpsd connection | '/dev/ttyACM0' |

Sources: [fissure/Sensor_Node/Sensor_Node_Config/default.yaml:9-19]()

### Operational Settings

| Parameter | Description | Default |
|-----------|-------------|---------|
| `autorun` | Whether autorun is enabled | false |
| `autorun_delay_seconds` | Delay between autorun executions | 3 |
| `console_logging_level` | Level for console logging | 'INFO' |
| `file_logging_level` | Level for file logging | 'DEBUG' |
| `enabled_disabled` | Whether the sensor node is enabled | 'enabled' |

Sources: [fissure/Sensor_Node/Sensor_Node_Config/default.yaml:4-9](), [fissure/Sensor_Node/Sensor_Node_Config/default.yaml:5-8]()

### Meshtastic Communication Settings

| Parameter | Description | Default |
|-----------|-------------|---------|
| `meshtastic_serial_port` | Serial port for Meshtastic device | '/dev/ttyACM0' |
| `meshtastic_serial_baud_rate` | Baud rate for serial connection | '115200' |

Sources: [fissure/Sensor_Node/Sensor_Node_Config/default.yaml:38-39]()

## Configuration Loading Process

The FISSURE framework loads configuration at startup through the following process:

```mermaid
sequenceDiagram
    participant HiprFisr
    participant Utils as "fissure.utils"
    participant YAMLFile as "YAML Config Files"
    participant SensorNode
    
    HiprFisr->>Utils: get_fissure_config()
    Utils->>YAMLFile: Load configuration
    YAMLFile-->>Utils: Return YAML data
    Utils-->>HiprFisr: Return settings dictionary
    
    HiprFisr->>HiprFisr: update_logging_levels()
    
    note over HiprFisr: Initialize components with config
    
    HiprFisr->>SensorNode: Initialize with config
    
    note over HiprFisr,SensorNode: Configuration propagated to all components
```

Sources: [fissure/Server/HiprFisr.py:170-178](), [fissure/Server/HiprFisr.py:689-720]()

## Configuration Access Methods

### Direct Access in HiprFisr

The HiprFisr server accesses configuration directly from loaded settings:

```python
# Load settings from Fissure Config YAML
self.settings = fissure.utils.get_fissure_config()

# Update Logging Levels
fissure.utils.update_logging_levels(
    self.logger, 
    self.settings["console_logging_level"], 
    self.settings["file_logging_level"]
)
```

Sources: [fissure/Server/HiprFisr.py:170-178]()

### Configuration Update Process

The configuration can be updated dynamically, and changes are propagated to components:

```mermaid
flowchart TD
    UI["Dashboard UI"] -->|"User Configures Settings"| ConfigUpdate["Configuration Update"]
    ConfigUpdate -->|"Callback: updateLoggingLevels"| HiprFisr
    HiprFisr -->|"Forward Updates"| SensorNodes["Sensor Nodes"]
    HiprFisr -->|"Forward Updates"| PD["Protocol Discovery"]
    HiprFisr -->|"Forward Updates"| TSI["Target Signal Identifier"]
    
    subgraph "Configuration Update Flow"
        UpdateMessage["Create Message with New Parameters"] --> SendCommand["Send Command Message"]
        SendCommand --> ApplySettings["Apply Settings"]
    end
```

Sources: [fissure/Server/HiprFisr.py:689-720]()

## Sensor Node Configuration Management

Sensor node configurations can be managed through several mechanisms:

1. **Direct YAML file editing**
2. **Dashboard UI** - The UI provides interfaces to edit configuration settings
3. **Configuration callbacks** - Used to retrieve and update settings remotely

### Configuration Callback Flow

```mermaid
sequenceDiagram
    participant Dashboard
    participant HiprFisr
    participant SensorNode
    
    Dashboard->>HiprFisr: recallInfoMeshtasticLT(tab_index)
    HiprFisr->>SensorNode: Forward recall request
    SensorNode-->>HiprFisr: recallInfoMeshtasticReturnLT(settings)
    HiprFisr-->>Dashboard: Forward settings
    Dashboard->>Dashboard: Update UI with settings
    
    Dashboard->>HiprFisr: Update configuration
    HiprFisr->>SensorNode: Apply new configuration
```

Sources: [fissure/callbacks/HiprFisrCallbacksLT.py:103-115](), [fissure/callbacks/DashboardCallbacksLT.py:49-64]()

## Configuration Style Settings

In addition to operational configurations, FISSURE also has UI style configurations:

- Style sheets for different UI themes (light, dark, custom)
- Color configurations for UI elements
- Layout and display settings

These style configurations are stored in CSS files and a custom color configuration dialog.

Sources: [UI/Style_Sheets/custom.css](), [UI/Style_Sheets/light.css](), [UI/Style_Sheets/dark.css](), [UI/custom_color.ui]()

## Best Practices for Configuration Files

1. **Use the Default Template**: Start with the default configuration file when creating new sensor node configurations
2. **Validate Hardware Settings**: Ensure hardware settings match your physical devices
3. **Network Configuration**: Carefully configure IP addresses and ports for proper communication
4. **Keep Backups**: Maintain backups of working configuration files
5. **Use Named Sensor Nodes**: Give descriptive names to sensor nodes for easier identification
6. **Document Custom Settings**: Add notes to explain any custom configuration choices

## Troubleshooting Configuration Issues

| Issue | Potential Cause | Solution |
|-------|----------------|----------|
| Component not connecting | Incorrect IP or port | Verify network settings in configuration |
| Hardware not detected | Missing or incorrect hardware configuration | Check hardware settings, especially type and serial numbers |
| Missing data in UI | Configuration not being loaded properly | Check for YAML syntax errors in configuration files |
| Communication errors | Network type mismatch | Ensure network_type matches the physical setup (IP or Meshtastic) |
| GPS not working | Incorrect GPS settings | Verify GPS configuration, especially serial port and source |

## Conclusion

Configuration files are a critical part of the FISSURE framework, enabling flexible setup of sensor nodes, communication protocols, and hardware interfaces. Understanding their structure and usage is essential for effectively deploying and managing FISSURE installations. The YAML-based configuration system provides a clear, hierarchical approach to managing the complex settings required for RF signal analysis and exploitation.

---

# Page: Dashboard

# Dashboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Archive/TPMS_Good_315_1MSps_padding.iq](Archive/TPMS_Good_315_1MSps_padding.iq)
- [UI/FissureDashboard.ui](UI/FissureDashboard.ui)
- [UI/options.ui](UI/options.ui)
- [YAML/User Configs/default.yaml](YAML/User Configs/default.yaml)
- [docs/RTD/_build/doctrees/environment.pickle](docs/RTD/_build/doctrees/environment.pickle)
- [docs/RTD/_build/doctrees/pages/operation.doctree](docs/RTD/_build/doctrees/pages/operation.doctree)
- [docs/RTD/_build/html/_sources/pages/operation.rst.txt](docs/RTD/_build/html/_sources/pages/operation.rst.txt)
- [docs/RTD/_build/html/pages/operation.html](docs/RTD/_build/html/pages/operation.html)
- [docs/RTD/_build/html/searchindex.js](docs/RTD/_build/html/searchindex.js)
- [docs/RTD/pages/operation.rst](docs/RTD/pages/operation.rst)
- [fissure/Dashboard/Frontend.py](fissure/Dashboard/Frontend.py)
- [fissure/Dashboard/Slots/MenuBarSlots.py](fissure/Dashboard/Slots/MenuBarSlots.py)
- [fissure/Dashboard/UI_Components/Qt5.py](fissure/Dashboard/UI_Components/Qt5.py)

</details>



The Dashboard is the primary user interface for the FISSURE framework. It provides a centralized graphical environment that allows users to interact with all aspects of the system, from configuring sensor nodes and hardware to performing signal analysis, protocol discovery, and attack execution. This document describes the Dashboard's architecture, user interface components, and core functionality.

## 1. Dashboard Architecture

The Dashboard follows a Model-View-Controller (MVC) architecture with clear separation between UI components, application logic, and event handling.

### Diagram: Dashboard Architecture

```mermaid
graph TD
    subgraph "Dashboard"
        FE["Frontend (UI)"]
        BE["Backend (Logic)"]
        SIG["Signals"]
        SLOT["Slots"]
    end
    
    USER["User"] --> FE
    FE <--> SIG
    SIG --> SLOT
    SLOT --> BE
    BE <--> HIPRFISR["HIPRFISR Server"]
    HIPRFISR <--> SN["Sensor Nodes"]
    
    BE <--> DB[(Library Database)]
    
    FE --> UICOMP["UI Components"]
    UICOMP --> MPL["MPL Canvas"]
    UICOMP --> QT["Qt Widgets"]
    
    SLOT --> TAB["Tab-Specific Slots"]
    TAB --> TSI["TSITabSlots"]
    TAB --> PD["PDTabSlots"]
    TAB --> ATTACK["AttackTabSlots"]
    TAB --> IQ["IQDataTabSlots"]
    TAB --> ARCHIVE["ArchiveTabSlots"]
    TAB --> SN_SLOTS["SensorNodesTabSlots"]
    TAB --> LIB["LibraryTabSlots"]
    TAB --> LOG["LogTabSlots"]
    TAB --> MENU["MenuBarSlots"]
    TAB --> STATUS["StatusBarSlots"]
    TAB --> TOP["TopBarSlots"]
```

Sources: [fissure/Dashboard/Frontend.py:1-192](), [fissure/Dashboard/Slots/MenuBarSlots.py:1-26]()

### Key Components

1. **Frontend**: The main UI class that creates and manages all visual elements
2. **Backend**: Handles application logic, data processing, and system communication
3. **Signals**: Manages signal propagation for asynchronous events
4. **Slots**: Event handlers that respond to user interactions and system events
5. **UI Components**: Specialized widgets and canvases for data visualization
6. **Tab-Specific Slots**: Dedicated event handlers for each functional tab

## 2. Dashboard Initialization Process

When the Dashboard launches, it follows a structured initialization sequence to set up the UI, establish connections, and prepare the system for operation.

### Diagram: Dashboard Initialization Flow

```mermaid
sequenceDiagram
    participant User
    participant Frontend
    participant Backend
    participant HIPRFISR
    participant SensorNodes
    
    User->>Frontend: Launch Dashboard
    Frontend->>Frontend: Display Splash Screen
    Frontend->>Frontend: Initialize UI
    Frontend->>Frontend: Initialize Signals
    Frontend->>Backend: Create Backend
    Backend->>Backend: Load Settings
    Backend->>Backend: Set Logging Levels
    Frontend->>Frontend: Setup Status Bar
    
    alt Auto Connect Enabled
        Frontend->>HIPRFISR: Connect to HIPRFISR
        HIPRFISR->>SensorNodes: Get Available Nodes
        SensorNodes-->>HIPRFISR: Return Node List
        HIPRFISR-->>Frontend: Return Node Info
        Frontend->>Frontend: Initialize Tabs
    else Manual Connect
        Frontend->>Frontend: Initialize Tabs (Limited)
        User->>Frontend: Connect to HIPRFISR
        Frontend->>HIPRFISR: Connect Request
    end
    
    Frontend->>Frontend: Apply Color Mode
    Frontend->>User: Show Dashboard
```

Sources: [fissure/Dashboard/Frontend.py:66-191]()

## 3. User Interface Components

The Dashboard UI is organized into several key areas that provide access to different functionalities of the FISSURE framework.

### Diagram: Dashboard UI Structure

```mermaid
graph TD
    Dashboard["Dashboard Window"]
    
    Dashboard --> MenuBar["Menu Bar"]
    Dashboard --> TopBar["Top Bar"]
    Dashboard --> TabWidget["Tab Widget"]
    Dashboard --> StatusBar["Status Bar"]
    
    MenuBar --> FileMenu["File Menu"]
    MenuBar --> ViewMenu["View Menu"]
    MenuBar --> OptionsMenu["Options Menu"]
    MenuBar --> StandaloneMenu["Standalone Menu"]
    MenuBar --> ToolsMenu["Tools Menu"]
    MenuBar --> HelpMenu["Help Menu"]
    
    TopBar --> SensorButtons["Sensor Node Buttons"]
    TopBar --> SystemButton["System Button"]
    
    TabWidget --> AutomationTab["Automation Tab"]
    TabWidget --> TSITab["TSI Tab"]
    TabWidget --> PDTab["PD Tab"]
    TabWidget --> AttackTab["Attack Tab"]
    TabWidget --> IQTab["IQ Data Tab"]
    TabWidget --> ArchiveTab["Archive Tab"]
    TabWidget --> SensorNodesTab["Sensor Nodes Tab"]
    TabWidget --> LibraryTab["Library Tab"]
    TabWidget --> LogTab["Log Tab"]
    
    StatusBar --> StatusInfo["Status Information"]
    StatusBar --> NodeInfo["Node Information"]
    StatusBar --> HWInfo["Hardware Information"]
```

Sources: [fissure/Dashboard/Frontend.py:100-121](), [UI/FissureDashboard.ui:1-60]()

### Window Layout and Components

The Dashboard window has a default size of 1280x1024 pixels and consists of these main components:

1. **Menu Bar**: Provides access to various tools, options, and configurations
2. **Top Bar**: Contains sensor node buttons for configuring and selecting hardware
3. **Tab Widget**: Organizes functionality into specialized tabs
4. **Status Bar**: Displays system status and information

## 4. Dashboard Tabs

The Dashboard organizes its functionality into specialized tabs, each providing access to different capabilities of the FISSURE framework.

| Tab Name | Purpose | Key Features |
|----------|----------|-------------|
| Automation | Controls system automation | Manual mode, Discovery mode, Target mode, Custom mode |
| TSI | Target Signal Identification | Signal detection, conditioning, feature extraction, classification |
| PD | Protocol Discovery | Demodulation, bit slicing, data viewing, dissection, sniffing |
| Attack | Attack execution | Single-stage attacks, multi-stage attacks, packet crafting, fuzzing |
| IQ Data | IQ data management | Recording, playback, inspection, manipulation, analysis |
| Archive | Archive management | Downloading datasets, replaying archived signals |
| Sensor Nodes | Sensor node management | Node configuration, file management, autorun playlists |
| Library | Resource management | Browsing, searching, and managing system resources |
| Log | System logging | Displaying system logs and messages |

Sources: [fissure/Dashboard/Frontend.py:192-882]()

## 5. Tabs Initialization

Each tab is initialized separately with specific configurations and components. The initialization happens in the `__init2__` method after a connection to HIPRFISR is established.

### Tab Initialization Process

```mermaid
flowchart TD
    Init2["__init2__()"] --> CheckLib{{"Library Available?"}}
    
    CheckLib -->|Yes| InitTabs["Initialize All Tabs"]
    CheckLib -->|No| Skip["Skip Tab Initialization"]
    
    InitTabs --> InitAuto["__init_Automation__()"]
    InitTabs --> InitTSI["__init_TSI__()"]
    InitTabs --> InitPD["__init_PD__()"]
    InitTabs --> InitAttack["__init_Attack__()"]
    InitTabs --> InitIQ["__init_IQ__()"]
    InitTabs --> InitArchive["__init_Archive__()"]
    InitTabs --> InitSensorNodes["__init_Sensor_Nodes__()"]
    InitTabs --> InitLibrary["__init_Library__()"]
    
    InitAuto --> SetupUI["Set up tab-specific UI components"]
    InitTSI --> LoadDefaults["Load default values"]
    InitPD --> ConfigureTables["Configure tables and widgets"]
    InitAttack --> SetupAttackList["Set up attack list and templates"]
    InitIQ --> ConfigureCanvases["Configure Matplotlib canvases"]
    InitArchive --> PopulateArchive["Populate archive data"]
    InitSensorNodes --> SetupTreeViews["Set up file tree views"]
    InitLibrary --> LoadProtocols["Load protocols and resources"]
```

Sources: [fissure/Dashboard/Frontend.py:169-192](), [fissure/Dashboard/Frontend.py:193-882]()

## 6. Style and Appearance

The Dashboard supports different color modes and styling options to customize the user interface.

### Style Sheet Management

The Dashboard uses CSS-like style sheets to define its appearance. The style sheet management is primarily handled by the `MenuBarSlots.py` module, which provides functions for setting light mode, dark mode, or custom color schemes.

```mermaid
flowchart TD
    setStyleSheet["setStyleSheet()"] --> Mode{{"Style Mode?"}}
    
    Mode -->|"light"| LightMode["__lightMode__()"]
    Mode -->|"dark"| DarkMode["__darkMode__()"]
    Mode -->|"custom"| CustomMode["__customMode__()"]
    Mode -->|"random"| RandomMode["__customMode__(random=True)"]
    
    LightMode --> UpdateSettings["Update Settings Dictionary"]
    DarkMode --> UpdateSettings
    CustomMode --> Dialog["Show CustomColor Dialog"]
    RandomMode --> GenerateRandom["Generate Random Colors"]
    
    Dialog -->|"Apply"| UpdateSettings
    Dialog -->|"Cancel"| Return["Return without changes"]
    
    GenerateRandom --> UpdateSettings
    
    UpdateSettings --> UpdateStylesheet["Update Stylesheet with Settings"]
    UpdateStylesheet --> ApplyStylesheet["Apply Stylesheet to UI"]
    ApplyStylesheet --> RefreshWidgets["Refresh Custom Widgets"]
```

Sources: [fissure/Dashboard/Slots/MenuBarSlots.py:36-313]()

The style system supports:
- Light mode (default)
- Dark mode
- Custom color schemes
- Random color generation

## 7. Sensor Node Management

The Dashboard allows configuration and management of sensor nodes, which are responsible for interfacing with hardware devices and executing operations.

### Sensor Node Configuration

The top bar of the Dashboard contains buttons for configuring and selecting sensor nodes. These buttons provide access to the sensor node configuration window, which allows users to:

1. Configure local or remote sensor nodes
2. Scan for connected hardware
3. Assign hardware to components
4. Set up network connections
5. Manage files on sensor nodes
6. Configure autorun playlists

Sources: [fissure/Dashboard/Frontend.py:106-120]()

## 8. Settings and Configuration

The Dashboard uses a settings dictionary to store and manage configuration options. These settings are loaded from and saved to YAML files.

### Key Settings

The default settings are stored in the `YAML/User Configs/default.yaml` file and include:

| Setting Category | Description | Example Settings |
|-----------------|-------------|------------------|
| Appearance | UI appearance settings | color_mode, color1-13, icon_style |
| Communication | Communication ports and addresses | dashboard_hiprfisr_dealer_port, dashboard_pub_port |
| Hardware | Hardware configurations | sensor_node1, sensor_node2, etc. |
| Automation | Automation settings | startup_automation_mode, SOI_trigger_mode |
| Logging | Logging levels and options | console_logging_level, file_logging_level |
| UI | UI settings | qt_scale_factor, remember_configuration |

Sources: [YAML/User Configs/default.yaml:1-180]()

### Options Dialog

The Dashboard provides an Options dialog for configuring various aspects of the system. The dialog is accessible from the Menu Bar and displays tab-specific settings.

![Options Dialog UI](UI/options.ui)

Sources: [UI/options.ui:1-100](), [fissure/Dashboard/Slots/MenuBarSlots.py:321-345]()

## 9. Communication and Integration

The Dashboard communicates with other components of the FISSURE framework using ZeroMQ (ZMQ) messaging.

### Communication Architecture

```mermaid
flowchart TD
    Dashboard --> HIPRFISR["HIPRFISR Server"]
    HIPRFISR --> TSI["Target Signal Identifier"]
    HIPRFISR --> PD["Protocol Discovery"]
    HIPRFISR --> SensorNode1["Sensor Node 1"]
    HIPRFISR --> SensorNode2["Sensor Node 2"]
    HIPRFISR --> SensorNodeN["Sensor Node N"]
    
    subgraph "Communication Channels"
        direction LR
        D_H["Dashboard-HIPRFISR"]
        H_SN["HIPRFISR-Sensor Node"]
        H_TSI["HIPRFISR-TSI"]
        H_PD["HIPRFISR-PD"]
    end
    
    Dashboard -.-> D_H
    HIPRFISR -.-> D_H
    HIPRFISR -.-> H_SN
    SensorNode1 -.-> H_SN
    SensorNode2 -.-> H_SN
    SensorNodeN -.-> H_SN
    HIPRFISR -.-> H_TSI
    TSI -.-> H_TSI
    HIPRFISR -.-> H_PD
    PD -.-> H_PD
    
    subgraph "Message Types"
        CMD["Commands"]
        DATA["Data"]
        STATUS["Status"]
        HB["Heartbeat"]
    end
    
    D_H -.-> CMD
    D_H -.-> STATUS
    H_SN -.-> CMD
    H_SN -.-> DATA
    H_SN -.-> STATUS
    H_SN -.-> HB
    H_TSI -.-> DATA
    H_PD -.-> DATA
```

Sources: [fissure/Dashboard/Frontend.py:39-42](), [YAML/User Configs/default.yaml:44-52]()

## 10. Custom UI Components

The Dashboard uses various custom UI components to enhance user interaction and data visualization.

### MPL Canvas

The Dashboard utilizes Matplotlib canvases for data visualization, embedded within the Qt interface. These canvases provide interactive plotting capabilities for signal data.

```python
from matplotlib.backends.backend_qt5agg import NavigationToolbar2QT
from fissure.Dashboard.UI_Components.MPL import MPL_IQCanvas, MPLCanvas, MPLTuningCanvas
```

Sources: [fissure/Dashboard/Frontend.py:21-22](), [fissure/Dashboard/Frontend.py:96-99]()

### Custom Dialogs

The Dashboard implements several custom dialog classes for various purposes:

1. `MyMessageBox`: A customizable message box with scrollable content
2. `CustomColor`: A dialog for configuring custom color schemes
3. `MiscChooser`: A multi-purpose combobox for selecting items
4. `NewSOI`: A dialog for creating new Signals of Interest

Sources: [fissure/Dashboard/UI_Components/Qt5.py:110-591]()

## Conclusion

The Dashboard is the central interface component of the FISSURE framework, providing access to all its capabilities through an intuitive graphical interface. Its modular architecture allows for easy extension and customization, while its communication infrastructure enables seamless integration with other system components.

For information about the HiprFisr server that the Dashboard communicates with, see the HiprFisr page. For details about Sensor Nodes that the Dashboard configures and manages, see the Sensor Nodes documentation.

---

# Page: TSI Tab

# TSI Tab

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Archive/TPMS_Good_315_1MSps_padding.iq](Archive/TPMS_Good_315_1MSps_padding.iq)
- [UI/FissureDashboard.ui](UI/FissureDashboard.ui)
- [UI/options.ui](UI/options.ui)
- [YAML/User Configs/default.yaml](YAML/User Configs/default.yaml)
- [fissure/Dashboard/Frontend.py](fissure/Dashboard/Frontend.py)
- [fissure/Dashboard/Slots/IQDataTabSlots.py](fissure/Dashboard/Slots/IQDataTabSlots.py)
- [fissure/Dashboard/Slots/MenuBarSlots.py](fissure/Dashboard/Slots/MenuBarSlots.py)
- [fissure/Dashboard/Slots/TSITabSlots.py](fissure/Dashboard/Slots/TSITabSlots.py)
- [fissure/Dashboard/UI_Components/Qt5.py](fissure/Dashboard/UI_Components/Qt5.py)
- [fissure/utils/library.py](fissure/utils/library.py)

</details>



The Target Signal Identification (TSI) tab is a core component of the FISSURE framework that enables users to detect, process, and analyze radio frequency (RF) signals. This tab provides tools for detecting signals of interest (SOIs), conditioning raw signal data, extracting features, and classifying signals based on their characteristics.

For information about protocol analysis after signal identification, see the [Protocol Discovery Tab](#4.2).

## Overview and Architecture

The TSI tab is designed with a workflow that follows the signal identification process from detection to classification:

```mermaid
flowchart TB
    A["RF Environment"] --> B["Detector"]
    B --> C["Conditioner"]
    C --> D["Feature Extractor"]
    D --> E["Classifier"]
    E --> F["Signal Classification Results"]
    
    subgraph "TSI Tab"
        B
        C
        D
        E
    end
    
    class A,F external
    classDef external fill:#f9f9f9,stroke:#666,stroke-width:1px,stroke-dasharray: 5 5
```

Sources: [fissure/Dashboard/Frontend.py:241-357]()

The TSI Tab consists of several main functional areas:

1. **Detector** - Identifies signals of interest in the RF spectrum
2. **Conditioner** - Processes detected signals to isolate and clean them
3. **Feature Extractor** - Analyzes conditioned signals to extract characteristic features
4. **Classifier** - Categorizes signals based on extracted features

Each of these components can be configured independently through dedicated sections in the TSI Tab interface.

## Detector Component

The Detector identifies potential signals of interest in the RF spectrum. It's the first step in the TSI workflow and is responsible for finding signals that stand out from the noise floor.

### Detector Types

The TSI Tab supports multiple detector implementations for different hardware platforms:

```mermaid
graph TB
    Detector["TSI Detector"] --> SweepDetector["Sweep-Based\nDetectors"]
    Detector --> SimulatorDetector["Simulator"]
    Detector --> IQFileDetector["IQ File"]
    
    SweepDetector --> USRPX3X0["wideband_x3x0.py"]
    SweepDetector --> USRPB2X0["wideband_b2x0.py"]
    SweepDetector --> HackRF["wideband_hackrf.py"]
    SweepDetector --> B20Xmini["wideband_b20xmini.py"]
    SweepDetector --> RTL2832U["wideband_rtl2832u.py"]
    SweepDetector --> LimeSDR["wideband_limesdr.py"]
    SweepDetector --> BladeRF["wideband_bladerf.py"]
    SweepDetector --> PlutoSDR["wideband_plutosdr.py"]
    SweepDetector --> USRPX410["wideband_usrp_x410.py"]
    SweepDetector --> RSPDUO["wideband_rspduo.py"]
    SweepDetector --> RSPDX["wideband_rspdx.py"]
    
    classDef detector fill:#f9f9f9,stroke:#333,stroke-width:1px
    class Detector,SweepDetector,SimulatorDetector,IQFileDetector detector
```

Sources: [fissure/Dashboard/Slots/TSITabSlots.py:44-362]()

### Detector Configuration

When a specific detector is selected, the UI automatically configures appropriate settings for that hardware:

```
- Sample Rate
- Threshold
- FFT Size
- Gain
- Channel/Antenna Selection
```

The detector configuration is managed through the `_slotTSI_DetectorChanged` function in `TSITabSlots.py`, which adjusts parameters based on the selected hardware capabilities.

## Wideband Display and Signal Detection

The TSI Tab includes a wideband display that visualizes the RF spectrum, allowing users to see potential signals of interest. When a signal is detected, it is highlighted in the display.

```mermaid
sequenceDiagram
    participant User
    participant Detector
    participant WidebandDisplay
    participant SOIList
    
    User->>Detector: Configure detector settings
    User->>Detector: Start detection
    Detector->>WidebandDisplay: Update spectrum data
    Detector->>WidebandDisplay: Highlight detected signals
    Detector->>SOIList: Add new signals of interest
    User->>SOIList: Select signal for further analysis
    SOIList->>Conditioner: Pass selected signal
```

Sources: [fissure/Dashboard/Frontend.py:273-290]()

### Signal of Interest (SOI) Management

Detected signals are stored in a Signal of Interest list. Users can:

1. View detected signals with their characteristics
2. Select signals for further processing
3. Create blacklists to ignore certain signals
4. Set priorities for SOI processing

## Conditioner Component

The Conditioner processes the detected signals to isolate them, clean them, and prepare them for feature extraction.

```mermaid
graph TB
    RawSignal["Raw Signal Data"] --> Conditioner
    Conditioner --> ProcessedSignal["Processed Signal Data"]
    
    subgraph "Conditioner"
        IsolationMethod["Isolation Method"]
        NormalizeOutput["Normalize Output"]
        Saturation["Saturation Control"]
        OutputFormat["Output Format"]
    end
    
    IsolationMethod --> IsolationCategories["Isolation Categories:
    - Energy - Burst Tagger
    - Energy - Imagery
    - Eigenvalue
    - Matched Filter
    - Cyclostationary"]
```

Sources: [fissure/Dashboard/Frontend.py:298-312](), [fissure/utils/library.py:276-311]()

### Conditioner Settings

The Conditioner provides several settings to control how signals are processed:

1. **Isolation Categories** - Different methods for isolating signals:
   - Energy-based methods (Burst Tagger, Imagery)
   - Eigenvalue-based methods
   - Matched Filter methods
   - Cyclostationary analysis

2. **Normalization** - Options to normalize the signal output:
   ```
   - Enable/disable normalization
   - Select normalization method
   ```

3. **Saturation Control** - Options to handle signal saturation:
   ```
   - Enable/disable saturation control
   - Select saturation method
   ```

These settings can be toggled through checkboxes and dropdown menus in the TSI Tab UI.

Sources: [fissure/Dashboard/Slots/TSITabSlots.py:363-385]()

## Feature Extractor Component

The Feature Extractor analyzes the conditioned signals to extract characteristic features that can be used for signal classification.

```mermaid
graph TB
    ConditionedSignal["Conditioned Signal"] --> FeatureExtractor["Feature Extractor"]
    FeatureExtractor --> FeatureSet["Feature Set"]
    
    subgraph "Feature Categories"
        TimeFeatures["Time Domain Features"]
        FreqFeatures["Frequency Domain Features"]
        StatFeatures["Statistical Features"]
        SpectralFeatures["Spectral Features"]
    end
    
    FeatureExtractor --> TimeFeatures
    FeatureExtractor --> FreqFeatures
    FeatureExtractor --> StatFeatures
    FeatureExtractor --> SpectralFeatures
    
    TimeFeatures --> F1["Mean, Max, Peak, RMS"]
    FreqFeatures --> F2["Zero Crossings, Bandwidth"]
    StatFeatures --> F3["Variance, Std Deviation, Kurtosis, Skewness"]
    SpectralFeatures --> F4["Band Power, Spectral Peaks"]
```

Sources: [fissure/Dashboard/Frontend.py:318-352]()

### Available Features

The TSI Tab supports extraction of a comprehensive set of signal features, including:

| Category | Features |
|----------|----------|
| Amplitude | Mean, Max, Peak, Peak to Peak, RMS |
| Statistical | Variance, Standard Deviation, Kurtosis, Skewness |
| Temporal | Crest Factor, Pulse Indicator, Margin, Zero Crossings |
| Spectral | Mean of Band Power Spectrum, Max of Band Power Spectrum, Sum of Total Band Power, Peak of Band Power |
| Spectral Statistical | Standard Deviation of Band Power, Variance of Band Power, Skewness of Band Power, Kurtosis of Band Power |
| Specialized | Relative Spectral Peak per Band |

These features can be selected and configured for extraction, and are then used for signal classification.

## Signal Classification

The TSI Tab supports classification of signals based on the extracted features. This is done through machine learning techniques, including:

```mermaid
graph TB
    FeatureSet["Feature Set"] --> Classifier["Signal Classifier"]
    Classifier --> ClassificationResults["Classification Results"]
    
    subgraph "Classification Techniques"
        DecisionTree["Decision Tree"]
        NeuralNetwork["Neural Network"]
        SVM["Support Vector Machine"]
        Other["Other ML Methods"]
    end
    
    Classifier --> DecisionTree
    Classifier --> NeuralNetwork
    Classifier --> SVM
    Classifier --> Other
```

Sources: [fissure/Dashboard/Slots/TSITabSlots.py:22-41]()

### Classification Workflow

1. **Training** - The classifier is trained on known signal types with extracted features
2. **Testing** - The trained classifier is tested on a separate dataset to validate accuracy
3. **Classification** - New signals are classified based on their extracted features

The classification results help identify the type of signal detected, which can then be passed to the Protocol Discovery tab for further analysis.

## Integration with Other Tabs

The TSI Tab integrates with other tabs in the FISSURE Dashboard:

```mermaid
graph TB
    TSITab["TSI Tab"] --> PDTab["Protocol Discovery Tab"]
    TSITab --> ArchiveTab["Archive Tab"]
    TSITab --> IQDataTab["IQ Data Tab"]
    
    TSITab --> SOI["Signal of Interest"]
    SOI --> SignalType["Signal Type"]
    SOI --> Frequency["Frequency"]
    SOI --> Bandwidth["Bandwidth"]
    SOI --> Modulation["Modulation"]
    
    PDTab --> ProtocolAnalysis["Protocol Analysis"]
    ArchiveTab --> SignalStorage["Signal Storage"]
    IQDataTab --> SignalRecording["Signal Recording/Playback"]
```

Sources: [fissure/Dashboard/Frontend.py:63-141]()

Once a signal is identified and classified in the TSI Tab, users can:

1. Pass the signal to the Protocol Discovery tab for protocol analysis
2. Store the signal in the Archive tab for later analysis
3. Record or playback the signal using the IQ Data tab

## User Interface and Controls

The TSI Tab user interface is organized to follow the signal identification workflow:

1. **Configuration Section** - For setting up the detector, conditioner, and feature extractor
2. **Wideband Display** - For visualizing the RF spectrum and detected signals
3. **SOI List** - For managing detected signals of interest
4. **Classification Section** - For classifying signals based on extracted features

The interface uses various controls, including tables, plots, checkboxes, and dropdown menus to provide a comprehensive set of tools for signal identification.

## Summary

The TSI Tab provides a complete workflow for identifying, processing, and classifying RF signals. It serves as the starting point for signal analysis in the FISSURE framework, enabling users to detect signals of interest and prepare them for protocol discovery and further analysis.

By following the TSI workflow from detection to classification, users can efficiently identify RF signals and understand their characteristics, setting the stage for more detailed protocol analysis and potential exploitation through other tabs in the FISSURE Dashboard.

---

# Page: Protocol Discovery Tab

# Protocol Discovery Tab

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Archive/TPMS_Good_315_1MSps_padding.iq](Archive/TPMS_Good_315_1MSps_padding.iq)
- [UI/FissureDashboard.ui](UI/FissureDashboard.ui)
- [UI/options.ui](UI/options.ui)
- [YAML/User Configs/default.yaml](YAML/User Configs/default.yaml)
- [fissure/Dashboard/Frontend.py](fissure/Dashboard/Frontend.py)
- [fissure/Dashboard/Slots/MenuBarSlots.py](fissure/Dashboard/Slots/MenuBarSlots.py)
- [fissure/Dashboard/UI_Components/Qt5.py](fissure/Dashboard/UI_Components/Qt5.py)
- [fissure/Sensor_Node/SensorNode.py](fissure/Sensor_Node/SensorNode.py)
- [fissure/callbacks/DashboardCallbacks.py](fissure/callbacks/DashboardCallbacks.py)
- [fissure/callbacks/HiprFisrCallbacks.py](fissure/callbacks/HiprFisrCallbacks.py)
- [fissure/utils/alert_sender.py](fissure/utils/alert_sender.py)

</details>



The Protocol Discovery Tab in FISSURE provides a comprehensive interface for analyzing, discovering, and understanding wireless protocols captured by sensor nodes. This component enables users to demodulate signals, analyze bit streams, discover protocol structures, and test protocol implementations. For information about signal detection before protocol discovery, see [TSI Tab](#4.1).

## Overview and Architecture

The Protocol Discovery (PD) tab integrates with other FISSURE components to provide protocol analysis capabilities. It processes bit streams captured by sensor nodes and enables users to identify protocol structures, patterns, and behaviors.

```mermaid
graph TD
    subgraph "Protocol Discovery Architecture"
        Dashboard["Dashboard Interface"]
        PDTab["Protocol Discovery Tab"]
        HiprFisr["HiprFisr Server"]
        PDComponent["Protocol Discovery Component"]
        SensorNode["Sensor Node"]
        Library["FISSURE Library"]
        
        Dashboard --- PDTab
        PDTab <-->|"ZMQ Commands"| HiprFisr
        HiprFisr <-->|"startPD/stopPD\npdBitsReturn"| PDComponent
        PDComponent <-->|"Circular Buffer"| BitBuffer["PD Bit Buffer"]
        SensorNode -->|"Captured Bits"| HiprFisr
        PDComponent <-->|"Library Queries"| Library
    end
    
    PDTab -->|"UI Controls"| ConfigUI["Configuration UI"]
    PDTab -->|"UI Display"| AnalysisUI["Analysis UI"]
    
    ConfigUI --> StatusTab["Status Tab"]
    ConfigUI --> FlowGraphsTab["Flow Graphs Tab"]
    
    AnalysisUI --> BitSlicingTab["Bit Slicing Tab"]
    AnalysisUI --> DissectorsTab["Dissectors Tab"]
    AnalysisUI --> CRCTab["CRC Tab"]
    AnalysisUI --> SnifferTab["Sniffer Tab"]
```

Sources: [fissure/Dashboard/Frontend.py:359-453](), [fissure/callbacks/HiprFisrCallbacks.py:394-450]()

## Key Components

The Protocol Discovery tab consists of several key components that work together to enable protocol analysis and discovery:

### Status & Control

The Status tab provides controls for configuring the protocol discovery process, including:

- Buffer size configuration
- Status messages display
- Connection settings for external tools

### Flow Graphs

Flow Graphs provide the demodulation capabilities that convert RF signals into bit streams:

- Selection of protocol-specific demodulation flow graphs
- Hardware configuration for flow graph execution
- Start/stop controls for the demodulation process

### Bit Slicing

The Bit Slicing tab enables analysis of bit patterns to identify protocol structures:

- Preamble detection to identify packet boundaries
- Packet structure analysis
- Field identification based on bit patterns

### Dissectors

Dissectors provide protocol-specific parsing and interpretation:

- Protocol and packet type selection
- Field visualization and customization
- Protocol structure display

### CRC Calculation

The CRC tab provides tools for calculating and validating checksums:

- Common CRC algorithm implementation
- Custom CRC polynomial configuration
- Reverse engineering of unknown CRC algorithms

### Sniffer

The Sniffer tab provides real-time protocol monitoring:

- ZMQ, Netcat, and other output options
- Protocol testing with crafted packets
- Integration with external analysis tools

Sources: [fissure/Dashboard/Frontend.py:364-453]()

## Protocol Discovery Workflow

The typical workflow for using the Protocol Discovery tab involves several steps:

```mermaid
sequenceDiagram
    participant User
    participant PDTab as "PD Tab"
    participant HiprFisr
    participant PDComponent as "PD Component"
    participant SensorNode
    
    User->>PDTab: Configure protocol discovery
    PDTab->>HiprFisr: Set buffer size
    HiprFisr->>PDComponent: setBufferSize()
    
    User->>PDTab: Start flow graph
    PDTab->>HiprFisr: Start protocol discovery
    HiprFisr->>PDComponent: startPD()
    HiprFisr->>SensorNode: startPD()
    
    SensorNode->>HiprFisr: pdBitsReturn()
    HiprFisr->>PDComponent: Forward bits to circular buffer
    
    User->>PDTab: Request preamble detection
    PDTab->>HiprFisr: Find preambles
    HiprFisr->>PDComponent: findPreambles()
    PDComponent->>HiprFisr: findPreamblesReturn()
    HiprFisr->>PDTab: Display candidate preambles
    
    User->>PDTab: Select preamble for slicing
    PDTab->>HiprFisr: Slice by preamble
    HiprFisr->>PDComponent: sliceByPreamble()
    PDComponent->>HiprFisr: sliceByPreambleReturn()
    HiprFisr->>PDTab: Display packet data
    
    User->>PDTab: Analyze protocol with dissectors
    
    User->>PDTab: Stop protocol discovery
    PDTab->>HiprFisr: Stop protocol discovery
    HiprFisr->>PDComponent: stopPD()
    HiprFisr->>SensorNode: stopPD()
```

Sources: [fissure/callbacks/HiprFisrCallbacks.py:394-439](), [fissure/callbacks/HiprFisrCallbacks.py:458-499]()

## Bit Buffer and Preamble Detection

The Protocol Discovery tab maintains a circular buffer of captured bits. This buffer is used for finding preambles and analyzing protocol structures:

```mermaid
graph TD
    subgraph "Bit Buffer and Preamble Analysis"
        BitStream["Incoming Bit Stream"]
        Buffer["Circular Buffer"]
        PreambleDetector["Preamble Detector\nfindPreambles()"]
        Slicer["Packet Slicer\nsliceByPreamble()"]
        PacketAnalyzer["Packet Analyzer"]
        
        BitStream -->|"pdBitsReturn()"| Buffer
        Buffer -->|"Buffer Data"| PreambleDetector
        PreambleDetector -->|"Candidate Preambles"| UI["User Interface"]
        UI -->|"Selected Preamble"| Slicer
        Buffer -->|"Buffer Data"| Slicer
        Slicer -->|"Sliced Packets"| PacketAnalyzer
        PacketAnalyzer -->|"Field Analysis"| FieldDisplay["Field Display"]
    end
```

Sources: [fissure/callbacks/HiprFisrCallbacks.py:458-474](), [fissure/callbacks/HiprFisrCallbacks.py:489-499]()

## Status Tab

The Status tab provides controls for configuring the Protocol Discovery process and monitoring its status.

### Key Components:

- **Buffer Configuration**: Controls for setting minimum and maximum buffer sizes
- **Connection Settings**: IP address and port for external tools
- **Status Messages**: Real-time updates on the PD process
- **Flow Graph Status**: Indicator of the current running state

### Buffer Management:

Buffer configuration is essential for protocol discovery. The circular buffer stores incoming bits and allows for analysis over time. Proper buffer sizing ensures enough data is captured for protocol analysis while avoiding excessive memory usage.

The buffer size is controlled by the `setBufferSize` function, which communicates with the PD component to update its configuration.

Sources: [fissure/Dashboard/Frontend.py:364-372](), [fissure/callbacks/HiprFisrCallbacks.py:501-512]()

## Flow Graphs Tab

The Flow Graphs tab enables the selection and management of demodulation flow graphs that convert RF signals into bit streams for protocol analysis.

### Key Features:

- **Protocol Selection**: Choose from supported protocols
- **Hardware Configuration**: Configure SDR hardware settings
- **Flow Graph Control**: Start and stop demodulation flow graphs
- **Parameter Adjustment**: Tune flow graph parameters for optimal demodulation

### Library Integration:

The Flow Graphs tab integrates with the FISSURE library to identify appropriate demodulation flow graphs for detected signals. The `searchLibraryForFlowGraphs` function queries the library based on signal parameters to recommend suitable flow graphs.

Sources: [fissure/callbacks/HiprFisrCallbacks.py:442-455](), [fissure/Dashboard/Frontend.py:368-371]()

## Bit Slicing Tab

The Bit Slicing tab provides tools for analyzing bit patterns and identifying protocol structures by examining repeating patterns in the bit stream.

### Interface Components:

- **Preamble Statistics**: Display of detected preamble statistics
- **Preamble Detection Controls**: Parameters for finding preambles
- **Packet Display**: Visualization of sliced packets
- **Field Analysis**: Tools for identifying fields within packets

### Preamble Detection Process:

1. The user configures detection parameters (window size, ranking, etc.)
2. The `findPreambles` function is called to analyze the buffer
3. Candidate preambles are displayed with statistics
4. The user selects a preamble for further analysis
5. The `sliceByPreamble` function extracts packets based on the selected preamble
6. Packet data is displayed for analysis

The bit slicing tools work by identifying repeating patterns in the bit stream that likely indicate packet boundaries (preambles). Once these boundaries are identified, the data between preambles can be analyzed as discrete packets.

Sources: [fissure/Dashboard/Frontend.py:407-447](), [fissure/callbacks/HiprFisrCallbacks.py:458-499]()

## Dissectors Tab

The Dissectors tab enables the interpretation of protocol data using predefined protocol structures.

### Key Features:

- **Protocol Selection**: Choose from supported protocols
- **Packet Type Selection**: Select specific packet types within a protocol
- **Field Editing**: View and modify packet fields
- **Packet Visualization**: Display packet structure and field values

Dissectors provide a structured view of protocol data by mapping raw bits to meaningful fields based on protocol specifications.

Sources: [fissure/Dashboard/Frontend.py:388-403]()

## CRC Tab

The CRC (Cyclic Redundancy Check) tab provides tools for calculating and validating checksums used in protocols for error detection.

### Features:

- **Common CRC Algorithms**: Selection of standard CRC algorithms
- **Custom CRC Configuration**: Define custom polynomials, seeds, and final XOR values
- **CRC Calculation**: Calculate CRC for input data
- **Reverse Engineering**: Tools for identifying unknown CRC algorithms

Understanding CRC algorithms is essential for protocol analysis as many protocols use CRC for data validation.

Sources: [fissure/Dashboard/Frontend.py:486-552]()

## Sniffer Tab

The Sniffer tab provides tools for real-time monitoring and testing of protocols.

### Key Features:

- **Output Configuration**: ZMQ, Netcat, and other output options
- **Protocol Testing**: Send test packets to validate protocol implementation
- **Data Viewing**: Real-time display of captured protocol data

The Sniffer tab enables real-time protocol monitoring and testing, allowing users to validate protocol implementations and observe protocol behavior.

Sources: [fissure/Dashboard/Frontend.py:372-379]()

## Bit Slicing Analysis

The bit slicing functionality is one of the most powerful features of the Protocol Discovery tab, enabling the identification of protocol structures from raw bit streams.

```mermaid
graph TB
    subgraph "Bit Slicing and Field Analysis"
        BitBuffer["Circular Bit Buffer"]
        PreambleDetection["Preamble Detection\nfindPreambles()"]
        CandidatePreambles["Candidate Preambles"]
        UserSelection["User Selection"]
        PacketSlicing["Packet Slicing\nsliceByPreamble()"]
        PacketSet["Set of Packets"]
        FieldAnalysis["Field Analysis\nfindEntropy()"]
        FieldIdentification["Field Identification"]
        
        BitBuffer -->|"Buffer Analysis"| PreambleDetection
        PreambleDetection -->|"Results"| CandidatePreambles
        CandidatePreambles -->|"Select Preamble"| UserSelection
        UserSelection -->|"Selected Preamble"| PacketSlicing
        BitBuffer -->|"Buffer Data"| PacketSlicing
        PacketSlicing -->|"Extracted Packets"| PacketSet
        PacketSet -->|"Analyze Packets"| FieldAnalysis
        FieldAnalysis -->|"Entropy Analysis"| FieldIdentification
    end
```

Sources: [fissure/callbacks/HiprFisrCallbacks.py:458-474](), [fissure/callbacks/HiprFisrCallbacks.py:489-499](), [fissure/callbacks/HiprFisrCallbacks.py:527-538]()

## Integration with Other Components

The Protocol Discovery tab integrates with several other FISSURE components:

1. **Sensor Nodes**: Receive bit streams from deployed sensor nodes
2. **HiprFisr Server**: Acts as a communication broker between the Dashboard and other components
3. **Protocol Discovery Component**: Processes and analyzes bit streams
4. **FISSURE Library**: Provides protocol definitions, demodulation flow graphs, and other resources

### Communication Flow

The communication between components follows a well-defined pattern:

1. The Dashboard sends commands to HiprFisr
2. HiprFisr forwards commands to the appropriate component
3. Components execute commands and return results to HiprFisr
4. HiprFisr forwards results to the Dashboard
5. The Dashboard updates the UI with the results

This architecture provides a clean separation of concerns and enables distributed operation across multiple machines.

Sources: [fissure/callbacks/HiprFisrCallbacks.py:394-439](), [fissure/Sensor_Node/SensorNode.py:246-275]()

## Starting and Stopping Protocol Discovery

To start protocol discovery, the Dashboard sends a `startPD` command to HiprFisr, which forwards it to both the PD component and the selected sensor node. This enables the flow of bits from the sensor node to the PD component's circular buffer.

```python
async def startPD(component: object, sensor_node_id=0):
    """Sends a message to PD and sensor node to start processing on any incoming bits."""
    # Forward Message to PD
    PARAMETERS = {"sensor_node_id": sensor_node_id}
    msg = {
        fissure.comms.MessageFields.IDENTIFIER: component.identifier,
        fissure.comms.MessageFields.MESSAGE_NAME: "startPD",
        fissure.comms.MessageFields.PARAMETERS: PARAMETERS,
    }
    await component.backend_router.send_msg(fissure.comms.MessageTypes.COMMANDS, msg, target_ids=[component.pd_id])

    # Send Message to Sensor Node
    if sensor_node_id >= 0:
        await component.sensor_nodes[sensor_node_id].listener.send_msg(fissure.comms.MessageTypes.COMMANDS, msg)
```

To stop protocol discovery, a similar process occurs with the `stopPD` command:

```python
async def stopPD(component: object, sensor_node_id=0):
    """
    Signals to PD and sensor node to stop protocol discovery.
    """
    # Forward Message to PD
    PARAMETERS = {"sensor_node_id": sensor_node_id}
    msg = {
        fissure.comms.MessageFields.IDENTIFIER: component.identifier,
        fissure.comms.MessageFields.MESSAGE_NAME: "stopPD",
        fissure.comms.MessageFields.PARAMETERS: PARAMETERS,
    }
    await component.backend_router.send_msg(fissure.comms.MessageTypes.COMMANDS, msg, target_ids=[component.pd_id])

    # Send Message to Sensor Node
    if sensor_node_id >= 0:
        await component.sensor_nodes[sensor_node_id].listener.send_msg(fissure.comms.MessageTypes.COMMANDS, msg)
```

Sources: [fissure/callbacks/HiprFisrCallbacks.py:394-425]()

## Buffer Management

The Protocol Discovery tab manages a circular buffer that stores the incoming bit stream for analysis. The buffer size can be configured through the UI, and the `setBufferSize` function is used to update the buffer configuration:

```python
async def setBufferSize(component: object, min_buffer_size=0, max_buffer_size=0):
    """
    Sends message to PD with the new sizes for the protocol discovery buffer.
    """
    # Send Message to PD
    PARAMETERS = {"min_buffer_size": min_buffer_size, "max_buffer_size": max_buffer_size}
    msg = {
        fissure.comms.MessageFields.IDENTIFIER: component.identifier,
        fissure.comms.MessageFields.MESSAGE_NAME: "setBufferSize",
        fissure.comms.MessageFields.PARAMETERS: PARAMETERS,
    }
    await component.backend_router.send_msg(fissure.comms.MessageTypes.COMMANDS, msg, target_ids=[component.pd_id])
```

The buffer can also be cleared using the `clearPD_Buffer` function:

```python
async def clearPD_Buffer(component: object):
    """
    Sends a message to Protocol Discovery to clear its buffer.
    """
    # Send Message to PD
    msg = {
        fissure.comms.MessageFields.IDENTIFIER: component.identifier,
        fissure.comms.MessageFields.MESSAGE_NAME: "clearPD_Buffer",
    }
    await component.backend_router.send_msg(fissure.comms.MessageTypes.COMMANDS, msg, target_ids=[component.pd_id])
```

Sources: [fissure/callbacks/HiprFisrCallbacks.py:501-524]()

## Conclusion

The Protocol Discovery tab is a powerful component of FISSURE that enables users to analyze, discover, and understand wireless protocols. By integrating with other FISSURE components and providing a comprehensive set of tools for protocol analysis, it plays a crucial role in the RF reverse engineering workflow.

Key capabilities include:
- Demodulation of RF signals into bit streams
- Identification of protocol structures through bit pattern analysis
- Protocol verification using dissectors and CRC tools
- Real-time monitoring and testing of protocols

Together, these capabilities enable users to reverse engineer unknown protocols and gain a deeper understanding of wireless communication systems.

---

# Page: Attack Tab

# Attack Tab

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/Wifi_Exploit_Finder.py](Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/Wifi_Exploit_Finder.py)
- [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/Wifi_Scan_and_Alert.py](Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/Wifi_Scan_and_Alert.py)
- [Tools/Demo_Support/DEMO.zip](Tools/Demo_Support/DEMO.zip)
- [Tools/Demo_Support/DEMO_Wifi_Exploit_Finder.py](Tools/Demo_Support/DEMO_Wifi_Exploit_Finder.py)
- [fissure/Dashboard/Slots/AttackTabSlots.py](fissure/Dashboard/Slots/AttackTabSlots.py)
- [fissure/Dashboard/Slots/LibraryTabSlots.py](fissure/Dashboard/Slots/LibraryTabSlots.py)
- [fissure/Dashboard/Slots/SensorNodesTabSlots.py](fissure/Dashboard/Slots/SensorNodesTabSlots.py)
- [fissure/Dashboard/Slots/TopBarSlots.py](fissure/Dashboard/Slots/TopBarSlots.py)
- [fissure/utils/common.py](fissure/utils/common.py)

</details>



The Attack Tab provides a comprehensive interface for executing RF exploitation capabilities against identified wireless systems. This tab allows users to deploy single-stage attacks, configure multi-stage attack sequences, and craft custom packets to exploit vulnerabilities in detected wireless systems.

## 1. Overview

The Attack Tab is a central component of FISSURE's offensive capabilities, enabling both predefined attacks from the library and custom attack creation. It interfaces directly with the sensor nodes to execute attacks against target devices, and provides tools for packet manipulation.

```mermaid
graph TD
    subgraph "Attack Tab Components"
        AT["Attack Tab"] --> SSA["Single-Stage Attacks"]
        AT --> MSA["Multi-Stage Attacks"]
        AT --> PE["Packet Editor"]
    end
    
    SSA --> WA["WiFi Attacks"]
    SSA --> TA["TPMS Attacks"]
    SSA --> BA["Bluetooth Attacks"]
    SSA --> OA["Other Protocol Attacks"]
    
    MSA --> AS["Attack Sequencing"]
    MSA --> TS["Timing Configuration"]
    
    PE --> PF["Protocol Selection"]
    PE --> FE["Field Editing"]
    PE --> CC["CRC Calculation"]
    PE --> PA["Packet Assembly"]
    
    AT --> SN["Sensor Node Interface"]
    SN --> HW["Hardware Execution"]
```

Sources: [fissure/Dashboard/Slots/AttackTabSlots.py:1-700](), [fissure/Dashboard/Slots/SensorNodesTabSlots.py:342-375]()

## 2. Single-Stage Attacks

Single-stage attacks execute a single operation or exploit against a target. These can range from simple signal jamming to sophisticated protocol-specific exploits.

### 2.1 Attack Selection and Configuration

The interface allows users to select attacks based on protocol, modulation type, and available hardware. Each attack can be configured through variable fields that appear once an attack is selected.

```mermaid
sequenceDiagram
    participant User
    participant AttackTab
    participant Library
    participant SensorNode
    
    User->>AttackTab: Select protocol
    AttackTab->>Library: Request available attacks
    Library-->>AttackTab: Return matching attacks
    User->>AttackTab: Select attack
    AttackTab->>Library: Load attack template
    Library-->>AttackTab: Return attack parameters
    AttackTab->>User: Display configurable fields
    User->>AttackTab: Configure parameters
    User->>AttackTab: Execute attack
    AttackTab->>SensorNode: Send attack configuration
    SensorNode->>SensorNode: Execute attack
    SensorNode-->>AttackTab: Status updates
```

Sources: [fissure/Dashboard/Slots/AttackTabSlots.py:20-120](), [fissure/Dashboard/Slots/SensorNodesTabSlots.py:341-375]()

### 2.2 Example: WiFi Exploit Finder

The WiFi Exploit Finder is an example of a single-stage attack that scans WiFi channels for vulnerable devices and automatically identifies potential exploitation opportunities.

```mermaid
graph TD
    subgraph "WiFi Exploit Finder"
        Scanner["Scanner"] --> Monitor["Monitor Mode Setup"]
        Scanner --> ChannelScanner["Channel Scanner"]
        ChannelScanner --> APDetector["AP Detector"]
        ChannelScanner --> StationDetector["Station Detector"]
        APDetector --> VendorFilter["Vendor Filter"]
        VendorFilter --> ExploitableFinder["Exploitable Device Finder"]
        StationDetector --> ExploitableFinder
        ExploitableFinder --> ExploitNotifier["Exploit Notifier"]
    end
    
    ExploitNotifier --> Dashboard["Dashboard"]
    Dashboard --> AttackTab["Attack Tab"]
    AttackTab --> Exploit["Exploit Execution"]
```

The scanner operates by:
1. Setting the WiFi adapter to monitor mode
2. Scanning through available channels
3. Detecting access points and associated stations
4. Matching devices against known vulnerable vendors (D-Link, TP-Link)
5. Notifying the FISSURE system when exploitable devices are found
6. Providing exploit options specific to the detected device

Sources: [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/Wifi_Exploit_Finder.py:1-347](), [Tools/Demo_Support/DEMO_Wifi_Exploit_Finder.py:1-333]()

## 3. Multi-Stage Attacks

Multi-stage attacks allow for sequencing multiple attack steps with timing and conditional logic. This enables more complex attack scenarios that may involve reconnaissance, exploitation, and actions on objectives.

### 3.1 Attack Chain Configuration

The multi-stage attack interface allows users to:
- Add multiple attack stages
- Configure timing between stages
- Set conditions for progression
- Save and load attack sequences

```mermaid
graph TD
    subgraph "Multi-Stage Attack Configuration"
        MSA["Multi-Stage Attack"] --> Sequence["Attack Sequence"]
        MSA --> Timing["Timing Configuration"]
        MSA --> Conditions["Conditional Logic"]
        
        Sequence --> Stage1["Stage 1: Reconnaissance"]
        Sequence --> Stage2["Stage 2: Exploitation"]
        Sequence --> Stage3["Stage 3: Actions"]
        
        Timing --> FixedDelay["Fixed Delays"]
        Timing --> TriggeredDelay["Trigger-based Delays"]
        
        Conditions --> SuccessCond["Success Conditions"]
        Conditions --> FailureCond["Failure Handling"]
    end
```

Sources: [fissure/Dashboard/Slots/SensorNodesTabSlots.py:376-383]()

## 4. Packet Editor

The Packet Editor allows for crafting custom packets for various protocols, providing granular control over packet contents for specialized attacks or testing.

### 4.1 Protocol Selection and Field Editing

```mermaid
graph TD
    subgraph "Packet Editor Workflow"
        PS["Protocol Selection"] --> SC["Subcategory Selection"]
        SC --> Fields["Field Definition"]
        Fields --> ValueEdit["Value Editing"]
        ValueEdit --> FormatConversion["Format Conversion"]
        FormatConversion --> CRCCalc["CRC Calculation"]
        CRCCalc --> PacketAssembly["Packet Assembly"]
        PacketAssembly --> PacketExport["Packet Export"]
    end
```

The Packet Editor supports:
- Multiple protocols (WiFi, DECT, Mode S, SimpliciTI, etc.)
- Binary and hexadecimal formatting
- Automatic CRC calculation for different protocols
- Field-by-field packet construction
- Packet assembly and export

Sources: [fissure/Dashboard/Slots/AttackTabSlots.py:20-473]()

### 4.2 Protocol-Specific CRC Calculation

The Packet Editor implements protocol-specific CRC algorithms for ensuring valid packet construction:

| Protocol | CRC Type | Algorithm | Notes |
|----------|----------|-----------|-------|
| DECT | A-Field CRC | Polynomial-based | 16-bit with last bit inversion |
| DECT | B-Field CRC | 4-bit | Specialized algorithm |
| Mode S | CRC | 24-bit | GENERATOR = "1111111111111010000001001" |
| SimpliciTI | CRC | 16-bit | Register-based implementation |

For example, the DECT A-Field CRC calculation uses a polynomial from the DECT standard:

```
poly = [1,0,0,0,0,0,1,0,1,1,0,0,0,1,0,0,1]
```

Sources: [fissure/Dashboard/Slots/AttackTabSlots.py:320-475](), [fissure/utils/common.py:427-473]()

## 5. Integration with Sensor Nodes

The Attack Tab interfaces with Sensor Nodes to execute attacks, leveraging the hardware capabilities of connected SDR devices.

### 5.1 Attack Execution Through Sensor Nodes

```mermaid
sequenceDiagram
    participant User
    participant AttackTab
    participant HiprFisr
    participant SensorNode
    participant Hardware
    
    User->>AttackTab: Configure attack
    User->>AttackTab: Select target sensor node
    User->>AttackTab: Execute attack
    AttackTab->>HiprFisr: Send attack configuration
    HiprFisr->>SensorNode: Forward attack configuration
    SensorNode->>Hardware: Configure SDR
    SensorNode->>Hardware: Execute attack
    Hardware-->>SensorNode: Execution status
    SensorNode-->>HiprFisr: Status updates
    HiprFisr-->>AttackTab: Display status to user
```

Sources: [fissure/Dashboard/Slots/TopBarSlots.py:33-63](), [fissure/Dashboard/Slots/SensorNodesTabSlots.py:338-374]()

### 5.2 Autorun Playlists

Attacks can be saved as part of Autorun Playlists for scheduled or triggered execution on sensor nodes.

```mermaid
graph TD
    subgraph "Autorun Playlist Configuration"
        Playlist["Autorun Playlist"] --> AttackEntries["Attack Entries"]
        Playlist --> Triggers["Trigger Configuration"]
        Playlist --> Timing["Timing Settings"]
        
        AttackEntries --> SingleStage["Single-Stage Attacks"]
        AttackEntries --> MultiStage["Multi-Stage Attacks"]
        
        Triggers --> EventTriggers["Event-Based Triggers"]
        Triggers --> TimeTriggers["Time-Based Triggers"]
        
        Timing --> StartTime["Start Time"]
        Timing --> RepetitionInterval["Repetition Interval"]
    end
    
    Playlist --> SensorNode["Sensor Node"]
    SensorNode --> Execution["Attack Execution"]
```

The Autorun Playlist system supports:
- Scheduling attacks for future execution
- Configuring repeating attack sequences
- Setting up conditional triggers for attacks
- Transferring attack configurations to remote sensor nodes
- Starting and stopping attack sequences remotely

Sources: [fissure/Dashboard/Slots/SensorNodesTabSlots.py:47-645]()

## 6. Attack Templates and Library Integration

The Attack Tab leverages the FISSURE library system to provide access to attack templates organized by protocol, modulation type, and hardware requirements.

```mermaid
graph TD
    subgraph "Attack Library Architecture"
        Library["Library Database"] --> Protocols["Protocols"]
        Library --> ModulationTypes["Modulation Types"]
        Library --> Categories["Attack Categories"]
        
        Protocols --> Protocol1["WiFi/802.11x"]
        Protocols --> Protocol2["Bluetooth"]
        Protocols --> Protocol3["TPMS"]
        Protocols --> ProtocolN["Other Protocols"]
        
        Categories --> Cat1["Denial of Service"]
        Categories --> Cat2["Jamming"]
        Categories --> Cat3["Spoofing"]
        Categories --> Cat4["Sniffing/Snooping"]
        Categories --> Cat5["Other Categories"]
    end
    
    Library --> AttackTab["Attack Tab Interface"]
    AttackTab --> Selection["Attack Selection"]
    Selection --> Configuration["Parameter Configuration"]
    Configuration --> Execution["Attack Execution"]
```

Sources: [fissure/Dashboard/Slots/LibraryTabSlots.py:154-177]()

## 7. Attack Parameter Configuration

Each attack in the Attack Tab can be configured through variables specific to the attack type. These parameters are presented in a table interface that allows for customizing the attack behavior.

| Parameter Type | Description | Example |
|----------------|-------------|---------|
| Hardware Parameters | Configure SDR settings | Center frequency, sample rate |
| Protocol Parameters | Protocol-specific settings | Channel, data rate |
| Target Parameters | Specify target information | MAC address, device ID |
| Attack Parameters | Configure attack behavior | Timeout, repetition count |

Sources: [fissure/Dashboard/Slots/AttackTabSlots.py:192-250](), [fissure/Dashboard/Slots/SensorNodesTabSlots.py:182-239]()

## 8. Summary

The Attack Tab provides a comprehensive interface for configuring and executing various types of RF attacks, from simple single-stage exploits to complex multi-stage attack sequences. It integrates with the FISSURE library system and sensor nodes to provide a flexible and powerful platform for RF security testing and research.

Key capabilities include:
- Selection and configuration of predefined attacks from the library
- Custom packet creation through the Packet Editor
- Multi-stage attack sequencing
- Integration with sensor nodes for hardware execution
- Autorun playlist configuration for scheduled or triggered attacks

This functionality makes the Attack Tab a central component of FISSURE's offensive capabilities, enabling sophisticated wireless attacks against a variety of protocols and devices.

---

# Page: IQ Data Tab

# IQ Data Tab

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [IQ Recordings/sigmf_test.sigmf-data](IQ Recordings/sigmf_test.sigmf-data)
- [IQ Recordings/sigmf_test.sigmf-meta](IQ Recordings/sigmf_test.sigmf-meta)
- [Tools/Gqrx/default.conf](Tools/Gqrx/default.conf)
- [fissure/Dashboard/Slots/IQDataTabSlots.py](fissure/Dashboard/Slots/IQDataTabSlots.py)
- [fissure/Dashboard/Slots/TSITabSlots.py](fissure/Dashboard/Slots/TSITabSlots.py)
- [fissure/utils/library.py](fissure/utils/library.py)

</details>



The IQ Data Tab provides functionality for recording, playback, processing, and visualization of In-phase and Quadrature (IQ) data from Software Defined Radio (SDR) hardware. This tab allows users to capture raw RF samples for later analysis, apply various processing techniques to the data, and play back recordings through supported hardware.

## Overview of IQ Data Tab

The IQ Data Tab consists of several functional areas that work together to provide comprehensive IQ data handling capabilities:

```mermaid
graph TB
    IQTab["IQ Data Tab"]
    
    IQTab --> RecordSection["Recording Section"]
    IQTab --> PlaybackSection["Playback Section"]
    IQTab --> ProcessingSection["Processing Section"]
    
    RecordSection --> HWConfig["Hardware Configuration"]
    RecordSection --> RecordSettings["Recording Settings"]
    RecordSection --> SigMFIntegration["SigMF Integration"]
    
    PlaybackSection --> FileSelection["File Selection"]
    PlaybackSection --> PlaybackSettings["Playback Settings"]
    PlaybackSection --> OutputHardware["Output Hardware"]
    
    ProcessingSection --> Filtering["Filtering"]
    ProcessingSection --> Normalization["Normalization"]
    ProcessingSection --> StripExtract["File Operations"]
```

Sources: [fissure/Dashboard/Slots/IQDataTabSlots.py:1-458]()

## IQ Data Recording

The recording section enables capturing raw IQ samples from various SDR hardware devices and storing them in either standard binary format (.iq) or SigMF format (.sigmf-data with accompanying .sigmf-meta).

### Supported Hardware

The IQ Data Tab supports a wide range of SDR hardware for recording:

```mermaid
graph TB
    IQRec["IQ Recording Hardware"]
    
    IQRec --> USRPFamily["USRP Family"]
    IQRec --> OtherSDRs["Other SDRs"]
    
    USRPFamily --> X3x0["USRP X3x0"]
    USRPFamily --> B2x0["USRP B2x0"]
    USRPFamily --> X410["USRP X410"]
    USRPFamily --> USRP2["USRP2"]
    USRPFamily --> N2xx["USRP N2xx"]
    USRPFamily --> B20xmini["USRP B20xmini"]
    
    OtherSDRs --> HackRF["HackRF"]
    OtherSDRs --> RTL["RTL2832U"]
    OtherSDRs --> LimeSDR["LimeSDR"]
    OtherSDRs --> BladeRF["bladeRF"]
    OtherSDRs --> BladeRF2["bladeRF 2.0"]
    OtherSDRs --> PlutoSDR["PlutoSDR"]
    OtherSDRs --> SDRPlay1["RSPduo"]
    OtherSDRs --> SDRPlay2["RSPdx/RSPdx R2"]
```

Sources: [fissure/Dashboard/Slots/IQDataTabSlots.py:131-577]()

### Hardware Configuration

When a hardware device is selected for recording, the appropriate parameters are automatically configured in the interface:

- Frequency range (minimum and maximum tunable frequencies)
- Available sample rates
- Channel selection
- Antenna options
- Gain settings

This configuration is handled by the `_slotIQ_RecordHardwareChanged` function which sets up the appropriate UI elements based on the selected hardware.

Example configuration options for RTL2832U devices:

```
Frequency Range: 64 MHz - 1700 MHz
Sample Rates: 0.25, 1.024, 1.536, 1.792, 1.92, 2.048, 2.16, 2.56, 2.88, 3.2 MSps
Default Gain: Hardware-specific default
```

Sources: [fissure/Dashboard/Slots/IQDataTabSlots.py:229-268]()

### SigMF Integration

The IQ Data Tab supports the Signal Metadata Format (SigMF) standard, which provides a standardized way to describe, store, and share RF signal data. When the SigMF option is enabled, recordings are saved with both the signal data (`.sigmf-data`) and accompanying metadata (`.sigmf-meta`).

```mermaid
flowchart LR
    Record["Record Button"] --> SigMFCheck{"SigMF Enabled?"}
    SigMFCheck -->|"Yes"| SaveSigMF["Save as .sigmf-data"]
    SigMFCheck -->|"No"| SaveIQ["Save as .iq"]
    SaveSigMF --> CreateMeta["Create .sigmf-meta file"]
    SaveIQ --> FileSystem["File System"]
    CreateMeta --> FileSystem
```

The metadata file includes information such as:
- Sample rate
- Data type (complex float 32-bit)
- Center frequency
- Recording timestamp
- Hardware identifier
- Geographic location (optional)

Sources: [fissure/Dashboard/Slots/IQDataTabSlots.py:20-41](), [IQ Recordings/sigmf_test.sigmf-meta:1-39]()

## IQ Data Playback

The playback section allows users to select previously recorded IQ files and play them back through supported hardware or for local visualization.

### File Selection

The IQ Data Tab provides a file browser that displays IQ files from the selected directory. Users can browse through folders containing recorded files and select specific files for playback or processing.

The function `_slotIQ_FoldersChanged` updates the file list when a different folder is selected.

Sources: [fissure/Dashboard/Slots/IQDataTabSlots.py:62-81]()

### Playback Hardware Configuration

Similar to recording, when hardware is selected for playback, the appropriate parameters are automatically configured through the `_slotIQ_PlaybackHardwareChanged` function:

- TX frequency range
- Available transmit channels
- Antenna options for transmission
- Gain settings for transmission

## IQ Data Processing

The IQ Data Tab includes several processing capabilities for manipulating recorded IQ data:

```mermaid
flowchart LR
    IQFile["IQ File"] --> Processing["Processing Operations"]
    Processing --> Normalize["Normalization"]
    Processing --> Filter["Filtering"]
    Processing --> Strip["Strip/Convert"]
    
    Normalize --> MinMax["Min/Max Values"]
    Filter --> FilterType["Filter Type Selection"]
    Filter --> CutoffFreq["Cutoff Frequencies"]
    Strip --> Output["Output Format"]
```

### Normalization

The normalization feature allows scaling the IQ data to specific ranges:

- Set minimum and maximum values
- Automatic normalization based on predefined ranges
- Enable/disable normalization

The `_slotIQ_NormalizeMinMaxChanged` function controls the UI elements for normalization settings.

Sources: [fissure/Dashboard/Slots/IQDataTabSlots.py:84-101]()

### Filtering

The IQ Data Tab supports filtering operations on the data:

- Filter type selection (lowpass, bandpass)
- Filter start and cutoff frequency settings
- Filter design parameters

The `_slotIQ_FilterTypeChanged` function controls the availability of filter parameters based on the selected filter type.

Sources: [fissure/Dashboard/Slots/IQDataTabSlots.py:104-114]()

### File Operations

Users can perform various file operations on IQ data:

- Strip/extract portions of IQ files
- Overwrite existing files or create new output files
- Select output directory for processed files

The `_slotIQ_StripOverwriteClicked` function manages the UI elements for file operation settings.

Sources: [fissure/Dashboard/Slots/IQDataTabSlots.py:44-59]()

## Integration with External Tools

The IQ Data Tab integrates with external tools for enhanced visualization and analysis of IQ data:

```mermaid
flowchart LR
    IQData["IQ Data Tab"] --> ExternalTools["External Tools"]
    ExternalTools --> Gqrx["Gqrx"]
    ExternalTools --> GNURadio["GNU Radio"]
    
    Gqrx --> SpectrumView["Spectrum View"]
    Gqrx --> Waterfall["Waterfall Display"]
    GNURadio --> FlowGraphs["Custom Flow Graphs"]
    GNURadio --> SignalProcessing["Signal Processing"]
```

### Gqrx Integration

Gqrx is a software defined radio receiver that can be used to visualize and analyze IQ data. The IQ Data Tab can export data in a format compatible with Gqrx for advanced visualization.

Sources: [Tools/Gqrx/default.conf:1-37]()

## Data Flow in IQ Data Tab

The following diagram illustrates the data flow within the IQ Data Tab:

```mermaid
flowchart LR
    SDR["SDR Hardware"] --> IQCapture["IQ Data Capture"]
    IQCapture --> Storage["Storage (.sigmf-data/.iq)"]
    Storage --> FileSelect["File Selection"]
    FileSelect --> Processing["Processing\n(Filter/Normalize)"]
    Processing --> PlayOutput["Hardware Output"]
    Processing --> Visualization["Visualization Tools"]
    
    subgraph "Recording Flow"
        SDR
        IQCapture
        Storage
    end
    
    subgraph "Playback Flow"
        FileSelect
        Processing
        PlayOutput
        Visualization
    end
```

## Database Integration

The IQ Data Tab integrates with the FISSURE database to store metadata about IQ recordings and enable organization and retrieval of recorded files.

```mermaid
flowchart LR
    IQTab["IQ Data Tab"] --> DBOperations["Database Operations"]
    DBOperations --> RecordingSave["Save Recording Metadata"]
    DBOperations --> RecordingList["List Recordings"]
    DBOperations --> ArchiveOps["Archive Operations"]
    
    RecordingSave --> DB[(FISSURE Database)]
    RecordingList --> DB
    ArchiveOps --> DB
```

The database stores:
- File metadata (name, size, format)
- Recording parameters (frequency, sample rate)
- Archive collections and favorites

Database operations are handled through utility functions in the `library.py` module.

Sources: [fissure/utils/library.py:383-450]()

## Archive Management

The IQ Data Tab provides functionality for managing archives of IQ recordings:

- Creating collections of related recordings
- Organizing recordings in hierarchical structures
- Marking recordings as favorites for quick access

Archive operations are supported by database functions like `getArchiveCollection`, `getArchiveFavorites`, and `getArchiveCollectionFilepath`.

Sources: [fissure/utils/library.py:383-450]()

## Working with IQ Data in Other Tabs

IQ data recorded in the IQ Data Tab can be used in other components of FISSURE:

- Target Signal Identification (TSI) Tab: For signal analysis and classification
- Protocol Discovery Tab: For protocol identification and demodulation
- Attack Tab: For crafting and executing attacks based on recorded signals

The TSI Tab, in particular, can load IQ files for signal analysis when configured with the "IQ File" detector option.

Sources: [fissure/Dashboard/Slots/TSITabSlots.py:358-359]()

## Conclusion

The IQ Data Tab provides comprehensive capabilities for working with IQ data in the FISSURE framework. It supports a wide range of SDR hardware for both recording and playback, offers various processing operations, and integrates with the FISSURE database and external tools for enhanced functionality.

This functionality forms the foundation for many other components in FISSURE, as IQ data is the raw material for signal analysis, protocol discovery, and attack development.

---

# Page: Sensor Nodes Tab

# Sensor Nodes Tab

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/Wifi_Exploit_Finder.py](Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/Wifi_Exploit_Finder.py)
- [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/Wifi_Scan_and_Alert.py](Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/Wifi_Scan_and_Alert.py)
- [UI/hardware_select.ui](UI/hardware_select.ui)
- [fissure/Dashboard/Backend.py](fissure/Dashboard/Backend.py)
- [fissure/Dashboard/Slots/HardwareSelectSlots.py](fissure/Dashboard/Slots/HardwareSelectSlots.py)
- [fissure/Dashboard/Slots/SensorNodesTabSlots.py](fissure/Dashboard/Slots/SensorNodesTabSlots.py)
- [fissure/Dashboard/UI_Components/HardwareSelectDialog.py](fissure/Dashboard/UI_Components/HardwareSelectDialog.py)
- [fissure/callbacks/SensorNodeCallbacks.py](fissure/callbacks/SensorNodeCallbacks.py)
- [fissure/callbacks/SensorNodeCallbacksLT.py](fissure/callbacks/SensorNodeCallbacksLT.py)
- [fissure/utils/codes.py](fissure/utils/codes.py)
- [fissure/utils/common.py](fissure/utils/common.py)
- [fissure/utils/hardware.py](fissure/utils/hardware.py)

</details>



The Sensor Nodes Tab provides a comprehensive interface for managing and configuring sensor nodes in the FISSURE framework. This tab enables operators to connect to sensor nodes, configure their hardware, transfer files, and set up automated operations through autorun playlists.

## Overview

The Sensor Nodes Tab serves as the control center for all sensor node operations within FISSURE. It is divided into several sub-tabs that focus on different aspects of sensor node management:

1. **Node Configuration** - Setup connection details and hardware
2. **File Navigation** - Browse and transfer files between the HIPRFISR and sensor nodes
3. **Autorun Playlist** - Create and manage automated operations

```mermaid
graph TD
    subgraph "Sensor Nodes Tab"
        NC["Node Configuration"] --- FC["File Navigation"]
        FC --- AP["Autorun Playlist"]
    end
    
    NC -->|"Configure"| SN["Sensor Nodes"]
    FC -->|"Transfer Files"| SN
    AP -->|"Automate Tasks"| SN
    
    SN -->|"Control"| HW["SDR Hardware"]
    SN -->|"Reports"| HF["HIPRFISR"]
    
    classDef default stroke-width:2px;
```

Sources: 
- [fissure/Dashboard/Slots/SensorNodesTabSlots.py:1-532]()
- [fissure/callbacks/SensorNodeCallbacks.py:1-202]()

## Node Configuration

The Node Configuration section enables users to connect to sensor nodes, configure network settings, and manage hardware. FISSURE supports both local sensor nodes (running on the same machine as the Dashboard) and remote sensor nodes.

### Connection Types

FISSURE supports three main connection types for sensor nodes:

| Connection Type | Description | Configuration |
|-----------------|-------------|---------------|
| IP-Based | Standard TCP/IP connection | IP address, message port, heartbeat port |
| Meshtastic | Long-range, low-throughput mesh networking | Serial port, baud rate |
| Serial | Direct serial connection | Serial port, baud rate |

```mermaid
flowchart TD
    subgraph "Node Connection Workflow"
        Start("Start") --> ConnectionType["Select Connection Type"]
        ConnectionType -->|"IP-Based"| IPConfig["Configure IP Settings"]
        ConnectionType -->|"Meshtastic"| MeshConfig["Configure Meshtastic Settings"]
        ConnectionType -->|"Serial"| SerialConfig["Configure Serial Settings"]
        
        IPConfig --> Connect["Connect to Node"]
        MeshConfig --> Connect
        SerialConfig --> Connect
        
        Connect --> RecallSettings["Recall Settings (Optional)"]
        RecallSettings --> ScanHardware["Scan for Hardware"]
        ScanHardware --> AssignHardware["Assign Hardware to Categories"]
    end
    
    classDef default stroke-width:2px;
```

Sources:
- [fissure/Dashboard/UI_Components/HardwareSelectDialog.py:1-400]()
- [fissure/Dashboard/Slots/HardwareSelectSlots.py:15-455]()

### Hardware Management

The Node Configuration section allows scanning, probing, and configuration of various types of software-defined radio (SDR) hardware. Hardware devices are categorized based on their intended use:

- **TSI** - Target Signal Identification
- **PD** - Protocol Discovery
- **Attack** - RF Attack Operations
- **IQ** - IQ Data Operations
- **Archive** - Archive Replay Operations

```mermaid
graph TD
    subgraph "Hardware Configuration Flow"
        Scan["Scan for Hardware"] -->|"Find"| HardwareList["Hardware List"]
        HardwareList --> Probe["Probe Hardware Details"]
        HardwareList -->|"Select"| Assign["Assign to Category"]
        
        Assign -->|"TSI"| TSI_HW["TSI Hardware"]
        Assign -->|"PD"| PD_HW["PD Hardware"]
        Assign -->|"Attack"| Attack_HW["Attack Hardware"]
        Assign -->|"IQ"| IQ_HW["IQ Hardware"]
        Assign -->|"Archive"| Archive_HW["Archive Hardware"]
    end
    
    classDef default stroke-width:2px;
```

Sources:
- [fissure/utils/hardware.py:38-455]()
- [fissure/Dashboard/Slots/HardwareSelectSlots.py:92-460]()

## File Navigation

The File Navigation section enables users to browse, transfer, and manage files on both the local system and remote sensor nodes. This is essential for transferring flow graphs, IQ recordings, and other necessary files for RF operations.

### Local and Remote File Management

The File Navigation interface is divided into local and remote file browsing panes, allowing for easy file transfers between systems.

```mermaid
graph LR
    subgraph "Local System"
        LFB["Local File Browser"]
        LCD["Local Folder Selection"]
    end
    
    subgraph "Remote Sensor Node"
        RFB["Remote File Browser"]
        RFD["Remote Folder Selection"]
    end
    
    LCD -->|"Browse"| LFB
    RFD -->|"Browse"| RFB
    
    LFB -->|"Transfer"| RFB
    RFB -->|"Download"| LFB
    
    LFB -->|"Delete"| LFB
    RFB -->|"Delete"| RFB
    
    LFB -->|"View"| LFV["Local File Viewer"]
    RFB -->|"View"| RFV["Remote File Viewer"]
    
    classDef default stroke-width:2px;
```

Sources:
- [fissure/Dashboard/Slots/SensorNodesTabSlots.py:60-478]()
- [fissure/callbacks/SensorNodeCallbacks.py:34-213]()

### File Operations

The File Navigation section supports the following operations:

| Operation | Description | Function |
|-----------|-------------|----------|
| Browse | Navigate through folder structure | `_slotSensorNodesFileNavigationFolderChanged()` |
| Transfer | Send files to the sensor node | `transferSensorNodeFile()` |
| Download | Retrieve files from the sensor node | `downloadSensorNodeFile()` |
| Delete | Remove files or folders | `deleteSensorNodeFile()` |
| View | View file contents | `_slotSensorNodesFileNavigationLocalViewClicked()` |
| Unzip | Uncompress zip files | `_slotSensorNodesFileNavigationLocalUnzipClicked()` |
| Refresh | Update file listing | `refreshSensorNodeFiles()` |

Sources:
- [fissure/Dashboard/Slots/SensorNodesTabSlots.py:60-478]()
- [fissure/callbacks/SensorNodeCallbacks.py:34-213]()

## Autorun Playlist

The Autorun Playlist section allows users to create and manage sequences of automated operations that can be executed on sensor nodes. This is particularly useful for scheduled operations, periodic monitoring, or automated attack sequences.

### Playlist Structure

An autorun playlist consists of a series of operations with specified parameters:

```mermaid
graph TD
    subgraph "Autorun Playlist Structure"
        Playlist["Playlist"] --> Settings["Global Settings"]
        Playlist --> Operations["Operations"]
        Playlist --> Triggers["Triggers"]
        
        Settings -->|"Contains"| DelayStart["Delay Start"]
        Settings -->|"Contains"| RepInterval["Repetition Interval"]
        
        Operations -->|"Contains"| OP1["Operation 1"]
        Operations -->|"Contains"| OP2["Operation 2"]
        Operations -->|"Contains"| OPN["Operation N..."]
        
        Triggers -->|"Contains"| TR1["Trigger 1"]
        Triggers -->|"Contains"| TR2["Trigger 2"]
        Triggers -->|"Contains"| TRN["Trigger N..."]
        
        OP1 -->|"Has"| OPType["Type"]
        OP1 -->|"Has"| Repeat["Repeat"]
        OP1 -->|"Has"| Timeout["Timeout"]
        OP1 -->|"Has"| Delay["Delay"]
        OP1 -->|"Has"| StartTime["Start Time"]
        OP1 -->|"Has"| Details["Details"]
        OP1 -->|"Has"| Variables["Variables"]
    end
    
    classDef default stroke-width:2px;
```

Sources:
- [fissure/Dashboard/Slots/SensorNodesTabSlots.py:16-536]()
- [fissure/callbacks/SensorNodeCallbacks.py:219-241]()

### Playlist Management

The Autorun Playlist section provides several functions for managing playlists:

| Function | Description | Implementation |
|----------|-------------|----------------|
| Create | Build a new playlist | Table interface |
| Import | Load a playlist from a file | `_slotSensorNodesAutorunImportClicked()` |
| Export | Save a playlist to a file | `_slotSensorNodesAutorunExportClicked()` |
| Edit Triggers | Modify trigger conditions | `_slotSensorNodesAutorunTriggersEditClicked()` |
| Start | Execute the playlist | `_slotSensorNodesAutorunStartClicked()` |
| Stop | Terminate playlist execution | `_slotSensorNodesAutorunStopClicked()` |
| View | Preview operations in Attack Tab | `_slotSensorNodesAutorunViewClicked()` |

Sources:
- [fissure/Dashboard/Slots/SensorNodesTabSlots.py:16-536]()
- [fissure/callbacks/SensorNodeCallbacks.py:219-241]()

### Operation Types

Autorun playlists support two main types of operations:

1. **Single-Stage** - Execute a single flow graph or script
2. **Multi-Stage** - Execute a sequence of related flow graphs or scripts

```mermaid
sequenceDiagram
    participant D as "Dashboard"
    participant H as "HIPRFISR"
    participant SN as "Sensor Node"
    participant HW as "SDR Hardware"
    
    D->>H: Start autorun playlist
    H->>SN: Transfer playlist settings
    
    loop For each operation
        alt Single-Stage Operation
            SN->>HW: Configure hardware
            SN->>HW: Execute flow graph
            HW->>SN: Return results
        else Multi-Stage Operation
            SN->>HW: Configure hardware
            SN->>HW: Execute flow graph 1
            HW->>SN: Return results
            SN->>HW: Execute flow graph 2
            HW->>SN: Return results
            SN->>HW: Execute flow graph N...
            HW->>SN: Return results
        end
        
        SN->>H: Report operation status
        H->>D: Update UI
    end
    
    SN->>H: Playlist complete
    H->>D: Update UI
```

Sources:
- [fissure/Dashboard/Slots/SensorNodesTabSlots.py:292-384]()
- [fissure/callbacks/SensorNodeCallbacks.py:292-326]()

## Implementation Details

The Sensor Nodes Tab functionality is implemented through several key components:

### Core Components

1. **SensorNodesTabSlots.py** - Contains PyQt slot functions that handle UI interactions
2. **SensorNodeCallbacks.py** - Async callback functions for communication with sensor nodes
3. **HardwareSelectDialog.py** - UI component for hardware configuration
4. **Backend.py** - Handles communication with the HIPRFISR server

```mermaid
graph TD
    subgraph "Dashboard"
        UI["UI Components"] --> Slots["Slot Functions"]
        Slots --> Backend["Backend"]
    end
    
    subgraph "Communication Layer"
        Backend <-->|"ZMQ"| HIPRFISR["HIPRFISR"]
        HIPRFISR <-->|"ZMQ/TCP/Meshtastic"| SensorNode["Sensor Node"]
    end
    
    subgraph "Sensor Node"
        SensorNode --> Callbacks["Callback Functions"]
        Callbacks --> Hardware["Hardware Interface"]
        Hardware --> SDR["SDR Devices"]
    end
    
    classDef default stroke-width:2px;
```

Sources:
- [fissure/Dashboard/Backend.py:52-163]()
- [fissure/Dashboard/Slots/SensorNodesTabSlots.py:1-15]()
- [fissure/callbacks/SensorNodeCallbacks.py:1-18]()

### Message Flow

The communication between the Dashboard, HIPRFISR, and Sensor Nodes uses a ZeroMQ-based messaging system with several types of messages:

| Message Type | Description | Examples |
|--------------|-------------|----------|
| Commands | Instructions to execute operations | Start playlist, transfer file |
| Heartbeats | Connection status monitoring | Regular heartbeat messages |
| Status | Operation status updates | Completion, errors |
| Data | Operational data flow | IQ data, scan results |

Sources:
- [fissure/Dashboard/Backend.py:238-269]()
- [fissure/callbacks/SensorNodeCallbacks.py:18-34]()

### Low-Throughput Communication

For remote sensor nodes connected via Meshtastic, the system provides a specialized low-throughput communication mode:

```mermaid
graph TD
    Dashboard -->|"Send compact message"| HIPRFISR
    HIPRFISR -->|"Encode message"| Meshtastic["Meshtastic Interface"]
    Meshtastic -->|"Radio transmission"| RemoteDevice["Remote Meshtastic Device"]
    RemoteDevice -->|"Decode message"| SensorNode["Sensor Node"]
    
    SensorNode -->|"Execute operation"| Hardware["SDR Hardware"]
    
    SensorNode -->|"Encode response"| RemoteDevice
    RemoteDevice -->|"Radio transmission"| Meshtastic
    Meshtastic -->|"Decode response"| HIPRFISR
    HIPRFISR -->|"Process response"| Dashboard
    
    classDef default stroke-width:2px;
```

Sources:
- [fissure/callbacks/SensorNodeCallbacksLT.py:1-391]()
- [fissure/utils/codes.py:1-28]()

## Usage Examples

Here are some common usage patterns for the Sensor Nodes Tab:

### Configuring a Remote Sensor Node

1. Open the Sensor Nodes Tab
2. Click "Configure" to open the Hardware Select dialog
3. Choose "Remote" for the node type
4. Enter the IP address and port settings
5. Click "Connect" to establish connection
6. Scan for hardware and assign to categories
7. Click "OK" to save configuration

### Creating and Running an Autorun Playlist

1. Navigate to the Autorun Playlist sub-tab
2. Add operations to the playlist table
3. Configure operation parameters (type, repeat, timeout, etc.)
4. Set up triggers if needed
5. Save the playlist using "Export"
6. Select a sensor node to run the playlist
7. Click "Start" to execute the playlist

### Transferring Files to a Sensor Node

1. Navigate to the File Navigation sub-tab
2. Select a source file in the local file browser
3. Choose a destination folder on the sensor node
4. Click "Transfer" to send the file
5. Verify the file appears in the remote file browser

## Conclusion

The Sensor Nodes Tab provides comprehensive tools for managing sensor nodes within the FISSURE framework. Through this interface, users can configure hardware, transfer files, and create automated operations that enable sophisticated RF operations with minimal user intervention.

For information about specific hardware configuration details, see [Hardware Requirements](#3.1). For details on flow graphs that can be executed on sensor nodes, see [Attack and Exploit Modules](#6).

---

# Page: Library Tab

# Library Tab

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Tools/Demo_Support/DEMO.zip](Tools/Demo_Support/DEMO.zip)
- [Tools/Demo_Support/DEMO_Wifi_Exploit_Finder.py](Tools/Demo_Support/DEMO_Wifi_Exploit_Finder.py)
- [fissure/Dashboard/Slots/AttackTabSlots.py](fissure/Dashboard/Slots/AttackTabSlots.py)
- [fissure/Dashboard/Slots/LibraryTabSlots.py](fissure/Dashboard/Slots/LibraryTabSlots.py)
- [fissure/Dashboard/Slots/TopBarSlots.py](fissure/Dashboard/Slots/TopBarSlots.py)

</details>



The Library Tab in FISSURE serves as a central management interface for organizing and accessing the system's repository of RF protocols, attacks, signals of interest, and other resources. This tab allows users to browse, search, add, and manage various elements that are used throughout the FISSURE framework.

## Overview

The Library Tab provides access to FISSURE's database of RF knowledge, which is used by other tabs to perform signal detection, protocol discovery, and attack execution. This is where users can view protocol information, browse example signal images, search for specific RF signatures, and contribute new definitions to expand FISSURE's capabilities.

```mermaid
graph TD
    subgraph "Library Tab Components"
        LibraryMainTab["Library Tab"] --> GalleryView["Gallery View"]
        LibraryMainTab --> SearchFunction["Search Library"]
        LibraryMainTab --> AddToLibrary["Add to Library"]
        LibraryMainTab --> BrowseDatabase["Browse Database"]
    end
    
    subgraph "Library Database Contents"
        LibDB[(Database)] --> Protocols["Protocols"]
        LibDB --> ModulationTypes["Modulation Types"]
        LibDB --> PacketTypes["Packet Types"]
        LibDB --> SOIs["Signals of Interest (SOIs)"]
        LibDB --> FlowGraphs["Flow Graphs"]
        LibDB --> Attacks["Attack Definitions"]
    end
    
    GalleryView --> |"Displays images of"| Protocols
    SearchFunction --> |"Queries"| LibDB
    AddToLibrary --> |"Adds new entries to"| LibDB
    BrowseDatabase --> |"Views raw tables in"| LibDB
```

Sources: [fissure/Dashboard/Slots/LibraryTabSlots.py:1-77](). [fissure/Dashboard/Slots/LibraryTabSlots.py:131-268]().

## Library Gallery

The Gallery view allows users to browse visual examples of RF signals organized by protocol. This feature helps users visually identify and understand the characteristics of different RF protocols.

### Gallery Features

- Protocol-specific image browsing
- Image navigation with next/previous controls
- Image viewing at original resolution
- Automatic image scaling for display

### Gallery Implementation

The Gallery component loads images from FISSURE's gallery directory and displays them based on the selected protocol. Images are automatically scaled to fit the display area while maintaining their aspect ratio.

```mermaid
sequenceDiagram
    participant User
    participant ProtocolSelector["Protocol Selector"]
    participant ImageList["Image List"]
    participant ImageViewer["Image Viewer"]
    participant GalleryDir["Gallery Directory"]
    
    User->>ProtocolSelector: Select protocol
    ProtocolSelector->>GalleryDir: Request protocol images
    GalleryDir->>ImageList: Return matching images
    User->>ImageList: Select image
    ImageList->>GalleryDir: Request image file
    GalleryDir->>ImageViewer: Load image
    ImageViewer->>ImageViewer: Scale image
    ImageViewer->>User: Display image
    
    User->>ImageViewer: Click "Next"
    ImageViewer->>ImageList: Select next image
    ImageList->>GalleryDir: Request image file
    GalleryDir->>ImageViewer: Load image
    ImageViewer->>User: Display image
```

Sources: [fissure/Dashboard/Slots/LibraryTabSlots.py:17-98]().

## Library Search

The Library Search functionality allows users to search through the FISSURE database for specific RF signals, protocols, and attack definitions. Users can specify search criteria including frequency, modulation type, bandwidth, and other signal characteristics.

### Search Features

- Search by signal parameters (frequency, bandwidth, modulation type)
- Search by field values (in binary or hex format)
- Option to use current SOI parameters in search
- Configurable search margins for frequency and bandwidth

When a search is initiated, the system queries the database and displays matching results in a table, providing a quick way to find relevant information or confirm if a detected signal matches known patterns.

```mermaid
graph TD
    subgraph "Search Interface"
        SearchParams["Search Parameters"] --> FreqParam["Frequency"]
        SearchParams --> ModParam["Modulation Type"]
        SearchParams --> BWParam["Bandwidth"]
        SearchParams --> ContParam["Continuous Signal"]
        SearchParams --> StartFreqParam["Start Frequency"]
        SearchParams --> EndFreqParam["End Frequency"]
        SearchParams --> FieldValParam["Field Value"]
    end
    
    subgraph "Search Controls"
        CurrentSOIButton["Use Current SOI"]
        ConvertBinButton["Convert to Binary"]
        ConvertHexButton["Convert to Hex"]
        SearchButton["Search Library"]
    end
    
    subgraph "Results Display"
        ResultsTable["Results Table"]
    end
    
    CurrentSOIButton -->|"Populates"| SearchParams
    FieldValParam -->|"Can be converted"| ConvertBinButton
    FieldValParam -->|"Can be converted"| ConvertHexButton
    SearchParams -->|"Defines query"| SearchButton
    SearchButton -->|"Sends to backend"| BackendSearch["searchLibrary()"]
    BackendSearch -->|"Updates"| ResultsTable
```

Sources: [fissure/Dashboard/Slots/LibraryTabSlots.py:101-129](). [fissure/Dashboard/Slots/LibraryTabSlots.py:252-270](). [fissure/Dashboard/Slots/LibraryTabSlots.py:493-538]().

## Adding to Library

The "Add to Library" functionality is one of the most powerful features of the Library Tab, allowing users to expand FISSURE's capabilities by adding new definitions for protocols, modulation types, packet structures, and more.

### Types of Items That Can Be Added

1. **Protocols** - Define new RF protocol specifications
2. **Modulation Types** - Add new modulation schemes for existing protocols
3. **Packet Types** - Define packet structures with fields and default values
4. **Signals of Interest** - Add known signal specifications
5. **Demodulation Flow Graphs** - Add signal processing configurations
6. **Attacks** - Import attack definitions and flow graphs

### Add to Library Process

```mermaid
flowchart TD
    Start(["Add to Library"]) --> SelectType["Select Item Type"]
    
    SelectType -->|"Protocol"| NewProtocol["Enter Protocol Name"]
    SelectType -->|"Modulation Type"| SelectProtocol1["Select Protocol"] --> NewModulation["Enter Modulation Type"]
    SelectType -->|"Packet Type"| SelectProtocol2["Select Protocol"] --> NewPacket["Enter Packet Name"] --> DefineFields["Define Fields"]
    SelectType -->|"SOI"| SelectProtocol3["Select Protocol"] --> SOIParams["Enter SOI Parameters"]
    SelectType -->|"Demodulation Flow Graph"| SelectProtocol4["Select Protocol"] --> SelectModulation["Select Modulation Type"] --> BrowseFile["Browse for Flow Graph"]
    SelectType -->|"Attack"| SelectProtocol5["Select Protocol"] --> SelectAttackType["Select Attack Type"] --> SelectCategory["Select Attack Category"] --> ImportFile["Select Attack File"]
    
    NewProtocol --> Submit["Submit to Library"]
    NewModulation --> Submit
    DefineFields --> Submit
    SOIParams --> Submit
    BrowseFile --> OutputType["Select Output Type"] --> Submit
    ImportFile --> EnterName["Enter Attack Name"] --> Submit
    
    Submit --> Database[(Library Database)]
```

Sources: [fissure/Dashboard/Slots/LibraryTabSlots.py:131-204](). [fissure/Dashboard/Slots/LibraryTabSlots.py:234-763]().

### Adding Protocol Definitions

When adding a new protocol, users provide a unique name for the protocol. This creates a new entry in the protocols table that can then be populated with modulation types, packet definitions, and other protocol-specific information.

### Adding Modulation Types

Modulation types are added within the context of a specific protocol. The system ensures that the modulation type doesn't already exist for the selected protocol before adding it.

### Adding Packet Types

The packet type definition interface allows users to define:
- Field names and lengths
- Default values for fields
- CRC (Cyclic Redundancy Check) fields and their ranges

Users can add, remove, and reorder fields to build complete packet structure definitions.

```mermaid
graph TD
    subgraph "Packet Definition Interface"
        PacketName["Packet Name"]
        FieldTable["Field Table"]
        AddField["Add Field Button"]
        RemoveField["Remove Field Button"]
        MoveUp["Move Up Button"]
        MoveDown["Move Down Button"]
    end
    
    FieldTable -->|"Contains"| FieldRows["Field Rows"]
    FieldRows -->|"Contains"| FieldName["Field Name"]
    FieldRows -->|"Contains"| FieldLength["Field Length"]
    FieldRows -->|"Contains"| DefaultValue["Default Value"]
    FieldRows -->|"Contains"| IsCRC["Is CRC Checkbox"]
    FieldRows -->|"Contains"| CRCRange["CRC Range"]
    
    AddField -->|"Creates"| NewField["New Field Row"]
    RemoveField -->|"Removes"| SelectedField["Selected Field"]
    MoveUp -->|"Reorders"| FieldOrder["Field Order"]
    MoveDown -->|"Reorders"| FieldOrder
```

Sources: [fissure/Dashboard/Slots/LibraryTabSlots.py:313-455]().

### Adding Signals of Interest (SOIs)

Users can add SOI definitions with the following parameters:
- Subtype/Label
- Center frequency
- Start and end frequencies
- Bandwidth
- Continuity (continuous or pulsed)
- Modulation type
- Notes

The system also provides a button to use the current SOI parameters from the TSI tab to save time.

### Adding Demodulation Flow Graphs

Demodulation flow graphs are added by:
1. Selecting the protocol and modulation type
2. Browsing for the flow graph file (.py)
3. Selecting the output type (Stream, Tagged Stream, Message/PDU)
4. Selecting the supported hardware

The system copies the flow graph files (.py and .grc) to the appropriate directory in the FISSURE library.

### Adding Attacks

The attack import functionality allows users to add new attack definitions to the library. This includes:

1. Selecting the attack type (Single-Stage)
2. Choosing an attack category
3. Selecting the source file for the attack
4. Configuring hardware and modulation type

```mermaid
graph TD
    subgraph "Attack Import Process"
        SelectAttackType["Select Attack Type"]
        SelectCategory["Select Attack Category"]
        SelectFile["Select Source File"]
        AttackName["Enter Attack Name"]
        NewFileName["Enter New Filename"]
        SelectHardware["Select Hardware"]
        SelectModulation["Select Modulation"]
        IncludeGRC["Include .grc File Checkbox"]
    end
    
    SelectAttackType -->|"Single-Stage"| SingleStageConfig["Single-Stage Configuration"]
    SelectAttackType -->|"Multi-Stage"| MultiStageConfig["Multi-Stage Configuration"]
    
    SingleStageConfig --> SelectCategory
    SingleStageConfig --> SelectModulation
    
    SelectCategory --> SelectFile
    SelectFile -->|"Python .py file"| PyFileSelected["Python File Selected"]
    PyFileSelected --> AttackName
    PyFileSelected --> NewFileName
    PyFileSelected --> IncludeGRC
    
    SelectHardware --> Submit["Add to Library"]
    SelectModulation --> Submit
    NewFileName --> Submit
    AttackName --> Submit
```

Sources: [fissure/Dashboard/Slots/LibraryTabSlots.py:154-199](). [fissure/Dashboard/Slots/LibraryTabSlots.py:234-249](). [fissure/Dashboard/Slots/LibraryTabSlots.py:458-763]().

## Library Browse

The Browse functionality provides direct access to the raw database tables within the FISSURE library. This allows technical users to examine the structure and content of the database for troubleshooting or advanced usage.

Users can select from different tables, and the system will display the contents in a structured table format. This provides a low-level view of the database that complements the more user-friendly interfaces for adding and searching content.

Sources: [fissure/Dashboard/Slots/LibraryTabSlots.py:794-803]().

## Integration with Other Tabs

The Library Tab is deeply integrated with other components of the FISSURE system. It provides the data and definitions that power many of the system's capabilities.

```mermaid
graph TD
    subgraph "Library Tab"
        Library["Library Tab"]
        Gallery["Gallery View"]
        Search["Search Function"]
        AddLib["Add to Library"]
        Browse["Browse Database"]
    end
    
    subgraph "Other FISSURE Tabs"
        TSITab["TSI Tab"]
        PDTab["Protocol Discovery Tab"]
        AttackTab["Attack Tab"]
        PacketEditor["Packet Editor"]
    end
    
    Library ---->|"Provides protocol definitions"| TSITab
    Library ---->|"Provides demodulation flow graphs"| PDTab
    Library ---->|"Provides attack templates"| AttackTab
    Library ---->|"Provides packet structures"| PacketEditor
    
    PDTab ---->|"Can add discovered protocols"| AddLib
    TSITab ---->|"Can provide SOI data"| Search
    AttackTab ---->|"Uses packet structures"| Library
```

Sources: [fissure/Dashboard/Slots/AttackTabSlots.py:19-120](). [fissure/Dashboard/Slots/TopBarSlots.py:77-129]().

## Library Workflow Examples

### Example: Searching for a Signal in the Library

1. Navigate to the Library Tab
2. Select the "Search Library" area
3. Enter the frequency, modulation type, and other parameters
4. Alternatively, click "Use Current SOI" to populate from the TSI tab
5. Click "Search Library" to query the database
6. Review results in the search results table

### Example: Adding a New Protocol Definition

1. Navigate to the Library Tab
2. Select "Add to Library"
3. Choose "New Protocol" from the protocol dropdown
4. Enter the protocol name
5. Click "Add to Library"
6. Add modulation types, packet types, SOIs, and demodulation flow graphs to the new protocol

### Example: Importing an Attack

1. Navigate to the Library Tab
2. Select "Add to Library"
3. Select an existing protocol and choose "Attack" as the data type
4. Select the attack type (Single-Stage)
5. Choose the attack category
6. Click "Select" to browse for the attack file (.py)
7. Enter the attack name and filename
8. Select the hardware and modulation type
9. Click "Add to Library"

## Technical Implementation

The Library Tab functionality is primarily implemented in the `fissure/Dashboard/Slots/LibraryTabSlots.py` file, which contains the slot functions that handle user interactions with the UI elements in the Library Tab.

Key backend functions:
- `fissure.utils.library.getProtocols()` - Retrieves the list of protocols
- `fissure.utils.library.getModulations()` - Retrieves modulation types for a protocol
- `fissure.utils.library.getPacketTypes()` - Retrieves packet types for a protocol
- `fissure.utils.library.getFields()` - Retrieves fields for a packet type
- `fissure.utils.library.getFieldData()` - Retrieves data for a specific field
- `fissure.utils.library.addToLibrary()` - Adds new items to the library

The Library tab serves as the knowledge management system for FISSURE, enabling users to build a comprehensive database of RF protocols, signals, and attacks that is used throughout the framework's operation.

---

# Page: Sensor Nodes

# Sensor Nodes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UI/hardware_select.ui](UI/hardware_select.ui)
- [fissure/Dashboard/Backend.py](fissure/Dashboard/Backend.py)
- [fissure/Dashboard/Slots/ArchiveTabSlots.py](fissure/Dashboard/Slots/ArchiveTabSlots.py)
- [fissure/Dashboard/Slots/HardwareSelectSlots.py](fissure/Dashboard/Slots/HardwareSelectSlots.py)
- [fissure/Dashboard/UI_Components/HardwareSelectDialog.py](fissure/Dashboard/UI_Components/HardwareSelectDialog.py)
- [fissure/Sensor_Node/Sensor_Node_Config/default.yaml](fissure/Sensor_Node/Sensor_Node_Config/default.yaml)
- [fissure/Server/HiprFisr.py](fissure/Server/HiprFisr.py)
- [fissure/callbacks/DashboardCallbacksLT.py](fissure/callbacks/DashboardCallbacksLT.py)
- [fissure/callbacks/HiprFisrCallbacksLT.py](fissure/callbacks/HiprFisrCallbacksLT.py)
- [fissure/callbacks/SensorNodeCallbacks.py](fissure/callbacks/SensorNodeCallbacks.py)
- [fissure/callbacks/SensorNodeCallbacksLT.py](fissure/callbacks/SensorNodeCallbacksLT.py)
- [fissure/comms/FissureMeshtasticNode.py](fissure/comms/FissureMeshtasticNode.py)
- [fissure/utils/codes.py](fissure/utils/codes.py)
- [fissure/utils/hardware.py](fissure/utils/hardware.py)

</details>



Sensor Nodes are distributed components in the FISSURE framework that control RF hardware devices, execute signal operations, and communicate with the central HiprFisr server. They act as the bridge between the software framework and physical radio frequency (RF) hardware such as Software Defined Radios (SDRs).

For information about HiprFisr server which coordinates Sensor Nodes, see the System Architecture page.

## Overview

Sensor Nodes in FISSURE serve as the operational endpoints that interact directly with RF hardware. Each Sensor Node can be configured to work with various types of hardware devices and perform different functions including Target Signal Identification (TSI), Protocol Discovery (PD), executing attacks, recording/playing IQ data, and working with archived signals.

The system supports up to five simultaneous Sensor Nodes that can be either local (running on the same machine as the HiprFisr server) or remote (running on separate machines across a network). Remote nodes can use either standard IP networking or Meshtastic for low-bandwidth applications.

```mermaid
graph TD
    subgraph "FISSURE System"
        Dashboard["Dashboard UI"]
        HiprFisr["HiprFisr Server"]
        
        subgraph "Sensor Nodes"
            SN1["Sensor Node 1"]
            SN2["Sensor Node 2"]
            SN3["Sensor Node 3...5"]
        end
        
        subgraph "Hardware"
            SDR1["SDR Hardware<br>(USRP, HackRF, RTL-SDR, etc.)"]
            SDR2["SDR Hardware"]
            SDR3["SDR Hardware"]
        end
    end
    
    Dashboard <--> HiprFisr
    
    HiprFisr <--> SN1
    HiprFisr <--> SN2
    HiprFisr <--> SN3
    
    SN1 --> SDR1
    SN2 --> SDR2
    SN3 --> SDR3
    
    class SN1,SN2,SN3 sensorNode;
    class SDR1,SDR2,SDR3 hardware;
```

Sources: [fissure/Server/HiprFisr.py:46-99](), [fissure/Sensor_Node/Sensor_Node_Config/default.yaml:1-43]()

## Sensor Node Configuration

Each Sensor Node is configured through a detailed YAML configuration that defines its identity, network settings, hardware connections, and operational parameters. The default configuration is stored in `default.yaml` within the Sensor Node directory.

### Core Configuration Parameters

The core parameters of a Sensor Node include:

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| nickname | Identifying name for the node | "Local Sensor Node" |
| location | Physical or logical location of the node | "Lab Room 101" |
| notes | Additional information about the node | "Primary testing node" |
| local_remote | Whether node is local or remote | "local" or "remote" |
| enabled_disabled | Node activation status | "enabled" or "disabled" |
| network_type | Connection method | "IP" or "Meshtastic" |

### Network Configuration

Depending on the network type, Sensor Nodes have different connection parameters:

**IP-Based Configuration:**
```yaml
ip_address: '127.0.0.1'  # Local loopback for local nodes
msg_port: '5052'         # Message port for ZMQ communication
hb_port: '5051'          # Heartbeat port for ZMQ communication
```

**Meshtastic Configuration:**
```yaml
meshtastic_serial_port: '/dev/ttyACM0'     # Serial port for Meshtastic device
meshtastic_serial_baud_rate: '115200'      # Baud rate for serial connection
```

### GPS Configuration

Sensor Nodes can use GPS for location tracking:

```yaml
gps:
     gps_autostart: false
     gps_tak_beacon: false            # Beacons to HIPRFISR, forwards to TAK
     gps_position:                     # Default starting position
          latitude: 40.712776
          longitude: -74.005974
          altitude: 10.5
     gps_source: Meshtastic           # gpsd or Meshtastic
     gps_update_interval_seconds: 20  # 300
     gpsd_serial_port: '/dev/ttyACM0'
```

### Hardware Configuration

Each Sensor Node can have multiple hardware devices configured for different operations:

```mermaid
graph TD
    SensorNode["Sensor Node"]
    
    subgraph "Hardware Configuration"
        TSI["TSI Hardware"]
        PD["Protocol Discovery Hardware"]
        Attack["Attack Hardware"]
        IQ["IQ Data Hardware"]
        Archive["Archive Hardware"]
    end
    
    SensorNode --> TSI
    SensorNode --> PD
    SensorNode --> Attack
    SensorNode --> IQ
    SensorNode --> Archive
    
    TSI --> TSI_Config["Type, UID, Radio Name,<br>Serial, Network Interface,<br>IP Address, Daughterboard"]
    PD --> PD_Config["Type, UID, Radio Name,<br>Serial, Network Interface,<br>IP Address, Daughterboard"]
    Attack --> Attack_Config["Type, UID, Radio Name,<br>Serial, Network Interface,<br>IP Address, Daughterboard"]
    IQ --> IQ_Config["Type, UID, Radio Name,<br>Serial, Network Interface,<br>IP Address, Daughterboard"]
    Archive --> Archive_Config["Type, UID, Radio Name,<br>Serial, Network Interface,<br>IP Address, Daughterboard"]
```

Each hardware entry contains the following information:
- **Type**: Hardware type (e.g., "USRP X3x0", "HackRF", "RTL2832U")
- **UID**: Unique identifier
- **Radio Name**: User-assigned name for the radio
- **Serial**: Serial number of the device
- **Network Interface**: Network interface (for networked devices)
- **IP Address**: IP address (for networked devices)
- **Daughterboard**: Type of daughterboard (for applicable devices)

Sources: [fissure/Sensor_Node/Sensor_Node_Config/default.yaml:1-43](), [fissure/Dashboard/Slots/HardwareSelectSlots.py:15-227]()

## Sensor Node Management

The Dashboard provides a dedicated interface for managing Sensor Nodes through the Hardware Select Dialog. This interface allows users to:

1. Configure node settings (local/remote, network parameters)
2. Scan for and configure hardware devices
3. Test connections to remote nodes
4. Launch local Sensor Nodes
5. Configure autorun playlists
6. Set logging levels

### Hardware Detection

Sensor Nodes can automatically detect connected hardware using various detection methods:

1. **Scan**: Automatically scans for all supported hardware devices
2. **Probe**: Queries detailed information from specific hardware
3. **Guess**: Attempts to fill in missing details for partially detected hardware

The following hardware types are supported:

```
Computer, USRP X3x0, USRP B2x0, HackRF, RTL2832U, 802.11x Adapter, 
USRP B20xmini, LimeSDR, bladeRF, Open Sniffer, PlutoSDR, USRP2, 
USRP N2xx, bladeRF 2.0, USRP X410, RSPduo, RSPdx, RSPdx R2
```

Sources: [fissure/Dashboard/UI_Components/HardwareSelectDialog.py:11-387](), [fissure/utils/hardware.py:16-35]()

## Communication Architecture

Sensor Nodes use a sophisticated communication architecture to interact with the HiprFisr server and, by extension, the Dashboard. The communication model supports both high-throughput (IP-based) and low-throughput (Meshtastic-based) options.

```mermaid
sequenceDiagram
    participant Dashboard
    participant HiprFisr
    participant SensorNode
    participant Hardware
    
    Note over Dashboard,SensorNode: ZMQ/IP Communication (High Throughput)
    
    Dashboard->>HiprFisr: Configure sensor node
    HiprFisr->>SensorNode: Forward configuration
    SensorNode->>Hardware: Configure hardware
    Hardware->>SensorNode: Signal data/results
    SensorNode->>HiprFisr: Forward data
    HiprFisr->>Dashboard: Display results
    
    loop Heartbeat Mechanism
        HiprFisr-->>SensorNode: Send heartbeat
        SensorNode-->>HiprFisr: Return heartbeat
    end
    
    Note over Dashboard,SensorNode: Meshtastic Communication (Low Throughput)
    
    Dashboard->>HiprFisr: Request node info
    HiprFisr->>SensorNode: Forward request (compressed)
    SensorNode->>HiprFisr: Return essential data
    HiprFisr->>Dashboard: Display limited info
```

### IP-Based Communication

The primary communication method uses ZeroMQ (ZMQ) over IP networks:

1. **Message Port**: Used for command and data messages
2. **Heartbeat Port**: Used for connection status and health monitoring
3. **Data Types**: Supports rich data types and large payloads

### Meshtastic Communication

For low-bandwidth scenarios (e.g., long-range deployments), Sensor Nodes can communicate using Meshtastic:

1. **Serial Connection**: Uses serial port to connect to Meshtastic device
2. **Message Compression**: Uses compact codes to represent commands
3. **Binary Encoding**: Employs msgpack and binary hexlification to reduce message size
4. **Command Subsetting**: Supports a reduced command set appropriate for low-bandwidth links

Sources: [fissure/Server/HiprFisr.py:236-288](), [fissure/comms/FissureMeshtasticNode.py:21-134](), [fissure/utils/codes.py:1-28]()

## Sensor Node Operations

Sensor Nodes can perform various operations including signal detection, protocol discovery, attack execution, and data collection. These operations are implemented as flow graphs and can be executed on demand or scheduled through autorun playlists.

### Flow Graph Execution

Flow graphs are the primary method for signal processing and RF operations:

```mermaid
graph TD
    SensorNode["Sensor Node"]
    
    subgraph "Flow Graph Types"
        TSI_FG["TSI Flow Graphs"]
        PD_FG["Protocol Discovery Flow Graphs"]
        Attack_FG["Attack Flow Graphs"]
        IQ_FG["IQ Data Flow Graphs"]
        Inspection_FG["Inspection Flow Graphs"]
        Sniffer_FG["Sniffer Flow Graphs"]
    end
    
    SensorNode --> TSI_FG
    SensorNode --> PD_FG
    SensorNode --> Attack_FG
    SensorNode --> IQ_FG
    SensorNode --> Inspection_FG
    SensorNode --> Sniffer_FG
    
    TSI_FG --> Detector["Detector (Wideband)"]
    PD_FG --> Protocol["Protocol Analysis"]
    Attack_FG --> SingleStage["Single-Stage Attack"]
    Attack_FG --> MultiStage["Multi-Stage Attack"]
    IQ_FG --> Record["IQ Recording"]
    IQ_FG --> Playback["IQ Playback"]
    Inspection_FG --> GUI["GUI-based Analysis"]
    Sniffer_FG --> Wireshark["Wireshark Integration"]
```

### Autorun Playlists

Sensor Nodes support automated execution of operations through playlists:

1. **Sequence Definition**: Define sequence of operations to execute
2. **Timing Control**: Set delays and durations for operations
3. **Trigger Conditions**: Configure conditions that trigger playlist execution
4. **Repetition**: Define whether operations should loop or execute once

### File Management

Sensor Nodes include functionality for managing files:

1. **File Transfer**: Move files between Dashboard and Sensor Nodes
2. **Directory Navigation**: Browse and manage files on Sensor Nodes
3. **Recording Storage**: Save captured data to organized directories
4. **Archive Playback**: Replay archived signals through hardware

Sources: [fissure/callbacks/SensorNodeCallbacks.py:220-368](), [fissure/Dashboard/Slots/ArchiveTabSlots.py:260-422]()

## GPS Integration

Sensor Nodes support GPS functionality for location tracking and mapping:

1. **GPS Sources**:
   - **gpsd**: Standard Linux GPS daemon
   - **Meshtastic**: Integrated GPS in Meshtastic devices
   - **Manual Position**: Configured static position

2. **TAK Integration**: Location data can be forwarded to Tactical Assault Kit (TAK) for geospatial awareness
   
3. **GPS Beaconing**: Periodic position updates can be broadcast

4. **Coordinate Formats**: Support for various coordinate formats and conversions

Sources: [fissure/Sensor_Node/Sensor_Node_Config/default.yaml:10-19](), [fissure/callbacks/SensorNodeCallbacksLT.py:143-188]()

## Sensor Node Types

### Local Sensor Node

A Local Sensor Node runs on the same machine as the HiprFisr server. Local nodes:

- Use loopback IP address (`127.0.0.1`) for communication
- Have direct access to locally connected hardware
- Can be launched directly from the Dashboard
- Allow for simplified configuration (default ports and settings)

The system enforces that only one Sensor Node can be configured as "local" at any given time.

### Remote Sensor Node

Remote Sensor Nodes run on separate machines from the HiprFisr server. Remote nodes:

- Require specific IP address configuration
- Need network connectivity to the HiprFisr server
- Can be located anywhere with network access
- Allow distributing RF operations across multiple physical locations
- Can use either IP or Meshtastic communication methods

Sources: [fissure/Dashboard/UI_Components/HardwareSelectDialog.py:47-106](), [fissure/Dashboard/Slots/HardwareSelectSlots.py:182-205]()

## Hardware Support and Integration

Sensor Nodes provide a hardware abstraction layer that allows consistent operation across different SDR devices. Each hardware type has specific properties that affect operation:

| Hardware Type | Frequency Range | Channels | Connection | Key Features |
|---------------|----------------|----------|------------|--------------|
| USRP X3x0 | 1 MHz - 6 GHz | Multiple | Network | High performance, MIMO |
| HackRF | 1 MHz - 6 GHz | Single | USB | Portable, half-duplex |
| RTL2832U | 64 MHz - 1.7 GHz | Single | USB | Low cost, receive only |
| LimeSDR | 1 MHz - 3.8 GHz | Multiple | USB | Full-duplex, MIMO |
| PlutoSDR | 325 MHz - 3.8 GHz | Single | USB/Network | Compact, full-duplex |

The hardware integration includes:

1. **Hardware Detection**: Automated scanning and identification
2. **Parameter Configuration**: Setting device-specific parameters
3. **Frequency Bound Checking**: Ensuring operations stay within device capabilities
4. **Channel/Daughterboard Management**: Supporting complex multi-channel devices

Sources: [fissure/utils/hardware.py:38-444](), [fissure/Dashboard/Slots/HardwareSelectSlots.py:94-146]()

## Autorun and Automation

Sensor Nodes support automated operation through playlists and triggers:

```mermaid
graph TD
    Start["Autorun Trigger"] --> Condition["Trigger Condition<br>(Time, Event)"]
    Condition --> Playlist["Autorun Playlist"]
    
    Playlist --> Task1["Task 1<br>(Signal Detection)"]
    Task1 --> Task2["Task 2<br>(Attack Execution)"]
    Task2 --> Task3["Task 3<br>(Data Collection)"]
    
    subgraph "Execution Controls"
        Timing["Task Timing<br>(Delays, Durations)"]
        Params["Task Parameters<br>(Variables, Settings)"]
        Flow["Execution Flow<br>(Sequential, Loop)"]
    end
    
    Playlist --- Timing
    Playlist --- Params
    Playlist --- Flow
    
    Task3 --> Decision{"Loop?"}
    Decision -->|"Yes"| Task1
    Decision -->|"No"| End["End Execution"]
```

### Physical Fuzzing

Sensor Nodes can perform physical layer fuzzing operations that systematically vary signal parameters:

1. **Target Variables**: Select specific variables to manipulate
2. **Fuzzing Types**: Random, sequential, or targeted value manipulation
3. **Bounds Control**: Set minimum and maximum values for each variable
4. **Period Control**: Set update period for value changes

Sources: [fissure/callbacks/SensorNodeCallbacks.py:220-288](), [fissure/callbacks/SensorNodeCallbacks.py:256-290]()

## Troubleshooting and Logging

Sensor Nodes include comprehensive logging and diagnostics capabilities:

1. **Console Logging**: Real-time logs displayed in the console
2. **File Logging**: Persistent logs stored in log files
3. **Log Levels**: Configurable verbosity (DEBUG, INFO, WARNING, ERROR)
4. **Connection Status**: Heartbeat mechanism to detect connection issues
5. **Hardware Probing**: Detailed hardware diagnostics

Common issues and solutions:

1. **Connection Failures**: Check network settings, firewall rules, and port availability
2. **Hardware Detection Issues**: Ensure devices are properly connected and powered
3. **Flow Graph Execution Errors**: Verify hardware compatibility and configuration
4. **GPS Problems**: Check GPS device connections and driver installation

Sources: [fissure/Sensor_Node/Sensor_Node_Config/default.yaml:7-9](), [fissure/Server/HiprFisr.py:574-687]()

## Security Considerations

When deploying Sensor Nodes, consider these security aspects:

1. **Network Exposure**: Remote nodes expose network ports that should be properly secured
2. **Authentication**: The system does not include built-in authentication for node connections
3. **Privilege Requirements**: Some operations require elevated privileges (e.g., accessing hardware)
4. **RF Regulations**: Ensure operations comply with local regulations regarding RF transmissions
5. **Physical Security**: Secure physical access to remote sensor node hardware

## Conclusion

Sensor Nodes are the operational endpoints of the FISSURE framework, providing the interface between the software system and RF hardware. They support a wide range of hardware devices, operations, and communication methods, allowing for flexible deployment in various scenarios from local testing to distributed RF monitoring and security research.

The modular design enables future extension with additional hardware support, operations, and communication methods while maintaining a consistent interface through the HiprFisr server and Dashboard UI.

---

# Page: Hardware Configuration

# Hardware Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UI/hardware_select.ui](UI/hardware_select.ui)
- [fissure/Dashboard/Backend.py](fissure/Dashboard/Backend.py)
- [fissure/Dashboard/Slots/HardwareSelectSlots.py](fissure/Dashboard/Slots/HardwareSelectSlots.py)
- [fissure/Dashboard/UI_Components/HardwareSelectDialog.py](fissure/Dashboard/UI_Components/HardwareSelectDialog.py)
- [fissure/callbacks/SensorNodeCallbacks.py](fissure/callbacks/SensorNodeCallbacks.py)
- [fissure/callbacks/SensorNodeCallbacksLT.py](fissure/callbacks/SensorNodeCallbacksLT.py)
- [fissure/utils/codes.py](fissure/utils/codes.py)
- [fissure/utils/hardware.py](fissure/utils/hardware.py)

</details>



This document describes the process of configuring hardware devices for use with FISSURE sensor nodes. It covers hardware scanning, identification, configuration, and assignment to different FISSURE components. For information about setting up remote sensor nodes, see [Remote Sensor Nodes](#5.2).

## Overview of Hardware Configuration

The Hardware Configuration in FISSURE enables users to discover, configure, and assign radio hardware devices to sensor nodes. Each sensor node can be configured with multiple hardware devices that serve different purposes within the FISSURE framework (TSI, Protocol Discovery, Attack, IQ Data, and Archive components).

```mermaid
graph TD
    subgraph "Hardware Configuration Flow"
        Start["Access Sensor Nodes Tab"] --> SN["Select Sensor Node"]
        SN --> ConfigType["Choose Configuration Type"]
        ConfigType -->|Local| LocalConfig["Configure Local Hardware"]
        ConfigType -->|Remote| RemoteConfig["Configure Remote Hardware"]
        ConfigType -->|Meshtastic| MeshConfig["Configure Meshtastic"]
        
        LocalConfig --> Scan["Scan for Hardware"]
        RemoteConfig --> Scan
        MeshConfig --> Scan
        
        Scan --> Detect["Hardware Detection"]
        Detect --> Probe["Probe Hardware Details"]
        Probe --> Assign["Assign to Components"]
        
        Assign -->|TSI| TSIHardware["Target Signal Identifier Hardware"]
        Assign -->|PD| PDHardware["Protocol Discovery Hardware"]
        Assign -->|Attack| AttackHardware["Attack Hardware"]
        Assign -->|IQ| IQHardware["IQ Data Hardware"]
        Assign -->|Archive| ArchiveHardware["Archive Hardware"]
        
        Export["Export Configuration"] --> Storage["YAML File"]
        Storage --> Import["Import Configuration"]
        Import --> Assign
    end
```

Sources: [fissure/Dashboard/Slots/HardwareSelectSlots.py:15-462](), [fissure/Dashboard/UI_Components/HardwareSelectDialog.py:15-342]()

## Supported Hardware Types

FISSURE supports various Software-Defined Radio (SDR) hardware platforms. Each hardware type has specific capabilities and limitations that affect its use within the system.

| Hardware Type | Description | Frequency Range (MHz) | Identification Method |
|---------------|-------------|------------------------|----------------------|
| USRP X3x0 | Universal Software Radio Peripheral X300/X310 | 10-6000 (varies by daughterboard) | IP Address |
| USRP B2x0 | Universal Software Radio Peripheral B200/B210 | 70-6000 | Serial Number |
| HackRF | Portable SDR platform | 1-6000 | Serial Number |
| RTL2832U | Low-cost SDR receiver | 64-1700 | Serial Number |
| 802.11x Adapter | WiFi network adapters | 2400-5900 | Network Interface |
| USRP B20xmini | Compact USRP B200mini/B205mini | 70-6000 | Serial Number |
| LimeSDR | Open source SDR platform | 1-3800 | Serial Number |
| bladeRF | USB 3.0 SDR platform | 280-3800 | Serial Number |
| bladeRF 2.0 | Enhanced bladeRF platform | 70-6000 | Serial Number |
| PlutoSDR | Compact SDR learning module | 325-3800 | IP Address |
| USRP X410 | High-performance USRP platform | 1-7200 | IP Address |
| RSPduo/RSPdx | SDRplay receivers | 0.001-2000 | Serial Number |

Sources: [fissure/utils/hardware.py:16-35](), [fissure/utils/hardware.py:247-445]()

## Hardware Configuration Interface

The Hardware Configuration interface is accessed through the Sensor Nodes tab in the FISSURE Dashboard. This interface allows users to manage hardware for up to five separate sensor nodes through a tabbed interface.

```mermaid
graph TD
    subgraph "Hardware Configuration Interface"
        HWUI["Hardware Select Dialog"] --> NodeTabs["Sensor Node Tabs (1-5)"]
        
        NodeTabs --> GeneralSection["General Information Section"]
        GeneralSection --> Nickname["Nickname Field"]
        GeneralSection --> Location["Location Field"]
        GeneralSection --> Notes["Notes Field"]
        
        NodeTabs --> NetworkSection["Network Type Section"]
        NetworkSection --> IPConfig["IP-Based Configuration"]
        NetworkSection --> MeshtasticConfig["Meshtastic Configuration"]
        
        NodeTabs --> HWSection["Hardware Tables Section"]
        HWSection --> ScanButton["Scan Button"]
        HWSection --> ScanResults["Scan Results Table"]
        HWSection --> ProbeButton["Probe Button"]
        HWSection --> HWAssignment["Hardware Assignment Buttons"]
        
        HWAssignment --> TSITable["TSI Hardware Table"]
        HWAssignment --> PDTable["PD Hardware Table"]
        HWAssignment --> AttackTable["Attack Hardware Table"]
        HWAssignment --> IQTable["IQ Hardware Table"]
        HWAssignment --> ArchiveTable["Archive Hardware Table"]
        
        NodeTabs --> ActionSection["Action Buttons"]
        ActionSection --> Import["Import Button"]
        ActionSection --> Export["Export Button"]
        ActionSection --> Apply["Apply Button"]
        ActionSection --> Cancel["Cancel Button"]
    end
```

Sources: [fissure/Dashboard/UI_Components/HardwareSelectDialog.py:15-342](), [UI/hardware_select.ui:1-645]()

### Local vs. Remote Configuration

FISSURE provides two primary configuration modes for sensor nodes:

1. **Local Configuration**: Used when the hardware is directly connected to the same computer running the FISSURE Dashboard. The system supports only one local sensor node.

2. **Remote Configuration**: Used for connecting to hardware attached to remote sensor nodes via network connections. The system supports multiple remote sensor nodes.

Each hardware type has a specific hardware ID column that is used for identification:

```mermaid
graph LR
    subgraph "Hardware Identification Method by Type"
        Hardware["Hardware Type"] --> IDCOL["ID Column"]
        
        IDCOL -->|"USRP X3x0/USRP2/N2xx/X410/PlutoSDR"| IPAddress["IP Address (Col 5)"]
        IDCOL -->|"USRP B2x0/HackRF/RTL2832U/B20xmini/LimeSDR/bladeRF/bladeRF 2.0/RSPduo/RSPdx"| Serial["Serial Number (Col 3)"]
        IDCOL -->|"802.11x Adapter"| NetInterface["Network Interface (Col 4)"]
    end
```

Sources: [fissure/utils/hardware.py:38-89](), [fissure/Dashboard/Slots/HardwareSelectSlots.py:810-875]()

## Hardware Scanning and Detection

Hardware scanning is a fundamental process in FISSURE that allows the system to discover connected hardware devices. When a scan is initiated, FISSURE attempts to detect all hardware devices matching the selected types.

### Hardware Scan Process

```mermaid
sequenceDiagram
    participant User
    participant Dashboard as Dashboard UI
    participant Backend as Backend System
    participant HiprFisr as HiprFisr Server
    participant SensorNode as Sensor Node
    participant Hardware as Hardware Devices
    
    User->>Dashboard: Click "Scan" button
    Dashboard->>Backend: scanHardware(tab_index, hardware_list)
    Backend->>HiprFisr: Send scan request
    HiprFisr->>SensorNode: Forward scan request
    
    SensorNode->>Hardware: Execute hardware-specific scan commands
    Hardware->>SensorNode: Return device information
    
    SensorNode->>HiprFisr: Return scan results
    HiprFisr->>Backend: Forward results
    Backend->>Dashboard: Update scan results table
    Dashboard->>User: Display detected hardware
```

The scan results include the following information for each detected device:

| Column | Content | Description |
|--------|---------|-------------|
| Type | Hardware Type | The category of SDR hardware (e.g., "HackRF", "USRP B2x0") |
| UID | Unique Identifier | A unique ID for the device (often blank) |
| Radio Name | Radio Name | Display name for the radio (often blank) |
| Serial | Serial Number | Serial number of the device (for USB devices) |
| Network Interface | Network Interface | Interface name (for 802.11x adapters) |
| IP Address | IP Address | IP address (for network-connected devices) |
| Daughterboard | Daughterboard | Type of daughterboard (for USRP devices) |

Sources: [fissure/Dashboard/Slots/HardwareSelectSlots.py:810-875](), [fissure/callbacks/SensorNodeCallbacksLT.py:280-333](), [fissure/utils/hardware.py:450-494]()

### Hardware Probing

After hardware is detected, users can probe specific devices to obtain detailed information about their capabilities and current configuration.

The probe function executes hardware-specific commands to retrieve detailed information:

```mermaid
graph TD
    subgraph "Hardware Probing Process"
        ProbeStart["Probe Button Click"] --> GetHardware["Get Hardware Type"]
        GetHardware --> TypeCheck["Check Hardware Type"]
        
        TypeCheck -->|"USRP X3x0"| USRPX3x0["Use IP to run uhd_usrp_info"]
        TypeCheck -->|"USRP B2x0/B20xmini"| USRPB2x0["Run uhd_find_devices"]
        TypeCheck -->|"HackRF"| HackRF["Run hackrf_info"]
        TypeCheck -->|"RTL2832U"| RTL["Run rtl_eeprom"]
        TypeCheck -->|"LimeSDR"| LimeSDR["Run LimeUtil --info"]
        TypeCheck -->|"bladeRF/bladeRF 2.0"| bladeRF["Run bladeRF-cli -i"]
        TypeCheck -->|"PlutoSDR"| PlutoSDR["Run iio_info -n ip:pluto.local"]
        TypeCheck -->|"USRP X410"| USRPX410["Use IP to run uhd_usrp_info"]
        TypeCheck -->|"RSPduo/RSPdx"| RSP["Run SDRplay-specific commands"]
        
        USRPX3x0 --> FormatResults["Format Probe Results"]
        USRPB2x0 --> FormatResults
        HackRF --> FormatResults
        RTL --> FormatResults
        LimeSDR --> FormatResults
        bladeRF --> FormatResults
        PlutoSDR --> FormatResults
        USRPX410 --> FormatResults
        RSP --> FormatResults
        
        FormatResults --> DisplayResults["Display Formatted Results"]
    end
```

Sources: [fissure/callbacks/SensorNodeCallbacksLT.py:190-277](), [fissure/utils/hardware.py:700-1200]()

## Hardware Assignment

Once hardware is detected and probed, it can be assigned to specific FISSURE components. Each component (TSI, Protocol Discovery, Attack, IQ Data, and Archive) can have its own dedicated hardware.

### Component Hardware Tables

Each sensor node maintains separate hardware tables for different system components:

```mermaid
graph TD
    subgraph "Hardware Assignment Structure"
        HWAssign["Hardware Assignment"] --> TSI["TSI Hardware Table"]
        HWAssign --> PD["Protocol Discovery Hardware Table"]
        HWAssign --> Attack["Attack Hardware Table"]
        HWAssign --> IQ["IQ Data Hardware Table"]
        HWAssign --> Archive["Archive Hardware Table"]
        
        TSI --> TSIFlows["TSI Flow Graphs"]
        PD --> PDFlows["Protocol Discovery Flow Graphs"]
        Attack --> AttackFlows["Attack Flow Graphs"]
        IQ --> IQFlows["IQ Data Flow Graphs"]
        Archive --> ArchiveFlows["Archive Flow Graphs"]
        
        TSIFlows -.- TSIHardware["USRP X3x0, HackRF, etc."]
        PDFlows -.- PDHardware["USRP B2x0, RTL2832U, etc."]
        AttackFlows -.- AttackHardware["HackRF, 802.11x, etc."]
        IQFlows -.- IQHardware["Any SDR Hardware"]
        ArchiveFlows -.- ArchiveHardware["Any SDR Hardware"]
    end
```

Each hardware device has specific capabilities that make it suitable for different components. The hardware assignment process allows users to match hardware capabilities with component requirements.

Sources: [fissure/Dashboard/Slots/HardwareSelectSlots.py:234-455](), [fissure/Dashboard/UI_Components/HardwareSelectDialog.py:121-155]()

## Configuration Import and Export

FISSURE allows users to save and load hardware configurations using YAML files. This enables consistent hardware setups across sessions and sharing configurations between deployments.

### Configuration Storage Format

The hardware configuration is stored in a structured YAML format:

```yaml
Sensor Node 1:
  enabled_disabled: enabled
  local_remote: remote
  nickname: "Field Sensor"
  location: "Building A, Room 101"
  notes: "Deployed for WiFi monitoring"
  ip_address: "192.168.1.100"
  msg_port: "5052"
  hb_port: "5051"
  autorun: false
  autorun_delay_seconds: 0.0
  console_logging_level: INFO
  file_logging_level: DEBUG
  tsi:
    0:
      type: "HackRF"
      uid: ""
      radio_name: ""
      serial: "000000000000000012345678"
      network_interface: ""
      ip_address: ""
      daughterboard: ""
  pd:
    0:
      type: "RTL2832U"
      uid: ""
      radio_name: ""
      serial: "00000001"
      network_interface: ""
      ip_address: ""
      daughterboard: ""
  attack:
    # Attack hardware entries
  iq:
    # IQ hardware entries
  archive:
    # Archive hardware entries
```

Import and export functions allow users to save the current configuration to a file and load it later:

```mermaid
sequenceDiagram
    participant User
    participant HWSelect as Hardware Select UI
    participant DataStore as YAML File
    
    User->>HWSelect: Click Export button
    HWSelect->>User: Show save dialog
    User->>HWSelect: Specify file location
    HWSelect->>DataStore: Create YAML file with configuration
    
    User->>HWSelect: Click Import button
    HWSelect->>User: Show file selection dialog
    User->>HWSelect: Select YAML file
    HWSelect->>DataStore: Read YAML configuration
    DataStore->>HWSelect: Return configuration data
    HWSelect->>HWSelect: Update UI with imported configuration
    HWSelect->>User: Show updated configuration
```

Sources: [fissure/Dashboard/Slots/HardwareSelectSlots.py:15-462](), [fissure/Dashboard/Slots/HardwareSelectSlots.py:463-808]()

## Low-Throughput Hardware Configuration

FISSURE supports hardware configuration over constrained network connections, particularly through Meshtastic. This enables sensor nodes to be configured and controlled over long-range radio links with limited bandwidth.

### Meshtastic Integration

```mermaid
graph TD
    subgraph "Meshtastic Hardware Configuration"
        Dashboard["Dashboard"] --> MeshtasticUI["Meshtastic Configuration UI"]
        MeshtasticUI --> SerialPort["Serial Port Selection"]
        MeshtasticUI --> BaudRate["Baud Rate Selection"]
        
        MeshtasticUI --> MeshtasticCtrl["Meshtastic Control"]
        MeshtasticCtrl --> Connect["Connect to Meshtastic Device"]
        MeshtasticCtrl --> Info["Get Device Info"]
        MeshtasticCtrl --> GPS["GPS Beacon Control"]
        
        Connect --> MeshtasticDevice["Meshtastic Radio Device"]
        MeshtasticDevice --> RemoteSensorNode["Remote Sensor Node"]
        
        RemoteSensorNode --> LTCommands["Low-Throughput Commands"]
        LTCommands --> ScanHWLT["Scan Hardware (LT)"]
        LTCommands --> ProbeHWLT["Probe Hardware (LT)"]
        LTCommands --> GuessHWLT["Guess Hardware (LT)"]
        
        LTCommands --> MessageCodes["Message Codes"]
        MessageCodes -->|"E1"| ScanCode["Scan Hardware"]
        MessageCodes -->|"F1"| ProbeCode["Probe Hardware"]
        MessageCodes -->|"G1"| GuessCode["Guess Hardware"]
    end
```

Low-throughput hardware configuration uses abbreviated message codes and reduced data payloads to minimize bandwidth requirements while still enabling essential hardware configuration functionality.

Sources: [fissure/callbacks/SensorNodeCallbacksLT.py:190-417](), [fissure/utils/codes.py:1-28]()

## Hardware Frequency Capabilities

Each hardware type has specific frequency range limitations that affect its usability for different signal types:

| Hardware Type | Min Frequency (MHz) | Max Frequency (MHz) | Special Considerations |
|---------------|---------------------|---------------------|------------------------|
| USRP X3x0     | 10                  | 6000                | Depends on daughterboard |
| USRP B2x0     | 70                  | 6000                | Full duplex operation  |
| HackRF        | 1                   | 6000                | Half duplex operation  |
| RTL2832U      | 64                  | 1700                | Receive-only           |
| LimeSDR       | 1                   | 3800                | Full duplex operation  |
| BladeRF       | 280                 | 3800                | Full duplex operation  |
| BladeRF 2.0   | 70                  | 6000                | Full duplex operation  |
| PlutoSDR      | 325                 | 3800                | Full duplex operation  |
| USRP X410     | 1                   | 7200                | High-performance       |
| RSPduo/RSPdx  | 0.001               | 2000                | Receive-only           |

FISSURE automatically checks if a selected frequency is within the capabilities of the assigned hardware to prevent configuration errors.

Sources: [fissure/utils/hardware.py:247-445]()

## Best Practices for Hardware Configuration

1. **Hardware Selection**: Choose hardware based on the specific requirements of each component:
   - TSI: High-performance wideband receivers like USRP X3x0
   - Protocol Discovery: Receivers with good sensitivity like RTL2832U or HackRF
   - Attack: Transmit-capable hardware like HackRF or USRP B2x0
   - IQ Data: Any SDR hardware appropriate for the frequency range of interest

2. **Network Configuration**: 
   - Use local configuration when hardware is directly connected to the dashboard computer
   - Use remote configuration for distributed deployments
   - Use Meshtastic for long-range, low-bandwidth connections

3. **Hardware Redundancy**:
   - Configure backup hardware for critical components
   - Assign different hardware to different components to prevent resource conflicts

4. **Configuration Management**:
   - Export configurations regularly to prevent loss of settings
   - Use descriptive nicknames and locations to identify sensor nodes
   - Document specific hardware details in the notes field

Sources: [fissure/Dashboard/Slots/HardwareSelectSlots.py:15-462](), [fissure/utils/hardware.py:247-445]()

---

# Page: Remote Sensor Nodes

# Remote Sensor Nodes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fissure/Dashboard/Slots/ArchiveTabSlots.py](fissure/Dashboard/Slots/ArchiveTabSlots.py)
- [fissure/Sensor_Node/Import_Export_Files/test.yaml](fissure/Sensor_Node/Import_Export_Files/test.yaml)
- [fissure/Sensor_Node/Sensor_Node_Config/default.yaml](fissure/Sensor_Node/Sensor_Node_Config/default.yaml)
- [fissure/Server/HiprFisr.py](fissure/Server/HiprFisr.py)
- [fissure/callbacks/DashboardCallbacksLT.py](fissure/callbacks/DashboardCallbacksLT.py)
- [fissure/callbacks/HiprFisrCallbacksLT.py](fissure/callbacks/HiprFisrCallbacksLT.py)
- [fissure/comms/FissureMeshtasticNode.py](fissure/comms/FissureMeshtasticNode.py)

</details>



## Purpose and Overview

Remote Sensor Nodes are distributed components of the FISSURE framework that allow for decentralized RF signal collection, analysis, and attack execution. They connect to the central HiprFisr server but can be physically located anywhere with network connectivity. This page covers how remote sensor nodes are configured, deployed, and managed within the FISSURE system.

For information about configuring hardware for sensor nodes, see [Hardware Configuration](#5.1).

Sources: [fissure/Sensor_Node/Sensor_Node_Config/default.yaml:1-43]()

## Network Architecture

Remote Sensor Nodes communicate with the central HiprFisr server using different network types depending on deployment requirements.

### Network Types

FISSURE supports two primary network connection types for remote sensor nodes:

1. **IP-based** - Standard TCP/IP networking for local or remote connections through Ethernet or WiFi
2. **Meshtastic** - Long-range mesh networking for deployments in areas with limited infrastructure

```mermaid
graph TD
    subgraph "Network Types"
        IP["IP-Based Connection"] --> |TCP/IP| HF["HiprFisr Server"]
        Mesh["Meshtastic Connection"] --> |Radio Mesh| HF
    end
    
    subgraph "Remote Sensor Node"
        SDRH["SDR Hardware"]
        GPS["GPS Module"]
        Config["Node Configuration"]
    end
    
    HF <--> |"Commands/Data"| Remote
    Remote["Remote Node Process"] --> |Controls| SDRH
    Remote --> |"Reads"| GPS
    Remote --> |"Uses"| Config
```

Sources: [fissure/Server/HiprFisr.py:54-97](), [fissure/comms/FissureMeshtasticNode.py:1-33]()

### Communication Protocol

The HiprFisr server establishes connections with remote sensor nodes through a heartbeat and messaging system:

1. Heartbeats are exchanged regularly to verify node connectivity
2. Commands and data are transmitted through a message queue
3. Each node has a unique identifier for addressing

```mermaid
sequenceDiagram
    participant HiprFisr as "HiprFisr Server"
    participant SensorNode as "Remote Sensor Node"
    
    HiprFisr->>SensorNode: Initialize connection
    SensorNode-->>HiprFisr: Connection acknowledgment
    
    loop Heartbeat Exchange
        HiprFisr->>SensorNode: Heartbeat message
        SensorNode-->>HiprFisr: Heartbeat response
    end
    
    HiprFisr->>SensorNode: Command message (e.g., scan hardware)
    SensorNode-->>HiprFisr: Command result
    
    Note over HiprFisr,SensorNode: If heartbeats stop, node is marked disconnected
```

Sources: [fissure/Server/HiprFisr.py:494-574](), [fissure/Server/HiprFisr.py:577-687]()

## Remote Node Configuration

Remote sensor nodes require specific configuration for proper operation. Configuration parameters are stored in YAML files.

### Core Configuration Parameters

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `ip_address` | IP address for connection | '192.168.1.100' |
| `local_remote` | Node deployment type | 'remote' |
| `network_type` | Network connection method | 'IP' or 'Meshtastic' |
| `nickname` | Human-readable node name | 'Field Sensor Alpha' |
| `location` | Physical location description | 'Building 4 Rooftop' |
| `hb_port` | Heartbeat port | '5051' |
| `msg_port` | Message port | '5052' |
| `enabled_disabled` | Node status | 'enabled' |

### Meshtastic Configuration

For Meshtastic connections, additional parameters are required:

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `meshtastic_serial_port` | Serial port for Meshtastic device | '/dev/ttyACM0' |
| `meshtastic_serial_baud_rate` | Serial port baud rate | '115200' |

Sources: [fissure/Sensor_Node/Sensor_Node_Config/default.yaml:1-43]()

## Hardware Management

Remote sensor nodes interface with various Software-Defined Radio (SDR) hardware to capture and transmit RF signals.

### Hardware Discovery and Configuration

The system provides several methods to configure hardware on remote nodes:

1. **Scan** - Automatically discover connected SDR hardware
2. **Probe** - Test specific hardware for capabilities
3. **Guess** - Make educated guesses about hardware configuration

```mermaid
graph TD
    subgraph "Hardware Management"
        HS["Hardware Scan"] --> |Discovers| SDR["SDR Devices"]
        HP["Hardware Probe"] --> |Tests| SDR
        HG["Hardware Guess"] --> |Configures| SDR
    end
    
    SDR --> RTL["RTL2832U"]
    SDR --> HRF["HackRF"]
    SDR --> USRP["USRP B2x0"]
    SDR --> BRF["BladeRF"]
    SDR --> LSDR["LimeSDR"]
    SDR --> PSDR["PlutoSDR"]
    
    subgraph "Remote Sensor Node"
        RCMD["Remote Commands"] --> HS
        RCMD --> HP
        RCMD --> HG
    end
```

The hardware scan, probe, and guess functions are implemented in the HiprFisr callbacks and passed to remote sensor nodes for execution.

Sources: [fissure/callbacks/HiprFisrCallbacksLT.py:165-257]()

## GPS Integration

Remote sensor nodes can be equipped with GPS capability for location tracking and positioning.

### GPS Configuration

The GPS system can be configured with the following parameters:

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `gps_autostart` | Automatically start GPS on node initialization | true |
| `gps_tak_beacon` | Enable sending location to TAK server | true |
| `gps_position` | Default starting position | latitude: 40.712776, longitude: -74.005974 |
| `gps_source` | Source of GPS data | 'gpsd' or 'Meshtastic' |
| `gps_update_interval_seconds` | Interval between GPS updates | 20 |

### TAK Server Integration

Remote sensor nodes can report their positions to a Tactical Assault Kit (TAK) server, providing real-time situational awareness of sensor node deployments.

```mermaid
graph TD
    subgraph "GPS Subsystem"
        GPSD["GPS Device"] --> |Provides coordinates| GPS["GPS Module"]
        MESH["Meshtastic Device"] --> |Provides coordinates| GPS
    end
    
    GPS --> |"Position data"| SN["Sensor Node Process"]
    SN --> |"Position beacon"| HF["HiprFisr Server"]
    HF --> |"TAK Protocol"| TAK["TAK Server"]
    
    TAK --> |"Visualization"| MAP["Map Display"]
```

Sources: [fissure/Sensor_Node/Sensor_Node_Config/default.yaml:10-19](), [fissure/callbacks/HiprFisrCallbacksLT.py:34-51](), [fissure/callbacks/HiprFisrCallbacksLT.py:363-389]()

## Meshtastic Integration

FISSURE implements special support for Meshtastic, an open-source, long-range, mesh networking protocol that operates over LoRa radio.

### Meshtastic Communication Flow

```mermaid
graph TD
    subgraph "HiprFisr Server"
        HC["HiprFisr Component"]
        FMESH["FissureMeshtasticNode"]
    end
    
    subgraph "Remote Location"
        MDEV["Meshtastic Device"]
        MSDR["SDR Hardware"]
        GPS["GPS Receiver"]
    end
    
    HC <--> |"Commands/Data"| FMESH
    FMESH <--> |"Serial connection"| MDEV
    MDEV <--> |"LoRa Radio"| RNDEV["Remote Meshtastic Device"]
    RNDEV <--> |"Serial connection"| SN["Sensor Node Process"]
    SN --> |"Controls"| MSDR
    SN <--> |"Location data"| GPS
```

The Meshtastic communication system:

1. Serializes commands and data
2. Manages message IDs to prevent duplicate processing
3. Handles reconnection if the link is lost
4. Provides an asynchronous interface to prevent blocking operations

Sources: [fissure/comms/FissureMeshtasticNode.py:21-96](), [fissure/comms/FissureMeshtasticNode.py:245-288]()

## Autorun Functionality

Remote sensor nodes support an "autorun" feature that allows them to execute predefined sequences of operations without continuous manual control.

### Autorun Configuration

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `autorun` | Enable autorun functionality | true |
| `autorun_delay_seconds` | Delay between startup and autorun execution | 3.0 |
| `autorun_interval_seconds` | Interval between repeated executions | 3.0 |

### Playlist System

The autorun functionality uses playlists to define sequences of operations:

1. Playlists can be created and edited through the Dashboard
2. Playlists can be transferred to remote nodes
3. Playlists can be triggered remotely or based on schedules

```mermaid
graph TD
    subgraph "Autorun System"
        PL["Playlist File"] --> |"Loaded by"| AR["Autorun Engine"]
        AR --> |"Executes"| OP1["Operation 1"]
        AR --> |"Executes"| OP2["Operation 2"]
        AR --> |"Executes"| OPN["Operation N"]
    end
    
    subgraph "Dashboard"
        PE["Playlist Editor"] --> |"Creates"| PL
    end
    
    subgraph "HiprFisr"
        HC["HiprFisr Component"] --> |"Start/Stop"| AR
    end
```

Sources: [fissure/Sensor_Node/Sensor_Node_Config/default.yaml:4-6](), [fissure/callbacks/HiprFisrCallbacksLT.py:261-288]()

## Remote Node Management

The Dashboard provides a dedicated tab for managing remote sensor nodes, which includes:

1. Monitoring connection status
2. Configuring hardware
3. Managing files
4. Controlling autorun playlists
5. Viewing alerts from remote nodes

### Alert System

Remote sensor nodes can send alerts back to the central system to notify operators of important events or issues.

```mermaid
graph TD
    subgraph "Remote Sensor Node"
        SNEV["Event Detection"] --> |"Generates"| AL["Alert"]
    end
    
    AL --> |"Sent to"| HC["HiprFisr Component"]
    HC --> |"Forwards to"| DB["Dashboard"]
    DB --> |"Displays in"| AT["Alerts Tab"]
```

The alert system displays timestamped messages in the Dashboard's sensor nodes tab and increments a counter to show unread alerts.

Sources: [fissure/callbacks/DashboardCallbacksLT.py:163-214]()

## Connection Flow Between Components

The following diagram shows the overall communication flow between the Dashboard, HiprFisr server, and remote sensor nodes:

```mermaid
sequenceDiagram
    participant DB as "Dashboard"
    participant HF as "HiprFisr Server"
    participant SN as "Remote Sensor Node"
    participant SDR as "SDR Hardware"
    
    DB->>HF: Configure remote node
    HF->>SN: Forward configuration
    SN->>SDR: Apply hardware settings
    
    loop Heartbeat System
        HF->>SN: Heartbeat request
        SN->>HF: Heartbeat response
        HF->>DB: Node status update
    end
    
    DB->>HF: Scan hardware command
    HF->>SN: Forward scan request
    SN->>SDR: Scan connected devices
    SDR->>SN: Hardware information
    SN->>HF: Scan results
    HF->>DB: Display results
    
    SN->>HF: Alert message
    HF->>DB: Forward alert
    Note over DB: Display alert in UI
```

Sources: [fissure/Server/HiprFisr.py:377-449](), [fissure/Server/HiprFisr.py:514-574]()

## Deployment Considerations

When deploying remote sensor nodes, several factors should be considered:

1. **Network connectivity** - Ensure reliable connection between the node and HiprFisr server
2. **Power requirements** - Remote nodes may need uninterrupted power sources
3. **Physical security** - Protect hardware from tampering or environmental damage
4. **GPS availability** - For nodes using GPS, ensure adequate satellite visibility
5. **RF environment** - Consider local RF conditions that may affect signal detection

For Meshtastic deployments:
- Range between mesh nodes should not exceed the LoRa radio capabilities
- Multiple nodes can form a mesh network to extend range
- Consider antenna placement for optimal performance

Sources: [fissure/Sensor_Node/Sensor_Node_Config/default.yaml:1-43](), [fissure/comms/FissureMeshtasticNode.py:21-33]()

---

# Page: Attack and Exploit Modules

# Attack and Exploit Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/TP-Link_Archer_A7_Exploit.py](Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/TP-Link_Archer_A7_Exploit.py)
- [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/TP-Link_Archer_A7_Reboot.py](Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/TP-Link_Archer_A7_Reboot.py)
- [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/Wifi_DIR_815_Exploit.py](Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/Wifi_DIR_815_Exploit.py)
- [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/Wifi_DIR_815_Reboot.py](Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/Wifi_DIR_815_Reboot.py)
- [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/Wifi_Exploit_Finder.py](Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/Wifi_Exploit_Finder.py)
- [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/Wifi_Scan_and_Alert.py](Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/Wifi_Scan_and_Alert.py)
- [Tools/Demo_Support/DEMO_3_10.zip](Tools/Demo_Support/DEMO_3_10.zip)
- [Tools/Monitor_Mode_Tool/monitor_mode_tool.py](Tools/Monitor_Mode_Tool/monitor_mode_tool.py)
- [fissure/Dashboard/Slots/SensorNodesTabSlots.py](fissure/Dashboard/Slots/SensorNodesTabSlots.py)
- [fissure/utils/common.py](fissure/utils/common.py)

</details>



The Attack and Exploit Modules in FISSURE provide capabilities for executing various RF-based attacks against wireless protocols and devices. These modules facilitate both research and penetration testing across different wireless technologies including WiFi, Bluetooth, and TPMS (Tire Pressure Monitoring System). This page covers the architecture, components, and usage of the attack modules within the FISSURE framework.

For information about operating sensor nodes that execute these attacks, see [Sensor Nodes](#5).

## Architecture Overview

The attack and exploit subsystem is built on a modular architecture that allows for both single-stage (individual) and multi-stage (sequenced) attacks. The primary interface is the Attack Tab in the Dashboard UI, which provides access to various attack types and configuration options.

### Attack Subsystem Architecture

```mermaid
graph TD
    subgraph "FISSURE Dashboard"
        AttackTab["Attack Tab"]
    end
    
    AttackTab --> SingleStage["Single-Stage Attack"]
    AttackTab --> MultiStage["Multi-Stage Attack"]
    AttackTab --> PacketEditor["Packet Editor"]
    
    SingleStage --> WifiAttacks["WiFi Attacks"]
    SingleStage --> TPMSAttacks["TPMS Attacks"]
    SingleStage --> BluetoothAttacks["Bluetooth Attacks"]
    SingleStage --> OtherProtocols["Other Protocol Attacks"]
    
    MultiStage --> AttackSequence["Attack Sequence"]
    MultiStage --> ConditionalAttacks["Conditional Attacks"]
    
    PacketEditor --> ProtocolSelect["Protocol Selection"]
    PacketEditor --> FieldEditor["Field Editor"]
    PacketEditor --> CRCCalculator["CRC Calculator"]
    PacketEditor --> PacketAssembly["Packet Assembly"]
    
    WifiAttacks --> WifiExploitFinder["Wifi_Exploit_Finder"]
    WifiAttacks --> DLinkExploit["Wifi_DIR_815_Exploit"]
    WifiAttacks --> TPLinkExploit["TP-Link_Archer_A7_Exploit"]
    
    subgraph "Sensor Node"
        AttackExecution["Attack Execution"]
        HardwareInterface["Hardware Interface"]
    end
    
    AttackTab --"Execute Attack"--> AttackExecution
    AttackExecution --> HardwareInterface
```

Sources:
- [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/Wifi_Exploit_Finder.py]()
- [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/Wifi_DIR_815_Exploit.py]()
- [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/TP-Link_Archer_A7_Exploit.py]()
- [fissure/Dashboard/Slots/SensorNodesTabSlots.py]()

## Attack Types and Components

FISSURE supports two primary types of attacks: single-stage and multi-stage, each with distinct characteristics and use cases.

### Single-Stage Attacks

Single-stage attacks are standalone scripts that perform a specific function, such as scanning for vulnerable devices or exploiting a known vulnerability. These attacks execute as a single process and are typically focused on one specific target or vulnerability.

Each single-stage attack script in FISSURE follows a standard format that includes:

1. A `getArguments()` function that defines default parameter values
2. Metadata for database integration
3. Core attack logic

For example, in the Wifi_DIR_815_Exploit.py, the attack script includes:

```python
def getArguments():
    iface = ""                    # Interface name
    interval = "0.1"              # Packet interval
    ap_mac = "abcdef123456"       # Target AP MAC address
    # ... other parameters
    notes = 'While in monitor mode, injects a command via SSDP...'
    
    arg_names = ['iface','interval','ap_mac',...]
    arg_values = [iface,interval,ap_mac,...]

    return (arg_names,arg_values)
```

### Multi-Stage Attacks

Multi-stage attacks combine multiple single-stage attacks into a sequence to achieve more complex objectives. These attacks can involve steps like:

1. Initial reconnaissance (e.g., WiFi scanning)
2. Target identification 
3. Vulnerability exploitation
4. Post-exploitation actions

Multi-stage attacks are defined in playlists that specify the sequence of attacks, timing, dependencies, and conditions for execution.

### Packet Editor

The Packet Editor is a specialized component that allows users to craft custom packets for specific protocols. Key features include:

- Protocol-specific field templates
- Built-in CRC calculation
- Hexadecimal and text-based editing
- Packet assembly and validation

The Packet Editor uses the `updateCRC()` function from `fissure/utils/common.py` to calculate checksums for different protocols, supporting 8-bit, 16-bit, and 32-bit CRC calculations.

## Attack Execution Workflow

The process of selecting, configuring, and executing an attack follows a structured workflow:

### Attack Selection and Execution Workflow

```mermaid
sequenceDiagram
    participant User
    participant Dashboard as "Dashboard UI"
    participant AttackTab as "Attack Tab"
    participant SensorNode as "Sensor Node"
    participant Target as "Target Device"
    
    User->>Dashboard: Navigate to Attack Tab
    User->>AttackTab: Select protocol/modulation/hardware
    AttackTab->>AttackTab: Load available attacks
    User->>AttackTab: Select specific attack
    AttackTab->>AttackTab: Load attack template
    User->>AttackTab: Configure attack parameters
    User->>AttackTab: Execute attack
    
    alt Single-Stage Attack
        AttackTab->>SensorNode: Send attack configuration
        SensorNode->>SensorNode: Configure hardware
        SensorNode->>Target: Execute attack
        SensorNode-->>AttackTab: Return results
    else Multi-Stage Attack
        AttackTab->>SensorNode: Send attack sequence
        loop For each stage
            SensorNode->>SensorNode: Configure for stage
            SensorNode->>Target: Execute stage
            SensorNode->>SensorNode: Evaluate conditions
        end
        SensorNode-->>AttackTab: Return results
    end
    
    AttackTab-->>User: Display results
```

Sources:
- [fissure/Dashboard/Slots/SensorNodesTabSlots.py:343-384]()
- [fissure/Dashboard/Slots/AttackTabSlots.py]()

## WiFi Exploit Modules

FISSURE includes several WiFi-based exploit modules targeting various devices and vulnerabilities. These modules demonstrate the framework's capability to identify and exploit vulnerabilities in wireless infrastructure.

### WiFi Exploit Finder

The WiFi Exploit Finder (`Wifi_Exploit_Finder.py`) is a reconnaissance tool that scans WiFi channels for potentially vulnerable devices. It operates by:

1. Setting a WiFi adapter to monitor mode
2. Scanning through available WiFi channels
3. Analyzing beacon frames and other WiFi traffic
4. Identifying devices based on MAC addresses and vendor information
5. Triggering appropriate exploits when vulnerable devices are found

The scanning process is implemented through the `Scan` class, which uses `tshark` to capture and analyze WiFi frames:

```python
class Scan(object):
    def __init__(self, dev:str, channels:List[int]=None, duration:int=DURATION, dwell:int=DWELL, power_limit:float=-np.inf):
        # Initialize scanner
        
    def run(self):
        # Channel scanning loop
        while True:
            for channel in self.channels:
                # Set channel
                set_channel(self.dev, channel)
                
                # Capture WiFi frames
                # Analyze frames for vulnerable devices
```

When a vulnerable device is detected, the scanner outputs JSON messages with `msg: 'exploit'` that trigger the appropriate exploit module:

```python
sys.stdout.write(json.dumps({
    'msg': 'exploit',
    'protocol': '802.11x',
    'modulation': 'Default',
    'hardware': '802.11x Adapter',
    'type': 'Python3 Script',
    'attack': 'TP-Link Archer A7 Exploit',
    'variables': json.dumps({}, separators=(',', ':'))
}) + '\n')
```

### Router Exploit Modules

FISSURE includes specialized exploit modules for common router vulnerabilities:

| Exploit Module | Target Device | Vulnerability | Function |
|----------------|---------------|---------------|----------|
| Wifi_DIR_815_Exploit.py | D-Link DIR-815 | SSDP/UPnP vulnerability | Command execution via SSDP |
| Wifi_DIR_815_Reboot.py | D-Link DIR-815 | SSDP/UPnP vulnerability | Forces router reboot |
| TP-Link_Archer_A7_Exploit.py | TP-Link Archer A7 | TDDP vulnerability | Command execution |
| TP-Link_Archer_A7_Reboot.py | TP-Link Archer A7 | TDDP vulnerability | Forces router reboot |

#### D-Link DIR-815 Exploits

The D-Link exploits work by injecting malicious commands into SSDP (Simple Service Discovery Protocol) discovery messages, which are then processed by the router's vulnerable UPnP service. The implementation uses scapy to craft and inject packets:

```python
# From Wifi_DIR_815_Exploit.py
llc_bytes = LLC()/SNAP()
udp_bytes = IP()/UDP()
udp_bytes[IP].src = udp_source_ip
udp_bytes[IP].dst = udp_dest_ip
udp_bytes[UDP].sport = int(udp_source_port)
udp_bytes[UDP].dport = int(udp_dest_port)

udp_data = bytes.fromhex(udp_data)  # Contains the exploit payload
```

The default payload in `udp_data` contains a command injection string that enables telnet access to the router:

```
M-SEARCH * HTTP/1.1
HOST:239.255.255.250:1900
ST:uuid:`telnetd -p 2323; echo "touch /tmp/test">/tmp/agent; chmod +x /tmp/agent; /tmp/agent`
MX:2
MAN:"ssdp:discover"
```

#### TP-Link Archer A7 Exploits

The TP-Link exploits target the TDDP (TP-Link Device Discovery Protocol) by sending specially crafted packets with AES-encrypted payloads:

```python
# From TP-Link_Archer_A7_Exploit.py
def aes_encrypt(plaintext):
    # AES encryption with hardcoded key
    iv = b"1234567890abcdef"
    key = b"TPONEMESH_Kf!xn?"
    
    aes = AES.new(key, AES.MODE_CBC, iv)
    encd = aes.encrypt(plaintext)
    return encd
```

The exploit creates injection templates that will be executed on the router:

```python
def create_injection(command):
    inject = command
    template = "{\"method\":\"slave_key_offer\",\"data\":{" + \
    "\"group_id\":\""+str(randint(0,999))+"\"," + \
    # ... other JSON fields
    "\"slave_mac\":\"%{INJECTION}\"," + \
    # ... continues
```

## Autorun Playlists

Autorun Playlists provide a mechanism for automating attack sequences. These playlists allow sensor nodes to execute multiple attacks in sequence or based on triggers, without requiring direct user interaction.

### Playlist Structure

Autorun playlists are stored as YAML files with the following structure:

```yaml
delay_start: 'True/False'                # Whether to delay the start
delay_start_time: '2024-01-24 14:08:47'  # When to start execution
repetition_interval_seconds: '3600'       # Time between repetitions
trigger_values:                          # Trigger conditions
  - ['filename', 'type', 'var_names', 'var_values']
0:                                       # First attack
  type: 'Single-Stage'                   # Attack type
  repeat: 'True'                         # Whether to repeat
  timeout_seconds: '60'                  # Maximum execution time
  delay: 'False'                         # Whether to delay this stage
  start_time: '14:08:47'                 # Start time for this stage
  details: ['attack_name', 'protocol', 'modulation', 'hardware', 'filename', 'file_type', 'sudo']
  variable_names: ['var1', 'var2']       # Parameter names
  variable_values: ['value1', 'value2']  # Parameter values
1:                                       # Second attack
  # Similar structure
```

### Playlist Management

Playlists are managed through the Sensor Nodes Tab in the Dashboard UI. The `SensorNodesTabSlots.py` file contains functions for:

- Loading playlists from YAML files
- Creating and editing playlists
- Executing playlists on sensor nodes
- Managing triggers for conditional execution

For example, the function `_slotSensorNodesAutorunImportClicked` loads a playlist from a YAML file:

```python
def _slotSensorNodesAutorunImportClicked(dashboard: QtCore.QObject, filepath=""):
    # Load the YAML File
    with open(filepath) as yaml_playlist_file:
        playlist_dict = yaml.load(yaml_playlist_file, yaml.FullLoader)
    
    # Process playlist contents and populate UI
    # ...
```

### Playlist Execution

When a playlist is executed, the FISSURE backend sends the playlist data to the selected sensor node, which then processes and executes the attacks. The execution is handled by the `autorunPlaylistExecute` function:

```python
@qasync.asyncSlot(QtCore.QObject)
async def _slotSensorNodesAutorunStartClicked(dashboard: QtCore.QObject):
    # Send the playlist to the sensor node
    await dashboard.backend.autorunPlaylistStart(dashboard.active_sensor_node, playlist_dict, trigger_values)
```

## Extending with Custom Exploits

FISSURE is designed to be extensible, allowing users to add custom exploit modules for new vulnerabilities or protocols.

### Custom Exploit Template

To create a new exploit, follow this template structure:

```python
#!/usr/bin/env python3

#################################################
############ Default FISSURE Header #############
#################################################
def getArguments():
    param1 = "default_value"
    param2 = "default_value"
    # ... other parameters
    run_with_sudo = "True/False"
    notes = 'Description of the exploit'
    
    arg_names = ['param1', 'param2', ..., 'run_with_sudo', 'notes']
    arg_values = [param1, param2, ..., run_with_sudo, notes]

    return (arg_names, arg_values)
#################################################

# Import necessary libraries

if __name__ == "__main__":
    # Parse command line arguments
    
    # Implement exploit logic
```

### Database Integration

For FISSURE to recognize and utilize a custom exploit, an entry must be added to the database's `attacks` table with the following information:

```
protocol: Protocol name (e.g., "802.11x")
attack_name: Unique name for the attack
modulation_type: Modulation used (e.g., "Default")
hardware: Required hardware (e.g., "802.11x Adapter")
attack_type: Type of attack script (e.g., "Python3 Script")
filename: Script filename (e.g., "Custom_Exploit.py")
category_name: Attack category (e.g., "Sniffing/Snooping")
version: Library version (e.g., "maint-3.10")
```

This information is often included in the exploit script's header comments for reference, as seen in the WiFi Exploit Finder script:

```python
"""Wifi Exploit Finder

Scan wifi channels using an 802.11x adapter capable of monitor mode. If an exploitable device is found, an exploit message is sent to the hiprfisr.

For FISSURE database identification, add the following row to the `attacks` table.

"protocol","attack_name","modulation_type","hardware","attack_type","filename","category_name","version"
"802.11x","Exploit_Finder","Default","802.11x Adapter","Python3 Script","Wifi_Exploit_Finder.py","Sniffing/Snooping","maint-3.10"
"""
```

Sources:
- [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/Wifi_Exploit_Finder.py:1-14]()
- [fissure/utils/common.py:46-60]()

## Integration with Sensor Nodes

The Attack and Exploit Modules integrate closely with the Sensor Nodes subsystem to execute attacks on remote hardware.

### Attack Execution Process

```mermaid
sequenceDiagram
    participant Dashboard as "Dashboard"
    participant Backend as "HiprFisr Backend"
    participant SensorNode as "Sensor Node"
    participant Hardware as "SDR Hardware"
    participant Target as "Target Device"
    
    Dashboard->>Backend: Send attack configuration
    Backend->>SensorNode: Forward configuration (ZMQ)
    SensorNode->>SensorNode: Validate configuration
    SensorNode->>Hardware: Configure radio parameters
    SensorNode->>SensorNode: Load exploit script
    SensorNode->>Target: Execute exploit
    Target-->>SensorNode: Response/Effect
    SensorNode-->>Backend: Report results
    Backend-->>Dashboard: Update UI
```

When an exploit is triggered from the WiFi Exploit Finder, for example, it sends a message to the backend in this format:

```json
{
    "msg": "exploit",
    "protocol": "802.11x",
    "modulation": "Default",
    "hardware": "802.11x Adapter",
    "type": "Python3 Script",
    "attack": "DIR-815 Exploit",
    "variables": {"ap_mac": "112233445566", "sta_source_mac": "aabbccddeeff", "channel": "6M"}
}
```

This message is then processed by the backend and forwarded to the appropriate sensor node for execution.

Sources:
- [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/Wifi_Exploit_Finder.py:220-246]()
- [fissure/Dashboard/Slots/SensorNodesTabSlots.py:539-620]()

## Conclusion

The Attack and Exploit Modules in FISSURE provide a comprehensive framework for RF-based attack research and penetration testing. The modular design allows for both simple single-stage attacks and complex multi-stage attack sequences, while the integration with sensor nodes enables remote and automated execution.

The current implementation includes exploits for WiFi routers (D-Link DIR-815 and TP-Link Archer A7), with extensibility to support other wireless protocols and devices. By understanding these modules, users can effectively leverage FISSURE for wireless security research and assessment.

---

# Page: WiFi Exploits

# WiFi Exploits

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/TP-Link_Archer_A7_Exploit.py](Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/TP-Link_Archer_A7_Exploit.py)
- [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/TP-Link_Archer_A7_Reboot.py](Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/TP-Link_Archer_A7_Reboot.py)
- [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/Wifi_DIR_815_Exploit.py](Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/Wifi_DIR_815_Exploit.py)
- [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/Wifi_DIR_815_Reboot.py](Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/Wifi_DIR_815_Reboot.py)
- [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/Wifi_Exploit_Finder.py](Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/Wifi_Exploit_Finder.py)
- [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/Wifi_Scan_and_Alert.py](Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/Wifi_Scan_and_Alert.py)
- [Tools/Demo_Support/DEMO_3_10.zip](Tools/Demo_Support/DEMO_3_10.zip)
- [Tools/Monitor_Mode_Tool/monitor_mode_tool.py](Tools/Monitor_Mode_Tool/monitor_mode_tool.py)
- [fissure/Dashboard/Slots/SensorNodesTabSlots.py](fissure/Dashboard/Slots/SensorNodesTabSlots.py)
- [fissure/utils/common.py](fissure/utils/common.py)

</details>



This page documents the WiFi exploit capabilities in the FISSURE framework, including detection of vulnerable WiFi devices and execution of specific exploits against them. For information about general WiFi scanning and monitoring capabilities, see the Attack Tab (#4.3) and Protocol Discovery Tab (#4.2) pages.

## Overview

FISSURE includes specialized tools for detecting and exploiting vulnerabilities in specific WiFi devices. These capabilities enable security researchers to identify vulnerable devices on a network and demonstrate the impact of known exploits. The framework currently supports exploits for D-Link DIR-815 and TP-Link Archer A7 routers.

```mermaid
graph TD
    subgraph "WiFi Exploit System"
        ExploitFinder["Exploit Finder"]
        DLinkExploits["D-Link Exploits"]
        TPLinkExploits["TP-Link Exploits"]
    end
    
    subgraph "Hardware"
        WiFiAdapter["802.11x Adapter"]
    end
    
    subgraph "FISSURE Components"
        SensorNode["Sensor Node"]
        Dashboard["Dashboard"]
        HiprFisr["HiprFisr Server"]
        TAKServer["TAK Server"]
    end
    
    ExploitFinder -->|"Detects"| DLinkExploits
    ExploitFinder -->|"Detects"| TPLinkExploits
    ExploitFinder -->|"Uses"| WiFiAdapter
    
    DLinkExploits -->|"Commands"| WiFiAdapter
    TPLinkExploits -->|"Commands"| WiFiAdapter
    
    SensorNode -->|"Executes"| ExploitFinder
    SensorNode -->|"Executes"| DLinkExploits
    SensorNode -->|"Executes"| TPLinkExploits
    
    Dashboard -->|"Controls"| SensorNode
    SensorNode -->|"Reports to"| HiprFisr
    HiprFisr -->|"Sends alerts to"| TAKServer
    HiprFisr -->|"Displays results in"| Dashboard
```

Sources: 
- [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/Wifi_Exploit_Finder.py]()
- [fissure/Dashboard/Slots/SensorNodesTabSlots.py]()

## WiFi Exploit Detection

The framework includes a WiFi exploit finder that scans WiFi channels and identifies specific vulnerable devices. It operates using an 802.11x adapter in monitor mode, cycling through available channels to detect devices.

### Exploit Finder Components

```mermaid
classDiagram
    class Scan {
        +dev: string
        +channels: List[int]
        +duration: int
        +dwell: int
        +power_limit: float
        +oui: OUILookup
        +aps: dict
        +__init__(dev, channels, duration, dwell, power_limit)
        +add_ap(mac, freq, row)
        +add_station(mac, mac_ap, freq, row)
        +run()
    }
    
    class OUILookup {
        +_table: dict
        +__init__()
        +match(mac): string
    }
    
    class HelperFunctions {
        +set_monitor_mode(dev)
        +set_channel(dev, channel)
        +get_channels(dev): dict
        +apply_change(dev, commands)
    }
    
    Scan --> OUILookup: uses
    Scan --> HelperFunctions: uses
```

Sources:
- [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/Wifi_Exploit_Finder.py:74-308]()

### Detection Process

The WiFi exploit detection process works as follows:

1. The 802.11x adapter is configured for monitor mode
2. The exploit finder cycles through WiFi channels, dwelling on each for a specified time
3. For each detected access point (AP), it checks if it matches known vulnerable device signatures
4. For detected stations connected to vulnerable APs, it identifies potential exploit targets
5. When a vulnerable device is identified, the system generates:
   - Alert messages to the dashboard
   - TAK messages for tactical awareness
   - Available exploit options based on the device

For D-Link routers, the tool identifies the MAC addresses of both the AP and connected stations. For TP-Link devices, only the AP MAC address is needed.

```mermaid
sequenceDiagram
    participant User
    participant Dashboard
    participant SensorNode
    participant ExploitFinder
    participant Network

    User->>Dashboard: Launch WiFi exploit finder
    Dashboard->>SensorNode: Execute exploit finder
    SensorNode->>ExploitFinder: Run with parameters
    ExploitFinder->>ExploitFinder: Set monitor mode
    
    loop Each Channel
        ExploitFinder->>Network: Scan for devices
        Network-->>ExploitFinder: Return device data
        ExploitFinder->>ExploitFinder: Check for vulnerable devices
        
        alt Vulnerable Device Found
            ExploitFinder->>SensorNode: Send alert
            SensorNode->>Dashboard: Display alert
            ExploitFinder->>SensorNode: Send exploit options
            SensorNode->>Dashboard: Update available exploits
        end
    end
    
    User->>Dashboard: Select exploit to run
    Dashboard->>SensorNode: Execute selected exploit
    SensorNode->>Network: Run exploit against target
```

Sources:
- [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/Wifi_Exploit_Finder.py:89-154]()
- [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/Wifi_Exploit_Finder.py:212-303]()

## Supported WiFi Exploits

FISSURE currently supports exploits for the following WiFi devices:

| Device | Exploit Type | Description | File |
|--------|-------------|-------------|------|
| D-Link DIR-815 | Exploit | Executes commands on the router via SSDP vulnerability | Wifi_DIR_815_Exploit.py |
| D-Link DIR-815 | Reboot | Forces a reboot of the router via SSDP vulnerability | Wifi_DIR_815_Reboot.py |
| TP-Link Archer A7 | Exploit | Executes arbitrary commands on the router | TP-Link_Archer_A7_Exploit.py |
| TP-Link Archer A7 | Reboot | Forces a reboot of the router | TP-Link_Archer_A7_Reboot.py |

### D-Link DIR-815 Exploits

The D-Link DIR-815 exploits target a vulnerability in the router's SSDP (Simple Service Discovery Protocol) implementation. The exploit works by:

1. Creating a specially crafted SSDP packet containing the command to be executed
2. Sending the packet to the router via WiFi in monitor mode
3. The router processes the malicious SSDP message, executing the embedded command

The DIR-815 exploit can:
- Execute arbitrary commands with root privileges
- Enable unauthorized access to the device
- Force a device reboot

```mermaid
graph TD
    subgraph "D-Link DIR-815 Exploit"
        A["Create Crafted SSDP Message"] -->
        B["Format WiFi Frame with Scapy"]
        B --> C["Send Packet via WiFi Adapter"]
        C --> D["Router Processes SSDP Message"]
        D --> E["Command Execution on Router"]
    end
    
    subgraph "Parameters"
        P1["AP MAC Address"]
        P2["Station Source MAC"]
        P3["WiFi Channel"]
        P4["UDP Data with Command"]
    end
    
    P1 --> B
    P2 --> B
    P3 --> C
    P4 --> A
```

Sources:
- [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/Wifi_DIR_815_Exploit.py]()
- [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/Wifi_DIR_815_Reboot.py]()

### TP-Link Archer A7 Exploits

The TP-Link Archer A7 exploits target a vulnerability in the TP-Link Archer A7 router's mesh system protocol (TDDP - TP-Link Device Debug Protocol). The exploit:

1. Creates an AES-encrypted TDDP packet with a crafted JSON payload
2. The payload contains a command injection in the `slave_mac` field
3. Sends the packet to UDP port 20002 on the router
4. Exploits a vulnerability to gain command execution

For full command execution, the exploit:
- Writes a file character by character to the router
- Executes the file with a final command
- Can also force a device reboot

```mermaid
graph TD
    subgraph "TP-Link Archer A7 Exploit"
        A["Create Command Injection"] -->
        B["Build JSON Template"]
        B --> C["AES Encrypt Payload"]
        C --> D["Calculate CRC Checksum"]
        D --> E["Send UDP Packet to Router"]
        E --> F["Command Execution on Router"]
    end
    
    subgraph "Parameters"
        P1["Router IP Address"]
        P2["Command to Execute"]
        P3["Lander Filename"]
    end
    
    P1 --> E
    P2 --> A
    P3 --> A
```

Sources:
- [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/TP-Link_Archer_A7_Exploit.py]()
- [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/TP-Link_Archer_A7_Reboot.py]()

## Using WiFi Exploits in FISSURE

WiFi exploits in FISSURE are typically used in two ways:

1. **Manual approach**: Select and execute specific exploits directly from the Attack Tab
2. **Automated approach**: Use the WiFi Exploit Finder to detect vulnerable devices and automatically suggest appropriate exploits

### Prerequisites

To use WiFi exploits in FISSURE, you need:

1. A wireless adapter capable of monitor mode
2. The Monitor Mode Tool to configure the adapter (located in Tools/Monitor_Mode_Tool)
3. Appropriate permissions to execute exploits (some require sudo)

```mermaid
graph LR
    subgraph "Setup Process"
        A["Use Monitor Mode Tool"] -->
        B["Set Interface to Monitor Mode"]
        B --> C["Set Channel"]
        C --> D["Execute Exploit or Finder"]
    end
```

Sources:
- [Tools/Monitor_Mode_Tool/monitor_mode_tool.py]()

### Using the WiFi Exploit Finder

The exploit finder can be launched from the Attack Tab:

1. Navigate to the Attack Tab
2. Select "802.11x" as the protocol
3. Select "Default" as the modulation type
4. Select "802.11x Adapter" as the hardware
5. Select "Exploit_Finder" from the available attacks
6. Configure the parameters:
   - `iface`: Your WiFi interface in monitor mode
   - `duration`: Scan duration (-1 for continuous)
   - `dwell`: Time to spend on each channel (seconds)
   - `power`: Minimum signal power threshold
   - `channels`: Specific channels to scan (or leave blank for all)
7. Click "Execute Attack" to start the finder

When a vulnerable device is detected, the system will:
1. Display an alert in the Dashboard
2. Send tactical information to TAK (if configured)
3. Suggest available exploits for the device

Sources:
- [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/Wifi_Exploit_Finder.py:308-346]()
- [fissure/Dashboard/Slots/SensorNodesTabSlots.py:387-412]()

### Executing Specific Exploits

To execute a specific exploit:

1. Navigate to the Attack Tab
2. Select "802.11x" as the protocol
3. Select "Default" as the modulation type
4. Select "802.11x Adapter" for D-Link exploits or select appropriate hardware for TP-Link exploits
5. Choose the desired exploit from the list
6. Configure the exploit parameters:
   - For D-Link exploits: interface, AP MAC, station MAC, channel
   - For TP-Link exploits: router IP address, command to execute
7. Click "Execute Attack" to run the exploit

Sources:
- [fissure/Dashboard/Slots/SensorNodesTabSlots.py:326-385]()

### Automating with Playlists

For repeated or automated testing, exploits can be added to Autorun Playlists:

1. Navigate to the Sensor Nodes Tab
2. Select the "Autorun" subtab
3. Configure attacks in the playlist table
4. Save the playlist for future use
5. Execute on a sensor node

```mermaid
sequenceDiagram
    participant User
    participant Dashboard
    participant Playlist
    participant SensorNode
    participant Target

    User->>Dashboard: Create autorun playlist
    User->>Dashboard: Add WiFi exploit finder
    User->>Dashboard: Configure exploit triggers
    User->>Dashboard: Add specific exploits
    User->>Dashboard: Save playlist
    
    User->>Dashboard: Execute playlist on sensor node
    Dashboard->>SensorNode: Send playlist
    SensorNode->>SensorNode: Run exploit finder
    
    loop When vulnerable device found
        SensorNode->>Dashboard: Alert detection
        Dashboard->>SensorNode: Trigger exploit
        SensorNode->>Target: Execute exploit
        Target-->>SensorNode: Exploitation result
        SensorNode->>Dashboard: Report result
    end
```

Sources:
- [fissure/Dashboard/Slots/SensorNodesTabSlots.py:47-536]()

## Implementation Details

### WiFi Exploit Finder

The WiFi Exploit Finder is implemented in `Wifi_Exploit_Finder.py`. Key implementation details include:

1. Uses the `tshark` command-line tool to capture and parse WiFi packets
2. Maintains an OUI (Organizationally Unique Identifier) lookup table to identify device manufacturers
3. Cycles through WiFi channels, configuring the interface using `iwconfig`
4. Parses beacon frames (type_subtype 8) to identify access points
5. Parses data frames (type_subtype >= 24) to identify stations
6. Matches device MAC addresses against a vendor database to detect exploitable devices

When a vulnerable device is found, the finder generates:
- Alert messages via stdout in JSON format
- TAK messages with device location and details
- Exploit recommendations for the specific device model

The core detection logic is in the `add_ap` and `add_station` methods of the `Scan` class.

Sources:
- [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/Wifi_Exploit_Finder.py:89-211]()

### D-Link DIR-815 Exploit

The D-Link DIR-815 exploit is implemented in `Wifi_DIR_815_Exploit.py`. It:

1. Uses Scapy to construct and send WiFi frames
2. Creates a specially formatted SSDP packet with an embedded command
3. Sends the packet via the specified WiFi interface
4. Formats the packet with specific source and destination MAC addresses

The exploit leverages a vulnerability in the SSDP handler of the router, allowing command injection.

Sources:
- [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/Wifi_DIR_815_Exploit.py:62-91]()

### TP-Link Archer A7 Exploit

The TP-Link Archer A7 exploit is implemented in `TP-Link_Archer_A7_Exploit.py`. It:

1. Creates a specially crafted JSON payload with command injection in the `slave_mac` field
2. Encrypts the payload using AES with a hardcoded key
3. Calculates a CRC checksum for the packet
4. Sends the packet to UDP port 20002 on the router
5. Uses a character-by-character approach to write commands to avoid filtering

The exploit leverages a vulnerability in the TDDP protocol handler of the router.

Sources:
- [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/TP-Link_Archer_A7_Exploit.py:145-172]()

## Security Considerations

WiFi exploits in FISSURE are provided for legitimate security research, testing, and educational purposes only. Users should:

1. Only test these exploits on their own devices or with explicit permission
2. Be aware of local laws and regulations regarding network security testing
3. Use these tools responsibly and ethically
4. Understand that unauthorized use of these exploits may be illegal

The exploits demonstrate known vulnerabilities in specific router models, highlighting the importance of keeping network devices updated with the latest firmware.

---

# Page: TPMS Exploits

# TPMS Exploits

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/TPMS_HackRF_Receive.py](Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/TPMS_HackRF_Receive.py)
- [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/TPMS_Multiple_HackRF_rtl433_Receive_and_Alert.py](Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/TPMS_Multiple_HackRF_rtl433_Receive_and_Alert.py)
- [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/TPMS_Multiple_RTL2832U_rtl_433_Receive_and_Alert.py](Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/TPMS_Multiple_RTL2832U_rtl_433_Receive_and_Alert.py)
- [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/TPMS_Multiple_USRPB2x0_rtl_433_Receive_and_Alert.py](Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/TPMS_Multiple_USRPB2x0_rtl_433_Receive_and_Alert.py)
- [Flow Graph Library/maint-3.8/Single-Stage Flow Graphs/TPMS_Multiple_HackRF_rtl433_Receive_and_Alert.py](Flow Graph Library/maint-3.8/Single-Stage Flow Graphs/TPMS_Multiple_HackRF_rtl433_Receive_and_Alert.py)
- [Flow Graph Library/maint-3.8/Single-Stage Flow Graphs/TPMS_Multiple_RTL2832U_rtl_433_Receive_and_Alert.py](Flow Graph Library/maint-3.8/Single-Stage Flow Graphs/TPMS_Multiple_RTL2832U_rtl_433_Receive_and_Alert.py)
- [Flow Graph Library/maint-3.8/Single-Stage Flow Graphs/TPMS_Multiple_USRPB2x0_rtl_433_Receive_and_Alert.py](Flow Graph Library/maint-3.8/Single-Stage Flow Graphs/TPMS_Multiple_USRPB2x0_rtl_433_Receive_and_Alert.py)

</details>



## Purpose and Scope

This document details the Tire Pressure Monitoring System (TPMS) exploitation capabilities within the FISSURE framework. It covers the technical aspects of capturing, analyzing, and exploiting TPMS signals using various Software-Defined Radio (SDR) hardware platforms. This document focuses solely on the TPMS-specific modules within FISSURE. For information about other RF protocol exploits, see [WiFi Exploits](#6.1).

## TPMS Overview

Tire Pressure Monitoring Systems are RF-based systems that monitor tire air pressure and temperature, transmitting this data to the vehicle's onboard computer. These systems operate primarily on 315 MHz in North America and 433.92 MHz in Europe and Asia. TPMS sensors transmit periodically (typically every ~60 seconds while in motion) using FSK modulation and simple data encoding with minimal security measures.

Sources: [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/TPMS_Multiple_RTL2832U_rtl_433_Receive_and_Alert.py:1-15](), [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/TPMS_HackRF_Receive.py:1-11]()

## TPMS Capture Architecture

FISSURE implements TPMS signal capture using the `rtl_433` utility interfaced with various SDR hardware platforms. The system architecture follows a signal processing pipeline that captures, decodes, and processes TPMS data.

### TPMS Signal Capture Workflow

```mermaid
flowchart TD
    subgraph "Hardware Layer"
        RTL2832U["RTL2832U SDR"]
        HackRF["HackRF One"]
        USRPB2x0["USRP B2x0"]
    end

    subgraph "Signal Processing Layer"
        rtl_433["rtl_433 Utility"]
        SocketParser["Socket Data Parser"]
    end

    subgraph "Data Processing Layer"
        IDExtractor["ID Extractor"]
        PressureExtractor["Pressure Data Extractor"]
        Formatter["Data Formatter"]
    end

    subgraph "Integration Layer"
        AlertSystem["Alert System"]
        TAKIntegration["TAK Integration"]
        TacticalReport["Tactical Reporting"]
    end

    RTL2832U --> rtl_433
    HackRF --> rtl_433
    USRPB2x0 --> rtl_433
    
    rtl_433 --> |"UDP Socket (127.0.0.1:1514)"| SocketParser
    
    SocketParser --> IDExtractor
    SocketParser --> PressureExtractor
    
    IDExtractor --> Formatter
    PressureExtractor --> Formatter
    
    Formatter --> AlertSystem
    Formatter --> TAKIntegration
    Formatter --> TacticalReport
```

Sources: [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/TPMS_Multiple_RTL2832U_rtl_433_Receive_and_Alert.py:29-104](), [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/TPMS_Multiple_HackRF_rtl433_Receive_and_Alert.py:25-102](), [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/TPMS_Multiple_USRPB2x0_rtl_433_Receive_and_Alert.py:29-104]()

## Supported Hardware Platforms

FISSURE provides TPMS capture capabilities across multiple SDR hardware platforms. Each platform has specific configuration parameters optimized for TPMS signal reception.

| Hardware | Default Frequency | Default Gain | Notes |
|----------|-------------------|--------------|-------|
| RTL2832U | 315 MHz | 49 | Most cost-effective option for TPMS capture |
| HackRF One | 315 MHz | 76 | Higher sampling rate (1 MHz) |
| USRP B2x0 | 315 MHz | 76 | Uses RX2 antenna, higher sensitivity |

All implementations can be configured to listen on alternate frequencies (e.g., 433.92 MHz) to support different regional TPMS standards.

Sources: [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/TPMS_Multiple_RTL2832U_rtl_433_Receive_and_Alert.py:24-27](), [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/TPMS_Multiple_HackRF_rtl433_Receive_and_Alert.py:20-23](), [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/TPMS_Multiple_USRPB2x0_rtl_433_Receive_and_Alert.py:24-27]()

## Implementation Details

### Data Processing Pipeline

FISSURE's TPMS modules implement a consistent data processing pipeline across different hardware platforms:

```mermaid
sequenceDiagram
    participant TPMS as "TPMS Sensor"
    participant SDR as "SDR Hardware"
    participant RTL433 as "rtl_433 Process"
    participant Socket as "UDP Socket"
    participant Parser as "JSON Parser"
    participant Alerts as "Alert System"
    participant TAK as "TAK Integration"

    TPMS->>SDR: Transmit RF signal (315/433MHz)
    SDR->>RTL433: Raw IQ samples
    RTL433->>Socket: Decoded JSON data
    Socket->>Parser: Raw JSON string
    
    Note over Parser: Extract sensor ID and pressure data
    
    Parser->>Alerts: Format alert message
    Parser->>TAK: Format TAK message
    
    Alerts-->>FISSURE: Display alert in UI
    TAK-->>External: Send position/data to TAK server
```

Sources: [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/TPMS_Multiple_RTL2832U_rtl_433_Receive_and_Alert.py:56-101](), [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/TPMS_Multiple_HackRF_rtl433_Receive_and_Alert.py:52-87]()

### Signal Reception Configuration

The signal reception process uses `rtl_433` with specific configuration parameters:

1. **RTL2832U Configuration**:
   ```
   rtl_433 -d <device_index> -M level -f <frequency> -g <gain> -v -F syslog:127.0.0.1:1514
   ```

2. **HackRF Configuration**:
   ```
   rtl_433 -d driver=hackrf -M level -t "antenna=TX/RX" -s <sample_rate> -f <frequency> -g <gain> -Y minsnr=1.0 -F syslog:127.0.0.1:1514
   ```

3. **USRP B2x0 Configuration**:
   ```
   rtl_433 -d driver=uhd -t antenna=RX2 -M level -Y minsnr=1.0 -f <frequency> -g <gain> -v -F syslog:127.0.0.1:1515
   ```

Sources: [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/TPMS_Multiple_RTL2832U_rtl_433_Receive_and_Alert.py:31-33](), [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/TPMS_Multiple_HackRF_rtl433_Receive_and_Alert.py:27-29](), [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/TPMS_Multiple_USRPB2x0_rtl_433_Receive_and_Alert.py:31-33]()

## Data Extraction and Processing

### ID and Pressure Data Extraction

The TPMS modules implement case-insensitive extraction of sensor IDs and pressure data from the received packets:

```
# Find the actual key that matches "id" (case-insensitive)
id_key = next((key for key in data.keys() if key.lower() == "id"), None)
if id_key:
    id = data.pop(id_key)
            
    # Find any key that contains "pressure" (case-insensitive)
    pressure_key = next((key for key in data.keys() if "pressure" in key.lower()), None)
```

This approach handles variations in TPMS data formats across different manufacturers and `rtl_433` decoder implementations.

Sources: [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/TPMS_Multiple_RTL2832U_rtl_433_Receive_and_Alert.py:62-69](), [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/TPMS_Multiple_HackRF_rtl433_Receive_and_Alert.py:60-68]()

### Filtering and Whitelisting

The RTL2832U implementation includes a whitelist feature to filter TPMS sensors by ID, allowing focused monitoring of specific vehicles:

```
whitelist = sys.argv[4] if nargs > 4 else whitelist
if len(whitelist) > 0:
    whitelist = list(whitelist.split(','))
else:
    whitelist = None
```

When a whitelist is active, only TPMS sensors with IDs in the whitelist will trigger alerts and TAK updates.

Sources: [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/TPMS_Multiple_RTL2832U_rtl_433_Receive_and_Alert.py:127-131](), [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/TPMS_Multiple_RTL2832U_rtl_433_Receive_and_Alert.py:64-67]()

## Integration Capabilities

### Alert System

All TPMS modules implement an alert system that formats and displays pressure information:

```
sys.stdout.write(json.dumps({
    'msg': 'alert',
    'text': f"TPMS id={id} {pressure_key}={data.get(pressure_key)}",
}) + '\n')
sys.stdout.flush()
```

These alerts appear in the FISSURE interface when TPMS signals are detected and decoded.

Sources: [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/TPMS_Multiple_RTL2832U_rtl_433_Receive_and_Alert.py:70-75](), [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/TPMS_Multiple_HackRF_rtl433_Receive_and_Alert.py:68-74]()

### TAK Integration

TPMS modules integrate with Tactical Assault Kit (TAK) systems by formatting TPMS data for geospatial tracking:

```
sys.stdout.write(json.dumps({
    'msg': 'tak',
    'uid': id,
    'lat': '%(latitude)f',
    'lon': '%(longitude)f',
    'alt': '%(altitude)f',
    'time': datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.%fZ'),
    'remarks': json.dumps(data, separators=(',', ':'))
}) + '\n')
sys.stdout.flush()
```

This integration enables tracking of TPMS-equipped vehicles within TAK mapping systems when geographic coordinates are available.

Sources: [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/TPMS_Multiple_RTL2832U_rtl_433_Receive_and_Alert.py:92-101](), [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/TPMS_Multiple_HackRF_rtl433_Receive_and_Alert.py:78-87]()

### Tactical Reporting

The RTL2832U implementation includes tactical reporting capability following military format standards:

```
sys.stdout.write(json.dumps({
    'msg': 'snreport',
    'text': [
        'UNCLAS',
        f'MSGID/TACREP/FISSURE REPORT//',
        f'GNDOP/{datetime.now(timezone.utc).strftime("%H%M%SZ")}/1/US/ENEMY COMBATANT/TPMS:{id}//',
        'LOCATION/TAMPA,FL/%(latitude_ddm)s%(longitude_ddm)s//',
        f'COMEW/{frequency/1e6:06.2f}MHZ/100KHZ//',
    ]
}) + '\n')
sys.stdout.flush()
```

This feature formats TPMS detections as standardized tactical reports for integration with military intelligence systems.

Sources: [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/TPMS_Multiple_RTL2832U_rtl_433_Receive_and_Alert.py:77-88]()

## Usage Examples

### Basic TPMS Monitoring

To monitor all TPMS signals on the default frequency (315 MHz) using an RTL2832U SDR:

```
python3 TPMS_Multiple_RTL2832U_rtl_433_Receive_and_Alert.py
```

### Frequency-Specific Monitoring

To monitor European TPMS signals on 433.92 MHz using a HackRF:

```
python3 TPMS_Multiple_HackRF_rtl433_Receive_and_Alert.py 433920000 76
```

### Vehicle-Specific Monitoring

To monitor specific vehicles by their TPMS sensor IDs:

```
python3 TPMS_Multiple_RTL2832U_rtl_433_Receive_and_Alert.py 0 315000000 49 "1234AB,5678CD"
```

This example monitors only TPMS sensors with IDs "1234AB" and "5678CD" using the first RTL2832U device (index 0).

Sources: [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/TPMS_Multiple_RTL2832U_rtl_433_Receive_and_Alert.py:106-134](), [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/TPMS_Multiple_HackRF_rtl433_Receive_and_Alert.py:102-113]()

## Implementation Differences Between SDR Platforms

While the core functionality remains consistent, there are differences in the implementation details across SDR platforms:

| Feature | RTL2832U | HackRF | USRP B2x0 |
|---------|----------|--------|-----------|
| Device Selection | Device index | Fixed "driver=hackrf" | Fixed "driver=uhd" |
| Antenna Configuration | Not specified | "antenna=TX/RX" | "antenna=RX2" |
| Sample Rate Configuration | Default rtl_433 rate | Explicit (1 MHz) | Default rtl_433 rate |
| SNR Filtering | Not specified | "minsnr=1.0" | "minsnr=1.0" |
| Whitelist Feature | Supported | Not implemented | Not implemented |
| Tactical Reporting | Implemented | Not implemented | Not implemented |

Sources: [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/TPMS_Multiple_RTL2832U_rtl_433_Receive_and_Alert.py:29-33](), [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/TPMS_Multiple_HackRF_rtl433_Receive_and_Alert.py:25-29](), [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/TPMS_Multiple_USRPB2x0_rtl_433_Receive_and_Alert.py:29-33]()

## Error Handling and Socket Management

All TPMS modules implement robust error handling for UDP socket conflicts:

```mermaid
flowchart TD
    A["Attempt UDP Socket Bind (127.0.0.1:1514)"]
    B{"Bind Successful?"}
    C["Start rtl_433 and Begin Processing"]
    D["Run fuser -k 1514/udp as User"]
    E{"Retry Bind Successful?"}
    F["Run sudo fuser -k 1514/udp"]
    G{"Final Retry Successful?"}
    H["Raise Exception"]
    
    A --> B
    B -->|"Yes"| C
    B -->|"No (Errno 98)"| D
    D --> E
    E -->|"Yes"| C
    E -->|"No (Errno 98)"| F
    F --> G
    G -->|"Yes"| C
    G -->|"No"| H
```

This approach ensures reliable operation even when multiple TPMS monitoring sessions have been started, by properly terminating orphaned UDP socket listeners.

Sources: [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/TPMS_Multiple_RTL2832U_rtl_433_Receive_and_Alert.py:37-55](), [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/TPMS_Multiple_HackRF_rtl433_Receive_and_Alert.py:34-51]()

---

# Page: Development and Extension

# Development and Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Custom_Blocks/maint-3.10/gr-fuzzer/grc/fuzzer_continuous_insert.block.yml](Custom_Blocks/maint-3.10/gr-fuzzer/grc/fuzzer_continuous_insert.block.yml)
- [Custom_Blocks/maint-3.10/gr-fuzzer/grc/fuzzer_fuzzer.block.yml](Custom_Blocks/maint-3.10/gr-fuzzer/grc/fuzzer_fuzzer.block.yml)
- [Custom_Blocks/maint-3.10/gr-fuzzer/grc/fuzzer_packet_insert.block.yml](Custom_Blocks/maint-3.10/gr-fuzzer/grc/fuzzer_packet_insert.block.yml)
- [Custom_Blocks/maint-3.10/gr-fuzzer/python/fuzzer/fuzzer.py](Custom_Blocks/maint-3.10/gr-fuzzer/python/fuzzer/fuzzer.py)
- [Custom_Blocks/maint-3.8/gr-fuzzer/grc/fuzzer_fuzzer.block.yml](Custom_Blocks/maint-3.8/gr-fuzzer/grc/fuzzer_fuzzer.block.yml)
- [Custom_Blocks/maint-3.8/gr-fuzzer/python/fuzzer.py](Custom_Blocks/maint-3.8/gr-fuzzer/python/fuzzer.py)
- [Tools/Demo_Support/DEMO.zip](Tools/Demo_Support/DEMO.zip)
- [Tools/Demo_Support/DEMO_Wifi_Exploit_Finder.py](Tools/Demo_Support/DEMO_Wifi_Exploit_Finder.py)
- [fissure/Dashboard/Slots/AttackTabSlots.py](fissure/Dashboard/Slots/AttackTabSlots.py)
- [fissure/Dashboard/Slots/LibraryTabSlots.py](fissure/Dashboard/Slots/LibraryTabSlots.py)
- [fissure/Dashboard/Slots/TopBarSlots.py](fissure/Dashboard/Slots/TopBarSlots.py)

</details>



This page provides comprehensive guidance for developers who want to extend FISSURE with new capabilities. It covers the framework's extension points, development workflows, and best practices for creating custom components. For information about using existing functionality, refer to the specific component documentation in [System Architecture](#2) and [Dashboard](#4).

## Extension Points Overview

FISSURE is designed as an extensible framework with several key extension points that allow developers to add new functionality without modifying the core system.

```mermaid
graph TD
    FISSURE["FISSURE Framework"] --> CustomBlocks["Custom GNU Radio Blocks"]
    FISSURE --> AttackModules["Attack Modules"]
    FISSURE --> ProtocolLibs["Protocol Libraries"]
    FISSURE --> Documentation["Documentation"]
    
    CustomBlocks --> BlockYAML["Block YAML Definition"]
    CustomBlocks --> BlockPython["Python Implementation"]
    CustomBlocks --> BlockCpp["C++ Implementation (optional)"]
    
    AttackModules --> SingleStage["Single-Stage Attacks"]
    AttackModules --> MultiStage["Multi-Stage Attacks"]
    
    SingleStage --> FlowGraph["GNU Radio Flow Graph"]
    SingleStage --> PyScript["Python Script"]
    MultiStage --> MSAFile["Multi-Stage Attack File (.msa)"]
    
    ProtocolLibs --> Protocols["Protocols"]
    ProtocolLibs --> ModTypes["Modulation Types"]
    ProtocolLibs --> PacketTypes["Packet Types"]
    ProtocolLibs --> PacketFields["Packet Fields"]
    ProtocolLibs --> DemodFGs["Demodulation Flow Graphs"]
```

Sources: [fissure/Dashboard/Slots/LibraryTabSlots.py](). [Custom_Blocks/maint-3.10/gr-fuzzer/grc/fuzzer_fuzzer.block.yml]().

## Creating Custom GNU Radio Blocks

FISSURE uses GNU Radio as its signal processing foundation. Custom blocks enhance GNU Radio's capabilities for specialized RF operations.

### Block Development Workflow

```mermaid
sequenceDiagram
    participant Developer
    participant YAMLFile as "Block YAML Definition"
    participant PythonImpl as "Python Implementation"
    participant CMakeBuild as "CMake Build System"
    participant FISSURE as "FISSURE Framework"
    
    Developer->>YAMLFile: Define block interface
    Developer->>PythonImpl: Implement block functionality
    Developer->>CMakeBuild: Configure build
    CMakeBuild->>FISSURE: Install block
    FISSURE-->>Developer: Block available in GRC
```

### Block Structure

Custom blocks in FISSURE are organized in the `Custom_Blocks` directory, separated by GNU Radio version (maint-3.8, maint-3.10). Each block requires:

1. **Block YAML Definition** - Defines parameters, inputs, outputs, and templates
2. **Python Implementation** - Contains the block's functionality
3. **Optional C++ Implementation** - For performance-critical blocks

#### Example: Fuzzer Block

The fuzzer block allows protocol fuzzing by manipulating packet fields according to specific rules:

```yaml
id: fuzzer_fuzzer
label: fuzzer
category: '[fuzzer]'

templates:
  imports: import gnuradio.fuzzer as fuzzer
  make: fuzzer.fuzzer(${fuzzing_seed},${fuzzing_fields},${fuzzing_type},${fuzzing_min},${fuzzing_max},${fuzzing_data},${fuzzing_interval},${fuzzing_protocol},${fuzzing_packet_type},${packet_types_fields})

parameters:
- id: fuzzing_seed
  label: Fuzzing Seed
  dtype: string
  default: "0"
# Additional parameters omitted for brevity
```

The corresponding Python implementation creates a GNU Radio block that:
- Accepts packet specifications
- Modifies fields according to fuzzing parameters
- Calculates appropriate CRCs
- Outputs the modified packets

Sources: [Custom_Blocks/maint-3.10/gr-fuzzer/grc/fuzzer_fuzzer.block.yml](), [Custom_Blocks/maint-3.10/gr-fuzzer/python/fuzzer/fuzzer.py]().

### Creating New Blocks

To implement a new custom block:

1. Create a directory structure under `Custom_Blocks/maint-[version]/gr-[blockname]/`
2. Define the block interface in a `.block.yml` file
3. Implement the block functionality in Python
4. Use the provided build system to install the block
5. The block will then be available in GNU Radio Companion

## Developing New Attack Modules

Attack modules are implementations that target specific protocols or devices. FISSURE supports several types of attack modules.

### Attack Module Types

| Type | Description | File Format | Integration Method |
|------|-------------|-------------|-------------------|
| GNU Radio Flow Graph | Signal-based attacks using GNU Radio | .py (with optional .grc) | Library Tab → Attack → Flow Graph |
| Python Script | Protocol/device-specific attack scripts | .py | Library Tab → Attack → Python3 Script |
| Multi-Stage Attack | Sequence of coordinated attacks | .msa | Library Tab → Attack → Multi-Stage |

### Attack Development Workflow

```mermaid
graph TD
    Start["Start Development"] --> IdentifyProtocol["Identify Target Protocol"]
    IdentifyProtocol --> AnalyzeProtocol["Analyze Protocol Structure"]
    AnalyzeProtocol --> LibraryExists{"Protocol in Library?"}
    
    LibraryExists -->|"Yes"| DevelopAttack["Develop Attack"]
    LibraryExists -->|"No"| AddProtocol["Add Protocol to Library"]
    AddProtocol --> AddModulation["Add Modulation Types"]
    AddModulation --> AddPackets["Add Packet Types"]
    AddPackets --> DevelopAttack
    
    DevelopAttack --> ImplementApproach{"Implementation Approach"}
    ImplementApproach -->|"Flow Graph"| CreateFlowGraph["Create Flow Graph"]
    ImplementApproach -->|"Python Script"| CreateScript["Create Python Script"]
    
    CreateFlowGraph --> TestAttack["Test Attack"]
    CreateScript --> TestAttack
    TestAttack --> Successful{"Attack Successful?"}
    
    Successful -->|"No"| RefineAttack["Refine Attack"]
    RefineAttack --> TestAttack
    
    Successful -->|"Yes"| ImportLibrary["Import to Library"]
    ImportLibrary --> End["End Development"]
```

Sources: [fissure/Dashboard/Slots/LibraryTabSlots.py:154-186](), [Tools/Demo_Support/DEMO_Wifi_Exploit_Finder.py]().

### Example: WiFi Exploit Finder

The WiFi Exploit Finder demonstrates a Python script-based attack that:
1. Scans WiFi channels for target devices
2. Identifies exploitable devices by vendor
3. Outputs exploit commands when vulnerable devices are found

Key components include:

```python
def add_ap(self, mac, freq, row):
    # ...detection logic...
    if vendor_plain == 'tp-link':
        sys.stdout.write(json.dumps({
            'msg': 'exploit',
            'protocol': '802.11x',
            'modulation': 'Default',
            'hardware': '802.11x Adapter',
            'type': 'Python3 Script',
            'attack': 'TP-Link Archer A7 Exploit',
            'variables': json.dumps({}, separators=(',', ':'))
        }) + '\n')
```

This shows how an attack module communicates with FISSURE through standardized JSON messages.

Sources: [Tools/Demo_Support/DEMO_Wifi_Exploit_Finder.py:151-173]().

### Attack Integration Flow

The attack integration and execution flow involves multiple FISSURE components:

```mermaid
sequenceDiagram
    participant Developer
    participant AttackModule as "Attack Module"
    participant Dashboard as "FISSURE Dashboard"
    participant HiprFisr as "HiprFisr Server"
    participant SensorNode as "Sensor Node"
    participant Target as "Target Device"
    
    Developer->>AttackModule: Implement attack
    Developer->>Dashboard: Import to library
    Dashboard->>HiprFisr: Register attack
    
    Note over Dashboard,SensorNode: Attack Execution Phase
    
    Dashboard->>HiprFisr: Execute attack request
    HiprFisr->>SensorNode: Forward attack command
    SensorNode->>Target: Transmit attack signal
    Target-->>SensorNode: Response/Effect
    SensorNode-->>HiprFisr: Report results
    HiprFisr-->>Dashboard: Update UI
```

Sources: [fissure/Dashboard/Slots/AttackTabSlots.py](), [fissure/Dashboard/Slots/TopBarSlots.py]().

## Extending Protocol Libraries

The protocol library system enables FISSURE to understand and interact with different RF protocols. Developers can extend this system to add support for new protocols.

### Library Structure

```mermaid
classDiagram
    class Protocol {
        +name: string
        +getModulationTypes()
        +getPacketTypes()
    }
    
    class ModulationType {
        +name: string
        +protocol: string
        +getDemodulationFlowGraphs()
    }
    
    class PacketType {
        +name: string
        +protocol: string
        +getFields()
    }
    
    class Field {
        +name: string
        +length: int
        +defaultValue: string
        +isCRC: bool
        +crcRange: string
    }
    
    class DemodulationFlowGraph {
        +name: string
        +protocol: string
        +modulationType: string
        +filepath: string
        +hardware: string
        +snifferType: string
    }
    
    Protocol "1" -- "many" ModulationType
    Protocol "1" -- "many" PacketType
    PacketType "1" -- "many" Field
    ModulationType "1" -- "many" DemodulationFlowGraph
```

Sources: [fissure/Dashboard/Slots/LibraryTabSlots.py:131-232]().

### Adding Protocol Components

FISSURE provides a structured process for adding new protocol components through the Library tab:

1. **New Protocol**: Create a new protocol entry
2. **Modulation Types**: Add modulation schemes used by the protocol
3. **Packet Types**: Define packet structures with fields
4. **Demodulation Flow Graphs**: Add GNU Radio graphs for receiving the protocol
5. **Attacks**: Associate attack modules with the protocol

The process is managed through the Library tab interface, which adds entries to the library database:

```python
@qasync.asyncSlot(QtCore.QObject)
async def _slotLibraryAddAddToLibrary_Clicked(dashboard: QtCore.QObject):
    # Protocol Name
    if dashboard.ui.stackedWidget2_library_pd.currentIndex() == 0:
        protocol_name = str(dashboard.ui.textEdit_library_pd_new_protocol.toPlainText())
        # Validation and submission
    
    # Packet Type
    elif dashboard.ui.stackedWidget2_library_pd.currentIndex() == 2:
        new_packet_name = str(dashboard.ui.textEdit_library_pd_packet_name.toPlainText())
        # Get field definitions and submit
```

Sources: [fissure/Dashboard/Slots/LibraryTabSlots.py:539-614]().

### Packet Structure and CRC Calculation

FISSURE provides tools for defining packet structures, including CRC fields that are automatically calculated based on protocol specifications:

```python
def _slotPacketCalculateCRCsClicked(dashboard: QtCore.QObject):
    # Get Protocol and Subcategory
    current_protocol = dashboard.ui.comboBox_packet_protocols.currentText()
    
    # Protocol-specific CRC calculation
    if current_protocol == "SimpliciTI":
        # SimpliciTI CRC algorithm implementation
    elif current_protocol == "Mode S":
        # Mode S CRC algorithm implementation
    elif current_protocol == "RDS":
        # RDS CRC algorithm implementation
```

The CRC calculation logic is specific to each protocol and is implemented in the `AttackTabSlots.py` file.

Sources: [fissure/Dashboard/Slots/AttackTabSlots.py:316-656]().

## Fuzzing and Custom Block Extensions

FISSURE includes custom blocks for protocol fuzzing and manipulation:

### Fuzzer Block

The fuzzer block systematically modifies packet fields to test protocol implementations:

```python
class fuzzer(gr.sync_block):
    def __init__(self, fuzzing_seed, fuzzing_fields, fuzzing_type, fuzzing_min, fuzzing_max, fuzzing_data, fuzzing_interval, fuzzing_protocol, fuzzing_packet_type, packet_types_fields):
        # Initialize block
        # Setup message port
        # Start fuzzing thread
```

The fuzzer supports:
- Random value generation
- Sequential value scanning
- Field-specific targeting
- Protocol-aware CRC recalculation

Sources: [Custom_Blocks/maint-3.10/gr-fuzzer/python/fuzzer/fuzzer.py:33-67]().

### Packet Insert Blocks

FISSURE provides blocks for packet injection:

| Block | Purpose | Key Parameters |
|-------|---------|----------------|
| `fuzzer_packet_insert` | Periodic packet insertion | Vector, Period, Offset |
| `fuzzer_continuous_insert` | Continuous packet insertion | Vector |

These blocks facilitate packet injection attacks and protocol manipulation.

Sources: [Custom_Blocks/maint-3.10/gr-fuzzer/grc/fuzzer_packet_insert.block.yml](), [Custom_Blocks/maint-3.10/gr-fuzzer/grc/fuzzer_continuous_insert.block.yml]().

## Creating Custom Flow Graphs

For detailed information on creating custom flow graphs for new attacks or protocols, see [Creating Custom Flow Graphs](#7.1).

## Documentation Development

For guidelines on contributing to FISSURE documentation, see [Documentation Development](#7.2).

## Best Practices for Development

When extending FISSURE, follow these best practices:

1. **Modular Design**: Create self-contained components with clear interfaces
2. **Consistent Naming**: Follow FISSURE naming conventions
3. **Error Handling**: Implement robust error handling
4. **Testing**: Test components in isolation and integrated with FISSURE
5. **Documentation**: Document parameters, requirements, and usage
6. **Version Compatibility**: Ensure compatibility with supported GNU Radio versions

Sources: [fissure/Dashboard/Slots/AttackTabSlots.py](), [fissure/Dashboard/Slots/LibraryTabSlots.py](), [Custom_Blocks/maint-3.10/gr-fuzzer/python/fuzzer/fuzzer.py]().

---

# Page: Creating Custom Flow Graphs

# Creating Custom Flow Graphs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Custom_Blocks/maint-3.10/gr-fuzzer/grc/fuzzer_continuous_insert.block.yml](Custom_Blocks/maint-3.10/gr-fuzzer/grc/fuzzer_continuous_insert.block.yml)
- [Custom_Blocks/maint-3.10/gr-fuzzer/grc/fuzzer_fuzzer.block.yml](Custom_Blocks/maint-3.10/gr-fuzzer/grc/fuzzer_fuzzer.block.yml)
- [Custom_Blocks/maint-3.10/gr-fuzzer/grc/fuzzer_packet_insert.block.yml](Custom_Blocks/maint-3.10/gr-fuzzer/grc/fuzzer_packet_insert.block.yml)
- [Custom_Blocks/maint-3.10/gr-fuzzer/python/fuzzer/fuzzer.py](Custom_Blocks/maint-3.10/gr-fuzzer/python/fuzzer/fuzzer.py)
- [Custom_Blocks/maint-3.8/gr-fuzzer/grc/fuzzer_fuzzer.block.yml](Custom_Blocks/maint-3.8/gr-fuzzer/grc/fuzzer_fuzzer.block.yml)
- [Custom_Blocks/maint-3.8/gr-fuzzer/python/fuzzer.py](Custom_Blocks/maint-3.8/gr-fuzzer/python/fuzzer.py)
- [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/TP-Link_Archer_A7_Exploit.py](Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/TP-Link_Archer_A7_Exploit.py)
- [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/TP-Link_Archer_A7_Reboot.py](Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/TP-Link_Archer_A7_Reboot.py)
- [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/Wifi_DIR_815_Exploit.py](Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/Wifi_DIR_815_Exploit.py)
- [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/Wifi_DIR_815_Reboot.py](Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/Wifi_DIR_815_Reboot.py)
- [Tools/Demo_Support/DEMO_3_10.zip](Tools/Demo_Support/DEMO_3_10.zip)
- [Tools/Monitor_Mode_Tool/monitor_mode_tool.py](Tools/Monitor_Mode_Tool/monitor_mode_tool.py)

</details>



This document explains how to create custom flow graphs in the FISSURE framework. Flow graphs are executable Python scripts that define radio frequency (RF) signal processing chains or implement attacks against wireless systems. This guide focuses on building new flow graphs for use in FISSURE's attack and signal analysis capabilities.

For information about using existing flow graphs, see [Attack Tab](#4.3) or [Protocol Discovery Tab](#4.2).

## What are Flow Graphs in FISSURE?

Flow graphs in FISSURE are Python scripts that implement specific RF signal processing or attack functionality. They serve as the executable components for signal generation, protocol attacks, and other RF operations. Flow graphs follow a standardized structure, making them easy to create and integrate into the FISSURE ecosystem.

```mermaid
graph TD
    subgraph "FISSURE System"
        Dashboard["Dashboard UI"]
        FlowGraphLib["Flow Graph Library"]
        SensorNode["Sensor Node"]
    end
    
    User["User"] -->|"Creates"| CustomFlow["Custom Flow Graph"]
    CustomFlow -->|"Added to"| FlowGraphLib
    Dashboard -->|"References"| FlowGraphLib
    Dashboard -->|"Executes on"| SensorNode
    SensorNode -->|"Runs"| FlowGraphLib
    SensorNode -->|"Controls"| Hardware["SDR Hardware"]
```

There are several types of flow graphs in FISSURE:

- **Single-Stage Flow Graphs**: Self-contained scripts that perform a complete operation
- **Multi-Stage Flow Graphs**: Combine multiple operations in sequence
- **GNU Radio-based Flow Graphs**: Integrate with GNU Radio for complex signal processing
- **Custom Block Flow Graphs**: Use FISSURE's custom signal processing blocks

Sources: [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/Wifi_DIR_815_Exploit.py:1-92](), [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/TP-Link_Archer_A7_Exploit.py:1-214]()

## Flow Graph Structure

All FISSURE flow graphs follow a standardized structure that consists of three main sections:

```mermaid
graph TD
    FlowGraph["Flow Graph"]
    
    FlowGraph --> Header["FISSURE Header Section"]
    FlowGraph --> Arguments["Command-line Argument Parsing"]
    FlowGraph --> Implementation["Implementation Section"]
    
    Header --> GetArgs["getArguments() Function"]
    GetArgs --> DefineParams["Define Parameters"]
    GetArgs --> SetDefaults["Set Default Values"]
    GetArgs --> AddNotes["Add Documentation"]
    
    Arguments --> ParseArgs["Parse sys.argv"]
    Arguments --> OverrideDefaults["Override Defaults"]
    
    Implementation --> SetupHardware["Hardware Configuration"]
    Implementation --> ProcessSignals["Signal Processing"]
    Implementation --> ExecuteLogic["Execute Attack Logic"]
```

### 1. FISSURE Header Section

Every flow graph must include a standard FISSURE header section with a `getArguments()` function that defines parameters, default values, and documentation.

```python
def getArguments():
    parameter1 = "default_value1"
    parameter2 = "default_value2"
    # Additional parameters...
    run_with_sudo = "True/False"
    notes = "Description of what this flow graph does"
    
    arg_names = ['parameter1', 'parameter2', ..., 'run_with_sudo', 'notes']
    arg_values = [parameter1, parameter2, ..., run_with_sudo, notes]

    return (arg_names, arg_values)
```

### 2. Command-Line Argument Parsing

Flow graphs typically parse command-line arguments to override default values:

```python
if __name__ == "__main__":
    (parameter1, parameter2, ..., run_with_sudo, notes) = getArguments()[1]
    
    # Accept Command Line Arguments
    try:
        parameter1 = sys.argv[1]
        parameter2 = sys.argv[2]
        # Additional parameters...
    except:
        pass
```

### 3. Implementation Section

The implementation section contains the actual functionality of the flow graph:

```python
# Run the Exploit/Flow Graph Logic
# Hardware configuration, signal processing, attack execution, etc.
```

Sources: [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/Wifi_DIR_815_Exploit.py:9-35](), [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/Wifi_DIR_815_Reboot.py:9-35]()

## Creating a Custom Flow Graph

### Step 1: Choose the Right Template

Start by choosing an appropriate template based on your goal:

| Flow Graph Type | Purpose | Example Template |
|----------------|---------|------------------|
| Attack | Execute an exploit against a target | Wifi_DIR_815_Exploit.py |
| Reboot | Send a reboot command to a device | Wifi_DIR_815_Reboot.py |
| Signal Generation | Create and transmit custom signals | Custom transmitter template |
| Protocol Analysis | Analyze and decode RF signals | Protocol analyzer template |

### Step 2: Implement the FISSURE Header

Define your parameters in the `getArguments()` function:

```python
def getArguments():
    # Define parameters with meaningful default values
    iface = "wlan0"
    target_ip = "192.168.1.1"
    interval = "0.1"
    # Additional parameters...
    
    run_with_sudo = "True"  # If root privileges are needed
    notes = "Detailed description of the flow graph functionality"
    
    arg_names = ['iface', 'target_ip', 'interval', ..., 'run_with_sudo', 'notes']
    arg_values = [iface, target_ip, interval, ..., run_with_sudo, notes]

    return (arg_names, arg_values)
```

### Step 3: Implement Command-Line Argument Parsing

Set up your argument parsing to override defaults when specified:

```python
if __name__ == "__main__":
    (iface, target_ip, interval, ..., run_with_sudo, notes) = getArguments()[1]
    
    # Accept Command Line Arguments
    try:
        iface = sys.argv[1]
        target_ip = sys.argv[2]
        interval = sys.argv[3]
        # Additional arguments...
    except:
        pass
```

### Step 4: Implement the Flow Graph Logic

Implement your custom functionality:

```python
# Configure hardware if needed
if run_with_sudo == "True":
    subprocess.run(['sudo', 'ip', 'link', 'set', iface, 'down'])
    subprocess.run(['sudo', 'iwconfig', iface, 'mode', 'monitor'])
    subprocess.run(['sudo', 'ip', 'link', 'set', iface, 'up'])

# Implement your signal processing or attack logic
# Example: Send specially crafted packets for an exploit
```

Sources: [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/Wifi_DIR_815_Exploit.py:63-92](), [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/TP-Link_Archer_A7_Exploit.py:145-173]()

## Flow Graph Examples

### Example 1: WiFi Exploit Flow Graph

This example shows a flow graph that executes an exploit against a D-Link DIR-815 router:

```mermaid
graph TD
    subgraph "Wifi_DIR_815_Exploit.py"
        Header["FISSURE Header"]
        ArgParse["Parse Arguments"]
        ConfigHW["Configure Interface"]
        PreparePacket["Prepare Packet"]
        SendPacket["Send Packet"]
    end
    
    Header --> ArgParse
    ArgParse --> ConfigHW
    ConfigHW --> PreparePacket
    PreparePacket --> SendPacket
    SendPacket -->|"Repeats at interval"| SendPacket
```

Key components:
1. Define parameters (interface, MAC addresses, channel, etc.)
2. Configure the WiFi interface in monitor mode
3. Construct a specially crafted packet using scapy
4. Send the packet to execute the exploit

Source: [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/Wifi_DIR_815_Exploit.py:1-92]()

### Example 2: TP-Link Archer A7 Exploit Flow Graph

This example shows a flow graph that executes a command on a TP-Link Archer A7 router:

```mermaid
graph TD
    subgraph "TP-Link_Archer_A7_Exploit.py"
        Header["FISSURE Header"]
        ArgParse["Parse Arguments"]
        CreateInjection["Create Injection"]
        EncryptPayload["Encrypt Payload"]
        Checksum["Calculate Checksum"]
        SendExploit["Send Exploit"]
    end
    
    Header --> ArgParse
    ArgParse --> CreateInjection
    CreateInjection --> EncryptPayload
    EncryptPayload --> Checksum
    Checksum --> SendExploit
```

Key components:
1. Create a specially crafted JSON injection payload
2. Encrypt the payload using AES with a hardcoded key
3. Calculate a CRC32 checksum for packet integrity
4. Send the exploit packet via UDP

Source: [Flow Graph Library/maint-3.10/Single-Stage Flow Graphs/TP-Link_Archer_A7_Exploit.py:145-173]()

## Using Custom Blocks in Flow Graphs

FISSURE includes custom GNU Radio blocks that can be integrated into your flow graphs for advanced functionality:

### Fuzzer Block

The fuzzer block allows for automated fuzzing of protocol fields:

```mermaid
graph LR
    subgraph "Fuzzer Block Implementation"
        Init["Initialize Parameters"]
        Thread["Create Thread"]
        Run["Run Method"]
        GenData["Generate Packet Data"]
        CalcCRC["Calculate CRC"]
        Send["Send Packet"]
    end
    
    Init --> Thread
    Thread --> Run
    Run --> GenData
    GenData --> CalcCRC
    CalcCRC --> Send
    Send -->|"Wait interval"| GenData
```

Parameters:
- `fuzzing_seed`: Random seed for reproducibility
- `fuzzing_fields`: Fields to fuzz
- `fuzzing_type`: Type of fuzzing (Random, Sequential)
- `fuzzing_min`: Minimum values for fields
- `fuzzing_max`: Maximum values for fields
- `fuzzing_interval`: Time between packets

Source: [Custom_Blocks/maint-3.10/gr-fuzzer/grc/fuzzer_fuzzer.block.yml:1-61](), [Custom_Blocks/maint-3.10/gr-fuzzer/python/fuzzer/fuzzer.py:33-470]()

### Packet Insert Block

The packet insert block allows for inserting custom packets into a data stream:

```mermaid
graph LR
    DataStream["Input Data Stream"] --> Insert["Packet Insert Block"]
    CustomPacket["Custom Packet"] --> Insert
    Insert --> Output["Output Data Stream"]
```

Parameters:
- `vector`: Starting byte vector
- `period`: Insertion periodicity
- `offset`: Insertion offset

Source: [Custom_Blocks/maint-3.10/gr-fuzzer/grc/fuzzer_packet_insert.block.yml:1-48]()

## Testing and Integrating Your Flow Graph

### Step 1: Add to Flow Graph Library

Place your Python script in the appropriate directory in the Flow Graph Library:
- `Flow Graph Library/maint-[version]/Single-Stage Flow Graphs/` for single-stage flow graphs

### Step 2: Test with Command-Line Arguments

Test your flow graph directly from the command line:

```bash
python3 My_Custom_Flowgraph.py arg1 arg2 arg3
```

### Step 3: Integrate with FISSURE Dashboard

Once verified, your flow graph will appear in the Attack Tab or appropriate section of the FISSURE Dashboard for easy access and parameter configuration.

## Best Practices for Custom Flow Graphs

1. **Descriptive Naming**: Use clear, descriptive names for your flow graph files and parameters
2. **Comprehensive Notes**: Include detailed notes about functionality and required setup
3. **Error Handling**: Implement appropriate error handling and user feedback
4. **Parameter Validation**: Validate input parameters to prevent unexpected behavior
5. **Resource Cleanup**: Ensure proper cleanup of resources (network connections, file handles)
6. **Documentation**: Document any special requirements or dependencies

## Conclusion

Creating custom flow graphs allows you to extend FISSURE's capabilities with your own RF signal processing and attack implementations. By following the standardized structure and leveraging existing templates, you can quickly develop and integrate new functionality into the FISSURE framework.

---

# Page: Documentation Development

# Documentation Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.readthedocs.yaml](.readthedocs.yaml)
- [docs/RTD/requirements.txt](docs/RTD/requirements.txt)

</details>



This document provides guidelines and processes for contributing to the FISSURE framework documentation. It covers the documentation system architecture, development workflow, and best practices for maintaining comprehensive technical documentation for the FISSURE codebase.

## Documentation System Overview

FISSURE uses Sphinx with the Read the Docs theme for documentation generation and hosting. The documentation build process is configured through the `.readthedocs.yaml` file, which specifies build parameters, dependencies, and output formats.

```mermaid
graph TD
    subgraph "Documentation Sources"
        DocSrc["reStructuredText (.rst) Files"] 
        CodeComments["Code Comments"]
        Diagrams["Diagrams & Images"]
    end
    
    subgraph "Build System Components"
        Sphinx["Sphinx Build Engine"]
        RTDTheme["Read the Docs Theme"]
        ConfPy["conf.py Configuration"]
    end
    
    subgraph "Output Formats"
        HTML["HTML Documentation"]
        PDF["PDF Documentation"]
    end
    
    DocSrc --> Sphinx
    CodeComments --> Sphinx
    Diagrams --> Sphinx
    RTDTheme --> Sphinx
    ConfPy --> Sphinx
    Sphinx --> HTML
    Sphinx --> PDF
```

Sources: [.readthedocs.yaml:1-21](), [docs/RTD/requirements.txt:1-1]()

## Documentation Environment Setup

To contribute to FISSURE documentation, you'll need to set up a local development environment:

1. Ensure Python 3.10 is installed (as specified in the RTD configuration)
2. Clone the FISSURE repository
3. Install documentation dependencies:
   ```bash
   pip install -r docs/RTD/requirements.txt
   ```

The main dependency is the Sphinx Read the Docs theme, which provides the styling for the documentation website.

Sources: [.readthedocs.yaml:3-10](), [docs/RTD/requirements.txt:1-1]()

## Documentation File Structure

The FISSURE documentation is organized with the main configuration and source files located in the `docs/RTD` directory. Understanding this structure is essential for making effective contributions.

```mermaid
graph TD
    Root["FISSURE Repository"] --> DocsDir["docs/"]
    DocsDir --> RTDDir["RTD/"]
    RTDDir --> ConfPy["conf.py (Sphinx Configuration)"]
    RTDDir --> ReqTxt["requirements.txt (Dependencies)"]
    RTDDir --> SrcFiles["Documentation Source Files (.rst)"]
    RTDDir --> StaticDir["_static/ (Images, CSS, etc.)"]
    RTDDir --> TemplatesDir["_templates/ (Custom Layouts)"]
```

Sources: [.readthedocs.yaml:12-13]()

## Documentation Structure and Organization

The FISSURE documentation is organized according to the system components and user workflows, following a logical hierarchical structure:

```mermaid
graph TD
    Root["FISSURE Documentation"] --> Overview["1. Overview"]
    Root --> Architecture["2. System Architecture"]
    Root --> Installation["3. Installation and Setup"]
    Root --> Dashboard["4. Dashboard"]
    Root --> SensorNodes["5. Sensor Nodes"]
    Root --> AttackModules["6. Attack and Exploit Modules"]
    Root --> Development["7. Development and Extension"]
    
    Development --> FlowGraphs["7.1 Creating Custom Flow Graphs"]
    Development --> DocDev["7.2 Documentation Development"]
    
    Dashboard --> TSITab["4.1 TSI Tab"]
    Dashboard --> PDTab["4.2 Protocol Discovery Tab"]
    Dashboard --> AttackTab["4.3 Attack Tab"]
    Dashboard --> IQTab["4.4 IQ Data Tab"]
    Dashboard --> SensorNodesTab["4.5 Sensor Nodes Tab"]
    Dashboard --> LibraryTab["4.6 Library Tab"]
```

This structure mirrors the components of the FISSURE system and provides a logical organization for users to find information.

## Read the Docs Configuration

The FISSURE documentation build is configured through the `.readthedocs.yaml` file:

| Configuration | Value | Purpose |
|---------------|-------|---------|
| Build OS | Ubuntu 22.04 | Defines the build environment |
| Python version | 3.10 | Specifies Python interpreter version |
| Requirements | docs/RTD/requirements.txt | Lists documentation dependencies |
| Sphinx config | docs/RTD/conf.py | Points to the Sphinx configuration |
| Output formats | htmlzip, pdf | Specifies documentation formats |

Sources: [.readthedocs.yaml:1-21]()

## Documentation Build Process

The documentation build process involves these key steps:

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Local as "Local Build Environment"
    participant Git as "Git Repository"
    participant RTD as "Read the Docs"
    
    Dev->>Local: Build docs locally for testing
    note over Local: sphinx-build -b html . _build/html
    Dev->>Git: Push documentation changes
    Git->>RTD: Trigger build via webhook
    RTD->>RTD: Install requirements from requirements.txt
    RTD->>RTD: Build docs using conf.py configuration
    RTD->>RTD: Generate HTML and PDF
    RTD->>Dev: Publish documentation site
```

To build documentation locally for testing:

1. Navigate to the `docs/RTD` directory
2. Run the Sphinx build command:
   ```bash
   sphinx-build -b html . _build/html
   ```
3. View the generated documentation by opening `_build/html/index.html` in a browser

Sources: [.readthedocs.yaml:1-21]()

## Documentation Authoring Guidelines

When writing documentation for FISSURE, follow these technical guidelines:

### Document Structure

Each documentation file should include:

1. Title (# heading level)
2. Brief introduction explaining the purpose
3. Logically organized sections with clear headings
4. Code examples where appropriate
5. Diagrams for complex concepts
6. Cross-references to related documentation

### Code References

When referencing code in documentation:

- Use the file path and line numbers for specific references: `[path/to/file:startLine-endLine]()`
- Include class names, function names, and method signatures
- Use code blocks with appropriate syntax highlighting for examples

### Diagrams

Diagrams should bridge natural language concepts with code entities:

- Include diagrams for system architecture, data flows, and workflows
- Label components with names that match the actual code entities
- Use consistent styling across all diagrams
- Avoid color-dependence (use patterns or shapes instead)

## Documentation and Code Relationship

The documentation structure in FISSURE mirrors the actual system architecture, establishing clear connections between documentation sections and code components:

```mermaid
graph TD
    subgraph "Documentation Structure"
        architecture["2. System Architecture"]
        dashboard["4. Dashboard"]
        sensorNodes["5. Sensor Nodes"]
        attackModules["6. Attack Modules"]
        development["7. Development"]
    end
    
    subgraph "Code Components"
        hiprfisr["HiprFisr Server"]
        dashboardUI["Dashboard UI"]
        sensorCode["Sensor Node Implementation"]
        attackCode["Attack Implementation"]
        protocolCode["Protocol Discovery"]
        libraryCode["Library Database"]
    end
    
    architecture --- hiprfisr
    dashboard --- dashboardUI
    sensorNodes --- sensorCode
    attackModules --- attackCode
    attackModules --- protocolCode
    development --- libraryCode
```

When updating code, ensure that the corresponding documentation is also updated to maintain this relationship.

## Contribution Workflow

The process for contributing to FISSURE documentation follows these steps:

```mermaid
graph TD
    identify["Identify Documentation Need"] --> create["Create/Edit RST Files"]
    create --> diagrams["Add Diagrams if Needed"]
    diagrams --> build["Build Locally to Test"]
    build --> review["Self-Review for Accuracy"]
    review --> commit["Commit Changes"]
    commit --> pullRequest["Submit Pull Request"]
    pullRequest --> feedback["Address Review Feedback"]
    feedback --> merge["Documentation Merged"]
```

## Documentation Testing

Before submitting documentation changes, test your documentation:

1. Build documentation locally to check for build errors
2. Verify that all links between documentation pages work
3. Ensure code examples match the current codebase
4. Check that diagrams accurately represent the system
5. Review for technical accuracy and completeness

## Best Practices

1. **Maintain accuracy**: Ensure documentation reflects the current state of the code
2. **Be specific**: Use precise technical language and avoid ambiguity
3. **Include examples**: Provide concrete code examples for complex concepts
4. **Cross-reference**: Link related documentation sections
5. **Document interfaces**: Clearly document APIs, inputs, outputs, and behaviors
6. **Include troubleshooting**: Address common issues and their solutions

## Documentation Maintenance

The documentation must be maintained alongside code development:

1. When adding new features, update or create corresponding documentation
2. When modifying existing features, update the relevant documentation
3. When deprecating features, mark the documentation accordingly
4. Periodically review documentation for accuracy and completeness

Sources: [.readthedocs.yaml:1-21](), [docs/RTD/requirements.txt:1-1]()