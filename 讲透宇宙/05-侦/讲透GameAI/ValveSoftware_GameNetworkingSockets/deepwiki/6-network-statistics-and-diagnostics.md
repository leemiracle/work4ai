<!-- source: DeepWiki mcp.deepwiki.com · repo ValveSoftware/GameNetworkingSockets · page 6 Network Statistics and Diagnostics · fetched 2026-11-12 -->

# Network Statistics and Diagnostics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/common/percentile_generator.h
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_udp.cpp
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_udp.h
- src/steamnetworkingsockets/steamnetworking_stats.h
- src/steamnetworkingsockets/steamnetworking_statsutils.h
- src/steamnetworkingsockets/steamnetworkingsockets_shared.cpp
- src/steamnetworkingsockets/steamnetworkingsockets_stats.cpp

</details>



## Introduction

The GameNetworkingSockets library includes a comprehensive system for gathering, analyzing, and reporting network statistics. This system provides detailed insights into network performance, helps diagnose connection issues, and informs critical decisions such as path selection and congestion control. This document covers the statistics tracking components, how metrics are collected, stored, and utilized throughout the library.

Sources: [src/steamnetworkingsockets/steamnetworking_statsutils.h:3-4](), [src/steamnetworkingsockets/steamnetworking_stats.h:2-5]()

## Core Statistical Metrics

GameNetworkingSockets tracks numerous metrics that provide insights into the health and performance of network connections. The most important metrics include:

- **Ping (Latency)**: Round-trip time between endpoints.
- **Packet Loss**: Percentage of packets that fail to arrive.
- **Jitter**: Variance in packet arrival times.
- **Packet Sequence Issues**: Out-of-order, duplicate, or delayed packets.
- **Data Rates**: Bytes and packets sent/received per second.
- **Quality**: A composite score of connection reliability.

These metrics are tracked both as instantaneous values (recent measurements) and lifetime aggregates (historical data over the entire connection).

```mermaid
graph TD
    subgraph "Key Network Metrics"
        Ping["Ping Measurements"]
        Loss["Packet Loss"]
        Jitter["Jitter (Latency Variance)"]
        Sequence["Sequence Abnormalities"]
        Rates["Data Rates"]
        Quality["Connection Quality Score"]
    end

    subgraph "Statistical Processing"
        Raw["Raw Measurements"] --> Process["Statistical Processing"]
        Process --> Instant["Instantaneous Stats"]
        Process --> Lifetime["Lifetime Stats"]
        Process --> Histograms["Statistical Distributions"]
    end

    Ping --> Raw
    Loss --> Raw
    Jitter --> Raw
    Sequence --> Raw
    Rates --> Raw
    Quality --> Raw
```

Sources: [src/steamnetworkingsockets/steamnetworking_stats.h:29-66](), [src/steamnetworkingsockets/steamnetworking_stats.h:205-331]()

## Data Structures and Organization

### Core Statistics Structures

The statistics system is built around several key data structures that organize and represent network measurements:

```mermaid
classDiagram
    class SteamDatagramLinkStats {
        +SteamDatagramLinkInstantaneousStats m_latest
        +SteamDatagramLinkLifetimeStats m_lifetime
        +SteamDatagramLinkInstantaneousStats m_latestRemote
        +SteamDatagramLinkLifetimeStats m_lifetimeRemote
        +float m_flAgeLatestRemote
        +float m_flAgeLifetimeRemote
        +Clear()
    }
    
    class SteamDatagramLinkInstantaneousStats {
        +float m_flOutPacketsPerSec
        +float m_flOutBytesPerSec
        +float m_flInPacketsPerSec
        +float m_flInBytesPerSec
        +int m_nPingMS
        +float m_flPacketsDroppedPct
        +float m_flPacketsWeirdSequenceNumberPct
        +int m_usecMaxJitter
        +int m_nSendRate
        +int m_nPendingBytes
        +Clear()
    }
    
    class SteamDatagramLinkLifetimeStats {
        +int m_nConnectedSeconds
        +int64 m_nPacketsSent
        +int64 m_nBytesSent
        +int64 m_nPacketsRecv
        +int64 m_nBytesRecv
        +int64 m_nPktsRecvSequenced
        +int64 m_nPktsRecvDropped
        +int64 m_nPktsRecvOutOfOrder
        +int64 m_nPktsRecvDuplicate
        +PingHistogram m_pingHistogram
        +QualityHistogram m_qualityHistogram
        +JitterHistogram m_jitterHistogram
        +Clear()
    }
    
    SteamDatagramLinkStats --> SteamDatagramLinkInstantaneousStats
    SteamDatagramLinkStats --> SteamDatagramLinkLifetimeStats
    SteamDatagramLinkLifetimeStats --> PingHistogram
    SteamDatagramLinkLifetimeStats --> QualityHistogram
    SteamDatagramLinkLifetimeStats --> JitterHistogram
```

