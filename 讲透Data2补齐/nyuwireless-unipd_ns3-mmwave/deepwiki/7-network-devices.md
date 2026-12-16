<!-- source: DeepWiki mcp.deepwiki.com · repo nyuwireless-unipd/ns3-mmwave · page 7 Network Devices · fetched 2026-11-22 -->

# Network Devices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mmwave/model/mc-ue-net-device.cc](src/mmwave/model/mc-ue-net-device.cc)
- [src/mmwave/model/mc-ue-net-device.h](src/mmwave/model/mc-ue-net-device.h)
- [src/mmwave/model/mmwave-enb-net-device.cc](src/mmwave/model/mmwave-enb-net-device.cc)
- [src/mmwave/model/mmwave-enb-net-device.h](src/mmwave/model/mmwave-enb-net-device.h)
- [src/mmwave/model/mmwave-net-device.cc](src/mmwave/model/mmwave-net-device.cc)
- [src/mmwave/model/mmwave-net-device.h](src/mmwave/model/mmwave-net-device.h)
- [src/mmwave/model/mmwave-ue-net-device.cc](src/mmwave/model/mmwave-ue-net-device.cc)
- [src/mmwave/model/mmwave-ue-net-device.h](src/mmwave/model/mmwave-ue-net-device.h)

</details>



Network Devices in the mmWave module serve as the interface between the protocol stack and the physical layer, managing packet transmission and reception across the wireless network. They handle the connection between a node and its communication channels, connecting the higher layer protocols (IP, TCP/UDP) to the wireless interface (PHY/MAC layers).

## Overview

The mmWave module provides three main types of network devices:

1. **MmWaveUeNetDevice** - Represents User Equipment (UE) devices like mobile phones or terminals
2. **MmWaveEnbNetDevice** - Represents evolved NodeB (eNB) base stations
3. **McUeNetDevice** - Supports Multi-Connectivity User Equipment that can connect to both LTE and mmWave networks simultaneously

All mmWave network devices except the McUeNetDevice inherit from the abstract base class `MmWaveNetDevice`, which provides common functionality and interfaces.

Sources: [src/mmwave/model/mmwave-net-device.h:53-122](), [src/mmwave/model/mmwave-ue-net-device.h:63-113](), [src/mmwave/model/mmwave-enb-net-device.h:63-113](), [src/mmwave/model/mc-ue-net-device.h:65-266]()

### Network Device Inheritance Hierarchy

```mermaid
classDiagram
    ns3_NetDevice <|-- MmWaveNetDevice
    MmWaveNetDevice <|-- MmWaveUeNetDevice
    MmWaveNetDevice <|-- MmWaveEnbNetDevice
    ns3_NetDevice <|-- McUeNetDevice
    
    class ns3_NetDevice {
        "Base NetDevice interface"
    }
    
    class MmWaveNetDevice {
        "Abstract mmWave device"
        +DoSend() "virtual"
        +Receive()
        +SetCcMap()
        +GetCcMap()
        +GetAntenna()
    }
    
    class MmWaveUeNetDevice {
        "User Equipment device"
        +GetPhy()
        +GetMac()
        +GetRrc()
        +GetNas()
        +GetImsi()
        +SetTargetEnb()
        +GetTargetEnb()
    }
    
    class MmWaveEnbNetDevice {
        "Base station device"
        +GetPhy()
        +GetMac()
        +GetRrc()
        +GetCellId()
        +SetRrc()
    }
    
    class McUeNetDevice {
        "Multi-connectivity device"
        +GetLtePhy()
        +GetLteMac()
        +GetLteRrc()
        +GetMmWavePhy()
        +GetMmWaveMac()
        +GetMmWaveRrc()
        +GetNas()
    }
```

Sources: [src/mmwave/model/mmwave-net-device.h:53-122](), [src/mmwave/model/mmwave-ue-net-device.h:63-113](), [src/mmwave/model/mmwave-enb-net-device.h:63-113](), [src/mmwave/model/mc-ue-net-device.h:65-266]()

## MmWaveNetDevice Base Class

The `MmWaveNetDevice` is an abstract base class that inherits from ns3's `NetDevice` class and provides common functionality for mmWave network devices. It cannot be instantiated directly since it contains a pure virtual method `DoSend()` that must be implemented by derived classes.

### Key Features

- Manages a map of component carriers (supporting carrier aggregation)
- Handles basic packet reception and forwarding
- Provides common interfaces for address, MTU, and node management
- Supports antenna access for beamforming operations

