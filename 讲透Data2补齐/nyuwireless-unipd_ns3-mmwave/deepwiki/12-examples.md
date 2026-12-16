<!-- source: DeepWiki mcp.deepwiki.com · repo nyuwireless-unipd/ns3-mmwave · page 12 Examples · fetched 2026-11-22 -->

# Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [src/lte/model/lte-rrc-protocol-ideal.cc](src/lte/model/lte-rrc-protocol-ideal.cc)
- [src/mmwave/examples/mc-twoenbs-ipv6.cc](src/mmwave/examples/mc-twoenbs-ipv6.cc)
- [src/mmwave/examples/mc-twoenbs.cc](src/mmwave/examples/mc-twoenbs.cc)
- [src/mmwave/examples/mmwave-amc-test.cc](src/mmwave/examples/mmwave-amc-test.cc)
- [src/mmwave/examples/mmwave-amc-test2.cc](src/mmwave/examples/mmwave-amc-test2.cc)
- [src/mmwave/examples/mmwave-ca-diff-bandwidth.cc](src/mmwave/examples/mmwave-ca-diff-bandwidth.cc)
- [src/mmwave/examples/mmwave-ca-same-bandwidth.cc](src/mmwave/examples/mmwave-ca-same-bandwidth.cc)
- [src/mmwave/examples/mmwave-epc-amc-test.cc](src/mmwave/examples/mmwave-epc-amc-test.cc)
- [src/mmwave/examples/mmwave-epc-tdma.cc](src/mmwave/examples/mmwave-epc-tdma.cc)
- [src/mmwave/examples/mmwave-example.cc](src/mmwave/examples/mmwave-example.cc)
- [src/mmwave/examples/mmwave-simple-epc-ipv6.cc](src/mmwave/examples/mmwave-simple-epc-ipv6.cc)
- [src/mmwave/examples/mmwave-simple-epc.cc](src/mmwave/examples/mmwave-simple-epc.cc)
- [src/mmwave/examples/mmwave-tcp-building-example.cc](src/mmwave/examples/mmwave-tcp-building-example.cc)
- [src/mmwave/examples/mmwave-tcp-example.cc](src/mmwave/examples/mmwave-tcp-example.cc)
- [src/mmwave/examples/mmwave-tdma.cc](src/mmwave/examples/mmwave-tdma.cc)
- [src/mmwave/model/mmwave-lte-rrc-protocol-real.cc](src/mmwave/model/mmwave-lte-rrc-protocol-real.cc)
- [src/mmwave/model/mmwave-rrc-protocol-ideal.cc](src/mmwave/model/mmwave-rrc-protocol-ideal.cc)
- [src/mmwave/model/mmwave-rrc-protocol-ideal.h](src/mmwave/model/mmwave-rrc-protocol-ideal.h)

</details>



This page provides an overview of the example simulations included in the ns3-mmwave module. These examples demonstrate various capabilities of the mmWave module, from basic simulations to more complex scenarios involving multi-connectivity, carrier aggregation, and different channel models.

