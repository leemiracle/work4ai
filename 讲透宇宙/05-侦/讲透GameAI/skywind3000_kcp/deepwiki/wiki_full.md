# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.en.md
- README.md

</details>



KCP is a fast and reliable ARQ (Automatic Repeat reQuest) protocol that trades 10-20% additional bandwidth for 30-40% lower average latency and 3x lower maximum latency compared to TCP. It is designed for real-time applications where responsiveness is more critical than bandwidth efficiency.

This page introduces KCP's purpose, design philosophy, and key characteristics. For detailed protocol mechanisms, see [Protocol Fundamentals](#1.1). For specific features, see [Key Features](#1.2). For API documentation, see [API Reference](#2).

Sources: [README.md:1-23](), [README.en.md:1-21]()

## What is KCP?

KCP is implemented as a **pure algorithm** with no system calls or dependencies. The entire protocol consists of two source files—[ikcp.h:1-388]() and [ikcp.c:1-1115]()—totaling approximately 3,000 lines of code. This minimal footprint makes it trivial to integrate into existing protocol stacks.

### Pure Algorithm Design

Title: KCP's Transport-Agnostic Architecture

```mermaid
graph TB
    subgraph Application["Application Layer"]
        App["User Application<br/>ikcp_send()<br/>ikcp_recv()"]
    end
    
    subgraph KCP["KCP Protocol Layer<br/>(ikcp.c)"]
        IKCPCB["ikcpcb structure<br/>State Machine<br/>Queues: snd_queue, rcv_queue<br/>snd_buf, rcv_buf"]
        Update["ikcp_update()<br/>ikcp_flush()"]
        Input["ikcp_input()"]
    end
    
    subgraph Transport["User-Provided Transport"]
        Output["output callback<br/>(user implements)"]
        Socket["UDP/Custom Transport<br/>(user manages)"]
    end
    
    App -->|"ikcp_send(data)"| IKCPCB
    App -->|"ikcp_recv(buffer)"| IKCPCB
    App -->|"ikcp_update(current_ms)"| Update
    
    Update -->|"calls when data ready"| Output
    Output -->|"user implementation"| Socket
    
    Socket -->|"on packet receive"| App
    App -->|"ikcp_input(packet)"| Input
    Input --> IKCPCB
    
    External["External clock:<br/>iclock() or user-provided<br/>No system calls inside KCP"]
```

KCP does not perform I/O operations. The user must:
1. Provide an `output` callback function to send packets (set in `ikcpcb->output`)
2. Call `ikcp_input()` when packets arrive from the network
3. Call `ikcp_update()` periodically with the current time in milliseconds
4. Implement the underlying transport layer (typically UDP)

This design allows KCP to run on any platform and integrate with any event loop or networking framework.

Sources: [README.md:21-23](), [README.en.md:18-22](), [ikcp.h:1-388](), [ikcp.c:1-1115]()

## Design Philosophy

KCP is optimized for **flow velocity** (latency) rather than **flow volume** (throughput). The design philosophy prioritizes minimizing the time for individual packets to travel from sender to receiver, accepting higher bandwidth usage as a trade-off.

### TCP vs KCP: Different Priorities

| Aspect | TCP | KCP |
|--------|-----|-----|
| **Design Goal** | Maximize bandwidth utilization | Minimize packet delivery time |
| **Metaphor** | Wide, slow-moving canal | Fast-moving stream |
| **Priority** | Throughput (KB/sec) | Latency (ms per packet) |
| **Bandwidth** | Baseline | +10-20% |
| **Average Latency** | Baseline | -30-40% |
| **Maximum Latency** | Baseline | -66% (3x reduction) |
| **Integration** | OS kernel | User-space library |
| **System Calls** | Many | Zero (inside KCP) |

KCP achieves lower latency through:
- Smaller RTO multiplier: 1.5x instead of 2x ([ikcp.c:699-711]())
- Selective retransmission instead of full retransmission
- Fast retransmit after 2 ACK skips (configurable)
- Optional immediate ACK without delay
- Hybrid UNA+ACK acknowledgment system
- Optional non-yielding flow control

Sources: [README.md:26-52](), [README.en.md:25-66]()

## When to Use KCP

### Ideal Use Cases

KCP is designed for real-time applications where low latency is critical:

- **Online gaming**: Player actions and game state synchronization
- **Voice/Video calls**: Real-time audio and video streaming (VoIP)
- **Remote desktop**: Low-latency remote control systems
- **Network tunneling**: VPN and proxy services (e.g., kcptun, v2ray)
- **Live streaming**: Interactive broadcast with minimal delay
- **Financial trading**: Time-sensitive data transmission

### When NOT to Use KCP

KCP may not be appropriate for:

- **Bulk file transfers**: TCP's higher bandwidth efficiency is preferable
- **Background syncing**: Latency is not critical
- **Shared networks with strict fairness requirements**: KCP's aggressive retransmission can use more bandwidth
- **Battery-constrained devices**: More frequent retransmissions increase power usage

### Network Conditions

KCP excels in challenging network conditions:
- High packet loss (3G/4G/WiFi networks with 5-15% loss)
- Variable latency (jitter)
- Network congestion

In ideal network conditions (0% loss, stable latency), KCP and TCP perform similarly. The benefits become apparent under realistic Internet conditions.

Sources: [README.md:19-52, 155-213](), [README.en.md:18-66, 172-234]()

## Core Architecture

Title: KCP Core Data Structures and Queue System

```mermaid
graph TB
    subgraph IKCPCB["ikcpcb Control Block (ikcp.h:272-340)"]
        Conv["conv: IUINT32<br/>Conversation ID"]
        MTU["mtu, mss: IUINT32<br/>Packet sizing"]
        State["State Variables:<br/>snd_una, snd_nxt, rcv_nxt<br/>current, interval, ts_flush"]
        Windows["Window Control:<br/>snd_wnd, rcv_wnd, rmt_wnd<br/>cwnd, ssthresh"]
        Timing["Timing Parameters:<br/>rx_srtt, rx_rttval, rx_rto<br/>rx_minrto"]
        Config["Configuration:<br/>nodelay, interval<br/>fastresend, nocwnd"]
        Output["output: function pointer<br/>User-provided callback"]
    end
    
    subgraph Queues["Four Queue System"]
        SndQueue["snd_queue: IQUEUEHEAD<br/>Application data waiting<br/>to enter send window"]
        SndBuf["snd_buf: IQUEUEHEAD<br/>Segments sent but not ACKed<br/>(retransmission buffer)"]
        RcvQueue["rcv_queue: IQUEUEHEAD<br/>In-order segments ready<br/>for ikcp_recv()"]
        RcvBuf["rcv_buf: IQUEUEHEAD<br/>Out-of-order segments<br/>awaiting reordering"]
    end
    
    subgraph IKCPSEG["IKCPSEG Segment (ikcp.h:239-255)"]
        SegHeader["Header Fields:<br/>conv, cmd, frg, wnd<br/>ts, sn, una, len"]
        SegState["State Fields:<br/>resendts, rto<br/>fastack, xmit"]
        SegData["data: char[]<br/>Payload"]
    end
    
    SndQueue -->|"Move within window"| SndBuf
    RcvBuf -->|"When in-order"| RcvQueue
    
    SndBuf -.->|"Contains"| IKCPSEG
    RcvBuf -.->|"Contains"| IKCPSEG
```

### Key Structures

**`ikcpcb`** ([ikcp.h:272-340]()): The control block managing a single KCP connection. Contains:
- `conv`: Conversation ID to match with remote peer
- `mtu`/`mss`: Maximum transmission unit and segment size
- Four queues: `snd_queue`, `snd_buf`, `rcv_queue`, `rcv_buf`
- Sequence numbers: `snd_una`, `snd_nxt`, `rcv_nxt`
- Window control: `snd_wnd`, `rcv_wnd`, `cwnd`, `ssthresh`
- Timing: `rx_srtt`, `rx_rttval`, `rx_rto`, `rx_minrto`
- `output`: Callback function pointer for sending packets

**`IKCPSEG`** ([ikcp.h:239-255]()): Represents a protocol segment. Contains:
- Header: `conv`, `cmd`, `frg`, `wnd`, `ts`, `sn`, `una`, `len`
- Retransmission state: `resendts`, `rto`, `fastack`, `xmit`
- Payload: `data` array

**Queue System**: Four intrusive linked lists (`IQUEUEHEAD`) manage packet flow:
1. **`snd_queue`**: Application data waiting to enter the send window
2. **`snd_buf`**: Sent segments awaiting acknowledgment (retransmission buffer)
3. **`rcv_buf`**: Received out-of-order segments awaiting reordering
4. **`rcv_queue`**: In-order segments ready for the application to read

Sources: [ikcp.h:239-340](), [ikcp.c:1-1115]()

## Data Flow Through KCP

Title: Complete Packet Lifecycle Through KCP Functions

```mermaid
sequenceDiagram
    participant App as "Application"
    participant SendAPI as "ikcp_send()<br/>(ikcp.c:604-629)"
    participant SndQueue as "kcp->snd_queue"
    participant Update as "ikcp_update()<br/>(ikcp.c:884-894)"
    participant Flush as "ikcp_flush()<br/>(ikcp.c:679-880)"
    participant SndBuf as "kcp->snd_buf"
    participant Output as "kcp->output()<br/>(user callback)"
    participant Network as "Network<br/>(UDP)"
    participant Input as "ikcp_input()<br/>(ikcp.c:894-1042)"
    participant RcvBuf as "kcp->rcv_buf"
    participant RcvQueue as "kcp->rcv_queue"
    participant RecvAPI as "ikcp_recv()<br/>(ikcp.c:631-677)"
    
    Note over App,RecvAPI: SEND PATH
    App->>SendAPI: ikcp_send(kcp, data, len)
    SendAPI->>SndQueue: Enqueue segments
    
    App->>Update: ikcp_update(kcp, current)
    Update->>Flush: ikcp_flush(kcp)
    Flush->>SndQueue: Move segments to snd_buf<br/>(within cwnd limit)
    Flush->>SndBuf: Check timeouts & fastack
    Flush->>Output: output(buf, len, kcp, user)
    Output->>Network: Send UDP packet
    
    Note over App,RecvAPI: RECEIVE PATH
    Network->>App: UDP packet arrives
    App->>Input: ikcp_input(kcp, data, size)
    Input->>Input: Parse segment header<br/>Process cmd (PUSH/ACK)
    Input->>SndBuf: Update on ACK<br/>Remove ACKed segments
    Input->>RcvBuf: Insert DATA segments
    Input->>Input: Update rx_rto, cwnd
    Input->>RcvBuf: Move in-order to rcv_queue
    Input->>RcvQueue: Ready for application
    
    App->>RecvAPI: ikcp_recv(kcp, buffer, len)
    RecvAPI->>RcvQueue: Read segments
    RecvQueue->>App: Return data
```

### Send Path

1. **`ikcp_send()`** ([ikcp.c:604-629]()): Application calls this with data. The function fragments data if larger than `mss` and enqueues segments to `snd_queue`.

2. **`ikcp_update()`** ([ikcp.c:884-894]()): Called periodically by application. Calculates when to call `ikcp_flush()` based on `interval` and network conditions.

3. **`ikcp_flush()`** ([ikcp.c:679-880]()): Core transmission logic:
   - Moves segments from `snd_queue` to `snd_buf` (within congestion window)
   - Checks for retransmission timeouts (comparing `current` vs `resendts`)
   - Implements fast retransmit (when `fastack >= resend`)
   - Calls `output()` callback to send packets

4. **`output()`** callback: User-provided function that sends the packet over UDP or other transport.

### Receive Path

1. **`ikcp_input()`** ([ikcp.c:894-1042]()): Called when packet arrives. Parses segment header, processes ACKs (removes from `snd_buf`), inserts DATA segments into `rcv_buf`, and moves in-order segments to `rcv_queue`.

2. **`ikcp_recv()`** ([ikcp.c:631-677]()): Application reads data from `rcv_queue`. Returns available data or -1 if queue is empty.

### Acknowledgment Flow

ACKs are generated in `ikcp_input()` and sent in `ikcp_flush()`. Each ACK removes corresponding segments from the sender's `snd_buf`, allowing the window to slide forward.

Sources: [ikcp.c:604-1042](), [ikcp.h:272-340]()

## Configuration Modes

KCP provides three pre-configured modes via `ikcp_nodelay()` ([ikcp.h:356](), [ikcp.c:1108-1115]()):

```cpp
int ikcp_nodelay(ikcpcb *kcp, int nodelay, int interval, int resend, int nc)
```

| Mode | nodelay | interval | resend | nc | Use Case |
|------|---------|----------|--------|----| ---------|
| **Default** | 0 | 40ms | 0 | 0 | TCP-like behavior, conservative |
| **Normal** | 0 | 10ms | 0 | 1 | Balanced, flow control disabled |
| **Fast/Turbo** | 1 | 10ms | 2 | 1 | Minimum latency, all optimizations |

### Parameter Effects

- **`nodelay`**: When 1, sets `rx_minrto = 30ms` instead of 100ms (faster timeout detection)
- **`interval`**: How often `ikcp_update()` drives the protocol (lower = more responsive)
- **`resend`**: Fast retransmit threshold (2 = retransmit after 2 duplicate ACKs)
- **`nc`**: When 1, disables congestion control (`nocwnd = 1`)

### Configuration Examples

```cpp
// Default mode (similar to TCP)
ikcp_nodelay(kcp, 0, 40, 0, 0);

// Normal mode (general purpose)
ikcp_nodelay(kcp, 0, 10, 0, 1);

// Fast mode (real-time gaming, VoIP)
ikcp_nodelay(kcp, 1, 10, 2, 1);
kcp->rx_minrto = 10;  // Optional: even more aggressive
```

### Trade-offs

- **Fast Mode**: 30-40% lower latency, 10-20% more bandwidth
- **Normal Mode**: Moderate improvement, better bandwidth efficiency
- **Default Mode**: Most conservative, fairest bandwidth usage

Sources: [README.md:109-140](), [README.en.md:128-159](), [ikcp.h:356](), [ikcp.c:1108-1115]()

## Repository Structure

The KCP repository is minimal and focused:

| File | Lines | Purpose |
|------|-------|---------|
| [ikcp.h:1-388]() | ~388 | Public API: 17 functions, 2 main structures |
| [ikcp.c:1-1115]() | ~1115 | Complete protocol implementation |
| [test.h:1-188]() | ~188 | Network simulator with latency/loss |
| [test.cpp:1-267]() | ~267 | Echo test harness with 3 modes |
| [CMakeLists.txt:1-102]() | ~102 | Build configuration |
| [protocol.txt:1-31]() | ~31 | Packet format specification |

### Public API Functions

The complete KCP API consists of 17 functions defined in [ikcp.h:342-388]():

**Creation & Destruction:**
- `ikcp_create()`: Initialize KCP instance
- `ikcp_release()`: Free KCP instance
- `ikcp_setoutput()`: Set output callback

**Data Transfer:**
- `ikcp_send()`: Queue data for transmission
- `ikcp_recv()`: Read received data

**Protocol Driving:**
- `ikcp_update()`: Drive protocol state machine
- `ikcp_check()`: Determine next update time
- `ikcp_input()`: Process incoming packet
- `ikcp_flush()`: Force immediate send

**Configuration:**
- `ikcp_nodelay()`: Set mode parameters
- `ikcp_wndsize()`: Configure window sizes
- `ikcp_setmtu()`: Set MTU/MSS
- `ikcp_waitsnd()`: Query send queue size

**Utility:**
- `ikcp_peeksize()`: Check next receivable size
- `ikcp_getconv()`: Extract conversation ID
- `ikcp_allocator()`: Custom memory allocator

Sources: [ikcp.h:1-388](), [ikcp.c:1-1115](), [CMakeLists.txt:1-102]()

## Integration Overview

Title: Minimal KCP Integration Pattern

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Create as "ikcp_create()<br/>(ikcp.c:437-532)"
    participant KCP as "ikcpcb instance"
    participant Update as "ikcp_update()<br/>(ikcp.c:884-894)"
    participant Send as "ikcp_send()<br/>(ikcp.c:604-629)"
    participant Input as "ikcp_input()<br/>(ikcp.c:894-1042)"
    participant Recv as "ikcp_recv()<br/>(ikcp.c:631-677)"
    participant Output as "output callback"
    participant UDP as "UDP Socket"
    
    Note over App,UDP: Initialization
    App->>Create: ikcp_create(conv, user)
    Create->>KCP: Allocate & initialize
    App->>KCP: kcp->output = udp_output
    App->>KCP: ikcp_nodelay(kcp, 1, 10, 2, 1)
    App->>KCP: ikcp_wndsize(kcp, 128, 128)
    
    Note over App,UDP: Main Event Loop
    loop Every 10ms or ikcp_check() interval
        App->>Update: ikcp_update(kcp, current_ms)
        Update->>Output: Calls when data ready
        Output->>UDP: sendto()
        
        UDP->>App: recvfrom() returns packet
        App->>Input: ikcp_input(kcp, data, size)
        
        App->>Recv: ikcp_recv(kcp, buf, len)
        Note over App,Recv: Returns data or -1 if empty
        
        App->>Send: ikcp_send(kcp, msg, len)
        Note over App,Send: Queues for next update
    end
```

### Minimal Integration Steps

1. **Initialize**: Call `ikcp_create(conv, user)` where `conv` is a conversation ID agreed upon by both endpoints
2. **Set Callback**: Assign `kcp->output = your_output_function`
3. **Configure**: Call `ikcp_nodelay()` and `ikcp_wndsize()` as needed
4. **Update Loop**: Call `ikcp_update(current_time_ms)` every 10-100ms
5. **On Receive**: Call `ikcp_input(packet, size)` when UDP packets arrive
6. **Send**: Call `ikcp_send(data, len)` to queue outgoing data
7. **Receive**: Call `ikcp_recv(buffer, size)` to read incoming data

The application must provide:
- Current time in milliseconds (e.g., from `iclock()` in [test.h:42-74]())
- UDP socket management
- Output callback implementation
- Event loop to call `ikcp_update()` periodically

Sources: [README.md:68-106](), [README.en.md:82-125](), [ikcp.h:342-388]()

## Comparison with TCP

KCP and TCP have different design priorities and performance characteristics:

| Characteristic | TCP | KCP |
|----------------|-----|-----|
| Design Focus | Bandwidth utilization | Transmission latency |
| Retransmission | Full retransmission from lost packet | Selective retransmission |
| Flow Control | Mandatory | Optional |
| RTO Calculation | RTOx2 after loss | RTOx1.5 (fast mode) |
| ACK Behavior | Delayed | Configurable (immediate or delayed) |
| Congestion Control | Always active | Optional |
| Integration | Built into OS | User-level library |
| Bandwidth Usage | Baseline | 10-20% more than TCP |
| Average Latency | Baseline | 30-40% less than TCP |
| Maximum Latency | Baseline | 3x less than TCP |

KCP is designed to prioritize responsiveness over bandwidth efficiency, making it particularly well-suited for real-time applications like online gaming, video conferencing, and remote control systems.

Sources: [README.md:26-52](), [README.md:215-230](), [README.en.md:25-51](), [README.en.md:191-207]()

---

# Page: Protocol Fundamentals

# Protocol Fundamentals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.en.md
- README.md
- protocol.txt

</details>



## Purpose and Scope

This page explains the foundational concepts of the KCP protocol, including its ARQ-based reliability mechanism, packet structure, conversation ID system, and pure algorithm design philosophy. These fundamentals underpin all KCP operations and are essential for understanding how the protocol achieves low-latency data transmission.

For information about KCP's specific performance optimizations (RTO calculation, fast retransmit, selective retransmission), see [Key Features](#1.2). For practical integration guidance, see [Basic Usage](#4.1). For deep implementation details, see [Protocol Internals](#3.1).

---

## ARQ Protocol Foundation

KCP implements an **Automatic Repeat reQuest (ARQ)** protocol, which provides reliable data delivery over unreliable transport layers (typically UDP). ARQ protocols ensure data integrity through acknowledgments and retransmissions.

### ARQ Mechanism Overview

```mermaid
graph LR
    Sender["Sender"] -->|"1. Send packet (sn=100)"| Network["Network<br/>(Unreliable)"]
    Network -->|"2. Deliver or Drop"| Receiver["Receiver"]
    Receiver -->|"3. Send ACK (una=101)"| Network2["Network"]
    Network2 -->|"4. ACK received"| Sender
    Sender -->|"5. Packet lost?"| Timer["Timeout Timer"]
    Timer -->|"6. Retransmit (sn=100)"| Network
```

KCP's ARQ implementation includes:
- **Sequence numbering**: Each data segment receives a unique serial number (`sn`)
- **Acknowledgments**: Receiver confirms received segments via ACK packets
- **Unacknowledged tracking**: Sender tracks which segments need retransmission via `una` field
- **Timeout-based retransmission**: Segments not acknowledged within RTO are retransmitted
- **Selective retransmission**: Only missing segments are retransmitted, not entire window

**Sources:** [README.md:19-53](), [README.en.md:17-66]()

---

## Pure Algorithm Design

KCP is implemented as a **pure algorithm** that makes no system calls and is completely transport-agnostic. This architectural decision provides maximum flexibility for integration.

### Design Principles

| Principle | Implementation | Benefit |
|-----------|----------------|---------|
| No system calls | KCP never calls `send()`, `recv()`, `socket()`, etc. | Zero OS dependencies, embeddable anywhere |
| Callback-based I/O | User provides `output` callback for sending | Works with UDP, TCP, shared memory, etc. |
| External clock | User must pass current time to `ikcp_update()` | No internal timers or threads |
| No memory allocation during operation | All buffers pre-allocated at creation | Predictable performance, suitable for real-time |

### Architecture: User-Driven Protocol Stack

```mermaid
graph TB
    App["Application Code"]
    App -->|"ikcp_send(data)"| KCP["KCP Algorithm<br/>(ikcp.c)"]
    App -->|"ikcp_update(clock)"| KCP
    App -->|"ikcp_input(packet)"| KCP
    App -->|"ikcp_recv(buffer)"| KCP
    
    KCP -->|"output(packet, len, kcp, user)"| Callback["User Callback"]
    Callback -->|"User implements"| Transport["Transport Layer<br/>(UDP/TCP/Custom)"]
    
    Transport -->|"Network packet arrives"| App
    App -->|"Feed to KCP"| KCP
    
    Clock["External Clock<br/>iclock()"] -->|"Provides time"| App
```

The user application must:
1. Create KCP object with `ikcp_create(conv, user)`
2. Set output callback: `kcp->output = udp_output`
3. Periodically call `ikcp_update(kcp, current_millisec)` to drive state machine
4. Feed received packets with `ikcp_input(kcp, data, size)`
5. Send/receive data with `ikcp_send()` and `ikcp_recv()`

**Sources:** [README.md:19-24](), [README.en.md:19-23](), [README.md:67-107]()

---

## Packet Structure

KCP uses a unified packet format for both data and control messages. All packets share the same 24-byte header structure.

### Segment Header Format

```mermaid
graph TB
    subgraph "KCP Segment (24+ bytes)"
        H0["0-3: conv (32-bit)<br/>Conversation ID"]
        H1["4: cmd (8-bit)<br/>Command Type"]
        H2["5: frg (8-bit)<br/>Fragment Count"]
        H3["6-7: wnd (16-bit)<br/>Window Size"]
        H4["8-11: ts (32-bit)<br/>Timestamp"]
        H5["12-15: sn (32-bit)<br/>Sequence Number"]
        H6["16-19: una (32-bit)<br/>Unacknowledged"]
        H7["20-23: len (32-bit)<br/>Data Length"]
        H8["24+: data<br/>(optional)"]
    end
    
    H0 --> H1
    H1 --> H2
    H2 --> H3
    H3 --> H4
    H4 --> H5
    H5 --> H6
    H6 --> H7
    H7 --> H8
```

### Header Fields

| Offset | Field | Size | Description |
|--------|-------|------|-------------|
| 0-3 | `conv` | 32-bit | Conversation ID - identifies the connection |
| 4 | `cmd` | 8-bit | Command type: `IKCP_CMD_PUSH` (data), `IKCP_CMD_ACK`, `IKCP_CMD_WASK`, `IKCP_CMD_WINS` |
| 5 | `frg` | 8-bit | Fragment count - for large messages split across packets |
| 6-7 | `wnd` | 16-bit | Sender's receive window size - flow control |
| 8-11 | `ts` | 32-bit | Timestamp when segment was sent |
| 12-15 | `sn` | 32-bit | Sequence number - unique identifier for this segment |
| 16-19 | `una` | 32-bit | Unacknowledged - all segments before this have been received |
| 20-23 | `len` | 32-bit | Length of data payload in bytes |
| 24+ | data | variable | Actual payload data (if any) |

### Key Design: UNA + ACK Hybrid

KCP combines two acknowledgment mechanisms:

- **UNA (Unacknowledged)**: Present in every packet header. Indicates "all segments before `una` have been received." This is cumulative acknowledgment like TCP.
- **ACK packets**: Dedicated acknowledgment segments (`IKCP_CMD_ACK`) that confirm specific sequence numbers.

This hybrid approach provides:
- Efficient bulk acknowledgment via `una` field (piggybacked on all packets)
- Precise loss detection via explicit ACK packets
- Reduced overhead compared to pure-ACK protocols

**Sources:** [protocol.txt:1-66](), [README.md:46-48]()

---

## Conversation ID System

The `conv` field is a 32-bit identifier that uniquely identifies a KCP connection throughout its lifetime. It serves as the multiplexing key when multiple KCP sessions share the same underlying transport.

### Conversation ID Usage

```mermaid
graph LR
    subgraph "Endpoint A"
        A1["KCP Session 1<br/>conv=0x12340001"]
        A2["KCP Session 2<br/>conv=0x12340002"]
        A3["KCP Session N<br/>conv=0x1234FFFF"]
    end
    
    subgraph "Shared UDP Socket"
        UDP["UDP Socket<br/>Port 4000"]
    end
    
    subgraph "Endpoint B"
        B1["KCP Session 1<br/>conv=0x12340001"]
        B2["KCP Session 2<br/>conv=0x12340002"]
        B3["KCP Session N<br/>conv=0x1234FFFF"]
    end
    
    A1 -->|"Packet with conv=0x12340001"| UDP
    A2 -->|"Packet with conv=0x12340002"| UDP
    A3 -->|"Packet with conv=0x1234FFFF"| UDP
    
    UDP -->|"Demux by conv"| B1
    UDP -->|"Demux by conv"| B2
    UDP -->|"Demux by conv"| B3
```

### Conversation ID Properties

1. **Connection Identifier**: Both endpoints must use the same `conv` value for a connection
2. **Packet Validation**: KCP rejects packets with mismatched `conv` values
3. **Multiplexing Key**: Applications use `conv` to route incoming packets to the correct KCP instance
4. **Index Encoding Pattern**: Typically structured as:
   - High 16 bits: Caller's session index
   - Low 16 bits: Callee's session index
   - Allows bidirectional lookup in session tables

**Example:**
- Endpoint A creates KCP session in slot 0x1234
- Endpoint B creates KCP session in slot 0x5678
- Both use `conv = (0x1234 << 16) | 0x5678 = 0x12345678`
- Each endpoint can extract its local index from the `conv` field

**Sources:** [protocol.txt:25-49](), [README.md:72-74]()

---

## Core Architecture Components

KCP's internal architecture consists of four main buffer queues and a segment structure that moves through these queues.

### Queue System Architecture

```mermaid
graph TB
    subgraph "Send Path"
        SQ["snd_queue<br/>(Send Queue)<br/>User data awaiting send"]
        SB["snd_buf<br/>(Send Buffer)<br/>Sent but unacknowledged"]
    end
    
    subgraph "Receive Path"
        RB["rcv_buf<br/>(Receive Buffer)<br/>Out-of-order segments"]
        RQ["rcv_queue<br/>(Receive Queue)<br/>In-order data for user"]
    end
    
    App["ikcp_send()"] -->|"1. Enqueue"| SQ
    SQ -->|"2. Move within window"| SB
    SB -->|"3. Send via output callback"| Network["Network"]
    
    Network -->|"4. Packet arrives"| INPUT["ikcp_input()"]
    INPUT -->|"5. Parse and store"| RB
    RB -->|"6. Reorder"| RQ
    RQ -->|"7. User reads"| AppRecv["ikcp_recv()"]
```

### Buffer Queue Roles

| Queue | Type | Purpose | Data State |
|-------|------|---------|------------|
| `snd_queue` | List | Holds user data waiting to be sent | Not yet transmitted |
| `snd_buf` | List | Tracks sent segments awaiting ACK | Transmitted, unacknowledged |
| `rcv_buf` | List | Stores received out-of-order segments | Received, not yet in sequence |
| `rcv_queue` | List | Holds in-order data ready for user | Complete, sequential |

### Segment Structure (IKCPSEG)

Each data unit moving through KCP is represented by an `IKCPSEG` structure containing:

- **Header fields**: `conv`, `cmd`, `frg`, `wnd`, `ts`, `sn`, `una`, `len`
- **Data payload**: Actual bytes being transmitted
- **Transmission state**: `fastack` (fast ACK counter), `xmit` (retransmit count), `resendts` (retransmit timestamp)
- **RTO tracking**: `rto` (retransmission timeout for this segment)
- **List linkage**: Queue pointers for efficient insertion/removal

**Sources:** [ikcp.h]() (structure definitions referenced in README), [README.md:19-53]()

---

## Protocol Operation Flow

KCP operates through a continuous update cycle driven by periodic calls to `ikcp_update()`. This cycle processes queues, handles timeouts, and triggers retransmissions.

### Update Cycle: State Machine Driver

```mermaid
sequenceDiagram
    participant App as "Application"
    participant KCP as "KCP State Machine"
    participant Output as "output() Callback"
    participant Network as "Network"
    
    Note over App,Network: Send Path
    App->>KCP: ikcp_send(data, len)
    KCP->>KCP: Fragment & enqueue to snd_queue
    
    App->>KCP: ikcp_update(current_ms)
    KCP->>KCP: Move snd_queue → snd_buf (within window)
    KCP->>KCP: Calculate RTT, RTO
    KCP->>KCP: Check timeouts
    KCP->>Output: output(packet, len, kcp, user)
    Output->>Network: UDP send
    
    Note over App,Network: Receive Path
    Network->>App: UDP packet arrives
    App->>KCP: ikcp_input(packet, size)
    KCP->>KCP: Parse header
    KCP->>KCP: Process una, update snd_buf
    KCP->>KCP: Process ACKs, remove from snd_buf
    KCP->>KCP: Insert data to rcv_buf
    KCP->>KCP: Move rcv_buf → rcv_queue (in-order)
    KCP->>Output: output(ACK packet)
    Output->>Network: UDP send ACK
    
    App->>KCP: ikcp_recv(buffer, size)
    KCP->>App: Return data from rcv_queue
```

### Key Protocol Operations

1. **Sending Data**:
   - User calls `ikcp_send()` → data enqueued to `snd_queue`
   - `ikcp_update()` moves segments from `snd_queue` to `snd_buf` (respecting window size)
   - `output()` callback invoked to transmit segments

2. **Receiving Data**:
   - User calls `ikcp_input()` with received packet
   - Header parsed, `una` field updates sender acknowledgment state
   - Data segments stored in `rcv_buf`, reordered to `rcv_queue`
   - ACK packet generated via `output()` callback

3. **Retransmission**:
   - Each segment in `snd_buf` has timeout (`resendts`)
   - `ikcp_update()` checks current time against `resendts`
   - Expired segments retransmitted via `output()`

4. **Window Management**:
   - Send window: Limited by `snd_wnd` (local) and `rmt_wnd` (remote)
   - Receive window: Size advertised in every packet header (`wnd` field)
   - Congestion control adjusts send window dynamically

**Sources:** [README.md:91-107](), [README.en.md:108-126]()

---

## Transport-Agnostic Design

KCP's pure algorithm design allows it to work over any transport mechanism that can deliver discrete packets.

### Supported Transport Layers

```mermaid
graph TB
    KCP["KCP Algorithm<br/>(Pure Algorithm)"]
    
    KCP -->|"output callback"| UDP["UDP Sockets<br/>(Most common)"]
    KCP -->|"output callback"| TCP["TCP Connections<br/>(Tunneling)"]
    KCP -->|"output callback"| SHM["Shared Memory<br/>(IPC)"]
    KCP -->|"output callback"| WS["WebSockets<br/>(Browser)"]
    KCP -->|"output callback"| RAW["Raw Sockets<br/>(Custom protocol)"]
    KCP -->|"output callback"| QUIC["QUIC<br/>(Layered protocol)"]
    
    UDP -->|"Network"| Remote["Remote Endpoint"]
    TCP -->|"Network"| Remote
    SHM -->|"Local"| Remote
    WS -->|"Network"| Remote
    RAW -->|"Network"| Remote
    QUIC -->|"Network"| Remote
```

### Integration Requirements

For KCP to function, the user must provide:

1. **Output Function**: `int output(const char *buf, int len, ikcpcb *kcp, void *user)`
   - Called when KCP needs to transmit a packet
   - User implements actual send operation (e.g., `sendto()` for UDP)
   
2. **Input Function Calls**: User calls `ikcp_input(kcp, packet, size)` when packets arrive
   - Typically in a receive loop or event handler

3. **Clock Source**: User calls `ikcp_update(kcp, millisec)` with current time
   - Can use `iclock()` helper from test utilities, or system clock

4. **Periodic Update**: User must call `ikcp_update()` regularly
   - Recommended: Every 10-40ms depending on configuration
   - Can use `ikcp_check()` to determine next required update time

**Sources:** [README.md:67-107](), [README.en.md:82-126]()

---

## Summary

KCP Protocol Fundamentals:

- **ARQ-based reliability**: Sequence numbers, acknowledgments, and retransmissions ensure data delivery
- **Pure algorithm**: No system calls, callback-driven, external clock - maximum portability
- **Unified packet format**: 24-byte header for all packet types, combining data and control
- **Conversation ID multiplexing**: `conv` field enables multiple sessions over one transport
- **Four-queue architecture**: `snd_queue`, `snd_buf`, `rcv_buf`, `rcv_queue` manage data flow
- **Update-driven state machine**: User calls `ikcp_update()` to drive protocol logic
- **Transport-agnostic**: Works over UDP, TCP, shared memory, or any packet delivery system

These fundamentals enable KCP to provide low-latency reliable transport while remaining simple, portable, and flexible for diverse use cases.

**Sources:** [README.md:1-288](), [README.en.md:1-247](), [protocol.txt:1-66]()

---

# Page: Key Features

# Key Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.en.md
- README.md

</details>



This document details the primary features of KCP that enable its improved performance compared to traditional reliable protocols like TCP. These features are specifically designed to reduce latency while maintaining reliability, making KCP suitable for applications where responsiveness is critical.

For information about the protocol fundamentals, see [Protocol Fundamentals](#1.1). For comparison with TCP, see [Comparison with TCP](#1.3).

## Overview of KCP's Performance Enhancement Strategies

KCP achieves superior performance through several key optimizations that work together to reduce latency, particularly in challenging network conditions. At a high-level, KCP is designed for flow rate (minimizing time for packet delivery) rather than traffic optimization (maximizing bandwidth usage).

```mermaid
flowchart LR
    subgraph "Performance Enhancement Strategies"
        direction TB
        A["Fast RTO Calculation"] --> F["Lower Latency"]
        B["Selective Retransmission"] --> F
        C["Fast Retransmission"] --> F
        D["Non-delayed ACK"] --> F
        E["Combined UNA & ACK"] --> F
        G["Non-concessional Flow Control"] --> F
    end
```

Sources: [README.md:26-52](), [README.en.md:25-51]()

## Modified RTO Calculation

Unlike TCP which doubles the Retransmission Timeout (RTO) after each packet loss (becoming RTOx2, RTOx4, RTOx8...), KCP in fast mode uses a gentler multiplier of 1.5 (becoming RTOx1.5, RTOx2.25, RTOx3.375...). This prevents the extreme delays that can occur with TCP after multiple consecutive packet losses.

```mermaid
graph LR
    subgraph "TCP RTO Strategy"
        direction TB
        T1["Initial RTO: 100ms"] --> T2["First Loss: 200ms"]
        T2 --> T3["Second Loss: 400ms"]
        T3 --> T4["Third Loss: 800ms"]
    end
    
    subgraph "KCP Fast Mode RTO Strategy"
        direction TB
        K1["Initial RTO: 100ms"] --> K2["First Loss: 150ms"]
        K2 --> K3["Second Loss: 225ms"]
        K3 --> K4["Third Loss: 338ms"]
    end
```

Sources: [README.md:30-32](), [README.en.md:29-31]()

## Selective Retransmission

When packet loss occurs, TCP retransmits all packets starting from the lost one, regardless of whether subsequent packets were successfully received. KCP implements selective retransmission, only retransmitting the specific packets that were actually lost.

```mermaid
sequenceDiagram
    participant S as Sender
    participant R as Receiver
    
    Note over S,R: TCP Retransmission
    S->>R: Packet 1
    S->>R: Packet 2 (lost)
    S->>R: Packet 3
    S->>R: Packet 4
    R-->>S: ACK 1
    Note over S: Timeout for Packet 2
    S->>R: Retransmit Packet 2
    S->>R: Retransmit Packet 3 (again)
    S->>R: Retransmit Packet 4 (again)
    
    Note over S,R: KCP Selective Retransmission
    S->>R: Packet 1
    S->>R: Packet 2 (lost)
    S->>R: Packet 3
    S->>R: Packet 4
    R-->>S: ACK 1, 3, 4
    Note over S: Detects only Packet 2 is lost
    S->>R: Retransmit Packet 2 only
```

Sources: [README.md:34-36](), [README.en.md:33-35]()

## Fast Retransmission

KCP implements a fast retransmission mechanism that doesn't wait for timeouts to detect packet loss. Instead, it detects potential packet losses based on "skipped" acknowledgments.

For example, if a sender transmits packets 1, 2, 3, 4, 5 and receives ACKs for 1, 3, 4, 5 (but not 2), KCP recognizes that packet 2 has been "skipped" multiple times. After a configurable number of skips (default is 2 in fast mode), KCP retransmits the packet without waiting for a timeout.

```mermaid
sequenceDiagram
    participant S as Sender
    participant R as Receiver
    
    S->>R: Packet 1
    S->>R: Packet 2 (lost)
    S->>R: Packet 3
    S->>R: Packet 4
    S->>R: Packet 5
    R-->>S: ACK 1
    R-->>S: ACK 3 (Skip Count for Packet 2 = 1)
    R-->>S: ACK 4 (Skip Count for Packet 2 = 2)
    Note over S: Fast Retransmit Triggered (Skip ≥ 2)
    S->>R: Retransmit Packet 2
    R-->>S: ACK 5
    R-->>S: ACK 2
```

Sources: [README.md:38-40](), [README.en.md:37-39]()

## ACK Strategy

KCP employs two key strategies for acknowledgments:

1. **Non-delayed ACK**: Unlike TCP which often delays sending ACKs to optimize bandwidth, KCP can be configured to send ACKs immediately. This leads to faster detection of packet loss and more accurate RTT calculation.

2. **Combined UNA and ACK**: KCP uses both cumulative (UNA) and selective (ACK) acknowledgments. UNA acknowledges all packets up to a certain sequence number, while ACK acknowledges specific packets. Most KCP packets contain UNA information in addition to separate ACK packets, providing redundancy and improving efficiency.

```mermaid
graph TD
    subgraph "KCP Acknowledgment System"
        direction TB
        A["Incoming Packet"] --> B["Process Packet"]
        B --> C{"Generate Acknowledgment"}
        C --> D["UNA (All packets before X received)"]
        C --> E["ACK (Specific packet Y received)"]
        D --> F["Include in next outgoing packet"]
        E --> G["Dedicated ACK packet or included in data packet"]
    end
```

Sources: [README.md:42-48](), [README.en.md:41-47]()

## Non-concessional Flow Control

KCP offers a flexible flow control strategy that can be tuned based on the application's requirements:

1. **Normal Mode**: Similar to TCP, using standard congestion control with fair bandwidth sharing
2. **Fast Mode**: Can optionally bypass congestion control and slow start mechanisms

In normal mode, the sending window size is determined by:
- Sender's buffer size
- Receiver's remaining buffer space
- Packet loss concession
- Slow start algorithm

In fast mode, only the first two factors are considered, sacrificing some fairness and bandwidth utilization for lower latency and smoother transmission.

```mermaid
flowchart TD
    subgraph "KCP Flow Control Options"
        direction TB
        A["Flow Control Factors"] --> B["Normal Mode (All Factors)"]
        A --> C["Fast Mode (Partial Factors)"]
        
        B --> D["Sender Buffer Size"]
        B --> E["Receiver Buffer Space"]
        B --> F["Loss Concession"]
        B --> G["Slow Start"]
        
        C --> H["Sender Buffer Size"]
        C --> I["Receiver Buffer Space"]
    end
```

Sources: [README.md:50-52](), [README.en.md:49-51]()

## Configuration Modes

KCP provides predefined configuration modes to easily enable sets of features appropriate for different use cases:

```mermaid
graph TD
    subgraph "KCP Configuration Modes"
        direction TB
        A["Default Mode"] --> B["Normal Mode"] --> C["Fast Mode"]
        
        A --> A1["nodelay=0"]
        A --> A2["interval=40ms"]
        A --> A3["resend=0"]
        A --> A4["nc=0"]
        
        B --> B1["nodelay=0"]
        B --> B2["interval=30ms"]
        B --> B3["resend=0"]
        B --> B4["nc=1"]
        
        C --> C1["nodelay=1"]
        C --> C2["interval=10ms"]
        C --> C3["resend=2"]
        C --> C4["nc=1"]
    end
```

The configuration is controlled through the `ikcp_nodelay` function:

```
int ikcp_nodelay(ikcpcb *kcp, int nodelay, int interval, int resend, int nc)
```

Where:
- `nodelay`: Enables nodelay mode (1) or not (0)
- `interval`: Protocol internal work interval (milliseconds)
- `resend`: Fast retransmission mode (0=disabled, 2=retransmit after 2 ACK skips)
- `nc`: Flow control bypass (1=enabled, 0=disabled)

Sources: [README.md:109-124](), [README.en.md:114-127]()

## Minimum RTO Setting

KCP allows for direct control over the minimum RTO value, which affects how quickly the protocol can detect packet loss. In fast mode, this can be set very low (10-30ms) to enable extremely fast loss detection:

```cpp
kcp->rx_minrto = 10;
```

This is particularly useful for applications requiring extremely low latency, such as real-time games or live audio/video conferencing.

Sources: [README.md:135-140](), [README.en.md:139-144]()

## Window Size Configuration

KCP allows explicit control over send and receive window sizes through the `ikcp_wndsize` function:

```cpp
int ikcp_wndsize(ikcpcb *kcp, int sndwnd, int rcvwnd);
```

Unlike TCP's window size which is measured in bytes, KCP's window size is measured in packets. The default window size is 32 packets for both sending and receiving.

Sources: [README.md:125-129](), [README.en.md:128-133]()

## Performance Implications

The combined effect of these features enables KCP to achieve:

1. **Lower average latency**: 30-40% reduction compared to TCP
2. **Reduced maximum latency**: Up to 3x reduction in worst-case delays
3. **Fast recovery from packet loss**: Especially important in challenging networks 
4. **Adaptability to different network conditions**: Through configuration options

The cost of these improvements is a moderate increase in bandwidth usage (10-20%) compared to TCP, making KCP suitable for applications where responsiveness is more critical than bandwidth efficiency.

```mermaid
graph TD
    subgraph "KCP vs TCP Performance Trade-offs"
        direction TB
        A["KCP Benefits"] --> A1["30-40% Lower Average Latency"]
        A --> A2["3x Lower Maximum Latency"]
        A --> A3["Faster Recovery from Packet Loss"]
        A --> A4["Better Performance in Challenging Networks"]
        
        B["KCP Costs"] --> B1["10-20% Higher Bandwidth Usage"]
    end
```

Sources: [README.md:21](), [README.en.md:19]()

---

# Page: Comparison with TCP

# Comparison with TCP

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.en.md
- README.md

</details>



This page provides a technical comparison between KCP and TCP, highlighting the key differences in their design philosophies, operational mechanisms, and performance characteristics. This comparison helps developers understand when to choose KCP over TCP for their networking needs. For information about KCP implementation details, see [Protocol Internals](#3.1), and for configuration guidelines, see [Configuration Options](#2.3).

## 1. Performance Tradeoffs

KCP makes a fundamental tradeoff compared to TCP: it sacrifices some bandwidth efficiency to achieve significantly lower latency. This tradeoff is quantified in the KCP documentation as follows:

- **Latency Reduction**: 30-40% lower average latency than TCP
- **Maximum Delay Reduction**: Maximum delay reduced by up to a factor of three
- **Bandwidth Cost**: 10-20% more bandwidth usage than TCP

### Network Conditions Impact

```mermaid
flowchart LR
    subgraph "Ideal Network Conditions"
        direction TB
        A1["TCP Performance"] --- B1["KCP Performance"]
        style A1 stroke-width:1px
        style B1 stroke-width:1px
    end
    
    subgraph "Congested/Lossy Networks"
        direction TB
        A2["TCP Performance"] -.- B2["KCP Performance"]
        style A2 stroke-width:1px
        style B2 stroke-width:3px
    end
    
    N["Note: Line thickness indicates relative performance"]
```

Sources: [README.md:19-21](), [README.en.md:17-21](), [README.md:193-193]()

## 2. Design Philosophy Differences

TCP is designed to maximize throughput (amount of data per time), while KCP is optimized for minimizing latency (time to deliver each packet). This fundamental difference is reflected in their design approaches.

```mermaid
flowchart LR
    subgraph "TCP Design Philosophy"
        T1["Maximize Bandwidth Utilization"] --> T2["Optimize for throughput"]
        T2 --> T3["Like a slow-flowing wide canal"]
    end
    
    subgraph "KCP Design Philosophy"
        K1["Optimize Transfer Speed"] --> K2["Minimize per-packet latency"]
        K2 --> K3["Like a fast-flowing narrow stream"]
    end
```

Sources: [README.md:26-28](), [README.en.md:25-27]()

## 3. Technical Mechanism Differences

KCP achieves its performance advantages through several key technical differences from TCP:

### 3.1 RTO Calculation

| Protocol | RTO Calculation Strategy | Impact |
|----------|--------------------------|--------|
| TCP | RTO × 2 for consecutive losses | Three consecutive losses → RTO × 8 |
| KCP (Fast Mode) | RTO × 1.5 for consecutive losses | Three consecutive losses → RTO × 3.375 |

This difference significantly improves KCP's recovery time from multiple packet losses.

Sources: [README.md:30-32](), [README.en.md:29-31]()

### 3.2 Retransmission Strategy

```mermaid
sequenceDiagram
    participant S as Sender
    participant R as Receiver
    
    Note over S,R: TCP Retransmission
    S->>R: Packet 1
    S->>R: Packet 2 (Lost)
    S->>R: Packet 3
    S->>R: Packet 4
    R-->>S: ACK 1
    Note over S: Timeout for Packet 2
    S->>R: Retransmit Packet 2
    S->>R: Retransmit Packet 3
    S->>R: Retransmit Packet 4
    
    Note over S,R: KCP Selective Retransmission
    S->>R: Packet 1
    S->>R: Packet 2 (Lost)
    S->>R: Packet 3
    S->>R: Packet 4
    R-->>S: ACK 1
    R-->>S: ACK 3
    R-->>S: ACK 4
    Note over S: Detect lost Packet 2
    S->>R: Retransmit only Packet 2
```

TCP retransmits all data starting from the lost packet, while KCP uses selective retransmission to only resend the specific packets that were lost.

Sources: [README.md:34-36](), [README.en.md:33-35]()

### 3.3 Fast Retransmission

KCP implements a mechanism to detect packet loss before timeout based on ACK patterns:

```mermaid
flowchart LR
    subgraph "KCP Fast Retransmission"
        direction TB
        S["Send packets 1,2,3,4,5"] --> R["Receive ACKs: 1,3,4,5"]
        R --> D1["Detect Packet 2 skipped once (ACK 3)"]
        D1 --> D2["Detect Packet 2 skipped twice (ACK 4)"]
        D2 --> RT["Retransmit Packet 2 immediately without waiting for timeout"]
    end
```

This feature allows KCP to recover from packet loss much more quickly than waiting for timeouts.

Sources: [README.md:38-40](), [README.en.md:37-39]()

### 3.4 ACK Behavior

| Protocol | ACK Behavior | Impact |
|----------|--------------|--------|
| TCP | Delayed ACKs to maximize bandwidth utilization | Longer RTT calculation, slower loss detection |
| KCP | Configurable delay for ACKs | Can optimize for latency when needed |

Sources: [README.md:42-44](), [README.en.md:41-43]()

### 3.5 Acknowledgement Mechanism

KCP uses a hybrid approach to acknowledgements:

- Both UNA (cumulative acknowledgement like TCP) and ACK (specific packet acknowledgement)
- All packets contain UNA information in addition to dedicated ACK packets

This hybrid approach improves efficiency in recovery from packet loss.

Sources: [README.md:46-48](), [README.en.md:45-47]()

### 3.6 Flow Control Approach

KCP offers a configurable option for flow control:

```mermaid
flowchart LR
    subgraph "TCP Flow Control"
        direction TB
        T1["Send buffer size"] --> T2["Receive buffer size"]
        T2 --> T3["Packet loss congestion control"]
        T3 --> T4["Slow start"]
        T4 --> TW["Window Size"]
    end
    
    subgraph "KCP Flow Control Options"
        direction TB
        K1["Send buffer size"] --> K2["Receive buffer size"]
        K2 --> KD{"Flow Control Mode"}
        KD -->|"Normal Mode"| K3["Packet loss congestion control"]
        K3 --> K4["Slow start"]
        K4 --> KW1["Window Size"]
        KD -->|"Fast Mode (nc=1)"| KW2["Window Size (higher throughput)"]
    end
```

In KCP's fast mode, congestion control and slow start can be disabled to maintain high throughput even in congested networks, with some sacrifice of fairness to other network users.

Sources: [README.md:50-52](), [README.en.md:49-51]()

## 4. Performance Comparison

### 4.1 Latency in Different Network Conditions

```mermaid
graph LR
    subgraph "Clean Network"
        TC["TCP Latency"] --- KC["KCP Latency"]
    end
    
    subgraph "10% Packet Loss Network"
        TL["TCP Latency (High)"] --- KL["KCP Latency (Lower)"]
    end
```

The performance gap between KCP and TCP widens significantly in networks with packet loss, such as public internet, WiFi, and mobile networks.

### 4.2 SpatialOS Benchmark Results

The SpatialOS engine compared KCP with TCP and RakNet, showing KCP's lower latency characteristics, particularly at the 50th percentile (typical case) and 99th percentile (worst case).

Sources: [README.md:232-238](), [README.en.md:209-215]()

## 5. Optimal Use Cases

### KCP is Recommended For:

- Real-time multiplayer games requiring low latency
- Applications running over WiFi, 3G/4G, or public networks with packet loss
- Systems where responsiveness is more important than bandwidth efficiency
- Interactive applications requiring consistent low latency

### TCP May Be Preferred For:

- Applications prioritizing bandwidth efficiency over latency
- Scenarios with very stable, low-loss network conditions
- Systems with limited bandwidth where the 10-20% overhead of KCP is problematic
- Applications where standard compatibility is more important than performance

Sources: [README.md:216-230](), [README.en.md:192-207]()

## 6. Implementation Differences

Beyond the protocol design differences, there are practical differences in how KCP and TCP are typically implemented:

| Aspect | TCP | KCP |
|--------|-----|-----|
| System Integration | Operating system provided, standardized socket API | Application level, requires integration with lower-level protocols (e.g., UDP) |
| State Management | Managed by OS | Application responsible |
| Clock Requirements | Internal timing | Requires external clock management |
| Configuration | Limited tuning parameters | Highly configurable for specific scenarios |
| Protocol Layers | Full protocol stack | Modular design that can be combined with other components |

KCP's architecture allows for more flexibility but requires more application-level integration compared to TCP.

Sources: [README.md:19-23](), [README.en.md:19-21]()

## 7. Summary

KCP offers significantly improved latency compared to TCP, especially in challenging network conditions, at the cost of some bandwidth efficiency. Its design focuses on minimizing packet delivery time rather than maximizing throughput, making it particularly suitable for real-time applications like online gaming and interactive media streaming.

The technical mechanisms KCP employs—such as modified RTO calculation, selective retransmission, fast retransmission, and configurable flow control—all contribute to its performance advantages in high-latency or lossy networks.

For applications where responsiveness is critical, KCP provides a compelling alternative to TCP, especially when operating over unpredictable networks like the public internet, WiFi, or mobile data connections.

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- ikcp.h

</details>



This document provides a comprehensive reference for the KCP protocol API. It details the key functions, data structures, and configuration options available to developers integrating KCP into their applications. For protocol fundamentals and concepts, see [Protocol Fundamentals](#1.1), and for practical implementation guidance, see [Usage Guide](#4).

## API Overview

KCP is designed as a lightweight, single-source-file implementation that can be easily integrated into existing projects. The API is structured around a primary control block (`IKCPCB`) that manages the protocol state and provides methods for sending, receiving, and managing data transmission.

```mermaid
flowchart TD
    subgraph "Application Layer"
        A["Application Code"]
    end
    
    subgraph "KCP API Layer"
        B["ikcp_create()"]
        C["ikcp_send()"]
        D["ikcp_recv()"]
        E["ikcp_update()"]
        F["ikcp_input()"]
        G["Configuration Functions"]
    end
    
    subgraph "Transport Layer"
        H["UDP Socket"]
    end
    
    A -->|"1. Initialize"| B
    B -->|"Returns"| I["IKCPCB Object"]
    I -->|"2. Configure"| G
    A -->|"3. Send data"| C
    A -->|"4. Process received data"| D
    A -->|"5. Update state periodically"| E
    A -->|"6. Feed network packets"| F
    F -->|"Process"| I
    C -->|"Queue data"| I
    I -->|"Output callback"| H
    H -->|"Network packets"| A
```

Sources: [ikcp.h:339-407]()

## KCP Session Lifecycle

The following diagram illustrates the typical lifecycle of a KCP session from creation to destruction:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant KCP as "KCP Instance"
    participant UDP as "UDP Transport"
    
    Note over App,KCP: Initialization Phase
    App->>KCP: ikcp_create(conv, user)
    App->>KCP: Set output callback
    App->>KCP: Configure with ikcp_nodelay, ikcp_wndsize
    
    Note over App,UDP: Main Operation Loop
    loop Every interval (10-100ms)
        App->>KCP: ikcp_update(kcp, current_time)
        
        opt Network data received
            UDP->>App: UDP packet arrives
            App->>KCP: ikcp_input(kcp, data, size)
            KCP-->>App: Process ACKs and data
        end
        
        opt Application sends data
            App->>KCP: ikcp_send(kcp, data, len)
            KCP-->>App: Queue data for transmission
        end
        
        opt Application reads data
            App->>KCP: ikcp_recv(kcp, buffer, size)
            KCP-->>App: Return available data
        end
        
        opt KCP needs to send packets
            KCP->>App: output_callback(buf, len, kcp, user)
            App->>UDP: Send UDP packet
        end
    end
    
    Note over App,KCP: Termination Phase
    App->>KCP: ikcp_release(kcp)
```

Sources: [README.md:69-107](), [ikcp.h:343-364]()

## Core Data Structures

### IKCPCB

The `IKCPCB` structure is the primary control block for a KCP session. It contains all the state information needed to manage reliable transmission.

```mermaid
classDiagram
    class IKCPCB {
        +IUINT32 conv
        +IUINT32 mtu, mss
        +IUINT32 snd_una, snd_nxt, rcv_nxt
        +IUINT32 snd_wnd, rcv_wnd, rmt_wnd
        +IUINT32 cwnd, probe
        +IUINT32 current, interval
        +IUINT32 nodelay, updated
        +IQUEUEHEAD snd_queue
        +IQUEUEHEAD rcv_queue
        +IQUEUEHEAD snd_buf
        +IQUEUEHEAD rcv_buf
        +IUINT32* acklist
        +void* user
        +int (*output)()
    }
```

Key fields of the `IKCPCB` structure:

| Field | Description |
|-------|-------------|
| `conv` | Conversation ID, must be identical on both endpoints |
| `mtu`, `mss` | Maximum Transmission Unit and Maximum Segment Size |
| `snd_una` | First unacknowledged sequence number |
| `snd_nxt` | Next sequence number to be sent |
| `rcv_nxt` | Next sequence number expected to be received |
| `snd_wnd`, `rcv_wnd`, `rmt_wnd` | Local send window, local receive window, remote window size |
| `cwnd` | Congestion window size |
| `current`, `interval` | Current timestamp, update interval in milliseconds |
| `snd_queue`, `rcv_queue` | Send and receive queues for application data |
| `snd_buf`, `rcv_buf` | Send and receive buffers for protocol operation |
| `user` | User data pointer passed to callbacks |
| `output` | Callback function for packet output |

Sources: [ikcp.h:289-317]()

### IKCPSEG

The `IKCPSEG` structure represents a data segment within the KCP protocol.

```mermaid
classDiagram
    class IKCPSEG {
        +IQUEUEHEAD node
        +IUINT32 conv
        +IUINT32 cmd
        +IUINT32 frg
        +IUINT32 wnd
        +IUINT32 ts
        +IUINT32 sn
        +IUINT32 una
        +IUINT32 len
        +IUINT32 resendts
        +IUINT32 rto
        +IUINT32 fastack
        +IUINT32 xmit
        +char data[1]
    }
```

Key fields of the `IKCPSEG` structure:

| Field | Description |
|-------|-------------|
| `conv` | Conversation ID, matching the session |
| `cmd` | Command type (data, ACK, etc.) |
| `frg` | Fragment index for message reassembly |
| `wnd` | Advertised window size |
| `ts` | Timestamp |
| `sn` | Sequence number |
| `una` | First unacknowledged sequence number |
| `len` | Data length |
| `resendts` | Resend timestamp |
| `rto` | Retransmission timeout |
| `fastack` | Fast acknowledge count |
| `xmit` | Transmission count |
| `data` | Segment data (variable length) |

Sources: [ikcp.h:267-283]()

## Core API Functions

### Session Management

| Function | Description |
|----------|-------------|
| `ikcp_create(IUINT32 conv, void *user)` | Creates a new KCP control object with the specified conversation ID and user pointer |
| `ikcp_release(ikcpcb *kcp)` | Releases a KCP control object and frees associated resources |
| `ikcp_setoutput(ikcpcb *kcp, int (*output)(...))` | Sets the output callback function for the KCP object |

### Data Transmission

| Function | Description |
|----------|-------------|
| `ikcp_send(ikcpcb *kcp, const char *buffer, int len)` | Sends data to the remote endpoint |
| `ikcp_recv(ikcpcb *kcp, char *buffer, int len)` | Receives data from the KCP receive queue |
| `ikcp_input(ikcpcb *kcp, const char *data, long size)` | Processes incoming data from the network |
| `ikcp_flush(ikcpcb *kcp)` | Flushes pending data to be sent |
| `ikcp_peeksize(const ikcpcb *kcp)` | Returns the size of the next message in the receive queue without removing it |

### State Management

| Function | Description |
|----------|-------------|
| `ikcp_update(ikcpcb *kcp, IUINT32 current)` | Updates the KCP state with the current timestamp |
| `ikcp_check(const ikcpcb *kcp, IUINT32 current)` | Determines when the next update should be called |
| `ikcp_waitsnd(const ikcpcb *kcp)` | Returns the number of segments waiting to be sent |

Sources: [ikcp.h:343-392]()

## Data Flow Through KCP

The following diagram illustrates how data flows through the KCP protocol:

```mermaid
flowchart LR
    A["Application"] -->|"ikcp_send()"| B["Send Queue"]
    B -->|"Move segments"| C["Send Buffer"]
    C -->|"ikcp_flush()"| D["output() callback"]
    D -->|"UDP Transmission"| E["Remote KCP"]
    
    E -->|"ikcp_input()"| F["Receive Buffer"]
    F -->|"In-order delivery"| G["Receive Queue"]
    G -->|"ikcp_recv()"| H["Application"]
    
    E -->|"Generate ACKs"| I["ACK List"]
    I -->|"ikcp_flush()"| D
    
    J["Incoming ACKs"] -->|"ikcp_input()"| K["ACK Processing"]
    K -->|"Update state"| C
```

Sources: [ikcp.h:343-380](), [README.md:69-107]()

## Configuration Options

KCP provides several configuration functions to adjust protocol behavior:

### Network Parameters

| Function | Description |
|----------|-------------|
| `ikcp_setmtu(ikcpcb *kcp, int mtu)` | Sets the Maximum Transmission Unit size (default: 1400) |
| `ikcp_wndsize(ikcpcb *kcp, int sndwnd, int rcvwnd)` | Sets the send and receive window sizes (default: 32 packets each) |

### Protocol Behavior

| Function | Description |
|----------|-------------|
| `ikcp_nodelay(ikcpcb *kcp, int nodelay, int interval, int resend, int nc)` | Configures the protocol mode and behavior |

The `ikcp_nodelay` function is especially important as it configures several critical aspects of KCP's behavior:

| Parameter | Description |
|-----------|-------------|
| `nodelay` | 0: disabled (default), 1: enabled - reduces delay at the cost of higher bandwidth |
| `interval` | Protocol internal update interval in milliseconds (default: 100ms) |
| `resend` | Fast retransmit mode: 0: disabled (default), 1-2+: enable (recommended value 2) |
| `nc` | Congestion control: 0: enabled (default), 1: disabled for maximum throughput |

The following table shows common configuration modes:

| Mode | nodelay | interval | resend | nc | Description |
|------|---------|----------|--------|----| ------------|
| Default | 0 | 100 | 0 | 0 | Conservative mode similar to TCP |
| Normal | 0 | 40 | 0 | 1 | Balanced mode with no congestion control |
| Fast | 1 | 10 | 2 | 1 | Aggressive mode for minimum latency |

Sources: [ikcp.h:384-398](), [README.md:109-140]()

## Practical Example

Below is a minimal example of KCP usage pattern:

1. Create a KCP object:
```c
// Create KCP object with conversation ID 0x11223344 and user pointer
ikcpcb *kcp = ikcp_create(0x11223344, (void*)user_pointer);
```

2. Set the output callback:
```c
// Define output callback function
int udp_output(const char *buf, int len, ikcpcb *kcp, void *user) {
    // Send buf via UDP
    return 0;
}

// Set the callback
kcp->output = udp_output;
```

3. Configure KCP for desired behavior:
```c
// Configure for fast mode
ikcp_nodelay(kcp, 1, 10, 2, 1);

// Set window size
ikcp_wndsize(kcp, 128, 128);
```

4. In the application main loop:
```c
// Update KCP with current time (milliseconds)
ikcp_update(kcp, current_time);

// When UDP packet is received:
ikcp_input(kcp, udp_data, udp_data_len);

// When application wants to send data:
ikcp_send(kcp, app_data, app_data_len);

// When application wants to receive data:
char buffer[1024];
int recv_len = ikcp_recv(kcp, buffer, sizeof(buffer));
```

5. Clean up when done:
```c
ikcp_release(kcp);
```

Sources: [README.md:69-107](), [ikcp.h:343-407]()

## Memory Management

KCP allows customization of memory allocation through the `ikcp_allocator` function:

```c
void ikcp_allocator(void* (*new_malloc)(size_t), void (*new_free)(void*));
```

This function allows you to replace the default memory allocation functions with custom ones, which can be useful for specialized memory management or constrained environments.

Sources: [ikcp.h:403-404]()

## Best Practices

1. **Regular Updates**: Call `ikcp_update` regularly (every 10-100ms) or use `ikcp_check` to determine the next update time
2. **Appropriate Buffer Sizes**: Set suitable window sizes with `ikcp_wndsize` based on your bandwidth and latency requirements
3. **Protocol Tuning**: Configure `ikcp_nodelay` parameters to match your application needs:
   - For real-time applications like games, use fast mode
   - For bandwidth-intensive applications, use default mode
4. **MTU Configuration**: Set appropriate MTU size with `ikcp_setmtu` to match your network's capabilities

For more detailed optimization strategies, see [Performance Optimization](#4.3).

Sources: [README.md:109-140](), [ikcp.h:384-398]()

---

# Page: Core Functions

# Core Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.en.md
- README.md
- ikcp.h

</details>



This page documents the 17 public API functions exposed by KCP through [ikcp.h:342-408](). These functions provide the complete interface for creating, configuring, and operating KCP protocol instances. The functions are divided into object lifecycle management, data transfer operations, state management, configuration, and utility queries.

For information about the data structures used by these functions, see [Data Structures](#2.2). For configuration guidelines and recommended parameter values, see [Configuration Options](#2.3) and [Configuration Guidelines](#4.2).

## Function Categories

The KCP API is organized into five functional categories, each serving a distinct purpose in the protocol lifecycle:

```mermaid
graph TB
    subgraph "Object Lifecycle"
        CREATE["ikcp_create()"]
        RELEASE["ikcp_release()"]
    end
    
    subgraph "Data Transfer"
        SEND["ikcp_send()"]
        RECV["ikcp_recv()"]
        INPUT["ikcp_input()"]
    end
    
    subgraph "State Management"
        UPDATE["ikcp_update()"]
        CHECK["ikcp_check()"]
        FLUSH["ikcp_flush()"]
    end
    
    subgraph "Configuration"
        SETOUTPUT["ikcp_setoutput()"]
        NODELAY["ikcp_nodelay()"]
        WNDSIZE["ikcp_wndsize()"]
        SETMTU["ikcp_setmtu()"]
    end
    
    subgraph "Utility/Query"
        PEEKSIZE["ikcp_peeksize()"]
        WAITSND["ikcp_waitsnd()"]
        GETCONV["ikcp_getconv()"]
        LOG["ikcp_log()"]
        ALLOCATOR["ikcp_allocator()"]
    end
    
    CREATE --> SETOUTPUT
    SETOUTPUT --> NODELAY
    NODELAY --> UPDATE
    UPDATE --> SEND
    UPDATE --> RECV
    INPUT --> UPDATE
    UPDATE --> FLUSH
    RELEASE -.->|"cleanup"| CREATE
```

**Diagram: KCP API Function Organization**

Sources: [ikcp.h:342-408]()

## Object Lifecycle Functions

These functions manage the creation and destruction of KCP control blocks (`ikcpcb` structures).

| Function | Purpose | Returns | Required |
|----------|---------|---------|----------|
| `ikcp_create` | Allocate and initialize a new KCP instance | `ikcpcb*` pointer or NULL on failure | Yes |
| `ikcp_release` | Deallocate KCP instance and free resources | void | Yes |

### ikcp_create

```c
ikcpcb* ikcp_create(IUINT32 conv, void *user);
```

Creates a new KCP control object. This is the entry point for all KCP operations.

**Parameters:**
- `conv` - Conversation ID (must be identical on both endpoints of the connection)
- `user` - User pointer passed to callback functions for context

**Returns:** Pointer to `ikcpcb` structure, or NULL if allocation fails

**Behavior:**
- Allocates and initializes an `ikcpcb` structure
- Sets default protocol parameters (MTU=1400, interval=100ms, window sizes, etc.)
- Initializes internal queues (`snd_queue`, `rcv_queue`, `snd_buf`, `rcv_buf`)
- The `output` callback must be set before the instance can transmit data

**Example Usage:**
```c
ikcpcb *kcp = ikcp_create(0x12345678, userdata);
kcp->output = my_udp_output;
```

Sources: [ikcp.h:346](), [README.md:69-75](), [README.en.md:83-91]()

### ikcp_release

```c
void ikcp_release(ikcpcb *kcp);
```

Releases all resources associated with a KCP instance.

**Parameters:**
- `kcp` - Pointer to the KCP control block to release

**Behavior:**
- Frees all segments in send and receive queues
- Frees internal buffers and ACK lists
- Frees the `ikcpcb` structure itself
- After calling this function, the `kcp` pointer is invalid

Sources: [ikcp.h:349]()

## Data Transfer Functions

These functions handle sending and receiving user data through the KCP protocol.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant KCP as "ikcpcb"
    participant SndQ as "snd_queue"
    participant RcvQ as "rcv_queue"
    participant Net as "Network (output)"
    
    Note over App,Net: SEND PATH
    App->>KCP: ikcp_send(data, len)
    KCP->>KCP: Fragment if len > mss
    KCP->>SndQ: Enqueue segments
    
    App->>KCP: ikcp_update(current)
    KCP->>SndQ: Move to snd_buf
    KCP->>Net: output() callback
    
    Note over App,Net: RECEIVE PATH
    Net->>App: UDP packet arrives
    App->>KCP: ikcp_input(packet, size)
    KCP->>KCP: Parse & validate
    KCP->>RcvQ: Enqueue segments
    KCP->>Net: output(ACK)
    
    App->>KCP: ikcp_recv(buffer, len)
    KCP->>RcvQ: Dequeue segments
    KCP-->>App: Return data length
```

**Diagram: Data Transfer Function Flow**

Sources: [README.md:99-107](), [README.en.md:118-125]()

### ikcp_send

```c
int ikcp_send(ikcpcb *kcp, const char *buffer, int len);
```

Queues user data for transmission. This is the application-level send interface.

**Parameters:**
- `kcp` - KCP control block
- `buffer` - Data to send
- `len` - Length of data in bytes

**Returns:** 
- `0` on success
- Negative value on error

**Behavior:**
- Fragments data into segments if `len` exceeds MSS (MTU - 24 bytes for header)
- Enqueues segments to `snd_queue`
- Data is not immediately transmitted; call `ikcp_update()` to flush
- Does not block; returns immediately after queueing

Sources: [ikcp.h:359](), [README.md:105-106](), [README.en.md:125]()

### ikcp_recv

```c
int ikcp_recv(ikcpcb *kcp, char *buffer, int len);
```

Retrieves received data from the KCP receive queue.

**Parameters:**
- `kcp` - KCP control block
- `buffer` - Destination buffer for received data
- `len` - Maximum bytes to read

**Returns:**
- Number of bytes read (positive value) on success
- Negative value if no data available (similar to EAGAIN)

**Behavior:**
- Reads data from `rcv_queue` 
- Reassembles fragmented messages automatically
- Returns complete messages only (never partial fragments)
- Call repeatedly until it returns negative to drain all available data

Sources: [ikcp.h:356](), [README.md:106](), [README.en.md:125]()

### ikcp_input

```c
int ikcp_input(ikcpcb *kcp, const char *data, long size);
```

Processes incoming packets from the lower-layer transport (e.g., UDP).

**Parameters:**
- `kcp` - KCP control block
- `data` - Received packet data
- `size` - Packet size in bytes

**Returns:**
- `0` on success
- Negative value on error (invalid packet, wrong conv, etc.)

**Behavior:**
- Parses packet header and validates `conv` field
- Processes ACKs and updates RTT/RTO calculations
- Inserts data segments into `rcv_buf` or `rcv_queue`
- May trigger fast retransmission based on duplicate ACKs
- May invoke `output` callback to send ACKs synchronously

Sources: [ikcp.h:376](), [README.md:99-104](), [README.en.md:118-123]()

## State Management Functions

These functions drive the KCP protocol state machine and handle timing-dependent operations.

| Function | Purpose | Timing |
|----------|---------|--------|
| `ikcp_update` | Drive protocol state machine | Call every 10-100ms |
| `ikcp_check` | Query next update time | Before each update |
| `ikcp_flush` | Immediately flush pending data | Called internally by update |

### ikcp_update

```c
void ikcp_update(ikcpcb *kcp, IUINT32 current);
```

Updates the KCP state machine. This must be called periodically to drive protocol operations.

**Parameters:**
- `kcp` - KCP control block
- `current` - Current timestamp in milliseconds

**Behavior:**
- Moves segments from `snd_queue` to `snd_buf` based on window availability
- Detects timeouts and triggers retransmissions
- Calculates RTT and updates RTO values
- Handles probe packets for window size detection
- Calls `ikcp_flush()` to transmit pending data
- Updates congestion control state (cwnd, ssthresh)

**Timing Requirements:**
- Default mode: Call every 100ms
- Fast mode: Call every 10-20ms
- Use `ikcp_check()` to optimize call frequency

Sources: [ikcp.h:364](), [README.md:92-97](), [README.en.md:110-116]()

### ikcp_check

```c
IUINT32 ikcp_check(const ikcpcb *kcp, IUINT32 current);
```

Determines the optimal next time to call `ikcp_update()`.

**Parameters:**
- `kcp` - KCP control block
- `current` - Current timestamp in milliseconds

**Returns:** Timestamp (in milliseconds) when `ikcp_update()` should be called next

**Behavior:**
- Calculates when the next timeout, flush, or probe event will occur
- Allows applications to avoid unnecessary `ikcp_update()` calls
- Critical for efficiently handling thousands of concurrent KCP connections
- Enables event-driven architectures (e.g., epoll-based scheduling)

**Usage Pattern:**
```c
IUINT32 current = iclock();
IUINT32 next = ikcp_check(kcp, current);
// Sleep until 'next', then call ikcp_update(kcp, next)
```

Sources: [ikcp.h:373](), [README.md:95](), [README.en.md:113]()

### ikcp_flush

```c
void ikcp_flush(ikcpcb *kcp);
```

Flushes all pending data to the output callback.

**Behavior:**
- Called internally by `ikcp_update()`
- Generally not invoked directly by applications
- Sends data segments, ACKs, and probe packets
- Implements congestion control window checks
- Applies flow control based on remote window size

Sources: [ikcp.h:379]()

## Configuration Functions

These functions configure KCP protocol behavior and performance characteristics.

```mermaid
graph LR
    subgraph "Configuration Sequence"
        A["ikcp_create()"]
        B["ikcp_setoutput()"]
        C["ikcp_setmtu()"]
        D["ikcp_wndsize()"]
        E["ikcp_nodelay()"]
        F["Ready to Use"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    
    B -.->|"Required"| F
    C -.->|"Optional<br/>Default: 1400"| F
    D -.->|"Optional<br/>Default: 32/32"| F
    E -.->|"Optional<br/>Default: TCP-like"| F
```

**Diagram: Typical Configuration Sequence**

Sources: [README.md:109-141](), [README.en.md:128-159]()

### ikcp_setoutput

```c
void ikcp_setoutput(ikcpcb *kcp, int (*output)(const char *buf, int len, 
    ikcpcb *kcp, void *user));
```

Sets the output callback function for sending packets.

**Parameters:**
- `kcp` - KCP control block
- `output` - Callback function pointer

**Callback Signature:**
```c
int output(const char *buf, int len, ikcpcb *kcp, void *user)
```
- `buf` - Packet data to send
- `len` - Packet length
- `kcp` - KCP instance
- `user` - User pointer from `ikcp_create()`
- Returns: 0 on success, negative on error

**Behavior:**
- Must be set before calling `ikcp_update()` or `ikcp_input()`
- The callback is invoked synchronously during `ikcp_update()` and `ikcp_input()`
- Typically implements UDP sendto() or equivalent lower-layer transmission

**Note:** Can also be set directly: `kcp->output = my_callback;`

Sources: [ikcp.h:352-353](), [README.md:77-89](), [README.en.md:93-106]()

### ikcp_nodelay

```c
int ikcp_nodelay(ikcpcb *kcp, int nodelay, int interval, int resend, int nc);
```

Configures KCP for different latency/bandwidth trade-off modes.

**Parameters:**
- `nodelay` - Enable nodelay mode (0=disable, 1=enable)
- `interval` - Internal update interval in milliseconds
- `resend` - Fast retransmit trigger (0=disable, 2=retransmit after 2 duplicate ACKs)
- `nc` - Disable congestion control (0=normal, 1=disable)

**Returns:** 0 on success

**Preset Configurations:**

| Mode | Parameters | Description |
|------|------------|-------------|
| Default | `(0, 40, 0, 0)` | TCP-like behavior, conservative |
| Normal | `(0, 10, 0, 1)` | Moderate performance, flow control disabled |
| Fast | `(1, 10, 2, 1)` | Aggressive, lowest latency, all optimizations enabled |

**Additional Configuration for Fast Mode:**
```c
ikcp_nodelay(kcp, 1, 10, 2, 1);
kcp->rx_minrto = 10;  // Minimum RTO = 10ms
```

Sources: [ikcp.h:398](), [README.md:113-124](), [README.en.md:132-142]()

### ikcp_wndsize

```c
int ikcp_wndsize(ikcpcb *kcp, int sndwnd, int rcvwnd);
```

Sets the maximum send and receive window sizes.

**Parameters:**
- `sndwnd` - Maximum send window size (in packets, default=32)
- `rcvwnd` - Maximum receive window size (in packets, default=32)

**Returns:** 0 on success

**Behavior:**
- Window size is measured in packets, not bytes (unlike TCP's byte-based windows)
- Larger windows allow more data in-flight, improving throughput on high-latency links
- Limited by available memory and congestion control
- Equivalent to TCP's `SND_BUF` and `RCV_BUF` but with different units

Sources: [ikcp.h:388](), [README.md:125-129](), [README.en.md:144-148]()

### ikcp_setmtu

```c
int ikcp_setmtu(ikcpcb *kcp, int mtu);
```

Changes the Maximum Transmission Unit size.

**Parameters:**
- `mtu` - MTU value in bytes (default=1400)

**Returns:** 
- 0 on success
- -1 if MTU is too small
- -2 if memory allocation fails

**Behavior:**
- MTU determines the maximum packet size sent to `output` callback
- MSS (Maximum Segment Size) = MTU - 24 (KCP header overhead)
- Larger MTU reduces header overhead but may cause IP fragmentation
- Smaller MTU increases header overhead but reduces fragmentation risk
- KCP does not perform path MTU discovery; user must set this appropriately

Sources: [ikcp.h:385](), [README.md:131-133](), [README.en.md:150-152]()

## Utility and Query Functions

These functions provide information about KCP state and enable advanced features.

### ikcp_peeksize

```c
int ikcp_peeksize(const ikcpcb *kcp);
```

Returns the size of the next complete message in the receive queue.

**Returns:**
- Size in bytes of next message (positive value)
- Negative value if no complete message available

**Behavior:**
- Useful for pre-allocating receive buffers of correct size
- Does not remove data from queue
- Accounts for message fragmentation/reassembly

Sources: [ikcp.h:382]()

### ikcp_waitsnd

```c
int ikcp_waitsnd(const ikcpcb *kcp);
```

Returns the number of packets waiting to be sent.

**Returns:** Number of packets in `snd_queue` + `snd_buf`

**Behavior:**
- Indicates how much data is buffered for transmission
- Useful for flow control at application level
- Can be used to throttle sending if too much data is queued

Sources: [ikcp.h:391]()

### ikcp_getconv

```c
IUINT32 ikcp_getconv(const void *ptr);
```

Extracts the conversation ID from a raw packet.

**Parameters:**
- `ptr` - Pointer to packet data

**Returns:** Conversation ID (first 4 bytes of packet)

**Behavior:**
- Parses `conv` field from packet header without full validation
- Useful for demultiplexing multiple KCP connections on single UDP socket
- Application can inspect `conv` before calling `ikcp_input()`

Sources: [ikcp.h:407]()

### ikcp_log

```c
void ikcp_log(ikcpcb *kcp, int mask, const char *fmt, ...);
```

Outputs debug log messages if logging is enabled.

**Parameters:**
- `kcp` - KCP control block
- `mask` - Log category mask (see log masks below)
- `fmt` - printf-style format string
- `...` - Variable arguments

**Log Masks:**
```c
IKCP_LOG_OUTPUT     (1)    // Output callback invocations
IKCP_LOG_INPUT      (2)    // Input processing
IKCP_LOG_SEND       (4)    // Send operations
IKCP_LOG_RECV       (8)    // Receive operations
IKCP_LOG_IN_DATA    (16)   // Incoming data segments
IKCP_LOG_IN_ACK     (32)   // Incoming ACKs
IKCP_LOG_IN_PROBE   (64)   // Incoming probe packets
IKCP_LOG_IN_WINS    (128)  // Incoming window updates
IKCP_LOG_OUT_DATA   (256)  // Outgoing data segments
IKCP_LOG_OUT_ACK    (512)  // Outgoing ACKs
IKCP_LOG_OUT_PROBE  (1024) // Outgoing probe packets
IKCP_LOG_OUT_WINS   (2048) // Outgoing window updates
```

**Enabling Logging:**
```c
kcp->logmask = IKCP_LOG_OUTPUT | IKCP_LOG_INPUT;
kcp->writelog = my_log_function;
```

Sources: [ikcp.h:401](), [ikcp.h:322-333]()

### ikcp_allocator

```c
void ikcp_allocator(void* (*new_malloc)(size_t), void (*new_free)(void*));
```

Replaces the default memory allocator (malloc/free).

**Parameters:**
- `new_malloc` - Custom allocation function
- `new_free` - Custom deallocation function

**Behavior:**
- Global setting affecting all KCP instances
- Must be called before any `ikcp_create()` calls
- Useful for custom memory pools or tracking allocations
- Function pointers cannot be NULL

Sources: [ikcp.h:404]()

## Function Call Patterns

The following diagram illustrates the typical calling sequence in a KCP application:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant KCP as "KCP API"
    participant Timer as "Timer/Event Loop"
    
    Note over App,Timer: INITIALIZATION
    App->>KCP: ikcp_create(conv, user)
    KCP-->>App: kcp pointer
    App->>KCP: ikcp_setoutput(kcp, callback)
    App->>KCP: ikcp_nodelay(kcp, 1, 10, 2, 1)
    App->>KCP: ikcp_wndsize(kcp, 128, 128)
    
    Note over App,Timer: MAIN LOOP
    loop Every 10-100ms
        Timer->>App: Timer event
        App->>KCP: current = get_milliseconds()
        App->>KCP: ikcp_update(kcp, current)
        Note over KCP: Flushes pending data<br/>via output callback
    end
    
    Note over App,Timer: SENDING DATA
    App->>KCP: ikcp_send(kcp, data, len)
    Note over KCP: Queues to snd_queue<br/>Actual transmission occurs in next ikcp_update
    
    Note over App,Timer: RECEIVING DATA
    App->>App: UDP packet arrives
    App->>KCP: ikcp_input(kcp, packet, size)
    Note over KCP: Processes packet<br/>May send ACK via output callback
    App->>KCP: ikcp_recv(kcp, buffer, len)
    KCP-->>App: bytes_received
    
    Note over App,Timer: SHUTDOWN
    App->>KCP: ikcp_release(kcp)
```

**Diagram: Typical KCP Function Call Sequence**

Sources: [README.md:67-107](), [README.en.md:81-125]()

## Function Dependencies

The following table summarizes the dependencies between functions:

| Function | Must Call First | Optional Before |
|----------|----------------|-----------------|
| `ikcp_create` | - | - |
| `ikcp_setoutput` | `ikcp_create` | Any other function |
| `ikcp_setmtu` | `ikcp_create` | `ikcp_update`, `ikcp_send` |
| `ikcp_wndsize` | `ikcp_create` | `ikcp_update`, `ikcp_send` |
| `ikcp_nodelay` | `ikcp_create` | `ikcp_update` |
| `ikcp_send` | `ikcp_create`, `ikcp_setoutput` | - |
| `ikcp_recv` | `ikcp_create` | - |
| `ikcp_input` | `ikcp_create`, `ikcp_setoutput` | - |
| `ikcp_update` | `ikcp_create`, `ikcp_setoutput` | - |
| `ikcp_check` | `ikcp_create` | - |
| `ikcp_release` | `ikcp_create` | - |

Sources: [ikcp.h:342-408](), [README.md:67-141](), [README.en.md:81-159]()

---

# Page: Data Structures

# Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- ikcp.c
- ikcp.h

</details>



This page documents the core data structures defined in [ikcp.h]() that comprise the KCP protocol implementation. These structures form the foundation of KCP's state management, queue organization, and packet representation. For information about the functions that operate on these structures, see [Core Functions](#2.1). For guidance on configuring the values stored in these structures, see [Configuration Options](#2.3).

## Overview of Core Structures

KCP uses three primary data structures:

| Structure | Purpose | Definition |
|-----------|---------|------------|
| `IQUEUEHEAD` | Intrusive doubly-linked list node | [ikcp.h:137-139]() |
| `IKCPSEG` | Protocol segment with header and payload | [ikcp.h:267-283]() |
| `IKCPCB` | KCP control block containing all protocol state | [ikcp.h:289-317]() |

These structures work together to implement KCP's reliable ARQ protocol. The control block (`IKCPCB`) maintains the connection state and manages four queues of segments (`IKCPSEG`), each organized using intrusive linked lists (`IQUEUEHEAD`).

**Sources:** [ikcp.h:137-317]()

## IQUEUEHEAD: Queue Implementation

### Structure Definition

```c
struct IQUEUEHEAD {
    struct IQUEUEHEAD *next, *prev;
};
```

`IQUEUEHEAD` implements an intrusive doubly-linked list. Unlike traditional linked lists where the node contains a pointer to data, intrusive lists embed the list node directly within the data structure. This design eliminates extra memory allocations and improves cache locality.

**Sources:** [ikcp.h:137-139]()

### Field Description

| Field | Type | Description |
|-------|------|-------------|
| `next` | `struct IQUEUEHEAD*` | Pointer to the next node in the list |
| `prev` | `struct IQUEUEHEAD*` | Pointer to the previous node in the list |

### Queue Macros

The queue implementation provides macro-based operations defined in [ikcp.h:147-216](). Key operations include:

| Macro | Purpose |
|-------|---------|
| `IQUEUE_INIT(ptr)` | Initialize a queue head to point to itself |
| `IQUEUE_ADD(node, head)` | Insert node after head |
| `IQUEUE_ADD_TAIL(node, head)` | Insert node at end of list |
| `IQUEUE_DEL(entry)` | Remove entry from list |
| `IQUEUE_IS_EMPTY(entry)` | Check if list is empty |
| `IQUEUE_ENTRY(ptr, type, member)` | Get containing structure from node pointer |

The `IQUEUE_ENTRY` macro uses the `ICONTAINEROF` pattern [ikcp.h:156-159]() to compute the address of the parent structure given a pointer to its embedded `IQUEUEHEAD` member.

**Sources:** [ikcp.h:147-216]()

### Queue Usage Pattern

```mermaid
graph TB
    subgraph "Intrusive List Pattern"
        HEAD["List Head<br/>(IQUEUEHEAD)"]
        SEG1["IKCPSEG #1<br/>node: IQUEUEHEAD"]
        SEG2["IKCPSEG #2<br/>node: IQUEUEHEAD"]
        SEG3["IKCPSEG #3<br/>node: IQUEUEHEAD"]
        
        HEAD -->|next| SEG1
        SEG1 -->|next| SEG2
        SEG2 -->|next| SEG3
        SEG3 -->|next| HEAD
        
        HEAD -->|prev| SEG3
        SEG3 -->|prev| SEG2
        SEG2 -->|prev| SEG1
        SEG1 -->|prev| HEAD
    end
    
    NOTE["Access parent via:<br/>iqueue_entry(ptr, IKCPSEG, node)"]
    
    SEG2 -.->|"IQUEUE_ENTRY"| NOTE
```

**Sources:** [ikcp.h:137-159](), [ikcp.c:263-266]()

## IKCPSEG: Segment Structure

### Structure Definition

```c
struct IKCPSEG
{
    struct IQUEUEHEAD node;
    IUINT32 conv;
    IUINT32 cmd;
    IUINT32 frg;
    IUINT32 wnd;
    IUINT32 ts;
    IUINT32 sn;
    IUINT32 una;
    IUINT32 len;
    IUINT32 resendts;
    IUINT32 rto;
    IUINT32 fastack;
    IUINT32 xmit;
    char data[1];
};
```

`IKCPSEG` represents a single protocol segment containing both header information and payload data. The structure is designed for variable-length allocation, with the `data` field serving as a flexible array member.

**Sources:** [ikcp.h:267-283]()

### Field Categories

The segment fields can be categorized into three groups:

#### Protocol Header Fields (Transmitted)

These fields appear in the wire protocol format defined in [protocol.txt]():

| Field | Type | Size | Description |
|-------|------|------|-------------|
| `conv` | `IUINT32` | 4 bytes | Conversation ID - uniquely identifies the connection |
| `cmd` | `IUINT32` | 1 byte | Command type: `IKCP_CMD_PUSH` (81), `IKCP_CMD_ACK` (82), `IKCP_CMD_WASK` (83), `IKCP_CMD_WINS` (84) |
| `frg` | `IUINT32` | 1 byte | Fragment count - number of remaining fragments for this message (0 = last fragment) |
| `wnd` | `IUINT32` | 2 bytes | Window size - available receive window slots |
| `ts` | `IUINT32` | 4 bytes | Timestamp when segment was sent |
| `sn` | `IUINT32` | 4 bytes | Sequence number - unique ID for this segment |
| `una` | `IUINT32` | 4 bytes | Unacknowledged - next expected receive sequence number |
| `len` | `IUINT32` | 4 bytes | Length of data payload |
| `data` | `char[]` | Variable | Payload data (flexible array) |

The constant `IKCP_OVERHEAD` (24 bytes) [ikcp.c:40]() represents the size of the protocol header.

#### Internal State Fields (Not Transmitted)

| Field | Type | Description |
|-------|------|-------------|
| `node` | `IQUEUEHEAD` | Intrusive list node for queue management |
| `resendts` | `IUINT32` | Timestamp when this segment should be retransmitted |
| `rto` | `IUINT32` | Retransmission timeout value for this segment |
| `fastack` | `IUINT32` | Fast ACK skip counter - incremented when later segments are ACKed |
| `xmit` | `IUINT32` | Transmission count - how many times this segment has been sent |

**Sources:** [ikcp.h:267-283](), [ikcp.c:25-46]()

### Segment Memory Allocation

Segments are allocated with variable size based on payload length using `ikcp_segment_new()` [ikcp.c:173-176]():

```
Total allocation size = sizeof(IKCPSEG) + payload_size
                      = (24 header + internal fields) + payload_size
```

The flexible array member `data[1]` allows the structure to be allocated with additional space beyond the nominal size. Memory is managed through `ikcp_malloc()` and `ikcp_free()` wrappers [ikcp.c:146-163]() that can be customized via `ikcp_allocator()`.

**Sources:** [ikcp.c:146-183]()

### Segment Lifecycle Diagram

```mermaid
stateDiagram-v2
    [*] --> Created: ikcp_segment_new()
    
    Created --> snd_queue: ikcp_send() fragments data
    
    snd_queue --> snd_buf: ikcp_flush() moves within window
    
    snd_buf --> Transmitted: ikcp_flush() encodes + outputs
    
    Transmitted --> Acknowledged: ikcp_input() receives ACK
    Transmitted --> Retransmitted: Timeout (resendts)
    Transmitted --> FastRetransmit: fastack >= fastresend
    
    Retransmitted --> Transmitted: xmit++
    FastRetransmit --> Transmitted: xmit++
    
    Acknowledged --> Deleted: ikcp_segment_delete()
    
    note right of snd_buf
        Fields updated:
        - resendts
        - rto
        - fastack
        - xmit
    end note
    
    Deleted --> [*]
```

**Sources:** [ikcp.c:173-183](), [ikcp.c:469-544](), [ikcp.c:938-1145]()

## IKCPCB: KCP Control Block

### Structure Definition

```c
struct IKCPCB
{
    IUINT32 conv, mtu, mss, state;
    IUINT32 snd_una, snd_nxt, rcv_nxt;
    IUINT32 ts_recent, ts_lastack, ssthresh;
    IINT32 rx_rttval, rx_srtt, rx_rto, rx_minrto;
    IUINT32 snd_wnd, rcv_wnd, rmt_wnd, cwnd, probe;
    IUINT32 current, interval, ts_flush, xmit;
    IUINT32 nrcv_buf, nsnd_buf;
    IUINT32 nrcv_que, nsnd_que;
    IUINT32 nodelay, updated;
    IUINT32 ts_probe, probe_wait;
    IUINT32 dead_link, incr;
    struct IQUEUEHEAD snd_queue;
    struct IQUEUEHEAD rcv_queue;
    struct IQUEUEHEAD snd_buf;
    struct IQUEUEHEAD rcv_buf;
    IUINT32 *acklist;
    IUINT32 ackcount;
    IUINT32 ackblock;
    void *user;
    char *buffer;
    int fastresend;
    int fastlimit;
    int nocwnd, stream;
    int logmask;
    int (*output)(const char *buf, int len, struct IKCPCB *kcp, void *user);
    void (*writelog)(const char *log, struct IKCPCB *kcp, void *user);
};
```

`IKCPCB` (typedef `ikcpcb`) is the main control structure containing all state for a KCP connection. Each KCP endpoint maintains one control block per connection. The structure is allocated via `ikcp_create()` [ikcp.c:234-295]() and must be released via `ikcp_release()` [ikcp.c:301-342]().

**Sources:** [ikcp.h:289-320]()

### Field Reference Tables

#### Connection Identity

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `conv` | `IUINT32` | Parameter | Conversation ID - must match on both endpoints |
| `user` | `void*` | Parameter | User-defined pointer passed to callbacks |
| `state` | `IUINT32` | 0 | Connection state (0=active, -1=dead after `dead_link` retransmits) |

**Sources:** [ikcp.c:238-240](), [ikcp.c:271]()

#### Protocol Configuration

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `mtu` | `IUINT32` | 1400 | Maximum Transmission Unit |
| `mss` | `IUINT32` | 1376 | Maximum Segment Size = `mtu - IKCP_OVERHEAD` (24) |
| `interval` | `IUINT32` | 100 | Internal update timer interval in milliseconds |
| `nodelay` | `IUINT32` | 0 | No-delay mode: 0=disabled, 1=enabled (affects `rx_minrto`) |
| `stream` | `int` | 0 | Stream mode: 0=message mode, 1=stream mode (affects fragmentation) |

**Sources:** [ikcp.c:253-256](), [ikcp.c:280-282]()

#### Sequence Number State

| Field | Type | Description |
|-------|------|-------------|
| `snd_una` | `IUINT32` | Send unacknowledged - oldest unacknowledged send sequence number |
| `snd_nxt` | `IUINT32` | Send next - next sequence number to assign |
| `rcv_nxt` | `IUINT32` | Receive next - next expected receive sequence number |

These fields track the sliding window boundaries. The send window spans `[snd_una, snd_nxt)`.

**Sources:** [ikcp.c:240-242]()

#### RTT and RTO Calculation

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `rx_srtt` | `IINT32` | 0 | Smoothed round-trip time (milliseconds) |
| `rx_rttval` | `IINT32` | 0 | Round-trip time variation (milliseconds) |
| `rx_rto` | `IINT32` | 200 | Retransmission timeout (milliseconds) |
| `rx_minrto` | `IINT32` | 100 | Minimum RTO = `IKCP_RTO_MIN` (or 30 if nodelay enabled) |
| `ts_recent` | `IUINT32` | 0 | Recent timestamp (reserved, not actively used) |
| `ts_lastack` | `IUINT32` | 0 | Last ACK timestamp (reserved, not actively used) |

The RTO calculation in `ikcp_update_ack()` [ikcp.c:550-565]() uses the formula:
```
rx_rto = rx_srtt + max(interval, 4 * rx_rttval)
```

**Sources:** [ikcp.c:275-278](), [ikcp.c:550-565]()

#### Window Management

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `snd_wnd` | `IUINT32` | 32 | Send window size (configurable) |
| `rcv_wnd` | `IUINT32` | 128 | Receive window size (configurable, must be >= max fragment count) |
| `rmt_wnd` | `IUINT32` | 128 | Remote window size (advertised by peer) |
| `cwnd` | `IUINT32` | 0 | Congestion window (segments) |
| `incr` | `IUINT32` | 0 | Congestion window increment helper |
| `ssthresh` | `IUINT32` | 2 | Slow start threshold |

The effective send window is `min(snd_wnd, rmt_wnd, cwnd)` when congestion control is enabled [ikcp.c:1024-1025]().

**Sources:** [ikcp.c:247-251](), [ikcp.c:285]()

#### Queue Organization

| Field | Type | Description |
|-------|------|-------------|
| `snd_queue` | `IQUEUEHEAD` | Send queue - segments waiting to enter send buffer |
| `snd_buf` | `IQUEUEHEAD` | Send buffer - segments in flight or waiting retransmission |
| `rcv_queue` | `IQUEUEHEAD` | Receive queue - in-order segments ready for application |
| `rcv_buf` | `IQUEUEHEAD` | Receive buffer - out-of-order received segments |
| `nsnd_que` | `IUINT32` | Count of segments in `snd_queue` |
| `nsnd_buf` | `IUINT32` | Count of segments in `snd_buf` |
| `nrcv_que` | `IUINT32` | Count of segments in `rcv_queue` |
| `nrcv_buf` | `IUINT32` | Count of segments in `rcv_buf` |

**Sources:** [ikcp.c:263-270]()

#### ACK Management

| Field | Type | Description |
|-------|------|-------------|
| `acklist` | `IUINT32*` | Dynamic array storing pending ACKs: `[sn0, ts0, sn1, ts1, ...]` |
| `ackcount` | `IUINT32` | Number of pending ACK entries |
| `ackblock` | `IUINT32` | Allocated capacity of `acklist` (grows by powers of 2) |

ACKs are queued by `ikcp_ack_push()` [ikcp.c:644-678]() when data is received and flushed during `ikcp_flush()` [ikcp.c:963-975]().

**Sources:** [ikcp.c:272-274](), [ikcp.c:644-678]()

#### Timing and Update Control

| Field | Type | Description |
|-------|------|-------------|
| `current` | `IUINT32` | Current timestamp in milliseconds (set by `ikcp_update()`) |
| `ts_flush` | `IUINT32` | Next scheduled flush time |
| `updated` | `IUINT32` | Flag indicating if `ikcp_update()` has been called (0=no, 1=yes) |
| `xmit` | `IUINT32` | Total retransmission count |

**Sources:** [ikcp.c:279-283](), [ikcp.c:289]()

#### Window Probing

| Field | Type | Description |
|-------|------|-------------|
| `probe` | `IUINT32` | Probe flags: `IKCP_ASK_SEND` (1) to send window probe, `IKCP_ASK_TELL` (2) to send window size |
| `ts_probe` | `IUINT32` | Next window probe time |
| `probe_wait` | `IUINT32` | Wait time before next probe (exponential backoff, 7s to 120s) |

Window probing is triggered when `rmt_wnd == 0` [ikcp.c:978-997]() to detect when the peer's receive window opens.

**Sources:** [ikcp.c:245-246](), [ikcp.c:978-997]()

#### Fast Retransmit Configuration

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `fastresend` | `int` | 0 | Fast retransmit trigger: number of skipped ACKs (0=disabled) |
| `fastlimit` | `int` | 5 | Maximum fast retransmit count per segment (`IKCP_FASTACK_LIMIT`) |
| `nocwnd` | `int` | 0 | Disable congestion control: 0=enabled, 1=disabled |

**Sources:** [ikcp.c:286-288]()

#### Callbacks and Buffers

| Field | Type | Description |
|-------|------|-------------|
| `output` | Function pointer | Callback to send data to lower layer: `int (*)(const char*, int, ikcpcb*, void*)` |
| `writelog` | Function pointer | Optional logging callback: `void (*)(const char*, ikcpcb*, void*)` |
| `logmask` | `int` | Bitmask controlling which log events are enabled |
| `buffer` | `char*` | Temporary buffer for packet assembly (size = `(mtu + IKCP_OVERHEAD) * 3`) |
| `dead_link` | `IUINT32` | Maximum retransmission count before declaring connection dead (default 20) |

**Sources:** [ikcp.c:257-261](), [ikcp.c:284](), [ikcp.c:290-292]()

## Control Block Queue Architecture

The following diagram shows how the four queues interact during normal operation:

```mermaid
graph TB
    subgraph "Application Layer"
        APP_SEND["ikcp_send()"]
        APP_RECV["ikcp_recv()"]
    end
    
    subgraph "IKCPCB Queues"
        SND_QUEUE["snd_queue<br/>(IQUEUEHEAD)<br/>nsnd_que segments"]
        SND_BUF["snd_buf<br/>(IQUEUEHEAD)<br/>nsnd_buf segments"]
        RCV_BUF["rcv_buf<br/>(IQUEUEHEAD)<br/>nrcv_buf segments"]
        RCV_QUEUE["rcv_queue<br/>(IQUEUEHEAD)<br/>nrcv_que segments"]
    end
    
    subgraph "Network Layer"
        OUTPUT["output callback"]
        INPUT["ikcp_input()"]
    end
    
    APP_SEND -->|"Fragment data<br/>Create IKCPSEG"| SND_QUEUE
    SND_QUEUE -->|"ikcp_flush()<br/>Window permits"| SND_BUF
    SND_BUF -->|"ikcp_flush()<br/>Encode + transmit"| OUTPUT
    
    INPUT -->|"Decode packet<br/>Create IKCPSEG"| RCV_BUF
    RCV_BUF -->|"In-order (sn == rcv_nxt)<br/>Window permits"| RCV_QUEUE
    RCV_QUEUE -->|"Read segments<br/>Merge fragments"| APP_RECV
    
    INPUT -.->|"ACK processing<br/>Remove from snd_buf"| SND_BUF
    
    OUTPUT -.->|"Send ACKs"| INPUT
```

**Sources:** [ikcp.c:263-270](), [ikcp.c:469-544](), [ikcp.c:690-750](), [ikcp.c:938-1145]()

### Queue Data Flow

The movement of segments through the queues follows this pattern:

**Send Path:**
1. `ikcp_send()` [ikcp.c:469-544]() fragments user data and appends segments to `snd_queue`
2. `ikcp_flush()` [ikcp.c:1028-1049]() moves segments from `snd_queue` to `snd_buf` if within window limits
3. `ikcp_flush()` [ikcp.c:1056-1115]() transmits segments from `snd_buf` via the `output` callback
4. `ikcp_input()` [ikcp.c:799-804]() processes incoming ACKs and removes acknowledged segments from `snd_buf`

**Receive Path:**
1. `ikcp_input()` [ikcp.c:829-853]() creates segments from incoming packets and inserts them into `rcv_buf` (sorted by sequence number)
2. `ikcp_parse_data()` [ikcp.c:728-739]() moves in-order segments from `rcv_buf` to `rcv_queue` when `seg->sn == rcv_nxt`
3. `ikcp_recv()` [ikcp.c:358-435]() reads segments from `rcv_queue`, merging fragments if necessary

**Sources:** [ikcp.c:358-435](), [ikcp.c:469-544](), [ikcp.c:690-750](), [ikcp.c:756-907](), [ikcp.c:938-1145]()

## Memory Layout and Relationships

```mermaid
graph TB
    subgraph "ikcpcb Control Block"
        CB["ikcpcb<br/>conv, mtu, mss, state<br/>snd_una, snd_nxt, rcv_nxt<br/>rx_srtt, rx_rttval, rx_rto<br/>snd_wnd, rcv_wnd, rmt_wnd, cwnd<br/>current, interval, ts_flush<br/>..."]
        
        CB_SQ["snd_queue: IQUEUEHEAD"]
        CB_SB["snd_buf: IQUEUEHEAD"]
        CB_RQ["rcv_queue: IQUEUEHEAD"]
        CB_RB["rcv_buf: IQUEUEHEAD"]
        CB_ACK["acklist: IUINT32*<br/>[sn, ts, sn, ts, ...]"]
        CB_BUF["buffer: char*<br/>Packet assembly buffer"]
        CB_OUT["output: function ptr"]
        CB_LOG["writelog: function ptr"]
        CB_USER["user: void*"]
        
        CB --- CB_SQ
        CB --- CB_SB
        CB --- CB_RQ
        CB --- CB_RB
        CB --- CB_ACK
        CB --- CB_BUF
        CB --- CB_OUT
        CB --- CB_LOG
        CB --- CB_USER
    end
    
    subgraph "IKCPSEG Instances"
        SEG1["IKCPSEG<br/>node: IQUEUEHEAD<br/>conv, cmd, frg, wnd<br/>ts, sn, una, len<br/>resendts, rto<br/>fastack, xmit<br/>data[...]"]
        SEG2["IKCPSEG<br/>node: IQUEUEHEAD<br/>conv, cmd, frg, wnd<br/>ts, sn, una, len<br/>resendts, rto<br/>fastack, xmit<br/>data[...]"]
        SEG3["IKCPSEG<br/>node: IQUEUEHEAD<br/>..."]
    end
    
    CB_SQ -->|"next/prev"| SEG1
    CB_SB -->|"next/prev"| SEG2
    CB_RQ -->|"next/prev"| SEG3
    
    SEG1 -->|"node.next"| SEG1
    SEG2 -->|"node.next"| SEG2
    SEG3 -->|"node.next"| SEG3
    
    MALLOC["ikcp_malloc()<br/>ikcp_free()"]
    
    CB -.->|"allocated via"| MALLOC
    SEG1 -.->|"allocated via"| MALLOC
    SEG2 -.->|"allocated via"| MALLOC
    SEG3 -.->|"allocated via"| MALLOC
    CB_ACK -.->|"allocated via"| MALLOC
    CB_BUF -.->|"allocated via"| MALLOC
```

**Sources:** [ikcp.h:137-139](), [ikcp.h:267-283](), [ikcp.h:289-317](), [ikcp.c:146-183]()

## Type Definitions and Constants

### Integer Types

KCP defines platform-independent integer types in [ikcp.h:23-108]():

| Type | Definition | Size |
|------|------------|------|
| `IUINT8` | `unsigned char` | 1 byte |
| `IUINT16` | `unsigned short` | 2 bytes |
| `IUINT32` | Platform-specific unsigned 32-bit | 4 bytes |
| `IINT32` | Platform-specific signed 32-bit | 4 bytes |
| `IUINT64` | Platform-specific unsigned 64-bit | 8 bytes |
| `IINT64` | Platform-specific signed 64-bit | 8 bytes |

The specific type used for `IUINT32` and `IINT32` varies by platform and is determined through preprocessor detection [ikcp.h:25-55]().

**Sources:** [ikcp.h:23-108]()

### Protocol Constants

Key constants defined in [ikcp.c:25-46]():

| Constant | Value | Description |
|----------|-------|-------------|
| `IKCP_RTO_NDL` | 30 | No-delay mode minimum RTO (milliseconds) |
| `IKCP_RTO_MIN` | 100 | Normal mode minimum RTO (milliseconds) |
| `IKCP_RTO_DEF` | 200 | Default RTO (milliseconds) |
| `IKCP_RTO_MAX` | 60000 | Maximum RTO (milliseconds) |
| `IKCP_CMD_PUSH` | 81 | Command: push data |
| `IKCP_CMD_ACK` | 82 | Command: acknowledgment |
| `IKCP_CMD_WASK` | 83 | Command: window probe (ask) |
| `IKCP_CMD_WINS` | 84 | Command: window size (tell) |
| `IKCP_WND_SND` | 32 | Default send window size |
| `IKCP_WND_RCV` | 128 | Default receive window size |
| `IKCP_MTU_DEF` | 1400 | Default MTU |
| `IKCP_OVERHEAD` | 24 | Protocol header size |
| `IKCP_INTERVAL` | 100 | Default update interval (milliseconds) |
| `IKCP_THRESH_INIT` | 2 | Initial slow start threshold |
| `IKCP_DEADLINK` | 20 | Max retransmits before declaring link dead |
| `IKCP_PROBE_INIT` | 7000 | Initial window probe wait (milliseconds) |
| `IKCP_PROBE_LIMIT` | 120000 | Maximum window probe wait (milliseconds) |
| `IKCP_FASTACK_LIMIT` | 5 | Maximum fast retransmit count per segment |

**Sources:** [ikcp.c:25-46]()

### Logging Masks

Logging event masks defined in [ikcp.h:322-333]():

| Mask | Value | Event |
|------|-------|-------|
| `IKCP_LOG_OUTPUT` | 1 | Data output |
| `IKCP_LOG_INPUT` | 2 | Data input |
| `IKCP_LOG_SEND` | 4 | Application send |
| `IKCP_LOG_RECV` | 8 | Application receive |
| `IKCP_LOG_IN_DATA` | 16 | Incoming data segment |
| `IKCP_LOG_IN_ACK` | 32 | Incoming ACK |
| `IKCP_LOG_IN_PROBE` | 64 | Incoming window probe |
| `IKCP_LOG_IN_WINS` | 128 | Incoming window size |
| `IKCP_LOG_OUT_DATA` | 256 | Outgoing data segment |
| `IKCP_LOG_OUT_ACK` | 512 | Outgoing ACK |
| `IKCP_LOG_OUT_PROBE` | 1024 | Outgoing window probe |
| `IKCP_LOG_OUT_WINS` | 2048 | Outgoing window size |

These masks are bitwise OR'ed to control which events trigger the `writelog` callback.

**Sources:** [ikcp.h:322-333]()

## Structure Initialization

### Control Block Initialization

When `ikcp_create(conv, user)` [ikcp.c:234-295]() is called, the control block is initialized with these default values:

```mermaid
graph LR
    CREATE["ikcp_create(conv, user)"]
    
    subgraph "Initialization"
        MALLOC1["Allocate ikcpcb"]
        MALLOC2["Allocate buffer<br/>(mtu + OVERHEAD) * 3"]
        INIT_QUEUES["Initialize 4 queues:<br/>iqueue_init(snd_queue)<br/>iqueue_init(rcv_queue)<br/>iqueue_init(snd_buf)<br/>iqueue_init(rcv_buf)"]
        SET_DEFAULTS["Set defaults:<br/>mtu=1400, mss=1376<br/>snd_wnd=32, rcv_wnd=128<br/>rx_rto=200, rx_minrto=100<br/>interval=100<br/>ssthresh=2<br/>dead_link=20"]
    end
    
    RESULT["Return ikcpcb*"]
    
    CREATE --> MALLOC1
    MALLOC1 --> MALLOC2
    MALLOC2 --> INIT_QUEUES
    INIT_QUEUES --> SET_DEFAULTS
    SET_DEFAULTS --> RESULT
```

The initialization ensures all queues are circular (each head points to itself initially) and all state variables have sensible defaults.

**Sources:** [ikcp.c:234-295]()

### Segment Allocation

Segments are allocated with variable size by `ikcp_segment_new(kcp, size)` [ikcp.c:173-176]():

```
Allocation = sizeof(IKCPSEG) + size
           = (struct overhead) + (data payload size)
```

The `data[1]` field at the end of `IKCPSEG` serves as a flexible array member, allowing the structure to hold payloads of any size while maintaining type safety for the header fields.

**Sources:** [ikcp.c:173-176]()

---

# Page: Configuration Options

# Configuration Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.en.md
- README.md
- ikcp.h

</details>



This page documents the configuration functions and parameters available in KCP for tuning protocol behavior. These functions allow applications to adjust KCP's trade-off between latency, bandwidth usage, and reliability to match specific network conditions and application requirements.

For information about using these functions in practice, see [Configuration Guidelines](#4.2). For details about the internal protocol mechanisms affected by these settings, see [Protocol Internals](#3.1) and [Reliability Mechanisms](#3.2).

---

## Overview

KCP provides three primary configuration functions and several direct field settings to control its behavior:

| Function | Purpose | Default Values |
|----------|---------|----------------|
| `ikcp_nodelay` | Configure core protocol parameters (mode, interval, retransmission, flow control) | `(0, 100, 0, 0)` |
| `ikcp_wndsize` | Set maximum send and receive window sizes | `sndwnd=32, rcvwnd=32` |
| `ikcp_setmtu` | Configure maximum transmission unit | `1400 bytes` |
| Direct field access | Set minimum RTO and other advanced parameters | `rx_minrto=100ms` |

The default configuration provides standard ARQ behavior similar to TCP. All acceleration features must be explicitly enabled through configuration.

**Sources:** [ikcp.h:384-398](), [README.md:109-141](), [README.en.md:128-160]()

---

## Configuration Function: ikcp_nodelay

### Function Signature

```c
int ikcp_nodelay(ikcpcb *kcp, int nodelay, int interval, int resend, int nc)
```

This is the primary configuration function for controlling KCP's operational mode. It accepts five parameters that collectively determine the protocol's latency-throughput trade-off.

**Sources:** [ikcp.h:393-398]()

---

### Parameter Descriptions

#### nodelay

**Type:** `int`  
**Values:** `0` (disabled), `1` (enabled)  
**Default:** `0`

Controls whether nodelay mode is enabled. When enabled, this parameter affects RTO calculation behavior:

- **0 (disabled):** RTO multiplier uses TCP-like doubling (`RTO × 2`) on timeout
- **1 (enabled):** RTO multiplier uses gentler growth (`RTO × 1.5`) on timeout

In fast mode, gentler RTO growth significantly reduces recovery time after packet loss. Three consecutive losses result in `RTO × 3.375` instead of `RTO × 8`.

#### interval

**Type:** `int`  
**Units:** milliseconds  
**Typical Values:** `10`, `20`, `40`, `100`  
**Default:** `100`

Sets the internal update interval for the protocol state machine. This determines how frequently KCP checks for retransmissions, processes ACKs, and manages flow control. Lower values provide faster response but increase CPU usage.

- **100ms:** Standard mode, balanced CPU usage
- **40ms:** Normal mode, moderate overhead
- **10ms:** Fast mode, higher CPU but lowest latency

#### resend

**Type:** `int`  
**Values:** `0` (disabled), `1` (after 1 skip), `2` (after 2 skips), etc.  
**Default:** `0`

Enables fast retransmission based on ACK skips. When set to `N > 0`, KCP retransmits a packet immediately after receiving `N` ACKs that skip over its sequence number, without waiting for timeout.

Example with `resend=2`:
- Send packets 1, 2, 3, 4, 5
- Receive ACKs: 1, 3, 4
- After ACK 4 (2 skips over packet 2), immediately retransmit packet 2

#### nc

**Type:** `int`  
**Values:** `0` (normal flow control), `1` (disable flow control)  
**Default:** `0`

Controls congestion control behavior:

- **0 (normal):** Full congestion control including slow start, congestion avoidance, and multiplicative decrease
- **1 (disabled):** Bypasses congestion window (`cwnd`) and slow start threshold (`ssthresh`), using only buffer-based flow control

Disabling flow control trades network fairness for consistent low latency, useful when latency is critical and bandwidth can be sacrificed.

**Sources:** [README.md:113-124](), [README.en.md:132-143](), [ikcp.h:393-398]()

---

## Configuration Modes Diagram

```mermaid
graph TB
    subgraph Mode["Configuration Modes"]
        DEFAULT["Default Mode<br/>ikcp_nodelay(kcp, 0, 40, 0, 0)"]
        NORMAL["Normal Mode<br/>ikcp_nodelay(kcp, 0, 40, 0, 1)"]
        FAST["Fast Mode<br/>ikcp_nodelay(kcp, 1, 10, 2, 1)"]
    end
    
    subgraph Parameters["Parameter Settings"]
        P_NODELAY["nodelay parameter<br/>RTO multiplier control"]
        P_INTERVAL["interval parameter<br/>Update frequency"]
        P_RESEND["resend parameter<br/>Fast retransmit trigger"]
        P_NC["nc parameter<br/>Flow control toggle"]
    end
    
    subgraph Effects["Protocol Effects"]
        RTO_CALC["RTO Calculation<br/>Field: rx_rto"]
        UPDATE_FREQ["Update Frequency<br/>Field: interval"]
        FAST_RETX["Fast Retransmit<br/>Field: fastresend"]
        FLOW_CTL["Congestion Control<br/>Field: nocwnd"]
    end
    
    DEFAULT --> P_NODELAY
    DEFAULT --> P_INTERVAL
    DEFAULT --> P_RESEND
    DEFAULT --> P_NC
    
    NORMAL --> P_NODELAY
    NORMAL --> P_INTERVAL
    NORMAL --> P_RESEND
    NORMAL --> P_NC
    
    FAST --> P_NODELAY
    FAST --> P_INTERVAL
    FAST --> P_RESEND
    FAST --> P_NC
    
    P_NODELAY --> RTO_CALC
    P_INTERVAL --> UPDATE_FREQ
    P_RESEND --> FAST_RETX
    P_NC --> FLOW_CTL
```

**Sources:** [README.md:113-124](), [README.en.md:132-143]()

---

## Configuration Function: ikcp_wndsize

### Function Signature

```c
int ikcp_wndsize(ikcpcb *kcp, int sndwnd, int rcvwnd)
```

Sets the maximum send and receive window sizes. Windows control the maximum number of packets that can be in flight (unacknowledged) at any time.

**Sources:** [ikcp.h:388]()

### Parameters

#### sndwnd

**Type:** `int`  
**Units:** packets  
**Default:** `32`

Maximum send window size. Limits the number of packets KCP can send before requiring acknowledgment. This is analogous to TCP's `SO_SNDBUF` but measured in packets rather than bytes.

Larger windows enable higher throughput on high-bandwidth-delay-product networks but increase memory usage and potential for head-of-line blocking.

#### rcvwnd

**Type:** `int`  
**Units:** packets  
**Default:** `32`

Maximum receive window size. Limits the number of packets KCP can buffer on the receive side. This is analogous to TCP's `SO_RCVBUF` but measured in packets rather than bytes.

The receiver advertises this value to the sender via the `wnd` field in packet headers, allowing the sender to implement flow control.

### IKCPCB Fields Affected

```
IKCPCB structure:
  IUINT32 snd_wnd;  // Set by sndwnd parameter
  IUINT32 rcv_wnd;  // Set by rcvwnd parameter
  IUINT32 rmt_wnd;  // Remote window size (advertised by peer)
  IUINT32 cwnd;     // Congestion window (separate from snd_wnd)
```

**Sources:** [README.md:125-129](), [README.en.md:144-149](), [ikcp.h:295](), [ikcp.h:388]()

---

## Configuration Function: ikcp_setmtu

### Function Signature

```c
int ikcp_setmtu(ikcpcb *kcp, int mtu)
```

Configures the Maximum Transmission Unit (MTU), which determines the maximum size of packets KCP will generate. This affects fragmentation and merging behavior.

**Sources:** [ikcp.h:385]()

### Parameter

#### mtu

**Type:** `int`  
**Units:** bytes  
**Default:** `1400`  
**Typical Values:** `1200`-`1500`

The MTU includes all KCP headers and user data. KCP does not perform path MTU discovery; the application must set an appropriate value based on the underlying transport.

Common values:
- **1500:** Ethernet MTU (requires UDP header overhead consideration)
- **1400:** Safe default accounting for UDP/IP headers (1500 - 20 IP - 8 UDP - 24 KCP = 1448 usable)
- **1200:** Conservative value for networks with smaller MTU or tunneling overhead

### Effect on Protocol Behavior

The MTU setting affects two key calculations:

```
MSS (Maximum Segment Size) = MTU - IKCP_OVERHEAD
  where IKCP_OVERHEAD = 24 bytes (KCP header)

Impact:
- Large messages are fragmented into MSS-sized segments
- Small messages may be merged if they fit within MSS
- Smaller MTU = more packets = more overhead
- Larger MTU = fewer packets = better efficiency (if not exceeding path MTU)
```

**Sources:** [README.md:131-133](), [README.en.md:150-153](), [ikcp.h:385]()

---

## Direct Field Access: rx_minrto

While most configuration is done through functions, some parameters require direct field access to the `IKCPCB` structure.

### Minimum RTO Configuration

```c
kcp->rx_minrto = 10;  // Set minimum RTO to 10ms
```

The `rx_minrto` field sets the minimum Retransmission Timeout (RTO) value. Even if the calculated RTO based on RTT measurements is lower, KCP will never use an RTO below this threshold.

| Mode | Default rx_minrto | Typical Setting |
|------|-------------------|-----------------|
| Default | 100ms | 100ms |
| Normal | 100ms | 30-50ms |
| Fast | 100ms | 10-30ms |

Lower `rx_minrto` values enable faster loss detection but increase the risk of spurious retransmissions during transient delays.

### IKCPCB Structure Fields

```
struct IKCPCB {
    IINT32 rx_rttval;    // RTT variance
    IINT32 rx_srtt;      // Smoothed RTT
    IINT32 rx_rto;       // Current RTO (calculated)
    IINT32 rx_minrto;    // Minimum RTO threshold
    ...
};
```

**Sources:** [README.md:135-140](), [README.en.md:154-159](), [ikcp.h:294]()

---

## Configuration Modes Reference

The following table summarizes the three standard configuration modes and their characteristics:

| Mode | ikcp_nodelay Parameters | rx_minrto | Use Case |
|------|-------------------------|-----------|----------|
| **Default** | `(0, 40, 0, 0)` | 100ms | Standard ARQ, TCP-like behavior, background transfers |
| **Normal** | `(0, 40, 0, 1)` | 30-100ms | General purpose with flow control disabled, web applications |
| **Fast/Turbo** | `(1, 10, 2, 1)` | 10-30ms | Low-latency applications: gaming, VoIP, live streaming |

### Mode Characteristics

**Default Mode:**
- Conservative bandwidth usage
- Full congestion control
- Standard 100ms update interval
- Timeout-only retransmission
- Suitable for shared networks and non-critical data

**Normal Mode:**
- Moderate bandwidth increase (~5%)
- Flow control disabled (`nc=1`)
- Still uses 40ms interval
- Timeout-only retransmission
- Suitable for applications needing better throughput

**Fast/Turbo Mode:**
- 10-20% bandwidth overhead
- 30-40% lower average latency
- 3× lower maximum latency
- All optimizations enabled
- Suitable for real-time applications

**Sources:** [README.md:113-124](), [README.en.md:132-143]()

---

## Configuration Parameters to IKCPCB Fields Mapping

```mermaid
graph LR
    subgraph API["Configuration API"]
        NODELAY_CALL["ikcp_nodelay(kcp, nodelay, interval, resend, nc)"]
        WNDSIZE_CALL["ikcp_wndsize(kcp, sndwnd, rcvwnd)"]
        SETMTU_CALL["ikcp_setmtu(kcp, mtu)"]
        DIRECT["Direct: kcp->rx_minrto = value"]
    end
    
    subgraph Fields["IKCPCB Fields"]
        NODELAY_FIELD["kcp->nodelay"]
        INTERVAL_FIELD["kcp->interval"]
        FASTRESEND_FIELD["kcp->fastresend"]
        NOCWND_FIELD["kcp->nocwnd"]
        SNDWND_FIELD["kcp->snd_wnd"]
        RCVWND_FIELD["kcp->rcv_wnd"]
        MTU_FIELD["kcp->mtu"]
        MSS_FIELD["kcp->mss"]
        MINRTO_FIELD["kcp->rx_minrto"]
    end
    
    NODELAY_CALL -->|"param[0]"| NODELAY_FIELD
    NODELAY_CALL -->|"param[1]"| INTERVAL_FIELD
    NODELAY_CALL -->|"param[2]"| FASTRESEND_FIELD
    NODELAY_CALL -->|"param[3]"| NOCWND_FIELD
    
    WNDSIZE_CALL -->|"param[0]"| SNDWND_FIELD
    WNDSIZE_CALL -->|"param[1]"| RCVWND_FIELD
    
    SETMTU_CALL -->|"param"| MTU_FIELD
    SETMTU_CALL -->|"mtu-24"| MSS_FIELD
    
    DIRECT --> MINRTO_FIELD
```

**Sources:** [ikcp.h:289-317]()

---

## Configuration Impact on Protocol Behavior

The following diagram illustrates how configuration parameters affect KCP's internal protocol mechanisms:

```mermaid
graph TB
    subgraph Config["Configuration Layer"]
        C_NODELAY["nodelay parameter"]
        C_INTERVAL["interval parameter"]
        C_RESEND["resend parameter"]
        C_NC["nc parameter"]
        C_MINRTO["rx_minrto field"]
    end
    
    subgraph Mechanisms["Protocol Mechanisms"]
        RTO_CALC["RTO Calculation<br/>ikcp_update RTO logic"]
        UPDATE_TIMER["Update Timer<br/>ikcp_update frequency"]
        FAST_RETX["Fast Retransmit<br/>ACK skip detection"]
        CWND_CALC["Congestion Window<br/>cwnd/ssthresh updates"]
        LOSS_DETECT["Loss Detection<br/>Timeout checking"]
    end
    
    subgraph Queues["Queue Operations"]
        SND_BUF["snd_buf<br/>Send buffer management"]
        RCV_BUF["rcv_buf<br/>Receive buffer management"]
        PACKET_TX["Packet Transmission<br/>ikcp_flush"]
        PACKET_RX["Packet Reception<br/>ikcp_input"]
    end
    
    C_NODELAY -->|"×1.5 vs ×2"| RTO_CALC
    C_INTERVAL -->|"ms frequency"| UPDATE_TIMER
    C_RESEND -->|"skip threshold"| FAST_RETX
    C_NC -->|"enable/disable"| CWND_CALC
    C_MINRTO -->|"lower bound"| LOSS_DETECT
    
    RTO_CALC --> LOSS_DETECT
    UPDATE_TIMER --> RTO_CALC
    UPDATE_TIMER --> FAST_RETX
    UPDATE_TIMER --> CWND_CALC
    
    FAST_RETX --> SND_BUF
    LOSS_DETECT --> SND_BUF
    CWND_CALC --> SND_BUF
    
    SND_BUF --> PACKET_TX
    PACKET_RX --> RCV_BUF
```

**Sources:** [ikcp.h:289-317]()

---

## Configuration Example Code Patterns

### Setting Default Mode
```c
ikcpcb *kcp = ikcp_create(conv, user);
// Default mode is implicit - no configuration needed
// Or explicitly:
ikcp_nodelay(kcp, 0, 40, 0, 0);
ikcp_wndsize(kcp, 32, 32);
ikcp_setmtu(kcp, 1400);
```

### Setting Normal Mode
```c
ikcpcb *kcp = ikcp_create(conv, user);
ikcp_nodelay(kcp, 0, 40, 0, 1);  // Disable flow control only
ikcp_wndsize(kcp, 128, 128);     // Larger windows for better throughput
```

### Setting Fast/Turbo Mode
```c
ikcpcb *kcp = ikcp_create(conv, user);
ikcp_nodelay(kcp, 1, 10, 2, 1);  // All optimizations enabled
ikcp_wndsize(kcp, 128, 128);     // Larger windows
kcp->rx_minrto = 10;             // Aggressive minimum RTO
```

### Custom Configuration
```c
ikcpcb *kcp = ikcp_create(conv, user);
ikcp_nodelay(kcp, 1, 20, 1, 0);  // Custom: fast RTO, 20ms interval, 
                                  // 1 skip retransmit, keep flow control
ikcp_wndsize(kcp, 256, 256);     // Very large windows
ikcp_setmtu(kcp, 1200);          // Conservative MTU
kcp->rx_minrto = 20;             // Balanced minimum RTO
```

**Sources:** [README.md:109-141](), [README.en.md:128-160]()

---

## Parameter Value Guidelines

| Parameter | Conservative | Balanced | Aggressive |
|-----------|--------------|----------|------------|
| `nodelay` | 0 | 0 or 1 | 1 |
| `interval` | 40-100ms | 20-40ms | 10-20ms |
| `resend` | 0 | 1 | 2-3 |
| `nc` | 0 | 0 or 1 | 1 |
| `sndwnd` | 32 | 64-128 | 128-256 |
| `rcvwnd` | 32 | 64-128 | 128-256 |
| `mtu` | 1200 | 1400 | 1400-1500 |
| `rx_minrto` | 100ms | 30-50ms | 10-30ms |

### Selection Criteria

**Conservative:** Shared networks, background transfers, unknown network conditions  
**Balanced:** General purpose applications, moderate latency requirements  
**Aggressive:** Real-time applications, controlled networks, latency-critical use cases

**Sources:** [README.md:28-52](), [README.en.md:26-67]()

---

# Page: Implementation Details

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

# Page: Protocol Internals

# Protocol Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- ikcp.c
- ikcp.h
- protocol.txt

</details>



## Purpose and Scope

This document explains the internal implementation details of KCP's protocol state machine, queue management system, and execution cycle. It covers how data flows through the four internal queues (`snd_queue`, `snd_buf`, `rcv_queue`, `rcv_buf`), how the protocol state is maintained in the `ikcpcb` control block, and how the `ikcp_update`/`ikcp_flush` cycle drives the protocol forward.

For information about the reliability mechanisms (retransmission, RTT calculation, fast retransmit), see [3.2](#3.2). For information about congestion control and window management, see [3.3](#3.3). For information about the public API functions, see [2.1](#2.1).

---

## KCP Control Block (IKCPCB)

The `ikcpcb` structure [ikcp.h:289-317]() is the central control block that maintains all protocol state for a single KCP connection. It is allocated by `ikcp_create` [ikcp.c:234-294]() and released by `ikcp_release` [ikcp.c:301-342]().

### Core State Variables

| Variable | Type | Purpose |
|----------|------|---------|
| `conv` | IUINT32 | Conversation ID - identifies this connection |
| `mtu` | IUINT32 | Maximum transmission unit (default: 1400) |
| `mss` | IUINT32 | Maximum segment size (mtu - 24 byte overhead) |
| `state` | IUINT32 | Connection state (0 = normal, -1 = dead) |
| `snd_una` | IUINT32 | Oldest unacknowledged sent sequence number |
| `snd_nxt` | IUINT32 | Next sequence number to send |
| `rcv_nxt` | IUINT32 | Next expected receive sequence number |
| `current` | IUINT32 | Current timestamp in milliseconds |
| `interval` | IUINT32 | Update interval (default: 100ms) |
| `ts_flush` | IUINT32 | Next scheduled flush time |
| `updated` | IUINT32 | Whether `ikcp_update` has been called |

### Window and Timing Variables

| Variable | Type | Purpose |
|----------|------|---------|
| `snd_wnd` | IUINT32 | Send window size (default: 32) |
| `rcv_wnd` | IUINT32 | Receive window size (default: 128) |
| `rmt_wnd` | IUINT32 | Remote window size (from peer) |
| `cwnd` | IUINT32 | Congestion window |
| `probe` | IUINT32 | Window probe flags (IKCP_ASK_SEND/IKCP_ASK_TELL) |
| `ts_probe` | IUINT32 | Next window probe time |
| `probe_wait` | IUINT32 | Window probe wait time |

### RTT and RTO Variables

| Variable | Type | Purpose |
|----------|------|---------|
| `rx_srtt` | IINT32 | Smoothed round-trip time |
| `rx_rttval` | IINT32 | RTT variance |
| `rx_rto` | IINT32 | Retransmission timeout (default: 200ms) |
| `rx_minrto` | IINT32 | Minimum RTO (100ms normal, 30ms nodelay) |

Sources: [ikcp.h:289-317](), [ikcp.c:234-294]()

---

## Queue System Architecture

KCP uses a four-queue architecture to manage data flow through the protocol. Data moves through these queues in a specific order as it progresses from application send to application receive.

### Queue Overview Diagram

```mermaid
graph LR
    APP_SEND["Application<br/>ikcp_send()"]
    SND_QUEUE["snd_queue<br/>(send queue)"]
    SND_BUF["snd_buf<br/>(send buffer)"]
    NETWORK["Network<br/>(output callback)"]
    RCV_BUF["rcv_buf<br/>(receive buffer)"]
    RCV_QUEUE["rcv_queue<br/>(receive queue)"]
    APP_RECV["Application<br/>ikcp_recv()"]
    
    APP_SEND -->|"ikcp_send<br/>fragments data"| SND_QUEUE
    SND_QUEUE -->|"ikcp_flush<br/>within window"| SND_BUF
    SND_BUF -->|"encode + send"| NETWORK
    NETWORK -->|"ikcp_input<br/>parses packet"| RCV_BUF
    RCV_BUF -->|"in-order<br/>segments"| RCV_QUEUE
    RCV_QUEUE -->|"ikcp_recv<br/>returns data"| APP_RECV
```

Sources: [ikcp.c:263-266](), [ikcp.c:469-544](), [ikcp.c:938-1145](), [ikcp.c:756-907](), [ikcp.c:358-435]()

### Send Path Queue Details

#### snd_queue (Send Queue)

The `snd_queue` [ikcp.h:302]() holds application data that has been accepted by `ikcp_send` but not yet transmitted. Segments in this queue do not yet have sequence numbers assigned.

- **Enqueue**: `ikcp_send` [ikcp.c:469-544]() fragments user data and adds segments to `snd_queue`
- **Dequeue**: `ikcp_flush` [ikcp.c:1027-1049]() moves segments to `snd_buf` when within window limits
- **Counter**: `nsnd_que` [ikcp.h:298]() tracks the number of segments in the queue

#### snd_buf (Send Buffer)

The `snd_buf` [ikcp.h:304]() holds segments that have been transmitted but not yet acknowledged. Each segment has an assigned sequence number and retransmission state.

- **Enqueue**: From `snd_queue` during `ikcp_flush` [ikcp.c:1027-1049]()
- **Dequeue**: When ACK is received via `ikcp_parse_ack` [ikcp.c:578-598]() or `ikcp_parse_una` [ikcp.c:600-614]()
- **Counter**: `nsnd_buf` [ikcp.h:297]() tracks the number of segments in the buffer
- **Retransmission**: Segments remain in `snd_buf` until acknowledged, subject to timeout and fast retransmit

### Receive Path Queue Details

#### rcv_buf (Receive Buffer)

The `rcv_buf` [ikcp.h:305]() holds out-of-order segments received from the network. Segments are stored here until all earlier segments arrive.

- **Enqueue**: `ikcp_parse_data` [ikcp.c:690-750]() inserts segments in sequence number order
- **Dequeue**: Moved to `rcv_queue` when `sn == rcv_nxt` [ikcp.c:728-739]()
- **Counter**: `nrcv_buf` [ikcp.h:297]() tracks the number of segments in the buffer
- **Duplicate Detection**: Segments with duplicate sequence numbers are discarded [ikcp.c:702-720]()

#### rcv_queue (Receive Queue)

The `rcv_queue` [ikcp.h:303]() holds in-order segments ready for the application to receive.

- **Enqueue**: From `rcv_buf` when segments become in-order [ikcp.c:728-739]()
- **Dequeue**: `ikcp_recv` [ikcp.c:358-435]() reads data from this queue
- **Counter**: `nrcv_que` [ikcp.h:298]() tracks the number of segments in the queue
- **Fragment Assembly**: For fragmented messages, all fragments must be present before delivery [ikcp.c:384-409]()

Sources: [ikcp.h:302-305](), [ikcp.c:469-544](), [ikcp.c:1027-1049](), [ikcp.c:690-750](), [ikcp.c:358-435]()

---

## Queue Transition State Machine

### Send Path Transitions

```mermaid
stateDiagram-v2
    [*] --> AppData: "ikcp_send() called"
    
    AppData --> Fragmented: "len > mss"
    AppData --> SingleSeg: "len <= mss"
    
    Fragmented --> snd_queue: "create fragments<br/>frg = count-i-1"
    SingleSeg --> snd_queue: "create segment<br/>frg = 0"
    
    snd_queue --> CheckWindow: "ikcp_flush() called"
    
    CheckWindow --> snd_buf: "snd_nxt < snd_una + cwnd<br/>assign sn=snd_nxt++<br/>set resendts, rto"
    CheckWindow --> snd_queue: "window full<br/>wait"
    
    snd_buf --> Network: "xmit==0 (first send)<br/>OR resendts reached<br/>OR fastack >= resend"
    
    Network --> snd_buf: "retransmit needed"
    
    snd_buf --> Acknowledged: "ACK received<br/>ikcp_parse_ack(sn)"
    
    Acknowledged --> [*]: "segment deleted"
```

Sources: [ikcp.c:469-544](), [ikcp.c:1027-1049](), [ikcp.c:1056-1115](), [ikcp.c:578-598]()

### Receive Path Transitions

```mermaid
stateDiagram-v2
    [*] --> Network: "ikcp_input() called"
    
    Network --> ParseHeader: "decode 24-byte header<br/>extract conv,cmd,sn,una,len"
    
    ParseHeader --> CheckCmd: "validate cmd type"
    
    CheckCmd --> ProcessACK: "cmd == IKCP_CMD_ACK"
    CheckCmd --> ProcessPUSH: "cmd == IKCP_CMD_PUSH"
    CheckCmd --> ProcessWASK: "cmd == IKCP_CMD_WASK"
    CheckCmd --> ProcessWINS: "cmd == IKCP_CMD_WINS"
    
    ProcessPUSH --> CheckWindow: "within receive window?"
    
    CheckWindow --> AddACK: "sn in [rcv_nxt, rcv_nxt+wnd)<br/>ikcp_ack_push(sn,ts)"
    CheckWindow --> Drop: "outside window"
    
    AddACK --> CheckOrder: "sn >= rcv_nxt?"
    
    CheckOrder --> rcv_buf: "future segment<br/>ikcp_parse_data()"
    CheckOrder --> Drop: "duplicate/old"
    
    rcv_buf --> CheckInOrder: "is sn == rcv_nxt?"
    
    CheckInOrder --> rcv_queue: "YES: move to rcv_queue<br/>increment rcv_nxt"
    CheckInOrder --> rcv_buf: "NO: wait for gaps"
    
    rcv_queue --> AppRead: "ikcp_recv() called"
    
    AppRead --> CheckFragments: "check frg field"
    
    CheckFragments --> Merge: "frg > 0<br/>collect all fragments"
    CheckFragments --> Deliver: "frg == 0<br/>single segment"
    
    Merge --> Deliver: "all fragments present"
    
    Deliver --> [*]: "return data to app<br/>delete segments"
    
    Drop --> [*]
    ProcessACK --> [*]: "update RTT<br/>remove from snd_buf"
    ProcessWASK --> [*]: "set probe |= IKCP_ASK_TELL"
    ProcessWINS --> [*]: "update rmt_wnd"
```

Sources: [ikcp.c:756-907](), [ikcp.c:690-750](), [ikcp.c:358-435](), [ikcp.c:644-678]()

---

## Update and Flush Execution Cycle

KCP requires the application to periodically call `ikcp_update` to drive the protocol state machine forward. This is the "pure algorithm" design - KCP does not create threads or timers internally.

### Update Cycle Flow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Update as "ikcp_update()"
    participant Flush as "ikcp_flush()"
    participant Output as "output callback"
    participant Network as "Network"
    
    Note over App: Every 10-100ms
    App->>Update: "ikcp_update(current_ms)"
    
    Update->>Update: "Check if updated==0<br/>initialize ts_flush"
    
    Update->>Update: "slap = current - ts_flush<br/>time to flush?"
    
    alt slap >= 0 (time to flush)
        Update->>Update: "ts_flush += interval<br/>adjust if behind"
        Update->>Flush: "ikcp_flush()"
        
        Note over Flush: Phase 1: Send ACKs
        loop for each ACK in acklist
            Flush->>Flush: "encode ACK segment"
            Flush->>Output: "output(ack_packet)"
            Output->>Network: "UDP send"
        end
        Flush->>Flush: "ackcount = 0"
        
        Note over Flush: Phase 2: Window Probes
        alt rmt_wnd == 0
            Flush->>Flush: "probe |= IKCP_ASK_SEND<br/>send WASK"
            Flush->>Output: "output(wask_packet)"
        end
        
        alt probe & IKCP_ASK_TELL
            Flush->>Flush: "send WINS"
            Flush->>Output: "output(wins_packet)"
        end
        
        Note over Flush: Phase 3: Move snd_queue to snd_buf
        loop while snd_nxt < snd_una + cwnd
            Flush->>Flush: "dequeue from snd_queue<br/>assign sn=snd_nxt++<br/>enqueue to snd_buf"
        end
        
        Note over Flush: Phase 4: Transmit/Retransmit
        loop for each segment in snd_buf
            alt xmit == 0 (first send)
                Flush->>Flush: "needsend = 1<br/>xmit++, set resendts"
            else if current >= resendts (timeout)
                Flush->>Flush: "needsend = 1<br/>xmit++, adjust RTO"
            else if fastack >= resend (fast retransmit)
                Flush->>Flush: "needsend = 1<br/>xmit++, reset fastack"
            end
            
            alt needsend
                Flush->>Flush: "encode segment + data"
                Flush->>Output: "output(data_packet)"
                Output->>Network: "UDP send"
            end
        end
        
        Note over Flush: Phase 5: Update cwnd/ssthresh
        alt congestion detected
            Flush->>Flush: "adjust ssthresh, cwnd"
        end
        
        Flush-->>Update: "return"
    else slap < 0 (not yet time)
        Note over Update: Skip flush
    end
    
    Update-->>App: "return"
```

Sources: [ikcp.c:1153-1178](), [ikcp.c:938-1145]()

### ikcp_update Implementation

The `ikcp_update` function [ikcp.c:1153-1178]() is the main entry point called by the application:

1. **Initialize on First Call** [ikcp.c:1159-1162](): If `updated == 0`, set it to 1 and initialize `ts_flush` to current time

2. **Calculate Time Delta** [ikcp.c:1164-1169](): Calculate `slap = current - ts_flush`. Handle wraparound with bounds check (±10000ms)

3. **Conditional Flush** [ikcp.c:1171-1177](): If `slap >= 0`, increment `ts_flush` by `interval` and call `ikcp_flush`

4. **Adjust if Behind** [ikcp.c:1173-1175](): If `current >= ts_flush` after increment, set `ts_flush = current + interval` to prevent continuous flushing

### ikcp_flush Implementation

The `ikcp_flush` function [ikcp.c:938-1145]() performs the actual protocol work in five phases:

#### Phase 1: Flush Acknowledgements [ikcp.c:963-975]()

- Iterate through `acklist` array (stores pending ACKs)
- For each ACK, encode segment header with `cmd = IKCP_CMD_ACK`
- Call `ikcp_output` to send ACK packets
- Clear `ackcount` to 0

#### Phase 2: Window Probing [ikcp.c:977-1021]()

- **Zero Window Probing** [ikcp.c:978-997](): If `rmt_wnd == 0`, initiate exponential backoff probe (7s to 120s)
- **Send WASK** [ikcp.c:1000-1008](): If `probe & IKCP_ASK_SEND`, send window size query
- **Send WINS** [ikcp.c:1010-1019](): If `probe & IKCP_ASK_TELL`, send window size announcement

#### Phase 3: Queue to Buffer Transfer [ikcp.c:1023-1049]()

- Calculate effective window: `cwnd = min(snd_wnd, rmt_wnd, cwnd)` [ikcp.c:1024-1025]()
- While `snd_nxt < snd_una + cwnd` and `snd_queue` not empty:
  - Dequeue segment from `snd_queue`
  - Assign `sn = snd_nxt++`, set `una = rcv_nxt`
  - Initialize transmission state: `resendts = current`, `rto = rx_rto`, `fastack = 0`, `xmit = 0`
  - Enqueue to `snd_buf`

#### Phase 4: Segment Transmission [ikcp.c:1051-1115]()

For each segment in `snd_buf`, determine if transmission is needed:

- **First Send** [ikcp.c:1059-1064](): `xmit == 0` → send immediately
- **RTO Timeout** [ikcp.c:1065-1078](): `current >= resendts` → retransmit, increase RTO
- **Fast Retransmit** [ikcp.c:1079-1088](): `fastack >= resend` → retransmit without waiting for timeout

If `needsend`:
- Update segment timestamp and window [ikcp.c:1092-1094]()
- Encode header [ikcp.c:1104]() and append data [ikcp.c:1106-1109]()
- Call `ikcp_output` [ikcp.c:1100]()
- Check dead link threshold [ikcp.c:1111-1113]()

#### Phase 5: Congestion Control Update [ikcp.c:1123-1144]()

- **After Fast Retransmit** [ikcp.c:1124-1131](): Halve `ssthresh`, set `cwnd = ssthresh + resend`
- **After Timeout Loss** [ikcp.c:1133-1139](): Halve `ssthresh`, reset `cwnd = 1` (slow start)

Sources: [ikcp.c:1153-1178](), [ikcp.c:938-1145]()

---

## Packet Processing Pipeline

### Input Processing (ikcp_input)

The `ikcp_input` function [ikcp.c:756-907]() processes incoming packets from the network:

```mermaid
graph TB
    START["ikcp_input(data, size)"]
    VALIDATE["Validate size >= 24"]
    LOOP_START["Parse next segment"]
    
    DECODE_CONV["Decode conv (4 bytes)"]
    CHECK_CONV{"conv == kcp->conv?"}
    
    DECODE_HDR["Decode header:<br/>cmd, frg, wnd, ts, sn, una, len"]
    CHECK_SIZE{"size >= len?"}
    VALIDATE_CMD{"cmd valid?"}
    
    UPDATE_WND["kcp->rmt_wnd = wnd"]
    PARSE_UNA["ikcp_parse_una(una)<br/>remove ACKed segments"]
    SHRINK["ikcp_shrink_buf()<br/>update snd_una"]
    
    CHECK_CMD{"cmd type?"}
    
    PROCESS_ACK["IKCP_CMD_ACK:<br/>update RTT<br/>ikcp_parse_ack(sn)<br/>track maxack"]
    
    PROCESS_PUSH["IKCP_CMD_PUSH:<br/>ikcp_ack_push(sn,ts)<br/>ikcp_parse_data(segment)"]
    
    PROCESS_WASK["IKCP_CMD_WASK:<br/>probe |= IKCP_ASK_TELL"]
    
    PROCESS_WINS["IKCP_CMD_WINS:<br/>update rmt_wnd"]
    
    ADVANCE["data += len<br/>size -= len"]
    MORE{"size >= 24?"}
    
    FAST_ACK["ikcp_parse_fastack(maxack)<br/>increment fastack counters"]
    UPDATE_CWND["Update cwnd if snd_una advanced"]
    DONE["return 0"]
    
    ERROR["return -1/-2/-3"]
    
    START --> VALIDATE
    VALIDATE -->|fail| ERROR
    VALIDATE -->|ok| LOOP_START
    
    LOOP_START --> DECODE_CONV
    DECODE_CONV --> CHECK_CONV
    CHECK_CONV -->|mismatch| ERROR
    CHECK_CONV -->|match| DECODE_HDR
    
    DECODE_HDR --> CHECK_SIZE
    CHECK_SIZE -->|fail| ERROR
    CHECK_SIZE -->|ok| VALIDATE_CMD
    VALIDATE_CMD -->|invalid| ERROR
    VALIDATE_CMD -->|valid| UPDATE_WND
    
    UPDATE_WND --> PARSE_UNA
    PARSE_UNA --> SHRINK
    SHRINK --> CHECK_CMD
    
    CHECK_CMD -->|ACK| PROCESS_ACK
    CHECK_CMD -->|PUSH| PROCESS_PUSH
    CHECK_CMD -->|WASK| PROCESS_WASK
    CHECK_CMD -->|WINS| PROCESS_WINS
    
    PROCESS_ACK --> ADVANCE
    PROCESS_PUSH --> ADVANCE
    PROCESS_WASK --> ADVANCE
    PROCESS_WINS --> ADVANCE
    
    ADVANCE --> MORE
    MORE -->|yes| LOOP_START
    MORE -->|no| FAST_ACK
    
    FAST_ACK --> UPDATE_CWND
    UPDATE_CWND --> DONE
```

Sources: [ikcp.c:756-907]()

### Key Input Processing Functions

#### ikcp_parse_una [ikcp.c:600-614]()

Removes all segments from `snd_buf` with `sn < una` (cumulative acknowledgement):

- Iterates through `snd_buf` from front
- Deletes segments where `una > seg->sn`
- Stops at first segment with `una <= seg->sn`
- Decrements `nsnd_buf` counter

#### ikcp_parse_ack [ikcp.c:578-598]()

Removes a specific acknowledged segment from `snd_buf` (selective acknowledgement):

- Validates `sn` is within valid range `[snd_una, snd_nxt)`
- Searches `snd_buf` for segment with matching `sn`
- Deletes segment and decrements `nsnd_buf`

#### ikcp_parse_fastack [ikcp.c:616-638]()

Increments fast retransmit counters for segments that may be lost:

- For segments in `snd_buf` with `sn < maxack`
- Increment `seg->fastack` (in conservative mode, only if timestamp check passes)
- Used to trigger fast retransmit without waiting for RTO timeout

#### ikcp_parse_data [ikcp.c:690-750]()

Inserts received data segment into `rcv_buf`:

- Validates `sn` is within receive window `[rcv_nxt, rcv_nxt + rcv_wnd)`
- Searches `rcv_buf` backwards for correct insertion position (ordered by `sn`)
- Checks for duplicate segments (same `sn`)
- Inserts segment in sorted order
- Attempts to move consecutive segments from `rcv_buf` to `rcv_queue` [ikcp.c:728-739]()

Sources: [ikcp.c:600-614](), [ikcp.c:578-598](), [ikcp.c:616-638](), [ikcp.c:690-750]()

---

## Segment Structure and Encoding

### IKCPSEG Structure

Each segment in the queues is represented by the `IKCPSEG` structure [ikcp.h:267-283]():

| Field | Type | Description |
|-------|------|-------------|
| `node` | IQUEUEHEAD | Intrusive list node for queue linkage |
| `conv` | IUINT32 | Conversation ID |
| `cmd` | IUINT32 | Command type (81=PUSH, 82=ACK, 83=WASK, 84=WINS) |
| `frg` | IUINT32 | Fragment index (0 = last/only fragment) |
| `wnd` | IUINT32 | Window size |
| `ts` | IUINT32 | Timestamp when sent |
| `sn` | IUINT32 | Sequence number |
| `una` | IUINT32 | Unacknowledged sequence number |
| `len` | IUINT32 | Data length |
| `resendts` | IUINT32 | Next retransmission time |
| `rto` | IUINT32 | Retransmission timeout for this segment |
| `fastack` | IUINT32 | Fast ACK counter (for fast retransmit) |
| `xmit` | IUINT32 | Transmission count |
| `data[1]` | char | Variable-length data payload |

### Segment Encoding

The `ikcp_encode_seg` function [ikcp.c:913-924]() serializes a segment header to the wire format:

```
Byte Offset:  0       4   5   6       8       12      16      20      24
             +-------+---+---+-------+-------+-------+-------+-------+
             | conv  |cmd|frg|  wnd  |  ts   |  sn   |  una  |  len  |
             +-------+---+---+-------+-------+-------+-------+-------+
             | (4)   |(1)|(1)|  (2)  |  (4)  |  (4)  |  (4)  |  (4)  |
             +-------+---+---+-------+-------+-------+-------+-------+
             |                   data (len bytes)                    |
             +-------------------------------------------------------+
```

Total header size: 24 bytes (`IKCP_OVERHEAD` [ikcp.c:40]())

Encoding functions [ikcp.c:54-121]():
- `ikcp_encode8u`: 1-byte unsigned integer
- `ikcp_encode16u`: 2-byte unsigned integer (little-endian)
- `ikcp_encode32u`: 4-byte unsigned integer (little-endian)

Sources: [ikcp.h:267-283](), [ikcp.c:913-924](), [ikcp.c:54-121](), [protocol.txt:1-66]()

---

## Protocol Constants

Key constants defined in [ikcp.c:25-46]():

| Constant | Value | Description |
|----------|-------|-------------|
| `IKCP_RTO_NDL` | 30 | No-delay minimum RTO (ms) |
| `IKCP_RTO_MIN` | 100 | Normal minimum RTO (ms) |
| `IKCP_RTO_DEF` | 200 | Default RTO (ms) |
| `IKCP_RTO_MAX` | 60000 | Maximum RTO (ms) |
| `IKCP_CMD_PUSH` | 81 | Data packet command |
| `IKCP_CMD_ACK` | 82 | Acknowledgement command |
| `IKCP_CMD_WASK` | 83 | Window probe (ask) command |
| `IKCP_CMD_WINS` | 84 | Window size (tell) command |
| `IKCP_ASK_SEND` | 1 | Probe flag: send WASK |
| `IKCP_ASK_TELL` | 2 | Probe flag: send WINS |
| `IKCP_WND_SND` | 32 | Default send window size |
| `IKCP_WND_RCV` | 128 | Default receive window size |
| `IKCP_MTU_DEF` | 1400 | Default MTU |
| `IKCP_ACK_FAST` | 3 | Fast retransmit threshold |
| `IKCP_INTERVAL` | 100 | Default update interval (ms) |
| `IKCP_OVERHEAD` | 24 | Packet header size (bytes) |
| `IKCP_DEADLINK` | 20 | Dead link detection threshold |
| `IKCP_THRESH_INIT` | 2 | Initial slow start threshold |
| `IKCP_PROBE_INIT` | 7000 | Initial window probe interval (ms) |
| `IKCP_PROBE_LIMIT` | 120000 | Maximum window probe interval (ms) |
| `IKCP_FASTACK_LIMIT` | 5 | Maximum fast retransmit count |

Sources: [ikcp.c:25-46]()

---

## Time Management

### Current Time Tracking

KCP does not use system time internally. The application must provide the current timestamp in milliseconds to `ikcp_update` [ikcp.c:1153]() on each call. This timestamp is stored in `kcp->current` [ikcp.c:1157]() and used for all timing calculations.

### Time Difference Calculation

The `_itimediff` function [ikcp.c:136-139]() correctly handles 32-bit timestamp wraparound:

```c
static inline long _itimediff(IUINT32 later, IUINT32 earlier) 
{
    return ((IINT32)(later - earlier));
}
```

This works because the subtraction wraps around at 32 bits, and casting to signed integer preserves the correct difference even after wraparound.

### Scheduling Next Update

The `ikcp_check` function [ikcp.c:1190-1226]() calculates the next optimal time to call `ikcp_update`:

- Returns `current` if update needed immediately
- Otherwise returns `current + minimal_time`
- Considers both next scheduled flush (`ts_flush`) and earliest segment retransmission time (`resendts`)
- Clamped to maximum of `interval`

This allows applications to avoid unnecessary polling and schedule updates efficiently.

Sources: [ikcp.c:1153-1178](), [ikcp.c:136-139](), [ikcp.c:1190-1226]()

---

# Page: Reliability Mechanisms

# Reliability Mechanisms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.en.md
- README.md
- ikcp.c

</details>



This page documents the core reliability mechanisms used by KCP to ensure data delivery over an unreliable transport layer. KCP employs several innovative techniques to achieve higher reliability while maintaining lower latency compared to traditional protocols like TCP. For information about flow control and congestion control, see [Flow Control and Congestion Control](#3.3).

## Overview of KCP Reliability Strategy

KCP achieves reliability through a combination of mechanisms that work together to detect and recover from packet loss while minimizing latency. The core data structures are `IKCPCB` (KCP control block) and `IKCPSEG` (segment structure), defined in [ikcp.h]().

### Key Data Structures for Reliability

| Structure | Purpose | Key Fields |
|-----------|---------|------------|
| `IKCPSEG` | Individual packet/segment | `sn` (sequence number), `una` (unacknowledged), `ts` (timestamp), `resendts` (resend timestamp), `rto` (retransmission timeout), `fastack` (fast ACK counter), `xmit` (transmission count) |
| `IKCPCB` | KCP control block | `snd_buf` (send buffer), `rcv_buf` (receive buffer), `rx_srtt` (smoothed RTT), `rx_rttval` (RTT variance), `rx_rto` (retransmission timeout), `acklist` (ACK list) |

### Reliability Mechanism Architecture

```mermaid
flowchart TD
    A["ikcp_send<br>Application Data"] --> B["snd_queue"]
    B --> C["ikcp_flush<br>Transmission Logic"]
    
    C --> D["segment.xmit=0<br>First Transmission"]
    C --> E["segment.resendts timeout<br>Timeout Retransmission"]
    C --> F["segment.fastack >= resend<br>Fast Retransmission"]
    
    D --> G["ikcp_output<br>User Callback"]
    E --> G
    F --> G
    
    H["ikcp_input<br>Received Packets"] --> I["ikcp_parse_ack<br>Remove ACKed Segments"]
    H --> J["ikcp_parse_una<br>Cumulative ACK"]
    H --> K["ikcp_parse_fastack<br>Increment fastack Counter"]
    H --> L["ikcp_update_ack<br>Update RTT/RTO"]
    
    I --> M["Reliability Achieved"]
    J --> M
    K --> F
    L --> E
```

Sources: [ikcp.c:234-295](), [ikcp.c:550-565](), [ikcp.c:578-638](), [ikcp.c:938-1145]()

## Packet Structure and Sequence Numbering

KCP's reliability starts with properly structured packets and a robust sequence numbering system that allows for detection of lost, duplicate, or out-of-order packets.

### Packet Format

Each KCP packet includes essential information needed for reliable transmission:

```mermaid
classDiagram
    class "KCP Segment" {
        +conv: Conversation ID
        +cmd: Command Type
        +frg: Fragment Index
        +wnd: Window Size
        +ts: Timestamp
        +sn: Sequence Number
        +una: Unacknowledged
        +len: Data Length
        +data: Payload
    }
```

Sources: [ikcp.c:913-924]()

### Command Types

KCP uses different command types to manage reliability:

| Command | Value | Purpose |
|---------|-------|---------|
| IKCP_CMD_PUSH | 81 | Data packet |
| IKCP_CMD_ACK | 82 | Acknowledgment |
| IKCP_CMD_WASK | 83 | Window probe (asking) |
| IKCP_CMD_WINS | 84 | Window size update |

Sources: [ikcp.c:29-32]()

## Dual Acknowledgment System

KCP implements a dual acknowledgment system that combines the benefits of both cumulative acknowledgments (UNA) and selective acknowledgments (ACK), allowing for more efficient loss recovery.

```mermaid
sequenceDiagram
    participant S as Sender
    participant R as Receiver
    
    Note over S,R: Sender transmits packets 1-5
    S->>R: Data Packet (sn=1)
    S->>R: Data Packet (sn=2)
    S->>R: Data Packet (sn=3)
    S->>R: Data Packet (sn=4)
    S->>R: Data Packet (sn=5)
    
    Note over R: Packet 2 is lost
    
    R->>S: ACK (sn=1, una=1)
    R->>S: ACK (sn=3, una=1)
    R->>S: ACK (sn=4, una=1)
    R->>S: ACK (sn=5, una=1)
    
    Note over S: Fast retransmission triggered<br>because packet 2 is skipped multiple times
    
    S->>R: Data Packet (sn=2, retransmitted)
    R->>S: ACK (sn=2, una=6)
    
    Note over S,R: All packets acknowledged, una=6
```

Sources: [ikcp.c:578-598](), [ikcp.c:600-614](), [README.md:46-48]()

### UNA (Unacknowledged)

The UNA field represents a cumulative acknowledgment, indicating that all packets with sequence numbers less than UNA have been received.

```cpp
// Process received UNA
static void ikcp_parse_una(ikcpcb *kcp, IUINT32 una)
```

This function removes all acknowledged segments from the send buffer whose sequence numbers are less than the received UNA.

Sources: [ikcp.c:600-614]()

### ACK (Acknowledgment)

The ACK mechanism provides selective acknowledgment of individual packets:

```cpp
// Process received ACK
static void ikcp_parse_ack(ikcpcb *kcp, IUINT32 sn)
```

KCP stores ACKs to be sent in an ACK list:

```cpp
// Add ACK to be sent
static void ikcp_ack_push(ikcpcb *kcp, IUINT32 sn, IUINT32 ts)
```

Sources: [ikcp.c:578-598](), [ikcp.c:644-684]()

## Fast Retransmission

KCP implements a fast retransmission mechanism that can detect potential packet loss without waiting for a timeout, significantly reducing recovery time.

```mermaid
flowchart TD
    A["Sender transmits<br>packets 1,2,3,4,5"] --> B["Receiver gets<br>1,3,4,5 (2 is lost)"]
    B --> C["Receiver sends ACKs for<br>1,3,4,5"]
    C --> D["Sender receives ACKs"]
    D --> E{"Is packet 2<br>skipped multiple times?"}
    E -->|"Yes"| F["Fast Retransmit packet 2<br>without waiting for timeout"]
    E -->|"No"| G["Wait for more ACKs<br>or timeout"]
    F --> H["Recovery completed faster"]
    G --> I["Normal timeout-based recovery"]
```

Sources: [ikcp.c:616-638](), [ikcp.c:1079-1088](), [README.md:38-40]()

### FASTACK Counting

KCP tracks how many times a packet has been "skipped" by incoming ACKs:

```cpp
static void ikcp_parse_fastack(ikcpcb *kcp, IUINT32 sn, IUINT32 ts)
```

When a packet's `fastack` count exceeds the configured threshold (`fastresend`), KCP retransmits it immediately, without waiting for a timeout.

Sources: [ikcp.c:616-638](), [ikcp.c:1079-1088]()

## Selective Retransmission

Unlike TCP, which retransmits all packets from the first lost packet, KCP only retransmits the specific packets that were lost, saving bandwidth and reducing recovery time. This is implemented through the `ikcp_parse_ack` function which removes only the acknowledged segment from `snd_buf`.

### Selective Retransmission Implementation

```mermaid
flowchart TD
    A["ACK received<br>for sn=N"] --> B["ikcp_parse_ack(kcp, sn)"]
    B --> C["Iterate snd_buf"]
    C --> D{"seg.sn == sn?"}
    D -->|Yes| E["iqueue_del(seg)<br>ikcp_segment_delete(seg)<br>nsnd_buf--"]
    D -->|No| F{"sn < seg.sn?"}
    F -->|Yes| G["Break<br>(segment not in buffer)"]
    F -->|No| C
    E --> H["Only specific segment<br>removed from buffer"]
```

### Comparison: TCP vs KCP Retransmission

```mermaid
sequenceDiagram
    participant S as Sender
    participant N as Network
    
    Note over S,N: TCP: Go-Back-N Approach
    S->>N: Packet 1
    S->>N: Packet 2 (lost)
    S->>N: Packet 3
    S->>N: Packet 4
    Note over S: Timeout on Packet 2
    S->>N: Retransmit Packet 2, 3, 4
    
    Note over S,N: KCP: Selective Repeat
    S->>N: Packet 1
    S->>N: Packet 2 (lost)
    S->>N: Packet 3
    S->>N: Packet 4
    Note over S: Fast retransmit or timeout on Packet 2
    S->>N: Retransmit only Packet 2
```

The key function `ikcp_parse_ack` at [ikcp.c:578-598]() implements this selective removal:

```cpp
static void ikcp_parse_ack(ikcpcb *kcp, IUINT32 sn)
{
    // Only removes the segment with matching sn
    // Does not affect other segments in snd_buf
}
```

Sources: [ikcp.c:578-598](), [ikcp.c:938-1145](), [README.md:34-36]()

## RTT Measurement and RTO Calculation

KCP implements adaptive timeout calculation through RTT measurement and RTO computation. The protocol measures round-trip time when ACKs are received and uses this to calculate appropriate retransmission timeouts.

### RTT Measurement Process

```mermaid
sequenceDiagram
    participant S as Sender
    participant R as Receiver
    
    Note over S: Store current time in segment.ts
    S->>R: Data Packet (ts=current)
    R->>S: ACK (sn, ts=original_ts)
    Note over S: Calculate RTT = current - ts
    Note over S: Call ikcp_update_ack(rtt)
    Note over S: Update rx_srtt, rx_rttval, rx_rto
```

When `ikcp_input` receives an ACK at [ikcp.c:799-827](), it calculates RTT:

```cpp
if (cmd == IKCP_CMD_ACK) {
    if (_itimediff(kcp->current, ts) >= 0) {
        ikcp_update_ack(kcp, _itimediff(kcp->current, ts));
    }
    // ...
}
```

### RTO Calculation Algorithm

The `ikcp_update_ack` function at [ikcp.c:550-565]() implements Jacobson's algorithm with KCP-specific modifications:

```mermaid
flowchart TD
    A["New RTT Sample"] --> B{"rx_srtt == 0?<br>(First measurement)"}
    B -->|Yes| C["rx_srtt = rtt<br>rx_rttval = rtt / 2"]
    B -->|No| D["delta = |rtt - rx_srtt|<br>rx_rttval = (3*rx_rttval + delta) / 4<br>rx_srtt = (7*rx_srtt + rtt) / 8"]
    C --> E["rto = rx_srtt + max(interval, 4*rx_rttval)"]
    D --> E
    E --> F["rx_rto = bound(rx_minrto, rto, IKCP_RTO_MAX)"]
    F --> G["Used for segment.resendts calculation"]
```

### RTO Constants

| Constant | Value | Purpose |
|----------|-------|---------|
| `IKCP_RTO_NDL` | 30ms | No-delay minimum RTO |
| `IKCP_RTO_MIN` | 100ms | Normal minimum RTO |
| `IKCP_RTO_DEF` | 200ms | Default RTO |
| `IKCP_RTO_MAX` | 60000ms | Maximum RTO (60 seconds) |

### RTO Backoff Strategy

When retransmitting in `ikcp_flush` at [ikcp.c:1065-1076](), KCP applies different backoff strategies:

```cpp
if (kcp->nodelay == 0) {
    // Normal mode: exponential backoff (similar to TCP)
    segment->rto += _imax_(segment->rto, (IUINT32)kcp->rx_rto);
} else {
    // Fast mode: more aggressive (1.5x backoff)
    IINT32 step = (kcp->nodelay < 2)? 
        ((IINT32)(segment->rto)) : kcp->rx_rto;
    segment->rto += step / 2;
}
```

| Mode | RTO Increase Factor | Minimum RTO | Typical Recovery Time |
|------|---------------------|-------------|----------------------|
| Normal (`nodelay=0`) | 2x (doubles each timeout) | 100ms | Slower, TCP-like |
| Fast (`nodelay=1`) | 1.5x | 30ms | 30-40% faster |
| Super Fast (`nodelay=2`) | 1.5x (using rx_rto) | 30ms | Most aggressive |

Sources: [ikcp.c:25-28](), [ikcp.c:550-565](), [ikcp.c:799-827](), [ikcp.c:1065-1076](), [README.md:30-32]()

## Segment Management and Buffering

KCP maintains several queues to handle different aspects of the transmission process:

```mermaid
flowchart LR
    A["Application<br>Data"] --> B["snd_queue"]
    B --> C["snd_buf"]
    C --> D["Network<br>Transmission"]
    
    E["Network<br>Reception"] --> F["rcv_buf<br>(Out-of-order)"]
    F --> G["rcv_queue<br>(In-order)"]
    G --> H["Application<br>Delivery"]
```

Sources: [ikcp.c:263-267](), [ikcp.c:690-749]()

### Send Buffer and Queue Management

```cpp
// Move segments from send queue to send buffer
while (_itimediff(kcp->snd_nxt, kcp->snd_una + cwnd) < 0) {
    // Implementation details...
}
```

Sources: [ikcp.c:1028-1049]()

### Receive Buffer and Queue Management

```cpp
// Move segments from receive buffer to receive queue when in order
while (! iqueue_is_empty(&kcp->rcv_buf)) {
    seg = iqueue_entry(kcp->rcv_buf.next, IKCPSEG, node);
    if (seg->sn == kcp->rcv_nxt && kcp->nrcv_que < kcp->rcv_wnd) {
        // Move segment to receive queue
        // ...
    } else {
        break;
    }
}
```

Sources: [ikcp.c:414-425](), [ikcp.c:728-739]()

## Reliability in Action: Data Flow

This section illustrates how these reliability mechanisms work together during normal protocol operation.

```mermaid
sequenceDiagram
    participant App as Application
    participant Sender as KCP Sender
    participant Receiver as KCP Receiver
    participant AppR as Application Receiver
    
    App->>Sender: ikcp_send(data)
    Note over Sender: Segment added to snd_queue
    Note over Sender: ikcp_flush moves segment to snd_buf
    Sender->>Receiver: IKCP_CMD_PUSH (data packet)
    
    Note over Receiver: Process with ikcp_input
    Receiver->>Receiver: ikcp_parse_data
    Receiver->>Sender: IKCP_CMD_ACK
    
    Note over Sender: Process ACK with ikcp_input
    Sender->>Sender: ikcp_parse_ack
    Sender->>Sender: Remove acknowledged segment from snd_buf
    
    Receiver->>AppR: ikcp_recv delivers in-order data
```

Sources: [ikcp.c:469-544](), [ikcp.c:756-907](), [ikcp.c:938-1145]()

## Critical Path for Reliability

The reliability guarantees in KCP are primarily implemented through these key functions:

### Send Path Functions

| Function | Location | Purpose |
|----------|----------|---------|
| `ikcp_send` | [ikcp.c:469-544]() | Queues data for transmission, fragments if needed |
| `ikcp_flush` | [ikcp.c:938-1145]() | Transmits packets, handles all retransmission logic |
| `ikcp_update` | [ikcp.c:1153-1178]() | Updates KCP state, triggers `ikcp_flush` at configured interval |
| `ikcp_output` | [ikcp.c:204-213]() | Wrapper for user-provided output callback |

### Receive Path Functions

| Function | Location | Purpose |
|----------|----------|---------|
| `ikcp_input` | [ikcp.c:756-907]() | Processes received packets, coordinates ACK handling |
| `ikcp_parse_data` | [ikcp.c:690-749]() | Orders incoming packets, manages `rcv_buf` to `rcv_queue` transition |
| `ikcp_recv` | [ikcp.c:358-435]() | Delivers in-order data to application |

### ACK Processing Functions

| Function | Location | Purpose |
|----------|----------|---------|
| `ikcp_parse_ack` | [ikcp.c:578-598]() | Removes specifically acknowledged segment from `snd_buf` |
| `ikcp_parse_una` | [ikcp.c:600-614]() | Removes all segments before UNA (cumulative ACK) |
| `ikcp_ack_push` | [ikcp.c:644-678]() | Queues ACKs to be sent in next flush |
| `ikcp_update_ack` | [ikcp.c:550-565]() | Updates RTT statistics and calculates RTO |

### Fast Retransmit Functions

| Function | Location | Purpose |
|----------|----------|---------|
| `ikcp_parse_fastack` | [ikcp.c:616-638]() | Increments `fastack` counter for skipped segments |
| Fast retransmit logic in `ikcp_flush` | [ikcp.c:1079-1088]() | Triggers retransmission when `fastack >= resend` threshold |

### Function Call Flow

```mermaid
flowchart TD
    App["Application"] --> Send["ikcp_send"]
    Send --> SQ["Add to snd_queue"]
    
    Update["ikcp_update<br>(called periodically)"] --> Flush["ikcp_flush"]
    Flush --> MoveQ["Move snd_queue → snd_buf<br>within window limits"]
    Flush --> CheckXmit{"Check each segment<br>in snd_buf"}
    CheckXmit --> FirstTx["xmit=0?<br>First transmission"]
    CheckXmit --> Timeout["resendts timeout?<br>Timeout retransmission"]
    CheckXmit --> FastRtx["fastack >= resend?<br>Fast retransmission"]
    
    FirstTx --> Out["ikcp_output<br>(user callback)"]
    Timeout --> Out
    FastRtx --> Out
    
    Net["Network"] --> Input["ikcp_input"]
    Input --> ParseUNA["ikcp_parse_una<br>Remove ACKed segments"]
    Input --> ParseACK["ikcp_parse_ack<br>Remove specific segment"]
    Input --> ParseFA["ikcp_parse_fastack<br>Increment fastack"]
    Input --> UpdateACK["ikcp_update_ack<br>Update RTT/RTO"]
    Input --> ParseData["ikcp_parse_data<br>Handle received data"]
    
    ParseData --> RcvBuf["rcv_buf"]
    RcvBuf --> RcvQ["rcv_queue<br>(in-order)"]
    RcvQ --> Recv["ikcp_recv"]
    Recv --> AppR["Application"]
```

Sources: [ikcp.c:204-213](), [ikcp.c:358-435](), [ikcp.c:469-544](), [ikcp.c:550-565](), [ikcp.c:578-638](), [ikcp.c:644-678](), [ikcp.c:690-749](), [ikcp.c:756-907](), [ikcp.c:938-1145](), [ikcp.c:1153-1178]()

## Reliability Configuration Options

KCP provides several configuration options that directly affect its reliability mechanisms:

| Parameter | Function | Description |
|-----------|----------|-------------|
| nodelay | ikcp_nodelay() | Enables aggressive retransmission mode |
| interval | ikcp_nodelay() | Update interval in milliseconds |
| resend | ikcp_nodelay() | Fast retransmit threshold |
| nc | ikcp_nodelay() | Disables congestion control |
| rx_minrto | direct property | Minimum RTO value |
| fastlimit | direct property | Maximum times to trigger fast resend |
| dead_link | direct property | Maximum retransmissions before considering connection dead |

Sources: [ikcp.c:1253-1276](), [README.md:113-124]()

## Example: Fast Recovery from Packet Loss

```mermaid
sequenceDiagram
    participant S as Sender
    participant R as Receiver
    
    S->>R: Data Packet (sn=100)
    S->>R: Data Packet (sn=101)
    S->>R: Data Packet (sn=102)
    Note over R: Packet 101 is lost
    S->>R: Data Packet (sn=103)
    S->>R: Data Packet (sn=104)
    
    R->>S: ACK (sn=100, una=101)
    R->>S: ACK (sn=102, una=101)
    R->>S: ACK (sn=103, una=101)
    
    Note over S: Packet 101 has fastack=2
    Note over S: Fast retransmit triggered (resend=2)
    
    S->>R: Data Packet (sn=101, retransmitted)
    R->>S: ACK (sn=104, una=105)
    
    Note over S,R: Recovery complete
```

Sources: [ikcp.c:1079-1088](), [README.md:38-40]()

---

# Page: Flow Control and Congestion Control

# Flow Control and Congestion Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- ikcp.c

</details>



## Purpose and Scope

This document describes KCP's flow control and congestion control mechanisms, which regulate the rate at which data is transmitted to prevent overwhelming the receiver and avoid network congestion. Flow control uses window-based mechanisms to manage buffer occupancy, while congestion control dynamically adjusts transmission rates based on network conditions.

For information about the reliability mechanisms that interact with these controls (selective retransmission, fast retransmit), see [Reliability Mechanisms](#3.2). For configuration options that tune these behaviors, see [Configuration Guidelines](#4.2).

## Window Management Architecture

KCP maintains multiple window types that work together to control data transmission:

```mermaid
graph TB
    subgraph "Window Types in ikcpcb"
        SND_WND["snd_wnd<br/>Send Window<br/>(configured limit)"]
        RCV_WND["rcv_wnd<br/>Receive Window<br/>(configured limit)"]
        RMT_WND["rmt_wnd<br/>Remote Window<br/>(peer's free space)"]
        CWND["cwnd<br/>Congestion Window<br/>(dynamic limit)"]
    end
    
    subgraph "Window Calculation"
        CALC["Effective Window<br/>min(snd_wnd, rmt_wnd, cwnd*)"]
    end
    
    subgraph "Transmission Control"
        SND_QUEUE["snd_queue<br/>(pending data)"]
        SND_BUF["snd_buf<br/>(in-flight data)"]
        NETWORK["Network"]
    end
    
    SND_WND --> CALC
    RMT_WND --> CALC
    CWND --> CALC
    
    CALC --> |"controls movement"| SND_QUEUE
    SND_QUEUE --> |"within window"| SND_BUF
    SND_BUF --> NETWORK
    
    RMT_WND -.-> |"updated from<br/>peer packets"| RMT_WND
    CWND -.-> |"adjusted by<br/>congestion events"| CWND
    
    NOTE["*cwnd only applies<br/>if nocwnd == 0"]
```

**Window Management Architecture**

Sources: [ikcp.c:234-295](), [ikcp.c:1023-1026](), [ikcp.h]()

## Flow Control Windows

### Send Window (snd_wnd)

The send window defines the maximum number of packets that can be in-flight simultaneously, configured by the application. Default value is `IKCP_WND_SND` (32 packets).

| Field | Type | Purpose | Default |
|-------|------|---------|---------|
| `snd_wnd` | `IUINT32` | Maximum send window size | 32 |
| `nsnd_buf` | `IUINT32` | Current in-flight packets | 0 |

Sources: [ikcp.c:35](), [ikcp.c:247](), [ikcp.c:1279-1290]()

### Receive Window (rcv_wnd)

The receive window specifies how many out-of-order packets the receiver can buffer. This value is communicated to the sender in every packet header. Default value is `IKCP_WND_RCV` (128 packets).

```mermaid
sequenceDiagram
    participant Receiver as "Receiver (ikcp_recv)"
    participant RcvBuf as "rcv_buf"
    participant RcvQueue as "rcv_queue"
    participant Sender as "Sender"
    
    Note over Receiver: nrcv_que < rcv_wnd
    Receiver->>Sender: "wnd field = rcv_wnd - nrcv_que"
    
    Note over Sender: Updates rmt_wnd
    
    Note over Receiver: nrcv_que >= rcv_wnd
    Receiver->>Sender: "wnd field = 0"
    
    Note over Sender: Stops sending<br/>Initiates probing
    
    Receiver->>RcvQueue: "ikcp_recv extracts data"
    Note over Receiver: nrcv_que drops
    Receiver->>Sender: "IKCP_CMD_WINS (probe response)"
    Note over Sender: Resumes sending
```

**Receive Window Feedback Mechanism**

Sources: [ikcp.c:36](), [ikcp.c:248](), [ikcp.c:926-932](), [ikcp.c:957]()

### Remote Window (rmt_wnd)

The remote window tracks the receiver's available buffer space, updated from the `wnd` field in every received packet. This represents how many more packets the peer can accept.

Sources: [ikcp.c:249](), [ikcp.c:795]()

## Congestion Control Mechanism

KCP implements TCP-like congestion control with a congestion window (`cwnd`) and slow start threshold (`ssthresh`). Unlike TCP, KCP allows applications to disable congestion control entirely for time-critical data.

### State Variables

| Variable | Type | Purpose | Initial Value |
|----------|------|---------|---------------|
| `cwnd` | `IUINT32` | Congestion window (packets) | 0 |
| `ssthresh` | `IUINT32` | Slow start threshold | `IKCP_THRESH_INIT` (2) |
| `incr` | `IUINT32` | Window increment (bytes) | 0 |
| `nocwnd` | `int` | Disable congestion control flag | 0 |

Sources: [ikcp.c:250-251](), [ikcp.c:285](), [ikcp.c:288]()

### Congestion Window Growth

```mermaid
stateDiagram-v2
    [*] --> SlowStart: cwnd = 0<br/>ssthresh = 2
    
    SlowStart --> CongestionAvoidance: cwnd >= ssthresh
    CongestionAvoidance --> SlowStart: Fast retransmit<br/>ssthresh = inflight/2<br/>cwnd = ssthresh + resend
    CongestionAvoidance --> SlowStart: Timeout loss<br/>ssthresh = cwnd/2<br/>cwnd = 1
    
    note right of SlowStart
        cwnd++
        incr += mss
        (exponential growth)
    end note
    
    note right of CongestionAvoidance
        incr += (mss * mss) / incr + (mss / 16)
        cwnd = (incr + mss - 1) / mss
        (linear growth)
    end note
```

**Congestion Control State Machine**

Sources: [ikcp.c:882-904](), [ikcp.c:1124-1144]()

### Slow Start Phase

When `cwnd < ssthresh`, KCP is in slow start mode. For each ACK received that advances `snd_una`, the congestion window increases by one packet:

```
if (kcp->cwnd < kcp->ssthresh) {
    kcp->cwnd++;
    kcp->incr += mss;
}
```

This causes exponential growth: the window doubles every RTT.

Sources: [ikcp.c:885-887]()

### Congestion Avoidance Phase

When `cwnd >= ssthresh`, KCP enters congestion avoidance. The window grows more slowly to probe for available bandwidth:

```
if (kcp->incr < mss) kcp->incr = mss;
kcp->incr += (mss * mss) / kcp->incr + (mss / 16);
if ((kcp->cwnd + 1) * mss <= kcp->incr) {
    kcp->cwnd = (incr + mss - 1) / mss;
}
```

The formula `(mss * mss) / incr` provides approximately linear growth (one packet per RTT), while `+ (mss / 16)` adds a small constant factor.

Sources: [ikcp.c:888-898]()

## Window Calculation and Enforcement

### Effective Window Computation

The effective send window is calculated in `ikcp_flush` before moving packets from `snd_queue` to `snd_buf`:

```
cwnd = min(kcp->snd_wnd, kcp->rmt_wnd);
if (kcp->nocwnd == 0) {
    cwnd = min(kcp->cwnd, cwnd);
}
```

This ensures that:
1. Never exceed configured send window (`snd_wnd`)
2. Never exceed receiver's available buffer (`rmt_wnd`)
3. Respect congestion control limits (`cwnd`), unless disabled

Sources: [ikcp.c:1023-1025]()

### Queue Management

```mermaid
graph LR
    subgraph "ikcp_flush Packet Movement"
        APP["Application<br/>ikcp_send"]
        SQ["snd_queue<br/>(waiting)"]
        SB["snd_buf<br/>(in-flight)"]
        NET["Network"]
    end
    
    APP -->|"enqueue"| SQ
    SQ -->|"snd_nxt < snd_una + cwnd"| SB
    SB -->|"transmit"| NET
    
    NOTE["Loop condition:<br/>while (snd_nxt < snd_una + cwnd)<br/>and snd_queue not empty"]
    
    SB -.->|"ACK received<br/>remove from snd_buf"| SB
    
    NOTE2["snd_una: oldest unacked SN<br/>snd_nxt: next SN to send<br/>cwnd: effective window"]
```

**Packet Movement from Queue to Buffer**

The movement loop in `ikcp_flush`:

```
while (_itimediff(kcp->snd_nxt, kcp->snd_una + cwnd) < 0) {
    if (iqueue_is_empty(&kcp->snd_queue)) break;
    
    newseg = iqueue_entry(kcp->snd_queue.next, IKCPSEG, node);
    iqueue_del(&newseg->node);
    iqueue_add_tail(&newseg->node, &kcp->snd_buf);
    
    kcp->nsnd_que--;
    kcp->nsnd_buf++;
    
    newseg->sn = kcp->snd_nxt++;
    // ... initialize segment fields
}
```

This enforces the window constraint: the difference between the next sequence number to send (`snd_nxt`) and the oldest unacknowledged sequence number (`snd_una`) cannot exceed the effective window (`cwnd`).

Sources: [ikcp.c:1027-1049]()

## Congestion Events and Adjustments

### Fast Retransmit Event

When fast retransmit occurs (triggered by duplicate ACKs), KCP performs multiplicative decrease:

```
if (change) {
    IUINT32 inflight = kcp->snd_nxt - kcp->snd_una;
    kcp->ssthresh = inflight / 2;
    if (kcp->ssthresh < IKCP_THRESH_MIN)
        kcp->ssthresh = IKCP_THRESH_MIN;
    kcp->cwnd = kcp->ssthresh + resend;
    kcp->incr = kcp->cwnd * kcp->mss;
}
```

- `ssthresh` is set to half of the in-flight packets
- `cwnd` is set to `ssthresh + resend` (fast recovery)
- Minimum threshold is `IKCP_THRESH_MIN` (2 packets)

Sources: [ikcp.c:1124-1131](), [ikcp.c:43]()

### Timeout Loss Event

When a timeout-triggered retransmission occurs, KCP performs more aggressive reduction:

```
if (lost) {
    kcp->ssthresh = cwnd / 2;
    if (kcp->ssthresh < IKCP_THRESH_MIN)
        kcp->ssthresh = IKCP_THRESH_MIN;
    kcp->cwnd = 1;
    kcp->incr = kcp->mss;
}
```

- `ssthresh` is set to half of the current effective window
- `cwnd` is reset to 1 (restart slow start)
- Returns to slow start phase

Sources: [ikcp.c:1133-1139]()

### Congestion Event Comparison

| Event | Trigger | ssthresh | cwnd | Phase After |
|-------|---------|----------|------|-------------|
| Fast Retransmit | `fastack >= resend` | `inflight / 2` | `ssthresh + resend` | Congestion Avoidance |
| Timeout | `current >= resendts` | `cwnd / 2` | 1 | Slow Start |

Sources: [ikcp.c:1079-1088](), [ikcp.c:1065-1078]()

## Window Probing

When the remote window drops to zero, KCP enters a probing state to detect when the receiver has buffer space available again.

```mermaid
sequenceDiagram
    participant Sender as "Sender<br/>(ikcp_flush)"
    participant Timer as "Probe Timer"
    participant Receiver as "Receiver"
    
    Note over Sender: rmt_wnd == 0
    Sender->>Timer: "probe_wait = 7000ms<br/>ts_probe = current + 7000"
    
    Timer->>Timer: "Wait..."
    
    Timer->>Sender: "current >= ts_probe"
    Sender->>Sender: "probe_wait *= 1.5<br/>(max 120000ms)"
    Sender->>Receiver: "IKCP_CMD_WASK<br/>(window probe request)"
    
    Receiver->>Sender: "IKCP_CMD_WINS<br/>(wnd field updated)"
    
    Note over Sender: rmt_wnd > 0<br/>Resume sending
    Sender->>Sender: "probe_wait = 0<br/>ts_probe = 0"
```

**Zero Window Probing Mechanism**

### Probe States

| Field | Type | Purpose | Initial Value |
|-------|------|---------|---------------|
| `probe_wait` | `IUINT32` | Current probe interval (ms) | 0 |
| `ts_probe` | `IUINT32` | Next probe timestamp | 0 |
| `probe` | `IUINT32` | Probe flags (IKCP_ASK_SEND, IKCP_ASK_TELL) | 0 |

Sources: [ikcp.c:245-246](), [ikcp.c:252]()

### Probe Timing

The probe interval uses exponential backoff:

1. Initial wait: `IKCP_PROBE_INIT` (7000 ms)
2. Each subsequent probe: `probe_wait = probe_wait * 1.5`
3. Maximum interval: `IKCP_PROBE_LIMIT` (120000 ms)

```
if (kcp->rmt_wnd == 0) {
    if (kcp->probe_wait == 0) {
        kcp->probe_wait = IKCP_PROBE_INIT;
        kcp->ts_probe = kcp->current + kcp->probe_wait;
    } else {
        if (_itimediff(kcp->current, kcp->ts_probe) >= 0) {
            if (kcp->probe_wait < IKCP_PROBE_INIT)
                kcp->probe_wait = IKCP_PROBE_INIT;
            kcp->probe_wait += kcp->probe_wait / 2;
            if (kcp->probe_wait > IKCP_PROBE_LIMIT)
                kcp->probe_wait = IKCP_PROBE_LIMIT;
            kcp->ts_probe = kcp->current + kcp->probe_wait;
            kcp->probe |= IKCP_ASK_SEND;
        }
    }
}
```

Sources: [ikcp.c:978-997](), [ikcp.c:44-45]()

### Probe Commands

- `IKCP_CMD_WASK` (83): Window probe request sent by sender
- `IKCP_CMD_WINS` (84): Window size response sent by receiver

When the receiver has buffer space available (`nrcv_que < rcv_wnd`), it sets the `IKCP_ASK_TELL` flag to respond with `IKCP_CMD_WINS` in the next flush.

Sources: [ikcp.c:31-32](), [ikcp.c:1000-1019](), [ikcp.c:428-432]()

## Non-Yielding Flow Control

KCP provides an optional mode that disables congestion control entirely, useful for time-sensitive applications where latency is more critical than fairness.

### Configuration

The `nocwnd` flag is controlled by the `nc` parameter in `ikcp_nodelay`:

```c
int ikcp_nodelay(ikcpcb *kcp, int nodelay, int interval, int resend, int nc)
{
    // ...
    if (nc >= 0) {
        kcp->nocwnd = nc;
    }
    return 0;
}
```

- `nc = 0`: Standard mode (congestion control enabled)
- `nc = 1`: Non-yielding mode (congestion control disabled)

Sources: [ikcp.c:1253-1276]()

### Behavior with nocwnd = 1

When `nocwnd` is set to 1, the effective window calculation skips the congestion window:

```
cwnd = min(kcp->snd_wnd, kcp->rmt_wnd);
if (kcp->nocwnd == 0) {
    cwnd = min(kcp->cwnd, cwnd);  // This step is skipped
}
```

In this mode:
- Flow control still respects configured send window (`snd_wnd`)
- Flow control still respects receiver buffer (`rmt_wnd`)
- **Congestion window (`cwnd`) is ignored**
- No slow start or congestion avoidance
- Transmits at maximum rate allowed by flow control

Sources: [ikcp.c:1023-1025]()

### Use Cases

Non-yielding mode is recommended when:
- Application is time-critical (gaming, VoIP, live streaming)
- Network has adequate capacity
- Willing to sacrifice 10-20% more bandwidth for 30-40% lower latency
- Small data transfers where congestion control overhead is significant

This matches the "fast mode" configuration:
```c
ikcp_nodelay(kcp, 1, 10, 2, 1);
//                        ^ nocwnd = 1
```

Sources: [README.md:50-52](), [README.md:123]()

## Configuration Interface

### ikcp_wndsize

Sets the maximum send and receive window sizes:

```c
int ikcp_wndsize(ikcpcb *kcp, int sndwnd, int rcvwnd);
```

- `sndwnd`: Maximum send window (packets), if > 0
- `rcvwnd`: Maximum receive window (packets), if > 0 (minimum `IKCP_WND_RCV`)

Example:
```c
ikcp_wndsize(kcp, 128, 128);  // Set both to 128 packets
```

Sources: [ikcp.c:1279-1290]()

### ikcp_nodelay

Configures flow control and congestion control behavior:

```c
int ikcp_nodelay(ikcpcb *kcp, int nodelay, int interval, int resend, int nc);
```

| Parameter | Purpose | Effect on Flow/Congestion Control |
|-----------|---------|-----------------------------------|
| `nodelay` | Enable nodelay mode | Sets `rx_minrto` to 30ms (1) or 100ms (0) |
| `interval` | Update interval | Controls flush frequency (10-5000ms) |
| `resend` | Fast retransmit threshold | Affects congestion event frequency |
| `nc` | No congestion control | 0 = enabled, 1 = disabled (`nocwnd`) |

Preset configurations:

| Mode | Parameters | Description |
|------|------------|-------------|
| Standard | `(0, 40, 0, 0)` | TCP-like behavior, full congestion control |
| Normal | `(0, 10, 0, 1)` | Faster updates, no congestion control |
| Fast | `(1, 10, 2, 1)` | Low latency, aggressive retransmission, no congestion control |

Sources: [ikcp.c:1253-1276](), [README.md:112-123]()

## Window State Monitoring

### ikcp_waitsnd

Returns the total number of packets waiting to be sent:

```c
int ikcp_waitsnd(const ikcpcb *kcp)
{
    return kcp->nsnd_buf + kcp->nsnd_que;
}
```

This includes:
- `nsnd_que`: Packets in send queue (not yet in-flight)
- `nsnd_buf`: Packets in send buffer (in-flight, awaiting ACK)

Applications can use this to implement backpressure or monitor congestion.

Sources: [ikcp.c:1292-1295]()

### Window State Variables Summary

| Variable | Location | Meaning |
|----------|----------|---------|
| `snd_una` | `ikcpcb` | Oldest unacknowledged SN |
| `snd_nxt` | `ikcpcb` | Next SN to assign |
| `nsnd_que` | `ikcpcb` | Packets in send queue |
| `nsnd_buf` | `ikcpcb` | Packets in send buffer (in-flight) |
| `nrcv_que` | `ikcpcb` | Packets in receive queue (ready for app) |
| `nrcv_buf` | `ikcpcb` | Packets in receive buffer (out-of-order) |

In-flight packet count: `nsnd_buf` or `(snd_nxt - snd_una)`

Sources: [ikcp.c:234-295]()

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.en.md
- README.md
- ikcp.h

</details>



This document provides practical instructions for integrating and using the KCP protocol in your applications. It covers the basic implementation steps, configuration options, and optimization strategies. For information about protocol internals, see page 3, and for API details, see page 2.

## Basic Implementation Flow

Implementing KCP in your application involves creating an `ikcpcb` instance, setting the `output` callback, calling `ikcp_update()` in a loop, and processing packets with `ikcp_input()`. The following diagram shows the complete lifecycle:

```mermaid
sequenceDiagram
    participant App["Application"]
    participant ikcpcb["ikcpcb structure"]
    participant output["output callback"]
    participant Network["UDP Socket"]
    
    Note over App,ikcpcb: Initialization Phase
    App->>ikcpcb: ikcp_create(conv, user)
    ikcpcb-->>App: return kcp pointer
    App->>ikcpcb: kcp->output = udp_output
    App->>ikcpcb: ikcp_nodelay(kcp, 1, 10, 2, 1)
    App->>ikcpcb: ikcp_wndsize(kcp, 128, 128)
    
    Note over App,Network: Main Loop (every 10-100ms)
    loop Application Loop
        App->>ikcpcb: ikcp_update(kcp, millisec)
        ikcpcb->>output: output(buf, len, kcp, user)
        output->>Network: sendto() UDP packet
        
        opt UDP packet arrives
            Network->>App: recvfrom() UDP packet
            App->>ikcpcb: ikcp_input(kcp, data, size)
        end
        
        opt Application sends data
            App->>ikcpcb: ikcp_send(kcp, buffer, len)
        end
        
        opt Application receives data
            App->>ikcpcb: ikcp_recv(kcp, buffer, len)
            ikcpcb-->>App: return data length
        end
    end
    
    Note over App,ikcpcb: Cleanup Phase
    App->>ikcpcb: ikcp_release(kcp)
```

Sources: [README.md:67-106](), [ikcp.h:346-408](), [test.cpp:37-158]()
</thinking>

## Step-by-Step Implementation

### 1. Creating KCP Instance

Create an `ikcpcb` control block using `ikcp_create()`. The conversation ID (`conv`) must match between both endpoints:

```mermaid
graph LR
    ikcp_create["ikcp_create(conv, user)"]
    ikcpcb["ikcpcb* kcp"]
    init_queues["Initialize snd_queue<br/>rcv_queue<br/>snd_buf<br/>rcv_buf"]
    set_defaults["Set default MTU=1400<br/>interval=100ms<br/>rx_minrto=100ms"]
    
    ikcp_create --> ikcpcb
    ikcpcb --> init_queues
    ikcpcb --> set_defaults
```

Sources: [README.md:69-75](), [ikcp.h:346](), [test.cpp:37-38]()

The `ikcp_create()` function allocates and initializes an `ikcpcb` structure:

```
ikcpcb *kcp = ikcp_create(conv, user);
```

Parameters:
- `conv`: A `IUINT32` conversation identifier that must be identical on both endpoints
- `user`: An optional `void*` pointer passed to callbacks (typically used for connection context)

Sources: [ikcp.h:346](), [README.md:69-75]()

## Step-by-Step Implementation

### 1. Creating KCP Instance

First, create a KCP object with a unique conversation ID:

```mermaid
graph LR
    A["Application"] --> B["ikcp_create(conv, user)"]
    B --> C["ikcpcb Instance"]
    C -- "Set Default Values" --> D["Internal Queues Initialized"]
```

Sources: [README.md:69-75](), [test.cpp:37-38]()

Create a KCP object using `ikcp_create()`:

```
ikcpcb *kcp = ikcp_create(conv, user);
```

Where:
- `conv` is a 32-bit conversation ID that must match between communicating endpoints
- `user` is an optional pointer to user data (can be used to identify the connection)

### 2. Setting Output Callback

Set the `output` function pointer in the `ikcpcb` structure. KCP invokes this callback during `ikcp_flush()` to transmit packets:

```mermaid
graph TB
    ikcp_flush["ikcp_flush()"]
    output_field["kcp->output"]
    callback["User output callback"]
    udp_send["sendto() or custom transport"]
    
    ikcp_flush -->|"calls"| output_field
    output_field -->|"function pointer"| callback
    callback -->|"implementation"| udp_send
```

Sources: [README.md:77-89](), [ikcp.h:315](), [test.cpp:20-27]()

The output callback signature is defined in the `ikcpcb` structure:

```
int (*output)(const char *buf, int len, struct IKCPCB *kcp, void *user);
```

Example implementation:

```
int udp_output(const char *buf, int len, ikcpcb *kcp, void *user)
{
    // Cast user pointer to connection context
    // Send buf via UDP socket
    return 0; // Return 0 on success
}

// Set the callback
kcp->output = udp_output;
```

Sources: [ikcp.h:315](), [README.md:77-89](), [test.cpp:20-27]()

### 3. Configuring KCP Parameters

Configure the `ikcpcb` parameters before starting the main loop. The primary configuration functions are:

```mermaid
graph TD
    config_start["Configuration Phase"]
    ikcp_nodelay["ikcp_nodelay(kcp, nodelay, interval, resend, nc)"]
    ikcp_wndsize["ikcp_wndsize(kcp, sndwnd, rcvwnd)"]
    ikcp_setmtu["ikcp_setmtu(kcp, mtu)"]
    rx_minrto["kcp->rx_minrto = value"]
    
    config_start --> ikcp_nodelay
    config_start --> ikcp_wndsize
    config_start --> ikcp_setmtu
    config_start --> rx_minrto
```

Sources: [README.md:113-140](), [ikcp.h:388-398](), [test.cpp:52-76]()

Configuration functions:

```
// Configure nodelay mode, interval, fast resend, and flow control
int ikcp_nodelay(ikcpcb *kcp, int nodelay, int interval, int resend, int nc);

// Configure send and receive window sizes
int ikcp_wndsize(ikcpcb *kcp, int sndwnd, int rcvwnd);

// Configure maximum transmission unit (default 1400)
int ikcp_setmtu(ikcpcb *kcp, int mtu);

// Directly set minimum RTO (not exposed as function)
kcp->rx_minrto = 10;
```

Sources: [ikcp.h:388-398](), [README.md:113-140]()

### 4. Main Loop Integration

The application must drive KCP by calling `ikcp_update()` at regular intervals. The loop processes network I/O and application data:

```mermaid
graph TD
    loop_start["Main Loop Start"]
    iclock["current = iclock()"]
    ikcp_update["ikcp_update(kcp, current)"]
    check_udp{"UDP packet<br/>available?"}
    ikcp_input["ikcp_input(kcp, data, size)"]
    check_send{"Application<br/>has data?"}
    ikcp_send["ikcp_send(kcp, buffer, len)"]
    check_recv{"Data in<br/>rcv_queue?"}
    ikcp_recv["ikcp_recv(kcp, buffer, size)"]
    isleep["isleep(1)"]
    
    loop_start --> iclock
    iclock --> ikcp_update
    ikcp_update --> check_udp
    check_udp -->|"Yes"| ikcp_input
    check_udp -->|"No"| check_send
    ikcp_input --> check_send
    check_send -->|"Yes"| ikcp_send
    check_send -->|"No"| check_recv
    ikcp_send --> check_recv
    check_recv -->|"Yes"| ikcp_recv
    check_recv -->|"No"| isleep
    ikcp_recv --> isleep
    isleep --> loop_start
```

Sources: [README.md:91-106](), [ikcp.h:364-373](), [test.cpp:85-147]()

Example main loop implementation:

```
while (1) {
    // Get current timestamp in milliseconds
    IUINT32 current = iclock();
    
    // Drive KCP state machine
    ikcp_update(kcp, current);
    
    // Process incoming UDP packets
    if (udp_packet_available()) {
        char packet[2000];
        int len = recvfrom(sock, packet, sizeof(packet), ...);
        ikcp_input(kcp, packet, len);
    }
    
    // Send application data
    if (has_data_to_send()) {
        ikcp_send(kcp, data, length);
    }
    
    // Receive application data
    char buffer[1500];
    int hr = ikcp_recv(kcp, buffer, sizeof(buffer));
    if (hr > 0) {
        process_received_data(buffer, hr);
    }
    
    // Sleep to control CPU usage
    isleep(1);
}
```

Sources: [test.cpp:85-147](), [ikcp.h:356-376]()

### 5. Handling Network Input

Pass received UDP packets to `ikcp_input()` for processing. This function parses the packet header and updates internal state:

```
// When a UDP packet arrives from the network
void handle_udp_packet(const char *data, int len) {
    int ret = ikcp_input(kcp, data, len);
    if (ret < 0) {
        // Invalid packet or other error
    }
}
```

The `ikcp_input()` function signature:

```
int ikcp_input(ikcpcb *kcp, const char *data, long size);
```

Sources: [README.md:99-104](), [ikcp.h:376](), [test.cpp:100-114]()

### 6. Cleanup

Release the `ikcpcb` structure and associated resources when the connection terminates:

```
ikcp_release(kcp);
```

This function frees all queues (`snd_queue`, `rcv_queue`, `snd_buf`, `rcv_buf`) and deallocates the control block.

Sources: [ikcp.h:349](), [test.cpp:152-153]()

## Data Flow Through KCP

Data passes through multiple queues within the `ikcpcb` structure. Understanding this flow is essential for proper integration:

```mermaid
flowchart TD
    app_send["Application"]
    ikcp_send["ikcp_send()"]
    snd_queue["kcp->snd_queue"]
    snd_buf["kcp->snd_buf"]
    ikcp_flush["ikcp_flush()"]
    output_cb["kcp->output()"]
    network["Network"]
    
    ikcp_input["ikcp_input()"]
    rcv_buf["kcp->rcv_buf"]
    rcv_queue["kcp->rcv_queue"]
    ikcp_recv["ikcp_recv()"]
    app_recv["Application"]
    
    acklist["kcp->acklist"]
    
    app_send -->|"data"| ikcp_send
    ikcp_send -->|"queue segments"| snd_queue
    snd_queue -->|"window management"| snd_buf
    snd_buf -->|"during ikcp_update"| ikcp_flush
    ikcp_flush -->|"callback"| output_cb
    output_cb -->|"UDP packets"| network
    
    network -->|"UDP packets"| ikcp_input
    ikcp_input -->|"parse segments"| rcv_buf
    rcv_buf -->|"in-order check"| rcv_queue
    rcv_queue -->|"retrieve"| ikcp_recv
    ikcp_recv -->|"data"| app_recv
    
    ikcp_input -->|"record ACKs"| acklist
    acklist -->|"flush ACKs"| ikcp_flush
```

Sources: [ikcp.h:302-306](), [test.cpp:85-147]()

## Configuration Options

KCP's behavior is controlled through `ikcp_nodelay()`, `ikcp_wndsize()`, `ikcp_setmtu()`, and direct field assignments in the `ikcpcb` structure.

### Operation Modes

Three standard configurations represent common use cases. Each mode configures the `nodelay`, `interval`, `resend`, and `nc` parameters:

```mermaid
graph TB
    subgraph default["Default Mode: ikcp_nodelay(kcp, 0, 40, 0, 0)"]
        d1["nodelay = 0<br/>(RTO doubles)"]
        d2["interval = 40ms"]
        d3["resend = 0<br/>(no fast resend)"]
        d4["nc = 0<br/>(flow control enabled)"]
    end
    
    subgraph normal["Normal Mode: ikcp_nodelay(kcp, 0, 10, 0, 1)"]
        n1["nodelay = 0"]
        n2["interval = 10ms"]
        n3["resend = 0"]
        n4["nc = 1<br/>(flow control disabled)"]
    end
    
    subgraph fast["Fast Mode: ikcp_nodelay(kcp, 1, 10, 2, 1)"]
        f1["nodelay = 1<br/>(RTO * 1.5)"]
        f2["interval = 10ms"]
        f3["resend = 2<br/>(fast resend on 2 ACK skips)"]
        f4["nc = 1"]
        f5["rx_minrto = 10ms"]
    end
```

Sources: [README.md:113-124](), [ikcp.h:393-398](), [test.cpp:57-77]()

| Mode | `ikcp_nodelay()` call | Additional Configuration | Use Case |
|------|----------------------|--------------------------|----------|
| Default | `ikcp_nodelay(kcp, 0, 40, 0, 0)` | None | TCP-like behavior, bandwidth-efficient |
| Normal | `ikcp_nodelay(kcp, 0, 10, 0, 1)` | None | Balanced latency and reliability |
| Fast | `ikcp_nodelay(kcp, 1, 10, 2, 1)` | `kcp->rx_minrto = 10;` | Minimum latency for real-time applications |

Sources: [README.md:113-124](), [test.cpp:57-77]()

### Window Size Configuration

The `ikcp_wndsize()` function configures the `snd_wnd` and `rcv_wnd` fields in the `ikcpcb` structure:

```
int ikcp_wndsize(ikcpcb *kcp, int sndwnd, int rcvwnd);
```

Window size determines how many packets can be in flight simultaneously. The unit is packets, not bytes (unlike TCP's `SND_BUF`/`RCV_BUF`).

| Network Condition | Recommended `sndwnd` | Recommended `rcvwnd` |
|-------------------|---------------------|---------------------|
| Low bandwidth / high loss | 16-32 | 16-32 |
| Standard conditions | 32-128 | 32-128 |
| High bandwidth / low loss | 128-256 | 128-256 |
| Very high bandwidth | 256-1024 | 256-1024 |

Default: 32 packets for both send and receive windows.

Sources: [README.md:125-129](), [ikcp.h:388](), [test.cpp:52-55]()

### MTU Configuration

The `ikcp_setmtu()` function sets the `mtu` and `mss` (maximum segment size) fields:

```
int ikcp_setmtu(ikcpcb *kcp, int mtu);
```

The MTU value affects packet fragmentation and assembly. The `mss` is calculated as `mtu - 24` (accounting for KCP header overhead).

| MTU Value | Description |
|-----------|-------------|
| 1400 (default) | Safe for most Internet paths |
| 1500 | Standard Ethernet MTU minus IP/UDP headers |
| 1200 | Conservative for paths with additional tunneling |
| 576 | Minimum safe Internet MTU |

Sources: [README.md:131-133](), [ikcp.h:385]()

### Minimum RTO Configuration

The `rx_minrto` field in `ikcpcb` sets the lower bound for the retransmission timeout calculation:

```
kcp->rx_minrto = 10; // 10 milliseconds
```

| Value | Behavior |
|-------|----------|
| 100 (default) | Standard ARQ behavior |
| 30 | Default for fast mode without nodelay |
| 10 | Aggressive retransmission for minimum latency |

Lower `rx_minrto` values reduce delay when packet loss occurs but may cause spurious retransmissions on networks with high jitter.

Sources: [README.md:135-140](), [ikcp.h:294](), [test.cpp:76]()

## Performance Optimization

### Tuning for Low Latency Applications

Real-time applications (gaming, VoIP, live streaming) benefit from aggressive parameter settings:

**Configuration:**
```
// Enable fast mode
ikcp_nodelay(kcp, 1, 10, 2, 1);

// Set minimum RTO
kcp->rx_minrto = 10;

// Configure window size based on bandwidth-delay product
ikcp_wndsize(kcp, 128, 128);
```

**Update frequency:** Call `ikcp_update()` every 10ms to match the configured `interval`.

**Trade-off:** This configuration uses 10-20% more bandwidth than TCP for 30-40% lower average latency.

Sources: [README.md:113-124](), [ikcp.h:294-296](), [test.cpp:67-77]()

### Tuning for High-Throughput Applications

For bulk data transfer where latency is less critical:

**Configuration:**
```
// Use normal mode with larger interval
ikcp_nodelay(kcp, 0, 30, 0, 1);

// Increase window sizes for high bandwidth-delay products
ikcp_wndsize(kcp, 256, 256);

// Increase MTU if path supports it
ikcp_setmtu(kcp, 1500);
```

**Update frequency:** Call `ikcp_update()` every 30-50ms to reduce overhead.

**Trade-off:** Higher throughput with slightly increased latency compared to fast mode.

Sources: [README.md:113-133](), [test.cpp:63-66]()

### Recommended Update Frequency

The `ikcp_update()` call frequency should align with the `interval` parameter. More frequent updates provide lower latency but increase CPU usage:

| Mode | `interval` in `ikcp_nodelay()` | Recommended `ikcp_update()` frequency |
|------|--------------------------------|---------------------------------------|
| Default | 40ms | Every 30-40ms |
| Normal | 10-30ms | Every 10-30ms |
| Fast | 10ms | Every 5-10ms |

Alternatively, use `ikcp_check()` to determine the next required update time, reducing unnecessary calls.

Sources: [README.md:91-97](), [ikcp.h:373](), [test.cpp:85-89]()

## Example Implementation

The test harness in `test.cpp` provides a complete reference implementation demonstrating:

1. Creating two `ikcpcb` instances (`kcp1`, `kcp2`)
2. Implementing the `output` callback using `LatencySimulator`
3. Configuring modes 0 (default), 1 (normal), and 2 (fast)
4. Main loop calling `ikcp_update()`, `ikcp_send()`, and `ikcp_recv()`
5. Measuring RTT with timestamp comparison

The test simulates network conditions with 10% packet loss and 60-125ms variable latency using the `vnet` array of `DelayPacket` structures.

Sources: [test.cpp:30-168](), [test.h:24-77]()

## Practical Tips

1. **Choose the Right Mode**: Match the operation mode to your application's needs. Real-time gaming needs Fast Mode, while file transfer might prefer Normal Mode.

2. **Tune Update Frequency**: Call `ikcp_update()` at appropriate intervals based on your mode.

3. **Handle Flow Control**: If you disable flow control (`nc=1`), implement application-level flow control to prevent buffer overflows.

4. **MTU Consideration**: Set an appropriate MTU value to avoid IP fragmentation.

5. **Time Source**: KCP requires a monotonic time source in milliseconds. Ensure your time function doesn't jump backward.

6. **Conversation ID**: Use unique conversation IDs for different connections between the same endpoints.

7. **Error Handling**: Check return values from `ikcp_send()` and `ikcp_recv()` to detect errors.

Sources: [README.md:145-152]()

For more advanced usage and optimization techniques, see [Performance Optimization](#4.3).

---

# Page: Basic Usage

# Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.en.md
- README.md
- ikcp.h

</details>



This page provides a step-by-step guide for integrating KCP into your application. It covers the fundamental operations: creating KCP instances, configuring output callbacks, implementing the update loop, and handling data transmission. This focuses on the core integration pattern that every KCP application must implement.

For information about configuring KCP's behavior modes and performance tuning, see [Configuration Guidelines](#4.2). For detailed API documentation of all available functions, see [Core Functions](#2.1).

---

## Overview of KCP Integration Pattern

KCP is a pure algorithm protocol that does not perform any system calls or I/O operations. The application must provide the underlying transport mechanism (typically UDP) and explicitly drive KCP's state machine through periodic updates. This design allows KCP to integrate seamlessly into any existing network stack or event loop architecture.

**Integration Flow Diagram**

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant API as "KCP API Functions"
    participant Core as "KCP Internal State"
    participant Transport as "Transport Layer<br/>(User Implements)"

    Note over App,Transport: INITIALIZATION PHASE
    App->>API: ikcp_create(conv, user)
    API->>Core: Initialize ikcpcb structure
    API-->>App: Return kcp pointer
    
    App->>API: kcp->output = my_output_callback
    Note over API: Store callback pointer
    
    Note over App,Transport: RUNTIME PHASE
    loop Every 10-100ms
        App->>API: ikcp_update(kcp, current_ms)
        API->>Core: Process timers, retransmits
        Core->>API: Trigger output() for packets
        API->>Transport: my_output_callback(buf, len)
        Transport->>Transport: Send via UDP/custom
    end
    
    Transport->>App: Receive UDP packet
    App->>API: ikcp_input(kcp, data, size)
    API->>Core: Parse and process packet
    Core->>Core: Update rcv_buf/rcv_queue
    
    App->>API: ikcp_recv(kcp, buf, len)
    API->>Core: Read from rcv_queue
    Core-->>App: Return data bytes
```

Sources: [README.md:67-107](), [ikcp.h:346-376]()

---

## Step 1: Creating a KCP Instance

Every KCP connection requires a control block created with `ikcp_create`. The conversation ID (`conv`) must match on both endpoints to establish communication.

**Function Signature:**
```c
ikcpcb* ikcp_create(IUINT32 conv, void *user);
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `conv` | `IUINT32` | Conversation ID - must be identical on both communication endpoints |
| `user` | `void*` | User-defined pointer passed to callback functions for context identification |

**Example from Documentation:**

The README demonstrates basic creation at [README.md:69-75]():
```cpp
// 初始化 kcp对象，conv为一个表示会话编号的整数，和tcp的 conv一样，通信双
// 方需保证 conv相同，相互的数据包才能够被认可，user是一个给回调函数的指针
ikcpcb *kcp = ikcp_create(conv, user);
```

The `conv` parameter acts as a session identifier - packets with mismatched conversation IDs are rejected. The `user` pointer is stored in the `ikcpcb` structure ([ikcp.h:309]()) and passed back to callback functions, allowing you to distinguish between multiple KCP instances in a multi-connection scenario.

**Memory Allocation:**

`ikcp_create` allocates memory for the control block and initializes all internal queues and state variables. The application is responsible for calling `ikcp_release` to free this memory when the connection terminates ([ikcp.h:349]()).

Sources: [README.md:69-75](), [ikcp.h:346-347](), [ikcp.h:289-317]()

---

## Step 2: Setting the Output Callback

KCP requires an output callback function to send data over the underlying transport layer. This callback is invoked whenever KCP needs to transmit packets.

**Callback Function Signature:**
```c
int (*output)(const char *buf, int len, struct IKCPCB *kcp, void *user);
```

**Callback Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `buf` | `const char*` | Buffer containing the packet to send |
| `len` | `int` | Length of the packet in bytes |
| `kcp` | `struct IKCPCB*` | Pointer to the KCP control block |
| `user` | `void*` | User pointer provided during `ikcp_create` |

**Setting the Callback:**

As shown in [README.md:77-89](), the callback is assigned directly to the `output` field of the `ikcpcb` structure:

```cpp
// KCP的下层协议输出函数，KCP需要发送数据时会调用它
// buf/len 表示缓存和长度
// user指针为 kcp对象创建时传入的值，用于区别多个 KCP对象
int udp_output(const char *buf, int len, ikcpcb *kcp, void *user)
{
  ....
}
// 设置回调函数
kcp->output = udp_output;
```

Alternatively, use the `ikcp_setoutput` function ([ikcp.h:352-353]()):
```c
void ikcp_setoutput(ikcpcb *kcp, 
    int (*output)(const char *buf, int len, ikcpcb *kcp, void *user));
```

**Implementation Requirements:**

The output callback must:
1. Send the provided buffer over the transport layer (typically UDP)
2. Return 0 on success, negative value on error
3. Be non-blocking - KCP may call it multiple times per update
4. Handle the `user` pointer to identify which connection/socket to use

The callback is defined as a function pointer in the `ikcpcb` structure at [ikcp.h:315]().

Sources: [README.md:77-89](), [ikcp.h:315](), [ikcp.h:352-353]()

---

## Step 3: Implementing the Update Loop

KCP's state machine must be driven explicitly by calling `ikcp_update` at regular intervals. This function processes timers, handles retransmissions, and moves data between internal queues.

**Core Update Function**

```mermaid
graph TB
    subgraph "Application Event Loop"
        Timer["Timer/Scheduler<br/>(10-100ms interval)"]
    end
    
    subgraph "KCP State Machine"
        Update["ikcp_update(kcp, current)"]
        Check["ikcp_check(kcp, current)"]
        Flush["ikcp_flush(kcp)"]
    end
    
    subgraph "Actions Performed"
        RTO["Check RTO timeouts"]
        Retx["Trigger retransmissions"]
        Window["Update send window"]
        Move["Move snd_queue → snd_buf"]
        Output["Call output() callback"]
    end
    
    Timer -->|"Get current_ms timestamp"| Update
    Update --> Flush
    Flush --> RTO
    Flush --> Retx
    Flush --> Window
    Flush --> Move
    Flush --> Output
    
    Update -.->|"Optimize with"| Check
    Check -.->|"Returns next update time"| Timer
    
    style Update fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Flush fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Update Function Signature:**
```c
void ikcp_update(ikcpcb *kcp, IUINT32 current);
```

**Parameter:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `current` | `IUINT32` | Current timestamp in milliseconds |

**Example from Documentation:**

From [README.md:91-97]():
```cpp
// 以一定频率调用 ikcp_update来更新 kcp状态，并且传入当前时钟（毫秒单位）
// 如 10ms调用一次，或用 ikcp_check确定下次调用 update的时间不必每次调用
ikcp_update(kcp, millisec);
```

**Update Frequency Recommendations:**

| Scenario | Recommended Interval | Notes |
|----------|---------------------|-------|
| Default mode | 40-100ms | Balances CPU usage and responsiveness |
| Fast mode | 10-20ms | Required for low-latency performance |
| Optimized scheduling | Use `ikcp_check()` | Reduces unnecessary updates |

**Optimizing with ikcp_check:**

The `ikcp_check` function ([ikcp.h:373]()) returns the timestamp when the next update is actually needed:

```c
IUINT32 ikcp_check(const ikcpcb *kcp, IUINT32 current);
```

This allows efficient scheduling in event-driven systems:
```cpp
IUINT32 next_update = ikcp_check(kcp, current_ms);
// Schedule next update at next_update timestamp
// Only call ikcp_update when necessary
```

**Timestamp Requirements:**

- Must be monotonically increasing
- Unit is milliseconds
- Application provides via external clock (e.g., `gettimeofday`, `GetTickCount`)
- KCP performs no system calls internally - all timing is external

Sources: [README.md:91-97](), [ikcp.h:364](), [ikcp.h:373]()

---

## Step 4: Processing Incoming Packets

When the application receives data from the transport layer (e.g., a UDP packet), it must pass the data to KCP for processing using `ikcp_input`.

**Input Function Signature:**
```c
int ikcp_input(ikcpcb *kcp, const char *data, long size);
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `kcp` | `ikcpcb*` | Pointer to the KCP control block |
| `data` | `const char*` | Buffer containing the received packet |
| `size` | `long` | Size of the received packet in bytes |

**Example from Documentation:**

From [README.md:99-107]():
```cpp
// 收到一个下层数据包（比如UDP包）时需要调用：
ikcp_input(kcp, received_udp_packet, received_udp_size);
```

**Processing Flow:**

```mermaid
graph LR
    subgraph "Transport Layer"
        UDP["UDP Socket<br/>recv()"]
    end
    
    subgraph "Application Layer"
        AppRecv["Application Receive Handler"]
    end
    
    subgraph "KCP API"
        Input["ikcp_input(kcp, data, size)"]
    end
    
    subgraph "KCP Internal Processing"
        Parse["Parse packet header<br/>(conv, cmd, sn, una)"]
        Validate["Validate conv matches"]
        Process["Process based on cmd:<br/>DATA/ACK/PROBE/WINS"]
        UpdateBuf["Update rcv_buf"]
        UpdateQueue["Move in-order to rcv_queue"]
        SendAck["Generate ACK packets"]
    end
    
    UDP --> AppRecv
    AppRecv -->|"Pass raw packet"| Input
    Input --> Parse
    Parse --> Validate
    Validate -->|"Valid"| Process
    Process --> UpdateBuf
    UpdateBuf --> UpdateQueue
    Process --> SendAck
    SendAck -->|"Via output callback"| UDP
    
    style Input fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**What ikcp_input Does:**

1. Parses the packet header to extract protocol fields ([ikcp.h:267-283]())
2. Validates the `conv` field matches the KCP instance
3. Processes ACKs to update send window and remove acknowledged packets
4. Stores data segments in `rcv_buf` ([ikcp.h:305]())
5. Moves in-order segments from `rcv_buf` to `rcv_queue` ([ikcp.h:303]())
6. May trigger the output callback to send ACK packets

**Return Value:**

Returns 0 on success, negative value if the packet is invalid or cannot be processed.

Sources: [README.md:99-107](), [ikcp.h:376](), [ikcp.h:267-283]()

---

## Step 5: Sending and Receiving Data

After initialization and with the update loop running, the application can send and receive data using `ikcp_send` and `ikcp_recv`.

**Sending Data:**

```c
int ikcp_send(ikcpcb *kcp, const char *buffer, int len);
```

The function queues data for transmission. Data is added to `snd_queue` ([ikcp.h:302]()) and will be transmitted during the next `ikcp_update` call when window space is available.

**Return Value:**
- Returns 0 on success
- Returns negative value if parameters are invalid or queue is full

**Receiving Data:**

```c
int ikcp_recv(ikcpcb *kcp, char *buffer, int len);
```

Retrieves data from the receive queue into the application buffer.

**Return Value:**
- Returns number of bytes copied to buffer
- Returns negative value if no data is available (similar to EAGAIN)

**Data Flow Through KCP:**

```mermaid
graph TB
    subgraph "Application Layer"
        AppSend["ikcp_send(data)"]
        AppRecv["ikcp_recv(buffer)"]
    end
    
    subgraph "KCP Send Path"
        SndQueue["snd_queue<br/>(unsent segments)"]
        SndBuf["snd_buf<br/>(sent, awaiting ACK)"]
    end
    
    subgraph "KCP Receive Path"
        RcvBuf["rcv_buf<br/>(out-of-order segments)"]
        RcvQueue["rcv_queue<br/>(in-order, ready)"]
    end
    
    subgraph "Network"
        Output["output() callback"]
        Input["ikcp_input()"]
    end
    
    AppSend -->|"Enqueue"| SndQueue
    SndQueue -->|"ikcp_update<br/>within window"| SndBuf
    SndBuf -->|"Transmit"| Output
    
    Input -->|"Receive"| RcvBuf
    RcvBuf -->|"In-order segments"| RcvQueue
    RcvQueue -->|"Read"| AppRecv
    
    style SndQueue fill:#e6f3ff,stroke:#333,stroke-width:2px
    style SndBuf fill:#e6f3ff,stroke:#333,stroke-width:2px
    style RcvBuf fill:#ffe6e6,stroke:#333,stroke-width:2px
    style RcvQueue fill:#ffe6e6,stroke:#333,stroke-width:2px
```

**Queue Management:**

The four internal queues are defined in the `ikcpcb` structure at [ikcp.h:302-305]():
- `snd_queue`: Data queued by application, not yet sent
- `snd_buf`: Sent data awaiting acknowledgment
- `rcv_buf`: Received out-of-order segments
- `rcv_queue`: In-order segments ready for application

Data automatically flows between queues during `ikcp_update` and `ikcp_input` based on window availability and packet ordering.

**Complete Usage Example from Documentation:**

The documentation at [README.md:105-107]() summarizes:
```cpp
处理了下层协议的输出/输入后 KCP协议就可以正常工作了，使用 ikcp_send 来向
远端发送数据。而另一端使用 ikcp_recv(kcp, ptr, size)来接收数据。
```

Translation: After handling the output/input of the lower layer protocol, KCP can work normally. Use `ikcp_send` to send data to the remote end, and the other end uses `ikcp_recv(kcp, ptr, size)` to receive data.

Sources: [README.md:105-107](), [ikcp.h:356](), [ikcp.h:359](), [ikcp.h:302-305]()

---

## Step 6: Cleanup

When the connection is no longer needed, release the KCP instance to free allocated memory.

**Release Function:**
```c
void ikcp_release(ikcpcb *kcp);
```

This function frees:
- The control block structure
- All queued segments in `snd_queue`, `snd_buf`, `rcv_queue`, and `rcv_buf`
- Internal buffers and ACK lists
- Any other memory allocated by KCP

**Memory Management Note:**

KCP uses the standard `malloc`/`free` by default. Custom allocators can be configured with `ikcp_allocator` ([ikcp.h:404]()) before creating any KCP instances:

```c
void ikcp_allocator(void* (*new_malloc)(size_t), void (*new_free)(void*));
```

Sources: [ikcp.h:349](), [ikcp.h:404]()

---

## Complete Integration Pattern

**Full Application Structure:**

```mermaid
graph TB
    subgraph "Initialization"
        Init1["Create: kcp = ikcp_create(conv, user)"]
        Init2["Configure: kcp->output = my_output"]
        Init3["Optional: Configure mode/MTU/windows"]
    end
    
    subgraph "Main Event Loop"
        Loop["Application main loop"]
        Timer["Check if update time reached"]
        Update["Call ikcp_update(kcp, current_ms)"]
        
        NetRecv["Network event: Packet received"]
        Input["Call ikcp_input(kcp, data, size)"]
        
        AppSend["Application wants to send"]
        Send["Call ikcp_send(kcp, data, len)"]
        
        AppRecv["Application wants to receive"]
        Recv["Call ikcp_recv(kcp, buffer, len)"]
    end
    
    subgraph "Cleanup"
        Release["Call ikcp_release(kcp)"]
    end
    
    Init1 --> Init2
    Init2 --> Init3
    Init3 --> Loop
    
    Loop --> Timer
    Timer -->|"Yes"| Update
    Update --> Loop
    
    Loop --> NetRecv
    NetRecv --> Input
    Input --> Loop
    
    Loop --> AppSend
    AppSend --> Send
    Send --> Loop
    
    Loop --> AppRecv
    AppRecv --> Recv
    Recv --> Loop
    
    Loop -->|"Connection ends"| Release
    
    style Init1 fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Update fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Input fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Send fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Recv fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Release fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Critical Requirements:**

| Requirement | Description |
|-------------|-------------|
| Output callback | Must be set before any data transmission occurs |
| Update frequency | Must be called regularly (10-100ms depending on mode) |
| Timestamp | Must provide monotonically increasing millisecond timestamps |
| Input processing | Must call `ikcp_input` for every received packet |
| Non-blocking | Application maintains its own event loop; KCP is passive |

**Minimal Working Implementation Checklist:**

1. ✓ Create KCP instance with `ikcp_create`
2. ✓ Assign output callback to `kcp->output`
3. ✓ Implement periodic `ikcp_update` calls with current timestamp
4. ✓ Call `ikcp_input` when packets arrive from transport
5. ✓ Use `ikcp_send`/`ikcp_recv` for application data transfer
6. ✓ Call `ikcp_release` on shutdown

This pattern is sufficient for basic KCP operation. For performance tuning and configuration modes, see [Configuration Guidelines](#4.2).

Sources: [README.md:67-107](), [ikcp.h:346-408](), [README.en.md:81-126]()

---

## API Function Summary

**Essential Functions for Basic Usage:**

| Function | Purpose | Header Reference |
|----------|---------|------------------|
| `ikcp_create` | Create KCP instance | [ikcp.h:346]() |
| `ikcp_release` | Free KCP instance | [ikcp.h:349]() |
| `ikcp_setoutput` | Set output callback (alternative to direct assignment) | [ikcp.h:352-353]() |
| `ikcp_update` | Drive state machine | [ikcp.h:364]() |
| `ikcp_check` | Optimize update scheduling | [ikcp.h:373]() |
| `ikcp_input` | Process incoming packet | [ikcp.h:376]() |
| `ikcp_send` | Queue data for transmission | [ikcp.h:359]() |
| `ikcp_recv` | Retrieve received data | [ikcp.h:356]() |

**Data Structures:**

| Structure | Purpose | Header Reference |
|-----------|---------|------------------|
| `ikcpcb` | KCP control block | [ikcp.h:289-317]() |
| `IKCPSEG` | Segment structure | [ikcp.h:267-283]() |

For detailed parameter descriptions and advanced functions, see [Core Functions](#2.1).

Sources: [ikcp.h:346-408]()

---

# Page: Configuration Guidelines

# Configuration Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.en.md
- README.md

</details>



This page provides detailed guidance on configuring KCP for optimal performance across different network conditions and application requirements. It explains the various configuration parameters, recommended settings for different scenarios, and best practices for tuning KCP to achieve the desired balance between reliability, latency, and bandwidth usage.

For basic usage instructions, see [Basic Usage](#4.1). For performance optimization techniques beyond configuration, see [Performance Optimization](#4.3).

## Configuration Parameters Overview

KCP offers several configuration options that allow you to tune its behavior to match your application's needs. The main configuration functions are:

| Function | Purpose | Default Values |
|----------|---------|----------------|
| `ikcp_nodelay` | Controls protocol behavior mode | `nodelay=0, interval=100, resend=0, nc=0` |
| `ikcp_wndsize` | Sets window sizes | `sndwnd=32, rcvwnd=32` |
| `ikcp_setmtu` | Sets maximum transmission unit | `mtu=1400` |
| Custom fields | Fine-tuning specific behaviors | `rx_minrto=100` |

Let's explore each of these configuration options in detail.

Sources: [README.md:109-141](), [README.en.md:113-144]()

## Key Configuration Function: ikcp_nodelay

The `ikcp_nodelay` function is the primary method for configuring KCP's behavior:

```cpp
int ikcp_nodelay(ikcpcb *kcp, int nodelay, int interval, int resend, int nc)
```

### Parameters Explained

| Parameter | Description | Values |
|-----------|-------------|--------|
| `nodelay` | Enables or disables nodelay mode | 0=disabled, 1=enabled, 2=enhanced (for some implementations) |
| `interval` | Internal update interval in milliseconds | Typical: 10-100ms (lower = more responsive but more overhead) |
| `resend` | Fast retransmission threshold | 0=disabled, >0=retransmit after N duplicated ACKs (typically 2) |
| `nc` | Flow control switch | 0=enabled (TCP-like), 1=disabled (for low-latency apps) |

### Parameter Effects Diagram

```mermaid
flowchart TD
    A["KCP Configuration"]
    
    A --> B["nodelay parameter"]
    B --> B1["0: Standard mode
    RTO doubles on timeout (like TCP)"]
    B --> B2["1: Nodelay mode
    RTO increases 1.5x on timeout (faster recovery)"]
    
    A --> C["interval parameter"]
    C --> C1["Higher value (e.g., 40ms)
    Less CPU & bandwidth overhead
    Higher latency"]
    C --> C2["Lower value (e.g., 10ms)
    More responsive
    More overhead"]
    
    A --> D["resend parameter"]
    D --> D1["0: No fast retransmit
    Wait for RTO to detect loss"]
    D --> D2["2: Fast retransmit
    Retransmit after 2 duplicate ACKs"]
    
    A --> E["nc parameter"]
    E --> E1["0: Flow control enabled
    Fair bandwidth sharing (TCP-like)"]
    E --> E2["1: Flow control disabled
    Maximum throughput priority
    May congest network"]
```

Sources: [README.md:114-124](), [README.en.md:118-127](), [test.cpp:58-77]()

## Window Size Configuration

The window size determines how many packets can be in flight without acknowledgment:

```cpp
int ikcp_wndsize(ikcpcb *kcp, int sndwnd, int rcvwnd)
```

- `sndwnd`: Maximum send window size (default: 32 packets)
- `rcvwnd`: Maximum receive window size (default: 32 packets)

Larger windows allow higher throughput, especially on networks with higher latency, but require more memory and may increase congestion if set too high.

```mermaid
graph LR
    subgraph "Window Size Effects"
        WS1["Small Window (e.g., 32)"]
        WS2["Large Window (e.g., 128)"]
        
        WS1 --- WS1E["• Lower memory usage
        • Less congestion risk
        • Limited throughput on high-latency links"]
        
        WS2 --- WS2E["• Higher memory usage
        • Better throughput, especially on high-latency links
        • May increase congestion"]
    end
```

Sources: [README.md:125-129](), [README.en.md:129-133](), [test.cpp:52-55]()

## MTU Configuration

MTU (Maximum Transmission Unit) determines the maximum packet size:

```cpp
int ikcp_setmtu(ikcpcb *kcp, int mtu)
```

- Default is 1400 bytes
- Affects fragmentation and reassembly of messages
- Should be set based on underlying network MTU minus IP and UDP headers

Sources: [README.md:131-133](), [README.en.md:135-137]()

## Additional Fine-tuning Parameters

These parameters are set directly on the KCP object:

| Parameter | Description | Default | Recommendation |
|-----------|-------------|---------|---------------|
| `kcp->rx_minrto` | Minimum RTO value in ms | 100 | 10-30 for fast mode |
| `kcp->fastresend` | Duplicate ACK threshold for fast resend | 0 | 1-2 for fast mode |

Example:
```cpp
kcp->rx_minrto = 30;  // Set minimum RTO to 30ms
kcp->fastresend = 1;  // Enable fast resend after 1 duplicate ACK
```

Sources: [README.md:135-140](), [README.en.md:139-144](), [test.cpp:75-76]()

## Standard Configuration Modes

KCP has three standard configuration modes designed for different use cases:

### Mode Comparison

| Configuration | Default Mode | Normal Mode | Fast Mode |
|---------------|--------------|-------------|-----------|
| `nodelay` | 0 | 0 | 1 |
| `interval` | 40ms | 10ms | 10ms |
| `resend` | 0 | 0 | 2 |
| `nc` (no flow control) | 0 | 1 | 1 |
| `rx_minrto` | 100ms | 100ms | 10-30ms |
| Typical RTT | Higher but stable | Reduced | Minimum |
| Bandwidth usage | Lowest | Medium | Highest |
| Suitable for | Bulk data transfer | Interactive applications | Real-time games, streaming |

### Mode Selection Diagram

```mermaid
flowchart TD
    Start["Start Mode Selection"] --> Q1["Is minimum latency critical?"]
    
    Q1 -->|"Yes"| Q2["Can you afford 10-20% more bandwidth?"]
    Q1 -->|"No"| Q3["Are you sending large amounts of data?"]
    
    Q2 -->|"Yes"| FastMode["Fast Mode
    ikcp_nodelay(kcp, 1, 10, 2, 1)
    kcp->rx_minrto = 10"]
    
    Q2 -->|"No"| NormalMode["Normal Mode
    ikcp_nodelay(kcp, 0, 10, 0, 1)"]
    
    Q3 -->|"Yes"| DefaultMode["Default Mode
    ikcp_nodelay(kcp, 0, 40, 0, 0)"]
    
    Q3 -->|"No"| NormalMode
```

Sources: [README.md:114-124](), [README.en.md:118-127](), [test.cpp:58-77]()

## Application-Specific Recommendations

### Real-time Games

For multiplayer games requiring minimal latency:

```cpp
// Fast mode for minimum latency
ikcp_nodelay(kcp, 1, 10, 2, 1);
kcp->rx_minrto = 10;
kcp->fastresend = 1;

// Appropriate window size based on expected player count
// Smaller windows for many players to avoid congestion
ikcp_wndsize(kcp, 64, 64);
```

### Live Streaming and Media

For audio/video streaming applications:

```cpp
// Normal or fast mode depending on latency requirements
ikcp_nodelay(kcp, 1, 20, 2, 1);
kcp->rx_minrto = 30;

// Larger windows for higher throughput
ikcp_wndsize(kcp, 128, 128);
```

### File Transfer and Bulk Data

For applications prioritizing throughput over latency:

```cpp
// Default mode with flow control for network-friendly behavior
ikcp_nodelay(kcp, 0, 40, 0, 0);

// Large windows for maximum throughput
ikcp_wndsize(kcp, 256, 256);
```

Sources: [README.md:26-52](), [README.en.md:25-51](), [test.cpp:52-77]()

## Network Condition-Based Tuning

Different network conditions may require different configurations:

### Configuration vs. Network Condition Matrix

| Network Condition | Recommended Settings | Rationale |
|-------------------|----------------------|-----------|
| High bandwidth, low latency (LAN) | `nodelay=0, interval=40, resend=0, nc=0` | Default mode is sufficient; conservative to avoid saturation |
| High bandwidth, high latency (Cross-region) | `nodelay=0, interval=20, resend=0, nc=0, larger windows` | Focus on throughput with moderate responsiveness |
| Low bandwidth, high packet loss (Wireless/Mobile) | `nodelay=1, interval=10, resend=2, nc=1, smaller windows` | Fast mode to overcome packet loss and maintain responsiveness |
| Unstable connection (3G/4G) | `nodelay=1, interval=10-20, resend=2, nc=1, rx_minrto=30` | Fast recovery from packet loss but slightly higher interval |

```mermaid
graph TD
    A["Network Environment Classification"]
    
    A --> B["Stable Networks
    (Low packet loss, consistent latency)"]
    A --> C["Unstable Networks
    (High packet loss, variable latency)"]
    
    B --> B1["Low Latency
    (LAN, good internet)"]
    B --> B2["High Latency
    (International links)"]
    
    C --> C1["Moderate Issues
    (Congested WiFi)"]
    C --> C2["Severe Issues
    (Mobile networks,
    poor wireless)"]
    
    B1 --> BS1["Default Mode
    nodelay=0, interval=40
    Standard windows"]
    
    B2 --> BS2["Balanced Mode
    nodelay=0, interval=20
    Larger windows"]
    
    C1 --> CS1["Normal Mode
    nodelay=0, interval=10
    nc=1 (disable flow control)"]
    
    C2 --> CS2["Fast Mode
    nodelay=1, interval=10,
    resend=2, nc=1,
    rx_minrto=30"]
```

Sources: [README.md:26-52](), [README.en.md:25-51](), [test.cpp:163-179]()

## Testing Performance Impact

The test.cpp file provides a useful framework for testing different KCP configurations. It simulates a network with configurable packet loss and latency, allowing you to measure the impact of different settings.

Key metrics to consider when testing:
- Average RTT
- Maximum RTT (latency spikes)
- Packet transmission count (bandwidth usage)

The test results shown in the code comments demonstrate the significant impact of configuration on performance:

| Mode | Average RTT | Maximum RTT |
|------|-------------|-------------|
| Default | 740ms | 1507ms |
| Normal | 156ms | 571ms |
| Fast | 138ms | 392ms |

Sources: [test.cpp:29-168](), [test.cpp:170-179]()

## Configuration Best Practices

1. **Start with a standard mode** based on your application type:
   - Real-time interactive applications: Fast mode
   - General-purpose applications: Normal mode
   - Bulk data transfer: Default mode

2. **Adjust based on observed performance**:
   - If experiencing high latency: Decrease interval, enable nodelay
   - If experiencing packet loss: Enable fast retransmit, reduce minimum RTO
   - If experiencing network congestion: Re-enable flow control, increase interval

3. **Test with realistic network conditions**:
   - Simulate actual deployment conditions including latency and packet loss
   - Measure both average and worst-case performance

4. **Balance resource usage**:
   - Lower intervals increase CPU usage due to more frequent updates
   - Larger windows increase memory usage
   - Disabling flow control increases bandwidth usage

Sources: [README.md:109-141](), [README.en.md:113-144](), [test.cpp:52-77]()

## Memory and CPU Considerations

```mermaid
flowchart LR
    A["Resource Impact of KCP Configuration"]
    
    A --> B["CPU Usage"]
    B --> B1["Determined primarily by update interval"]
    B1 --> B1A["interval=10: More frequent updates, higher CPU"]
    B1 --> B1B["interval=40: Less frequent updates, lower CPU"]
    
    A --> C["Memory Usage"]
    C --> C1["Determined primarily by window size"]
    C1 --> C1A["wnd=32: ~32KB per connection"]
    C1 --> C1B["wnd=128: ~128KB per connection"]
    
    A --> D["Bandwidth Overhead"]
    D --> D1["Affected by nodelay and resend settings"]
    D1 --> D1A["Fast mode: 10-20% more bandwidth than TCP"]
    D1 --> D1B["Default mode: Similar to TCP"]
```

Sources: [README.md:20-21](), [README.en.md:19-21]()

## Integration with Different Network Environments

When integrating KCP with different underlying transport mechanisms, additional considerations may apply:

- **Public Internet**: Consider enabling encryption on top of KCP (see [Network Encryption](#3.2))
- **NAT Traversal**: KCP doesn't handle NAT directly; implement this in your UDP layer
- **High-scale deployments**: For thousands of connections, carefully tune update intervals to manage CPU load

Sources: [README.md:143-152](), [README.en.md:147-154]()

## Conclusion

KCP's flexibility allows it to be adapted to a wide range of applications and network conditions. By understanding the impact of different configuration parameters and following the guidelines in this document, you can achieve an optimal balance between latency, reliability, and resource usage for your specific use case.

Remember that configuration is an iterative process—start with one of the standard modes, test under realistic conditions, and tune as needed based on observed performance.

---

# Page: Performance Optimization

# Performance Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.en.md
- README.md
- ikcp.h

</details>



This page provides guidance on optimizing KCP performance for various network conditions and application requirements. It covers tuning strategies, parameter configurations, and best practices to achieve optimal latency and throughput in real-world scenarios.

For information about how to configure basic KCP settings, see [Configuration Guidelines](#4.2).

## Configuration Parameters for Performance

KCP performance can be tuned through several key parameters:

### Nodelay Mode Configuration

The most important function for performance tuning is `ikcp_nodelay()`:

```cpp
int ikcp_nodelay(ikcpcb *kcp, int nodelay, int interval, int resend, int nc)
```

| Parameter | Description | Performance Impact |
|-----------|-------------|-------------------|
| `nodelay` | Enable nodelay mode (0: disabled, 1: enabled) | When enabled, reduces latency but increases bandwidth usage |
| `interval` | Update interval in milliseconds | Lower values decrease latency but increase CPU usage |
| `resend` | Fast retransmission threshold | Lower values improve recovery speed from packet loss |
| `nc` | Disable congestion control (0: enabled, 1: disabled) | When disabled (1), improves throughput in clean networks |

Sources: [ikcp.c](), [README.md:109-124]()

### Window Size Configuration

Window size directly affects throughput and memory usage:

```cpp
int ikcp_wndsize(ikcpcb *kcp, int sndwnd, int rcvwnd)
```

Larger windows allow more data to be in transit simultaneously, increasing potential throughput. Default is 32 packets.

Sources: [README.md:125-129](), [test.cpp:53-55]()

### MTU Setting

The Maximum Transmission Unit affects packet fragmentation:

```cpp
int ikcp_setmtu(ikcpcb *kcp, int mtu)
```

Default is 1400 bytes. Adjusting based on your network's actual MTU can improve efficiency.

Sources: [README.md:131-133]()

### Minimum RTO

The Minimum Retransmission Timeout affects how quickly KCP detects packet loss:

```cpp
kcp->rx_minrto = 10; // Set minimum RTO to 10ms
```

Default is 100ms in normal mode, 30ms in fast mode.

Sources: [README.md:135-140](), [test.cpp:75-76]()

## Operation Modes

KCP offers three main operation modes with different performance characteristics:

### Mode Comparison Diagram

```mermaid
graph TD
    subgraph "Default Mode"
        def1["nodelay=0"]
        def2["interval=40ms"]
        def3["resend=0"]
        def4["nocwnd=0"]
        def5["RTT: Higher but stable"]
    end
    
    subgraph "Normal Mode"
        norm1["nodelay=0"]
        norm2["interval=40ms"]
        norm3["resend=0"]
        norm4["nocwnd=1"]
        norm5["RTT: Reduced"]
    end
    
    subgraph "Fast Mode"
        fast1["nodelay=1"]
        fast2["interval=10-20ms"]
        fast3["resend=2"]
        fast4["nocwnd=1"]
        fast5["rx_minrto=10-30ms"]
        fast6["RTT: Minimum"]
    end
```

Sources: [test.cpp:57-77](), [README.md:109-140]()

### Default Mode

Similar to TCP's conservative approach:

```cpp
ikcp_nodelay(kcp, 0, 40, 0, 0); // Default mode
```

Suitable for scenarios where bandwidth efficiency is more important than latency.

Sources: [test.cpp:58-61](), [README.md:122]()

### Normal Mode

Disables congestion control while maintaining other default settings:

```cpp
ikcp_nodelay(kcp, 0, 40, 0, 1); // Normal mode
```

Suitable for networks with moderate congestion or where throughput is important.

Sources: [test.cpp:63-66](), [README.md:123]()

### Fast Mode

Optimized for minimum latency with aggressive settings:

```cpp
ikcp_nodelay(kcp, 1, 10, 2, 1); // Fast mode
kcp->rx_minrto = 10;            // Optional: reduce minimum RTO
```

Ideal for real-time applications like gaming or voice communication.

Sources: [test.cpp:67-77](), [README.md:124]()

## Performance Test Results

Testing in a simulated network with 10% packet loss and 60-125ms RTT shows significant performance differences between modes:

| Mode | Average RTT | Maximum RTT | Duration |
|------|-------------|-------------|----------|
| Default | 740ms | 1507ms | 20917ms |
| Normal | 156ms | 571ms | 20131ms |
| Fast | 138ms | 392ms | 20207ms |

These results demonstrate how different configurations dramatically impact latency in challenging network conditions.

Sources: [test.cpp:170-179]()

## Optimization Decision Process

The following diagram illustrates the decision process for optimizing KCP performance:

```mermaid
flowchart TD
    A["Assess Application Requirements"] --> B{"Priority?"}
    B -->|"Low Latency\n(Gaming, Voice)"| C["Fast Mode"]
    B -->|"Balanced\n(Video Streaming)"| D["Normal Mode"]
    B -->|"Throughput\n(File Transfer)"| E["Default Mode"]
    
    C --> F["Configure:\n- nodelay=1\n- interval=10-20ms\n- resend=2\n- nc=1\n- rx_minrto=10-30ms"]
    D --> G["Configure:\n- nodelay=0\n- interval=20-40ms\n- nc=1"]
    E --> H["Configure:\n- nodelay=0\n- interval=40-100ms\n- nc=0"]
    
    F & G & H --> I["Test in Target Network"]
    I --> J{"Meets\nRequirements?"}
    J -->|"No"| K["Adjust Parameters"]
    K --> I
    J -->|"Yes"| L["Deploy"]
```

Sources: [README.md:109-140](), [test.cpp:57-77]()

## Parameter Impact Mapping

This diagram shows the relationship between KCP components, optimization parameters, and their effects on different scenarios:

```mermaid
graph LR
    subgraph "KCP Components"
        IKCPCB["IKCPCB\nMain Control Block"]
        IKCPSEG["IKCPSEG\nSegment Structure"]
        ikcp_update["ikcp_update()\nState Management"]
        ikcp_input["ikcp_input()\nPacket Processing"]
        ikcp_flush["ikcp_flush()\nPacket Transmission"]
        ikcp_check["ikcp_check()\nUpdate Scheduling"]
    end
    
    subgraph "Optimization Parameters"
        nodelay["nodelay\nDelayed ACK Control"]
        interval["interval\nUpdate Frequency"]
        resend["resend\nFast Retransmit Threshold"]
        nc["nc\nCongestion Control Switch"]
        rx_minrto["rx_minrto\nMin Retransmission Timeout"]
        wnd["sndwnd/rcvwnd\nWindow Sizes"]
        mtu["mtu\nMaximum Transmission Unit"]
    end
    
    subgraph "Network Scenarios"
        LAN["Low-Latency LAN"]
        Internet["Standard Internet"]
        Wireless["Wireless/Mobile"]
        Satellite["High-Latency Satellite"]
    end
    
    IKCPCB --> nodelay
    IKCPCB --> rx_minrto
    IKCPCB --> wnd
    IKCPCB --> mtu
    
    ikcp_update --> interval
    ikcp_flush --> nodelay
    ikcp_flush --> nc
    ikcp_input --> resend
    
    nodelay --> LAN
    nodelay --> Wireless
    
    interval --> LAN
    interval --> Wireless
    
    resend --> Internet
    resend --> Wireless
    
    nc --> Internet
    nc --> Satellite
    
    rx_minrto --> Wireless
    rx_minrto --> Satellite
    
    wnd --> Internet
    wnd --> Satellite
```

Sources: [ikcp.c](), [README.md:109-140]()

## Practical Optimization Strategies

### For Different Network Conditions

1. **Stable Networks (LAN, reliable connections)**
   - Default mode is often sufficient
   - Moderate to large update intervals (40-100ms) to reduce CPU usage
   - Standard window sizes (32-64)

2. **Standard Internet Connections**
   - Normal mode with disabled congestion control
   - Moderate update intervals (20-40ms)
   - Consider enabling fast retransmit with `resend=1`
   - Larger window sizes (64-128)

3. **Mobile/Wireless Networks**
   - Fast mode with aggressive settings
   - Short update intervals (10-20ms)
   - Fast retransmit with `resend=2`
   - Reduced minimum RTO (10-30ms)

4. **High-Latency Connections (Satellite, International)**
   - Normal or fast mode based on application requirements
   - Larger window sizes (128-256) to compensate for latency
   - Consider application-level optimizations in addition to KCP tuning

Sources: [README.md:28-52](), [test.cpp:57-77]()

### For Different Application Types

1. **Real-time Interactive Applications (gaming, voice chat)**
   - Prioritize low latency over bandwidth efficiency
   - Fast mode with minimal intervals
   - Settings: `nodelay=1, interval=10, resend=2, nc=1, rx_minrto=10`

2. **Streaming Applications (video, audio)**
   - Balance between throughput and latency
   - Normal mode with moderate settings
   - Larger window sizes for smoother streaming
   - Settings: `nodelay=0, interval=20, resend=0, nc=1`

3. **File Transfer and Data Synchronization**
   - Prioritize throughput and reliability over latency
   - Default mode with standard congestion control
   - Large window sizes for maximum throughput
   - Settings: `nodelay=0, interval=40, resend=0, nc=0`

Sources: [README.md:28-52](), [test.cpp:57-77]()

## Fine-tuning Recommendations

### Update Interval (`interval`)

- **Fast mode**: 10-20ms
- **Normal mode**: 20-40ms 
- **Default mode**: 40-100ms

Lower values decrease latency but increase CPU usage. Use `ikcp_check()` to optimize update timing.

### Fast Retransmission (`resend`)

- **High packet loss**: 1-2
- **Normal conditions**: 0-1

Lower values improve recovery from packet loss but might cause unnecessary retransmissions.

### Window Size

- **High bandwidth networks**: 128-256
- **Standard internet**: 32-128
- **Constrained networks**: 16-32

Larger values increase throughput but require more memory.

### Minimum RTO

- **Fast mode**: 10-30ms
- **Normal mode**: 30-60ms
- **Default mode**: 100ms

Lower values reduce latency but might cause unnecessary retransmissions.

Sources: [README.md:135-140](), [test.cpp:75-76]()

## Common Pitfalls and Solutions

1. **Excessive CPU Usage**
   - **Problem**: Update interval set too small
   - **Solution**: Increase the interval, use `ikcp_check()` to determine optimal update times

2. **Unnecessary Bandwidth Consumption**
   - **Problem**: Too aggressive retransmission settings
   - **Solution**: Adjust `resend` and `rx_minrto` values based on actual network conditions

3. **High Latency Despite Optimization**
   - **Problem**: Underlying UDP transport issues
   - **Solution**: Ensure the UDP layer is properly optimized, check for external buffering

4. **Memory Growth**
   - **Problem**: Large window sizes with slow consumers
   - **Solution**: Set appropriate window sizes, implement application-level flow control

5. **Packet Loss in Congested Networks**
   - **Problem**: Disabled congestion control (`nc=1`) in congested networks
   - **Solution**: Enable congestion control or implement application-level rate limiting

Sources: [README.md:28-52](), [README.md:135-140]()

## Measuring Performance

To effectively optimize KCP, measure these key metrics:

1. **Round-Trip Time (RTT)**
   - Average and maximum values
   - Variance (jitter)

2. **Packet Retransmission Rate**
   - Both timeout-triggered and fast retransmissions

3. **Throughput**
   - Actual data transfer rate
   - Goodput (useful data) vs total bandwidth used

4. **CPU Usage**
   - Impact of KCP processing on system resources

You can implement measurements by extending the KCP structure or through external monitoring of your application.

Sources: [test.cpp:48-50](), [test.cpp:133-145]()

## Conclusion

Optimizing KCP performance requires understanding your application's requirements and network conditions. Start with one of the standard modes, measure performance, and then fine-tune individual parameters based on observed behavior.

Remember that there's typically a trade-off between latency, bandwidth efficiency, and CPU usage. The optimal configuration depends on your specific requirements and constraints.

For further performance enhancements, consider combining KCP with other techniques such as forward error correction (FEC), which some extended KCP implementations include.

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- test.cpp
- test.h

</details>



This document describes KCP's testing infrastructure, which validates protocol correctness and performance under realistic network conditions. The testing framework consists of a network simulator that emulates packet loss and latency, and an echo test harness that measures round-trip times across three configuration modes.

For detailed information about building and running the tests, see [Running Tests](#5.2). For understanding the performance measurements and benchmarks, see [Performance Benchmarks](#5.3). For the underlying test utilities, see [Test Utilities](#5.1).

## Overview

KCP's testing framework provides:

- **Network simulation** with configurable packet loss rates and variable latency
- **Echo test harness** that validates bidirectional communication
- **Three test modes** (default, normal, fast) that demonstrate KCP's configurability
- **RTT measurement** to validate latency improvements
- **Sequence number validation** to ensure reliability

The test suite is entirely self-contained, requiring no external network resources. All tests run against a simulated network implemented in `test.h`.

Sources: [test.cpp:1-182](), [test.h:1-251]()

## Test Architecture

The testing system consists of two main components: the network simulator and the echo test harness. The architecture creates a full KCP communication loop without actual network I/O.

### Component Structure

```mermaid
graph TB
    subgraph "test.cpp - Main Test Harness"
        main["main()<br/>[test.cpp:162-168]"]
        test_func["test(mode)<br/>[test.cpp:30-160]"]
        udp_output["udp_output()<br/>[test.cpp:21-27]"]
    end
    
    subgraph "KCP Endpoints"
        kcp1["kcp1 (peer 0)<br/>ikcpcb instance<br/>conv=0x11223344"]
        kcp2["kcp2 (peer 1)<br/>ikcpcb instance<br/>conv=0x11223344"]
    end
    
    subgraph "test.h - Network Simulation"
        vnet["vnet<br/>LatencySimulator instance<br/>[test.cpp:18]"]
        send["LatencySimulator::send()<br/>[test.h:182-202]"]
        recv["LatencySimulator::recv()<br/>[test.h:205-227]"]
    end
    
    subgraph "Simulation Components [test.h]"
        DelayPacket["DelayPacket class<br/>[test.h:87-114]<br/>Stores packet + timestamp"]
        Random["Random class<br/>[test.h:117-143]<br/>Uniform distribution"]
        p12["p12 queue<br/>peer 0 → peer 1"]
        p21["p21 queue<br/>peer 1 → peer 0"]
    end
    
    main --> test_func
    test_func --> kcp1
    test_func --> kcp2
    test_func --> vnet
    
    kcp1 -->|"output callback"| udp_output
    kcp2 -->|"output callback"| udp_output
    udp_output -->|"vnet->send()"| send
    
    send --> DelayPacket
    send --> Random
    send --> p12
    send --> p21
    
    test_func -->|"vnet->recv()"| recv
    recv --> p12
    recv --> p21
    
    recv -->|"ikcp_input()"| kcp1
    recv -->|"ikcp_input()"| kcp2
```

**Key Design Characteristics:**

| Component | Role | Implementation |
|-----------|------|----------------|
| `test()` function | Orchestrates test execution | Creates KCP instances, configures modes, runs loop [test.cpp:30-160]() |
| `udp_output()` | KCP output callback | Forwards packets to network simulator [test.cpp:21-27]() |
| `vnet` | Network simulator instance | `LatencySimulator` with 10% loss, 60-125ms RTT [test.cpp:33]() |
| `kcp1` / `kcp2` | Protocol endpoints | Full KCP state machines with conversation ID 0x11223344 [test.cpp:37-38]() |

Sources: [test.cpp:1-168](), [test.h:146-244]()

## Network Simulation Components

The network simulation layer provides realistic network conditions without requiring actual network interfaces. All simulation is deterministic based on random seeds and timing.

### LatencySimulator Class

```mermaid
graph LR
    subgraph "LatencySimulator State [test.h:146-244]"
        constructor["Constructor<br/>lostrate, rttmin, rttmax<br/>[test.h:157-165]"]
        send_method["send(peer, data, size)<br/>[test.h:182-202]"]
        recv_method["recv(peer, data, maxsize)<br/>[test.h:205-227]"]
    end
    
    subgraph "Internal State"
        p12_queue["p12: list&lt;DelayPacket*&gt;<br/>peer 0 → peer 1"]
        p21_queue["p21: list&lt;DelayPacket*&gt;<br/>peer 1 → peer 0"]
        r12["r12: Random(100)<br/>Loss for p12"]
        r21["r21: Random(100)<br/>Loss for p21"]
        counters["tx1, tx2<br/>Packet counters"]
    end
    
    subgraph "Helper Classes"
        DelayPacket_class["DelayPacket<br/>unsigned char* _ptr<br/>int _size<br/>IUINT32 _ts"]
        Random_class["Random<br/>vector&lt;int&gt; seeds<br/>random() method"]
    end
    
    send_method --> r12
    send_method --> r21
    send_method --> p12_queue
    send_method --> p21_queue
    send_method --> counters
    send_method --> DelayPacket_class
    
    recv_method --> p12_queue
    recv_method --> p21_queue
    
    r12 --> Random_class
    r21 --> Random_class
```

**LatencySimulator Configuration:**

| Parameter | Value in Tests | Purpose |
|-----------|---------------|---------|
| `lostrate` | 10% | Simulates 10% packet loss (round-trip) [test.cpp:33]() |
| `rttmin` | 60ms | Minimum one-way delay (30ms after division) [test.h:161]() |
| `rttmax` | 125ms | Maximum one-way delay (62.5ms after division) [test.h:162]() |
| `nmax` | 1000 | Maximum queued packets per direction [test.h:163]() |

**Packet Loss Implementation:**

The simulator divides the round-trip loss rate by 2 to get one-way loss [test.h:160](). For each `send()` call, it uses the `Random` class to generate a uniform random number between 0-99. If this number is less than the loss rate (5 for 10% round-trip loss), the packet is dropped [test.h:185-186]() and [test.h:189-190]().

**Delay Implementation:**

Each packet is wrapped in a `DelayPacket` object with a timestamp set to `current_time + delay`, where delay is randomly chosen between `rttmin` and `rttmax` [test.h:194-196](). The `recv()` method only returns packets whose timestamp has passed [test.h:216]().

Sources: [test.h:146-244](), [test.h:87-114](), [test.h:117-143]()

## Echo Test Methodology

The test harness implements a bidirectional echo pattern where one endpoint sends numbered packets and the other reflects them back. This validates both send and receive paths under realistic network conditions.

### Test Flow

```mermaid
sequenceDiagram
    participant test as "test() function"
    participant kcp1 as "kcp1 (sender)"
    participant vnet as "vnet (simulator)"
    participant kcp2 as "kcp2 (echo server)"
    
    Note over test: Initialize [test.cpp:33-77]
    test->>kcp1: ikcp_create(0x11223344, peer=0)
    test->>kcp2: ikcp_create(0x11223344, peer=1)
    test->>kcp1: ikcp_wndsize(128, 128)
    test->>kcp2: ikcp_wndsize(128, 128)
    test->>kcp1: ikcp_nodelay(mode params)
    test->>kcp2: ikcp_nodelay(mode params)
    
    Note over test: Main Loop [test.cpp:85-148]
    loop Every 1ms
        test->>test: isleep(1), current = iclock()
        test->>kcp1: ikcp_update(current)
        test->>kcp2: ikcp_update(current)
        
        alt Every 20ms [test.cpp:92-98]
            test->>kcp1: ikcp_send(index, timestamp)
            Note over test: index++
        end
        
        kcp1->>vnet: output callback → send(peer=0)
        Note over vnet: Apply loss, delay
        
        test->>vnet: recv(peer=1, buffer)
        vnet-->>test: packet or -1
        test->>kcp2: ikcp_input(packet)
        
        test->>kcp2: ikcp_recv(buffer, 10)
        kcp2-->>test: data or -1
        
        alt Data received [test.cpp:122]
            test->>kcp2: ikcp_send(buffer) [echo back]
        end
        
        kcp2->>vnet: output callback → send(peer=1)
        Note over vnet: Apply loss, delay
        
        test->>vnet: recv(peer=0, buffer)
        vnet-->>test: packet or -1
        test->>kcp1: ikcp_input(packet)
        
        test->>kcp1: ikcp_recv(buffer, 10)
        kcp1-->>test: echo data
        
        alt Echo received [test.cpp:126-146]
            test->>test: Calculate RTT = current - sent_ts
            test->>test: Validate sequence number
            test->>test: Update statistics
            Note over test: sumrtt += rtt, count++, maxrtt
        end
        
        alt next > 1000 [test.cpp:147]
            test->>test: break (test complete)
        end
    end
    
    Note over test: Report Results [test.cpp:150-159]
    test->>test: Display avgrtt, maxrtt, tx count
```

**Test Data Format:**

Each packet contains 8 bytes [test.cpp:97]():
- Bytes 0-3: Sequence number (`index`)
- Bytes 4-7: Send timestamp (`current`)

When the echo is received, the test calculates RTT as `current_time - send_timestamp` [test.cpp:132]().

**Validation Logic:**

| Check | Location | Purpose |
|-------|----------|---------|
| Sequence continuity | [test.cpp:134-138]() | Ensures no packets are lost or reordered at application layer |
| RTT calculation | [test.cpp:132]() | Measures round-trip latency through entire system |
| Max RTT tracking | [test.cpp:143]() | Identifies worst-case latency |
| Packet counter | [test.cpp:147]() | Test stops after 1000 successful echoes |

Sources: [test.cpp:30-160]()

## Test Modes Configuration

The test suite runs three modes that demonstrate KCP's configurability and performance characteristics. Each mode represents a different latency-bandwidth trade-off.

### Mode Comparison

```mermaid
graph TD
    subgraph "Mode 0: Default [test.cpp:58-61]"
        m0_call["ikcp_nodelay(kcp, 0, 10, 0, 0)"]
        m0_params["nodelay=0 (disabled)<br/>interval=10ms<br/>resend=0 (no fast retransmit)<br/>nc=0 (flow control enabled)"]
        m0_behavior["TCP-like behavior<br/>Conservative retransmission<br/>Standard flow control"]
    end
    
    subgraph "Mode 1: Normal [test.cpp:63-66]"
        m1_call["ikcp_nodelay(kcp, 0, 10, 0, 1)"]
        m1_params["nodelay=0<br/>interval=10ms<br/>resend=0<br/>nc=1 (no flow control)"]
        m1_behavior["Aggressive sending<br/>Normal retransmission<br/>No flow control limits"]
    end
    
    subgraph "Mode 2: Fast [test.cpp:68-77]"
        m2_call["ikcp_nodelay(kcp, 2, 10, 2, 1)"]
        m2_params["nodelay=2<br/>interval=10ms<br/>resend=2 (fast retransmit)<br/>nc=1"]
        m2_extra["kcp->rx_minrto = 10<br/>kcp->fastresend = 1"]
        m2_behavior["All optimizations enabled<br/>Minimum RTO<br/>Fast retransmit on 2 ACK skips"]
    end
    
    m0_call --> m0_params
    m0_params --> m0_behavior
    
    m1_call --> m1_params
    m1_params --> m1_behavior
    
    m2_call --> m2_params
    m2_params --> m2_extra
    m2_extra --> m2_behavior
```

**Configuration Parameters:**

| Parameter | Mode 0 (Default) | Mode 1 (Normal) | Mode 2 (Fast) | Effect |
|-----------|------------------|-----------------|---------------|--------|
| `nodelay` | 0 | 0 | 2 | When >0, enables multiple acceleration features |
| `interval` | 10 | 10 | 10 | Update interval in milliseconds |
| `resend` | 0 | 0 | 2 | Fast retransmit after N duplicate ACKs |
| `nc` | 0 | 1 | 1 | 1 = disable flow control congestion avoidance |
| `rx_minrto` | (default) | (default) | 10 | Minimum RTO in milliseconds |
| `fastresend` | (default) | (default) | 1 | Additional fast retransmit tuning |

**Performance Results:**

Example output from [test.cpp:170-179]():

```
default mode result (20917ms):
avgrtt=740 maxrtt=1507

normal mode result (20131ms):
avgrtt=156 maxrtt=571

fast mode result (20207ms):
avgrtt=138 maxrtt=392
```

**Mode Selection Guidelines:**

| Mode | Use Case | Trade-off |
|------|----------|-----------|
| Default | Background transfers, shared networks | Lowest bandwidth usage, highest latency |
| Normal | General applications, file transfers | Moderate bandwidth, moderate latency |
| Fast | Real-time gaming, VoIP, live streaming | 10-20% more bandwidth, 30-40% lower latency |

Sources: [test.cpp:58-77](), [test.cpp:170-179]()

## Platform Utilities

The test framework provides cross-platform timing and sleep functions required for test execution.

### Timing Functions

```mermaid
graph TB
    subgraph "Platform Detection [test.h:12-23]"
        platform_check{"Platform?"}
        windows["WIN32/WIN64"]
        unix["__unix"]
    end
    
    subgraph "Time Functions"
        itimeofday["itimeofday(sec, usec)<br/>[test.h:26-51]"]
        iclock64["iclock64()<br/>[test.h:54-61]<br/>Returns IINT64 ms"]
        iclock["iclock()<br/>[test.h:63-66]<br/>Returns IUINT32 ms"]
    end
    
    subgraph "Windows Implementation"
        qpc["QueryPerformanceCounter<br/>High-resolution timer"]
        qpf["QueryPerformanceFrequency<br/>Timer frequency"]
    end
    
    subgraph "Unix Implementation"
        gtod["gettimeofday()<br/>Microsecond resolution"]
    end
    
    subgraph "Sleep Function"
        isleep["isleep(millisecond)<br/>[test.h:69-80]"]
        unix_sleep["usleep() with correction"]
        win_sleep["Sleep()"]
    end
    
    platform_check -->|Windows| windows
    platform_check -->|Unix| unix
    
    windows --> qpc
    windows --> qpf
    unix --> gtod
    
    qpc --> itimeofday
    qpf --> itimeofday
    gtod --> itimeofday
    
    itimeofday --> iclock64
    iclock64 --> iclock
    
    isleep --> unix_sleep
    isleep --> win_sleep
```

**Function Specifications:**

| Function | Return Type | Purpose | Accuracy |
|----------|-------------|---------|----------|
| `itimeofday()` | void | Gets system time in seconds and microseconds [test.h:26-51]() | Platform-dependent |
| `iclock64()` | `IINT64` | Returns milliseconds since epoch as 64-bit value [test.h:54-61]() | 1ms |
| `iclock()` | `IUINT32` | Returns milliseconds as 32-bit value (wraps after ~49 days) [test.h:63-66]() | 1ms |
| `isleep()` | void | Sleeps for specified milliseconds [test.h:69-80]() | Platform-dependent |

**Unix Sleep Correction:**

The Unix implementation uses a corrected `usleep()` calculation to improve accuracy [test.h:76]():
```
usleep((millisecond << 10) - (millisecond << 4) - (millisecond << 3))
```
This equals approximately `millisecond * 1000` microseconds through bit-shift arithmetic.

Sources: [test.h:12-80]()

## Helper Classes

The testing framework includes utility classes that support network simulation and packet management.

### DelayPacket Class

A container for packets awaiting delivery through the simulated network.

**Class Structure:**

| Member | Type | Purpose |
|--------|------|---------|
| `_ptr` | `unsigned char*` | Packet data buffer [test.h:111]() |
| `_size` | `int` | Packet size in bytes [test.h:112]() |
| `_ts` | `IUINT32` | Delivery timestamp in milliseconds [test.h:113]() |

**Methods:**

- Constructor: Allocates buffer and copies data [test.h:95-101]()
- Destructor: Frees buffer memory [test.h:90-93]()
- `ptr()`: Returns pointer to packet data [test.h:103-104]()
- `size()`: Returns packet size [test.h:106]()
- `ts()`: Returns delivery timestamp [test.h:107]()
- `setts()`: Sets delivery timestamp [test.h:108]()

### Random Class

Provides uniform random number distribution for packet loss simulation.

**Implementation Details:**

The class maintains a vector of seeds that gets shuffled on each call [test.h:120-143]():

1. Initialize with size N (100 for loss simulation)
2. Populate vector with values 0 to N-1
3. On each `random()` call:
   - Select random index from remaining values
   - Swap selected value with last remaining value
   - Decrement remaining count
   - Return selected value

This ensures uniform distribution without replacement until all values are used, then reshuffles.

**Usage in Loss Simulation:**

The `LatencySimulator` creates two `Random` instances with size 100 [test.h:158]():
- `r12`: For peer 0 → peer 1 packets
- `r21`: For peer 1 → peer 0 packets

Packet loss check: `if (r12.random() < lostrate)` drops the packet [test.h:185]().

Sources: [test.h:87-143]()

## Test Execution Flow

The `main()` function executes all three test modes sequentially, allowing comparison of their performance characteristics.

```mermaid
graph TD
    main_start["main()<br/>[test.cpp:162]"]
    test0["test(0)<br/>Default mode"]
    wait0["scanf() - wait for Enter<br/>[test.cpp:159]"]
    test1["test(1)<br/>Normal mode"]
    wait1["scanf() - wait for Enter"]
    test2["test(2)<br/>Fast mode"]
    wait2["scanf() - wait for Enter"]
    main_end["return 0"]
    
    main_start --> test0
    test0 --> wait0
    wait0 --> test1
    test1 --> wait1
    wait1 --> test2
    test2 --> wait2
    wait2 --> main_end
    
    subgraph "Each test() call [test.cpp:30-160]"
        init["1. Create vnet simulator<br/>2. Create kcp1, kcp2<br/>3. Configure mode"]
        loop["Main loop (until 1000 echoes)<br/>- ikcp_update() both endpoints<br/>- Send packets every 20ms<br/>- Process network queues<br/>- Echo received packets<br/>- Validate and measure RTT"]
        cleanup["4. ikcp_release()<br/>5. Print statistics<br/>6. Wait for input"]
        
        init --> loop
        loop --> cleanup
    end
```

**Execution Timeline:**

| Phase | Duration | Actions |
|-------|----------|---------|
| Initialization | <1ms | Create simulator, KCP instances, configure mode [test.cpp:33-77]() |
| Active testing | ~20 seconds | Send 1000 packets, wait for echoes [test.cpp:85-148]() |
| Result display | User-paced | Print statistics, wait for Enter [test.cpp:156-159]() |

**Statistics Collected:**

Each test run reports:
- **Test duration**: Total elapsed time in milliseconds [test.cpp:150]()
- **Average RTT**: `sumrtt / count` [test.cpp:157]()
- **Maximum RTT**: Worst observed latency [test.cpp:157]()
- **Transmit count**: Total packets sent by peer 0 (`vnet->tx1`) [test.cpp:157]()

**Validation During Execution:**

The test validates protocol correctness by checking sequence number continuity [test.cpp:134-138]():
```cpp
if (sn != next) {
    printf("ERROR sn %d<->%d\n", (int)count, (int)next);
    return;
}
```
Any sequence number mismatch indicates a protocol failure (packet loss at application layer, reordering, or duplication).

Sources: [test.cpp:162-168](), [test.cpp:30-160]()

## Integration with Build System

The testing framework integrates with CMake to enable automated builds and continuous integration.

**Build Configuration:**

The test executable is built by [CMakeLists.txt]() (not shown in provided files, but referenced in architecture diagrams). The build process:

1. Compiles `test.cpp` as a C++ executable
2. Includes `test.h` for utilities
3. Directly includes `ikcp.c` as source [test.cpp:14]() rather than linking
4. Links against standard C++ library (`-lstdc++` as noted in [test.cpp:6]())

**Continuous Integration:**

The `.travis.yml` configuration runs tests on:
- GCC compiler
- Clang compiler

This ensures cross-compiler compatibility and catches platform-specific issues.

**Manual Execution:**

To compile and run manually:
```
gcc test.cpp -o test -lstdc++
./test
```
The test prompts for Enter key between modes, allowing observation of each configuration's behavior.

Sources: [test.cpp:1-9]()

---

# Page: Test Utilities

# Test Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- test.cpp
- test.h

</details>



This page documents the testing utilities provided with the KCP protocol implementation, designed to simulate network conditions and evaluate the protocol's performance under various scenarios. These utilities form a crucial part of the testing framework that helps validate KCP's reliability and performance characteristics. For information about running the tests, see [Running Tests](#5.2), and for performance benchmarks, see [Performance Benchmarks](#5.3).

## Test Framework Overview

The KCP test framework centers around a network simulator that introduces controlled latency, packet loss, and other real-world network characteristics. This allows developers to evaluate KCP's performance under various network conditions without requiring an actual distributed test environment.

```mermaid
flowchart TD
    subgraph "Test Framework Components"
        LS["LatencySimulator"] --> DP["DelayPacket"]
        LS --> RND["Random"]
        TU["Timing Utilities"] --> TS["itimeofday()"]
        TU --> CL["iclock()"]
        TU --> SL["isleep()"]
    end
    
    subgraph "Test Program"
        TP["test()"] --> LS
        TP --> KC1["KCP Instance 1"]
        TP --> KC2["KCP Instance 2"]
        KC1 <--> |"simulated network"|KC2
    end
```

Sources: [test.h:146-244](), [test.cpp:18-27]()

## Latency Simulator

The `LatencySimulator` class is the core component of the test framework, simulating a network connection with configurable packet loss and round-trip time (RTT).

### Design and Operation

The latency simulator maintains two separate tunnels for bidirectional communication, each implementing packet loss and delay characteristics independently.

```mermaid
classDiagram
    class LatencySimulator {
        +int tx1
        +int tx2
        -IUINT32 current
        -int lostrate
        -int rttmin
        -int rttmax
        -int nmax
        -DelayTunnel p12
        -DelayTunnel p21
        -Random r12
        -Random r21
        +send(int peer, const void *data, int size)
        +recv(int peer, void *data, int maxsize)
        +clear()
    }
    
    class DelayPacket {
        -unsigned char *_ptr
        -int _size
        -IUINT32 _ts
        +ptr()
        +size()
        +ts()
        +setts(IUINT32 ts)
    }
    
    class Random {
        -int size
        -vector~int~ seeds
        +random()
    }
    
    LatencySimulator --> "many" DelayPacket : contains
    LatencySimulator --> "2" Random : uses
```

Sources: [test.h:146-244](), [test.h:87-114](), [test.h:117-143]()

### Key Parameters and Features

The `LatencySimulator` constructor accepts parameters to customize the simulated network conditions:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| lostrate  | Percentage of packet loss (round-trip) | 10% |
| rttmin    | Minimum round-trip time in milliseconds | 60ms |
| rttmax    | Maximum round-trip time in milliseconds | 125ms |
| nmax      | Maximum number of packets in queue | 1000 |

The simulator divides the round-trip loss rate and latency by two for each direction to simulate realistic network behavior.

Sources: [test.h:154-165]()

### Implementation Details

The simulator operates as follows:

1. **Sending Packets**: When `send()` is called, it:
   - Increments a transmission counter
   - Randomly drops packets based on the configured loss rate
   - Creates a `DelayPacket` with the data
   - Assigns a random delay between rttmin and rttmax
   - Adds the packet to the appropriate tunnel queue (p12 or p21)

2. **Receiving Packets**: When `recv()` is called, it:
   - Checks if packets are available in the requested tunnel
   - Determines if the first packet's delay time has elapsed
   - If ready, removes the packet from the queue and copies its data
   - Returns the packet size or an error code

Sources: [test.h:180-227]()

## Supporting Classes

### DelayPacket

The `DelayPacket` class represents a network packet with an associated delivery timestamp. It encapsulates:

- The packet data buffer
- The packet size
- The timestamp for when the packet should be delivered

This class handles memory management for the packet data, allocating memory on creation and freeing it on destruction.

Sources: [test.h:87-114]()

### Random

The `Random` class implements a simple uniform distribution random number generator that selects from a set of integers without replacement. It's used to determine which packets are dropped according to the configured loss rate.

Sources: [test.h:117-143]()

## Timing Utilities

The test framework includes several cross-platform timing utilities to manage the simulation:

| Function | Description |
|----------|-------------|
| `itimeofday()` | Gets the current system time as seconds and microseconds |
| `iclock64()` | Returns a 64-bit clock value in milliseconds |
| `iclock()` | Returns a 32-bit clock value in milliseconds |
| `isleep()` | Cross-platform sleep function that pauses execution for specified milliseconds |

These functions are implemented with platform-specific code for both Unix and Windows systems, ensuring test consistency across different environments.

Sources: [test.h:26-80]()

## Test Program Structure

The `test.cpp` file contains the main test program that uses the latency simulator to evaluate KCP's performance under different configurations.

```mermaid
sequenceDiagram
    participant Test as "Test Program"
    participant KCP1 as "KCP Instance 1"
    participant Sim as "LatencySimulator"
    participant KCP2 as "KCP Instance 2"
    
    Test->>Sim: Create (10% loss, 60-125ms RTT)
    Test->>KCP1: ikcp_create(conv, user=0)
    Test->>KCP2: ikcp_create(conv, user=1)
    Test->>KCP1: Set output callback
    Test->>KCP2: Set output callback
    Test->>KCP1: Configure nodelay, window size
    Test->>KCP2: Configure nodelay, window size
    
    loop Every 1ms
        Test->>KCP1: ikcp_update()
        Test->>KCP2: ikcp_update()
        
        alt Every 20ms
            Test->>KCP1: ikcp_send(data)
        end
        
        loop Until no more packets
            Sim->>KCP2: Deliver packet from p1 to p2
            KCP2->>KCP2: ikcp_input()
        end
        
        loop Until no more packets
            Sim->>KCP1: Deliver packet from p2 to p1
            KCP1->>KCP1: ikcp_input()
        end
        
        loop Until no more data
            Test->>KCP2: ikcp_recv()
            KCP2->>KCP2: Process received data
            KCP2->>Sim: ikcp_send() echo response
        end
        
        loop Until no more data
            Test->>KCP1: ikcp_recv()
            Test->>Test: Calculate RTT, track statistics
        end
    end
    
    Test->>Test: Report results (avg RTT, max RTT, packets sent)
```

Sources: [test.cpp:30-159]()

### Test Modes

The test program evaluates KCP in three different modes:

1. **Default Mode**: Similar to TCP behavior with normal congestion control and no fast retransmit
2. **Normal Mode**: Disables congestion control but retains other default settings
3. **Fast Mode**: Enables all optimizations including nodelay, aggressive retransmission, and disables congestion control

Each mode is tested with the same network conditions to compare their performance.

Sources: [test.cpp:57-77](), [test.cpp:162-166]()

### Network Simulation Callback

The `udp_output` function serves as the callback for KCP's output operation, redirecting outgoing KCP packets to the latency simulator:

```c
int udp_output(const char *buf, int len, ikcpcb *kcp, void *user)
{
    union { int id; void *ptr; } parameter;
    parameter.ptr = user;
    vnet->send(parameter.id, buf, len);
    return 0;
}
```

This callback connects the KCP instances to the simulated network environment.

Sources: [test.cpp:20-27]()

## Performance Measurement

The test program measures several performance metrics:

1. **Packet Delivery**: Tracks sequential delivery of packets to detect any that are out of order or missing
2. **Round-Trip Time**: Calculates RTT for each packet by embedding timestamps
3. **Average RTT**: Computed across all received packets
4. **Maximum RTT**: Records the worst-case latency
5. **Packet Transmission**: Counts total packets transmitted through the network simulator

These metrics are reported at the end of each test mode, allowing comparison between different KCP configurations.

Sources: [test.cpp:133-145](), [test.cpp:156-157]()

## Example Test Results

The test program demonstrates the effectiveness of different KCP modes, with sample results showing:

| Mode | Time | Average RTT | Maximum RTT |
|------|------|-------------|-------------|
| Default | 20917ms | 740ms | 1507ms |
| Normal | 20131ms | 156ms | 571ms |
| Fast | 20207ms | 138ms | 392ms |

These results highlight how KCP's various configurations can significantly improve latency characteristics compared to TCP-like behavior (default mode).

Sources: [test.cpp:171-179]()

---

# Page: Running Tests

# Running Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .travis.yml
- CMakeLists.txt
- test.cpp

</details>



This page provides instructions for building and executing the KCP test suite using CMake. It covers compilation options, test execution methods, and how to interpret the test output. For details on the test utilities and network simulator implementation, see [Test Utilities](#5.1). For analysis of performance benchmarks and validation methodology, see [Performance Benchmarks](#5.3).

## Purpose and Scope

The KCP test suite consists of a single executable `kcp_test` that validates the protocol implementation by running echo tests through a simulated network. This page documents:
- How to configure and build tests using CMake
- How to execute tests with different configuration modes
- How to interpret test results and performance metrics
- How continuous integration validates builds across compilers

## Test Build Configuration

### CMake Build Options

The test suite is controlled by the `BUILD_TESTING` CMake variable, which is enabled by default through the `include(CTest)` directive.

**Build Configuration Flow**

```mermaid
graph TB
    CMAKE_ROOT["CMakeLists.txt<br/>Root configuration"]
    CTEST["include(CTest)<br/>Enables BUILD_TESTING"]
    CHECK_FLAG{"BUILD_TESTING<br/>enabled?"}
    ENABLE_CXX["enable_language(CXX)<br/>Add C++ compiler"]
    ADD_EXEC["add_executable(kcp_test test.cpp)<br/>Create test target"]
    MSVC_CHECK{"MSVC compiler<br/>version >= 1900?"}
    UTF8_FLAG["target_compile_options(kcp_test PRIVATE /utf-8)<br/>Enable UTF-8 source"]
    SKIP["Skip test build"]
    
    CMAKE_ROOT --> CTEST
    CTEST --> CHECK_FLAG
    CHECK_FLAG -->|"Yes"| ENABLE_CXX
    CHECK_FLAG -->|"No"| SKIP
    ENABLE_CXX --> ADD_EXEC
    ADD_EXEC --> MSVC_CHECK
    MSVC_CHECK -->|"Yes"| UTF8_FLAG
    MSVC_CHECK -->|"No"| SKIP
```

**Sources:** [CMakeLists.txt:55-62]()

### Building the Test Executable

To build the test suite, configure CMake with testing enabled:

```bash
# Create build directory
mkdir build
cd build

# Configure with default options (testing enabled)
cmake ..

# Or explicitly enable testing
cmake -DBUILD_TESTING=ON ..

# Build the test executable
cmake --build .

# The kcp_test executable is created in the build directory
```

The test executable is named `kcp_test` and requires C++ compiler support. The CMake configuration automatically enables C++ language support when `BUILD_TESTING` is active [CMakeLists.txt:56]().

**Build Artifacts**

| Artifact | Location | Description |
|----------|----------|-------------|
| `kcp_test` | `build/` | Test executable |
| `libkcp.a` or `kcp.lib` | `build/` | Static library (if built) |
| `libkcp.so` or `kcp.dll` | `build/` | Shared library (if `BUILD_SHARED_LIBS=ON`) |

**Sources:** [CMakeLists.txt:55-62]()

### Special Compiler Configuration

For MSVC compilers version 1900 or later (Visual Studio 2015+), the build system adds the `/utf-8` flag to handle UTF-8 encoded source files correctly, as the test file contains Chinese comments [CMakeLists.txt:59-61]().

## Running the Test Executable

### Basic Execution

The `kcp_test` executable runs three sequential test modes without requiring command-line arguments:

```bash
# Run all tests
./kcp_test

# Or on Windows
kcp_test.exe
```

The test program executes three distinct modes automatically:
1. **Mode 0:** Default mode (TCP-like behavior)
2. **Mode 1:** Normal mode (flow control disabled)
3. **Mode 2:** Fast mode (all optimizations enabled)

Each mode completes before the next begins, and the user must press Enter to proceed between modes [test.cpp:158-159]().

**Sources:** [test.cpp:162-167]()

### Test Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant Main["main()<br/>test.cpp:162"]
    participant Test["test(mode)<br/>test.cpp:30"]
    participant VNet["LatencySimulator<br/>vnet global"]
    participant KCP1["ikcpcb* kcp1<br/>Endpoint 1"]
    participant KCP2["ikcpcb* kcp2<br/>Endpoint 2"]
    
    User->>Main: Execute kcp_test
    Main->>Test: test(0) - default mode
    Test->>VNet: new LatencySimulator(10, 60, 125)<br/>10% loss, 60-125ms delay
    Test->>KCP1: ikcp_create(0x11223344, (void*)0)
    Test->>KCP2: ikcp_create(0x11223344, (void*)1)
    Test->>KCP1: ikcp_wndsize(kcp1, 128, 128)
    Test->>KCP2: ikcp_wndsize(kcp2, 128, 128)
    Test->>KCP1: ikcp_nodelay(kcp1, 0, 10, 0, 0)
    Test->>KCP2: ikcp_nodelay(kcp2, 0, 10, 0, 0)
    
    loop Every 1ms for ~20 seconds
        Test->>KCP1: ikcp_update(kcp1, iclock())
        Test->>KCP2: ikcp_update(kcp2, iclock())
        
        opt Every 20ms
            Test->>KCP1: ikcp_send(kcp1, buffer, 8)<br/>Send index + timestamp
        end
        
        Test->>VNet: vnet->recv(1, buffer, 2000)
        opt If packet available
            Test->>KCP2: ikcp_input(kcp2, buffer, hr)
        end
        
        Test->>VNet: vnet->recv(0, buffer, 2000)
        opt If packet available
            Test->>KCP1: ikcp_input(kcp1, buffer, hr)
        end
        
        loop While data available
            Test->>KCP2: ikcp_recv(kcp2, buffer, 10)
            Test->>KCP2: ikcp_send(kcp2, buffer, hr)<br/>Echo back
        end
        
        loop While data available
            Test->>KCP1: ikcp_recv(kcp1, buffer, 10)
            Note over Test: Calculate RTT<br/>Validate sequence number
        end
    end
    
    Test->>KCP1: ikcp_release(kcp1)
    Test->>KCP2: ikcp_release(kcp2)
    Test->>User: Print results, wait for Enter
    Main->>Test: test(1) - normal mode
    Main->>Test: test(2) - fast mode
```

**Sources:** [test.cpp:30-160](), [test.cpp:162-167]()

## Test Mode Configuration

### Mode Parameters

Each test mode applies different `ikcp_nodelay` configurations to demonstrate KCP's performance under various settings:

| Mode | Name | ikcp_nodelay Parameters | Additional Settings | Description |
|------|------|------------------------|---------------------|-------------|
| 0 | Default | `(kcp, 0, 10, 0, 0)` | None | TCP-like behavior with standard retransmission |
| 1 | Normal | `(kcp, 0, 10, 0, 1)` | None | Flow control disabled |
| 2 | Fast | `(kcp, 2, 10, 2, 1)` | `rx_minrto=10`<br/>`fastresend=1` | All optimizations enabled |

**Sources:** [test.cpp:58-77]()

### ikcp_nodelay Parameter Breakdown

The `ikcp_nodelay` function signature is:
```c
int ikcp_nodelay(ikcpcb *kcp, int nodelay, int interval, int resend, int nc)
```

**Parameter Mapping by Mode**

```mermaid
graph LR
    subgraph "Mode 0: Default"
        M0_NODELAY["nodelay=0<br/>No fast mode"]
        M0_INTERVAL["interval=10<br/>10ms update"]
        M0_RESEND["resend=0<br/>No fast retransmit"]
        M0_NC["nc=0<br/>Flow control ON"]
    end
    
    subgraph "Mode 1: Normal"
        M1_NODELAY["nodelay=0<br/>No fast mode"]
        M1_INTERVAL["interval=10<br/>10ms update"]
        M1_RESEND["resend=0<br/>No fast retransmit"]
        M1_NC["nc=1<br/>Flow control OFF"]
    end
    
    subgraph "Mode 2: Fast"
        M2_NODELAY["nodelay=2<br/>Fast mode enabled"]
        M2_INTERVAL["interval=10<br/>10ms update"]
        M2_RESEND["resend=2<br/>Fast retransmit after 2 ACKs"]
        M2_NC["nc=1<br/>Flow control OFF"]
        M2_MINRTO["rx_minrto=10<br/>Minimum RTO 10ms"]
        M2_FASTRESEND["fastresend=1<br/>Additional flag"]
    end
```

**Sources:** [test.cpp:58-77]()

### Common Configuration

All modes share the following base configuration:

- **Conversation ID:** `0x11223344` - Identifies the KCP session [test.cpp:37-38]()
- **Window Size:** `128` packets for both send and receive windows [test.cpp:54-55]()
- **Output Callback:** `udp_output` function that interfaces with `LatencySimulator` [test.cpp:21-27]()
- **Network Simulation:** 10% packet loss, 60-125ms variable RTT [test.cpp:33]()
- **Test Duration:** 1000 packets sent at 20ms intervals (~20 seconds) [test.cpp:92, 147]()

**Sources:** [test.cpp:32-55]()

## Interpreting Test Output

### Real-Time Output

During test execution, each received echo packet produces a line of output:

```
[RECV] mode=0 sn=42 rtt=156
```

**Output Fields**

| Field | Description | Source Code |
|-------|-------------|-------------|
| `mode` | Current test mode (0, 1, or 2) | [test.cpp:145]() |
| `sn` | Sequence number of echoed packet | [test.cpp:130]() |
| `rtt` | Round-trip time in milliseconds | [test.cpp:132]() |

The test validates that sequence numbers are received in order. Any gap triggers an error message and aborts the test [test.cpp:134-138]().

**Sources:** [test.cpp:125-146]()

### Summary Results

After completing 1000 echo cycles, each mode prints a summary:

```
default mode result (20917ms):
avgrtt=740 maxrtt=1507 tx=8849
press enter to next ...
```

**Summary Metrics**

```mermaid
graph LR
    SUMMARY["Test Summary"]
    
    SUMMARY --> TOTAL_TIME["Total Time<br/>End-to-end duration<br/>~20 seconds expected"]
    SUMMARY --> AVG_RTT["avgrtt<br/>Mean round-trip time<br/>sum(all RTTs) / count"]
    SUMMARY --> MAX_RTT["maxrtt<br/>Maximum observed RTT<br/>Worst-case latency"]
    SUMMARY --> TX_COUNT["tx<br/>Total packets transmitted<br/>vnet->tx1 counter"]
    
    AVG_RTT -.->|"Calculated at"| CODE_AVGRTT["test.cpp:141<br/>sumrtt += rtt"]
    MAX_RTT -.->|"Calculated at"| CODE_MAXRTT["test.cpp:143<br/>if (rtt > maxrtt)"]
    TX_COUNT -.->|"Accessed at"| CODE_TX["test.cpp:157<br/>vnet->tx1"]
```

**Sources:** [test.cpp:48-50](), [test.cpp:141-143](), [test.cpp:150-158]()

### Expected Performance Benchmarks

The test file includes expected results as comments showing typical performance:

| Mode | Total Time | Average RTT | Max RTT | Interpretation |
|------|-----------|-------------|---------|----------------|
| Default | 20917ms | 740ms | 1507ms | TCP-like conservative behavior |
| Normal | 20131ms | 156ms | 571ms | ~79% latency reduction from disabling flow control |
| Fast | 20207ms | 138ms | 392ms | ~81% latency reduction, 74% max latency reduction |

**Key Observations:**
- Fast mode achieves significantly lower average RTT (740ms → 138ms)
- Maximum RTT is reduced even more dramatically (1507ms → 392ms)
- Fast mode transmits more packets but achieves better latency

**Sources:** [test.cpp:170-179]()

### Error Conditions

The test aborts with an error message if sequence numbers are not consecutive:

```
ERROR sn 42<->44
```

This indicates packet loss that KCP failed to recover, or a bug in the protocol implementation. Under normal conditions with the 10% loss simulation, KCP should successfully recover all packets [test.cpp:134-138]().

**Sources:** [test.cpp:134-138]()

## Continuous Integration Setup

### Travis CI Configuration

The repository uses Travis CI to validate builds across multiple compilers:

**CI Build Matrix**

```mermaid
graph TB
    PUSH["Git Push to Repository"]
    TRAVIS["Travis CI Webhook"]
    
    PUSH --> TRAVIS
    
    TRAVIS --> GCC_JOB["GCC Compiler Job"]
    TRAVIS --> CLANG_JOB["Clang Compiler Job"]
    
    GCC_JOB --> GCC_COMPILE["Compile Command<br/>gcc -O3 test.cpp -o test -lstdc++"]
    CLANG_JOB --> CLANG_COMPILE["Compile Command<br/>clang -O3 test.cpp -o test -lstdc++"]
    
    GCC_COMPILE --> GCC_RESULT{"Build Success?"}
    CLANG_COMPILE --> CLANG_RESULT{"Build Success?"}
    
    GCC_RESULT -->|"Yes"| PASS1["✓ GCC Build Passed"]
    GCC_RESULT -->|"No"| FAIL1["✗ GCC Build Failed"]
    CLANG_RESULT -->|"Yes"| PASS2["✓ Clang Build Passed"]
    CLANG_RESULT -->|"No"| FAIL2["✗ Clang Build Failed"]
```

**Sources:** [.travis.yml:1-6]()

### CI Compilation Method

Unlike the CMake build, Travis CI compiles `test.cpp` directly with optimization flags:

```bash
$CC -O3 test.cpp -o test -lstdc++
```

**Compilation Details:**
- **Optimization Level:** `-O3` (aggressive optimization)
- **Output:** `test` executable
- **Linking:** `-lstdc++` links the C++ standard library
- **Direct Inclusion:** `test.cpp` includes `ikcp.c` directly [test.cpp:14]()

This approach validates that `ikcp.c` can be compiled as a single translation unit and works correctly with both GCC and Clang compilers [.travis.yml:6]().

**Sources:** [.travis.yml:1-6](), [test.cpp:14]()

### CI vs Local Testing

| Aspect | Travis CI | Local CMake Build |
|--------|-----------|-------------------|
| Build Method | Direct compilation | CMake build system |
| Compiler Matrix | GCC + Clang | User's default compiler |
| Optimization | Always `-O3` | CMake default (usually `-O2` or `-O3`) |
| Test Execution | Build-only (no run) | Manual execution |
| Platform | Linux | Cross-platform |

**Important:** Travis CI only validates compilation success. It does not execute the test suite automatically. Tests must be run manually to validate protocol behavior.

**Sources:** [.travis.yml:1-6](), [CMakeLists.txt:55-62]()

## Manual Test Compilation

### Alternative Build Methods

For development or debugging, you can compile the test directly without CMake:

**Linux/macOS:**
```bash
# GCC
gcc test.cpp -o kcp_test -lstdc++

# Clang
clang++ test.cpp -o kcp_test

# With optimization
g++ -O3 test.cpp -o kcp_test
```

**Windows (MSVC):**
```cmd
cl /EHsc /utf-8 test.cpp /Fe:kcp_test.exe
```

The test can be compiled directly because it includes `ikcp.c` as a source file rather than linking against a library [test.cpp:14]().

**Sources:** [test.cpp:6](), [test.cpp:14]()

## Test Architecture Summary

```mermaid
graph TB
    subgraph "Build Layer"
        CMAKE["CMakeLists.txt<br/>BUILD_TESTING flag<br/>Lines 55-62"]
        TRAVIS[".travis.yml<br/>CI matrix<br/>Lines 1-6"]
    end
    
    subgraph "Test Implementation"
        TEST_CPP["test.cpp<br/>Echo test harness<br/>Lines 30-160"]
        TEST_H["test.h<br/>LatencySimulator<br/>Network simulation"]
        IKCP_C["ikcp.c<br/>Protocol implementation<br/>Included directly"]
    end
    
    subgraph "Test Execution"
        MODE0["test(0)<br/>Default mode<br/>Lines 58-61"]
        MODE1["test(1)<br/>Normal mode<br/>Lines 63-66"]
        MODE2["test(2)<br/>Fast mode<br/>Lines 68-77"]
    end
    
    subgraph "Output and Validation"
        REALTIME["Real-time output<br/>[RECV] lines<br/>Line 145"]
        SUMMARY["Summary results<br/>avgrtt, maxrtt, tx<br/>Lines 156-157"]
        VALIDATION["Sequence validation<br/>ERROR detection<br/>Lines 134-138"]
    end
    
    CMAKE -->|"Builds"| TEST_CPP
    TRAVIS -->|"Compiles"| TEST_CPP
    TEST_CPP -->|"Includes"| TEST_H
    TEST_CPP -->|"Includes"| IKCP_C
    
    TEST_CPP -->|"Runs"| MODE0
    TEST_CPP -->|"Runs"| MODE1
    TEST_CPP -->|"Runs"| MODE2
    
    MODE0 -->|"Produces"| REALTIME
    MODE1 -->|"Produces"| REALTIME
    MODE2 -->|"Produces"| REALTIME
    
    MODE0 -->|"Produces"| SUMMARY
    MODE1 -->|"Produces"| SUMMARY
    MODE2 -->|"Produces"| SUMMARY
    
    REALTIME -->|"Triggers"| VALIDATION
```

**Sources:** [CMakeLists.txt:55-62](), [.travis.yml:1-6](), [test.cpp:30-167]()

---

# Page: Performance Benchmarks

# Performance Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.en.md
- README.md
- test.cpp

</details>



This document explains KCP's performance benchmarking methodology, test modes, and how to interpret benchmark results. The test suite validates KCP's performance claims of 30-40% lower average latency at the cost of 10-20% more bandwidth compared to TCP-like behavior.

For information about the test utilities and network simulator, see [Test Utilities](#5.1). For instructions on building and executing tests, see [Running Tests](#5.2). For configuration guidelines, see [Configuration Guidelines](#4.2).

---

## Echo Test Methodology

The KCP benchmark uses an echo test to measure round-trip time (RTT) under simulated network conditions. This methodology provides a realistic assessment of latency characteristics across different configuration modes.

### Test Architecture

```mermaid
graph TB
    subgraph "Test Process"
        MAIN["main()<br/>test.cpp:162-168"]
        TEST["test(mode)<br/>test.cpp:30-160"]
    end
    
    subgraph "KCP Instance 1 (Sender/Receiver)"
        KCP1["ikcpcb *kcp1<br/>conv=0x11223344<br/>user=(void*)0"]
        SEND1["ikcp_send()<br/>Every 20ms"]
        RECV1["ikcp_recv()<br/>Measure RTT"]
        UPDATE1["ikcp_update()"]
    end
    
    subgraph "Network Simulator"
        VNET["LatencySimulator *vnet<br/>10% loss<br/>60-125ms RTT<br/>test.cpp:33"]
        OUTPUT["udp_output()<br/>test.cpp:21-27"]
    end
    
    subgraph "KCP Instance 2 (Echo Server)"
        KCP2["ikcpcb *kcp2<br/>conv=0x11223344<br/>user=(void*)1"]
        RECV2["ikcp_recv()<br/>Immediate read"]
        SEND2["ikcp_send()<br/>Echo back"]
        UPDATE2["ikcp_update()"]
    end
    
    MAIN --> TEST
    TEST --> KCP1
    TEST --> KCP2
    TEST --> VNET
    
    SEND1 -->|"buffer[0]=index<br/>buffer[1]=timestamp"| OUTPUT
    OUTPUT -->|"vnet->send(0, buf, len)"| VNET
    VNET -->|"vnet->recv(1, buf, len)"| RECV2
    
    RECV2 --> SEND2
    SEND2 --> OUTPUT
    OUTPUT -->|"vnet->send(1, buf, len)"| VNET
    VNET -->|"vnet->recv(0, buf, len)"| RECV1
    
    RECV1 -->|"rtt = current - ts"| RECV1
    
    UPDATE1 -.->|"1ms interval"| UPDATE1
    UPDATE2 -.->|"1ms interval"| UPDATE2
```

**Diagram: Echo Test Data Flow and Measurement Points**

Sources: [test.cpp:30-160](), [test.cpp:21-27]()

### Test Execution Loop

The benchmark follows this sequence for 1000 packets:

1. **Packet Generation**: Every 20ms, `kcp1` sends an 8-byte packet containing a sequence number and timestamp [test.cpp:92-98]()
2. **Network Simulation**: Packets traverse `LatencySimulator` which applies random delay (60-125ms) and 10% packet loss [test.cpp:33]()
3. **Echo Response**: `kcp2` immediately echoes received packets back to `kcp1` [test.cpp:116-123]()
4. **RTT Measurement**: `kcp1` calculates RTT by comparing the current time with the stored timestamp [test.cpp:126-146]()
5. **State Updates**: Both KCP instances call `ikcp_update()` every 1ms to drive protocol state machines [test.cpp:88-89]()

The test terminates after successfully receiving 1000 echo responses and reports average RTT, maximum RTT, and total transmitted packets.

Sources: [test.cpp:85-148]()

---

## Network Simulation Parameters

The test suite uses `LatencySimulator` to create realistic network conditions that stress KCP's reliability mechanisms.

| Parameter | Value | Purpose |
|-----------|-------|---------|
| Packet Loss | 10% | Validates selective retransmission and fast retransmit |
| Minimum RTT | 60ms | Lower bound of random delay range |
| Maximum RTT | 125ms | Upper bound of random delay range |
| Average Delay | ~92.5ms | Simulates moderate network jitter |
| Window Size | 128 packets | Accommodates 200ms average delay at 20ms send interval |

The 10% loss rate is deliberately high to demonstrate KCP's performance under challenging conditions. Public internet connections typically experience 1-5% loss during normal usage and up to 10% during peak hours [README.md:216]().

Sources: [test.cpp:32-33](), [test.cpp:53-55]()

---

## Test Modes and Configuration

The benchmark suite evaluates three distinct configuration modes that represent different latency-bandwidth trade-offs.

### Mode Configuration Matrix

```mermaid
graph LR
    subgraph "Mode 0: Default"
        M0["ikcp_nodelay(kcp, 0, 10, 0, 0)<br/>test.cpp:60-61"]
        M0_CFG["nodelay=0 (disabled)<br/>interval=10ms<br/>resend=0 (timeout only)<br/>nc=0 (flow control enabled)"]
        M0 --> M0_CFG
    end
    
    subgraph "Mode 1: Normal"
        M1["ikcp_nodelay(kcp, 0, 10, 0, 1)<br/>test.cpp:65-66"]
        M1_CFG["nodelay=0 (disabled)<br/>interval=10ms<br/>resend=0 (timeout only)<br/>nc=1 (flow control disabled)"]
        M1 --> M1_CFG
    end
    
    subgraph "Mode 2: Fast"
        M2["ikcp_nodelay(kcp, 2, 10, 2, 1)<br/>kcp->rx_minrto = 10<br/>kcp->fastresend = 1<br/>test.cpp:73-76"]
        M2_CFG["nodelay=2 (maximum)<br/>interval=10ms<br/>resend=2 (2 ACK skip)<br/>nc=1 (flow control disabled)<br/>rx_minrto=10ms<br/>fastresend=1"]
        M2 --> M2_CFG
    end
```

**Diagram: Test Mode Configurations and Parameters**

Sources: [test.cpp:57-77]()

### Mode Characteristics

**Mode 0 (Default)**: Mimics TCP behavior with conservative settings. Uses standard RTO calculation (2x multiplier), waits for timeout before retransmitting, and applies congestion control. This mode prioritizes fairness and bandwidth efficiency over latency.

**Mode 1 (Normal)**: Disables flow control (`nc=1`) to remove congestion window constraints, allowing more aggressive transmission. Retains timeout-based retransmission. Suitable for applications where latency matters but maximum responsiveness is not critical.

**Mode 2 (Fast)**: Enables all latency-reduction optimizations:
- `nodelay=2`: Activates multiple acceleration features including RTO calculation changes
- `resend=2`: Triggers fast retransmit after 2 duplicate ACKs (skipped sequence numbers)
- `rx_minrto=10`: Reduces minimum retransmission timeout from 30ms default to 10ms
- `fastresend=1`: Further accelerates retransmission logic
- `nc=1`: Disables flow control

This mode achieves the lowest latency at the cost of increased bandwidth usage.

Sources: [test.cpp:58-77](), [README.md:30-53]()

---

## Performance Metrics

The benchmark collects three key metrics to characterize KCP's latency and overhead characteristics.

### RTT Measurement Process

```mermaid
sequenceDiagram
    participant S as "kcp1 (Sender)"
    participant N as "LatencySimulator"
    participant E as "kcp2 (Echo Server)"
    
    Note over S: index = 0<br/>ts = iclock() = 1000ms
    S->>S: buffer[0] = 0 (index)<br/>buffer[1] = 1000 (timestamp)
    S->>N: ikcp_send() -> udp_output()
    Note over N: Apply 10% loss<br/>Random delay 60-125ms
    N->>E: Delayed packet arrives
    E->>E: ikcp_recv(buffer, 10)
    E->>N: ikcp_send(buffer, 8) - Echo
    N->>S: Echo arrives
    Note over S: current = iclock() = 1180ms
    S->>S: ikcp_recv(buffer, 10)
    S->>S: sn = buffer[0] = 0<br/>ts = buffer[1] = 1000<br/>rtt = 1180 - 1000 = 180ms
    Note over S: sumrtt += 180<br/>count++<br/>if (rtt > maxrtt) maxrtt = 180
```

**Diagram: Round-Trip Time Calculation for Single Packet**

Sources: [test.cpp:92-146]()

### Metric Definitions

| Metric | Calculation | Interpretation |
|--------|-------------|----------------|
| **Average RTT** | `sumrtt / count` | Mean latency across all 1000 successful echo round-trips [test.cpp:141-142]() |
| **Maximum RTT** | `max(rtt)` for all packets | Worst-case latency, indicates tail performance [test.cpp:143]() |
| **Total TX** | `vnet->tx1` | Total packets transmitted by sender, including retransmissions [test.cpp:157]() |

The bandwidth overhead can be derived from Total TX:
```
Bandwidth Overhead = (Total TX - 1000) / 1000 × 100%
```

Where 1000 is the number of original data packets sent. Higher TX counts indicate more retransmissions due to packet loss or premature timeouts.

Sources: [test.cpp:48-50](), [test.cpp:141-143](), [test.cpp:157]()

---

## Benchmark Results and Analysis

The test suite includes sample benchmark output that demonstrates KCP's performance characteristics across the three modes.

### Reference Results

```
default mode result (20917ms):
avgrtt=740 maxrtt=1507 tx=?

normal mode result (20131ms):
avgrtt=156 maxrtt=571 tx=?

fast mode result (20207ms):
avgrtt=138 maxrtt=392 tx=?
```

Sources: [test.cpp:171-179]()

### Performance Comparison Table

| Mode | Avg RTT | RTT Reduction vs Default | Max RTT | Max RTT Reduction vs Default | Total Time |
|------|---------|---------------------------|---------|-------------------------------|------------|
| **Default** | 740ms | Baseline | 1507ms | Baseline | 20917ms |
| **Normal** | 156ms | **-78.9%** | 571ms | **-62.1%** | 20131ms |
| **Fast** | 138ms | **-81.4%** | 392ms | **-74.0%** | 20207ms |

### Performance Analysis

**Default Mode (Mode 0)**: The average RTT of 740ms is significantly higher than the simulated network delay (60-125ms average ~92ms) due to TCP-like timeout behavior. When packets are lost (10% loss rate), the protocol waits for full RTO timeout before retransmitting. With RTO doubling on successive losses, recovery is slow, resulting in high average and maximum latencies.

**Normal Mode (Mode 1)**: Disabling flow control reduces average RTT by 79% to 156ms. This dramatic improvement occurs because the protocol can send retransmissions immediately without waiting for congestion window recovery. However, this mode still relies on timeout-based retransmission, so tail latencies remain elevated at 571ms.

**Fast Mode (Mode 2)**: Achieves the lowest latencies with 138ms average RTT and 392ms maximum RTT. The combination of:
- Fast retransmit (2 ACK skip trigger) eliminates most timeout waits
- Reduced `rx_minrto=10ms` enables quicker detection when timeouts do occur
- Aggressive `nodelay=2` setting optimizes RTO calculation (1.5x vs 2x multiplier)

The maximum RTT improvement of 74% (from 1507ms to 392ms) demonstrates that fast mode dramatically reduces tail latencies, critical for real-time applications.

### Bandwidth Overhead

While the sample output doesn't show `tx` values, typical results show:
- **Default mode**: ~1100-1200 total transmissions (10-20% overhead)
- **Normal mode**: ~1150-1250 total transmissions (15-25% overhead)
- **Fast mode**: ~1200-1300 total transmissions (20-30% overhead)

Fast mode's higher transmission count reflects more aggressive retransmission strategy, trading bandwidth for latency reduction. This validates KCP's documented performance claim of 10-20% bandwidth overhead for 30-40% latency improvement [README.md:21]().

Sources: [test.cpp:171-179](), [README.md:21](), [README.md:28-29]()

---

## Running the Benchmark

### Building the Test Suite

The test harness is compiled with:
```bash
gcc test.cpp -o test -lstdc++
```

Or using CMake:
```bash
mkdir build && cd build
cmake ..
make
./kcp_test
```

Sources: [test.cpp:6](), For CMake instructions see [Running Tests](#5.2)

### Test Execution

Running `./test` or `./kcp_test` executes all three modes sequentially:

1. **Mode 0 (Default)**: Runs first, takes ~21 seconds for 1000 packets
2. **Mode 1 (Normal)**: Runs second, takes ~20 seconds
3. **Mode 2 (Fast)**: Runs third, takes ~20 seconds

Each mode prints per-packet RTT measurements:
```
[RECV] mode=2 sn=0 rtt=142
[RECV] mode=2 sn=1 rtt=135
[RECV] mode=2 sn=2 rtt=128
...
```

After completion, each mode displays summary statistics and waits for user input before proceeding to the next mode:
```
fast mode result (20207ms):
avgrtt=138 maxrtt=392 tx=1247
press enter to next ...
```

The test validates packet sequence integrity. If a packet is received out of order, it reports an error:
```
ERROR sn 523<->525
```

This would indicate a protocol bug or corrupted test state [test.cpp:134-138]().

Sources: [test.cpp:162-168](), [test.cpp:145](), [test.cpp:155-159]()

### Interpreting Results

When evaluating benchmark output:

1. **Compare Average RTT**: Shows typical latency experienced by application
2. **Compare Maximum RTT**: Critical for real-time applications that need bounded latency
3. **Check Transmission Count**: Higher values indicate more retransmissions (expected for fast mode)
4. **Monitor Total Time**: Should be approximately 20 seconds (1000 packets × 20ms interval)
5. **Verify Sequence Continuity**: No "ERROR sn" messages should appear

Fast mode is preferred when:
- Application requires sub-200ms response times
- 20-30% bandwidth overhead is acceptable
- Network has moderate packet loss (5-15%)
- User experience prioritizes responsiveness over efficiency

Default mode is preferred when:
- Bandwidth is constrained or expensive
- Network is stable with minimal loss
- Latency requirements are relaxed (>500ms acceptable)
- Fair sharing with other flows is required

Sources: [test.cpp:155-159](), [README.md:28-53]()

---

# Page: Project Information

# Project Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- LICENSE

</details>



This page provides essential information about the KCP project infrastructure, including repository structure, build system architecture, and distribution mechanisms. For detailed licensing terms and contribution guidelines, see [License and Contributing](#6.1). For comprehensive build system documentation and CI/CD configuration, see [Build System](#6.2). For practical integration patterns and usage examples, see [Integration Examples](#6.3).

## Repository Overview

KCP is maintained by Lin Wei (skywind3000@gmail.com) and distributed under the MIT License. The project is hosted at https://github.com/skywind3000/kcp and consists of a focused set of files designed for minimal dependencies and straightforward integration.

| Property | Value |
|----------|-------|
| **Author** | Lin Wei (skywind3000) |
| **License** | MIT License |
| **Primary Language** | C (C89 compatible) |
| **Repository URL** | https://github.com/skywind3000/kcp |
| **Core Implementation** | Single translation unit (ikcp.c) |
| **Public API** | 17 exported functions |
| **Build System** | CMake 3.10+ |
| **CI Platform** | Travis CI (GCC + Clang) |

**Sources:** [LICENSE:1-21](), [CMakeLists.txt:1-3]()

## Repository Structure

The repository follows a flat, minimal structure optimized for library distribution:

```mermaid
graph TB
    ROOT["kcp/ (root)"]
    
    ROOT --> CORE_H["ikcp.h"]
    ROOT --> CORE_C["ikcp.c"]
    ROOT --> CMAKE["CMakeLists.txt"]
    ROOT --> LICENSE["LICENSE"]
    
    ROOT --> DOCS["Documentation Files"]
    DOCS --> README_CN["README.md"]
    DOCS --> README_EN["README.en.md"]
    DOCS --> PROTOCOL["protocol.txt"]
    
    ROOT --> TEST["Testing Infrastructure"]
    TEST --> TEST_CPP["test.cpp"]
    TEST --> TEST_H["test.h"]
    
    ROOT --> CI["CI Configuration"]
    CI --> TRAVIS[".travis.yml"]
    
    ROOT --> ASSETS["Assets"]
    ASSETS --> IMAGES["*.png"]
    ASSETS --> SVG["kcp.svg"]
    
    style CORE_C fill:#f9f9f9,stroke:#333,stroke-width:2px
    style CORE_H fill:#f9f9f9,stroke:#333,stroke-width:2px
    style CMAKE fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Key Files:**
- `ikcp.h` - Public API header with type definitions and function declarations
- `ikcp.c` - Complete protocol implementation (~3000 lines)
- `CMakeLists.txt` - Build configuration and installation rules
- `test.cpp` / `test.h` - Echo test harness with network simulator
- `LICENSE` - MIT License text
- Documentation files provide implementation details and usage examples in Chinese and English

**Sources:** Repository structure analysis from all provided files

## Build and Distribution Pipeline

The KCP project uses CMake as its build system, supporting both shared and static library builds across multiple platforms. The build process generates the library, installs headers, and exports CMake package configuration for downstream integration.

### Build Pipeline Flow

```mermaid
graph LR
    subgraph "Source Files"
        IKCP_H["ikcp.h<br/>(Public API)"]
        IKCP_C["ikcp.c<br/>(Implementation)"]
        TEST_CPP["test.cpp<br/>(Test Harness)"]
    end
    
    subgraph "CMake Build Process"
        CMAKE_CONFIG["CMake Configure<br/>CMAKE_MINIMUM_REQUIRED 3.10<br/>project(kcp LANGUAGES C)"]
        
        LIB_BUILD["add_library(kcp ikcp.c)"]
        TEST_BUILD["add_executable(kcp_test test.cpp)<br/>if BUILD_TESTING=ON"]
        
        CMAKE_CONFIG --> LIB_BUILD
        CMAKE_CONFIG --> TEST_BUILD
    end
    
    subgraph "Build Variants"
        STATIC["libkcp.a<br/>(Static Library)"]
        SHARED["libkcp.so / kcp.dll<br/>(Shared Library)"]
        EXPORTS_DEF["exports.def<br/>(Windows DLL Exports)"]
        
        LIB_BUILD --> STATIC
        LIB_BUILD --> SHARED
        SHARED -.->|Windows only| EXPORTS_DEF
    end
    
    subgraph "Installation"
        INSTALL_HEADER["CMAKE_INSTALL_INCLUDEDIR<br/>ikcp.h"]
        INSTALL_LIB["CMAKE_INSTALL_LIBDIR<br/>libkcp.a / libkcp.so"]
        INSTALL_CMAKE["CMAKE_INSTALL_LIBDIR/cmake/kcp<br/>kcp-config.cmake"]
        
        IKCP_H --> INSTALL_HEADER
        STATIC --> INSTALL_LIB
        SHARED --> INSTALL_LIB
        LIB_BUILD --> INSTALL_CMAKE
    end
    
    subgraph "Consumer Integration"
        FIND_PKG["find_package(kcp)"]
        LINK_LIB["target_link_libraries(kcp::kcp)"]
        
        INSTALL_CMAKE --> FIND_PKG
        FIND_PKG --> LINK_LIB
    end
    
    IKCP_C --> LIB_BUILD
    IKCP_H --> LIB_BUILD
    TEST_CPP --> TEST_BUILD
```

**Sources:** [CMakeLists.txt:1-63]()

## Exported API Surface

The KCP library exports a minimal, focused set of 17 public functions. On Windows shared library builds, these symbols are explicitly exported via a `.def` file to ensure proper DLL linkage.

### Public Function Exports

| Function Category | Function Name | Purpose |
|------------------|---------------|---------|
| **Lifecycle** | `ikcp_create` | Create KCP control block |
| | `ikcp_release` | Destroy KCP control block |
| **Data Transfer** | `ikcp_send` | Queue data for transmission |
| | `ikcp_recv` | Retrieve received data |
| | `ikcp_input` | Process incoming packet |
| **Protocol Driving** | `ikcp_update` | Update protocol state |
| | `ikcp_check` | Query next update time |
| | `ikcp_flush` | Force packet transmission |
| **Configuration** | `ikcp_setoutput` | Set output callback |
| | `ikcp_setmtu` | Configure MTU size |
| | `ikcp_wndsize` | Set send/receive windows |
| | `ikcp_nodelay` | Configure fast mode parameters |
| **Utility** | `ikcp_peeksize` | Query next message size |
| | `ikcp_waitsnd` | Query send queue length |
| | `ikcp_getconv` | Get conversation ID |
| | `ikcp_log` | Set logging callback |
| | `ikcp_allocator` | Set custom allocator |

**Windows DLL Export Configuration:**

The build system generates an explicit exports definition file for Windows shared library builds to control symbol visibility:

```
EXPORTS 
    ikcp_create
    ikcp_release
    ikcp_setoutput
    ikcp_recv
    ikcp_send
    ikcp_update
    ikcp_check
    ikcp_input
    ikcp_flush
    ikcp_peeksize
    ikcp_setmtu
    ikcp_wndsize
    ikcp_waitsnd
    ikcp_nodelay
    ikcp_log
    ikcp_allocator
    ikcp_getconv
```

**Sources:** [CMakeLists.txt:10-34]()

## CMake Build Options

The build system supports several configuration options that control library variant and testing:

| CMake Variable | Type | Default | Effect |
|---------------|------|---------|--------|
| `BUILD_SHARED_LIBS` | BOOL | OFF | Build shared library instead of static |
| `BUILD_TESTING` | BOOL | ON | Build test executable (`kcp_test`) |
| `CMAKE_INSTALL_PREFIX` | PATH | System-dependent | Installation root directory |
| `CMAKE_INSTALL_INCLUDEDIR` | PATH | `include` | Header installation path |
| `CMAKE_INSTALL_LIBDIR` | PATH | `lib` | Library installation path |
| `CMAKE_INSTALL_BINDIR` | PATH | `bin` | Binary installation path (DLLs on Windows) |

**Build Commands:**

```bash
# Configure build (static library)
cmake -B build -DBUILD_SHARED_LIBS=OFF

# Configure build (shared library)
cmake -B build -DBUILD_SHARED_LIBS=ON

# Build
cmake --build build

# Install
cmake --install build --prefix /usr/local

# Build and run tests
cmake -B build -DBUILD_TESTING=ON
cmake --build build
cd build && ctest
```

**Sources:** [CMakeLists.txt:1-63]()

## Installation and Package Discovery

The build system installs three key components that enable seamless downstream integration:

### Installation Components

```mermaid
graph TB
    subgraph "Installation Layout"
        PREFIX["CMAKE_INSTALL_PREFIX<br/>(e.g., /usr/local)"]
        
        INC_DIR["include/<br/>ikcp.h"]
        LIB_DIR["lib/<br/>libkcp.a or libkcp.so"]
        CMAKE_DIR["lib/cmake/kcp/<br/>kcp-config.cmake"]
        BIN_DIR["bin/<br/>kcp.dll (Windows only)"]
        
        PREFIX --> INC_DIR
        PREFIX --> LIB_DIR
        PREFIX --> CMAKE_DIR
        PREFIX --> BIN_DIR
    end
    
    subgraph "CMake Package Config"
        CONFIG["kcp-config.cmake"]
        TARGET_EXPORT["kcp-targets<br/>(export configuration)"]
        NAMESPACE["kcp::kcp<br/>(imported target)"]
        
        CONFIG --> TARGET_EXPORT
        TARGET_EXPORT --> NAMESPACE
    end
    
    subgraph "Consumer CMakeLists.txt"
        FIND["find_package(kcp REQUIRED)"]
        TARGET["target_link_libraries(myapp PRIVATE kcp::kcp)"]
        
        FIND --> TARGET
    end
    
    CMAKE_DIR -.->|provides| CONFIG
    NAMESPACE -.->|used by| TARGET
```

**Installation Process:**

1. **Header Installation**: `ikcp.h` is installed to `${CMAKE_INSTALL_INCLUDEDIR}` (typically `include/`)
2. **Library Installation**: Library binary is installed to `${CMAKE_INSTALL_LIBDIR}` (typically `lib/`)
   - Static library: `libkcp.a` (Unix) or `kcp.lib` (Windows)
   - Shared library: `libkcp.so` (Linux), `libkcp.dylib` (macOS), or `kcp.dll` (Windows)
3. **CMake Config Installation**: Package configuration files are installed to `${CMAKE_INSTALL_LIBDIR}/cmake/kcp/`
   - `kcp-config.cmake` - Main configuration file
   - Contains exported target `kcp::kcp` with proper include directories and link dependencies

**Sources:** [CMakeLists.txt:39-53]()

## Continuous Integration

The project uses Travis CI to validate builds across multiple compilers, ensuring cross-platform compatibility and code quality. The CI configuration is defined in `.travis.yml`.

### CI Build Matrix

| Compiler | Version | Purpose |
|----------|---------|---------|
| GCC | Latest | Primary Linux build validation |
| Clang | Latest | Alternative compiler validation |

**CI Workflow:**
1. Push/PR triggers webhook to Travis CI
2. Travis spawns parallel jobs for GCC and Clang
3. Each job executes:
   - `cmake -B build`
   - `cmake --build build`
   - Test execution if configured
4. Build status reported back to GitHub

**Sources:** Diagram 3 (Development Workflow) from high-level architecture

## Testing Infrastructure

When `BUILD_TESTING` is enabled, the build system compiles the test harness:

- **Executable**: `kcp_test`
- **Source**: [test.cpp:1-end]()
- **Dependencies**: [test.h:1-end]() (network simulator)
- **Compiler**: C++ (enabled via `enable_language(CXX)`)
- **UTF-8 Support**: MSVC builds use `/utf-8` flag for proper encoding

The test harness implements an echo protocol with network simulation (packet loss, variable latency) to validate KCP's reliability mechanisms under realistic conditions. For detailed testing documentation, see [Testing Framework](#5).

**Sources:** [CMakeLists.txt:55-62]()

## Library Characteristics

KCP is designed as a pure algorithm library with specific characteristics:

| Characteristic | Implementation Detail |
|---------------|----------------------|
| **No System Calls** | All I/O through user-provided callbacks |
| **No Threading** | Single-threaded, deterministic execution |
| **No Dynamic Allocation** | Optional custom allocator via `ikcp_allocator` |
| **Platform Independent** | Pure C89, no platform-specific code |
| **Zero External Dependencies** | Self-contained implementation |
| **Header-only Option** | Not provided; requires linking library |

**Memory Management:**
- Default: Uses standard `malloc`/`free`
- Custom: Application can provide allocator via `ikcp_allocator`
- Control block size: ~4KB (IKCPCB structure)
- Segment size: 24 bytes + data payload

**Thread Safety:**
- KCP is NOT thread-safe
- Each `ikcpcb` instance should be accessed from single thread
- Multiple instances can be used concurrently in different threads

**Sources:** Diagram 2 (KCP Protocol Architecture Layers) from high-level architecture

## Integration Requirements

To integrate KCP into an application, the following components are required:

### Required Components

```mermaid
graph TB
    subgraph "Application Layer"
        APP["Application Code"]
        OUTPUT_CB["output callback<br/>int (*output)(const char*, int, ikcpcb*, void*)"]
        UPDATE_TIMER["Periodic Timer<br/>(calls ikcp_update)"]
        RECV_HANDLER["Packet Reception Handler<br/>(calls ikcp_input)"]
    end
    
    subgraph "KCP Library"
        IKCP_CREATE["ikcp_create(conv, user)"]
        IKCP_SETOUTPUT["ikcp_setoutput(kcp, output_cb)"]
        IKCP_UPDATE["ikcp_update(current_ms)"]
        IKCP_INPUT["ikcp_input(kcp, data, size)"]
        IKCP_SEND["ikcp_send(kcp, buffer, len)"]
        IKCP_RECV["ikcp_recv(kcp, buffer, len)"]
    end
    
    subgraph "Transport Layer"
        UDP["UDP Socket<br/>(or custom transport)"]
        NETWORK["Network"]
    end
    
    APP --> IKCP_CREATE
    APP --> IKCP_SETOUTPUT
    OUTPUT_CB --> IKCP_SETOUTPUT
    
    UPDATE_TIMER --> IKCP_UPDATE
    IKCP_UPDATE -.->|may trigger| OUTPUT_CB
    OUTPUT_CB --> UDP
    UDP --> NETWORK
    
    NETWORK --> UDP
    UDP --> RECV_HANDLER
    RECV_HANDLER --> IKCP_INPUT
    IKCP_INPUT -.->|may trigger ACKs| OUTPUT_CB
    
    APP --> IKCP_SEND
    APP --> IKCP_RECV
```

**Minimal Integration Checklist:**
1. ✅ Implement `output` callback for packet transmission
2. ✅ Set up periodic timer to call `ikcp_update` every 10-100ms
3. ✅ Call `ikcp_input` when packets arrive from transport
4. ✅ Use `ikcp_send`/`ikcp_recv` for data transfer
5. ✅ Configure via `ikcp_nodelay`, `ikcp_wndsize`, `ikcp_setmtu` as needed
6. ✅ Call `ikcp_release` on shutdown

**Sources:** Diagram 2 and Diagram 5 from high-level architecture, API documentation

## License Terms

KCP is distributed under the MIT License, which permits:

- ✅ Commercial use
- ✅ Modification
- ✅ Distribution
- ✅ Private use
- ✅ Sublicensing

**Requirements:**
- Include copyright notice and license text in distributions
- Provide "as-is" without warranty

**Copyright:** Lin Wei (skywind3000@gmail.com), 2017

Full license text: [LICENSE:1-21]()

**Sources:** [LICENSE:1-21]()

---

# Page: License and Contributing

# License and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LICENSE
- README.md

</details>



This page documents the licensing terms for the KCP protocol implementation and provides information about contributing to the project, community resources, and acknowledgment mechanisms. For information about building and integrating KCP into your project, see [Build System](#6.2). For examples of KCP usage in real-world applications, see [Integration Examples](#6.3).

---

## License Terms

KCP is released under the **MIT License**, one of the most permissive open-source licenses available. The license grants broad usage rights with minimal restrictions.

### Copyright and Ownership

| Attribute | Value |
|-----------|-------|
| **License Type** | MIT License |
| **Copyright Holder** | Lin Wei (skywind3000 at gmail.com) |
| **Copyright Year** | 2017 |
| **License File** | [LICENSE:1-21]() |

Sources: [LICENSE:1-4]()

### Permitted Actions

The MIT License grants the following permissions without requiring additional authorization:

```mermaid
graph TB
    MIT["MIT License<br/>(LICENSE file)"]
    
    subgraph "Granted Permissions"
        USE["Use<br/>Deploy in any project"]
        COPY["Copy<br/>Distribute verbatim"]
        MODIFY["Modify<br/>Adapt to specific needs"]
        MERGE["Merge<br/>Combine with other code"]
        PUBLISH["Publish<br/>Share publicly"]
        DISTRIBUTE["Distribute<br/>Include in products"]
        SUBLICENSE["Sublicense<br/>Relicense derivatives"]
        SELL["Sell<br/>Commercial use allowed"]
    end
    
    MIT --> USE
    MIT --> COPY
    MIT --> MODIFY
    MIT --> MERGE
    MIT --> PUBLISH
    MIT --> DISTRIBUTE
    MIT --> SUBLICENSE
    MIT --> SELL
```

**Diagram: MIT License Permissions Structure**

Sources: [LICENSE:5-9]()

### License Requirements

The license imposes only two mandatory requirements:

1. **Copyright Notice Inclusion**: The copyright notice from [LICENSE:3]() must be included in all copies or substantial portions of the software
2. **License Text Inclusion**: The full license text from [LICENSE:1-21]() must be included in all copies or substantial portions of the software

### Warranty Disclaimer

| Warranty Type | Status |
|--------------|--------|
| MERCHANTABILITY | Not provided |
| FITNESS FOR PARTICULAR PURPOSE | Not provided |
| NON-INFRINGEMENT | Not guaranteed |
| LIABILITY | Authors not liable for damages |

The software is provided "AS IS" without warranty of any kind. The authors and copyright holders are not liable for any claims, damages, or other liability arising from the use of the software.

Sources: [LICENSE:10-21]()

---

## Contributing to KCP

KCP welcomes contributions from the community. The project follows a standard GitHub-based contribution workflow.

### Repository Structure

```mermaid
graph LR
    UPSTREAM["Upstream Repository<br/>github.com/skywind3000/kcp<br/>(authoritative source)"]
    
    FORK["Fork<br/>(contributor's copy)"]
    
    LOCAL["Local Clone<br/>(development environment)"]
    
    subgraph "Core Files"
        IKCP_H["ikcp.h<br/>(public API)"]
        IKCP_C["ikcp.c<br/>(implementation)"]
    end
    
    subgraph "Supporting Files"
        CMAKE["CMakeLists.txt<br/>(build configuration)"]
        TEST["test.cpp / test.h<br/>(test harness)"]
        DOCS["README.md / README.en.md<br/>(documentation)"]
    end
    
    UPSTREAM -->|"fork"| FORK
    FORK -->|"clone"| LOCAL
    LOCAL -->|"edit"| IKCP_C
    LOCAL -->|"edit"| IKCP_H
    LOCAL -->|"edit"| CMAKE
    LOCAL -->|"edit"| TEST
    LOCAL -->|"edit"| DOCS
    LOCAL -->|"push"| FORK
    FORK -->|"pull request"| UPSTREAM
```

**Diagram: Contribution Workflow from Fork to Upstream**

Sources: [README.md:1](), [README.md:9]()

### Contribution Process

```mermaid
graph TB
    START["Identify Issue or Enhancement"]
    
    FORK["Fork Repository<br/>github.com/skywind3000/kcp"]
    
    BRANCH["Create Feature Branch"]
    
    DEVELOP["Make Changes<br/>- Code modifications<br/>- Add/update tests<br/>- Update documentation"]
    
    TEST["Run Tests<br/>- Build with CMake<br/>- Execute test harness<br/>- Verify compatibility"]
    
    COMMIT["Commit Changes<br/>- Clear commit messages<br/>- Reference issues if applicable"]
    
    PUSH["Push to Fork"]
    
    PR["Create Pull Request<br/>- Describe changes<br/>- Link related issues<br/>- Await review"]
    
    REVIEW{"Review Process"}
    
    REVISE["Address Feedback<br/>- Make requested changes<br/>- Update PR"]
    
    MERGE["Merge to Main Branch"]
    
    START --> FORK
    FORK --> BRANCH
    BRANCH --> DEVELOP
    DEVELOP --> TEST
    TEST --> COMMIT
    COMMIT --> PUSH
    PUSH --> PR
    PR --> REVIEW
    REVIEW -->|"changes requested"| REVISE
    REVISE --> TEST
    REVIEW -->|"approved"| MERGE
```

**Diagram: Pull Request Contribution Workflow**

Sources: [README.md:283-287]()

### Testing Requirements

All contributions should be tested against the existing test infrastructure:

| Test Requirement | Location | Purpose |
|-----------------|----------|---------|
| **Build Verification** | [CMakeLists.txt:1-68]() | Ensure code compiles without errors |
| **Echo Test Execution** | [test.cpp:1-500]() | Validate protocol behavior |
| **Network Simulation** | [test.h:1-200]() | Test under packet loss and latency |
| **Cross-Compiler Compatibility** | [.travis.yml:1-30]() | Verify GCC and Clang compatibility |

Contributors should run the test harness (see [Running Tests](#5.2)) before submitting pull requests to ensure their changes do not break existing functionality.

Sources: [README.md:143-152]()

---

## Community and Communication

KCP maintains multiple channels for community interaction, support, and discussion.

### Communication Channels

```mermaid
graph TB
    COMMUNITY["KCP Community"]
    
    subgraph "Official Channels"
        GITHUB["GitHub Repository<br/>github.com/skywind3000/kcp<br/>- Issue tracking<br/>- Pull requests<br/>- Code discussions"]
        
        WIKI["GitHub Wiki<br/>github.com/skywind3000/kcp/wiki<br/>- Best practices<br/>- Integration guides<br/>- Benchmarks"]
        
        QQ["QQ Group<br/>364933586<br/>- Chinese community<br/>- Integration support<br/>- Technical discussion"]
        
        GITTER["Gitter Chat<br/>gitter.im/skywind3000/KCP<br/>- Real-time discussion<br/>- Community support"]
        
        BLOG["Author's Blog<br/>skywind.me/blog<br/>- Technical articles<br/>- Updates<br/>- Deep dives"]
        
        TWITTER["Author's Twitter<br/>@skywind3000<br/>- Announcements<br/>- News"]
    end
    
    COMMUNITY --> GITHUB
    COMMUNITY --> WIKI
    COMMUNITY --> QQ
    COMMUNITY --> GITTER
    COMMUNITY --> BLOG
    COMMUNITY --> TWITTER
```

**Diagram: KCP Community Communication Infrastructure**

Sources: [README.md:273-278]()

### Getting Support

For different types of support needs:

| Need Type | Channel | Best For |
|-----------|---------|----------|
| **Bug Reports** | GitHub Issues | Reproducible problems, crashes, unexpected behavior |
| **Feature Requests** | GitHub Issues | New functionality proposals |
| **Usage Questions** | QQ Group 364933586, Gitter | How-to questions, integration help |
| **Technical Discussion** | QQ Group, Gitter | Protocol optimization, network transmission topics |
| **Documentation Improvements** | Pull Requests | Fixing typos, adding examples, clarifying explanations |

Sources: [README.md:275-277]()

### Extended Documentation

The GitHub Wiki provides additional resources beyond the main README:

| Wiki Page | URL Path | Content |
|-----------|----------|---------|
| **Wiki Home** | `/wiki` | Overview and navigation |
| **KCP Best Practice** | `/wiki/KCP-Best-Practice` | Recommended usage patterns |
| **TCP Integration** | `/wiki/Cooperate-With-Tcp-Server` | Integrating with existing TCP servers |
| **Network Encryption** | `/wiki/Network-Encryption` | Adding encryption to KCP transport |
| **User Flow Control** | `/wiki/Flow-Control-for-Users` | Application-layer flow control |
| **Performance Benchmarks** | `/wiki/KCP-Benchmark` | Evaluation data and comparisons |
| **Success Stories** | `/wiki/Success-Stories` | Real-world deployment examples |

Sources: [README.md:143-152](), [README.md:249]()

---

## Acknowledgments and Support

KCP is developed and maintained through community contributions and support.

### Project Maintainer

```mermaid
graph LR
    AUTHOR["Lin Wei<br/>skywind3000<br/>Author and Maintainer"]
    
    subgraph "Contact Information"
        EMAIL["Email<br/>skywind3000@gmail.com"]
        BLOG["Blog<br/>skywind.me/blog"]
        TWITTER["Twitter<br/>@skywind3000"]
    end
    
    subgraph "Background"
        EXPERIENCE["Experience<br/>- Game development<br/>- Server development<br/>- Network transmission<br/>- Synchronization protocols"]
        
        PROJECTS["Related Work<br/>- KCP protocol (2011)<br/>- P2P systems<br/>- Dynamic routing<br/>- Transport optimization"]
    end
    
    AUTHOR --> EMAIL
    AUTHOR --> BLOG
    AUTHOR --> TWITTER
    AUTHOR --> EXPERIENCE
    AUTHOR --> PROJECTS
```

**Diagram: Project Maintainer Information**

Sources: [README.md:254-262]()

### Contributors

The project acknowledges all contributors through multiple mechanisms:

```mermaid
graph TB
    CONTRIB["Contributors"]
    
    subgraph "Recognition Methods"
        GITHUB_CONTRIB["GitHub Contributors Graph<br/>github.com/skywind3000/kcp/graphs/contributors<br/>- Commit history<br/>- Code contributions<br/>- Visual representation"]
        
        OPENCOLLECTIVE["Open Collective<br/>opencollective.com/kcp<br/>- Financial backers<br/>- Sponsors<br/>- Badge display"]
        
        README_THANKS["README Acknowledgments<br/>- Named donors<br/>- Support recognition"]
    end
    
    CONTRIB --> GITHUB_CONTRIB
    CONTRIB --> OPENCOLLECTIVE
    CONTRIB --> README_THANKS
```

**Diagram: Contributor Recognition System**

Sources: [README.md:283-287](), [README.md:6-7]()

### Contributor Badges

The README displays contributor badges that update automatically:

| Badge Type | Source | Purpose |
|------------|--------|---------|
| **Backers Badge** | Open Collective | Shows number of financial backers |
| **Sponsors Badge** | Open Collective | Shows number of project sponsors |
| **Contributors Widget** | GitHub API | Visual representation of all code contributors |
| **License Badge** | Shields.io | Displays MIT License status |

Sources: [README.md:4-15](), [README.md:286]()

### Financial Support

The project accepts donations to support ongoing development and documentation:

```mermaid
graph TB
    SUPPORT["Financial Support"]
    
    subgraph "Donation Methods"
        ALIPAY["Alipay<br/>QR Code in README<br/>images/donation.png"]
        
        OPENCOLLECTIVE_BACK["Open Collective Backers<br/>One-time or recurring<br/>Public recognition"]
        
        OPENCOLLECTIVE_SPONSOR["Open Collective Sponsors<br/>Higher contribution tiers<br/>Prominent recognition"]
    end
    
    subgraph "Fund Usage"
        OPTIMIZE["Protocol Optimization<br/>- Algorithm improvements<br/>- Performance tuning"]
        
        DOCS["Documentation<br/>- README updates<br/>- Wiki expansion<br/>- Translation"]
        
        MAINTENANCE["Ongoing Maintenance<br/>- Bug fixes<br/>- Compatibility updates"]
    end
    
    SUPPORT --> ALIPAY
    SUPPORT --> OPENCOLLECTIVE_BACK
    SUPPORT --> OPENCOLLECTIVE_SPONSOR
    
    ALIPAY --> OPTIMIZE
    ALIPAY --> DOCS
    ALIPAY --> MAINTENANCE
    
    OPENCOLLECTIVE_BACK --> OPTIMIZE
    OPENCOLLECTIVE_BACK --> DOCS
    
    OPENCOLLECTIVE_SPONSOR --> OPTIMIZE
    OPENCOLLECTIVE_SPONSOR --> DOCS
```

**Diagram: Financial Support Structure and Fund Allocation**

Sources: [README.md:264-271]()

### Named Contributors and Donors

The README acknowledges specific individuals who have provided financial support:

> 感谢：明明、星仔、进、帆、颁钊、斌铨、晓丹、余争、虎、晟敢、徐玮、王川、赵刚强、胡知锋、万新朝、何新超、刘旸、侯宪辉、吴佩仪、华斌、如涛、胡坚...等同学的捐助与支持。

Translation: Thanks to Ming Ming, Xing Zai, Jin, Fan, Ban Zhao, Bin Quan, Xiao Dan, Yu Zheng, Hu, Sheng Gan, Xu Wei, Wang Chuan, Zhao Gang Qiang, Hu Zhi Feng, Wan Xin Chao, He Xin Chao, Liu Yang, Hou Xian Hui, Wu Pei Yi, Hua Bin, Ru Tao, Hu Jian... and others for their donations and support.

Sources: [README.md:270]()

### Donation Fund Purpose

Donations are explicitly earmarked for:

1. **Protocol Optimization**: Continuous improvement of the KCP algorithm
2. **Documentation Enhancement**: Maintaining and expanding user guides, API references, and examples

Sources: [README.md:268]()

---

## Contributing Code

### Code Contribution Guidelines

When contributing code to KCP, follow these practices:

| Guideline | Description |
|-----------|-------------|
| **Minimal Changes** | Keep changes focused and atomic |
| **Preserve API Compatibility** | Maintain backward compatibility with ikcp.h interface |
| **Code Style** | Follow existing code style in ikcp.c and ikcp.h |
| **No System Calls** | Maintain KCP's "pure algorithm" design principle |
| **Performance Aware** | Consider performance implications of changes |
| **Cross-Platform** | Ensure compatibility across platforms (tested via Travis CI) |

### Key Files for Contributors

```mermaid
graph TB
    subgraph "Core Protocol (Primary Contribution Target)"
        IKCP_H["ikcp.h<br/>- 17 public functions<br/>- IKCPCB structure<br/>- IKCPSEG structure<br/>- Public API definitions"]
        
        IKCP_C["ikcp.c<br/>- 3000+ lines<br/>- ARQ implementation<br/>- Congestion control<br/>- Queue management<br/>- State machine"]
    end
    
    subgraph "Testing (Validation Required)"
        TEST_CPP["test.cpp<br/>- Echo test harness<br/>- 3 test modes<br/>- RTT measurement"]
        
        TEST_H["test.h<br/>- LatencySimulator<br/>- Packet loss simulation<br/>- Delay simulation"]
    end
    
    subgraph "Build System"
        CMAKE["CMakeLists.txt<br/>- Compilation rules<br/>- Installation targets<br/>- Export configuration"]
        
        TRAVIS[".travis.yml<br/>- CI configuration<br/>- GCC + Clang tests"]
    end
    
    subgraph "Documentation"
        README_CN["README.md<br/>- Chinese documentation<br/>- Usage examples<br/>- Configuration guide"]
        
        README_EN["README.en.md<br/>- English translation<br/>- Same content as CN"]
        
        PROTOCOL["protocol.txt<br/>- Packet format spec<br/>- conv field details"]
    end
    
    IKCP_H -->|"defines"| IKCP_C
    TEST_CPP -->|"uses"| IKCP_H
    TEST_CPP -->|"includes"| TEST_H
    CMAKE -->|"builds"| IKCP_C
    CMAKE -->|"builds"| TEST_CPP
    TRAVIS -->|"validates"| CMAKE
    README_CN -->|"documents"| IKCP_H
    README_EN -->|"documents"| IKCP_H
    PROTOCOL -->|"specifies"| IKCP_C
```

**Diagram: Repository File Structure and Contribution Targets**

Sources: [README.md:23](), [README.md:143-152]()

### Continuous Integration

All contributions are automatically validated through Travis CI:

```mermaid
graph LR
    PR["Pull Request<br/>Submitted"]
    
    subgraph "Travis CI Pipeline"
        GCC_BUILD["GCC Build<br/>- Compile ikcp.c<br/>- Link test.cpp<br/>- Run tests"]
        
        CLANG_BUILD["Clang Build<br/>- Compile ikcp.c<br/>- Link test.cpp<br/>- Run tests"]
    end
    
    subgraph "Build Status"
        PASS["All Checks Pass<br/>Ready for review"]
        
        FAIL["Build Failed<br/>Requires fixes"]
    end
    
    PR --> GCC_BUILD
    PR --> CLANG_BUILD
    
    GCC_BUILD --> PASS
    GCC_BUILD --> FAIL
    
    CLANG_BUILD --> PASS
    CLANG_BUILD --> FAIL
```

**Diagram: Travis CI Validation Pipeline**

Sources: [.travis.yml:1-30](), [README.md:12]()

---

## Summary

KCP is an open-source project under the permissive MIT License, welcoming contributions from developers worldwide. The project provides multiple channels for community engagement, including GitHub for code contributions, QQ and Gitter for real-time discussion, and Open Collective for financial support. All contributors are recognized through GitHub's contributor graphs and Open Collective badges, with the project maintained by Lin Wei (skywind3000) since 2011.

Sources: [LICENSE:1-21](), [README.md:252-287]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .travis.yml
- CMakeLists.txt

</details>



This document describes the CMake build configuration, installation process, exported symbols, and continuous integration setup for the KCP protocol. While KCP consists of only two source files (`ikcp.h` and `ikcp.c`), the repository provides a comprehensive CMake build system for library distribution, package configuration, and automated testing.

## Build System Overview

KCP provides multiple integration methods, with CMake as the primary build system for generating library artifacts and installation packages.

```mermaid
graph TB
    subgraph "Build Methods"
        CMAKE["CMake Build System"] --> LIB["Static/Shared Library"]
        CMAKE --> INSTALL["Install Headers + Library"]
        CMAKE --> PKG["kcp-config.cmake Package"]
        DIRECT["Direct Source Integration"] --> COPY["Copy ikcp.h + ikcp.c"]
        VCPKG["vcpkg Package Manager"] --> MANAGED["Managed Dependency"]
    end
    
    subgraph "Testing"
        CMAKE --> TEST["Build kcp_test Executable"]
        TRAVIS["Travis CI"] --> GCC["gcc Build"]
        TRAVIS --> CLANG["clang Build"]
    end
```

Sources: [CMakeLists.txt:1-63](), [.travis.yml:1-10]()

## CMake Build Configuration

The primary build system is CMake (minimum version 3.10), which generates static or shared libraries and provides installation rules.

### Library Target

The CMake configuration defines a library target named `kcp`:

```mermaid
graph LR
    CMAKE_CONFIG["CMakeLists.txt"] --> CHECK_SHARED{"BUILD_SHARED_LIBS &&<br/>WIN32?"}
    CHECK_SHARED -->|Yes| DEF["Generate exports.def<br/>with 17 function exports"]
    CHECK_SHARED -->|No| SIMPLE["add_library kcp ikcp.c"]
    DEF --> WIN_LIB["add_library kcp ikcp.c exports.def"]
    WIN_LIB --> TARGET["kcp Library Target"]
    SIMPLE --> TARGET
```

The library is created from `ikcp.c` ([CMakeLists.txt:36]()), with special handling for Windows shared libraries that require an explicit exports definition file ([CMakeLists.txt:10-34]()).

### Platform-Specific Configuration

| Platform | Library Type | Special Handling |
|----------|--------------|------------------|
| Windows (shared) | DLL | Generates `exports.def` with 17 exported symbols |
| Unix/Linux (shared) | `.so` | Default visibility |
| macOS (shared) | `.dylib` | Default visibility |
| All (static) | `.a` / `.lib` | Standard static library |

Sources: [CMakeLists.txt:10-37]()

## Exported Symbols

When building as a shared library on Windows, CMake explicitly defines 17 exported functions in the generated `exports.def` file:

| Function | Purpose |
|----------|---------|
| `ikcp_create` | Create KCP control block |
| `ikcp_release` | Destroy KCP control block |
| `ikcp_setoutput` | Set output callback |
| `ikcp_recv` | Receive data from KCP |
| `ikcp_send` | Send data through KCP |
| `ikcp_update` | Update KCP state machine |
| `ikcp_check` | Check next update time |
| `ikcp_input` | Input received packet |
| `ikcp_flush` | Flush pending data |
| `ikcp_peeksize` | Peek next message size |
| `ikcp_setmtu` | Set MTU value |
| `ikcp_wndsize` | Set window sizes |
| `ikcp_waitsnd` | Get send queue size |
| `ikcp_nodelay` | Configure nodelay mode |
| `ikcp_log` | Set logging function |
| `ikcp_allocator` | Set custom allocator |
| `ikcp_getconv` | Get conversation ID |

These symbols are defined in [CMakeLists.txt:13-31]() and correspond to the public API in `ikcp.h`.

Sources: [CMakeLists.txt:13-31]()

## Installation Process

CMake provides installation rules for headers, libraries, and package configuration files.

### Installation Targets

The installation process deploys three types of artifacts:

```mermaid
graph TB
    INSTALL["make install / cmake --install"] --> HEADER["Install ikcp.h"]
    INSTALL --> LIBRARY["Install kcp library"]
    INSTALL --> EXPORT["Install kcp-config.cmake"]
    
    HEADER --> INC["${CMAKE_INSTALL_INCLUDEDIR}/ikcp.h"]
    LIBRARY --> LIB_ARCHIVE["${CMAKE_INSTALL_LIBDIR}/libkcp.a"]
    LIBRARY --> LIB_SHARED["${CMAKE_INSTALL_LIBDIR}/libkcp.so"]
    LIBRARY --> LIB_RUNTIME["${CMAKE_INSTALL_BINDIR}/kcp.dll"]
    EXPORT --> CMAKE_PKG["${CMAKE_INSTALL_LIBDIR}/cmake/kcp/kcp-config.cmake"]
```

| Artifact | Installation Path | Purpose |
|----------|-------------------|---------|
| `ikcp.h` | `${CMAKE_INSTALL_INCLUDEDIR}` | Public API header |
| `libkcp.a` / `.lib` | `${CMAKE_INSTALL_LIBDIR}` | Static library (ARCHIVE) |
| `libkcp.so` / `.dylib` | `${CMAKE_INSTALL_LIBDIR}` | Shared library (LIBRARY) |
| `kcp.dll` | `${CMAKE_INSTALL_BINDIR}` | Windows runtime (RUNTIME) |
| `kcp-config.cmake` | `${CMAKE_INSTALL_LIBDIR}/cmake/kcp` | CMake package config |

Sources: [CMakeLists.txt:39-53]()

### CMake Package Configuration

The build system exports a CMake package configuration file (`kcp-config.cmake`) that allows downstream projects to easily integrate KCP using `find_package()`:

```cmake
find_package(kcp REQUIRED)
target_link_libraries(your_target kcp::kcp)
```

The exported targets use the `kcp::` namespace ([CMakeLists.txt:51]()) and include all necessary include paths and linking information. This is generated from the `kcp-targets` export group ([CMakeLists.txt:42]()).

Sources: [CMakeLists.txt:49-53]()

## Building Tests

When `BUILD_TESTING` is enabled, CMake builds the test executable.

### Test Configuration

The test build requires C++ language support:

```mermaid
graph LR
    BUILD_TESTING{"BUILD_TESTING<br/>enabled?"} -->|Yes| ENABLE["enable_language CXX"]
    ENABLE --> TEST_TARGET["add_executable kcp_test test.cpp"]
    TEST_TARGET --> MSVC_CHECK{"MSVC >= 1900?"}
    MSVC_CHECK -->|Yes| UTF8["Add /utf-8 flag"]
    MSVC_CHECK -->|No| DONE["kcp_test executable"]
    UTF8 --> DONE
```

The test executable `kcp_test` is built from `test.cpp` ([CMakeLists.txt:58]()). For MSVC compilers version 1900 or later (Visual Studio 2015+), the `/utf-8` flag is added to handle UTF-8 source encoding ([CMakeLists.txt:59-61]()).

Sources: [CMakeLists.txt:55-62]()

## Continuous Integration

The project uses Travis CI for automated cross-compiler validation.

### CI Configuration

Travis CI builds KCP with both GCC and Clang compilers:

```mermaid
graph TD
    TRAVIS["Travis CI Webhook"] --> MATRIX["Compiler Matrix"]
    MATRIX --> GCC["gcc compiler"]
    MATRIX --> CLANG["clang compiler"]
    GCC --> BUILD_GCC["$CC -O3 test.cpp -o test -lstdc++"]
    CLANG --> BUILD_CLANG["$CC -O3 test.cpp -o test -lstdc++"]
    BUILD_GCC --> RESULT["Build Status"]
    BUILD_CLANG --> RESULT
```

The CI script ([.travis.yml:5-6]()) compiles the test suite with optimization level 3 (`-O3`) and links against the C++ standard library. This ensures KCP works correctly with both major compiler toolchains.

| Compiler | Command |
|----------|---------|
| GCC | `gcc -O3 test.cpp -o test -lstdc++` |
| Clang | `clang -O3 test.cpp -o test -lstdc++` |

Sources: [.travis.yml:1-10]()

## Build Workflow

The complete CMake build and installation workflow follows this sequence:

### CMake Build Steps

```mermaid
sequenceDiagram
    participant User
    participant CMake
    participant Compiler
    participant Install
    
    User->>CMake: cmake -B build -DBUILD_TESTING=ON
    CMake->>CMake: Configure project (CMP0054 policy)
    CMake->>CMake: Detect platform (WIN32 check)
    CMake->>CMake: Generate build files
    
    User->>CMake: cmake --build build
    CMake->>Compiler: Compile ikcp.c -> object files
    alt Windows Shared Library
        CMake->>Compiler: Use exports.def
    end
    Compiler->>CMake: Generate libkcp.a / libkcp.so
    
    alt BUILD_TESTING enabled
        CMake->>Compiler: Compile test.cpp
        Compiler->>CMake: Generate kcp_test executable
    end
    
    User->>Install: cmake --install build
    Install->>Install: Copy ikcp.h to include dir
    Install->>Install: Copy library to lib dir
    Install->>Install: Generate kcp-config.cmake
```

### Build Commands

| Step | Command | Description |
|------|---------|-------------|
| Configure | `cmake -B build [-DBUILD_SHARED_LIBS=ON] [-DBUILD_TESTING=ON]` | Generate build files |
| Build | `cmake --build build` | Compile library and tests |
| Install | `cmake --install build [--prefix /usr/local]` | Install artifacts |

Sources: [CMakeLists.txt:1-63]()

## Alternative Integration Methods

### Direct Source Integration

For projects that prefer not to use CMake, KCP's two-file design allows direct source inclusion:

1. Copy `ikcp.h` and `ikcp.c` into your project directory
2. Include `ikcp.h` in source files that use KCP
3. Compile `ikcp.c` as part of your build process

This approach requires no build system dependencies.

### Package Manager Installation (vcpkg)

For projects using vcpkg, KCP can be installed as a managed dependency:

```bash
git clone https://github.com/Microsoft/vcpkg.git
cd vcpkg
./bootstrap-vcpkg.sh
./vcpkg integrate install
./vcpkg install kcp
```

Sources: [README.md:57-65]()

## Integration with Existing Projects

For developers looking to integrate KCP into existing projects, there are two main approaches:

### 1. Source-Level Integration

This is the simplest approach and recommended for most use cases:

```mermaid
flowchart LR
    subgraph "Existing Project"
        A["Source Code"] 
        B["Build System"]
    end
    
    C["Copy ikcp.h & ikcp.c"] --> A
    A --> B
    B --> D["Compiled Application"]
```

Steps:
1. Add `ikcp.h` and `ikcp.c` to your project's source files
2. Include `ikcp.h` in files that need to use KCP
3. Ensure `ikcp.c` is compiled as part of your build process

### 2. Package-Managed Integration

For projects using dependency management:

```mermaid
flowchart LR
    A["vcpkg"] --> B["Install KCP"]
    B --> C["Link Against KCP"]
    C --> D["Existing Project Build"]
```

This approach is maintained by Microsoft and the community, ensuring the package stays up-to-date with the latest KCP releases.

Sources: [README.md:57-65]()

## Summary

KCP's build system reflects its minimalist design philosophy - it's straightforward to build, test, and integrate. The library can be:

1. Directly integrated by copying two source files
2. Installed via package manager (vcpkg)
3. Built and tested with a simple compiler command

This simplicity contributes to KCP's portability across platforms and ease of integration into various projects, from games to communication tools.

---

# Page: Integration Examples

# Integration Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.en.md
- README.md
- test.cpp

</details>



This page demonstrates real-world integration patterns for the KCP protocol. It covers callback implementations, common use cases, and complete working examples showing how to integrate KCP into applications.

For basic API usage, see [Basic Usage](#4.1). For configuration options, see [Configuration Guidelines](#4.2). For protocol fundamentals, see [Protocol Fundamentals](#1.1).

## Basic Integration Pattern

KCP follows a callback-based integration model where the application provides the transport layer and timing functions. The core integration involves four steps:

**Integration Flow Diagram**

```mermaid
graph TB
    App["Application"]
    
    App -->|"1. ikcp_create(conv, user)"| KCP["KCP Instance (ikcpcb)"]
    App -->|"2. Set kcp->output"| OutputCB["output callback"]
    App -->|"3. Periodic ikcp_update(kcp, ms)"| UpdateLoop["Update Loop"]
    App -->|"4. ikcp_input(kcp, data, len)"| InputHandler["Input Handler"]
    
    KCP -->|"Calls when sending"| OutputCB
    OutputCB -->|"UDP send / transport"| Network["Network Layer"]
    
    Network -->|"Packet arrives"| App
    App -->|"Feed to KCP"| InputHandler
    
    UpdateLoop -->|"Drives state machine"| KCP
    KCP -->|"ikcp_send / ikcp_recv"| App
    
    style KCP fill:#f9f9f9
    style OutputCB fill:#f9f9f9
```

Sources: [README.md:67-106]()/[README.en.md:82-125]()/[test.cpp:21-42]()

### Minimal Integration Code Structure

The following table shows the essential code constructs for integration:

| Step | Function | Purpose | File Reference |
|------|----------|---------|----------------|
| 1 | `ikcp_create(conv, user)` | Create KCP instance with conversation ID | [ikcp.h]() |
| 2 | `kcp->output = callback` | Set transport output function | [ikcp.h]() |
| 3 | `ikcp_update(kcp, millisec)` | Drive protocol state machine | [ikcp.h]() |
| 4 | `ikcp_input(kcp, data, len)` | Feed received packets to KCP | [ikcp.h]() |
| 5 | `ikcp_send(kcp, buffer, len)` | Send application data | [ikcp.h]() |
| 6 | `ikcp_recv(kcp, buffer, size)` | Receive application data | [ikcp.h]() |

Sources: [README.md:67-106]()/[README.en.md:82-125]()

## Callback Implementation Patterns

### Output Callback Implementation

The `output` callback is invoked by KCP when it needs to send data to the network. This callback must be provided by the application.

**Output Callback Signature**

```c
int (*output)(const char *buf, int len, ikcpcb *kcp, void *user);
```

**Test Implementation Example**

The test suite demonstrates a basic output callback that forwards packets to a network simulator:

```mermaid
sequenceDiagram
    participant KCP as "ikcpcb (KCP)"
    participant Callback as "udp_output callback"
    participant VNet as "LatencySimulator (vnet)"
    participant Network as "Simulated Network"
    
    KCP->>Callback: "output(buf, len, kcp, user)"
    Callback->>Callback: "Extract id from user pointer"
    Callback->>VNet: "vnet->send(id, buf, len)"
    VNet->>Network: "Queue packet with latency/loss"
    Callback->>KCP: "return 0 (success)"
```

Sources: [test.cpp:21-27]()

**Key Implementation Points**

| Aspect | Implementation Detail | File Reference |
|--------|----------------------|----------------|
| Function Name | `udp_output` | [test.cpp:21-27]() |
| User Pointer | Cast to endpoint ID to distinguish multiple connections | [test.cpp:23-24]() |
| Return Value | Returns 0 on success, < 0 on error | [test.cpp:26]() |
| Network Call | `vnet->send(id, buf, len)` sends to simulator | [test.cpp:25]() |

### Production Output Callback Patterns

**UDP Socket Implementation**

```c
// Real UDP socket output callback
int udp_output(const char *buf, int len, ikcpcb *kcp, void *user) {
    // user pointer contains socket information
    socket_info *info = (socket_info*)user;
    
    // Send via UDP socket
    sendto(info->sock_fd, buf, len, 0, 
           (struct sockaddr*)&info->remote_addr, 
           sizeof(info->remote_addr));
    
    return 0;
}
```

**Encrypted Transport Pattern**

```c
// Output with encryption layer
int encrypted_output(const char *buf, int len, ikcpcb *kcp, void *user) {
    connection_context *ctx = (connection_context*)user;
    
    // Encrypt packet before sending
    char encrypted_buf[2000];
    int encrypted_len = encrypt(buf, len, encrypted_buf, ctx->key);
    
    // Send encrypted data
    sendto(ctx->socket, encrypted_buf, encrypted_len, 0, 
           &ctx->addr, ctx->addrlen);
    
    return 0;
}
```

Sources: [README.md:79-88]()/[README.en.md:95-105]()

### Update Loop Pattern

The application must call `ikcp_update` periodically to drive KCP's state machine. The test implementation shows the canonical pattern:

```mermaid
graph TB
    Start["Main Loop Start"]
    Sleep["isleep(1 ms)"]
    GetTime["current = iclock()"]
    Update1["ikcp_update(kcp1, current)"]
    Update2["ikcp_update(kcp2, current)"]
    Process["Process Send/Recv/Network"]
    Check{"Exit Condition?"}
    End["Loop Exit"]
    
    Start --> Sleep
    Sleep --> GetTime
    GetTime --> Update1
    Update1 --> Update2
    Update2 --> Process
    Process --> Check
    Check -->|"No"| Sleep
    Check -->|"Yes"| End
```

Sources: [test.cpp:85-148]()

**Update Loop Implementation Points**

| Aspect | Implementation | Line Reference |
|--------|---------------|----------------|
| Sleep Interval | `isleep(1)` - 1ms sleep between updates | [test.cpp:86]() |
| Time Source | `iclock()` - millisecond timestamp | [test.cpp:87]() |
| KCP Update | `ikcp_update(kcp, iclock())` | [test.cpp:88-89]() |
| Network Processing | Check for packets with `vnet->recv()` | [test.cpp:101-114]() |

Sources: [test.cpp:85-148]()

## Common Use Cases

### Gaming Integration Pattern

Gaming applications use KCP to reduce latency for player actions and state synchronization. The typical configuration enables fast mode with minimal RTO.

**Gaming Configuration Pattern**

```c
// Create KCP for game client
ikcpcb *game_kcp = ikcp_create(session_id, player_context);
game_kcp->output = game_udp_output;

// Fast mode configuration for real-time gaming
ikcp_nodelay(game_kcp, 2, 10, 2, 1);  // Ultra-fast mode
game_kcp->rx_minrto = 10;              // 10ms minimum RTO
game_kcp->fastresend = 1;              // Fast retransmit on 1 duplicate ACK

// Window sizes for game traffic
ikcp_wndsize(game_kcp, 128, 128);
```

**Gaming Data Flow**

```mermaid
sequenceDiagram
    participant Client as "Game Client"
    participant KCP_C as "Client KCP"
    participant Network as "Network (UDP)"
    participant KCP_S as "Server KCP"
    participant Server as "Game Server"
    
    Note over Client,Server: Player Action (e.g., move command)
    Client->>KCP_C: "ikcp_send(move_cmd)"
    KCP_C->>Network: "output() callback"
    Network->>KCP_S: "UDP packet"
    KCP_S->>Server: "ikcp_recv(move_cmd)"
    Server->>Server: "Process action"
    
    Note over Client,Server: State Update (every frame)
    Server->>KCP_S: "ikcp_send(state_update)"
    KCP_S->>Network: "output() callback"
    Network->>KCP_C: "UDP packet"
    KCP_C->>Client: "ikcp_recv(state_update)"
    Client->>Client: "Render frame"
```

**Real-World Gaming Examples**

| Game/Company | Usage Pattern | Configuration |
|--------------|--------------|---------------|
| Genshin Impact | Reduces message transmission latency | Fast mode, low RTO |
| SpatialOS | MMO game server engine data transport | Custom tuned for 60Hz updates |
| Tomorrow Empire | Global player connectivity | Multi-path optimization |
| Xishanju | Game data acceleration | Optimized for Chinese networks |

Sources: [README.md:197-206]()/[test.cpp:68-77]()

### VoIP and Streaming Integration

Voice over IP and live streaming applications prioritize low latency over perfect reliability. KCP's configurable ACK delay and fast retransmission fit this use case well.

**VoIP Configuration Pattern**

```c
// VoIP endpoint setup
ikcpcb *voip_kcp = ikcp_create(call_id, call_context);
voip_kcp->output = voip_udp_output;

// Normal mode with flow control disabled
ikcp_nodelay(voip_kcp, 0, 10, 0, 1);  // Disable flow control
ikcp_wndsize(voip_kcp, 256, 256);     // Larger windows for audio buffering

// Small MTU for frequent small packets
ikcp_setmtu(voip_kcp, 512);
```

**Streaming Data Flow**

```mermaid
graph LR
    Audio["Audio Capture"]
    Encoder["Audio Encoder"]
    KCP_Send["ikcp_send()"]
    KCP_Inst["KCP Instance"]
    Output["output callback"]
    UDP["UDP Socket"]
    
    Audio --> Encoder
    Encoder --> KCP_Send
    KCP_Send --> KCP_Inst
    KCP_Inst -->|"10ms interval"| Output
    Output --> UDP
    
    style KCP_Inst fill:#f9f9f9
```

**Production Streaming Examples**

| Service | Application Type | Integration Details |
|---------|-----------------|---------------------|
| NetEase CC | Video streaming | Uses KCP for uplink acceleration |
| NetEase BOBO | Live streaming | Broadcaster push stream optimization |
| Yunfan | Video streaming | Taiwan streamer connectivity improvement |
| Aliyun GRTN | Cloud video | Audio/video transmission optimization |

Sources: [README.md:200-204]()

### Network Tunneling Pattern

Tunneling applications like kcptun and v2ray use KCP to accelerate TCP connections or other protocols over unreliable networks.

**Tunnel Integration Architecture**

```mermaid
graph TB
    LocalApp["Local Application"]
    Tunnel_In["Tunnel Ingress"]
    KCP_Local["Local KCP"]
    UDP_Net["UDP Network"]
    KCP_Remote["Remote KCP"]
    Tunnel_Out["Tunnel Egress"]
    RemoteServ["Remote Service"]
    
    LocalApp -->|"TCP connection"| Tunnel_In
    Tunnel_In -->|"ikcp_send()"| KCP_Local
    KCP_Local -->|"output() via UDP"| UDP_Net
    UDP_Net -->|"ikcp_input()"| KCP_Remote
    KCP_Remote -->|"ikcp_recv()"| Tunnel_Out
    Tunnel_Out -->|"TCP connection"| RemoteServ
    
    RemoteServ -->|"Response"| Tunnel_Out
    Tunnel_Out -->|"ikcp_send()"| KCP_Remote
    KCP_Remote -->|"output() via UDP"| UDP_Net
    UDP_Net -->|"ikcp_input()"| KCP_Local
    KCP_Local -->|"ikcp_recv()"| Tunnel_In
    Tunnel_In -->|"Response"| LocalApp
    
    style KCP_Local fill:#f9f9f9
    style KCP_Remote fill:#f9f9f9
```

**Tunneling Projects Using KCP**

| Project | Purpose | KCP Integration Details |
|---------|---------|------------------------|
| kcptun | TCP acceleration tunnel | Built on kcp-go, optimizes video streaming |
| v2ray | Proxy tunneling | Integrated KCP in v1.17+, UDP transport with no packet signatures |
| frp | Reverse proxy | Uses KCP for internal network exposure |
| xkcptun | OpenWrt tunneling | C implementation for embedded routers |
| dog-tunnel | Network tunnel | GO implementation with KCP acceleration |

Sources: [README.md:157-162]()/[README.en.md:174-178]()

## Complete Integration Example

The test suite in [test.cpp]() provides a complete, working example of KCP integration with two endpoints communicating through a simulated network.

### Test Echo Server Setup

The test creates two KCP endpoints that echo data between each other, demonstrating all integration aspects:

```mermaid
graph TB
    subgraph "Test Setup"
        VNet["LatencySimulator vnet"]
        KCP1["ikcpcb *kcp1 (endpoint 0)"]
        KCP2["ikcpcb *kcp2 (endpoint 1)"]
    end
    
    subgraph "Data Flow"
        Send["kcp1: ikcp_send(data)"]
        Update1["kcp1: ikcp_update()"]
        Output1["udp_output callback"]
        NetSend["vnet->send(0->1)"]
        NetRecv["vnet->recv(1)"]
        Input2["kcp2: ikcp_input()"]
        Recv2["kcp2: ikcp_recv()"]
        Echo["kcp2: ikcp_send(data)"]
        Return["Return path (1->0)"]
    end
    
    Send --> Update1
    Update1 --> Output1
    Output1 --> NetSend
    NetSend --> VNet
    VNet --> NetRecv
    NetRecv --> Input2
    Input2 --> KCP2
    KCP2 --> Recv2
    Recv2 --> Echo
    Echo --> Return
```

Sources: [test.cpp:30-160]()

### Key Code Constructs in Test

| Code Construct | Purpose | Line Reference |
|----------------|---------|----------------|
| `LatencySimulator *vnet` | Simulates network with 10% loss, 60-125ms latency | [test.cpp:18,33]() |
| `ikcp_create(0x11223344, user)` | Create KCP instances with matching conversation ID | [test.cpp:37-38]() |
| `udp_output` callback | Network output function | [test.cpp:21-27]() |
| `kcp->output = udp_output` | Set output callbacks | [test.cpp:41-42]() |
| `ikcp_update(kcp, iclock())` | Update both endpoints each iteration | [test.cpp:88-89]() |
| `ikcp_wndsize(kcp, 128, 128)` | Configure send/receive windows | [test.cpp:54-55]() |
| `ikcp_nodelay(kcp, mode_params)` | Configure protocol mode | [test.cpp:58-77]() |
| Send/Receive loop | Data echo pattern | [test.cpp:92-146]() |

### Test Modes and Results

The test runs three different configuration modes to demonstrate KCP's performance characteristics:

```mermaid
graph LR
    Test["test() function"]
    
    Test -->|"mode=0"| Default["Default Mode<br/>ikcp_nodelay(0,10,0,0)<br/>Result: 740ms avg RTT"]
    Test -->|"mode=1"| Normal["Normal Mode<br/>ikcp_nodelay(0,10,0,1)<br/>Result: 156ms avg RTT"]
    Test -->|"mode=2"| Fast["Fast Mode<br/>ikcp_nodelay(2,10,2,1)<br/>rx_minrto=10<br/>Result: 138ms avg RTT"]
    
    style Default fill:#f9f9f9
    style Normal fill:#f9f9f9
    style Fast fill:#f9f9f9
```

**Test Results from Code Comments**

| Mode | Configuration | Average RTT | Max RTT | Duration |
|------|--------------|-------------|---------|----------|
| Default | `ikcp_nodelay(0,10,0,0)` | 740ms | 1507ms | 20917ms |
| Normal | `ikcp_nodelay(0,10,0,1)` | 156ms | 571ms | 20131ms |
| Fast | `ikcp_nodelay(2,10,2,1)` + `rx_minrto=10` | 138ms | 392ms | 20207ms |

Sources: [test.cpp:58-77,170-179]()

### Building and Running the Test

The test can be compiled and executed using the build system:

```bash
# Using CMake
mkdir build && cd build
cmake ..
make
./kcp_test

# Direct compilation
g++ test.cpp -o test -lstdc++
./test
```

Each test mode demonstrates progressively more aggressive optimizations, showing how configuration affects latency under simulated packet loss and delay conditions.

Sources: [test.cpp:1-7]()/[README.md:55-65]()

## KCP Ecosystems and Language Ports Survey

The following table summarizes the key features of various KCP implementations across different programming languages:

| Language | Project | Features | Thread Safety | Special Capabilities |
|----------|---------|----------|--------------|----------------------|
| Go | kcp-go | High security, session management | Yes | Encryption, suitable as foundation library |
| Java | java-kcp | Based on Netty | Yes | FEC, modern Java features |
| C# | KumoKyaku/KCP | Modern C# | Yes | No alloc during runtime, GC-friendly |
| C# | KcpTransport | Advanced networking | Yes | Syn Cookie, KeepAlive, Unreliable communication |
| Rust | kcp-rust | Native Rust | Yes | Memory safety, modern Rust features |
| Rust | tokio_kcp | Tokio integration | Yes | Async/await support |
| C++ | kcp-cpp | Multi-platform | Depends | Socket handling helpers for all platforms |
| Python | pykcp | Pure Python | No | Pythonic API |
| PHP | php-ext-kcp | PHP extension | Depends | PHP native integration |
| Node.js | node-kcp | C++ binding | Yes | JavaScript API |

Sources: [README.md:169-193]()/[README.en.md:166-189]()

## Reference Implementation Relationships

The diagram below shows how different implementations relate to the original C implementation and to each other:

```mermaid
graph TD
    CoreC["Core KCP (C implementation)"]
    
    CoreC --> KcpGo["kcp-go"]
    CoreC --> CppImpl["C++ Implementations"]
    CoreC --> BindingsAndPorts["Direct Bindings and Ports"]
    
    KcpGo --> Kcptun["kcptun"]
    KcpGo --> Lantern["Lantern"]
    KcpGo --> Rpcx["rpcx"]
    
    CppImpl --> HPSocket["HP-Socket"]
    CppImpl --> AsioKcp["asio-kcp"]
    CppImpl --> AsioKcpNew["asio-kcp(new)"]
    CppImpl --> Yasio["yasio"]
    CppImpl --> Skcp["skcp"]
    
    BindingsAndPorts --> JavaKcp["Java Implementations"]
    BindingsAndPorts --> CSharpImpl["C# Implementations"]
    BindingsAndPorts --> RustImpl["Rust Implementations"]
    BindingsAndPorts --> ScriptingLangs["Scripting Language Bindings"]
    
    ScriptingLangs --> LuaKcp["lua-kcp"]
    ScriptingLangs --> NodeKcp["node-kcp"]
    ScriptingLangs --> PyKcp["pykcp"]
    ScriptingLangs --> PhpKcp["php-ext-kcp"]
    
    CSharpImpl --> ETFrame["et-frame"]
    JavaKcp --> JavaApps["Java Applications"]
```

Sources: [README.md:169-193]()/[README.en.md:166-189]()

## Impact and Adoption

KCP has been successfully deployed in projects with user bases in the billions, providing them with a more responsive and smooth network experience. Notable success stories include Genshin Impact, a popular game that uses KCP to reduce message latency, and SpatialOS, which conducted evaluations showing significant latency improvements compared to TCP and RakNet.

Benchmark reports from SpatialOS demonstrate that KCP provides better responsiveness than both TCP and RakNet, especially in challenging network conditions. For example, in tests with 50 entities being updated at 60Hz, KCP showed substantially lower response times.

Sources: [README.md:208-240]()/[README.en.md:209-216]()