<!-- source: DeepWiki mcp.deepwiki.com · repo nyuwireless-unipd/ns3-mmwave · page 10 Statistics Collection · fetched 2026-11-22 -->

# Statistics Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lte/helper/mac-tx-stats-calculator.cc](src/lte/helper/mac-tx-stats-calculator.cc)
- [src/lte/helper/mac-tx-stats-calculator.h](src/lte/helper/mac-tx-stats-calculator.h)
- [src/lte/helper/radio-bearer-stats-connector.cc](src/lte/helper/radio-bearer-stats-connector.cc)
- [src/lte/helper/radio-bearer-stats-connector.h](src/lte/helper/radio-bearer-stats-connector.h)
- [src/lte/helper/retx-stats-calculator.cc](src/lte/helper/retx-stats-calculator.cc)
- [src/lte/helper/retx-stats-calculator.h](src/lte/helper/retx-stats-calculator.h)
- [src/mmwave/helper/mmwave-bearer-stats-calculator.cc](src/mmwave/helper/mmwave-bearer-stats-calculator.cc)
- [src/mmwave/helper/mmwave-bearer-stats-calculator.h](src/mmwave/helper/mmwave-bearer-stats-calculator.h)
- [src/mmwave/helper/mmwave-bearer-stats-connector.cc](src/mmwave/helper/mmwave-bearer-stats-connector.cc)
- [src/mmwave/helper/mmwave-bearer-stats-connector.h](src/mmwave/helper/mmwave-bearer-stats-connector.h)

</details>



The Statistics Collection system in the ns3-mmwave module provides a comprehensive framework for gathering, processing, and recording performance metrics during simulations. This enables researchers to collect quantitative data about network behavior, including packet transmission statistics, delays, signal quality measurements, and handover events. This page explains the architecture and usage of the statistics collection components.

## Overview of the Statistics Collection Framework

The statistics collection framework consists of connectors that hook into simulation events and calculators that process and record the data. The system can track metrics at different protocol layers, including RLC, PDCP, and MAC.

```mermaid
graph TD
    subgraph "Simulation Events"
        TS1["PHY Layer Events"]
        TS2["MAC Layer Events"]
        TS3["RLC Layer Events"]
        TS4["PDCP Layer Events"]
        TS5["RRC Layer Events"]
    end
    
    subgraph "Connectors"
        BSC["MmWaveBearerStatsConnector"]
    end
    
    subgraph "Calculators"
        RLC["MmWaveBearerStatsCalculator (RLC)"]
        PDCP["MmWaveBearerStatsCalculator (PDCP)"]
        MC["McStatsCalculator"]
        RETX["RetxStatsCalculator"]
        MACTX["MacTxStatsCalculator"]
    end
    
    subgraph "Output Files"
        RF["RLC Stats Files"]
        PF["PDCP Stats Files"]
        HF["Handover Stats Files"]
        SF["SINR Stats Files"]
        RTF["Retransmission Stats Files"]
        MTF["MAC Tx Stats Files"]
        MCF["Multi-Connectivity Stats Files"]
    end
    
    TS1 --> BSC
    TS2 --> BSC
    TS3 --> BSC
    TS4 --> BSC
    TS5 --> BSC
    
    BSC --> RLC
    BSC --> PDCP
    BSC --> MC
    BSC --> RETX
    BSC --> MACTX
    
    BSC --> HF
    BSC --> SF
    
    RLC --> RF
    PDCP --> PF
    MC --> MCF
    RETX --> RTF
    MACTX --> MTF
```

Sources: [src/mmwave/helper/mmwave-bearer-stats-connector.h:56-70](), [src/mmwave/helper/mmwave-bearer-stats-calculator.h:80-81](), [src/lte/helper/mac-tx-stats-calculator.h:39-40](), [src/lte/helper/retx-stats-calculator.h:39-40]()

## Key Components

### MmWaveBearerStatsConnector

The `MmWaveBearerStatsConnector` class acts as the central hub that connects trace sources in the simulation to the statistics calculators. It:

