<!-- source: DeepWiki mcp.deepwiki.com · repo inet-framework/inet · page 5 Result Processing and Analysis · fetched 2026-11-22 -->

# Result Processing and Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/inet/common/MemoryInputStream.cc](src/inet/common/MemoryInputStream.cc)
- [src/inet/common/MemoryInputStream.h](src/inet/common/MemoryInputStream.h)
- [src/inet/common/MemoryOutputStream.h](src/inet/common/MemoryOutputStream.h)
- [src/inet/common/ResultFilters.cc](src/inet/common/ResultFilters.cc)
- [src/inet/common/ResultFilters.h](src/inet/common/ResultFilters.h)
- [src/inet/common/ResultRecorders.cc](src/inet/common/ResultRecorders.cc)
- [src/inet/common/ResultRecorders.h](src/inet/common/ResultRecorders.h)
- [src/inet/networklayer/ipv4/ipsec/rangelist.cc](src/inet/networklayer/ipv4/ipsec/rangelist.cc)
- [src/inet/physicallayer/wireless/common/analogmodel/common/NarrowbandSignalAnalogModel.h](src/inet/physicallayer/wireless/common/analogmodel/common/NarrowbandSignalAnalogModel.h)
- [src/inet/physicallayer/wireless/common/analogmodel/dimensional/DimensionalSignalAnalogModel.h](src/inet/physicallayer/wireless/common/analogmodel/dimensional/DimensionalSignalAnalogModel.h)
- [src/inet/physicallayer/wireless/common/analogmodel/scalar/ScalarSignalAnalogModel.h](src/inet/physicallayer/wireless/common/analogmodel/scalar/ScalarSignalAnalogModel.h)
- [src/inet/physicallayer/wireless/common/base/packetlevel/NarrowbandReceiverBase.cc](src/inet/physicallayer/wireless/common/base/packetlevel/NarrowbandReceiverBase.cc)
- [src/inet/physicallayer/wireless/common/base/packetlevel/PathLossBase.cc](src/inet/physicallayer/wireless/common/base/packetlevel/PathLossBase.cc)
- [src/inet/physicallayer/wireless/common/medium/DimensionalRadioMedium.ned](src/inet/physicallayer/wireless/common/medium/DimensionalRadioMedium.ned)
- [src/inet/physicallayer/wireless/common/medium/ScalarRadioMedium.ned](src/inet/physicallayer/wireless/common/medium/ScalarRadioMedium.ned)
- [src/inet/physicallayer/wireless/common/medium/UnitDiskRadioMedium.ned](src/inet/physicallayer/wireless/common/medium/UnitDiskRadioMedium.ned)
- [src/inet/physicallayer/wireless/common/pathloss/TwoRayGroundReflection.cc](src/inet/physicallayer/wireless/common/pathloss/TwoRayGroundReflection.cc)
- [src/inet/physicallayer/wireless/common/pathloss/TwoRayInterference.cc](src/inet/physicallayer/wireless/common/pathloss/TwoRayInterference.cc)

</details>



## Purpose and Scope

This page documents INET's result processing and analysis infrastructure, which transforms raw simulation data into measurable statistics. The system provides filters for preprocessing signal data, recorders for storing results, and memory streams for serialization. It covers:

- **Result Filters**: Transform and preprocess simulation signals before recording
- **Result Recorders**: Store processed data to output files (.sca, .vec, .elog)
- **Memory Streams**: Efficient bit/byte-level data serialization
- **Signal Models**: Physical layer analog models used in result analysis

