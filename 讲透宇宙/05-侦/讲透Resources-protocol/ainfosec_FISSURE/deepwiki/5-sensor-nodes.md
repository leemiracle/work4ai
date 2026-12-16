<!-- source: DeepWiki mcp.deepwiki.com · repo ainfosec/FISSURE · page 5 Sensor Nodes · fetched 2026-11-16 -->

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

