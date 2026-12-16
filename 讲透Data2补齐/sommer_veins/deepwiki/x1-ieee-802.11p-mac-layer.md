<!-- source: DeepWiki mcp.deepwiki.com · repo sommer/veins · extra page IEEE 802.11p MAC Layer · fetched 2026-11-22 -->

# IEEE 802.11p MAC Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/veins/base/modules/BaseMobility.ned](src/veins/base/modules/BaseMobility.ned)
- [src/veins/base/phyLayer/BasePhyLayer.cc](src/veins/base/phyLayer/BasePhyLayer.cc)
- [src/veins/base/phyLayer/BasePhyLayer.h](src/veins/base/phyLayer/BasePhyLayer.h)
- [src/veins/base/phyLayer/BasePhyLayer.ned](src/veins/base/phyLayer/BasePhyLayer.ned)
- [src/veins/base/phyLayer/DeciderToPhyInterface.h](src/veins/base/phyLayer/DeciderToPhyInterface.h)
- [src/veins/base/phyLayer/IWirelessPhy.ned](src/veins/base/phyLayer/IWirelessPhy.ned)
- [src/veins/base/phyLayer/MacToPhyInterface.h](src/veins/base/phyLayer/MacToPhyInterface.h)
- [src/veins/modules/mac/ieee80211p/Mac1609_4.cc](src/veins/modules/mac/ieee80211p/Mac1609_4.cc)
- [src/veins/modules/mac/ieee80211p/Mac1609_4.h](src/veins/modules/mac/ieee80211p/Mac1609_4.h)
- [src/veins/modules/mac/ieee80211p/Mac1609_4.ned](src/veins/modules/mac/ieee80211p/Mac1609_4.ned)
- [src/veins/modules/mac/ieee80211p/Mac80211pToPhy11pInterface.h](src/veins/modules/mac/ieee80211p/Mac80211pToPhy11pInterface.h)
- [src/veins/modules/messages/AckTimeOutMessage.msg](src/veins/modules/messages/AckTimeOutMessage.msg)
- [src/veins/modules/phy/Decider80211p.cc](src/veins/modules/phy/Decider80211p.cc)
- [src/veins/modules/phy/Decider80211p.h](src/veins/modules/phy/Decider80211p.h)
- [src/veins/modules/phy/PhyLayer80211p.cc](src/veins/modules/phy/PhyLayer80211p.cc)
- [src/veins/modules/phy/PhyLayer80211p.h](src/veins/modules/phy/PhyLayer80211p.h)
- [src/veins/modules/phy/PhyLayer80211p.ned](src/veins/modules/phy/PhyLayer80211p.ned)

</details>



## Purpose and Scope

