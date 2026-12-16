<!-- source: DeepWiki mcp.deepwiki.com · repo OISF/suricata · page 3 Packet Processing Pipeline · fetched 2026-11-19 -->

# Packet Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [etc/schema.json](etc/schema.json)
- [plugins/napatech/util-napatech.c](plugins/napatech/util-napatech.c)
- [plugins/pfring/source-pfring.c](plugins/pfring/source-pfring.c)
- [src/app-layer-htp-body.c](src/app-layer-htp-body.c)
- [src/app-layer-htp-body.h](src/app-layer-htp-body.h)
- [src/app-layer.c](src/app-layer.c)
- [src/app-layer.h](src/app-layer.h)
- [src/counters.c](src/counters.c)
- [src/counters.h](src/counters.h)
- [src/decode.c](src/decode.c)
- [src/decode.h](src/decode.h)
- [src/flow-bypass.c](src/flow-bypass.c)
- [src/flow-bypass.h](src/flow-bypass.h)
- [src/flow-hash.c](src/flow-hash.c)
- [src/flow-hash.h](src/flow-hash.h)
- [src/flow-manager.c](src/flow-manager.c)
- [src/flow-util.c](src/flow-util.c)
- [src/flow-util.h](src/flow-util.h)
- [src/flow-worker.c](src/flow-worker.c)
- [src/flow.c](src/flow.c)
- [src/flow.h](src/flow.h)
- [src/runmode-af-packet.c](src/runmode-af-packet.c)
- [src/source-af-packet.c](src/source-af-packet.c)
- [src/source-af-packet.h](src/source-af-packet.h)
- [src/source-af-xdp.c](src/source-af-xdp.c)
- [src/stream-tcp-list.c](src/stream-tcp-list.c)
- [src/stream-tcp-private.h](src/stream-tcp-private.h)
- [src/stream-tcp-reassemble.c](src/stream-tcp-reassemble.c)
- [src/stream-tcp-reassemble.h](src/stream-tcp-reassemble.h)
- [src/stream-tcp-sack.c](src/stream-tcp-sack.c)
- [src/stream-tcp-sack.h](src/stream-tcp-sack.h)
- [src/stream-tcp-util.c](src/stream-tcp-util.c)
- [src/stream-tcp.c](src/stream-tcp.c)
- [src/stream-tcp.h](src/stream-tcp.h)
- [src/tests/stream-tcp-reassemble.c](src/tests/stream-tcp-reassemble.c)
- [src/tests/stream-tcp.c](src/tests/stream-tcp.c)
- [src/util-ebpf.c](src/util-ebpf.c)
- [src/util-ebpf.h](src/util-ebpf.h)
- [src/util-streaming-buffer.c](src/util-streaming-buffer.c)
- [src/util-streaming-buffer.h](src/util-streaming-buffer.h)

</details>



## Purpose and Scope

This document describes the complete packet processing pipeline in Suricata, from the moment a packet is captured from the network interface until it reaches the detection engine. The pipeline consists of several sequential stages: packet capture, decoding, flow management, defragmentation, TCP stream reassembly, and application layer parsing.