The examples serve as both a learning resource for new users and reference implementations that can be extended for research purposes. For information about the mmWave module architecture, see [Architecture](#2).

## Example Classification and Organization

The mmWave module includes several example simulations organized by functionality:

```mermaid
flowchart TD
    Examples["mmWave Examples"]
    Basic["Basic mmWave Examples"]
    Channel["Channel and Propagation Examples"]
    Multi["Multi-Connectivity Examples"]
    Scheduling["Scheduling Examples"]
    Transport["Transport Protocol Examples"]
    CA["Carrier Aggregation Examples"]
    AMC["Adaptive Modulation and Coding Examples"]
    
    Examples --> Basic
    Examples --> Channel
    Examples --> Multi
    Examples --> Scheduling
    Examples --> Transport
    Examples --> CA
    Examples --> AMC
    
    Basic --> Basic1["mmwave-example.cc: Simple mmWave simulation"]
    Basic --> Basic2["mmwave-simple-epc.cc: mmWave with EPC"]
    Basic --> Basic3["mmwave-simple-epc-ipv6.cc: mmWave with EPC using IPv6"]
    
    Channel --> Channel1["mmwave-tcp-building-example.cc: \n TCP over mmWave with buildings"]
    
    Multi --> Multi1["mc-twoenbs.cc: Dual connectivity \n with LTE and mmWave"]
    Multi --> Multi2["mc-twoenbs-ipv6.cc: Dual connectivity \n with IPv6 support"]
    
    Scheduling --> Sched1["mmwave-tdma.cc: \n TDMA scheduling"]
    Scheduling --> Sched2["mmwave-epc-tdma.cc: \n TDMA with EPC"]
    
    Transport --> TCP1["mmwave-tcp-example.cc: \n TCP over mmWave"]
    Transport --> TCP2["mmwave-tcp-building-example.cc: \n TCP with buildings"]
    
    CA --> CA1["mmwave-ca-same-bandwidth.cc: \n Carrier aggregation with equal bandwidth"]
    CA --> CA2["mmwave-ca-diff-bandwidth.cc: \n Carrier aggregation with different bandwidth"]
    
    AMC --> AMC1["mmwave-amc-test.cc: \n AMC testing with varying SINR"]
    AMC --> AMC2["mmwave-amc-test2.cc: \n AMC testing with path loss"]
    AMC --> AMC3["mmwave-epc-amc-test.cc: \n AMC testing with EPC"]
```

Sources: [src/mmwave/examples/mmwave-example.cc](), [src/mmwave/examples/mmwave-simple-epc.cc](), [src/mmwave/examples/mmwave-tcp-building-example.cc](), [src/mmwave/examples/mc-twoenbs.cc](), [src/mmwave/examples/mmwave-tdma.cc](), [src/mmwave/examples/mmwave-ca-same-bandwidth.cc](), [src/mmwave/examples/mmwave-amc-test.cc]()

## Common Example Structure

Most mmWave examples follow a similar structure, which is illustrated in the following diagram:

```mermaid
sequenceDiagram
    participant Config
    participant Helper
    participant Nodes
    participant Mobility
    participant NetDevice
    participant Internet
    participant Apps
    participant Simulator
    
    Config->>Config: Set default configuration parameters
    Helper->>Helper: Create MmWaveHelper and EpcHelper
    Helper->>Helper: Connect MmWaveHelper to EpcHelper
    Nodes->>Nodes: Create eNB and UE nodes
    Mobility->>Nodes: Set mobility models and positions
    Helper->>NetDevice: Install mmWave devices
    Internet->>Nodes: Install Internet Stack
    Helper->>NetDevice: Attach UEs to eNBs
    Apps->>Nodes: Create and install applications
    Helper->>Helper: Enable traces
    Simulator->>Simulator: Schedule events and run simulation
```

Sources: [src/mmwave/examples/mmwave-example.cc](), [src/mmwave/examples/mmwave-simple-epc.cc]()

### Key Components in Examples

Below is a table describing the key components used in mmWave examples:

| Component | Purpose | Typical Usage |
|-----------|---------|---------------|
| `MmWaveHelper` | Main helper class for mmWave configuration | Creates and configures mmWave-specific devices |
| `MmWavePointToPointEpcHelper` | Provides EPC functionality | Connects mmWave devices to core network |
| `NodeContainer` | Contains network nodes | Holds eNBs and UEs |
| `MobilityHelper` | Sets node positions and movement | Places eNBs and UEs in the simulation space |
| `NetDeviceContainer` | Contains network devices | Holds mmWave devices installed on nodes |
| `InternetStackHelper` | Installs IP stack | Provides IP connectivity |
| `ApplicationContainer` | Contains applications | Manages traffic-generating applications |

## Basic mmWave Examples

The basic examples provide a starting point for understanding mmWave simulations. They demonstrate fundamental setup and configurations.

### mmwave-example.cc

This is the simplest example, showing a basic mmWave network with one eNB and two UEs with fixed positions.

Key components:
- Single eNodeB and two UEs
- Fixed positions (eNB at origin, UEs at 80 meters distance)
- GBR_CONV_VOICE bearer activation

```cpp
// Create and position nodes
NodeContainer enbNodes;
NodeContainer ueNodes;
enbNodes.Create(1);
ueNodes.Create(2);

// Set positions
enbPositionAlloc->Add(Vector(0.0, 0.0, 0.0)); // eNB at origin
uePositionAlloc->Add(Vector(80.0, 10.0, 0.0)); // UE1
uePositionAlloc->Add(Vector(80.0, -10.0, 0.0)); // UE2

// Install devices and activate data bearer
NetDeviceContainer enbNetDev = ptr_mmWave->InstallEnbDevice(enbNodes);
NetDeviceContainer ueNetDev = ptr_mmWave->InstallUeDevice(ueNodes);
ptr_mmWave->AttachToClosestEnb(ueNetDev, enbNetDev);
ptr_mmWave->EnableTraces();
ptr_mmWave->ActivateDataRadioBearer(ueNetDev, bearer);
```

Sources: [src/mmwave/examples/mmwave-example.cc:43-101]()

### mmwave-simple-epc.cc

This example extends the basic mmWave scenario by adding EPC (Evolved Packet Core) functionality, allowing for end-to-end IP connectivity.

Key features:
- EPC integration with mmWave
- Random UE positioning
- UDP traffic generation
- Configurable parameters for number of UEs, simulation time, etc.

```cpp
// Create and configure helpers
Ptr<MmWaveHelper> mmwaveHelper = CreateObject<MmWaveHelper>();
Ptr<MmWavePointToPointEpcHelper> epcHelper = CreateObject<MmWavePointToPointEpcHelper>();
mmwaveHelper->SetEpcHelper(epcHelper);

// Create remote host and internet
NodeContainer remoteHostContainer;
remoteHostContainer.Create(1);
InternetStackHelper internet;
internet.Install(remoteHostContainer);

// Create UEs and eNBs with random distances
for (unsigned i = 0; i < numUe; i++) {
    double dist = distRv->GetValue(minDistance, maxDistance);
    uePositionAlloc->Add(Vector(dist, 0.0, 0.0));
}
```

Sources: [src/mmwave/examples/mmwave-simple-epc.cc:47-216]()

### mmwave-simple-epc-ipv6.cc

Similar to mmwave-simple-epc.cc but uses IPv6 instead of IPv4. This example is useful for testing mmWave networks in next-generation IP environments.

Key differences from IPv4 example:
- Uses `Ipv6AddressHelper` instead of `Ipv4AddressHelper`
- IPv6 addressing and routing
- Demonstrates IPv6 compatibility of the mmWave module

Sources: [src/mmwave/examples/mmwave-simple-epc-ipv6.cc:47-214]()

## Channel and Propagation Examples

These examples demonstrate the channel and propagation models available in the mmWave module.

### mmwave-tcp-building-example.cc

This example illustrates the effect of buildings on mmWave propagation with TCP traffic. Buildings act as obstacles that block line-of-sight paths.

Key features:
- Building obstacles affecting propagation
- TCP traffic over mmWave
- Mobile UE with changing velocity
- Three different building scenarios to choose from

```mermaid
graph TD
    A["Simulation Setup"]
    B["Create Network Topology"]
    C["Define Building Scenario"]
    D["Create Buildings"]
    E["Position Nodes"]
    F["Install Internet Stack"]
    G["Install mmWave Devices"]
    H["Configure TCP Parameters"]
    I["Install Applications"]
    J["Run Simulation"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    
    subgraph "Building Scenarios"
        C1["Scenario 1: Single Building"]
        C2["Scenario 2: Three Buildings"]
        C3["Scenario 3: Six Small Buildings"]
        
        C --> C1
        C --> C2
        C --> C3
    end
    
    subgraph "TCP Configuration"
        H1["TcpCubic"]
        H2["Segment Size: 2500"]
        H3["DelAckCount: 1"]
        H4["Buffer Sizes"]
        
        H --> H1
        H --> H2
        H --> H3
        H --> H4
    end
```

Sources: [src/mmwave/examples/mmwave-tcp-building-example.cc:1-504]()

## Multi-Connectivity Examples

These examples demonstrate dual connectivity between LTE and mmWave networks, which is a key feature for 5G deployments.

### mc-twoenbs.cc

This example simulates a scenario with one LTE eNB and two mmWave eNBs with a mobile UE that can connect to multiple cells simultaneously.

Key features:
- Dual connectivity between LTE and mmWave technologies
- UE mobility along a line path
- Buildings affecting signal propagation
- Handover between cells
- Configurable parameters for deployment

```mermaid
graph TD
    A[Dual Connectivity Setup]
    B[Create LTE eNB]
    C[Create mmWave eNBs]
    D[Create Mobile UE]
    E[Create Buildings]
    F[Set Mobility]
    G[Install Devices]
    H[Install Applications]
    I[Run Simulation]
    
    A --> B
    A --> C
    A --> D
    A --> E
    E --> F
    B --> G
    C --> G
    D --> G
    G --> H
    H --> I
    
    subgraph "Mobility"
        F1["Initial position"]
        F2["Constant velocity"]
        F3["Position changes"]
        
        F --> F1
        F --> F2
        F --> F3
    end
    
    subgraph "Devices"
        G1["LteEnbNetDevice"]
        G2["MmWaveEnbNetDevice"]
        G3["McUeNetDevice"]
        
        G --> G1
        G --> G2
        G --> G3
    end
```

The example includes multiple configuration options through command-line parameters:
- Number of buildings between mmWave eNBs
- Distance between mmWave eNBs
- UE mobility speed
- RLC mode (AM or UM)
- X2 and MME latency values
- Handover mode (threshold-based, fixed-TTT, dynamic-TTT)

Sources: [src/mmwave/examples/mc-twoenbs.cc:1-762]()

### mc-twoenbs-ipv6.cc

Similar to mc-twoenbs.cc but uses IPv6 instead of IPv4. Useful for testing multi-connectivity in IPv6 networks.

Key differences:
- IPv6 addressing and routing
- Demonstrates IPv6 compatibility with multi-connectivity

Sources: [src/mmwave/examples/mc-twoenbs-ipv6.cc:1-762]()

## Scheduling Examples

These examples focus on different scheduling mechanisms, particularly TDMA (Time Division Multiple Access).

### mmwave-tdma.cc

Demonstrates the TDMA scheduler for mmWave without EPC integration. The UE distance from the eNB increases over time to show performance at different distances.

Key features:
- TDMA scheduling
- Dynamic UE distance
- Traces of SINR and transport block size
- Configurable channel conditions (LOS/NLOS)

```cpp
// Update UE distance periodically
void updateDistance(double dist, Ptr<Node> ue) {
    std::cout << "************* distance changing to " << dist << " *************" << std::endl;
    Ptr<MobilityModel> mobModel = ue->GetObject<MobilityModel>();
    mobModel->SetPosition(Vector(dist, 0.0, 0.0));
    Simulator::Schedule(MilliSeconds(distUpdateInterval), &updateDistance, dist + distInc, ue);
}
```

Sources: [src/mmwave/examples/mmwave-tdma.cc:1-167]()

### mmwave-epc-tdma.cc

Similar to mmwave-tdma.cc but integrates EPC functionality for end-to-end connectivity.

Key features:
- TDMA scheduling with EPC integration
- Random UE positioning
- OnOff application for traffic generation
- Configurable parameters (HARQ, RLC mode, etc.)

Sources: [src/mmwave/examples/mmwave-epc-tdma.cc:1-257]()

## Transport Protocol Examples

These examples focus on transport layer protocols over mmWave networks.

### mmwave-tcp-example.cc

Demonstrates TCP performance over mmWave networks without buildings. Useful for baseline TCP performance evaluation.

Key features:
- TCP Cubic congestion control
- Traces of TCP congestion window, RTT, and data transfer
- Configurable TCP parameters
- Fixed node positions

```cpp
// TCP configuration
Config::SetDefault("ns3::TcpL4Protocol::SocketType", TypeIdValue(TcpCubic::GetTypeId()));
Config::SetDefault("ns3::TcpSocketBase::MinRto", TimeValue(MilliSeconds(200)));
Config::SetDefault("ns3::TcpSocket::SegmentSize", UintegerValue(2500));
Config::SetDefault("ns3::TcpSocket::DelAckCount", UintegerValue(1));
Config::SetDefault("ns3::TcpSocket::SndBufSize", UintegerValue(131072 * 100));
Config::SetDefault("ns3::TcpSocket::RcvBufSize", UintegerValue(131072 * 100));
```

Sources: [src/mmwave/examples/mmwave-tcp-example.cc:1-312]()

### mmwave-tcp-building-example.cc

Already covered in the Channel and Propagation Examples section. It combines TCP with building obstacles.

## Carrier Aggregation Examples

These examples demonstrate carrier aggregation capabilities in mmWave networks.

### mmwave-ca-same-bandwidth.cc

Shows carrier aggregation with two component carriers of equal bandwidth.

Key features:
- Two component carriers with equal bandwidth
- Configurable carrier frequencies
- Channel condition models (LOS/NLOS)
- Single UE with fixed position

```cpp
// Create component carriers
Ptr<MmWaveComponentCarrier> cc0 = CreateObject<MmWaveComponentCarrier>();
cc0->SetConfigurationParameters(phyMacConfig0);
cc0->SetAsPrimary(true);

if (useCa) {
    // Create second CC
    Ptr<MmWaveComponentCarrier> cc1 = CreateObject<MmWaveComponentCarrier>();
    cc1->SetConfigurationParameters(phyMacConfig1);
    cc1->SetAsPrimary(false);
    ccMap[1] = *cc1;
}
```

Sources: [src/mmwave/examples/mmwave-ca-same-bandwidth.cc:1-216]()

### mmwave-ca-diff-bandwidth.cc

Demonstrates carrier aggregation with component carriers having different bandwidths.

Key features:
- Two component carriers with different bandwidths
- Bandwidth division configurable via parameter
- Choice of scheduler type (round-robin or bandwidth-based)
- Random UE mobility

Sources: [src/mmwave/examples/mmwave-ca-diff-bandwidth.cc:1-348]()

## Adaptive Modulation and Coding Examples

These examples test the Adaptive Modulation and Coding (AMC) capabilities of the mmWave module.

### mmwave-amc-test.cc

Tests AMC by varying the SINR values over time and observing the selected MCS (Modulation and Coding Scheme).

Key features:
- Scheduled SINR updates
- Traces of MCS selection
- Fixed UE position
- Configurable SINR range and step size

```cpp
// Update SINR and observe MCS selection
void updateSnr(double snrInit, Ptr<MmWaveEnbNetDevice> enbDev, 
              Ptr<SpectrumModel> model, Ptr<MmWaveAmc> amc) {
    // Create spectrum values with the given SNR
    SpectrumValue specVals(model);
    for (unsigned ichunk = 0; ichunk < model->GetNumBands(); ichunk++) {
        *specIt = std::pow(10, snrInit / 10);
        specIt++;
    }
    
    // Select MCS based on the SINR
    int mcsTmp = 28;
    uint8_t mcs = 0;
    amc->CreateCqiFeedbackWbTdma(specVals, mcs);
    
    // Update the eNB with selected MCS
    enbDev->GetMac()->SetMcs(mcs);
    
    // Schedule next update
    if (snrInit <= snrMaxDb) {
        Simulator::Schedule(MilliSeconds(snrUpdateIntervalMs),
                          &updateSnr, snrInit + 0.1, enbDev, model, amc);
    }
}
```

Sources: [src/mmwave/examples/mmwave-amc-test.cc:1-208]()

### mmwave-amc-test2.cc

Tests AMC by varying path loss rather than SINR directly.

Key features:
- Scheduled path loss updates
- Fixed MCS option
- Configurable path loss range and step size
- RLC AM/UM selection

```cpp
// Update path loss and observe performance
void updateLoss(double loss, Ptr<MmWavePropagationLossModel> model) {
    NS_LOG_INFO("************* Path loss changing to " << loss << " *************");
    model->SetLossFixedDb(loss);
    if (loss < lossMax) {
        Simulator::Schedule(MilliSeconds(updateInterval), &updateLoss, loss + increment, model);
    }
}
```

Sources: [src/mmwave/examples/mmwave-amc-test2.cc:1-190]()

### mmwave-epc-amc-test.cc

Similar to mmwave-amc-test2.cc but includes EPC integration for end-to-end testing.

Key features:
- EPC integration
- Path loss variation
- UDP or TCP traffic options
- Configurable parameters for testing different scenarios

Sources: [src/mmwave/examples/mmwave-epc-amc-test.cc:1-254]()

## Running Examples

Examples can be run from the ns-3 root directory using the `./ns3` command. For example:

```bash
./ns3 run "mmwave-example"
```

To pass command-line arguments to the example:

```bash
./ns3 run "mmwave-simple-epc --numUe=5 --simTime=10.0"
```

For examples with multiple configuration options, use the `--PrintHelp` option to see available parameters:

```bash
./ns3 run "mc-twoenbs --PrintHelp"
```

## Common Configuration Parameters

Here's a table of common configuration parameters used across multiple examples:

| Parameter | Class | Description | Default |
|-----------|-------|-------------|---------|
| `RlcAmEnabled` | `MmWaveHelper` | Enable RLC Acknowledged Mode | Varies |
| `HarqEnabled` | `MmWaveHelper` | Enable Hybrid ARQ | `true` |
| `FixedMcsDl` | `MmWaveFlexTtiMacScheduler` | Use fixed MCS for downlink | `false` |
| `McsDefaultDl` | `MmWaveFlexTtiMacScheduler` | Default downlink MCS if fixed | - |
| `FixedMcsUl` | `MmWaveFlexTtiMacScheduler` | Use fixed MCS for uplink | `false` |
| `McsDefaultUl` | `MmWaveFlexTtiMacScheduler` | Default uplink MCS if fixed | - |
| `UseIdealRrc` | `MmWaveHelper` | Use ideal RRC protocol | `true` |
| `Blockage` | `ThreeGppChannelModel` | Enable blockage modeling | `false` |
| `UpdatePeriod` | `ThreeGppChannelModel` | Channel update period | Varies |
| `Ber` | `MmWaveAmc` | Target bit error rate | `0.01` |

Sources: Multiple example files

## Conclusion

The mmWave module provides a comprehensive set of examples that demonstrate its various capabilities, from basic functionality to advanced features like multi-connectivity and carrier aggregation. These examples serve as a starting point for creating your own simulations and can be extended to meet specific research requirements.

For more detailed information about the mmWave module architecture, see [Architecture](#2). For information about specific components like PHY layer, MAC layer, or channel models, refer to their respective wiki pages.

---