This document covers the IEEE 802.11p Medium Access Control (MAC) layer implementation in Veins, specifically the `Mac1609_4` class and its associated components. The MAC layer handles frame queuing, channel access coordination, Enhanced Distributed Channel Access (EDCA), and channel switching between Control Channel (CCH) and Service Channels (SCH). For information about the physical layer signal processing, see [3.2.2](#3.2.2).

## Architecture Overview

The IEEE 802.11p MAC layer is implemented by the `Mac1609_4` class, which provides IEEE 1609.4 compliant channel switching and EDCA-based medium access control. The MAC layer sits between application layers and the PHY layer, managing frame transmission and reception according to the IEEE 802.11p standard.

```mermaid
graph TB
    subgraph "Application Layer"
        APP["BaseWaveApplLayer<br/>Applications"]
    end
    
    subgraph "Mac1609_4 Core"
        MAC_CTRL["Mac1609_4<br/>Controller"]
        
        subgraph "EDCA Systems"
            CCH_EDCA["EDCA[ChannelType::control]<br/>CCH Management"]
            SCH_EDCA["EDCA[ChannelType::service]<br/>SCH Management"]
        end
        
        subgraph "Channel Management"
            CHAN_SWITCH["Channel Switching<br/>nextChannelSwitch"]
            GUARD["Guard Interval<br/>Management"]
        end
        
        subgraph "Frame Processing"
            QUEUE_MGR["Frame Queuing<br/>queuePacket()"]
            TX_MGR["Transmission Control<br/>initiateTransmit()"]
            ACK_MGR["Acknowledgment<br/>Handling"]
        end
    end
    
    subgraph "PHY Layer Interface"
        PHY_IF["Mac80211pToPhy11pInterface<br/>phy11p"]
        PHY["PhyLayer80211p"]
    end
    
    APP -->|"BaseFrame1609_4"| MAC_CTRL
    MAC_CTRL -->|"Queue Management"| CCH_EDCA
    MAC_CTRL -->|"Queue Management"| SCH_EDCA
    MAC_CTRL -->|"Timer Events"| CHAN_SWITCH
    CCH_EDCA -->|"Frame Transmission"| TX_MGR
    SCH_EDCA -->|"Frame Transmission"| TX_MGR
    CHAN_SWITCH -->|"Channel Control"| GUARD
    MAC_CTRL -->|"Mac80211Pkt"| PHY_IF
    PHY_IF -->|"AirFrame"| PHY
    
    classDef app fill:#f9f9f9
    classDef mac fill:#e1f5fe
    classDef phy fill:#fff3e0
    
    class APP app
    class MAC_CTRL,CCH_EDCA,SCH_EDCA,CHAN_SWITCH,GUARD,QUEUE_MGR,TX_MGR,ACK_MGR mac
    class PHY_IF,PHY phy
```

**Sources:** [src/veins/modules/mac/ieee80211p/Mac1609_4.h:68-321](), [src/veins/modules/mac/ieee80211p/Mac1609_4.cc:44-161]()

## EDCA Queue System

The Enhanced Distributed Channel Access (EDCA) system manages four priority-based access categories, each with its own queue and contention parameters. Each channel type (CCH and SCH) maintains its own EDCA instance.

```mermaid
graph TB
    subgraph "EDCA Class Structure"
        EDCA["EDCA"]
        
        subgraph "Access Category Queues"
            AC_VO["EDCAQueue AC_VO<br/>Priority: 3 (Voice)<br/>aifsn=2, cwMin=7, cwMax=15"]
            AC_VI["EDCAQueue AC_VI<br/>Priority: 2 (Video)<br/>aifsn=3, cwMin=15, cwMax=31"]
            AC_BE["EDCAQueue AC_BE<br/>Priority: 1 (Best Effort)<br/>aifsn=6, cwMin=31, cwMax=1023"]
            AC_BK["EDCAQueue AC_BK<br/>Priority: 0 (Background)<br/>aifsn=9, cwMin=31, cwMax=1023"]
        end
        
        subgraph "Queue Management Functions"
            QUEUE_PKT["queuePacket()<br/>Add frames to AC queue"]
            START_CONT["startContent()<br/>Begin contention process"]
            INIT_TX["initiateTransmit()<br/>Select frame for transmission"]
            POST_TX["postTransmit()<br/>Handle post-transmission"]
        end
    end
    
    subgraph "Frame Flow"
        FRAME_IN["BaseFrame1609_4<br/>from Application"]
        MAP_PRIO["mapUserPriority()<br/>Map to AC"]
        BACKOFF["Backoff Process<br/>currentBackoff"]
        TX_OUT["Frame Transmission<br/>to PHY"]
    end
    
    FRAME_IN --> MAP_PRIO
    MAP_PRIO --> QUEUE_PKT
    QUEUE_PKT --> AC_VO
    QUEUE_PKT --> AC_VI
    QUEUE_PKT --> AC_BE
    QUEUE_PKT --> AC_BK
    
    START_CONT --> BACKOFF
    BACKOFF --> INIT_TX
    INIT_TX --> TX_OUT
    TX_OUT --> POST_TX
    
    classDef queue fill:#e8f5e8
    classDef mgmt fill:#f3e5f5
    classDef flow fill:#fff3e0
    
    class AC_VO,AC_VI,AC_BE,AC_BK queue
    class QUEUE_PKT,START_CONT,INIT_TX,POST_TX mgmt
    class FRAME_IN,MAP_PRIO,BACKOFF,TX_OUT flow
```

**Sources:** [src/veins/modules/mac/ieee80211p/Mac1609_4.h:90-142](), [src/veins/modules/mac/ieee80211p/Mac1609_4.cc:75-89](), [src/veins/modules/mac/ieee80211p/Mac1609_4.cc:648-673]()

## Channel Switching and State Management

The MAC layer implements IEEE 1609.4 channel switching between the Control Channel (CCH) and Service Channels (SCH) with configurable switching intervals and guard periods.

```mermaid
stateDiagram-v2
    [*] --> INIT: "initialize()"
    
    INIT --> CCH_ACTIVE: "useSCH=false OR<br/>even time slot"
    INIT --> SCH_ACTIVE: "useSCH=true AND<br/>odd time slot"
    
    state CCH_ACTIVE {
        [*] --> CCH_LISTENING: "setActiveChannel(ChannelType::control)"
        CCH_LISTENING --> CCH_GUARD: "SWITCHING_INTERVAL_11P expires"
        CCH_GUARD --> CCH_TRANSMIT: "guardActive()=false"
        CCH_TRANSMIT --> CCH_LISTENING: "frame transmission complete"
    }
    
    state SCH_ACTIVE {
        [*] --> SCH_LISTENING: "setActiveChannel(ChannelType::service)"
        SCH_LISTENING --> SCH_GUARD: "SWITCHING_INTERVAL_11P expires"
        SCH_GUARD --> SCH_TRANSMIT: "guardActive()=false"
        SCH_TRANSMIT --> SCH_LISTENING: "frame transmission complete"
    }
    
    CCH_ACTIVE --> SCH_ACTIVE: "nextChannelSwitch<br/>channelBusySelf(false)<br/>phy11p->changeListeningChannel(mySCH)"
    SCH_ACTIVE --> CCH_ACTIVE: "nextChannelSwitch<br/>channelBusySelf(false)<br/>phy11p->changeListeningChannel(Channel::cch)"
    
    note right of CCH_ACTIVE: "Control Channel<br/>50ms intervals"
    note left of SCH_ACTIVE: "Service Channel<br/>50ms intervals"
```

**Sources:** [src/veins/modules/mac/ieee80211p/Mac1609_4.cc:119-141](), [src/veins/modules/mac/ieee80211p/Mac1609_4.cc:175-197](), [src/veins/modules/mac/ieee80211p/Mac1609_4.cc:496-521]()

## Frame Processing and Transmission Flow

The MAC layer processes frames from upper layers through a multi-stage pipeline involving queuing, contention, and transmission phases.

```mermaid
sequenceDiagram
    participant APP as "Application Layer"
    participant MAC as "Mac1609_4"
    participant EDCA as "EDCA System"
    participant PHY as "PhyLayer80211p"
    
    APP->>MAC: "handleUpperMsg(BaseFrame1609_4)"
    MAC->>MAC: "mapUserPriority() -> t_access_category"
    MAC->>EDCA: "queuePacket(ac, frame)"
    
    alt Channel Idle and Queue Head
        MAC->>EDCA: "startContent(lastIdle, guardActive())"
        EDCA->>EDCA: "Calculate backoff time"
        EDCA-->>MAC: "Return next event time"
        MAC->>MAC: "scheduleAt(nextEvent, nextMacEvent)"
    end
    
    Note over MAC: "nextMacEvent triggered"
    MAC->>EDCA: "initiateTransmit(lastIdle)"
    EDCA->>EDCA: "Select highest priority frame"
    EDCA-->>MAC: "Return BaseFrame1609_4"
    
    MAC->>MAC: "Create Mac80211Pkt, encapsulate frame"
    MAC->>PHY: "sendFrame(mac, delay, channel, mcs, txPower)"
    PHY-->>MAC: "TX_OVER control message"
    
    alt Unicast with ACKs
        MAC->>MAC: "Schedule ack timeout"
        PHY-->>MAC: "Receive ACK or timeout"
        MAC->>EDCA: "postTransmit() - complete or retry"
    else Broadcast
        MAC->>EDCA: "postTransmit() - immediate completion"
    end
```

**Sources:** [src/veins/modules/mac/ieee80211p/Mac1609_4.cc:280-344](), [src/veins/modules/mac/ieee80211p/Mac1609_4.cc:675-715](), [src/veins/modules/mac/ieee80211p/Mac1609_4.cc:834-855]()

## Configuration Parameters

The MAC layer supports extensive configuration through NED parameters that control transmission behavior, channel access, and protocol compliance.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `useServiceChannel` | bool | true | Enable CCH/SCH channel switching |
| `serviceChannel` | int | 1 | Service channel number (1-4) |
| `bitrate` | int | 6 Mbps | Default transmission bit rate |
| `txPower` | double | - | Transmission power in mW |
| `queueSize` | int | 0 | Maximum EDCA queue size (0=unlimited) |
| `syncOffset` | double | 0.0003s | Maximum synchronization offset |
| `useAcks` | bool | false | Enable unicast acknowledgments |
| `dot11ShortRetryLimit` | int | 7 | Short frame retry limit |
| `dot11LongRetryLimit` | int | 4 | Long frame retry limit |
| `frameErrorRate` | double | 0 | Artificial frame error rate for testing |

**Sources:** [src/veins/modules/mac/ieee80211p/Mac1609_4.ned:39-72](), [src/veins/modules/mac/ieee80211p/Mac1609_4.cc:55-66]()

## Interface Integration

The MAC layer interfaces with both upper application layers and the lower PHY layer through well-defined interfaces and message passing mechanisms.

```mermaid
graph LR
    subgraph "Upper Layer Interface"
        APP_IF["DemoBaseApplLayerToMac1609_4Interface"]
        FRAME_UP["BaseFrame1609_4 messages"]
        CTRL_UP["Control messages"]
    end
    
    subgraph "Mac1609_4 Core"
        HANDLER["Message Handlers"]
        STATE["State Management"]
    end
    
    subgraph "Lower Layer Interface"
        PHY_IF["Mac80211pToPhy11pInterface"]
        FRAME_DOWN["Mac80211Pkt messages"]
        CTRL_DOWN["Control messages<br/>(CHANNEL_IDLE/BUSY, TX_OVER)"]
    end
    
    APP_IF -->|"handleUpperMsg()"| HANDLER
    FRAME_UP -->|"handleUpperMsg()"| HANDLER
    CTRL_UP -->|"handleUpperControl()"| HANDLER
    
    HANDLER -->|"Frame Processing"| STATE
    STATE -->|"Channel Management"| PHY_IF
    
    HANDLER -->|"sendFrame()"| PHY_IF
    PHY_IF -->|"AirFrame transmission"| FRAME_DOWN
    PHY_IF -->|"Status updates"| CTRL_DOWN
    
    classDef interface fill:#e3f2fd
    classDef core fill:#f3e5f5
    classDef messages fill:#e8f5e8
    
    class APP_IF,PHY_IF interface
    class HANDLER,STATE core
    class FRAME_UP,CTRL_UP,FRAME_DOWN,CTRL_DOWN messages
```

**Sources:** [src/veins/modules/mac/ieee80211p/Mac1609_4.h:33](), [src/veins/modules/mac/ieee80211p/Mac80211pToPhy11pInterface.h:40-54](), [src/veins/modules/mac/ieee80211p/Mac1609_4.cc:346-418]()

---