For details on specific packet capture methods (AF_PACKET, DPDK, XDP), see [Packet Capture Methods](#3.1). For information about the detection engine that processes packets after this pipeline, see [Detection Engine Framework](#4.1). For application layer protocol parsers, see [Application Layer Parsing](#5).

## Pipeline Overview

The packet processing pipeline transforms raw network data into structured protocol information that the detection engine can inspect. Each packet traverses multiple stages:

1. **Packet Capture**: Raw packet data is acquired from network interfaces
2. **Packet Decoding**: Protocol headers are parsed (Ethernet → IP → TCP/UDP)
3. **Flow Lookup**: Packet is associated with an existing flow or a new flow is created
4. **Defragmentation**: IP fragments are reassembled (if needed)
5. **TCP Reassembly**: TCP segments are reordered and reassembled into streams
6. **Application Layer**: Protocol detection and parsing extracts application data
7. **Detection Handoff**: Processed packet/flow data is passed to detection engine

Sources: [src/decode.c:1-100](), [src/flow-hash.c:1-100](), [src/stream-tcp.c:1-100](), [src/app-layer.c:1-100]()

## Complete Pipeline Flow

```mermaid
flowchart TB
    START["Network Interface"]
    
    subgraph CAPTURE["Packet Capture Stage"]
        AFPACKET["AF_PACKET<br/>TPACKET_V3 Ring"]
        XDP["XDP/eBPF<br/>Kernel Bypass"]
        DPDK["DPDK<br/>Poll Mode"]
        PCAP["libpcap<br/>Standard"]
    end
    
    subgraph POOL["Memory Management"]
        PKTPOOL["PacketPoolGetPacket()<br/>Packet allocation"]
        PKTINIT["PacketInit()<br/>Structure setup"]
    end
    
    subgraph DECODE["Packet Decode Stage"]
        L2DEC["DecodeEthernet()<br/>Layer 2 parsing"]
        L3DEC["DecodeIPV4()/DecodeIPV6()<br/>Layer 3 parsing"]
        L4DEC["DecodeTCP()/DecodeUDP()<br/>Layer 4 parsing"]
    end
    
    subgraph FLOW["Flow Management Stage"]
        FLOWHASH["FlowGetFromFlowKey()<br/>5-tuple hash lookup"]
        FLOWCREATE["FlowGetUsedFlow()<br/>Create new flow"]
        FLOWUPDATE["Flow update<br/>timestamps, flags"]
    end
    
    subgraph DEFRAG["IP Defragmentation"]
        FRAGCHECK{"Fragmented?"}
        DEFRAGDO["DefragInsertFrag()<br/>Reassemble fragments"]
    end
    
    subgraph STREAM["TCP Stream Stage"]
        TCPCHECK{"TCP Protocol?"}
        STREAMTCP["StreamTcp()<br/>Main TCP handler"]
        REASSEMBLE["StreamTcpReassembleHandleSegment()<br/>Segment ordering"]
        STREAMINGBUF["StreamingBuffer<br/>Data storage"]
    end
    
    subgraph APPLAYER["Application Layer Stage"]
        PROTODETECT["AppLayerProtoDetectGetProto()<br/>Protocol detection"]
        PARSERINVOKE["AppLayerParserParse()<br/>Parser invocation"]
        TXCREATE["Transaction creation<br/>AppLayerTxData"]
    end
    
    subgraph DETECT["Detection Handoff"]
        DETECTENG["Detect()<br/>Detection engine"]
    end
    
    START --> CAPTURE
    CAPTURE --> PKTPOOL
    PKTPOOL --> PKTINIT
    PKTINIT --> L2DEC
    
    L2DEC --> L3DEC
    L3DEC --> FRAGCHECK
    FRAGCHECK -->|Yes| DEFRAGDO
    FRAGCHECK -->|No| L4DEC
    DEFRAGDO --> L4DEC
    
    L4DEC --> FLOWHASH
    FLOWHASH -->|Found| FLOWUPDATE
    FLOWHASH -->|Not Found| FLOWCREATE
    FLOWCREATE --> FLOWUPDATE
    
    FLOWUPDATE --> TCPCHECK
    TCPCHECK -->|Yes| STREAMTCP
    TCPCHECK -->|No| DETECTENG
    
    STREAMTCP --> REASSEMBLE
    REASSEMBLE --> STREAMINGBUF
    STREAMINGBUF --> PROTODETECT
    
    PROTODETECT --> PARSERINVOKE
    PARSERINVOKE --> TXCREATE
    TXCREATE --> DETECTENG
```

**Pipeline Flow Diagram**: Shows the complete packet processing path from network interface through detection engine handoff, with major function calls and data structures.

Sources: [src/decode.c:186-218](), [src/flow-hash.c:161-280](), [src/stream-tcp.c:1-100](), [src/stream-tcp-reassemble.c:744-848](), [src/app-layer.c:137-232]()

## Key Data Structures

### Packet Structure

The `Packet` structure [src/decode.h:500-686]() is the central data container throughout the pipeline. It contains:

- Source/destination addresses and ports (lines 505-522)
- Protocol layer pointers: `PacketL2`, `PacketL3`, `PacketL4` (lines 599-601)
- Flow pointer (line 546)
- Payload data pointer and length (lines 605-606)
- Flags, timestamps, and metadata (lines 544, 555, 643)
- Thread profiling data (line 669)

```mermaid
graph LR
    subgraph PacketStructure["Packet (decode.h:500)"]
        ADDRS["src/dst<br/>Address"]
        PORTS["sp/dp<br/>Port"]
        L2["l2<br/>PacketL2"]
        L3["l3<br/>PacketL3"]
        L4["l4<br/>PacketL4"]
        FLOW["flow<br/>Flow*"]
        PAYLOAD["payload<br/>uint8_t*"]
        FLAGS["flags<br/>uint32_t"]
    end
    
    L2 --> ETHH["ethh<br/>EthernetHdr*"]
    L3 --> IPH["ip4h/ip6h<br/>IPV4Hdr*/IPV6Hdr*"]
    L4 --> TCPH["tcph/udph<br/>TCPHdr*/UDPHdr*"]
    FLOW --> FLOWSTRUCT["Flow structure<br/>session state"]
```

**Packet Structure Components**: Core packet structure and its relationships to protocol headers and flow state.

Sources: [src/decode.h:500-686](), [src/decode.h:414-482]()

### Flow Structure

The `Flow` structure [src/flow.h:1-686]() maintains bidirectional session state:

- 5-tuple keys (addresses, ports, protocol)
- Flow timestamps: `lastts`, `startts`
- Protocol context pointer: `protoctx` (points to `TcpSession` for TCP)
- Application layer parser state: `alparser`
- Flow state: `flow_state` (NEW, ESTABLISHED, CLOSED, etc.)
- Flow flags for tracking detection, bypass, timeouts

Sources: [src/flow.h:1-300](), [src/flow.c:1-100]()

### TCP Session Structure

The `TcpSession` structure [src/stream-tcp-private.h:1-500]() manages TCP connection state:

- Client and server `TcpStream` structures
- TCP state machine state
- Reassembly configuration and depth settings
- Application layer protocol information

The `TcpStream` structure contains:
- `StreamingBuffer sb` for reassembled data
- Segment tree: `seg_tree` (Red-Black tree of `TcpSegment`)
- Sequence tracking: `base_seq`, `last_ack`, `next_seq`
- Stream flags for detection, reassembly status

Sources: [src/stream-tcp-private.h:1-500]()

## Pipeline Stage Details

### Stage 1: Packet Capture

Packets enter Suricata through various capture mechanisms (detailed in [Packet Capture Methods](#3.1)). The capture thread acquires raw packet data and obtains a `Packet` structure from the packet pool:

```mermaid
sequenceDiagram
    participant CAP as Capture Thread
    participant POOL as PacketPool
    participant RING as Ring Buffer
    participant DEC as Decode Thread
    
    CAP->>RING: Poll for packets
    RING-->>CAP: Raw packet data
    CAP->>POOL: PacketPoolGetPacket()
    POOL-->>CAP: Packet structure
    CAP->>CAP: Copy packet data
    CAP->>CAP: Set timestamp, datalink
    CAP->>DEC: Enqueue packet
```

**Capture to Decode Flow**: Packet acquisition and initial setup before decoding.

For AF_PACKET capture, the main loop is in `ReceiveAFPLoop()` [src/source-af-packet.c:364]():
- Polls the TPACKET ring buffer
- Obtains packets from `PacketPoolGetPacket()`
- Copies packet data into the `Packet` structure
- Sets metadata (timestamp, interface, datalink type)
- Passes to decode thread

Sources: [src/source-af-packet.c:360-390](), [src/tmqh-packetpool.h:1-50]()

### Stage 2: Packet Decoding

The decode stage parses protocol headers in layers. Entry point is the capture-method-specific decode function (e.g., `DecodeAFP()` [src/source-af-packet.c:366]() for AF_PACKET).

**Layer 2 Decoding**: `DecodeEthernet()` [src/decode-ethernet.c]()
- Parses Ethernet header (14 bytes)
- Handles VLAN tags (802.1Q, QinQ)
- Sets `p->l2.type = PACKET_L2_ETHERNET`
- Sets `p->l2.hdrs.ethh` pointer
- Calls layer 3 decoder based on EtherType

**Layer 3 Decoding**: `DecodeIPV4()` / `DecodeIPV6()` [src/decode-ipv4.c](), [src/decode-ipv6.c]()
- Validates IP header length and checksum
- Extracts source/destination addresses
- Handles IP options and extension headers
- Sets `p->l3.type` and `p->l3.hdrs.ip4h/ip6h`
- Processes fragmentation flags
- Calls layer 4 decoder based on protocol field

**Layer 4 Decoding**: `DecodeTCP()` / `DecodeUDP()` [src/decode-tcp.c](), [src/decode-udp.c]()
- Parses transport header
- Validates checksum (if enabled)
- Extracts ports
- Sets `p->l4.type` and `p->l4.hdrs.tcph/udph`
- For TCP: parses TCP options, flags
- Sets payload pointer and length

After all decoding: `PacketDecodeFinalize()` [src/decode.c:236-241]() updates statistics.

Sources: [src/decode.c:186-218](), [src/decode-ethernet.c](), [src/decode-ipv4.c](), [src/decode-tcp.c]()

### Stage 3: Flow Management

Every packet is associated with a flow using a 5-tuple hash lookup. The main function is `FlowGetFromFlowKey()` [src/flow-hash.c:161-280]().

**Flow Hash Calculation**:
- Computes hash from addresses, ports, protocol, VLAN, recursion level
- For IPv4: uses `FlowHashKey4` structure [src/flow-hash.c:87-100]()
- For IPv6: uses `FlowHashKey6` structure [src/flow-hash.c:102-115]()
- Hash function: `hashword()` from lookup3 algorithm
- Hash is modulo'd to bucket count

**Flow Lookup Process**:
```mermaid
flowchart TB
    PKT["Packet with<br/>5-tuple"]
    HASH["Compute flow hash<br/>FlowGetIpPairProtoHash()"]
    BUCKET["Get flow bucket<br/>flow_hash[hash]"]
    LOCK["Acquire bucket lock<br/>FBLOCK_LOCK()"]
    
    SEARCH["Search bucket list<br/>Compare 5-tuple"]
    
    FOUND{"Flow found?"}
    UPDATE["Update flow<br/>lastts, flags"]
    CREATE["FlowGetUsedFlow()<br/>Allocate new flow"]
    INIT["FlowInit()<br/>Initialize flow"]
    INSERT["Insert in bucket"]
    
    PKT --> HASH
    HASH --> BUCKET
    BUCKET --> LOCK
    LOCK --> SEARCH
    SEARCH --> FOUND
    FOUND -->|Yes| UPDATE
    FOUND -->|No| CREATE
    CREATE --> INIT
    INIT --> INSERT
    UPDATE --> UNLOCK["Release lock"]
    INSERT --> UNLOCK
```

**Flow Lookup and Creation**: Hash-based flow table lookup and new flow allocation.

**Flow Creation** [src/flow-hash.c:332-499]():
- Attempts to get flow from spare pool
- If pool empty, may evict least-recently-used flow
- Initializes flow with packet 5-tuple
- Sets flow state to `FLOW_STATE_NEW`
- Calls `FlowInitConfig()` to set timeouts

**Flow Update**:
- Updates `lastts` with packet timestamp
- Sets direction flags: `FLOW_TO_SRC_SEEN`, `FLOW_TO_DST_SEEN`
- Updates packet counts, byte counts

Sources: [src/flow-hash.c:161-280](), [src/flow-hash.c:87-115](), [src/flow.c:200-350]()

### Stage 4: IP Defragmentation

If an IPv4 packet is fragmented (MF flag set or fragment offset != 0), it enters the defragmentation engine [src/defrag-hash.c]().

**Defragmentation Process**:
- `Defrag()` [src/defrag.c:400-500]() is the main entry point
- Fragments are stored in a hash table keyed by (src, dst, IP ID, protocol)
- `DefragInsertFrag()` adds fragment to reassembly buffer
- When all fragments arrive, `DefragReassemblePacket()` creates reassembled packet
- Reassembled packet continues through pipeline

For non-fragmented packets or after reassembly, processing continues to Layer 4 handling.

Sources: [src/defrag-hash.c](), [src/defrag.c:400-500]()

### Stage 5: TCP Stream Reassembly

TCP packets require special handling to maintain connection state and reassemble the byte stream. This is one of the most complex stages.

**TCP Processing Entry Point**: `StreamTcp()` [src/stream-tcp.c:5957-6800]()

This function:
1. Gets or creates `TcpSession` from `p->flow->protoctx`
2. Updates TCP metrics and timestamps
3. Validates TCP checksum (if enabled)
4. Validates sequence/acknowledgment numbers
5. Calls state-specific handler via `StreamTcpStateDispatch()` [src/stream-tcp.c:215-216]()
6. Processes TCP options (timestamps, SACK, window scaling)

**TCP State Machine**:
The state machine handles connection establishment, data transfer, and teardown:
- `TCP_NONE`: Initial state
- `TCP_SYN_SENT`: After SYN sent
- `TCP_SYN_RECV`: After SYN received
- `TCP_ESTABLISHED`: Connection established
- `TCP_FIN_WAIT1`, `TCP_FIN_WAIT2`, `TCP_CLOSING`, `TCP_CLOSE_WAIT`: Connection closing
- `TCP_LAST_ACK`, `TCP_TIME_WAIT`, `TCP_CLOSED`: Final states

Each state has a handler function (e.g., `StreamTcpPacketStateEstablished()` [src/stream-tcp.c:3500-4000]()).

**Segment Reassembly**: `StreamTcpReassembleHandleSegment()` [src/stream-tcp-reassemble.c:744-1000]()

```mermaid
flowchart TB
    SEG["TCP Segment<br/>with payload"]
    
    CHECK1["Check reassembly depth<br/>StreamTcpReassembleCheckDepth()"]
    GETSEQ["Normalize sequence number<br/>Adjust for base_seq"]
    
    CHECK2["Check for overlap<br/>with existing segments"]
    
    INSERT["Insert into segment tree<br/>RB_INSERT(TCPSEG)"]
    SBBUF["Store data in StreamingBuffer<br/>StreamingBufferAppend()"]
    
    APPCALL{"App layer<br/>enabled?"}
    APPPARSE["AppLayerHandleTCPData()<br/>Parse application data"]
    
    SEG --> CHECK1
    CHECK1 --> GETSEQ
    GETSEQ --> CHECK2
    CHECK2 --> INSERT
    INSERT --> SBBUF
    SBBUF --> APPCALL
    APPCALL -->|Yes| APPPARSE
    APPCALL -->|No| DONE["Done"]
    APPPARSE --> DONE
```

**TCP Reassembly Process**: Segment insertion and application layer invocation.

The reassembly engine:
1. Gets a `TcpSegment` from the pool [src/stream-tcp-reassemble.c:845]()
2. Validates segment against reassembly depth limits
3. Handles sequence number wrapping
4. Detects and handles overlapping segments
5. Inserts segment into Red-Black tree (`seg_tree`) ordered by sequence number
6. Stores data in `StreamingBuffer` [src/util-streaming-buffer.c]()
7. Invokes application layer parser if data is available

**StreamingBuffer** [src/util-streaming-buffer.c:1-200]():
- Manages reassembled stream data
- Uses regions for efficient gap handling
- Supports sliding window for memory efficiency
- Provides consecutive data ranges for parsing

Sources: [src/stream-tcp.c:5957-6800](), [src/stream-tcp.c:215-216](), [src/stream-tcp-reassemble.c:744-1000](), [src/util-streaming-buffer.c:1-200]()

### Stage 6: Application Layer Processing

Once TCP streams are reassembled, application layer protocols are detected and parsed. Entry point is `AppLayerHandleTCPData()` [src/app-layer.c:1000-1200]().

**Protocol Detection**: `AppLayerProtoDetectGetProto()` [src/app-layer-detect-proto.c]()
- Examines initial bytes of stream
- Uses pattern matching and port-based heuristics
- Supports both ToServer and ToClient directions
- Once detected, stores protocol in `f->alproto`

**Parser Invocation**: `AppLayerParserParse()` [src/app-layer-parser.c:1200-1400]()
- Looks up parser for detected protocol
- Calls protocol-specific parsing function
- Creates transactions (e.g., HTTP request/response pairs)
- Updates `AppLayerParserState` with parse progress

**Transaction Management**:
- Each protocol parser creates `AppLayerTxData` structures
- Transactions represent logical protocol units
- Detection engine inspects transactions for rule matching
- Transactions tracked for logging and detection state

```mermaid
graph TB
    subgraph Detection["Protocol Detection"]
        PROBESTART["Check if detection needed"]
        PROBETS["ProbeTS()<br/>ToServer data"]
        PROBETC["ProbeTC()<br/>ToClient data"]
        DETECTED["Store alproto in flow"]
    end
    
    subgraph Parsing["Protocol Parsing"]
        GETPARSER["Get parser functions<br/>AppLayerParserGetFunctions()"]
        PARSEINVOKE["Invoke ParseTS/ParseTC"]
        STATEUPDATE["Update parser state"]
    end
    
    subgraph Transaction["Transaction Management"]
        TXALLOC["Allocate transaction"]
        TXDATA["Create AppLayerTxData"]
        TXFLAGS["Set tx flags, log flags"]
    end
    
    PROBESTART --> PROBETS
    PROBESTART --> PROBETC
    PROBETS --> DETECTED
    PROBETC --> DETECTED
    DETECTED --> GETPARSER
    
    GETPARSER --> PARSEINVOKE
    PARSEINVOKE --> STATEUPDATE
    STATEUPDATE --> TXALLOC
    
    TXALLOC --> TXDATA
    TXDATA --> TXFLAGS
```

**Application Layer Processing Flow**: Protocol detection, parsing, and transaction creation.

Common parsers include:
- HTTP: `HTPState` [src/app-layer-htp.c]() using libhtp library
- TLS: TLS certificate and handshake parsing [src/app-layer-ssl.c]()
- DNS: Query/response parsing [src/app-layer-dns-common.c]()
- SMB: SMB protocol (Rust implementation) [rust/src/smb/]()
- QUIC: QUIC decryption and parsing (Rust) [rust/src/quic/]()

Sources: [src/app-layer.c:1000-1200](), [src/app-layer-parser.c:1200-1400](), [src/app-layer-detect-proto.c]()

## Memory Management in the Pipeline

Memory efficiency is critical for high-performance packet processing:

**Packet Pool** [src/tmqh-packetpool.c]():
- Pre-allocated pool of `Packet` structures
- Thread-local caching for lock-free access
- Packets recycled after processing

**Flow Pool** [src/flow-spare-pool.c]():
- Spare pool of `Flow` structures
- Reduces allocation overhead
- Emergency mode evicts flows under memory pressure

**TCP Segment Pool** [src/stream-tcp-reassemble.c:260-308]():
- Pool of `TcpSegment` structures
- Thread-specific pools via `PoolThread`
- Allocation function: `TcpSegmentPoolAlloc()` [src/stream-tcp-reassemble.c:260-308]()

**StreamingBuffer** [src/util-streaming-buffer.c]():
- Configurable memory callbacks: `Calloc`, `Realloc`, `Free`
- Memory cap enforcement: `StreamTcpReassembleCheckMemcap()` [src/stream-tcp-reassemble.c:163-177]()
- Sliding window for bounded memory usage

```mermaid
graph TB
    subgraph Pools["Memory Pools"]
        PKTPOOL["Packet Pool<br/>PacketPool"]
        FLOWPOOL["Flow Spare Pool<br/>FlowSparePool"]
        SEGPOOL["Segment Pool<br/>PoolThread"]
    end
    
    subgraph Allocation["Allocation Path"]
        REQ["Processing thread<br/>needs object"]
        CACHE["Check thread cache"]
        GETPOOL["Get from pool"]
        ALLOC["SCMalloc()<br/>if pool empty"]
    end
    
    subgraph MemCap["Memory Cap Enforcement"]
        CHECK["Check memcap<br/>StreamTcpCheckMemcap()"]
        EMERGENCY["Enter emergency mode<br/>if exceeded"]
        EVICT["Evict flows<br/>FlowForceReassemblyForHash()"]
    end
    
    REQ --> CACHE
    CACHE -->|Miss| GETPOOL
    GETPOOL -->|Empty| ALLOC
    ALLOC --> CHECK
    CHECK -->|Exceeded| EMERGENCY
    EMERGENCY --> EVICT
```

**Memory Management Architecture**: Pool-based allocation with memory cap enforcement.

Memory caps configured in `suricata.yaml`:
- `stream.memcap`: Total TCP session memory
- `stream.reassembly.memcap`: TCP reassembly memory
- `flow.memcap`: Flow table memory

Sources: [src/tmqh-packetpool.c:1-100](), [src/flow-spare-pool.c:1-100](), [src/stream-tcp-reassemble.c:104-203](), [src/stream-tcp.c:268-306]()

## Threading and Parallelism

The pipeline supports multiple threading models:

**Thread Module (TM) Architecture**:
- Each stage can run in separate threads
- Queues connect stages: `PacketQueue` [src/packet-queue.h]()
- Thread types: capture, decode, stream, detect, output

**Workers Mode** (most common):
- Single worker thread processes all stages for assigned packets
- Worker owns flows via flow hash partitioning
- Minimizes thread synchronization
- Function: `FlowWorkerThreadFunc()` [src/flow-worker.c:400-600]()

**Autofp Mode**:
- Separate capture/decode and detect threads
- Flows distributed to workers based on hash
- More flexible CPU assignment

Sources: [src/tm-threads.c](), [src/flow-worker.c:1-100]()

## Performance Optimizations

**Zero-Copy Packet Capture**:
- AF_PACKET TPACKET_V3 uses memory-mapped ring buffer
- Kernel writes directly to userspace memory
- No memcpy in capture path

**Flow Hash Optimization**:
- Hash precomputed and stored in `p->flow_hash`
- Symmetric hashing ensures bidirectional packets hash same
- Lock striping: separate locks per hash bucket

**Bypass Mechanisms**:
- eBPF/XDP flow bypass at kernel level [src/util-ebpf.c]()
- Offload established flows to avoid repeated processing
- Function: `FlowBypassedTimeout()` [src/flow-manager.c:224-274]()

**Segment Tree**:
- Red-Black tree for efficient segment lookup
- O(log n) insertion and search
- Handles out-of-order segments efficiently

Sources: [src/source-af-packet.c:612-700](), [src/flow-hash.c:118-160](), [src/util-ebpf.c:1-100]()

## Exception Handling and Error Policies

The pipeline implements exception policies for error conditions:

**Stream Memory Cap** [src/stream-tcp.c:274-280]():
- Policy: pass-flow, bypass-flow, drop-packet, reject
- Applied when `StreamTcpCheckMemcap()` fails
- Prevents memory exhaustion

**Reassembly Memory Cap** [src/stream-tcp-reassemble.c:163-177]():
- Separate cap for reassembly data
- Can trigger flow timeout or packet drop

**Midstream Pickup** [src/stream-tcp.c:552-566]():
- Policy for handling flows not seen from start
- Can pass, drop, or reject based on configuration

Exception policy configuration in `suricata.yaml`:
```yaml
exception-policy:
  stream:
    memcap: pass-flow
    reassembly-memcap: pass-flow
    midstream: pass-flow
```

Sources: [src/stream-tcp.c:274-280](), [src/stream-tcp-reassemble.c:163-177](), [src/util-exception-policy.c]()

## Key Configuration Parameters

Pipeline behavior is controlled by `suricata.yaml`:

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `max-pending-packets` | Queue depth between stages | 1024 |
| `stream.memcap` | TCP session memory limit | 64 MB |
| `stream.reassembly.memcap` | Reassembly memory limit | 256 MB |
| `stream.reassembly.depth` | Max bytes to reassemble per flow | 1 MB |
| `stream.checksum-validation` | Validate TCP checksums | enabled |
| `stream.midstream` | Allow midstream pickup | true |
| `stream.async-oneside` | Process one-way flows | false |
| `af-packet.ring-size` | Packet ring buffer size | varies |

Sources: [src/stream-tcp.c:496-865](), [src/source-af-packet.c:1-200](), [suricata.yaml.in]()

## Pipeline Statistics and Counters

The pipeline maintains extensive statistics [src/counters.c]():

**Capture Statistics**:
- `capture.kernel_packets`: Packets received by kernel
- `capture.kernel_drops`: Packets dropped by kernel
- `capture.errors`: Capture errors

**Decoder Statistics**:
- `decoder.pkts`: Total packets decoded
- `decoder.bytes`: Total bytes processed
- `decoder.invalid`: Invalid packets
- `decoder.ipv4`, `decoder.ipv6`, `decoder.tcp`, `decoder.udp`: Protocol counts

**Flow Statistics**:
- `flow.memuse`: Current flow memory usage
- `flow.emerg_mode_entered`: Emergency mode activations
- `flow.tcp`, `flow.udp`: Flows by protocol

**TCP Statistics**:
- `tcp.sessions`: Active TCP sessions
- `tcp.ssn_memcap_drop`: Sessions dropped due to memcap
- `tcp.reassembly_memuse`: Reassembly memory usage
- `tcp.segment_memcap_drop`: Segments dropped due to memcap

Statistics accessed via:
- Unix socket: `suricatasc -c dump-counters`
- EVE stats log: `eve-log.stats`
- Prometheus exporter (if enabled)

Sources: [src/counters.c:1-200](), [src/decode.c:236-255](), [src/stream-tcp.c:228-266]()

---

