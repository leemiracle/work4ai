<!-- source: DeepWiki mcp.deepwiki.com · repo inet-framework/inet · extra page Low-Power Wireless MAC Protocols · fetched 2026-11-22 -->

# Low-Power Wireless MAC Protocols

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/inet/linklayer/acking/AckingMac.cc](src/inet/linklayer/acking/AckingMac.cc)
- [src/inet/linklayer/acking/AckingMac.h](src/inet/linklayer/acking/AckingMac.h)
- [src/inet/linklayer/base/MacProtocolBase.cc](src/inet/linklayer/base/MacProtocolBase.cc)
- [src/inet/linklayer/base/MacProtocolBase.h](src/inet/linklayer/base/MacProtocolBase.h)
- [src/inet/linklayer/bmac/BMac.cc](src/inet/linklayer/bmac/BMac.cc)
- [src/inet/linklayer/bmac/BMac.h](src/inet/linklayer/bmac/BMac.h)
- [src/inet/linklayer/bmac/BMac.ned](src/inet/linklayer/bmac/BMac.ned)
- [src/inet/linklayer/csmaca/CsmaCaMac.cc](src/inet/linklayer/csmaca/CsmaCaMac.cc)
- [src/inet/linklayer/csmaca/CsmaCaMac.h](src/inet/linklayer/csmaca/CsmaCaMac.h)
- [src/inet/linklayer/csmaca/CsmaCaMac.ned](src/inet/linklayer/csmaca/CsmaCaMac.ned)
- [src/inet/linklayer/ieee80211/mac/Ieee80211Mac.cc](src/inet/linklayer/ieee80211/mac/Ieee80211Mac.cc)
- [src/inet/linklayer/ieee80211/mac/Ieee80211Mac.h](src/inet/linklayer/ieee80211/mac/Ieee80211Mac.h)
- [src/inet/linklayer/ieee802154/Ieee802154Mac.cc](src/inet/linklayer/ieee802154/Ieee802154Mac.cc)
- [src/inet/linklayer/ieee802154/Ieee802154Mac.h](src/inet/linklayer/ieee802154/Ieee802154Mac.h)
- [src/inet/linklayer/ieee802154/Ieee802154Mac.ned](src/inet/linklayer/ieee802154/Ieee802154Mac.ned)
- [src/inet/linklayer/lmac/LMac.cc](src/inet/linklayer/lmac/LMac.cc)
- [src/inet/linklayer/lmac/LMac.h](src/inet/linklayer/lmac/LMac.h)
- [src/inet/linklayer/lmac/LMac.ned](src/inet/linklayer/lmac/LMac.ned)
- [src/inet/linklayer/loopback/Loopback.cc](src/inet/linklayer/loopback/Loopback.cc)
- [src/inet/linklayer/loopback/Loopback.h](src/inet/linklayer/loopback/Loopback.h)
- [src/inet/linklayer/ppp/Ppp.cc](src/inet/linklayer/ppp/Ppp.cc)
- [src/inet/linklayer/ppp/Ppp.h](src/inet/linklayer/ppp/Ppp.h)
- [src/inet/linklayer/ppp/Ppp.ned](src/inet/linklayer/ppp/Ppp.ned)
- [src/inet/linklayer/shortcut/ShortcutMac.cc](src/inet/linklayer/shortcut/ShortcutMac.cc)
- [src/inet/linklayer/shortcut/ShortcutMac.h](src/inet/linklayer/shortcut/ShortcutMac.h)
- [src/inet/linklayer/shortcut/ShortcutMac.ned](src/inet/linklayer/shortcut/ShortcutMac.ned)
- [src/inet/linklayer/tun/Tun.cc](src/inet/linklayer/tun/Tun.cc)
- [src/inet/linklayer/tun/Tun.h](src/inet/linklayer/tun/Tun.h)
- [src/inet/linklayer/xmac/XMac.cc](src/inet/linklayer/xmac/XMac.cc)
- [src/inet/linklayer/xmac/XMac.h](src/inet/linklayer/xmac/XMac.h)
- [src/inet/linklayer/xmac/XMac.ned](src/inet/linklayer/xmac/XMac.ned)
- [src/inet/linklayer/xmac/XMacHeader.msg](src/inet/linklayer/xmac/XMacHeader.msg)

</details>



This page documents the implementation of energy-efficient MAC protocols designed for battery-constrained wireless sensor networks and low-power wireless devices. These protocols implement duty-cycling, preamble sampling, and TDMA scheduling techniques to minimize radio-on time and conserve energy.