### Key Attributes and Methods

| Attribute/Method | Description |
|------------------|-------------|
| `m_ccMap` | Map of component carriers indexed by carrier ID |
| `m_earfcn` | Carrier frequency identifier |
| `SetCcMap()` | Sets the component carrier map |
| `GetAntenna()` | Returns the phased array antenna for a specific component carrier |
| `Receive()` | Handles packet reception and forwards to higher layers |
| `DoSend()` | Pure virtual method for sending packets (implemented by derived classes) |

Sources: [src/mmwave/model/mmwave-net-device.h:53-122](), [src/mmwave/model/mmwave-net-device.cc:31-311]()

## MmWaveUeNetDevice

The `MmWaveUeNetDevice` represents a User Equipment (UE) device in mmWave networks, such as a mobile phone or terminal capable of connecting to mmWave base stations.

### Component Architecture

```mermaid
graph TB
    subgraph "MmWaveUeNetDevice"
        UE_NET["MmWaveUeNetDevice"]
        UE_PHY["MmWaveUePhy"]
        UE_MAC["MmWaveUeMac"]
        UE_RRC["LteUeRrc"]
        UE_NAS["EpcUeNas"]
        UE_CCM["LteUeComponentCarrierManager"]
        UE_IMSI["IMSI"]
        
        UE_NET --- UE_PHY
        UE_NET --- UE_MAC
        UE_NET --- UE_RRC
        UE_NET --- UE_NAS
        UE_NET --- UE_CCM
        UE_NET --- UE_IMSI
    end
    
    UE_TENB["Target eNB reference"]
    UE_NET --- UE_TENB
```

Sources: [src/mmwave/model/mmwave-ue-net-device.h:63-113](), [src/mmwave/model/mmwave-ue-net-device.cc:32-256]()

### Key Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `m_imsi` | uint64_t | International Mobile Subscriber Identity uniquely identifying the UE |
| `m_rrc` | Ptr\<LteUeRrc\> | Radio Resource Control layer for signaling |
| `m_nas` | Ptr\<EpcUeNas\> | Network Attachment Service handling connectivity to the core network |
| `m_componentCarrierManager` | Ptr\<LteUeComponentCarrierManager\> | Manages component carriers for carrier aggregation |
| `m_targetEnb` | Ptr\<MmWaveEnbNetDevice\> | Reference to the serving base station |
| `m_csgId` | uint32_t | Closed Subscriber Group ID for access control |

Sources: [src/mmwave/model/mmwave-ue-net-device.h:104-112]()

### Key Methods

| Method | Description |
|--------|-------------|
| `GetPhy()` | Returns the physical layer (PHY) object |
| `GetMac()` | Returns the MAC layer object |
| `GetRrc()` | Returns the RRC layer object |
| `GetNas()` | Returns the NAS layer object |
| `GetImsi()` | Returns the IMSI of the device |
| `SetTargetEnb()` | Sets the serving base station |
| `GetTargetEnb()` | Returns the serving base station |
| `DoSend()` | Forwards packets to NAS for transmission |

Sources: [src/mmwave/model/mmwave-ue-net-device.cc:193-253]()

## MmWaveEnbNetDevice

The `MmWaveEnbNetDevice` represents an evolved NodeB (eNB) base station in mmWave networks. It manages connections to multiple UEs and handles radio resource allocation.

### Component Architecture

```mermaid
graph TB
    subgraph "MmWaveEnbNetDevice"
        ENB_NET["MmWaveEnbNetDevice"]
        ENB_PHY["MmWaveEnbPhy"]
        ENB_MAC["MmWaveEnbMac"]
        ENB_RRC["LteEnbRrc"]
        ENB_CCM["LteEnbComponentCarrierManager"]
        ENB_CELL["CellId"]
        
        ENB_NET --- ENB_PHY
        ENB_NET --- ENB_MAC
        ENB_NET --- ENB_RRC
        ENB_NET --- ENB_CCM
        ENB_NET --- ENB_CELL
    end
```

Sources: [src/mmwave/model/mmwave-enb-net-device.h:63-113](), [src/mmwave/model/mmwave-enb-net-device.cc:32-271]()

