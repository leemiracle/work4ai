<!-- source: DeepWiki mcp.deepwiki.com · repo nyuwireless-unipd/ns3-mmwave · page 5 RLC Layer · fetched 2026-11-22 -->

# RLC Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lte/model/lte-rlc-am-header.cc](src/lte/model/lte-rlc-am-header.cc)
- [src/lte/model/lte-rlc-am.cc](src/lte/model/lte-rlc-am.cc)
- [src/lte/model/lte-rlc-am.h](src/lte/model/lte-rlc-am.h)
- [src/lte/model/lte-rlc-um-lowlat.cc](src/lte/model/lte-rlc-um-lowlat.cc)
- [src/lte/model/lte-rlc-um-lowlat.h](src/lte/model/lte-rlc-um-lowlat.h)

</details>



The Radio Link Control (RLC) layer is an essential component of the LTE/5G protocol stack in the ns3-mmwave module. It sits between the Packet Data Convergence Protocol (PDCP) layer and the Medium Access Control (MAC) layer, managing the segmentation, reassembly, and error correction of data packets. This document describes the implementation of the RLC layer in the ns3-mmwave module, covering both Acknowledged Mode (AM) and Unacknowledged Mode (UM) variants.

## Overview

The RLC layer in ns3-mmwave provides two main modes of operation:

1. **Acknowledged Mode (AM)** - Provides reliable data transfer with ARQ-based error correction
2. **Unacknowledged Mode Low Latency (UM)** - Optimized for low latency applications without retransmissions

Both implementations extend from the base `LteRlc` class and provide different reliability/latency tradeoffs for various traffic types.

Sources:
- [src/lte/model/lte-rlc-am.h:46-323]()
- [src/lte/model/lte-rlc-um-lowlat.h:42-155]()

## RLC Layer Architecture

The RLC layer architecture in ns3-mmwave is illustrated in the following diagram:

```mermaid
graph TB
    subgraph "Upper Layer"
        PDCP["PDCP Layer"]
    end

    subgraph "RLC Layer"
        direction TB
        RLC["LteRlc (Base Class)"]
        AM["LteRlcAm"]
        UM["LteRlcUmLowLat"]
        
        RLC --> AM
        RLC --> UM
        
        subgraph "RLC AM Components"
            AM_TX["Transmission Logic"]
            AM_RX["Reception Logic"]
            AM_ARQ["ARQ Mechanism"]
            AM_STATUS["Status Reporting"]
            AM_BUFFER["Buffer Management"]
            
            AM --> AM_TX
            AM --> AM_RX
            AM --> AM_ARQ
            AM --> AM_STATUS
            AM --> AM_BUFFER
        end
        
        subgraph "RLC UM Components"
            UM_TX["Transmission Logic"]
            UM_RX["Reception Logic"]
            UM_BUFFER["Buffer Management"]
            
            UM --> UM_TX
            UM --> UM_RX
            UM --> UM_BUFFER
        end
    end

    subgraph "Lower Layer"
        MAC["MAC Layer"]
    end

    PDCP <---> RLC
    RLC <---> MAC
```

Sources:
- [src/lte/model/lte-rlc-am.h:48-323]()
- [src/lte/model/lte-rlc-um-lowlat.h:45-151]()

## Key Interfaces and SAPs

RLC Layer integrates with adjacent layers through Service Access Points (SAPs):

```mermaid
graph TB
    subgraph "PDCP Layer"
        PDCP["PDCP"]
    end
    
    subgraph "RLC Layer"
        RLC_PDCP_SAP["RLC SAP Provider"]
        RLC_MAC_SAP["RLC MAC SAP User"]
        RLC_AM["LteRlcAm"]
        RLC_UM["LteRlcUmLowLat"]
        
        RLC_PDCP_SAP --- RLC_AM
        RLC_PDCP_SAP --- RLC_UM
        RLC_MAC_SAP --- RLC_AM
        RLC_MAC_SAP --- RLC_UM
    end
    
    subgraph "MAC Layer"
        MAC["MAC"]
    end
    
    PDCP <--"DoTransmitPdcpPdu()"--> RLC_PDCP_SAP
    RLC_MAC_SAP <--"DoNotifyTxOpportunity()
    DoReceivePdu()"--> MAC
```