- Connects to trace sources in the RRC, RLC, PDCP, and PHY layers
- Routes event data to the appropriate statistics calculators
- Directly manages handover and SINR statistics

The connector monitors events such as:
- UE random access procedure completion
- Connection reconfigurations
- Handover events (start and end)
- SINR measurements for mmWave and LTE

```mermaid
classDiagram
    class MmWaveBearerStatsConnector {
        -m_rlcStats: Ptr<MmWaveBearerStatsCalculator>
        -m_pdcpStats: Ptr<MmWaveBearerStatsCalculator>
        -m_mcStats: Ptr<McStatsCalculator>
        -m_connected: bool
        +EnableRlcStats(rlcStats)
        +EnablePdcpStats(pdcpStats)
        +EnableMcStats(mcStats)
        +EnsureConnected()
        -ConnectSrb0Traces()
        -ConnectSrb1TracesUe()
        -ConnectDrbTracesUe()
        -ConnectSrb1TracesEnb()
        -ConnectDrbTracesEnb()
    }
```

Sources: [src/mmwave/helper/mmwave-bearer-stats-connector.h:72-109](), [src/mmwave/helper/mmwave-bearer-stats-connector.cc:296-315]()

### MmWaveBearerStatsCalculator

The `MmWaveBearerStatsCalculator` class calculates and records bearer-level statistics for both RLC and PDCP layers:

- Tracks packet counts (transmitted and received)
- Measures data volumes (bytes transmitted and received)
- Calculates packet delays (mean, standard deviation, min, max)
- Records PDU sizes (mean, standard deviation, min, max)
- Periodically writes statistics to output files

```mermaid
classDiagram
    class MmWaveBearerStatsCalculator {
        -m_startTime: Time
        -m_epochDuration: Time
        -m_aggregatedStats: bool
        -m_protocolType: string
        +UlTxPdu(cellId, imsi, rnti, lcid, packetSize)
        +DlTxPdu(cellId, imsi, rnti, lcid, packetSize)
        +UlRxPdu(cellId, imsi, rnti, lcid, packetSize, delay)
        +DlRxPdu(cellId, imsi, rnti, lcid, packetSize, delay)
        +GetUlTxPackets(imsi, lcid)
        +GetDlTxPackets(imsi, lcid)
        +GetUlDelayStats(imsi, lcid)
        +GetDlDelayStats(imsi, lcid)
        -ShowResults()
        -EndEpoch()
    }
```

Sources: [src/mmwave/helper/mmwave-bearer-stats-calculator.h:80-124](), [src/mmwave/helper/mmwave-bearer-stats-calculator.cc:52-121]()

### Additional Calculators

- **RetxStatsCalculator**: Collects statistics about packet retransmissions
- **MacTxStatsCalculator**: Gathers MAC-level transmission statistics
- **McStatsCalculator**: Tracks statistics related to multi-connectivity

Sources: [src/lte/helper/retx-stats-calculator.h:39-68](), [src/lte/helper/mac-tx-stats-calculator.h:39-62]()

## Data Flow

The statistics collection follows this sequence:

```mermaid
sequenceDiagram
    participant Event as "Simulation Event"
    participant Connector as "MmWaveBearerStatsConnector"
    participant Calculator as "Statistics Calculator"
    participant File as "Output File"
    
    Event->>Connector: Trigger trace source
    Connector->>Connector: Process event data
    Connector->>Calculator: Forward to appropriate calculator
    Calculator->>Calculator: Update statistics
    
    Note over Calculator: At end of epoch
    Calculator->>File: Write aggregated statistics
    Calculator->>Calculator: Reset counters
```

Sources: [src/mmwave/helper/mmwave-bearer-stats-connector.cc:318-374](), [src/mmwave/helper/mmwave-bearer-stats-calculator.cc:322-357](), [src/mmwave/helper/mmwave-bearer-stats-calculator.cc:504-511]()

## Types of Statistics Collected

### Bearer Statistics

Bearer statistics provide information about the data flow at the RLC and PDCP layers:

| Statistic | Description |
|-----------|-------------|
| Tx Packets | Number of transmitted packets |
| Rx Packets | Number of received packets |
| Tx Bytes | Volume of transmitted data |
| Rx Bytes | Volume of received data |
| Delay | Packet latency statistics (mean, std dev, min, max) |
| PDU Size | Size statistics of Protocol Data Units |

Sources: [src/mmwave/helper/mmwave-bearer-stats-calculator.cc:166-319]()

### Handover Statistics

Handover statistics track mobility management events:

| Statistic | Description |
|-----------|-------------|
| Handover Start Time | When a handover procedure begins |
| Handover End Time | When a handover procedure completes |
| Source Cell ID | The cell the UE is leaving |
| Target Cell ID | The cell the UE is moving to |
| IMSI | Identifier of the UE |
| RNTI | Radio Network Temporary Identifier |

Sources: [src/mmwave/helper/mmwave-bearer-stats-connector.cc:623-682]()

### SINR Statistics

SINR (Signal to Interference plus Noise Ratio) measurements:

| Statistic | Description |
|-----------|-------------|
| mmWave SINR | SINR measurements for mmWave links |
| LTE SINR | SINR measurements for LTE links (in dual connectivity) |

Sources: [src/mmwave/helper/mmwave-bearer-stats-connector.cc:493-537]()

### Retransmission Statistics

Statistics about packet retransmissions:

| Statistic | Description |
|-----------|-------------|
| Retransmission Count | Number of times a packet was retransmitted |
| Packet Size | Size of the retransmitted packet |
| LCID | Logical Channel ID |

Sources: [src/lte/helper/retx-stats-calculator.cc:77-109]()

### MAC Transmission Statistics

MAC-level transmission details:

| Statistic | Description |
|-----------|-------------|
| Transmission Count | Number of transmissions per packet |
| Packet Size | Size of the transmitted packet |
| Cell ID | Identifier of the cell |
| RNTI | Radio Network Temporary Identifier |

Sources: [src/lte/helper/mac-tx-stats-calculator.cc:76-106]()

## Configuration Options

The statistics collection system offers various configuration options:

### MmWaveBearerStatsCalculator Configuration

- **StartTime**: When to start collecting statistics (default: 0s)
- **EpochDuration**: How often to aggregate and write statistics (default: 0.25s)
- **AggregatedStats**: Whether to use aggregated or per-event statistics (default: true)
- **Output Filenames**: File paths for storing statistics

Sources: [src/mmwave/helper/mmwave-bearer-stats-calculator.cc:77-119]()

### MmWaveBearerStatsConnector Configuration

- **EnbHandoverStartOutputFilename**: File for eNB handover start events
- **EnbHandoverEndOutputFilename**: File for eNB handover end events
- **UeHandoverStartOutputFilename**: File for UE handover start events
- **UeHandoverEndOutputFilename**: File for UE handover end events
- **CellIdStatsHandoverOutputFilename**: File for cell ID tracking
- **MmWaveSinrOutputFilename**: File for mmWave SINR measurements
- **LteSinrOutputFilename**: File for LTE SINR measurements

Sources: [src/mmwave/helper/mmwave-bearer-stats-connector.cc:241-286]()

## Using the Statistics Collection System

To enable statistics collection in your simulation:

1. Create calculator objects for the types of statistics you want to collect
2. Configure the calculators (output filenames, epoch duration, etc.)
3. Create a connector and enable the statistics types
4. Run your simulation

Example code for enabling RLC and PDCP statistics:

```cpp
// Create statistics calculators
Ptr<MmWaveBearerStatsCalculator> rlcStats = CreateObject<MmWaveBearerStatsCalculator>("RLC");
Ptr<MmWaveBearerStatsCalculator> pdcpStats = CreateObject<MmWaveBearerStatsCalculator>("PDCP");

// Configure calculators
rlcStats->SetAttribute("EpochDuration", TimeValue(Seconds(1.0)));
pdcpStats->SetAttribute("EpochDuration", TimeValue(Seconds(1.0)));

// Create connector and enable statistics
Ptr<MmWaveBearerStatsConnector> statsConnector = CreateObject<MmWaveBearerStatsConnector>();
statsConnector->EnableRlcStats(rlcStats);
statsConnector->EnablePdcpStats(pdcpStats);
```