### Key Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `m_cellId` | uint16_t | Cell Identifier uniquely identifying the cell |
| `m_rrc` | Ptr\<LteEnbRrc\> | Radio Resource Control layer for signaling and UE management |
| `m_componentCarrierManager` | Ptr\<LteEnbComponentCarrierManager\> | Manages component carriers for carrier aggregation |
| `m_Bandwidth` | uint8_t | Bandwidth of the cell in resource blocks |
| `m_isConfigured` | bool | Flag indicating if the eNB has been configured |

Sources: [src/mmwave/model/mmwave-enb-net-device.h:101-112]()

### Key Methods

| Method | Description |
|--------|-------------|
| `GetPhy()` | Returns the physical layer (PHY) object |
| `GetMac()` | Returns the MAC layer object |
| `GetRrc()` | Returns the RRC layer object |
| `GetCellId()` | Returns the cell identifier |
| `HasCellId()` | Checks if the eNB has a specific cell ID |
| `SetRrc()` | Sets the RRC layer object |
| `UpdateConfig()` | Updates configuration parameters and propagates them to lower layers |
| `DoSend()` | Forwards packets to RRC for transmission |

Sources: [src/mmwave/model/mmwave-enb-net-device.cc:140-219]()

## McUeNetDevice

The `McUeNetDevice` is a specialized network device that supports Multi-Connectivity, allowing simultaneous connections to both LTE and mmWave networks. Unlike the other devices, it inherits directly from `NetDevice` rather than `MmWaveNetDevice`.

### Component Architecture

```mermaid
graph TB
    subgraph "McUeNetDevice"
        MC_NET["McUeNetDevice"]
        
        subgraph "LTE Stack"
            LTE_PHY["LteUePhy"]
            LTE_MAC["LteUeMac"]
            LTE_RRC["LteUeRrc"]
            LTE_CCM["LteUeComponentCarrierManager"]
            LTE_CCMAP["LteCcMap"]
        end
        
        subgraph "mmWave Stack"
            MMW_PHY["MmWaveUePhy"]
            MMW_MAC["MmWaveUeMac"]
            MMW_RRC["LteUeRrc"]
            MMW_CCM["LteUeComponentCarrierManager"]
            MMW_CCMAP["MmWaveCcMap"]
        end
        
        MC_NAS["EpcUeNas"]
        MC_IMSI["IMSI"]
        
        MC_NET --- LTE_PHY
        MC_NET --- LTE_MAC
        MC_NET --- LTE_RRC
        MC_NET --- LTE_CCM
        MC_NET --- LTE_CCMAP
        MC_NET --- MMW_PHY
        MC_NET --- MMW_MAC
        MC_NET --- MMW_RRC
        MC_NET --- MMW_CCM
        MC_NET --- MMW_CCMAP
        MC_NET --- MC_NAS
        MC_NET --- MC_IMSI
    end
    
    LTE_TENB["LTE Target eNB"]
    MMW_TENB["mmWave Target eNB"]
    
    MC_NET --- LTE_TENB
    MC_NET --- MMW_TENB
```

Sources: [src/mmwave/model/mc-ue-net-device.h:65-266](), [src/mmwave/model/mc-ue-net-device.cc:21-677]()

### Key Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `m_imsi` | uint64_t | International Mobile Subscriber Identity |
| `m_nas` | Ptr\<EpcUeNas\> | Network Attachment Service (shared between both technologies) |
| `m_lteRrc` | Ptr\<LteUeRrc\> | RRC for LTE connection |
| `m_mmWaveRrc` | Ptr\<LteUeRrc\> | RRC for mmWave connection |
| `m_lteCcMap` | map\<uint8_t, Ptr\<ComponentCarrierUe\>\> | LTE component carriers |
| `m_mmWaveCcMap` | map\<uint8_t, Ptr\<MmWaveComponentCarrierUe\>\> | mmWave component carriers |
| `m_lteTargetEnb` | Ptr\<LteEnbNetDevice\> | Reference to serving LTE base station |
| `m_mmWaveTargetEnb` | Ptr\<MmWaveEnbNetDevice\> | Reference to serving mmWave base station |

Sources: [src/mmwave/model/mc-ue-net-device.h:236-271]()

### Key Methods

The McUeNetDevice provides separate methods to access LTE and mmWave components:

| Method | Description |
|--------|-------------|
| `GetLtePhy()` | Returns the LTE physical layer |
| `GetLteMac()` | Returns the LTE MAC layer |
| `GetLteRrc()` | Returns the LTE RRC layer |
| `GetMmWavePhy()` | Returns the mmWave physical layer |
| `GetMmWaveMac()` | Returns the mmWave MAC layer |
| `GetMmWaveRrc()` | Returns the mmWave RRC layer |
| `GetNas()` | Returns the shared NAS layer |
| `GetImsi()` | Returns the IMSI of the device |
| `DoSend()` | Forwards packets to NAS for transmission |