**`SteamDatagramLinkInstantaneousStats`** contains current metrics about a connection, such as recent ping times, packet rates, and loss percentages [src/steamnetworkingsockets/steamnetworking_stats.h:29-66]().

**`SteamDatagramLinkLifetimeStats`** maintains aggregate statistics over the entire lifetime of a connection, including total packets sent/received, various histograms, and statistical percentiles [src/steamnetworkingsockets/steamnetworking_stats.h:205-331]().

**`SteamDatagramLinkStats`** combines both instantaneous and lifetime stats, including both local measurements and those received from the remote peer [src/steamnetworkingsockets/steamnetworking_stats.h:334-363]().

Sources: [src/steamnetworkingsockets/steamnetworking_stats.h:29-66](), [src/steamnetworkingsockets/steamnetworking_stats.h:205-331](), [src/steamnetworkingsockets/steamnetworking_stats.h:334-363]()

### Statistical Distributions and Histograms

To provide richer statistical information, the system maintains several histogram data structures that track the distribution of key metrics:

- **`PingHistogram`**: Buckets ping times from <25ms to >300ms [src/steamnetworkingsockets/steamnetworking_stats.h:69-122]().
- **`QualityHistogram`**: Tracks connection quality intervals (e.g., 100%, 99%, 97%) [src/steamnetworkingsockets/steamnetworking_stats.h:125-167]().
- **`JitterHistogram`**: Categorizes jitter from negligible (<1ms) to >20ms [src/steamnetworkingsockets/steamnetworking_stats.h:170-203]().

Sources: [src/steamnetworkingsockets/steamnetworking_stats.h:69-203]()

## Statistics Collection System

### Tracking Classes Hierarchy

The core of the statistics tracking system is built around several specialized classes that collect and process network metrics. The base functionality is provided by `LinkStatsTrackerBase` [src/steamnetworkingsockets/steamnetworkingsockets_stats.cpp:186-193]().

```mermaid
classDiagram
    class LinkStatsTrackerBase {
        +PingTrackerDetailed m_ping
        +Rate_t m_sent
        +PacketRate_t m_recv
        +SequencedPacketCounters m_seqPktCounters
        +QualityHistogram m_qualityHistogram
        +JitterHistogram m_jitterHistogram
        +GetLinkStats()
        +GetLifetimeStats()
    }
    
    class PingTracker {
        +Ping m_arPing[3]
        +int m_nValidPings
        +int m_nSmoothedPing
        +ReceivedPing(int nPingMS, usecNow)
        +CalcConservativeTimeout()
    }
    
    class PingTrackerDetailed {
        +CPercentileGenerator m_sample
        +PingHistogram m_histogram
        +ReceivedPing(int nPingMS, usecNow)
    }
    
    class Rate_t {
        +int64 m_nCurrentInterval
        +int64 m_nAccumulator
        +float m_flRate
        +Process(int64 nIncrement)
        +UpdateInterval(float flDuration)
    }
    
    LinkStatsTrackerBase *-- PingTrackerDetailed
    PingTracker <|-- PingTrackerDetailed
    LinkStatsTrackerBase *-- Rate_t
```

The `LinkStatsTracker<T>` template serves as the primary interface for tracking statistics. `PingTracker` manages the sliding window of recent RTT samples to produce a smoothed ping [src/steamnetworkingsockets/steamnetworking_statsutils.h:127-180]().

Sources: [src/steamnetworkingsockets/steamnetworking_statsutils.h:26-1204](), [src/steamnetworkingsockets/steamnetworkingsockets_stats.cpp:186-193]()

### Collection Process and Intervals

The statistics system operates using several key intervals:

- **Link Stats Interval**: 5 seconds (`k_usecSteamDatagramLinkStatsDefaultInterval`) [src/steamnetworkingsockets/steamnetworking_statsutils.h:31]().
- **Speed Stats Interval**: 1 second (`k_usecSteamDatagramSpeedStatsDefaultInterval`) [src/steamnetworkingsockets/steamnetworking_statsutils.h:34]().
- **Tracer Ping Interval**: 5-7 seconds [src/steamnetworkingsockets/steamnetworking_statsutils.h:41-42]().
- **Lifetime Report Interval**: 120-140 seconds [src/steamnetworkingsockets/steamnetworking_statsutils.h:50-51]().

Sources: [src/steamnetworkingsockets/steamnetworking_statsutils.h:30-52]()