In practice, statistics collection is often enabled through helper classes:

```cpp
// Create mmWave helper
Ptr<MmWaveHelper> mmwaveHelper = CreateObject<MmWaveHelper>();

// Enable RLC and PDCP traces
mmwaveHelper->EnableRlcTraces();
mmwaveHelper->EnablePdcpTraces();
```

Sources: [src/mmwave/helper/mmwave-bearer-stats-connector.cc:296-315]()

## Output File Formats

### RLC and PDCP Statistics Files (Aggregated Mode)

```
% start end CellId IMSI RNTI LCID nTxPDUs TxBytes nRxPDUs RxBytes delay stdDev min max PduSize stdDev min max
0.0 0.25 1 1 1 3 100 150000 98 147000 0.015 0.002 0.010 0.020 1500 0 1500 1500
```

Sources: [src/mmwave/helper/mmwave-bearer-stats-calculator.cc:347-354](), [src/mmwave/helper/mmwave-bearer-stats-calculator.cc:379-420]()

### Handover Statistics Files

```
time IMSI RNTI sourceCellId targetCellId
10.5 1 1 1 2
```

Sources: [src/mmwave/helper/mmwave-bearer-stats-connector.cc:630-636](), [src/mmwave/helper/mmwave-bearer-stats-connector.cc:655-663]()

### SINR Statistics Files

```
time IMSI/RNTI cellId SINR
5.2 1 1 25.7
```

Sources: [src/mmwave/helper/mmwave-bearer-stats-connector.cc:511-512](), [src/mmwave/helper/mmwave-bearer-stats-connector.cc:535-536]()

### Retransmission Statistics Files

```
time cellId IMSI RNTI LCID packetSize numRetx
7.3 1 1 1 3 1500 2
```

Sources: [src/lte/helper/retx-stats-calculator.cc:90-91]()

### MAC Transmission Statistics Files

```
time cellId RNTI packetSize numTx
6.1 1 1 1500 3
```

Sources: [src/lte/helper/mac-tx-stats-calculator.cc:89-90]()

## Implementation Details

### Trace Connection Mechanism

The `MmWaveBearerStatsConnector` uses NS3's `Config::Connect` mechanism to hook into trace sources:

```cpp
Config::ConnectFailSafe("/NodeList/*/DeviceList/*/LteEnbRrc/NewUeContext",
                      MakeBoundCallback(&MmWaveBearerStatsConnector::NotifyNewUeContextEnb, this));
Config::ConnectFailSafe("/NodeList/*/DeviceList/*/LteUeRrc/RandomAccessSuccessful",
                      MakeBoundCallback(&MmWaveBearerStatsConnector::NotifyRandomAccessSuccessfulUe, this));
```

When a trace source is triggered, the corresponding callback function processes the event data and forwards it to the appropriate calculator.

Sources: [src/mmwave/helper/mmwave-bearer-stats-connector.cc:323-372]()

### Callback Mechanism

The system uses bound callback arguments to pass both event data and calculator references to the callback functions:

```cpp
struct MmWaveBoundCallbackArgument : public SimpleRefCount<MmWaveBoundCallbackArgument>
{
  public:
    Ptr<MmWaveBearerStatsCalculator> stats; // statistics calculator
    uint64_t imsi;                          // imsi
    uint16_t cellId;                        // cellId
};
```

This allows the callback functions to have access to both the event context and the calculator that should process the data.

Sources: [src/mmwave/helper/mmwave-bearer-stats-connector.cc:74-80]()

## Summary

The Statistics Collection system provides comprehensive tools for gathering performance metrics from mmWave network simulations. By connecting to trace sources throughout the protocol stack, it captures a wide range of statistics that provide insights into different aspects of network performance, including data throughput, latency, signal quality, and mobility management.

The modular design with separate connectors and calculators makes the system flexible and extensible, allowing researchers to focus on the specific metrics relevant to their research questions.

---