Sources:
- [src/lte/model/lte-rlc-am.h:71-122]()
- [src/lte/model/lte-rlc-um-lowlat.h:56-68]()

## RLC Acknowledged Mode (AM)

The RLC AM implementation provides reliable data transfer through ARQ-based retransmissions. It maintains sequence numbers to track PDUs and uses status reports to request retransmissions of missing PDUs.

### State Variables

RLC AM maintains state variables as specified in 3GPP TS 36.322:

```mermaid
graph LR
    subgraph "Transmitter State Variables"
        VT_A["VT(A): Ack state variable"]
        VT_MS["VT(MS): Max sequence number"]
        VT_S["VT(S): Send state variable"]
        POLL_SN["POLL_SN: Poll sequence number"]
    end
    
    subgraph "Receiver State Variables"
        VR_R["VR(R): Receive state variable"]
        VR_MR["VR(MR): Max acceptable receive"]
        VR_X["VR(X): t-Reordering state variable"]
        VR_MS["VR(MS): Max status transmit state"]
        VR_H["VR(H): Highest received state"]
    end
```

Sources:
- [src/lte/model/lte-rlc-am.h:238-252]()

### RLC AM Buffers

RLC AM maintains several buffers for transmission, retransmission, and reception:

```mermaid
graph TD
    subgraph "Transmitting Side"
        TxBuffer["m_txonBuffer: Transmission Buffer"]
        TxedBuffer["m_txedBuffer: Transmitted PDUs"]
        RetxBuffer["m_retxBuffer: Retransmission Buffer"]
        RetxSegBuffer["m_retxSegBuffer: Segmented PDUs for Retx"]
    end
    
    subgraph "Receiving Side"
        RxBuffer["m_rxonBuffer: Reception Buffer"]
        SDUBuffer["m_sdusBuffer: Reassembly Buffer"]
    end
    
    TxBuffer --> TxedBuffer
    TxedBuffer -.-> RetxBuffer
    RetxBuffer -.-> RetxSegBuffer
```

Sources:
- [src/lte/model/lte-rlc-am.h:181-208]()

### RLC AM PDU Formats

```mermaid
classDiagram
    class DataPDU {
        DC: 1 bit (Data = 1)
        RF: 1 bit (Resegmentation Flag)
        P: 1 bit (Polling Bit)
        FI: 2 bits (Framing Info)
        E: 1 bit (Extension Bit)
        SN: 10 bits (Sequence Number)
        LSF: 1 bit (Last Segment Flag)
        SO: 15 bits (Segment Offset)
        Data/LI fields
    }
    
    class ControlPDU {
        DC: 1 bit (Control = 0)
        CPT: 3 bits (Control PDU Type)
        ACK_SN: 10 bits (Acknowledge SN)
        E1: 1 bit (Extension Bit 1)
        NACK_SN: 10 bits (Not Acknowledge SN)
        E2: 1 bit (Extension Bit 2)
        E3: 1 bit (Extension Bit 3)
    }
```

Sources:
- [src/lte/model/lte-rlc-am-header.cc:32-173]()

### Key Processing Flows

The main processing flows in RLC AM include:

1. **Transmission of PDCP PDUs:**
   - PDCP PDUs are received via `DoTransmitPdcpPdu`
   - Stored in transmission buffer
   - Report buffer status to MAC scheduler

2. **Transmission Opportunity:**
   - When MAC notifies of TX opportunity via `DoNotifyTxOpportunity`
   - Status PDUs are sent if requested
   - Retransmissions have priority over new transmissions
   - New PDUs are formed through segmentation/concatenation

3. **Reception Processing:**
   - Received via `DoReceivePdu`
   - For data PDUs: stored in reception buffer for reordering
   - For status PDUs: trigger retransmissions
   - Reassemble and deliver in-sequence PDUs to PDCP

