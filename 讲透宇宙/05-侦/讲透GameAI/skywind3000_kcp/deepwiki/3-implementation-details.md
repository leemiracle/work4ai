<!-- source: DeepWiki mcp.deepwiki.com · repo skywind3000/kcp · page 3 Implementation Details · fetched 2026-11-12 -->

# Implementation Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- ikcp.c

</details>



## Purpose and Scope

This section provides a deep dive into KCP's internal implementation, covering the core algorithms, data structures, and design patterns used in [ikcp.c:1-1307](). The focus is on understanding how KCP achieves its performance characteristics through careful implementation choices.

For information about the public API exposed to applications, see [API Reference](#2). For details on specific subsystems, see [Protocol Internals](#3.1), [Reliability Mechanisms](#3.2), and [Flow Control and Congestion Control](#3.3).

## Architecture Overview

KCP is implemented as a pure algorithm library consisting of two files:
- `ikcp.h`: Public API declarations and data structure definitions
- `ikcp.c`: Complete protocol implementation (~1300 lines)

The implementation makes no system calls and has no external dependencies beyond standard C library functions for memory allocation and string operations. This design allows KCP to be embedded in any network stack or application without requiring specific operating system features.

### Code Organization

```mermaid
graph TB
    subgraph "Public API Layer (ikcp.h)"
        TYPES["Type Definitions<br/>IUINT32, IINT32, etc."]
        STRUCTS["Data Structures<br/>ikcpcb, IKCPSEG, IQUEUEHEAD"]
        FUNCS["Function Declarations<br/>17 public functions"]
    end
    
    subgraph "Implementation (ikcp.c)"
        CONSTANTS["Constants & Defaults<br/>IKCP_RTO_MIN, IKCP_MTU_DEF<br/>IKCP_CMD_PUSH, etc."]
        ENCODING["Encoding/Decoding<br/>ikcp_encode8u/16u/32u<br/>ikcp_decode8u/16u/32u"]
        MEMORY["Memory Management<br/>ikcp_malloc, ikcp_free<br/>ikcp_segment_new/delete"]
        SEGMENT["Segment Operations<br/>ikcp_parse_data<br/>ikcp_parse_ack/una/fastack"]
        CORE["Core Protocol Logic<br/>ikcp_send, ikcp_recv<br/>ikcp_input, ikcp_update<br/>ikcp_flush"]
        CONFIG["Configuration<br/>ikcp_nodelay<br/>ikcp_wndsize, ikcp_setmtu"]
    end
    
    TYPES --> STRUCTS
    STRUCTS --> FUNCS
    FUNCS --> CORE
    CONSTANTS --> CORE
    ENCODING --> CORE
    MEMORY --> SEGMENT
    SEGMENT --> CORE
    CONFIG --> CORE
```

**File Structure and Dependencies**

| Component | Location | Lines | Purpose |
|-----------|----------|-------|---------|
| Constants | [ikcp.c:25-46]() | 22 | Protocol constants and default values |
| Encoding/Decoding | [ikcp.c:54-121]() | 68 | Binary packet serialization |
| Utility Functions | [ikcp.c:123-139]() | 17 | Math helpers (_imin_, _imax_, _itimediff) |
| Memory Management | [ikcp.c:146-183]() | 38 | Allocation hooks and segment management |
| Core Protocol | [ikcp.c:234-1307]() | 1074 | Main protocol implementation |

Sources: [ikcp.c:1-1307](), [README.md:21-23]()

## Core Data Structures

KCP's implementation revolves around three primary data structures that work together to manage protocol state and buffered data.

### Control Block Structure (ikcpcb)

The `ikcpcb` structure is the central control block that maintains all state for a KCP connection. It is allocated by `ikcp_create` and contains:

```mermaid
graph LR
    subgraph "ikcpcb Control Block"
        META["Metadata<br/>conv: IUINT32<br/>user: void*<br/>state: IUINT32"]
        
        QUEUES["Queue Structures<br/>snd_queue: IQUEUEHEAD<br/>snd_buf: IQUEUEHEAD<br/>rcv_queue: IQUEUEHEAD<br/>rcv_buf: IQUEUEHEAD"]
        
        SEQ["Sequence Numbers<br/>snd_una: IUINT32<br/>snd_nxt: IUINT32<br/>rcv_nxt: IUINT32"]
        
        TIMING["Timing State<br/>current: IUINT32<br/>ts_flush: IUINT32<br/>interval: IUINT32"]
        
        RTT["RTT Tracking<br/>rx_srtt: IINT32<br/>rx_rttval: IINT32<br/>rx_rto: IUINT32<br/>rx_minrto: IUINT32"]
        
        WINDOW["Window Management<br/>snd_wnd: IUINT16<br/>rcv_wnd: IUINT16<br/>rmt_wnd: IUINT16<br/>cwnd: IUINT16<br/>ssthresh: IUINT16"]
        
        CONFIG["Configuration<br/>nodelay: IUINT32<br/>fastresend: IUINT32<br/>nocwnd: IINT32<br/>mtu: IUINT32<br/>mss: IUINT32"]
        
        CALLBACKS["Callbacks<br/>output: function pointer<br/>writelog: function pointer"]
        
        ACK["ACK Management<br/>acklist: IUINT32*<br/>ackcount: IUINT32<br/>ackblock: IUINT32"]
        
        BUFFER["Working Buffer<br/>buffer: char*"]
    end
    
    META --> SEQ
    SEQ --> QUEUES
    QUEUES --> TIMING
    TIMING --> RTT
    RTT --> WINDOW
    WINDOW --> CONFIG
    CONFIG --> CALLBACKS
    CALLBACKS --> ACK
    ACK --> BUFFER
```

The structure is initialized in [ikcp.c:234-295]() with default values for all fields. Key field groups:

| Field Group | Purpose | Key Fields |
|-------------|---------|------------|
| Metadata | Connection identification | `conv` (conversation ID), `user` (user pointer) |
| Sequence Tracking | Send/receive ordering | `snd_una`, `snd_nxt`, `rcv_nxt` |
| Queue Management | Data buffering | `snd_queue`, `snd_buf`, `rcv_queue`, `rcv_buf` |
| RTT Measurement | Adaptive timeouts | `rx_srtt`, `rx_rttval`, `rx_rto` |
| Window Control | Flow/congestion control | `cwnd`, `ssthresh`, `snd_wnd`, `rcv_wnd`, `rmt_wnd` |
| Configuration | Behavior tuning | `nodelay`, `interval`, `fastresend`, `nocwnd` |

Sources: [ikcp.h]() (assumed based on structure usage), [ikcp.c:234-295]()

### Segment Structure (IKCPSEG)

Each data or control packet in KCP is represented by an `IKCPSEG` structure. This structure contains the packet header fields plus the actual data payload:

```mermaid
graph TB
    SEGMENT["IKCPSEG Structure"]
    
    SEGMENT --> HEADER["Header Fields"]
    SEGMENT --> DATA["Payload Data"]
    SEGMENT --> NODE["Queue Node"]
    
    HEADER --> H1["conv: IUINT32<br/>Conversation ID"]
    HEADER --> H2["cmd: IUINT32<br/>Command Type"]
    HEADER --> H3["frg: IUINT32<br/>Fragment Index"]
    HEADER --> H4["wnd: IUINT32<br/>Window Size"]
    HEADER --> H5["ts: IUINT32<br/>Timestamp"]
    HEADER --> H6["sn: IUINT32<br/>Sequence Number"]
    HEADER --> H7["una: IUINT32<br/>Unacknowledged"]
    HEADER --> H8["len: IUINT32<br/>Data Length"]
    
    NODE --> N1["node: IQUEUEHEAD<br/>Intrusive list node"]
    
    HEADER --> META["Metadata Fields"]
    META --> M1["resendts: IUINT32<br/>Resend Timestamp"]
    META --> M2["rto: IUINT32<br/>Retransmit Timeout"]
    META --> M3["fastack: IUINT32<br/>Fast ACK Counter"]
    META --> M4["xmit: IUINT32<br/>Transmit Counter"]
    
    DATA --> PAYLOAD["data: char array<br/>Variable-length payload"]
```

Segments are allocated with variable size based on payload length using [ikcp.c:173-176]() and freed with [ikcp.c:179-182](). The segment structure is encoded into wire format using [ikcp.c:913-924]().

**Command Types**

| Constant | Value | Purpose |
|----------|-------|---------|
| `IKCP_CMD_PUSH` | 81 | Data packet |
| `IKCP_CMD_ACK` | 82 | Acknowledgment |
| `IKCP_CMD_WASK` | 83 | Window probe (ask) |
| `IKCP_CMD_WINS` | 84 | Window size (tell) |

Sources: [ikcp.c:29-32](), [ikcp.c:173-182](), [ikcp.c:913-924]()

### Queue Structure (IQUEUEHEAD)

KCP uses intrusive doubly-linked lists for queue management. The `IQUEUEHEAD` structure contains only `next` and `prev` pointers, and is embedded directly in the `IKCPSEG` structure:

```mermaid
graph LR
    subgraph "Four Primary Queues in ikcpcb"
        SQ["snd_queue<br/>Data to send<br/>not yet in window"]
        SB["snd_buf<br/>Data in send window<br/>awaiting ACK"]
        RB["rcv_buf<br/>Out-of-order data<br/>awaiting assembly"]
        RQ["rcv_queue<br/>In-order data<br/>ready for app"]
    end
    
    SQ -->|"ikcp_update<br/>moves segments"| SB
    RB -->|"ikcp_parse_data<br/>moves segments"| RQ
    
    subgraph "Queue Operations"
        INIT["iqueue_init<br/>Initialize empty queue"]
        ADD["iqueue_add_tail<br/>Append to queue"]
        DEL["iqueue_del<br/>Remove from queue"]
        EMPTY["iqueue_is_empty<br/>Check if empty"]
        ENTRY["iqueue_entry<br/>Get segment from node"]
    end
```

The intrusive list design avoids separate memory allocations for queue nodes. Queue operations are macros or inline functions that manipulate the `next`/`prev` pointers directly.

**Queue Data Flow**

1. **Send Path**: `ikcp_send` → `snd_queue` → `ikcp_flush` → `snd_buf` → (ACK received) → freed
2. **Receive Path**: `ikcp_input` → `rcv_buf` → `ikcp_parse_data` → `rcv_queue` → `ikcp_recv` → freed

Sources: [ikcp.c:263-266](), [ikcp.c:414-425](), [ikcp.c:690-750](), [ikcp.c:1028-1049]()

## Memory Management

KCP implements a pluggable memory allocation system that allows applications to override default allocation behavior.

### Allocation Hooks

```mermaid
graph TB
    APP["Application"]
    HOOKS["Memory Hooks<br/>ikcp_malloc_hook<br/>ikcp_free_hook"]
    INTERNAL["Internal Functions<br/>ikcp_malloc<br/>ikcp_free"]
    DEFAULT["Default Allocators<br/>malloc<br/>free"]
    
    APP -->|"ikcp_allocator"| HOOKS
    HOOKS -->|"set global hooks"| INTERNAL
    INTERNAL -->|"if hook set"| HOOKS
    INTERNAL -->|"if hook NULL"| DEFAULT
    
    subgraph "Allocation Sites"
        CREATE["ikcp_create<br/>Allocates ikcpcb"]
        SEGMENT["ikcp_segment_new<br/>Allocates IKCPSEG"]
        BUFFER["ikcp_setmtu<br/>Allocates work buffer"]
        ACKLIST["ikcp_ack_push<br/>Allocates ACK list"]
    end
    
    INTERNAL --> CREATE
    INTERNAL --> SEGMENT
    INTERNAL --> BUFFER
    INTERNAL --> ACKLIST
```

The allocation system is implemented in [ikcp.c:146-170]():
- Global function pointers `ikcp_malloc_hook` and `ikcp_free_hook` store custom allocators
- `ikcp_malloc` and `ikcp_free` check hooks and fall back to standard library functions
- `ikcp_allocator` allows applications to set custom allocators

**Memory Allocation Points**

| Function | What's Allocated | Size | Freed By |
|----------|------------------|------|----------|
| `ikcp_create` | Control block | `sizeof(ikcpcb)` | `ikcp_release` |
| `ikcp_create` | Working buffer | `(mtu + IKCP_OVERHEAD) * 3` | `ikcp_release` |
| `ikcp_segment_new` | Segment + data | `sizeof(IKCPSEG) + size` | `ikcp_segment_delete` |
| `ikcp_ack_push` | ACK list expansion | `newblock * sizeof(IUINT32) * 2` | `ikcp_release` |
| `ikcp_setmtu` | New work buffer | `(mtu + IKCP_OVERHEAD) * 3` | `ikcp_setmtu` or `ikcp_release` |

Sources: [ikcp.c:146-170](), [ikcp.c:173-182](), [ikcp.c:234-295](), [ikcp.c:644-678]()

## Packet Encoding and Decoding

KCP implements low-level binary serialization functions to convert between in-memory structures and wire format packets. The protocol uses little-endian byte order for all multi-byte values.

### Encoding Functions

```mermaid
graph LR
    subgraph "Encoding Pipeline"
        SEG["IKCPSEG Structure<br/>in memory"]
        ENCODE["ikcp_encode_seg"]
        E8["ikcp_encode8u<br/>1-byte fields"]
        E16["ikcp_encode16u<br/>2-byte fields"]
        E32["ikcp_encode32u<br/>4-byte fields"]
        WIRE["Wire Format Packet<br/>24-byte header + data"]
    end
    
    SEG --> ENCODE
    ENCODE --> E32
    ENCODE --> E8
    ENCODE --> E16
    E32 --> WIRE
    E8 --> WIRE
    E16 --> WIRE
```

**Header Encoding Sequence** [ikcp.c:913-924]()

The `ikcp_encode_seg` function serializes a segment header into 24 bytes (`IKCP_OVERHEAD`):

| Offset | Field | Type | Function |
|--------|-------|------|----------|
| 0-3 | `conv` | IUINT32 | `ikcp_encode32u` |
| 4 | `cmd` | IUINT8 | `ikcp_encode8u` |
| 5 | `frg` | IUINT8 | `ikcp_encode8u` |
| 6-7 | `wnd` | IUINT16 | `ikcp_encode16u` |
| 8-11 | `ts` | IUINT32 | `ikcp_encode32u` |
| 12-15 | `sn` | IUINT32 | `ikcp_encode32u` |
| 16-19 | `una` | IUINT32 | `ikcp_encode32u` |
| 20-23 | `len` | IUINT32 | `ikcp_encode32u` |

### Decoding Functions

The decoding process reverses the encoding during packet reception:

```mermaid
graph LR
    subgraph "Decoding Pipeline"
        WIRE["Incoming Packet<br/>24-byte header + data"]
        INPUT["ikcp_input"]
        D32["ikcp_decode32u<br/>4-byte fields"]
        D16["ikcp_decode16u<br/>2-byte fields"]
        D8["ikcp_decode8u<br/>1-byte fields"]
        VARS["Local Variables<br/>conv, cmd, frg, wnd<br/>ts, sn, una, len"]
        PROCESS["Processing<br/>ikcp_parse_ack<br/>ikcp_parse_data"]
    end
    
    WIRE --> INPUT
    INPUT --> D32
    INPUT --> D8
    INPUT --> D16
    D32 --> VARS
    D8 --> VARS
    D16 --> VARS
    VARS --> PROCESS
```

The `ikcp_input` function [ikcp.c:756-907]() decodes incoming packets:
1. Validates minimum size (`IKCP_OVERHEAD`)
2. Decodes header fields in sequence [ikcp.c:776-785]()
3. Validates conversation ID matches
4. Processes packet based on command type
5. Extracts payload data if present

**Endianness Handling** [ikcp.c:70-121]()

The encoding/decoding functions handle both big-endian and little-endian platforms:
- If `IWORDS_BIG_ENDIAN` or `IWORDS_MUST_ALIGN` is defined, byte-by-byte operations are used
- Otherwise, `memcpy` is used for direct memory copies (faster on little-endian aligned platforms)

Sources: [ikcp.c:54-121](), [ikcp.c:776-785](), [ikcp.c:913-924]()

## Protocol Constants and Defaults

KCP's behavior is controlled by a set of constants defined at the top of `ikcp.c`. These values represent carefully tuned defaults based on the protocol's design goals.

### Timing Constants

| Constant | Value | Purpose |
|----------|-------|---------|
| `IKCP_RTO_NDL` | 30 ms | Minimum RTO in nodelay mode |
| `IKCP_RTO_MIN` | 100 ms | Minimum RTO in normal mode |
| `IKCP_RTO_DEF` | 200 ms | Default initial RTO |
| `IKCP_RTO_MAX` | 60000 ms | Maximum RTO (60 seconds) |
| `IKCP_INTERVAL` | 100 ms | Default update interval |

### Window and Size Constants

| Constant | Value | Purpose |
|----------|-------|---------|
| `IKCP_WND_SND` | 32 | Default send window size (packets) |
| `IKCP_WND_RCV` | 128 | Default receive window size (packets) |
| `IKCP_MTU_DEF` | 1400 | Default MTU (bytes) |
| `IKCP_OVERHEAD` | 24 | Header size (bytes) |

### Control Constants

| Constant | Value | Purpose |
|----------|-------|---------|
| `IKCP_DEADLINK` | 20 | Connection considered dead after 20 retransmissions |
| `IKCP_THRESH_INIT` | 2 | Initial slow start threshold |
| `IKCP_THRESH_MIN` | 2 | Minimum slow start threshold |
| `IKCP_ACK_FAST` | 3 | Default fast retransmit trigger |
| `IKCP_FASTACK_LIMIT` | 5 | Maximum fast retransmit attempts per segment |
| `IKCP_PROBE_INIT` | 7000 ms | Initial window probe wait time |
| `IKCP_PROBE_LIMIT` | 120000 ms | Maximum window probe wait time |

### Derived Values

Several important values are calculated from these constants during operation:

```mermaid
graph TB
    MTU["IKCP_MTU_DEF<br/>1400 bytes"]
    OVERHEAD["IKCP_OVERHEAD<br/>24 bytes"]
    MSS["mss = mtu - overhead<br/>1376 bytes"]
    
    INTERVAL["IKCP_INTERVAL<br/>100 ms"]
    UPDATE["Update frequency<br/>10 Hz default"]
    
    RTOMIN["IKCP_RTO_MIN/NDL<br/>100/30 ms"]
    NODELAY["nodelay flag<br/>0 or 1"]
    RXMINRTO["rx_minrto<br/>configured minimum"]
    
    MTU --> MSS
    OVERHEAD --> MSS
    INTERVAL --> UPDATE
    RTOMIN --> RXMINRTO
    NODELAY --> RXMINRTO
```

**MSS Calculation**: Maximum segment size is automatically calculated as `mtu - IKCP_OVERHEAD` [ikcp.c:254](), [ikcp.c:1239](). This determines the maximum payload size per packet.

**Update Interval**: The protocol timer runs at `interval` frequency (default 100ms). Applications call `ikcp_update` at this rate, which triggers `ikcp_flush` when needed [ikcp.c:1153-1178]().

Sources: [ikcp.c:25-46](), [ikcp.c:254](), [ikcp.c:278-280](), [ikcp.c:1239](), [ikcp.c:1253-1276]()

## Implementation Design Patterns

### Pure Algorithm Design

KCP's implementation strictly avoids system calls and maintains no internal threads or timers. This design is evident throughout the codebase:

**No System Calls**:
- No socket operations (applications provide via `output` callback)
- No clock access (applications provide via `current` parameter to `ikcp_update`)
- No sleep or blocking operations
- Memory allocation can be overridden via hooks [ikcp.c:166-170]()

**Callback-Driven Architecture**:
```mermaid
graph TB
    APP["Application"]
    KCP["KCP Protocol"]
    
    APP -->|"ikcp_update(current)"| KCP
    APP -->|"ikcp_input(packet)"| KCP
    APP -->|"ikcp_send(data)"| KCP
    
    KCP -->|"output(packet)"| APP
    KCP -->|"writelog(message)"| APP
    
    APP -->|"Provides clock"| KCP
    APP -->|"Provides network"| KCP
    APP -->|"Provides logging"| KCP
```

This inversion of control allows KCP to integrate into any environment without coupling to specific operating system APIs.

### State Machine Updates

The protocol state advances only when explicitly driven by the application through three entry points:
1. `ikcp_update` [ikcp.c:1153-1178]() - Called periodically with current time
2. `ikcp_input` [ikcp.c:756-907]() - Called when packets arrive
3. `ikcp_send` [ikcp.c:469-544]() - Called when application has data to send

All protocol logic executes synchronously within these calls, making KCP deterministic and easy to debug.

### Memory Efficiency

**Intrusive Lists**: Segments contain embedded `IQUEUEHEAD` nodes [ikcp.c:263-266](), eliminating separate allocations for list nodes.

**Single Work Buffer**: The control block contains one reusable buffer [ikcp.c:257]() sized for 3 MTUs, used for encoding outgoing packets [ikcp.c:941]().

**ACK List Growth**: The ACK list grows geometrically (doubling) [ikcp.c:653]() to minimize reallocation overhead while adding ACKs.

Sources: [ikcp.c:166-170](), [ikcp.c:204-213](), [ikcp.c:257](), [ikcp.c:348-352](), [ikcp.c:469-544](), [ikcp.c:756-907](), [ikcp.c:1153-1178]()

---