Sources: [src/mmwave/model/mc-ue-net-device.cc:459-630]()

## Network Device Data Flow

The following diagram illustrates how data flows through network devices in the mmWave module:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant IP as "IP Layer"
    participant UE_NAS as "UE NAS"
    participant UE_RRC as "UE RRC"
    participant UE_PDCP as "UE PDCP"
    participant UE_RLC as "UE RLC"
    participant UE_MAC as "UE MAC"
    participant UE_PHY as "UE PHY"
    participant ENB_PHY as "eNB PHY"
    participant ENB_MAC as "eNB MAC"
    participant ENB_RLC as "eNB RLC"
    participant ENB_PDCP as "eNB PDCP"
    participant ENB_RRC as "eNB RRC"
    participant SGW as "SGW/PGW"
    
    Note over App, UE_PHY: UE NetDevice
    Note over ENB_PHY, SGW: eNB NetDevice
    
    App->>IP: Send Packet
    IP->>UE_NAS: IP Packet
    UE_NAS->>UE_RRC: Forward Packet
    UE_RRC->>UE_PDCP: PDCP SDU
    UE_PDCP->>UE_RLC: PDCP PDU
    UE_RLC->>UE_MAC: RLC PDU
    UE_MAC->>UE_PHY: MAC PDU
    UE_PHY->>ENB_PHY: Wireless Transmission
    ENB_PHY->>ENB_MAC: MAC PDU
    ENB_MAC->>ENB_RLC: RLC PDU
    ENB_RLC->>ENB_PDCP: PDCP PDU
    ENB_PDCP->>ENB_RRC: PDCP SDU
    ENB_RRC->>SGW: IP Packet
    
    SGW->>ENB_RRC: Downlink IP Packet
    ENB_RRC->>ENB_PDCP: PDCP SDU
    ENB_PDCP->>ENB_RLC: PDCP PDU
    ENB_RLC->>ENB_MAC: RLC PDU
    ENB_MAC->>ENB_PHY: MAC PDU
    ENB_PHY->>UE_PHY: Wireless Transmission
    UE_PHY->>UE_MAC: MAC PDU
    UE_MAC->>UE_RLC: RLC PDU
    UE_RLC->>UE_PDCP: PDCP PDU
    UE_PDCP->>UE_RRC: PDCP SDU
    UE_RRC->>UE_NAS: IP Packet
    UE_NAS->>IP: IP Packet
    IP->>App: Received Packet
```

Sources: [src/mmwave/model/mmwave-ue-net-device.cc:182-191](), [src/mmwave/model/mmwave-enb-net-device.cc:212-219](), [src/mmwave/model/mmwave-net-device.cc:237-257]()

## Network Device Initialization Process

Network devices in the mmWave module follow a specific initialization process:

```mermaid
flowchart TD
    A["Create NetDevice"] --> B["Set Attributes"]
    B --> C["Call Initialize()"]
    C --> D["DoInitialize() invoked"]
    D --> E["Update Configuration"]
    E --> F["Initialize PHY and MAC layers"]
    F --> G["Initialize RRC"]
    G --> H["Initialize Component Carrier Manager"]
    H --> I["Device Ready"]
```

Sources: [src/mmwave/model/mmwave-ue-net-device.cc:110-124](), [src/mmwave/model/mmwave-enb-net-device.cc:105-117](), [src/mmwave/model/mc-ue-net-device.cc:148-175]()

## Summary

The network devices in the mmWave module provide a crucial bridge between the higher-layer protocols and the wireless interface. They encapsulate the protocol stack components and manage their interactions, enabling the simulation of different network entities:

- **MmWaveUeNetDevice**: Represents end-user mobile devices using mmWave technology
- **MmWaveEnbNetDevice**: Represents mmWave base stations
- **McUeNetDevice**: Represents multi-connectivity devices that can connect to both LTE and mmWave networks

These network devices manage the flow of data between the application layer and the physical layer, handle device configuration, and maintain the state of the wireless connections. For more details on specific protocol layers like PHY, MAC, or RRC, see their respective wiki pages ([PHY Layer](#3), [MAC Layer](#4), [RRC Layer](#6)).

---

