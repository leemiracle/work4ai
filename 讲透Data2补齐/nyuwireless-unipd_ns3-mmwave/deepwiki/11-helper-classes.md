<!-- source: DeepWiki mcp.deepwiki.com · repo nyuwireless-unipd/ns3-mmwave · page 11 Helper Classes · fetched 2026-11-22 -->

# Helper Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mmwave/helper/mmwave-helper.cc](src/mmwave/helper/mmwave-helper.cc)
- [src/mmwave/helper/mmwave-helper.h](src/mmwave/helper/mmwave-helper.h)
- [src/mmwave/helper/mmwave-point-to-point-epc-helper.cc](src/mmwave/helper/mmwave-point-to-point-epc-helper.cc)
- [src/mmwave/helper/mmwave-point-to-point-epc-helper.h](src/mmwave/helper/mmwave-point-to-point-epc-helper.h)
- [src/mmwave/model/mmwave-enb-phy.h](src/mmwave/model/mmwave-enb-phy.h)
- [src/mmwave/model/mmwave-spectrum-phy.cc](src/mmwave/model/mmwave-spectrum-phy.cc)
- [src/mmwave/model/mmwave-spectrum-phy.h](src/mmwave/model/mmwave-spectrum-phy.h)

</details>



This page documents the helper classes in the ns3-mmwave module that facilitate the setup and configuration of mmWave network simulations. Helper classes abstract away the complexity of creating and connecting network components, allowing users to quickly establish functioning simulations with minimal code.

