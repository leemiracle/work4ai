<!-- source: DeepWiki mcp.deepwiki.com · repo skywind3000/kcp · page 2 API Reference · fetched 2026-11-12 -->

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