For standard high-throughput wireless MAC protocols like IEEE 802.11, see [IEEE 802.11 MAC Implementation](#2.1.1). For wired MAC protocols, see [Ethernet and Standard MAC Protocols](#2.1.2).

## Overview

The INET framework provides five low-power wireless MAC protocol implementations, each optimizing energy consumption through different strategies:

| Protocol | Type | Key Technique | Main Class | Header File |
|----------|------|---------------|------------|-------------|
| X-MAC | Asynchronous | Preamble sampling with strobed preambles | `XMac` | `XMacHeader_m.h` |
| B-MAC | Asynchronous | Low-power listening (LPL) | `BMac` | `BMacHeader_m.h` |
| L-MAC | Synchronous | TDMA with slot ownership | `LMac` | `LMacHeader_m.h` |
| IEEE 802.15.4 | Hybrid | CSMA/CA with optional beaconing | `Ieee802154Mac` | `Ieee802154MacHeader_m.h` |
| Generic CSMA/CA | Synchronous | FSM-based CSMA with ACKs | `CsmaCaMac` | `CsmaCaMacHeader_m.h` |

All protocols extend `MacProtocolBase` [src/inet/linklayer/base/MacProtocolBase.h:19]() and implement the `IMacProtocol` interface, providing consistent integration with the INET network stack.

**Sources:** [src/inet/linklayer/xmac/XMac.h:1-242](), [src/inet/linklayer/bmac/BMac.h:1-190](), [src/inet/linklayer/lmac/LMac.h:1-240](), [src/inet/linklayer/ieee802154/Ieee802154Mac.h:1-295](), [src/inet/linklayer/csmaca/CsmaCaMac.h:1-200]()

## Class Hierarchy and Architecture

```mermaid
classDiagram
    LayeredProtocolBase <|-- MacProtocolBase
    MacProtocolBase <|-- XMac
    MacProtocolBase <|-- BMac
    MacProtocolBase <|-- LMac
    MacProtocolBase <|-- Ieee802154Mac
    MacProtocolBase <|-- CsmaCaMac
    
    IMacProtocol <|.. XMac
    IMacProtocol <|.. BMac
    IMacProtocol <|.. LMac
    IMacProtocol <|.. Ieee802154Mac
    IMacProtocol <|.. CsmaCaMac
    
    IActivePacketSink <|.. XMac
    IActivePacketSink <|.. BMac
    IActivePacketSink <|.. LMac
    IActivePacketSink <|.. Ieee802154Mac
    IActivePacketSink <|.. CsmaCaMac
    
    class MacProtocolBase {
        #NetworkInterface networkInterface
        #IPacketQueue txQueue
        #Packet currentTxFrame
        #int upperLayerInGateId
        #int lowerLayerInGateId
        +configureNetworkInterface()
        +handleUpperPacket()
        +handleLowerPacket()
        +deleteCurrentTxFrame()
    }
    
    class XMac {
        -States macState
        -double slotDuration
        -double checkInterval
        -bool useMacAcks
        -cMessage wakeup
        -cMessage send_preamble
        -cMessage data_tx_over
        +handleSelfMessage()
        +sendPreamble()
        +sendDataPacket()
    }
    
    class BMac {
        -States macState
        -double slotDuration
        -double checkInterval
        -bool useMacAcks
        -cMessage wakeup
        -cMessage send_preamble
        -cMessage cca_timeout
        +handleSelfMessage()
        +sendPreamble()
        +sendMacAck()
    }
    
    class LMac {
        -int mySlot
        -int currSlot
        -int numSlots
        -MacAddress occSlotsDirect[]
        -MacAddress occSlotsAway[]
        -double slotDuration
        -double controlDuration
        +findNewSlot()
        +sendControl()
    }
    
    class Ieee802154Mac {
        -t_mac_states macState
        -int macMaxCSMABackoffs
        -int macMaxFrameRetries
        -BackoffMethod backoffMethod
        -cMessage backoffTimer
        -cMessage ccaTimer
        +scheduleBackoff()
        +executeMac()
    }
    
    class CsmaCaMac {
        -State fsm_state
        -simtime_t backoffPeriod
        -int retryCounter
        -cMessage endSifs
        -cMessage endDifs
        -cMessage endBackoff
        +handleWithFsm()
        +generateBackoffPeriod()
    }
```

**MacProtocolBase Common Functionality:**

All low-power MAC protocols inherit core functionality from `MacProtocolBase` [src/inet/linklayer/base/MacProtocolBase.h:19-86]():

- **Network interface registration**: [src/inet/linklayer/base/MacProtocolBase.cc:54-59]()
- **Packet queue management**: `txQueue` provides buffering for upper layer packets [src/inet/linklayer/base/MacProtocolBase.cc:159-170]()
- **Frame lifecycle management**: `currentTxFrame`, `deleteCurrentTxFrame()`, `dropCurrentTxFrame()` [src/inet/linklayer/base/MacProtocolBase.cc:95-106]()
- **Layer communication**: `sendUp()`, `sendDown()` methods [src/inet/linklayer/base/MacProtocolBase.cc:61-73]()
- **Lifecycle operations**: Start/stop/crash handling [src/inet/linklayer/base/MacProtocolBase.cc:126-151]()

**Sources:** [src/inet/linklayer/base/MacProtocolBase.h:19-86](), [src/inet/linklayer/base/MacProtocolBase.cc:1-187]()

## X-MAC: Preamble Sampling Protocol

```mermaid
stateDiagram-v2
    [*] --> INIT
    INIT --> SLEEP: XMAC_START_XMAC
    
    SLEEP --> CCA: XMAC_WAKE_UP
    
    CCA --> SEND_PREAMBLE: XMAC_CCA_TIMEOUT<br/>[!txQueue.isEmpty()]
    CCA --> SLEEP: XMAC_CCA_TIMEOUT<br/>[txQueue.isEmpty()]
    CCA --> SEND_ACK: XMAC_PREAMBLE<br/>[for me]
    CCA --> SLEEP: XMAC_PREAMBLE<br/>[not for me]
    CCA --> WAIT_DATA: XMAC_DATA
    
    SEND_PREAMBLE --> SEND_PREAMBLE: SWITCH_PREAMBLE_PHASE<br/>[radio switching]
    SEND_PREAMBLE --> SEND_DATA: XMAC_ACK<br/>[ACK received]
    SEND_PREAMBLE --> SEND_DATA: XMAC_STOP_PREAMBLES<br/>[timeout]
    
    SEND_DATA --> WAIT_TX_DATA_OVER: XMAC_SWITCHING_FINISHED
    
    WAIT_TX_DATA_OVER --> SLEEP: XMAC_DATA_TX_OVER
    
    SEND_ACK --> WAIT_ACK_TX: DELAY_FOR_ACK_WITHIN_REMOTE_RX
    
    WAIT_ACK_TX --> WAIT_DATA: XMAC_ACK_TX_OVER
    
    WAIT_DATA --> SLEEP: XMAC_DATA<br/>[received & processed]
    WAIT_DATA --> SLEEP: XMAC_DATA_TIMEOUT
```

X-MAC implements an energy-efficient preamble sampling technique where transmitters send **strobed short preambles** instead of one long preamble. This allows receivers to acknowledge after detecting the first preamble, terminating the preamble sequence early and saving energy.

**Key Implementation Details:**

The X-MAC state machine is implemented in `handleStateEvent()` [src/inet/linklayer/xmac/XMac.cc:200-531](). The protocol operates with these key states:

- **SLEEP** (macState=1): Radio in sleep mode, wakes periodically [src/inet/linklayer/xmac/XMac.cc:218-243]()
- **CCA** (macState=2): Clear Channel Assessment, checks for ongoing transmissions [src/inet/linklayer/xmac/XMac.cc:244-326]()
- **SEND_PREAMBLE** (macState=3): Transmits strobed preambles with gaps for ACK reception [src/inet/linklayer/xmac/XMac.cc:328-393]()
- **SEND_DATA** (macState=5): Sends actual data packet after preambles [src/inet/linklayer/xmac/XMac.cc:395-416]()
- **WAIT_DATA** (macState=4): Receiver waits for data after detecting preamble [src/inet/linklayer/xmac/XMac.cc:442-499]()
- **SEND_ACK** (macState=8): Transmits acknowledgment to sender [src/inet/linklayer/xmac/XMac.cc:501-512]()

**Preamble Transmission Strategy:**

X-MAC sends preambles in a **strobed pattern** with the destination address embedded [src/inet/linklayer/xmac/XMac.cc:159-172]():

```
[Preamble] -> [Gap for ACK] -> [Preamble] -> [Gap] -> ... -> [Data]
```

The preamble phase alternates between transmit and receive modes:
- **TX phase**: 0.5 × checkInterval = 5ms [src/inet/linklayer/xmac/XMac.cc:335]()
- **RX phase**: 1.0 × checkInterval = 10ms [src/inet/linklayer/xmac/XMac.cc:344]()

This continues for `slotDuration` or until an ACK is received [src/inet/linklayer/xmac/XMac.cc:252]().

**Configuration Parameters:**

| Parameter | Default | Purpose | NED Location |
|-----------|---------|---------|--------------|
| `slotDuration` | 1s | Wake-up period | [src/inet/linklayer/xmac/XMac.ned:32]() |
| `checkInterval` | 0.01s | CCA duration | [src/inet/linklayer/xmac/XMac.ned:35]() |
| `bitrate` | 19200 bps | Transmission rate | [src/inet/linklayer/xmac/XMac.ned:42]() |
| `useMACAcks` | false | Enable ACK mechanism | [src/inet/linklayer/xmac/XMac.ned:48]() |
| `maxTxAttempts` | 2 | Retry limit | [src/inet/linklayer/xmac/XMac.ned:62]() |

**Sources:** [src/inet/linklayer/xmac/XMac.cc:1-730](), [src/inet/linklayer/xmac/XMac.h:29-242](), [src/inet/linklayer/xmac/XMac.ned:1-70]()

## B-MAC: Berkeley MAC (Low-Power Listening)

```mermaid
stateDiagram-v2
    [*] --> INIT
    INIT --> SLEEP: BMAC_START_BMAC
    
    SLEEP --> CCA: BMAC_WAKE_UP
    
    CCA --> SEND_PREAMBLE: BMAC_CCA_TIMEOUT<br/>[!txQueue.isEmpty()]
    CCA --> SLEEP: BMAC_CCA_TIMEOUT<br/>[txQueue.isEmpty()]
    CCA --> WAIT_DATA: BMAC_PREAMBLE
    CCA --> WAIT_DATA: BMAC_DATA
    
    SEND_PREAMBLE --> SEND_PREAMBLE: BMAC_SEND_PREAMBLE
    SEND_PREAMBLE --> SEND_DATA: BMAC_STOP_PREAMBLES
    
    SEND_DATA --> WAIT_TX_DATA_OVER: BMAC_SEND_PREAMBLE/RESEND_DATA
    
    WAIT_TX_DATA_OVER --> WAIT_ACK: BMAC_DATA_TX_OVER<br/>[useMACAcks && unicast]
    WAIT_TX_DATA_OVER --> SLEEP: BMAC_DATA_TX_OVER<br/>[!useMACAcks or broadcast]
    
    WAIT_ACK --> SLEEP: BMAC_ACK<br/>[correct ACK]
    WAIT_ACK --> SEND_PREAMBLE: BMAC_ACK_TIMEOUT<br/>[retry < maxTxAttempts]
    WAIT_ACK --> SLEEP: BMAC_ACK_TIMEOUT<br/>[retry >= maxTxAttempts]
    
    WAIT_DATA --> SEND_ACK: BMAC_DATA<br/>[useMACAcks && for me]
    WAIT_DATA --> SLEEP: BMAC_DATA<br/>[!useMACAcks or broadcast]
    WAIT_DATA --> SLEEP: BMAC_DATA_TIMEOUT
    
    SEND_ACK --> WAIT_ACK_TX: BMAC_SEND_ACK
    
    WAIT_ACK_TX --> SLEEP: BMAC_ACK_TX_OVER
```

B-MAC (Berkeley MAC) is a **Low-Power Listening (LPL)** protocol where nodes sleep most of the time and periodically wake up to check for channel activity. Senders transmit a **long preamble** (at least `slotDuration`) to ensure the receiver detects it during its wake-up check.

**Key Differences from X-MAC:**

Unlike X-MAC's strobed preambles, B-MAC sends **continuous preambles** without embedded addressing [src/inet/linklayer/bmac/BMac.cc:158-172]():

```cpp
void BMac::sendPreamble()
{
    auto preamble = makeShared<BMacControlFrame>();
    preamble->setSrcAddr(networkInterface->getMacAddress());
    preamble->setDestAddr(MacAddress::BROADCAST_ADDRESS);  // Broadcast!
    preamble->setChunkLength(ctrlFrameLength);
    preamble->setType(BMAC_PREAMBLE);
    // ...
}
```

**State Machine Implementation:**

The B-MAC FSM is implemented in `handleSelfMessage()` [src/inet/linklayer/bmac/BMac.cc:207-531](). Key differences from X-MAC:

- **Continuous preambles**: Scheduled every `0.5f * checkInterval` [src/inet/linklayer/bmac/BMac.cc:291]()
- **Full slot duration**: Preambles continue for entire `slotDuration` [src/inet/linklayer/bmac/BMac.cc:239]()
- **No early termination**: Receiver cannot stop preambles (no ACK during preamble phase)
- **Address check on data**: Destination filtering happens when data arrives [src/inet/linklayer/bmac/BMac.cc:425]()

**Duty Cycle Calculation:**

The duty cycle is determined by the ratio of `checkInterval` to `slotDuration`:

```
Duty Cycle = checkInterval / slotDuration
           = 0.01s / 0.1s = 10% (default)
```

Wake-up scheduling uses random jitter to avoid synchronization [src/inet/linklayer/bmac/BMac.cc:215]():

```cpp
scheduleAfter(dblrand() * slotDuration, wakeup);
```

**Configuration Parameters:**

| Parameter | Default | Purpose | NED Location |
|-----------|---------|---------|--------------|
| `slotDuration` | 0.1s | Sleep period (shorter than X-MAC) | [src/inet/linklayer/bmac/BMac.ned:28]() |
| `checkInterval` | 0.01s | CCA duration | [src/inet/linklayer/bmac/BMac.ned:35]() |
| `bitrate` | 19200 bps | Transmission rate | [src/inet/linklayer/bmac/BMac.ned:42]() |
| `useMACAcks` | false | Enable ACK mechanism | [src/inet/linklayer/bmac/BMac.ned:45]() |
| `maxTxAttempts` | 2 | Retry limit | [src/inet/linklayer/bmac/BMac.ned:49]() |

**Statistics Tracking:**

B-MAC tracks detailed energy-related statistics [src/inet/linklayer/bmac/BMac.cc:112-125]():

- `nbTxPreambles`, `nbRxPreambles`: Preamble overhead
- `nbTxDataPackets`, `nbRxDataPackets`: Data transfer
- `nbMissedAcks`, `nbRecvdAcks`: ACK reliability
- `nbDroppedDataPackets`: Failed transmissions

**Sources:** [src/inet/linklayer/bmac/BMac.cc:1-731](), [src/inet/linklayer/bmac/BMac.h:1-190](), [src/inet/linklayer/bmac/BMac.ned:1-63]()

## L-MAC: TDMA-based Lightweight MAC

```mermaid
stateDiagram-v2
    [*] --> INIT
    INIT --> SLEEP: LMAC_START_LMAC<br/>[pick random slot]
    
    SLEEP --> CCA: LMAC_WAKEUP<br/>[mySlot == currSlot]
    SLEEP --> WAIT_CONTROL: LMAC_WAKEUP<br/>[mySlot != currSlot]
    SLEEP --> SLEEP: LMAC_SETUP_PHASE_END
    
    CCA --> SEND_CONTROL: LMAC_CHECK_CHANNEL<br/>[channel free]
    CCA --> SLEEP: LMAC_CONTROL<br/>[collision detected]
    CCA --> WAIT_DATA: LMAC_CONTROL<br/>[for me]
    CCA --> SLEEP: LMAC_CONTROL<br/>[not for me]
    
    SEND_CONTROL --> SEND_DATA: switching_done<br/>[!txQueue.isEmpty()]
    SEND_CONTROL --> SLEEP: switching_done<br/>[txQueue.isEmpty()]
    
    SEND_DATA --> SLEEP: data_sent
    
    WAIT_CONTROL --> WAIT_DATA: LMAC_CONTROL<br/>[for me]
    WAIT_CONTROL --> SLEEP: LMAC_CONTROL<br/>[not for me]
    WAIT_CONTROL --> SLEEP: LMAC_TIMEOUT
    
    WAIT_DATA --> SLEEP: LMAC_DATA<br/>[received]
    WAIT_DATA --> SLEEP: data_timeout
```

L-MAC is a **TDMA-based** protocol where each node owns a unique time slot. Unlike asynchronous protocols (X-MAC, B-MAC), L-MAC requires slot synchronization but avoids collisions and provides bounded latency.

**Slot Ownership and Assignment:**

Each node selects and claims a time slot during a setup phase [src/inet/linklayer/lmac/LMac.cc:141-165]():

1. **Setup Phase**: First 5 full frames, nodes wake every `controlDuration` [src/inet/linklayer/lmac/LMac.cc:141]()
2. **Slot Selection**: Nodes pick slots based on ID modulo available slots [src/inet/linklayer/lmac/LMac.cc:153-156]():
   ```cpp
   if (myId >= reservedMobileSlots)
       mySlot = ((int)FindModule<>::findHost(this)->getId()) % (numSlots - reservedMobileSlots);
   else
       mySlot = myId;
   ```
3. **Collision Detection**: Nodes listen during their slot; if they hear another transmission, they select a new slot [src/inet/linklayer/lmac/LMac.cc:252-256]()

**Slot Occupancy Tracking:**

L-MAC maintains two slot occupancy arrays [src/inet/linklayer/lmac/LMac.h:150-151]():

- `occSlotsDirect[numSlots]`: Directly heard slot owners
- `occSlotsAway[numSlots]`: Slot owners learned from control packets

Control packets include the entire slot occupancy table, enabling **two-hop slot collision avoidance** [src/inet/linklayer/lmac/LMac.cc:335-339]().

**Control Packet Structure:**

```mermaid
graph LR
    A["LMacControlFrame"] --> B["srcAddr<br/>(sender)"]
    A --> C["destAddr<br/>(receiver)"]
    A --> D["mySlot<br/>(owned slot)"]
    A --> E["occupiedSlots[]<br/>(all N slots)"]
```

**Slot Timing:**

The frame structure divides time into fixed slots [src/inet/linklayer/lmac/LMac.cc:55-56]():

```
Frame = numSlots × slotDuration
Slot  = controlDuration + dataDuration
```

Where `controlDuration` is calculated as [src/inet/linklayer/lmac/LMac.cc:55]():
```cpp
controlDuration = (double)(headerLength.get<b>() + numSlots + 16) / (double)bitrate;
```

**Configuration Parameters:**

| Parameter | Default | Purpose | NED Location |
|-----------|---------|---------|--------------|
| `numSlots` | 8 | Total slots per frame | [src/inet/linklayer/lmac/LMac.ned:35]() |
| `slotDuration` | 1s | Duration of each slot | [src/inet/linklayer/lmac/LMac.ned:30]() |
| `reservedMobileSlots` | 2 | Slots reserved for mobile nodes | [src/inet/linklayer/lmac/LMac.ned:38]() |
| `bitrate` | 19200 bps | Transmission rate | [src/inet/linklayer/lmac/LMac.ned:42]() |
| `headerLength` | 80b | MAC header size | [src/inet/linklayer/lmac/LMac.ned:46]() |

**Slot Change Tracking:**

L-MAC records slot changes for analysis [src/inet/linklayer/lmac/LMac.cc:52]():
```cpp
slotChange = new cOutVector("slotChange");
```

This vector tracks when nodes change slots due to collisions, useful for studying network convergence.

**Sources:** [src/inet/linklayer/lmac/LMac.cc:1-730](), [src/inet/linklayer/lmac/LMac.h:1-240](), [src/inet/linklayer/lmac/LMac.ned:1-56]()

## IEEE 802.15.4 MAC

```mermaid
stateDiagram-v2
    [*] --> IDLE_1
    
    IDLE_1 --> BACKOFF_2: EV_SEND_REQUEST
    IDLE_1 --> WAITSIFS_6: EV_FRAME_RECEIVED<br/>[useMACAcks]
    IDLE_1 --> IDLE_1: EV_BROADCAST_RECEIVED
    
    BACKOFF_2 --> CCA_3: EV_TIMER_BACKOFF
    BACKOFF_2 --> WAITSIFS_6: EV_FRAME_RECEIVED<br/>[useMACAcks]
    
    CCA_3 --> TRANSMITFRAME_4: EV_TIMER_CCA<br/>[channel idle]
    CCA_3 --> BACKOFF_2: EV_TIMER_CCA<br/>[channel busy && NB<=macMaxCSMABackoffs]
    CCA_3 --> IDLE_1: EV_TIMER_CCA<br/>[channel busy && NB>macMaxCSMABackoffs]
    CCA_3 --> WAITSIFS_6: EV_FRAME_RECEIVED
    
    TRANSMITFRAME_4 --> WAITACK_5: EV_FRAME_TRANSMITTED<br/>[unicast && useMACAcks]
    TRANSMITFRAME_4 --> IDLE_1: EV_FRAME_TRANSMITTED<br/>[broadcast or !useMACAcks]
    
    WAITACK_5 --> IDLE_1: EV_ACK_RECEIVED
    WAITACK_5 --> BACKOFF_2: EV_ACK_TIMEOUT<br/>[txAttempts < macMaxFrameRetries]
    WAITACK_5 --> IDLE_1: EV_ACK_TIMEOUT<br/>[txAttempts >= macMaxFrameRetries]
    
    WAITSIFS_6 --> TRANSMITACK_7: EV_TIMER_SIFS
    
    TRANSMITACK_7 --> IDLE_1: EV_FRAME_TRANSMITTED
```

IEEE 802.15.4 is the standard MAC protocol for **Wireless Personal Area Networks (WPANs)** and forms the basis for ZigBee, 6LoWPAN, and Thread. It implements **CSMA/CA** with optional acknowledgments and supports both beacon-enabled and non-beacon modes.

**Finite State Machine:**

The protocol uses a multi-state FSM [src/inet/linklayer/ieee802154/Ieee802154Mac.cc:610-651](). The `executeMac()` function dispatches events to state-specific handlers:

- `updateStatusIdle()` [src/inet/linklayer/ieee802154/Ieee802154Mac.cc:218-267]()
- `updateStatusBackoff()` [src/inet/linklayer/ieee802154/Ieee802154Mac.cc:269-333]()
- `updateStatusCCA()` [src/inet/linklayer/ieee802154/Ieee802154Mac.cc:341-448]()
- `updateStatusTransmitFrame()` [src/inet/linklayer/ieee802154/Ieee802154Mac.cc:450-486]()
- `updateStatusWaitAck()` [src/inet/linklayer/ieee802154/Ieee802154Mac.cc:488-525]()
- `updateStatusSIFS()` [src/inet/linklayer/ieee802154/Ieee802154Mac.cc:549-584]()
- `updateStatusTransmitAck()` [src/inet/linklayer/ieee802154/Ieee802154Mac.cc:586-600]()

**Backoff Algorithm:**

IEEE 802.15.4 supports three backoff methods [src/inet/linklayer/ieee802154/Ieee802154Mac.cc:75-94]():

1. **Exponential** (default): Binary exponential backoff as per IEEE 802.15.4 standard
2. **Linear**: Linear increase in contention window
3. **Constant**: Fixed contention window

**Exponential Backoff Implementation:**

```cpp
simtime_t Ieee802154Mac::scheduleBackoff()
{
    switch (backoffMethod) {
        case EXPONENTIAL: {
            int BE = std::min(macMinBE + NB, macMaxBE);
            int v = (1 << BE) - 1;  // 2^BE - 1
            int r = intuniform(0, v, 0);
            backoffTime = r * aUnitBackoffPeriod;
            // ...
        }
    }
}
```

Where:
- `NB`: Number of backoffs (increments on each busy CCA) [src/inet/linklayer/ieee802154/Ieee802154Mac.cc:366]()
- `BE`: Backoff Exponent, ranges from `macMinBE` to `macMaxBE`
- `aUnitBackoffPeriod`: Base backoff unit (typically 20 symbols = 320μs at 250kbps)

**CCA and Channel Access:**

The Clear Channel Assessment follows this sequence [src/inet/linklayer/ieee802154/Ieee802154Mac.cc:341-393]():

1. Wait for backoff timer expiration
2. Switch radio to RX mode and wait `rxSetupTime + ccaDetectionTime` [src/inet/linklayer/ieee802154/Ieee802154Mac.cc:700-704]()
3. Check `radio->getReceptionState() == IRadio::RECEPTION_STATE_IDLE` [src/inet/linklayer/ieee802154/Ieee802154Mac.cc:346]()
4. If idle: transmit; if busy: increment NB and retry or drop

**Sequence Number Management:**

For unicast frames with ACKs, the MAC maintains per-destination sequence numbers [src/inet/linklayer/ieee802154/Ieee802154Mac.cc:190-202]():

```cpp
if (useMACAcks) {
    if (!containsKey(SeqNrParent, dest)) {
        SeqNrParent[dest] = 1;
        macPkt->setSequenceId(0);
    }
    else {
        macPkt->setSequenceId(SeqNrParent[dest]);
        SeqNrParent[dest]++;
    }
}
```

This prevents duplicate detection issues when communicating with multiple neighbors.

**Configuration Parameters:**

| Parameter | Default | Purpose | Standard Reference |
|-----------|---------|---------|-------------------|
| `macMaxCSMABackoffs` | 5 | Max CCA attempts | IEEE 802.15.4-2006, §7.4.1 |
| `macMaxFrameRetries` | 3 | Max retransmissions | IEEE 802.15.4-2006, §7.4.2 |
| `macMinBE` | 3 | Min backoff exponent | IEEE 802.15.4-2006, §7.4.1 |
| `macMaxBE` | 5 | Max backoff exponent | IEEE 802.15.4-2006, §7.4.1 |
| `aUnitBackoffPeriod` | 0.00032s | Backoff unit (320μs) | 20 symbols @ 62.5 ksym/s |
| `macAckWaitDuration` | 0.00056s | ACK timeout | IEEE 802.15.4-2006, §7.4.2 |
| `useMACAcks` | true | Enable ACKs | - |

**Statistics Collection:**

The protocol records comprehensive statistics [src/inet/linklayer/ieee802154/Ieee802154Mac.cc:129-145]():

- Frame counters: `nbTxFrames`, `nbRxFrames`, `nbDroppedFrames`
- ACK tracking: `nbMissedAcks`, `nbRecvdAcks`, `nbTxAcks`
- Duplicate detection: `nbDuplicates`
- Backoff statistics: `nbBackoffs`, `backoffValues`, `meanBackoff`

**Sources:** [src/inet/linklayer/ieee802154/Ieee802154Mac.cc:1-1100](), [src/inet/linklayer/ieee802154/Ieee802154Mac.h:1-295](), [src/inet/linklayer/ieee802154/Ieee802154Mac.ned:1-180]()

## Generic CSMA/CA MAC

```mermaid
stateDiagram-v2
    [*] --> IDLE
    
    IDLE --> DEFER: upperMessage<br/>[!mediumFree]
    IDLE --> BACKOFF: upperMessage<br/>[mediumFree && !useAck]
    IDLE --> WAITDIFS: upperMessage<br/>[mediumFree && useAck]
    IDLE --> RECEIVE: mediumStateChange<br/>[isReceiving]
    
    DEFER --> BACKOFF: mediumStateChange<br/>[mediumFree && !useAck]
    DEFER --> WAITDIFS: mediumStateChange<br/>[mediumFree && useAck]
    DEFER --> RECEIVE: mediumStateChange<br/>[isReceiving]
    
    WAITDIFS --> BACKOFF: endDifs
    WAITDIFS --> RECEIVE: mediumStateChange<br/>[isReceiving]
    WAITDIFS --> DEFER: mediumStateChange<br/>[!mediumFree]
    
    BACKOFF --> TRANSMIT: endBackoff
    BACKOFF --> RECEIVE: mediumStateChange<br/>[isReceiving]
    BACKOFF --> DEFER: mediumStateChange<br/>[!mediumFree]
    
    TRANSMIT --> IDLE: endData<br/>[broadcast]
    TRANSMIT --> IDLE: endData<br/>[!useAck]
    TRANSMIT --> WAITACK: endData<br/>[unicast && useAck]
    
    WAITACK --> IDLE: ACK_received
    WAITACK --> IDLE: endAckTimeout<br/>[retryCounter >= retryLimit]
    WAITACK --> IDLE: endAckTimeout<br/>[retry]
    
    RECEIVE --> IDLE: frame_received<br/>[bitError]
    RECEIVE --> IDLE: ACK_received
    RECEIVE --> IDLE: broadcast_received
    RECEIVE --> IDLE: unicast_received<br/>[!useAck]
    RECEIVE --> WAITSIFS: unicast_received<br/>[useAck]
    RECEIVE --> IDLE: not_for_us
    
    WAITSIFS --> IDLE: endSifs
```

`CsmaCaMac` is a **generic CSMA/CA implementation** using a Finite State Machine (FSM) framework. It serves as a simplified, configurable MAC protocol for research and testing, approximating 802.11 DCF operation with appropriate parameter settings.

**FSM-Based Implementation:**

The protocol uses INET's `FSMA` (Finite State Machine Automaton) framework [src/inet/linklayer/csmaca/CsmaCaMac.cc:176-357]():

```cpp
void CsmaCaMac::handleWithFsm(cMessage *msg)
{
    Packet *frame = dynamic_cast<Packet *>(msg);
    { FSMA_Switch(fsm) {
        FSMA_State(IDLE) {
            FSMA_Event_Transition(Start-Backoff,
                isUpperMessage(msg) && isMediumFree() && !useAck,
                BACKOFF,
            );
            // ...
        }
        // ... more states
    } }
}
```

Each state defines **event-triggered transitions** with optional actions:
- `FSMA_Event_Transition(Name, Condition, NewState, Actions)`
- `FSMA_Enter(Action)`: Execute when entering state
- `FSMA_Delay_Action(Action)`: Execute after transition completes

**Inter-Frame Spacing:**

The protocol implements standard 802.11-like timing [src/inet/linklayer/csmaca/CsmaCaMac.cc:418-441]():

- **SIFS** (Short Inter-Frame Space): Mandatory gap before ACK [src/inet/linklayer/csmaca/CsmaCaMac.cc:419-423]()
- **DIFS** (DCF Inter-Frame Space): `DIFS = SIFS + 2 × slotTime` [src/inet/linklayer/csmaca/CsmaCaMac.cc:425-429]()

**Backoff Generation:**

Binary exponential backoff with configurable parameters [src/inet/linklayer/csmaca/CsmaCaMac.cc:459-473]():

```cpp
void CsmaCaMac::generateBackoffPeriod()
{
    ASSERT(0 <= retryCounter && retryCounter <= retryLimit);
    int cw;
    if (getCurrentTransmission()->peekAtFront<CsmaCaMacHeader>()->getReceiverAddress().isMulticast())
        cw = cwMulticast;
    else
        cw = std::min(cwMax, (cwMin + 1) * (1 << retryCounter) - 1);
    int slots = intrand(cw + 1);
    backoffPeriod = slots * slotTime;
}
```

Key features:
- Separate `cwMulticast` for broadcast/multicast frames
- Exponential doubling: `CW = (cwMin + 1) × 2^retryCounter - 1`
- Capped at `cwMax`

**Backoff Freeze/Resume:**

Unlike simple implementations, this MAC correctly **freezes backoff** when medium becomes busy [src/inet/linklayer/csmaca/CsmaCaMac.cc:475-481]():

```cpp
void CsmaCaMac::decreaseBackoffPeriod()
{
    simtime_t elapsedBackoffTime = simTime() - endBackoff->getSendingTime();
    backoffPeriod -= ((int)(elapsedBackoffTime / slotTime)) * slotTime;
    ASSERT(backoffPeriod >= 0);
}
```

This ensures fair channel access and matches 802.11 DCF behavior.

**Frame Check Sequence (FCS):**

The protocol supports three FCS modes [src/inet/linklayer/csmaca/CsmaCaMac.cc:389-393]():

```cpp
auto macTrailer = makeShared<CsmaCaMacTrailer>();
macTrailer->setFcsMode(fcsMode);
if (fcsMode == FCS_COMPUTED)
    macTrailer->setFcs(computeFcs(frame->peekAllAsBytes()));
```

- `FCS_DECLARED_CORRECT`: Assume correct
- `FCS_DECLARED_INCORRECT`: Assume incorrect
- `FCS_COMPUTED`: Calculate and verify Ethernet-style FCS [src/inet/linklayer/csmaca/CsmaCaMac.cc:617-625]()

**Configuration Parameters:**

| Parameter | Default | Purpose | Relation to 802.11 |
|-----------|---------|---------|-------------------|
| `bitrate` | - | Transmission rate | PHY rate |
| `headerLength` | - | MAC header size | 34 bytes for 802.11 |
| `ackLength` | - | ACK frame size | 14 bytes for 802.11 |
| `sifsTime` | - | Short IFS | 10μs (802.11a), 16μs (802.11b) |
| `difsTime` | - | DCF IFS | SIFS + 2 × slotTime |
| `slotTime` | - | Slot duration | 9μs (802.11a), 20μs (802.11b) |
| `cwMin` | - | Min contention window | 15 (802.11a/b) |
| `cwMax` | - | Max contention window | 1023 (802.11a/b) |
| `cwMulticast` | - | CW for multicast | Often = cwMin |
| `retryLimit` | - | Max retransmissions | 7 (short frames) |
| `useAck` | true | Enable ACK mechanism | - |

**Statistics:**

The protocol tracks [src/inet/linklayer/csmaca/CsmaCaMac.cc:118-128]():

- `numRetry`, `numSentWithoutRetry`, `numGivenUp`: Transmission attempts
- `numCollision`: Detected via bit errors
- `numSent`, `numReceived`: Successful transfers
- `numSentBroadcast`, `numReceivedBroadcast`: Multicast traffic

**Sources:** [src/inet/linklayer/csmaca/CsmaCaMac.cc:1-640](), [src/inet/linklayer/csmaca/CsmaCaMac.h:1-200](), [src/inet/linklayer/csmaca/CsmaCaMac.ned:1-110]()

## Radio Interface and Physical Layer Interaction

```mermaid
sequenceDiagram
    participant MAC as "MAC Protocol"
    participant Radio as "IRadio"
    participant Medium as "RadioMedium"
    
    Note over MAC: Initialize
    MAC->>Radio: setRadioMode(RADIO_MODE_RECEIVER)
    Radio->>MAC: radioModeChangedSignal
    
    Note over MAC: Transmission Sequence
    MAC->>MAC: handleUpperPacket()
    MAC->>Radio: setRadioMode(RADIO_MODE_TRANSMITTER)
    Radio->>MAC: radioModeChangedSignal
    MAC->>Radio: sendDown(packet)
    Radio->>Medium: startTransmission()
    Radio->>MAC: transmissionStateChangedSignal<br/>(TRANSMITTING)
    Medium-->>Radio: transmissionFinished
    Radio->>MAC: transmissionStateChangedSignal<br/>(IDLE)
    MAC->>Radio: setRadioMode(RADIO_MODE_RECEIVER)
    
    Note over MAC: Reception Sequence
    Medium->>Radio: startReception()
    Radio->>MAC: receptionStateChangedSignal<br/>(RECEIVING)
    Medium->>Radio: endReception()
    Radio->>MAC: receptionStateChangedSignal<br/>(IDLE)
    Radio->>MAC: handleLowerPacket()
    MAC->>MAC: processReceivedFrame()
```

All low-power MAC protocols interact with the physical layer through the `IRadio` interface [src/inet/physicallayer/wireless/common/contract/packetlevel/IRadio.h](). This abstraction enables:

- **Mode control**: SLEEP, RECEIVER, TRANSMITTER, TRANSCEIVER
- **State monitoring**: Via signal subscriptions
- **Power management**: Critical for energy efficiency

**Signal Subscriptions:**

MAC protocols subscribe to radio signals during initialization [src/inet/linklayer/xmac/XMac.cc:65-66]():

```cpp
radioModule->subscribe(IRadio::radioModeChangedSignal, this);
radioModule->subscribe(IRadio::transmissionStateChangedSignal, this);
```

**Radio Mode Transitions:**

Protocols explicitly control radio state to minimize energy [src/inet/linklayer/bmac/BMac.cc:213-214]():

```cpp
radio->setRadioMode(IRadio::RADIO_MODE_SLEEP);   // Conserve energy
radio->setRadioMode(IRadio::RADIO_MODE_RECEIVER); // Ready to receive
radio->setRadioMode(IRadio::RADIO_MODE_TRANSMITTER); // Ready to transmit
```

**Transmission State Handling:**

MAC protocols must react to transmission completion [src/inet/linklayer/xmac/XMac.cc:569-604]():

```cpp
void XMac::receiveSignal(cComponent *source, simsignal_t signalID, intval_t value, cObject *details)
{
    if (signalID == IRadio::transmissionStateChangedSignal) {
        IRadio::TransmissionState newRadioTransmissionState = (IRadio::TransmissionState)value;
        if (transmissionState == IRadio::TRANSMISSION_STATE_TRANSMITTING && 
            newRadioTransmissionState == IRadio::TRANSMISSION_STATE_IDLE) {
            // Transmission complete
            if (macState == WAIT_TX_DATA_OVER) {
                scheduleAfter(SIMTIME_ZERO, data_tx_over);
            }
            // ...
        }
    }
}
```

**Reception State for CCA:**

Clear Channel Assessment queries reception state [src/inet/linklayer/ieee802154/Ieee802154Mac.cc:346]():

```cpp
bool isIdle = radio->getReceptionState() == IRadio::RECEPTION_STATE_IDLE;
```

This check determines whether the medium is free for transmission.

**Sources:** [src/inet/linklayer/xmac/XMac.cc:569-604](), [src/inet/linklayer/bmac/BMac.cc:207-531](), [src/inet/linklayer/ieee802154/Ieee802154Mac.cc:341-393]()

## Packet Queue Integration

```mermaid
graph TD
    UpperLayer["Upper Layer<br/>(Network Layer)"] -->|push packet| PacketQueue["IPacketQueue<br/>(e.g., DropTailQueue)"]
    PacketQueue -->|canPullSomePacket?| MAC["MAC Protocol"]
    MAC -->|pullPacket| PacketQueue
    MAC -->|encapsulate| CurrentTxFrame["currentTxFrame"]
    CurrentTxFrame -->|sendDown| Radio["IRadio"]
    
    MAC -->|handleCanPullPacketChanged| PacketQueue
    PacketQueue -->|notifyCanPull| MAC
    
    style PacketQueue fill:#f9f9f9
    style MAC fill:#e8f4f8
```

Low-power MAC protocols implement `IActivePacketSink` to **pull packets** from an upper queue rather than accepting direct pushes. This provides:

- **Flow control**: MAC controls when to accept packets
- **Backpressure**: Queue can signal availability
- **Integration**: Works with INET queueing infrastructure

**Queue Reference Acquisition:**

During initialization, MACs obtain a queue reference [src/inet/linklayer/base/MacProtocolBase.cc:159-170]():

```cpp
queueing::IPacketQueue *MacProtocolBase::getQueue(cGate *gate) const
{
    for (auto g = gate->getPreviousGate(); g != nullptr; g = g->getPreviousGate()) {
        if (g->getType() == cGate::OUTPUT) {
            auto m = dynamic_cast<queueing::IPacketQueue *>(g->getOwnerModule());
            if (m)
                return m;
        }
    }
    throw cRuntimeError("Gate %s is not connected to queueing::IPacketQueue", ...);
}
```

**Packet Dequeue:**

MACs check availability and pull packets [src/inet/linklayer/base/MacProtocolBase.cc:172-184]():

```cpp
bool MacProtocolBase::canDequeuePacket() const
{
    return txQueue && txQueue->canPullSomePacket(gate(upperLayerInGateId)->getPathStartGate());
}

Packet *MacProtocolBase::dequeuePacket()
{
    Packet *packet = txQueue->dequeuePacket();
    take(packet);
    packet->setArrival(getId(), upperLayerInGateId, simTime());
    emit(packetReceivedFromUpperSignal, packet);
    return packet;
}
```

**Pull Notification:**

The queue notifies the MAC when packets become available [src/inet/linklayer/xmac/XMac.cc:711-720]():

```cpp
void XMac::handleCanPullPacketChanged(const cGate *gate)
{
    Enter_Method("handleCanPullPacketChanged");
    // Force wakeup now if sleeping and queue has packets
    if (gate->getId() == upperLayerInGateId && (macState == SLEEP) && 
        wakeup->isScheduled() && canDequeuePacket())
    {
        rescheduleAfter(dblrand() * 0.01f, wakeup);
    }
}
```

This mechanism allows **reactive transmission**: when a packet arrives and the MAC is sleeping, it can wake up early to minimize latency.

**Interface Methods:**

All low-power MACs implement these `IActivePacketSink` methods:

1. `getProvider(const cGate *gate)` - Returns the queue provider [src/inet/linklayer/xmac/XMac.cc:706-709]()
2. `handleCanPullPacketChanged(const cGate *gate)` - Queue state notification [src/inet/linklayer/xmac/XMac.cc:711-720]()
3. `handlePullPacketProcessed(...)` - Post-processing callback (often throws, not used) [src/inet/linklayer/xmac/XMac.cc:722-726]()

**Sources:** [src/inet/linklayer/base/MacProtocolBase.cc:159-184](), [src/inet/linklayer/xmac/XMac.cc:706-726](), [src/inet/linklayer/bmac/BMac.cc:732-764]()

## Encapsulation and Addressing

```mermaid
graph LR
    subgraph "Upper Layer Packet"
        A1["PacketProtocolTag<br/>(e.g., IPv4)"]
        A2["MacAddressReq<br/>(dest address)"]
        A3["Payload Data"]
    end
    
    subgraph "After Encapsulation"
        B1["MAC Header<br/>(src, dest, type)"]
        B2["Payload Data"]
        B3["MAC Trailer<br/>(optional)"]
        B4["PacketProtocolTag<br/>(MAC protocol)"]
        B5["MacAddressInd<br/>(src, dest)"]
    end
    
    A1 --> B1
    A2 --> B1
    A3 --> B2
    B1 --> B4
    B1 --> B5
```

**Encapsulation Process:**

Each protocol encapsulates upper layer packets with protocol-specific headers. Common pattern [src/inet/linklayer/xmac/XMac.cc:679-704]():

```cpp
void XMac::encapsulate(Packet *packet)
{
    auto pkt = makeShared<XMacDataFrameHeader>();
    pkt->setChunkLength(headerLength);
    
    // Extract destination from control info
    auto dest = packet->getTag<MacAddressReq>()->getDestAddress();
    pkt->setDestAddr(dest);
    
    // Set source from interface
    pkt->setSrcAddr(networkInterface->getMacAddress());
    
    // Protocol identification for demux
    pkt->setNetworkProtocol(ProtocolGroup::getEthertypeProtocolGroup()->
        getProtocolNumber(packet->getTag<PacketProtocolTag>()->getProtocol()));
    
    pkt->setType(XMAC_DATA);
    
    // Insert header and update tags
    packet->insertAtFront(pkt);
    packet->addTagIfAbsent<PacketProtocolTag>()->setProtocol(&Protocol::xmac);
}
```

**Address Resolution:**

MAC addresses are obtained from:
- **Source**: `networkInterface->getMacAddress()` [src/inet/linklayer/xmac/XMac.cc:695]()
- **Destination**: `packet->getTag<MacAddressReq>()->getDestAddress()` [src/inet/linklayer/xmac/XMac.cc:686]()

**Protocol Demultiplexing:**

Network protocol information is preserved using `ProtocolGroup::getEthertypeProtocolGroup()` [src/inet/linklayer/xmac/XMac.cc:688](), enabling correct demultiplexing on reception:

```cpp
void XMac::decapsulate(Packet *packet)
{
    const auto& xmacHeader = packet->popAtFront<XMacDataFrameHeader>();
    packet->addTagIfAbsent<MacAddressInd>()->setSrcAddress(xmacHeader->getSrcAddr());
    auto payloadProtocol = ProtocolGroup::getEthertypeProtocolGroup()->
        getProtocol(xmacHeader->getNetworkProtocol());
    packet->addTagIfAbsent<DispatchProtocolReq>()->setProtocol(payloadProtocol);
    packet->addTagIfAbsent<PacketProtocolTag>()->setProtocol(payloadProtocol);
}
```

**Interface Indication:**

Received packets are tagged with the receiving interface [src/inet/linklayer/xmac/XMac.cc:671]():

```cpp
packet->addTagIfAbsent<InterfaceInd>()->setInterfaceId(networkInterface->getInterfaceId());
```

**Sources:** [src/inet/linklayer/xmac/XMac.cc:667-704](), [src/inet/linklayer/bmac/BMac.cc:583-620](), [src/inet/linklayer/lmac/LMac.cc:565-600]()

## Configuration and Network Interface Setup

```mermaid
graph TD
    Initialize["initialize(INITSTAGE_NETWORK_INTERFACE_CONFIGURATION)"]
    Initialize --> RegisterIF["registerInterface()"]
    RegisterIF --> GetNIC["networkInterface = getContainingNicModule(this)"]
    GetNIC --> ConfigIF["configureNetworkInterface()"]
    
    ConfigIF --> SetAddr["setMacAddress(parseMacAddressParameter)"]
    ConfigIF --> SetRate["setDatarate(bitrate)"]
    ConfigIF --> SetMTU["setMtu(par('mtu'))"]
    ConfigIF --> SetCaps["setMulticast/setBroadcast/setPointToPoint"]
    ConfigIF --> SetToken["setInterfaceToken(address.formInterfaceIdentifier())"]
    
    style ConfigIF fill:#e8f4f8
```

**Initialization Stages:**

MAC protocols use two initialization stages [src/inet/linklayer/base/MacProtocolBase.cc:39-52]():

1. **INITSTAGE_LOCAL** (stage 0): Initialize local variables, parse parameters
2. **INITSTAGE_LINK_LAYER** (stage 5): Configure radio, subscribe to signals

**Network Interface Configuration:**

Each MAC implements `configureNetworkInterface()` [src/inet/linklayer/xmac/XMac.cc:129-144]():

```cpp
void XMac::configureNetworkInterface()
{
    MacAddress address = parseMacAddressParameter(par("address"));
    
    // Data rate
    networkInterface->setDatarate(bitrate);
    
    // MAC address and IPv6 token
    networkInterface->setMacAddress(address);
    networkInterface->setInterfaceToken(address.formInterfaceIdentifier());
    
    // Capabilities
    networkInterface->setMtu(par("mtu"));
    networkInterface->setMulticast(false);
    networkInterface->setBroadcast(true);
}
```

**MAC Address Parsing:**

The base class provides address parsing [src/inet/linklayer/base/MacProtocolBase.cc:26-37]():

```cpp
MacAddress MacProtocolBase::parseMacAddressParameter(const char *addrstr)
{
    MacAddress address;
    if (!strcmp(addrstr, "auto"))
        // Assign automatic address
        address = MacAddress::generateAutoAddress();
    else
        address.setAddress(addrstr);
    return address;
}
```

**Typical Configuration Parameters:**

| Parameter | Type | Purpose | Common Values |
|-----------|------|---------|---------------|
| `address` | string | MAC address | "auto", "AA:BB:CC:DD:EE:FF" |
| `bitrate` | bps | Transmission rate | 19200, 250000 |
| `mtu` | bytes | Max transmission unit | 0 (unlimited), 127 (802.15.4) |
| `radioModule` | path | Radio module path | "^.radio" |
| `interfaceTableModule` | path | Interface table | "^.interfaceTable" |

**Sources:** [src/inet/linklayer/base/MacProtocolBase.cc:26-59](), [src/inet/linklayer/xmac/XMac.cc:129-144](), [src/inet/linklayer/bmac/BMac.cc:127-142]()

## Performance Comparison and Trade-offs

| Protocol | Energy Efficiency | Latency | Throughput | Scalability | Synchronization |
|----------|------------------|---------|------------|-------------|-----------------|
| **X-MAC** | High | Medium | Medium | High | None required |
| **B-MAC** | Very High | High | Low | High | None required |
| **L-MAC** | High | Low | High | Medium | Required |
| **IEEE 802.15.4** | Medium | Low | Medium | Medium | Optional (beacon) |
| **CSMA/CA** | Low | Low | High | Medium | None required |

**Duty Cycle Comparison:**

With default parameters:
- **B-MAC**: 10% (checkInterval=0.01s, slotDuration=0.1s)
- **X-MAC**: 10% (same ratio but shorter active periods due to strobed preambles)
- **L-MAC**: ~12.5% (1 slot / 8 slots, but depends on traffic)
- **IEEE 802.15.4**: Variable (duty-cycled beacons possible, not implemented by default)
- **CSMA/CA**: 100% (always on)

**Latency Analysis:**

Worst-case latency to transmit a packet after arrival:

- **X-MAC**: slotDuration/2 (avg) + preamble_duration + data_tx = 0.5s + ~0.5s + data
- **B-MAC**: slotDuration/2 (avg) + preamble_duration + data_tx = 0.05s + 0.1s + data
- **L-MAC**: (numSlots - 1) × slotDuration = 7s (worst), 0s (best, own slot)
- **IEEE 802.15.4**: backoff_time + data_tx = ~10ms (typical)
- **CSMA/CA**: backoff_time + data_tx = ~1ms (typical)

**Use Case Recommendations:**

- **X-MAC**: General-purpose WSN with moderate traffic
- **B-MAC**: Ultra-low-power applications, infrequent transmissions
- **L-MAC**: Predictable latency requirements, scheduled transmissions
- **IEEE 802.15.4**: Standard compliance required (ZigBee, 6LoWPAN, Thread)
- **CSMA/CA**: Simulation/research, not for real energy-constrained devices

**Sources:** [src/inet/linklayer/xmac/XMac.ned:1-70](), [src/inet/linklayer/bmac/BMac.ned:1-63](), [src/inet/linklayer/lmac/LMac.ned:1-56](), [src/inet/linklayer/ieee802154/Ieee802154Mac.ned:1-180](), [src/inet/linklayer/csmaca/CsmaCaMac.ned:1-110]()

---

