<!-- source: DeepWiki mcp.deepwiki.com · repo skywind3000/kcp · page 4 Usage Guide · fetched 2026-11-12 -->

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