For information about specific physical layer components, see [PHY Layer](#3), and for radio resource control details, see [RRC Layer](#6).

## Overview of Helper Classes

The ns3-mmwave module provides two primary helper classes:

1. **MmWaveHelper** - The main helper for configuring and installing mmWave network devices and their associated components
2. **MmWavePointToPointEpcHelper** - A specialized helper for setting up the Evolved Packet Core (EPC) infrastructure to support mmWave networks

These helper classes work together to create end-to-end mmWave network simulations with minimal configuration code.

## MmWaveHelper

The `MmWaveHelper` class is the central configuration point for mmWave simulations. It provides methods to create and install mmWave network devices on nodes, configure channel models, setup beamforming, and manage many other aspects of the mmWave network.

### Key Responsibilities

- Installation of mmWave UE (User Equipment) and eNB (evolved NodeB) devices on nodes
- Configuration of channel models, propagation loss models, and spectrum channels
- Setup of protocol stacks for mmWave devices
- Management of carrier aggregation
- Configuration of beamforming models and antenna arrays
- Creation of X2 interfaces between eNBs
- Helper for dual connectivity scenarios

### Class Structure and Attributes

```mermaid
classDiagram
    class MmWaveHelper {
        -m_componentCarrierPhyParams: map<uint8_t, MmWaveComponentCarrier>
        -m_channel: map<uint8_t, SpectrumChannel>
        -m_pathlossModel: map<uint8_t, PropagationLossModel>
        -m_enbNetDeviceFactory: ObjectFactory
        -m_ueNetDeviceFactory: ObjectFactory
        -m_schedulerFactory: ObjectFactory
        -m_lteSchedulerFactory: ObjectFactory
        -m_uePhasedArrayModelFactory: ObjectFactory
        -m_enbPhasedArrayModelFactory: ObjectFactory
        -m_bfModelFactory: ObjectFactory
        +InstallEnbDevice(nodes: NodeContainer): NetDeviceContainer
        +InstallUeDevice(nodes: NodeContainer): NetDeviceContainer
        +InstallMcUeDevice(nodes: NodeContainer): NetDeviceContainer
        +SetPathlossModelType(type: string): void
        +SetChannelModelType(type: string): void
        +SetSchedulerType(type: string): void
        +SetBeamformingModelType(type: string): void
        +AddX2Interface(enb1: Ptr<Node>, enb2: Ptr<Node>): void
        +AttachToClosestEnb(ues: NetDeviceContainer, enbs: NetDeviceContainer): void
    }
```

Sources: [src/mmwave/helper/mmwave-helper.h:97-519](). [src/mmwave/helper/mmwave-helper.cc:80-111]().

### Configuration Options

The `MmWaveHelper` class provides numerous attributes to configure different aspects of the mmWave network:

| Attribute | Description | Default Value |
|-----------|-------------|---------------|
| PathlossModel | Type of path-loss model to use | "ns3::ThreeGppUmaPropagationLossModel" |
| ChannelModel | Type of channel model to use | "ns3::ThreeGppSpectrumPropagationLossModel" |
| Scheduler | Scheduler type for mmWave eNBs | "ns3::MmWaveFlexTtiMacScheduler" |
| BeamformingModel | Type of beamforming model | "ns3::MmWaveSvdBeamforming" |
| HarqEnabled | Enable/disable Hybrid ARQ | true |
| RlcAmEnabled | Enable/disable RLC Acknowledged Mode | false |
| UseIdealRrc | Use ideal or real RRC | false |
| UseCa | Enable Carrier Aggregation for mmWave | false |
| NumberOfComponentCarriers | Number of mmWave component carriers | 1 |

Sources: [src/mmwave/helper/mmwave-helper.cc:121-272]().

### Installation Methods

The `MmWaveHelper` provides methods to install mmWave devices on nodes:

```mermaid
flowchart TD
    subgraph "MmWaveHelper Installation Methods"
        A["InstallEnbDevice(NodeContainer)"] --> B["InstallSingleEnbDevice(Node)"]
        C["InstallUeDevice(NodeContainer)"] --> D["InstallSingleUeDevice(Node)"]
        E["InstallMcUeDevice(NodeContainer)"] --> F["InstallSingleMcUeDevice(Node)"]
        G["InstallInterRatHoCapableUeDevice(NodeContainer)"] --> H["InstallSingleInterRatHoCapableUeDevice(Node)"]
    end
    
    B --> I["Creates MmWaveEnbNetDevice"]
    B --> J["Configures Phy/Mac/Scheduler"]
    B --> K["Creates Protocol Stack"]
    
    D --> L["Creates MmWaveUeNetDevice"]
    D --> M["Configures Phy/Mac/RRC"]
    D --> N["Sets up Beamforming"]
    
    F --> O["Creates McUeNetDevice for<br>multi-connectivity"]
    H --> P["Creates UE with handover<br>capabilities"]
```

Sources: [src/mmwave/helper/mmwave-helper.cc:755-817]().

### Initialization Process

The `MmWaveHelper` performs several initialization steps when it is used:

1. Create and configure spectrum channels for each component carrier
2. Initialize channel models and propagation loss models
3. Set up beamforming models and antenna arrays
4. Create and configure statistics calculators
5. Initialize the LTE channel models (for dual connectivity)

Sources: [src/mmwave/helper/mmwave-helper.cc:285-336](), [src/mmwave/helper/mmwave-helper.cc:339-444]().

## MmWavePointToPointEpcHelper

The `MmWavePointToPointEpcHelper` class creates and configures the Evolved Packet Core (EPC) components needed for a complete end-to-end mmWave network simulation. It sets up the core network elements and provides connectivity between mmWave eNBs and the EPC.

### Key Responsibilities

- Creation of SGW/PGW (Serving Gateway/Packet Gateway) and MME (Mobility Management Entity) nodes
- Setup of S1-U, S1-AP, and X2 interfaces
- Configuration of EPS bearers for data transfer
- Management of UE attachment to the network
- Assignment of IP addresses to UEs

### Network Topology

```mermaid
graph TB
    subgraph "Core Network"
        SGW_PGW["SGW/PGW Node"]
        MME["MME Node"]
        SGW_PGW --- |"S1-AP"| MME
    end
    
    subgraph "Radio Access Network"
        ENB1["eNB 1"]
        ENB2["eNB 2"]
        UE1["UE 1"]
        UE2["UE 2"]
        
        ENB1 --- |"X2"| ENB2
        UE1 --- ENB1
        UE2 --- ENB2
    end
    
    ENB1 --- |"S1-U"| SGW_PGW
    ENB2 --- |"S1-U"| SGW_PGW
    ENB1 --- |"S1-AP"| MME
    ENB2 --- |"S1-AP"| MME
```

Sources: [src/mmwave/helper/mmwave-point-to-point-epc-helper.cc:70-169]().

### Class Structure

```mermaid
classDiagram
    class MmWavePointToPointEpcHelper {
        -m_sgwPgw: Ptr<Node>
        -m_mmeNode: Ptr<Node>
        -m_sgwPgwApp: Ptr<EpcSgwPgwApplication>
        -m_mmeApp: Ptr<EpcMmeApplication>
        -m_tunDevice: Ptr<VirtualNetDevice>
        -m_s1uIpv4AddressHelper: Ipv4AddressHelper
        -m_s1apIpv4AddressHelper: Ipv4AddressHelper
        -m_x2Ipv4AddressHelper: Ipv4AddressHelper
        -m_uePgwAddressHelper: Ipv4AddressHelper
        -m_uePgwAddressHelper6: Ipv6AddressHelper
        +AddEnb(enbNode: Ptr<Node>, lteEnbNetDevice: Ptr<NetDevice>, cellId: uint16_t): void
        +AddUe(ueDevice: Ptr<NetDevice>, imsi: uint64_t): void
        +AddX2Interface(enb1: Ptr<Node>, enb2: Ptr<Node>): void
        +ActivateEpsBearer(ueDevice: Ptr<NetDevice>, imsi: uint64_t, tft: Ptr<EpcTft>, bearer: EpsBearer): uint8_t
        +AssignUeIpv4Address(ueDevices: NetDeviceContainer): Ipv4InterfaceContainer
        +AssignUeIpv6Address(ueDevices: NetDeviceContainer): Ipv6InterfaceContainer
        +GetUeDefaultGatewayAddress(): Ipv4Address
        +GetUeDefaultGatewayAddress6(): Ipv6Address
    }
```

Sources: [src/mmwave/helper/mmwave-point-to-point-epc-helper.h:72-243]().

### Configuration Options

The `MmWavePointToPointEpcHelper` provides attributes to configure the EPC interfaces:

| Attribute | Description | Default Value |
|-----------|-------------|---------------|
| S1uLinkDataRate | Data rate for S1-U links | "10Gb/s" |
| S1uLinkDelay | Delay for S1-U links | 0.001 seconds |
| S1uLinkMtu | MTU for S1-U links | 2000 |
| S1apLinkDataRate | Data rate for S1-AP links | "10Gb/s" |
| S1apLinkDelay | Delay for S1-AP links | 15 milliseconds |
| X2LinkDataRate | Data rate for X2 links | "100Gb/s" |
| X2LinkDelay | Delay for X2 links | 0.001 seconds |
| X2LinkMtu | MTU for X2 links | 10000 |

Sources: [src/mmwave/helper/mmwave-point-to-point-epc-helper.cc:179-233]().

### Key Methods

#### Adding eNBs and UEs to the EPC

The `AddEnb` method performs these actions:
1. Adds an IPv4 stack to the eNB node
2. Creates a point-to-point link between the eNB and SGW/PGW
3. Creates a point-to-point link between the eNB and MME
4. Configures S1-U and S1-AP sockets
5. Creates an EpcEnbApplication on the eNB
6. Sets up the X2 interface
7. Connects the S1-AP interface

The `AddUe` method:
1. Adds the UE to the MME
2. Adds the UE to the SGW/PGW

Sources: [src/mmwave/helper/mmwave-point-to-point-epc-helper.cc:248-383](), [src/mmwave/helper/mmwave-point-to-point-epc-helper.cc:476-483]().

#### Setting up X2 Interfaces

The `AddX2Interface` method:
1. Creates a point-to-point link between two eNBs
2. Assigns IP addresses to the link
3. Sets up the X2 interface on both eNBs
4. Configures the RRC layer to recognize the neighbor eNB

Sources: [src/mmwave/helper/mmwave-point-to-point-epc-helper.cc:386-474]().

#### Activating EPS Bearers

The `ActivateEpsBearer` method:
1. Retrieves the UE's IP address
2. Notifies the SGW/PGW of the UE's address
3. Adds the bearer to the MME
4. Activates the bearer on the UE's NAS

Sources: [src/mmwave/helper/mmwave-point-to-point-epc-helper.cc:485-575]().

## Helper Class Interaction

The following diagram shows how the helper classes interact with other components in the mmWave module:

```mermaid
flowchart TD
    subgraph "Helper Classes"
        MmWaveHelper["MmWaveHelper"]
        EpcHelper["MmWavePointToPointEpcHelper"]
    end
    
    subgraph "Network Devices"
        EnbNetDevice["MmWaveEnbNetDevice"]
        UeNetDevice["MmWaveUeNetDevice"]
        McUeNetDevice["McUeNetDevice"]
    end
    
    subgraph "Channel & Propagation"
        ChannelModel["SpectrumChannel"]
        PropModel["PropagationLossModel"]
        SpectrumModel["SpectrumPropagationLossModel"]
    end
    
    subgraph "Protocol Stack"
        EnbPhy["MmWaveEnbPhy"]
        UePhy["MmWaveUePhy"]
        SpectrumPhy["MmWaveSpectrumPhy"]
        EnbMac["MmWaveEnbMac"]
        UeMac["MmWaveUeMac"]
        Scheduler["MmWaveScheduler"]
        RRC["LteEnbRrc / LteUeRrc"]
    end
    
    subgraph "EPC Components"
        SGW_PGW["SGW/PGW Node"]
        MME["MME Node"]
        S1AP["EpcS1apEnb / EpcS1apMme"]
        X2["EpcX2"]
    end
    
    MmWaveHelper --> EnbNetDevice
    MmWaveHelper --> UeNetDevice
    MmWaveHelper --> McUeNetDevice
    MmWaveHelper --> ChannelModel
    MmWaveHelper --> PropModel
    MmWaveHelper --> SpectrumModel
    MmWaveHelper --> EnbPhy
    MmWaveHelper --> UePhy
    MmWaveHelper --> SpectrumPhy
    MmWaveHelper --> EnbMac
    MmWaveHelper --> UeMac
    MmWaveHelper --> Scheduler
    MmWaveHelper --> RRC
    
    MmWaveHelper --> |SetEpcHelper| EpcHelper
    
    EpcHelper --> SGW_PGW
    EpcHelper --> MME
    EpcHelper --> S1AP
    EpcHelper --> X2
    
    EnbNetDevice --> EnbPhy
    EnbNetDevice --> EnbMac
    EnbNetDevice --> RRC
    
    UeNetDevice --> UePhy
    UeNetDevice --> UeMac
    UeNetDevice --> RRC
    
    EnbPhy --> SpectrumPhy
    UePhy --> SpectrumPhy
    
    SpectrumPhy --> ChannelModel
    ChannelModel --> PropModel
    ChannelModel --> SpectrumModel
```

Sources: [src/mmwave/helper/mmwave-helper.cc:80-111](), [src/mmwave/helper/mmwave-helper.cc:339-444](), [src/mmwave/helper/mmwave-point-to-point-epc-helper.cc:70-169]().

## Typical Usage Pattern

The following steps outline a typical usage pattern for setting up a mmWave simulation using these helper classes:

1. Create a `MmWaveHelper` instance
2. Configure channel models, schedulers, and other parameters
3. Create a `MmWavePointToPointEpcHelper` instance
4. Connect the EPC helper to the mmWave helper
5. Create nodes for eNBs and UEs
6. Install mobility models on the nodes
7. Install mmWave devices on the nodes using the mmWave helper
8. Set up the EPC and attach UEs to eNBs
9. Configure and install applications on the nodes
10. Run the simulation

```mermaid
sequenceDiagram
    participant SimScript as "Simulation Script"
    participant MmWaveHelper as "MmWaveHelper"
    participant EpcHelper as "MmWavePointToPointEpcHelper"
    participant Nodes as "Nodes"
    participant Devices as "Network Devices"
    participant Apps as "Applications"
    
    SimScript->>MmWaveHelper: Create()
    SimScript->>MmWaveHelper: SetPathlossModelType()
    SimScript->>MmWaveHelper: SetChannelModelType()
    SimScript->>MmWaveHelper: SetSchedulerType()
    
    SimScript->>EpcHelper: Create()
    SimScript->>MmWaveHelper: SetEpcHelper(epcHelper)
    
    SimScript->>Nodes: Create eNB and UE nodes
    SimScript->>Nodes: Install mobility models
    
    SimScript->>MmWaveHelper: InstallEnbDevice(enbNodes)
    MmWaveHelper->>Devices: Create and configure eNB devices
    
    SimScript->>MmWaveHelper: InstallUeDevice(ueNodes)
    MmWaveHelper->>Devices: Create and configure UE devices
    
    SimScript->>MmWaveHelper: AttachToClosestEnb(ueDevices, enbDevices)
    MmWaveHelper->>EpcHelper: AddUe() for each UE
    
    SimScript->>EpcHelper: ActivateEpsBearer(ueDevice, imsi, tft, bearer)
    EpcHelper->>Devices: Configure bearer on UE device
    
    SimScript->>Apps: Create and install applications
    SimScript->>Simulator: Run()
```

Sources: [src/mmwave/helper/mmwave-helper.cc:755-817](), [src/mmwave/helper/mmwave-point-to-point-epc-helper.cc:248-383](), [src/mmwave/helper/mmwave-point-to-point-epc-helper.cc:485-575]().

## Summary

The helper classes in the ns3-mmwave module provide a convenient interface for setting up and configuring mmWave simulations. The `MmWaveHelper` handles the creation and configuration of mmWave network devices, channel models, and protocol stacks, while the `MmWavePointToPointEpcHelper` sets up the EPC components needed for a complete end-to-end network simulation. By using these helper classes, users can quickly establish functional mmWave network simulations with minimal configuration code.

---