For information about fingerprint testing and statistical validation, see [Testing and Validation](#6). For Python-based result analysis tools, see [Python Testing Framework](#6.3).

---

## Result Processing Pipeline

The result processing system operates as a pipeline from signal emission to data recording. Modules emit signals, which pass through filter chains that transform the data, and finally result recorders store the processed values to output files.

### Pipeline Architecture

```mermaid
graph TB
    subgraph "Signal Sources"
        MOD[Module<br/>Application/MAC/Network]
        PACKET[Packet Events<br/>txPk, rxPk, dropPk]
        SCALAR[Scalar Events<br/>queue length, delay]
    end
    
    subgraph "Filter Chain"
        F1[Primary Filter<br/>packetLength<br/>dataAge<br/>throughput]
        F2[Secondary Filter<br/>mean, variance<br/>jitter]
        F3[Tertiary Filter<br/>grouping<br/>demux]
    end
    
    subgraph "Result Recorders"
        VEC[Vector Recorder<br/>.vec file]
        SCALAR_REC[Scalar Recorder<br/>.sca file]
        HIST[Histogram Recorder<br/>.sca file]
        CUSTOM[Custom Recorders<br/>GroupCount<br/>WeightedHistogram]
    end
    
    subgraph "Output Files"
        VECFILE[.vec files<br/>Time-series data]
        SCAFILE[.sca files<br/>Scalar statistics]
        ELOG[.elog files<br/>Event logs]
    end
    
    MOD -->|emits| PACKET
    MOD -->|emits| SCALAR
    
    PACKET -->|signal| F1
    SCALAR -->|signal| F1
    
    F1 -->|filtered value| F2
    F2 -->|filtered value| F3
    F3 -->|final value| VEC
    F3 -->|final value| SCALAR_REC
    F3 -->|final value| HIST
    F3 -->|final value| CUSTOM
    
    VEC -->|writes| VECFILE
    SCALAR_REC -->|writes| SCAFILE
    HIST -->|writes| SCAFILE
    CUSTOM -->|writes| SCAFILE
    
    VEC -->|also writes| ELOG
```

Sources: [src/inet/common/ResultFilters.cc:1-1440](), [src/inet/common/ResultRecorders.cc:1-202]()

---

## Result Filters

Result filters transform signal data before it reaches recorders. Filters are chainable and operate on signals emitted by OMNeT++ modules. INET provides over 50 filter types organized by functionality.

### Filter Categories

| Category | Filter Names | Purpose |
|----------|--------------|---------|
| **Packet Validation** | `duplicatePacket`, `outOfOrderPacket`, `missingPacketIndex` | Detect packet anomalies |
| **Time Measurement** | `dataAge`, `messageAge`, `messageTSAge`, `queueingTime`, `interarrivalTime` | Measure time-related metrics |
| **Packet Properties** | `packetLength`, `packetDuration`, `flowPacketLength` | Extract packet attributes |
| **Rate Computation** | `packetRate`, `throughput`, `liveThroughput`, `utilization` | Compute traffic rates |
| **Statistical** | `variance`, `stddev`, `jitter`, `differenceToMean` | Statistical transformations |
| **Region-Based** | `lifeTimePerRegion`, `elapsedTimePerRegion`, `queueingTimePerRegion`, `transmissionTimePerRegion` | Process packet regions with tags |
| **Aggregation** | `maxPerGroup`, `weightedMeanPerGroup`, `weightedSumPerGroup` | Group-wise aggregations |
| **Demultiplexing** | `demuxFlow`, `demuxRegex`, `demuxApp` | Split signals by category |
| **Coordinate Extraction** | `mobilityPos`, `xCoord`, `yCoord`, `zCoord` | Extract position data |
| **Physical Layer** | `receptionMinSignalPower`, `minimumSnirFromSnirInd` | Extract PHY metrics |

### Packet Validation Filters

These filters detect anomalies in packet streams by analyzing packet indices extracted from packet names (e.g., "Packet-42").

```mermaid
graph LR
    subgraph "DuplicatePacketFilter"
        INPUT1[Input: Packet-5]
        SET1[Stored Indices:<br/>1,2,3,4]
        CHECK1{Index in set?}
        ADD1[Add to set]
        EMIT1[Emit duplicate]
    end
    
    subgraph "OutOfOrderPacketFilter"
        INPUT2[Input: Packet-3]
        MAX[maxIndex = 5]
        CHECK2{index != maxIndex+1?}
        EMIT2[Emit out-of-order]
    end
    
    subgraph "MissingPacketIndexFilter"
        INPUT3[Input: Packet-7]
        STORED[Stored: 1,2,4,5]
        SLIDE[Window slides]
        EMIT3[Emit missing: 3]
    end
    
    INPUT1 --> CHECK1
    CHECK1 -->|Yes| EMIT1
    CHECK1 -->|No| ADD1
    
    INPUT2 --> CHECK2
    CHECK2 -->|Yes| EMIT2
    
    INPUT3 --> STORED
    STORED --> SLIDE
    SLIDE --> EMIT3
```

**Implementation Details:**

- **DuplicatePacketFilter** [src/inet/common/ResultFilters.cc:52-78](): Maintains a sliding window of packet indices (configurable `sizeLimit`, default 100). Emits signal when duplicate index detected.

- **OutOfOrderPacketFilter** [src/inet/common/ResultFilters.cc:80-95](): Tracks maximum index seen (`maxIndex`). Emits when `packetIndex != maxIndex + 1`.

- **MissingPacketIndexFilter** [src/inet/common/ResultFilters.cc:97-126](): Uses sliding window to detect gaps in sequence. Emits integer values for missing indices.

Sources: [src/inet/common/ResultFilters.cc:52-126](), [src/inet/common/ResultFilters.h:32-78]()

### Time Measurement Filters

Time filters extract temporal information from messages and packets.

| Filter | Formula | Use Case |
|--------|---------|----------|
| `dataAge` | `simTime() - creationTime` (per region) | Age of packet data using `CreationTimeTag` |
| `messageAge` | `simTime() - msg->getCreationTime()` | Total message lifetime |
| `messageTSAge` | `simTime() - msg->getTimestamp()` | Age from timestamp field |
| `queueingTime` | `simTime() - msg->getArrivalTime()` | Time spent in current queue |
| `interarrivalTime` | `simTime() - prevArrivalTime` | Spacing between arrivals |

**DataAgeFilter** uses packet region tags [src/inet/common/ResultFilters.cc:128-138]():
```cpp
void DataAgeFilter::receiveSignal(cResultFilter *prev, simtime_t_cref t, 
                                   cObject *object, cObject *details)
{
    if (auto packet = dynamic_cast<Packet *>(object)) {
        for (auto& region : packet->peekData()->getAllTags<CreationTimeTag>()) {
            WeightedHistogramRecorder::cWeight weight(region.getLength().get<b>());
            fire(this, t, t - region.getTag()->getCreationTime(), &weight);
        }
    }
}
```

Sources: [src/inet/common/ResultFilters.cc:128-162](), [src/inet/common/ResultFilters.h:80-117]()

### Rate and Throughput Filters

These filters compute traffic rates over time intervals.

```mermaid
graph TB
    subgraph "ThroughputFilter Configuration"
        PARAM1[interval = 0.1s]
        PARAM2[numLengthLimit = 100]
        PARAM3[emitIntermediateZeros = true]
    end
    
    subgraph "Operation"
        PKT[Packet arrives]
        ACC[Accumulate length]
        CHECK{Interval<br/>elapsed or<br/>limit reached?}
        COMPUTE[throughput =<br/>totalLength / interval]
        EMIT[Emit value]
        RESET[Reset counters]
    end
    
    subgraph "Output Behavior"
        BACK[Backward sample-hold<br/>recommended]
        ZERO[Emits zeros for<br/>silent periods]
    end
    
    PKT --> ACC
    ACC --> CHECK
    CHECK -->|Yes| COMPUTE
    COMPUTE --> EMIT
    EMIT --> RESET
    CHECK -->|No| ACC
    
    PARAM1 -.-> COMPUTE
    PARAM2 -.-> CHECK
    PARAM3 -.-> ZERO
    EMIT --> BACK
```

**Key Filters:**

- **ThroughputFilter** [src/inet/common/ResultFilters.cc:925-1003](): Computes throughput every `interval` (default 0.1s) or `numLengthLimit` packets (default 100), whichever comes first. Emits retroactive zeros for silent periods.

- **LiveThroughputFilter** [src/inet/common/ResultFilters.cc:1005-1081](): Uses timer events to emit throughput strictly every `interval`, suitable for interactive visualization (instrument figures).

- **PacketRateFilter** [src/inet/common/ResultFilters.cc:861-923](): Counts packets per interval. Similar to throughput but emits packets/second instead of bits/second.

- **UtilizationFilter** [src/inet/common/ResultFilters.cc:336-426](): Expects binary inputs (0 or 1) representing channel idle/busy. Computes utilization as the fraction of time the channel was busy.

Sources: [src/inet/common/ResultFilters.cc:336-1081](), [src/inet/common/ResultFilters.h:462-597]()

### Region-Based Filters

Region-based filters process packet data regions with attached time tags. Each packet can have multiple regions with different timing information.

```mermaid
graph TB
    subgraph "Packet with Tagged Regions"
        PKT[Packet]
        R1["Region 1 [0-100b]<br/>ElapsedTimeTag<br/>flow: 'videoStream'<br/>bitTotalTime: 0.5s"]
        R2["Region 2 [100-200b]<br/>ElapsedTimeTag<br/>flow: 'videoStream'<br/>bitTotalTime: 0.3s"]
        R3["Region 3 [200-300b]<br/>QueueingTimeTag<br/>flow: 'videoStream'<br/>bitTotalTime: 0.02s"]
    end
    
    subgraph "ElapsedTimePerRegionFilter"
        MAP[mapAllRegionTags<br/>ElapsedTimeTag]
        MATCH{flowName<br/>matches?}
        EMIT_ET[Emit per region:<br/>PacketRegionValue<br/>weight=length<br/>value=time]
    end
    
    subgraph "QueueingTimePerRegionFilter"
        MAP2[mapAllRegionTags<br/>QueueingTimeTag]
        EMIT_QT[Emit per region]
    end
    
    PKT --> R1
    PKT --> R2
    PKT --> R3
    
    R1 --> MAP
    R2 --> MAP
    MAP --> MATCH
    MATCH -->|Yes| EMIT_ET
    
    R3 --> MAP2
    MAP2 --> EMIT_QT
```

**Available Region Filters:**

| Filter | Tag Type | Measures |
|--------|----------|----------|
| `lifeTimePerRegion` | `CreationTimeTag` | Time since data creation |
| `elapsedTimePerRegion` | `ElapsedTimeTag` | Cumulative elapsed time (flow-specific) |
| `delayingTimePerRegion` | `DelayingTimeTag` | Cumulative delaying time |
| `processingTimePerRegion` | `ProcessingTimeTag` | Cumulative processing time |
| `queueingTimePerRegion` | `QueueingTimeTag` | Cumulative queueing time |
| `propagationTimePerRegion` | `PropagationTimeTag` | Cumulative propagation time |
| `transmissionTimePerRegion` | `TransmissionTimeTag` | Cumulative transmission time (bit-based) |
| `packetTransmissionTimePerRegion` | `TransmissionTimeTag` | Cumulative transmission time (packet-based) |
| `residenceTimePerRegion` | `ResidenceTimeTag` | Time between start and end events |

**Implementation Pattern** [src/inet/common/ResultFilters.cc:694-823]():
All region filters follow this pattern:
1. Cast input to `Packet*`
2. Call `packet->mapAllRegionTags<TagType>()` with offset and length
3. For each region, create `PacketRegionValue` with offset, length, and computed value
4. Emit weighted by region length

Sources: [src/inet/common/ResultFilters.cc:640-845](), [src/inet/common/ResultFilters.h:353-411]()

### Aggregation and Grouping Filters

These filters aggregate values within groups and emit results when group boundaries change.

```mermaid
graph TB
    subgraph "Input Stream with Groups"
        V1["WeightedValue<br/>weight=100<br/>value=5.2<br/>group='packet-1'"]
        V2["WeightedValue<br/>weight=80<br/>value=4.8<br/>group='packet-1'"]
        V3["WeightedValue<br/>weight=120<br/>value=6.1<br/>group='packet-2'"]
    end
    
    subgraph "WeightedMeanPerGroupFilter"
        ACC[Accumulate:<br/>sum += weight*value<br/>weight += weight]
        CHECK{Group<br/>changed?}
        EMIT[Emit:<br/>sum/weight]
        RESET[Reset counters<br/>for new group]
    end
    
    subgraph "MaxPerGroupFilter"
        ACC2[Track max value<br/>in group]
        EMIT2[Emit max when<br/>group changes]
    end
    
    V1 --> ACC
    V2 --> ACC
    ACC --> CHECK
    CHECK -->|Yes| EMIT
    EMIT --> RESET
    V3 --> RESET
    
    V1 --> ACC2
    V2 --> ACC2
    V3 --> EMIT2
```

**Filter Implementations:**

- **MaxPerGroupFilter** [src/inet/common/ResultFilters.cc:428-448](): Tracks maximum value per group, emits when group identifier changes.

- **WeightedMeanPerGroupFilter** [src/inet/common/ResultFilters.cc:450-472](): Computes weighted mean: `sum(weight * value) / sum(weight)`.

- **WeightedSumPerGroupFilter** [src/inet/common/ResultFilters.cc:474-494](): Computes weighted sum: `sum(weight * value)`.

**Supporting Filters:**

- **GroupRegionsPerPacketFilter** [src/inet/common/ResultFilters.cc:515-527](): Converts `PacketRegionValue` to `WeightedValue` with packet ID as group identifier.

- **LengthWeightedValuePerRegionFilter** [src/inet/common/ResultFilters.cc:529-538](): Wraps region values with length-based weights.

Sources: [src/inet/common/ResultFilters.cc:428-538](), [src/inet/common/ResultFilters.h:233-292]()

### Demultiplexing Filters

Demux filters split signal streams into multiple output streams based on pattern matching.

```mermaid
graph TB
    subgraph "DemuxFlowFilter"
        INPUT[Packet with<br/>FlowTag regions]
        MAP[Map FlowTag regions]
        MATCH{flowName matches<br/>pattern?}
        DELEGATE[Delegate to<br/>flow-specific<br/>recorder]
    end
    
    subgraph "DemuxRegexFilter"
        INPUT2[Signal with details]
        EXTRACT[Extract fullName<br/>from details]
        REGEX{Regex search<br/>and replace}
        CATEGORY[Determine category]
        DELEGATE2[Delegate to<br/>category-specific<br/>recorder]
    end
    
    subgraph "Configuration"
        FLOW_PARAM[flowName pattern<br/>from INI file]
        REGEX_SEARCH[search regex<br/>default: '.*']
        REGEX_REPLACE[replace pattern<br/>default: '$0']
    end
    
    INPUT --> MAP
    MAP --> MATCH
    MATCH -->|Yes| DELEGATE
    
    INPUT2 --> EXTRACT
    EXTRACT --> REGEX
    REGEX --> CATEGORY
    CATEGORY --> DELEGATE2
    
    FLOW_PARAM -.-> MATCH
    REGEX_SEARCH -.-> REGEX
    REGEX_REPLACE -.-> REGEX
```

**DemuxFlowFilter** [src/inet/common/ResultFilters.cc:540-569]():
- Reads `flowName` parameter from INI configuration
- Maps packet regions with `FlowTag`
- Matches flow names against pattern (supports wildcards)
- Creates `Flow` object as details for downstream filters

**DemuxRegexFilter** [src/inet/common/ResultFilters.cc:571-637]():
- Reads `search` and `replace` regex patterns from INI
- Extracts category name from signal details using regex
- Uses `CategoryFinder` to compute category on-the-fly
- Delegates to category-specific recorders

**DemuxAppFilter** [src/inet/common/ResultFilters.cc:638]():
- Specialization of `DemuxRegexFilter`
- Default search: `"(.*)-[0-9]+"` (matches app name before index)
- Default replace: `"$1"` (extracts app name)
- Example: "VideoApp-5" → "VideoApp"

Sources: [src/inet/common/ResultFilters.cc:540-638](), [src/inet/common/ResultFilters.h:294-351]()

---

## Result Recorders

Result recorders store processed signal data to output files. Recorders receive filtered values and write them to `.sca` (scalar) or `.vec` (vector) files.

### Standard Recorders

OMNeT++ provides built-in recorders:
- **VectorRecorder**: Time-series data to `.vec` files
- **ScalarRecorder**: Single values to `.sca` files
- **HistogramRecorder**: Distribution data to `.sca` files

INET extends these with specialized recorders.

### INET Custom Recorders

```mermaid
graph TB
    subgraph "GroupCountRecorder"
        INPUT[Receive values<br/>bool/int/double/string/object]
        CONVERT[Convert to string]
        MAP["groupcounts[string]++"]
        FINISH[On finish:<br/>emit all counts<br/>as scalars]
    end
    
    subgraph "WeightedHistogramRecorder"
        INPUT2[Receive value +<br/>cWeight details]
        COLLECT[statistic->collectWeighted<br/>value, weight]
        HIST[cHistogram object]
        FINISH2[On finish:<br/>write histogram<br/>to .sca]
    end
    
    subgraph "ElapsedTimeRecorder"
        START[startTime = clock<br/>at construction]
        IGNORE[Ignore all signals]
        FINISH3[On finish:<br/>compute elapsed time<br/>emit as scalar]
    end
    
    subgraph "ChannelOwnerRecorder"
        INPUT3[Receive packet]
        OWNER[Find network node<br/>that owns packet]
        ENUM[Map to enum value]
        VEC[Write to vector<br/>with enum metadata]
        TIMER[Schedule timer<br/>to emit IDLE]
    end
    
    INPUT --> CONVERT
    CONVERT --> MAP
    MAP --> FINISH
    
    INPUT2 --> COLLECT
    COLLECT --> HIST
    HIST --> FINISH2
    
    START --> IGNORE
    IGNORE --> FINISH3
    
    INPUT3 --> OWNER
    OWNER --> ENUM
    ENUM --> VEC
    VEC --> TIMER
```

**GroupCountRecorder** [src/inet/common/ResultRecorders.cc:15-64]():
- Counts occurrences of distinct values
- Accepts any signal type (bool, int, double, string, object)
- Emits scalar for each unique value at finish
- Output format: `statName:value count`

**WeightedHistogramRecorder** [src/inet/common/ResultRecorders.cc:81-125]():
- Collects weighted samples into histogram
- Expects `cWeight` object in details parameter
- Uses `statistic->collectWeighted(value, weight)`
- Writes histogram distribution to `.sca` file

**ElapsedTimeRecorder** [src/inet/common/ResultRecorders.cc:66-79]():
- Measures wall-clock time elapsed during simulation
- Initialized at construction with `clock()`
- Ignores all incoming signals
- Emits `(clock() - startTime) / CLOCKS_PER_SEC` at finish

**ChannelOwnerRecorder** [src/inet/common/ResultRecorders.cc:127-199]():
- Records which network node currently owns the wireless channel
- Creates enum with values: `UNKNOWN`, `IDLE`, `COLLISION`, plus node names
- Emits vector with enum metadata for visualization
- Uses timer event to emit `IDLE` when transmission ends
- Extracts sender from packet or `originalSender` parameter

Sources: [src/inet/common/ResultRecorders.cc:15-199](), [src/inet/common/ResultRecorders.h:1-124]()

### Usage in INI Files

Filters and recorders are configured in INI files using `@statistic` properties:

```ini
# Simple scalar recording
**.app[*].sentPk:count

# Filter chain: packet length -> mean -> scalar
**.app[*].sentPk:vector(packetLength)
**.app[*].sentPk:mean(packetLength)

# Throughput with custom interval
**.sink.throughput:vector(throughput:interval=1.0)

# Region-based measurement with grouping
**.mac.txPk:histogram(lengthWeightedValuePerRegion(elapsedTimePerRegion):groupRegionsPerPacket:weightedMeanPerGroup)

# Demux by flow
**.demux:vector(demuxFlow:flowName="video*")
```

Sources: [src/inet/common/ResultFilters.h:1-700]()

---

## Memory Streams

INET provides efficient memory stream classes for bit/byte-level serialization. These are used for packet serialization, chunk representation, and protocol implementation.

### MemoryOutputStream

`MemoryOutputStream` provides write operations for building binary data streams [src/inet/common/MemoryOutputStream.h:20-408]().

```mermaid
graph LR
    subgraph "Data Storage"
        VEC["vector&lt;uint8_t&gt; data"]
        LEN[b length]
    end
    
    subgraph "Write Operations"
        BIT[writeBit<br/>writeBitRepeatedly<br/>writeBits]
        BYTE[writeByte<br/>writeByteRepeatedly<br/>writeBytes]
        UINT[writeUint8/16/24/32/48/64<br/>Be/Le variants]
        NET[writeMacAddress<br/>writeIpv4Address<br/>writeIpv6Address]
        OTHER[writeString<br/>writeNBitsOfUint64Be]
    end
    
    subgraph "Features"
        ALIGN[isByteAligned check]
        CAP[Configurable capacity<br/>default: 64 bytes]
        EFFICIENT[Optimized for<br/>aligned writes]
    end
    
    BIT --> VEC
    BYTE --> VEC
    UINT --> VEC
    NET --> VEC
    OTHER --> VEC
    
    VEC --> LEN
    ALIGN -.-> BYTE
    CAP -.-> VEC
    EFFICIENT -.-> BYTE
```

**Key Methods:**

| Method | Signature | Purpose |
|--------|-----------|---------|
| `writeBit` | `void writeBit(bool value)` | Write single bit |
| `writeByte` | `void writeByte(uint8_t value)` | Write byte in MSB→LSB order |
| `writeUint16Be` | `void writeUint16Be(uint16_t value)` | Write 16-bit big-endian |
| `writeUint32Le` | `void writeUint32Le(uint32_t value)` | Write 32-bit little-endian |
| `writeMacAddress` | `void writeMacAddress(MacAddress addr)` | Write MAC as 48-bit BE |
| `writeIpv4Address` | `void writeIpv4Address(Ipv4Address addr)` | Write IPv4 as 32-bit BE |
| `writeString` | `void writeString(std::string s)` | Write null-terminated string |

**Bit Alignment** [src/inet/common/MemoryOutputStream.h:46-48]():
- Writes are most efficient when byte-aligned
- Non-aligned writes require bit shifting
- Use `isByteAligned()` to check alignment

**Data Representation** [src/inet/common/MemoryOutputStream.h:31-43]():
- First bit stored in MSB of first byte
- Last bit stored in LSB of last byte (for exact bit lengths)
- Lower bits of last byte unused if not 8-bit aligned

Sources: [src/inet/common/MemoryOutputStream.h:1-413]()

### MemoryInputStream

`MemoryInputStream` provides read operations for parsing binary data streams [src/inet/common/MemoryInputStream.h:20-492]().

```mermaid
graph LR
    subgraph "Data Storage"
        VEC["const vector&lt;uint8_t&gt; data"]
        LEN[b length]
        POS[b position]
        BEYOND[bool isReadBeyondEnd_]
    end
    
    subgraph "Read Operations"
        BIT[readBit<br/>readBitRepeatedly<br/>readBits]
        BYTE[readByte<br/>readByteRepeatedly<br/>readBytes]
        UINT[readUint8/16/24/32/48/64<br/>Be/Le variants]
        NET[readMacAddress<br/>readIpv4Address<br/>readIpv6Address]
        OTHER[readString<br/>readNBitsToUint64Be]
    end
    
    subgraph "Position Management"
        GET[getPosition<br/>getRemainingLength]
        SEEK[seek to position]
        CHECK[isReadBeyondEnd]
    end
    
    VEC --> BIT
    VEC --> BYTE
    VEC --> UINT
    VEC --> NET
    VEC --> OTHER
    
    POS --> GET
    GET --> SEEK
    BEYOND --> CHECK
    
    BIT --> POS
    BYTE --> POS
```

**Key Methods:**

| Method | Return Type | Purpose |
|--------|-------------|---------|
| `readBit` | `bool` | Read single bit, advance position |
| `readByte` | `uint8_t` | Read byte in MSB→LSB order |
| `readUint16Be` | `uint16_t` | Read 16-bit big-endian |
| `readUint32Le` | `uint32_t` | Read 32-bit little-endian |
| `readMacAddress` | `MacAddress` | Read MAC as 48-bit BE |
| `readIpv4Address` | `Ipv4Address` | Read IPv4 as 32-bit BE |
| `getPosition` | `b` | Get current read position |
| `getRemainingLength` | `b` | Get unread length |
| `seek` | `void seek(b position)` | Set read position |
| `isReadBeyondEnd` | `bool` | Check if read exceeded length |

**Read Beyond End Handling** [src/inet/common/MemoryInputStream.h:50-52]():
- Reading beyond end sets `isReadBeyondEnd_` flag
- Returns default value (0, false) when beyond end
- Flag persists until reset

**Construction** [src/inet/common/MemoryInputStream.h:60-76]():
```cpp
// From vector
MemoryInputStream(const std::vector<uint8_t>& data, 
                  b length = b(-1), b position = b(0));

// From buffer
MemoryInputStream(const uint8_t *buffer, b length, 
                  b position = b(0));
```

Sources: [src/inet/common/MemoryInputStream.h:1-498](), [src/inet/common/MemoryInputStream.cc:1-10]()

### Usage Example

Memory streams are used throughout INET for protocol serialization:

```cpp
// Writing a packet header
MemoryOutputStream stream;
stream.writeUint8(version);
stream.writeUint8(headerLength);
stream.writeMacAddress(destAddr);
stream.writeMacAddress(srcAddr);
stream.writeUint16Be(etherType);
const std::vector<uint8_t>& data = stream.getData();

// Reading a packet header
MemoryInputStream stream(data);
uint8_t version = stream.readUint8();
uint8_t headerLength = stream.readUint8();
MacAddress destAddr = stream.readMacAddress();
MacAddress srcAddr = stream.readMacAddress();
uint16_t etherType = stream.readUint16Be();
```

Sources: [src/inet/common/MemoryOutputStream.h:1-413](), [src/inet/common/MemoryInputStream.h:1-498]()

---

## Physical Layer Signal Models

Physical layer signal models provide analog representations of radio transmissions. These models are used in result analysis for computing signal power, interference, and reception quality.

### Signal Analog Model Hierarchy

```mermaid
graph TB
    subgraph "Analog Model Interfaces"
        IANALOG[ISignalAnalogModel<br/>preambleDuration<br/>headerDuration<br/>dataDuration]
        INARROW[INarrowbandSignalAnalogModel<br/>centerFrequency<br/>bandwidth<br/>computeMinPower]
        ISCALAR[IScalarSignalAnalogModel<br/>power]
        IDIM[IDimensionalSignalAnalogModel<br/>IFunction power t,f]
    end
    
    subgraph "Concrete Implementations"
        NARROW[NarrowbandSignalAnalogModel<br/>Hz centerFrequency<br/>Hz bandwidth]
        SCALAR[ScalarSignalAnalogModel<br/>W power]
        DIM[DimensionalSignalAnalogModel<br/>Ptr IFunction power]
    end
    
    subgraph "Usage"
        TRANS[Transmission<br/>analogModel]
        RECV[Reception<br/>computeMinPower]
        PATHLOSS[PathLoss models<br/>access frequency,<br/>distance]
    end
    
    IANALOG -->|extends| INARROW
    INARROW -->|extends| ISCALAR
    INARROW -->|extends| IDIM
    
    NARROW -.->|implements| INARROW
    SCALAR -.->|implements| ISCALAR
    DIM -.->|implements| IDIM
    
    NARROW -->|base of| SCALAR
    NARROW -->|base of| DIM
    
    SCALAR --> TRANS
    DIM --> TRANS
    TRANS --> RECV
    TRANS --> PATHLOSS
```

Sources: [src/inet/physicallayer/wireless/common/analogmodel/common/NarrowbandSignalAnalogModel.h:1-38](), [src/inet/physicallayer/wireless/common/analogmodel/scalar/ScalarSignalAnalogModel.h:1-37](), [src/inet/physicallayer/wireless/common/analogmodel/dimensional/DimensionalSignalAnalogModel.h:1-40]()

### NarrowbandSignalAnalogModel

Base class for narrowband signals [src/inet/physicallayer/wireless/common/analogmodel/common/NarrowbandSignalAnalogModel.h:18-31]().

**Properties:**
- `Hz centerFrequency`: Center frequency of transmission
- `Hz bandwidth`: Signal bandwidth
- `simtime_t preambleDuration`: Preamble duration
- `simtime_t headerDuration`: Header duration  
- `simtime_t dataDuration`: Data duration

**Interface:**
```cpp
virtual Hz getCenterFrequency() const = 0;
virtual Hz getBandwidth() const = 0;
virtual W computeMinPower(simtime_t startTime, simtime_t endTime) const = 0;
```

Sources: [src/inet/physicallayer/wireless/common/analogmodel/common/NarrowbandSignalAnalogModel.h:1-38]()

### ScalarSignalAnalogModel

Simplest analog model using constant power [src/inet/physicallayer/wireless/common/analogmodel/scalar/ScalarSignalAnalogModel.h:18-30]().

**Properties:**
- `W power`: Constant transmission power

**Usage:**
- Used by `ScalarRadioMedium` module
- Efficient for simulations not requiring detailed power variation
- Single power value for entire transmission

**computeMinPower Implementation:**
```cpp
W computeMinPower(simtime_t startTime, simtime_t endTime) const override { 
    return power; 
}
```

Sources: [src/inet/physicallayer/wireless/common/analogmodel/scalar/ScalarSignalAnalogModel.h:1-37]()

### DimensionalSignalAnalogModel

Advanced analog model with power as function of time and frequency [src/inet/physicallayer/wireless/common/analogmodel/dimensional/DimensionalSignalAnalogModel.h:21-32]().

**Properties:**
- `Ptr<const IFunction<WpHz, Domain<simsec, Hz>>> power`: Power spectral density function

**Usage:**
- Used by `DimensionalRadioMedium` module
- Models power variation over time and frequency
- Enables accurate interference computation

**computeMinPower Implementation:**
Evaluates minimum of power function over time/frequency domain.

Sources: [src/inet/physicallayer/wireless/common/analogmodel/dimensional/DimensionalSignalAnalogModel.h:1-40]()

### Radio Medium Modules

```mermaid
graph TB
    subgraph "Radio Medium Types"
        UD[UnitDiskRadioMedium<br/>signalAnalogRepresentation<br/>= 'unitDisk']
        SCALAR[ScalarRadioMedium<br/>signalAnalogRepresentation<br/>= 'scalar']
        DIM[DimensionalRadioMedium<br/>signalAnalogRepresentation<br/>= 'dimensional']
    end
    
    subgraph "Characteristics"
        UD_CHAR[Simple distance-based<br/>Fast, predictable<br/>Communication/interference/detection ranges]
        SCALAR_CHAR[Constant power model<br/>More accurate than UnitDisk<br/>Path loss models]
        DIM_CHAR[Time/frequency power functions<br/>Most accurate<br/>Detailed interference]
    end
    
    subgraph "Use Cases"
        UD_USE[Simple protocol testing<br/>Large-scale networks<br/>Deterministic behavior]
        SCALAR_USE[Standard simulations<br/>Balanced accuracy/speed<br/>Most common choice]
        DIM_USE[Physical layer research<br/>Frequency-selective fading<br/>Detailed analysis]
    end
    
    UD --> UD_CHAR
    UD_CHAR --> UD_USE
    
    SCALAR --> SCALAR_CHAR
    SCALAR_CHAR --> SCALAR_USE
    
    DIM --> DIM_CHAR
    DIM_CHAR --> DIM_USE
```

Sources: [src/inet/physicallayer/wireless/common/medium/UnitDiskRadioMedium.ned:1-25](), [src/inet/physicallayer/wireless/common/medium/ScalarRadioMedium.ned:1-25](), [src/inet/physicallayer/wireless/common/medium/DimensionalRadioMedium.ned:1-24]()

---

## Path Loss Models

Path loss models compute signal attenuation as a function of distance and frequency. These are used by the radio medium to determine received signal power.

### Path Loss Model Hierarchy

```mermaid
graph TB
    subgraph "Base Classes"
        IPATHLOSS[IPathLoss interface<br/>computePathLoss<br/>computeRange]
        PATHLOSS_BASE[PathLossBase<br/>default implementation]
    end
    
    subgraph "Free Space Models"
        FREESPACE[FreeSpacePathLoss<br/>Friis formula<br/>alpha, systemLoss]
    end
    
    subgraph "Ground Reflection Models"
        TWORAY[TwoRayGroundReflection<br/>Height-based<br/>crossover distance]
        TWORAY_INT[TwoRayInterference<br/>Phase interference<br/>epsilon_r, polarization]
    end
    
    subgraph "Other Models"
        LOGNORMAL[LogNormalShadowing<br/>Random shadowing<br/>sigma parameter]
        RICIAN[RicianFading<br/>K-factor]
        RAYLEIGH[RayleighFading<br/>Fast fading]
    end
    
    IPATHLOSS --> PATHLOSS_BASE
    PATHLOSS_BASE --> FREESPACE
    PATHLOSS_BASE --> TWORAY
    PATHLOSS_BASE --> TWORAY_INT
    PATHLOSS_BASE --> LOGNORMAL
    PATHLOSS_BASE --> RICIAN
    PATHLOSS_BASE --> RAYLEIGH
```

Sources: [src/inet/physicallayer/wireless/common/base/packetlevel/PathLossBase.cc:1-32]()

### TwoRayGroundReflection

Models ground reflection with height-dependent path loss [src/inet/physicallayer/wireless/common/pathloss/TwoRayGroundReflection.cc:45-79]().

**Algorithm:**
1. Compute crossover distance: `d_c = (4 * π * h_t * h_r) / λ`
2. If `d < d_c`: Use free space path loss
3. If `d >= d_c`: Use two-ray formula: `loss = (h_t² * h_r²) / (d⁴ * L)`

**Parameters:**
- `physicalEnvironmentModule`: Reference to ground model
- `alpha`: Path loss exponent (inherited from base)
- `systemLoss`: System loss factor

**Usage:**
```ned
*.radioMedium.pathLoss.typename = "TwoRayGroundReflection"
*.radioMedium.pathLoss.physicalEnvironmentModule = "physicalEnvironment"
```

Sources: [src/inet/physicallayer/wireless/common/pathloss/TwoRayGroundReflection.cc:1-85]()

### TwoRayInterference

Advanced two-ray model with interference [src/inet/physicallayer/wireless/common/pathloss/TwoRayInterference.cc:51-101]().

**Formula** (from Jakes, 1974):
```
P_r = P_t * G_t * G_r * (λ/(4πd_los))² * |1 + Γ*e^(iφ)|²
```

Where:
- `φ = 2π(d_refl - d_los)/λ`: Phase difference
- `Γ`: Reflection coefficient (depends on polarization and ε_r)
- `d_los`: Direct distance
- `d_refl`: Reflection path distance

**Reflection Coefficients:**
- Horizontal polarization: `Γ = (sin(θ) - √(ε_r - cos²(θ))) / (sin(θ) + √(ε_r - cos²(θ)))`
- Vertical polarization: `Γ = (-ε_r*sin(θ) + √(ε_r - cos²(θ))) / (ε_r*sin(θ) + √(ε_r - cos²(θ)))`

**Parameters:**
- `epsilon_r`: Relative permittivity of ground (default 1.0)
- `polarization`: "horizontal" or "vertical"

Sources: [src/inet/physicallayer/wireless/common/pathloss/TwoRayInterference.cc:1-136]()

### PathLossBase Default Implementation

Provides default computation using frequency and distance [src/inet/physicallayer/wireless/common/base/packetlevel/PathLossBase.cc:19-27]():

```cpp
double PathLossBase::computePathLoss(const ITransmission *transmission, 
                                      const IArrival *arrival) const
{
    auto analogModel = check_and_cast<const INarrowbandSignalAnalogModel *>(
        transmission->getAnalogModel());
    mps propagationSpeed = transmission->getMedium()
        ->getPropagation()->getPropagationSpeed();
    Hz centerFrequency = analogModel->getCenterFrequency();
    m distance = m(arrival->getStartPosition().distance(
        transmission->getStartPosition()));
    return computePathLoss(propagationSpeed, centerFrequency, distance);
}
```

Extracts:
1. Center frequency from `INarrowbandSignalAnalogModel`
2. Propagation speed from medium
3. Distance from transmission/arrival positions
4. Delegates to frequency/distance-based computation

Sources: [src/inet/physicallayer/wireless/common/base/packetlevel/PathLossBase.cc:1-32]()

---

## Reception Quality Computation

The physical layer uses analog models to compute reception quality metrics.

### Minimum Signal Power Computation

Used for SINR and BER calculations [src/inet/physicallayer/wireless/common/base/packetlevel/NarrowbandReceiverBase.cc:54-72]().

```mermaid
graph TB
    subgraph "Reception Decision"
        LISTENING[IListening<br/>centerFrequency<br/>bandwidth]
        RECEPTION[IReception<br/>analogModel<br/>startPosition]
        INTERFERENCE[IInterference<br/>noise + interferers]
    end
    
    subgraph "Frequency Check"
        CHECK_FREQ{centerFrequency<br/>matches?}
        CHECK_BW{bandwidth<br/>sufficient?}
        IMPOSSIBLE[Reception impossible]
    end
    
    subgraph "Power Computation"
        ANALOG[INarrowbandSignalAnalogModel]
        MIN_POWER[computeMinPower<br/>startTime, endTime]
        RESULT[W minReceptionPower]
    end
    
    subgraph "SINR Computation"
        NOISE[Compute noise power]
        INTF[Compute interference]
        SINR[SINR = signal/<br/>noise + interference]
        DECISION[Reception decision<br/>success/failure]
    end
    
    RECEPTION --> CHECK_FREQ
    LISTENING --> CHECK_FREQ
    CHECK_FREQ -->|No| IMPOSSIBLE
    CHECK_FREQ -->|Yes| CHECK_BW
    CHECK_BW -->|No| IMPOSSIBLE
    CHECK_BW -->|Yes| ANALOG
    
    ANALOG --> MIN_POWER
    MIN_POWER --> RESULT
    RESULT --> SINR
    INTERFERENCE --> NOISE
    INTERFERENCE --> INTF
    NOISE --> SINR
    INTF --> SINR
    SINR --> DECISION
```

**ReceptionMinSignalPowerFilter** [src/inet/common/ResultFilters.cc:164-174]():
```cpp
void ReceptionMinSignalPowerFilter::receiveSignal(
    cResultFilter *prev, simtime_t_cref t, cObject *object, cObject *details)
{
#ifdef INET_WITH_PHYSICALLAYERWIRELESSCOMMON
    if (auto reception = dynamic_cast<inet::physicallayer::ReceptionBase *>(object)) {
        W minReceptionPower = check_and_cast<const INarrowbandSignalAnalogModel *>(
            reception->getAnalogModel())
            ->computeMinPower(reception->getStartTime(), reception->getEndTime());
        fire(this, t, minReceptionPower.get(), details);
    }
#endif
}
```

This filter extracts minimum reception power for result recording and analysis.

Sources: [src/inet/physicallayer/wireless/common/base/packetlevel/NarrowbandReceiverBase.cc:1-87](), [src/inet/common/ResultFilters.cc:164-174]()

---

## Summary

The result processing and analysis system provides:

1. **Flexible Filter Pipeline**: Over 50 filters for transforming signal data including packet validation, time measurement, rate computation, and statistical analysis

2. **Custom Recorders**: Specialized recorders for group counting, weighted histograms, elapsed time, and channel ownership tracking

3. **Memory Streams**: Efficient bit/byte-level serialization with support for network addresses and arbitrary bit widths

4. **Physical Layer Models**: Scalar and dimensional signal representations with path loss models for accurate wireless simulation

This infrastructure enables comprehensive analysis of network behavior from application-level metrics to physical layer characteristics.

---