Sources:
- [src/lte/model/lte-rlc-am.cc:243-311]()
- [src/lte/model/lte-rlc-am.cc:318-742]()

### Timers in RLC AM

RLC AM uses several timers to manage retransmissions and status reporting:

1. **Poll Retransmit Timer (t-PollRetransmit)**
   - Triggers when no ACK is received after polling
   - Causes a new STATUS PDU request

2. **Reordering Timer (t-Reordering)**
   - Started when out-of-sequence PDU is received
   - Triggers delivery of PDUs when expired

3. **Status Prohibit Timer (t-StatusProhibit)**
   - Prevents frequent status reports
   - Minimizes STATUS PDU overhead

Sources:
- [src/lte/model/lte-rlc-am.h:267-275]()
- [src/lte/model/lte-rlc-am.cc:130-140]()
- [src/lte/model/lte-rlc-am.cc:423-426]()

## RLC Unacknowledged Mode (UM) Low Latency

The RLC UM Low Latency implementation is optimized for low-latency applications where reliability is not the primary concern. It doesn't perform retransmissions but still handles segmentation, reassembly, and reordering.

### State Variables

RLC UM maintains fewer state variables, focused primarily on the receiving side:

```mermaid
graph LR
    subgraph "Transmitter State Variables"
        SN["m_sequenceNumber: Sequence Number"]
    end
    
    subgraph "Receiver State Variables"
        VR_UR["VR(UR): Reordering state variable"]
        VR_UX["VR(UX): Reordering timer state"]
        VR_UH["VR(UH): Highest received state"]
    end
```

Sources:
- [src/lte/model/lte-rlc-um-lowlat.h:103-107]()

### RLC UM Buffers

RLC UM maintains simpler buffer structures:

```mermaid
graph TD
    subgraph "Transmitting Side"
        TxBuffer["m_txBuffer: Transmission Buffer"]
    end
    
    subgraph "Receiving Side"
        RxBuffer["m_rxBuffer: Reception Buffer"]
        ReasBuffer["m_reasBuffer: Reassembling Buffer"]
        SDUsBuffer["m_sdusBuffer: List of SDUs in a packet"]
    end
```

Sources:
- [src/lte/model/lte-rlc-um-lowlat.h:94-98]()

### RLC UM PDU Format

```mermaid
classDiagram
    class UMPDU {
        FI: 2 bits (Framing Info)
        E: 1 bit (Extension Bit)
        SN: 10 bits (Sequence Number)
        LI: Variable (Length Indicators)
        Data: Variable
    }
```

### Key Processing Flows

The main processing flows in RLC UM include:

1. **Transmission of PDCP PDUs:**
   - Similar to AM but without retransmission buffers
   - Simplified buffer management

2. **Transmission Opportunity:**
   - Only new transmissions, no retransmissions
   - Segmentation and concatenation as needed

3. **Reception Processing:**
   - Reordering but no request for retransmissions
   - Out-of-sequence delivery possible
   - Uses timer-based mechanism for handling losses

Sources:
- [src/lte/model/lte-rlc-um-lowlat.cc:123-173]()
- [src/lte/model/lte-rlc-um-lowlat.cc:187-467]()
- [src/lte/model/lte-rlc-um-lowlat.cc:482-1146]()

### Optimizations for Low Latency

The UM implementation includes optimizations for low latency applications:

1. **Arrival Rate Tracking:**
   - Tracks packet arrival times and sizes
   - Estimates application data rate
   - Used for more efficient buffer status reporting

2. **Simplified Processing:**
   - Fewer timers and state variables
   - Streamlined reordering process

Sources:
- [src/lte/model/lte-rlc-um-lowlat.cc:145-157]()
- [src/lte/model/lte-rlc-um-lowlat.h:139-150]()

## Buffer Status Reporting

Both RLC AM and UM report buffer status to the MAC layer to facilitate scheduling decisions:

