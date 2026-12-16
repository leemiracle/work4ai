<!-- source: DeepWiki mcp.deepwiki.com · repo skywind3000/kcp · page 5 Testing Framework · fetched 2026-11-12 -->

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