## Ping Tracking and Measurement

Ping (round-trip time) measurement is critical for congestion control and timeout estimation.

### Ping Tracking Algorithm
The `PingTracker` maintains a 3-sample buffer (`m_arPing`) [src/steamnetworkingsockets/steamnetworking_statsutils.h:137]().
1. **Filtering**: When a new sample arrives, if it is received very quickly after the last one, the system may update the existing sample if the new one is lower (taking the minimum) [src/steamnetworkingsockets/steamnetworkingsockets_stats.cpp:105-117]().
2. **Smoothing**:
   - 1 sample: Smoothed = Sample.
   - 2 samples: Smoothed = `min(s1, s2)`.
   - 3 samples: Smoothed = `(s1 + s2 + s3 - max(s1, s2, s3)) / 2` (average of the two best) [src/steamnetworkingsockets/steamnetworkingsockets_stats.cpp:153-167]().

Sources: [src/steamnetworkingsockets/steamnetworking_statsutils.h:126-180](), [src/steamnetworkingsockets/steamnetworkingsockets_stats.cpp:74-184]()

## Sequence Number Processing

Tracking packet sequence numbers via `SequencedPacketCounters` allows the detection of loss and reordering [src/steamnetworkingsockets/steamnetworking_statsutils.h:428-506]().

### Packet Anomaly Detection
The system tracks:
- **Dropped**: Missing sequence numbers.
- **Duplicate**: Sequence numbers already received.
- **Out-of-Order**: Sequence numbers arriving later than expected.
- **Lurch**: Large jumps in sequence numbers [src/steamnetworkingsockets/steamnetworking_stats.h:223-228]().

A sliding window mask (`m_recvPktNumberMask`) is used to efficiently track recently received packets for duplicate detection.

Sources: [src/steamnetworkingsockets/steamnetworking_statsutils.h:428-506](), [src/steamnetworkingsockets/steamnetworkingsockets_stats.cpp:429-501]()

## Statistics Exchange Between Peers

Peers exchange statistics to provide a bidirectional view of the connection.

### Protocol Implementation
For UDP transports, statistics can be sent in two ways:
1. **Inline**: As part of a data packet header (`kFlag_ProtobufBlob` in `UDPDataMsgHdr`) [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_udp.h:32]().
2. **Standalone**: Via `CMsgSteamSockets_UDP_Stats` [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_udp.h:48]().

The `UDPSendPacketContext_t` structure manages the population of these stats during the packet serialization process [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_udp.h:53-61]().

Sources: [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_udp.h:28-66](), [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_udp.cpp:214-226]()

## Rate and Bandwidth Tracking

The system uses `Rate_t` and `PacketRate_t` to monitor throughput [src/steamnetworkingsockets/steamnetworking_statsutils.h:69-124]().

- **`Rate_t`**: Tracks an accumulator and calculates a float rate based on interval duration [src/steamnetworkingsockets/steamnetworking_statsutils.h:84-89]().
- **`PacketRate_t`**: Combines two `Rate_t` instances to track both packet counts and byte throughput simultaneously [src/steamnetworkingsockets/steamnetworking_statsutils.h:100-118]().

Sources: [src/steamnetworkingsockets/steamnetworking_statsutils.h:69-124]()

## Diagnostic Reporting

The library provides diagnostic spew for "bad" packets to help debug network issues.

- **`ReallyReportBadUDPPacket`**: Formats and logs details about malformed or unexpected UDP packets [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_udp.cpp:28-41]().
- **`BCheckRateLimitReportBadPacket`**: Prevents log flooding by rate-limiting bad packet reports to once every 2 seconds [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_udp.cpp:19-26]().

Sources: [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_udp.cpp:19-45]()

## Usage in Decision Making

Statistics drive the internal logic of the protocol:
- **Retransmission Timeouts (RTO)**: Calculated via `CalcConservativeTimeout()`, which uses the `WorstPingInRecentSample()` [src/steamnetworkingsockets/steamnetworking_statsutils.h:149-155]().
- **Keepalives**: Triggered by `k_usecKeepAliveIntervalActive` (10s) or `k_usecKeepAliveIntervalIdle` (60s) if no application data is flowing [src/steamnetworkingsockets/steamnetworking_statsutils.h:57-58]().
- **Aggressive Pinging**: If a connection is timing out, the system switches to a 200ms ping interval (`k_usecAggressivePingInterval`) to attempt recovery [src/steamnetworkingsockets/steamnetworking_statsutils.h:54]().

Sources: [src/steamnetworkingsockets/steamnetworking_statsutils.h:54-58](), [src/steamnetworkingsockets/steamnetworking_statsutils.h:149-155]()

---