```mermaid
sequenceDiagram
    participant PDCP as PDCP Layer
    participant RLC as RLC Layer
    participant MAC as MAC Layer
    
    PDCP->>RLC: DoTransmitPdcpPdu(packet)
    Note over RLC: Store packet in buffer
    RLC->>MAC: ReportBufferStatus()
    Note over MAC: Schedule transmission
    MAC->>RLC: DoNotifyTxOpportunity()
    Note over RLC: Create RLC PDU
    RLC->>MAC: TransmitPdu()
```

Key elements reported in buffer status:
- Queue size (bytes in buffer)
- Head-of-line delay
- Individual packet sizes (for more intelligent scheduling)
- Arrival rate (in UM Low Latency)

Sources:
- [src/lte/model/lte-rlc-am.cc:298-301]()
- [src/lte/model/lte-rlc-um-lowlat.cc:168-172]()
- [src/lte/model/lte-rlc-um-lowlat.cc:1206-1250]()

## Multi-Connectivity Support

The RLC implementation includes support for dual connectivity and carrier aggregation:

```mermaid
graph TD
    subgraph "LTE"
        LTE_PDCP["LTE PDCP"]
        LTE_RLC["LTE RLC"]
    end
    
    subgraph "mmWave"
        MMW_RLC["mmWave RLC"]
    end
    
    X2["X2 Interface"]
    
    LTE_PDCP <---> LTE_RLC
    LTE_PDCP <---> X2
    X2 <---> MMW_RLC
    
    class MMW_RLC,LTE_RLC,LTE_PDCP,X2 node;
```

Key features:
- Secondary cell group (SCG) split bearer support
- X2 interface integration for data forwarding
- Dual connectivity handover procedures

Sources:
- [src/lte/model/lte-rlc-am.cc:304-311]()
- [src/lte/model/lte-rlc-um-lowlat.cc:176-180]()
- [src/lte/model/lte-rlc-um-lowlat.cc:1309-1320]()

## Implementation Classes

The key classes implementing the RLC layer functionality are:

| Class | Description | Source File |
|-------|-------------|-------------|
| `LteRlc` | Base class for RLC implementations | lte-rlc.h |
| `LteRlcAm` | RLC Acknowledged Mode implementation | lte-rlc-am.h |
| `LteRlcUmLowLat` | RLC Unacknowledged Mode implementation optimized for low latency | lte-rlc-um-lowlat.h |
| `LteRlcAmHeader` | Header format for RLC AM PDUs | lte-rlc-am-header.cc |
| `LteRlcHeader` | Header format for RLC UM PDUs | lte-rlc-header.h |
| `LteRlcSduStatusTag` | Tag for tracking SDU segmentation status | (referenced in code) |

Sources:
- [src/lte/model/lte-rlc-am.h:48-49]()
- [src/lte/model/lte-rlc-um-lowlat.h:45-46]()
- [src/lte/model/lte-rlc-am-header.cc:32-33]()

## Configuration Parameters

The RLC implementations offer several configuration parameters:

### RLC AM Parameters

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| PollRetransmitTimer | Value of t-PollRetransmit timer | 20 ms |
| ReorderingTimer | Value of t-Reordering timer | 10 ms |
| StatusProhibitTimer | Value of t-StatusProhibit timer | 10 ms |
| ReportBufferStatusTimer | Period for buffer status reporting | 20 ms |
| MaxTxBufferSize | Maximum size of transmission buffer | 1024 KB |
| EnableAQM | Enable active queue management | false |

### RLC UM Parameters

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| MaxTxBufferSize | Maximum size of transmission buffer | 10 KB |
| ReportBufferStatusTimer | Period for buffer status reporting | 20 ms |
| ReorderingTimeExpires | Time to wait for out-of-order PDUs | 100 ms |
| SendBsrWhenPacketTx | Send buffer status after packet transmission | false |

Sources:
- [src/lte/model/lte-rlc-am.h:149-197]()
- [src/lte/model/lte-rlc-um-lowlat.h:77-104]()

---

