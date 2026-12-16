<!-- source: DeepWiki mcp.deepwiki.com · repo skywind3000/kcp · page 1 Overview · fetched 2026-11-12 -->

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

