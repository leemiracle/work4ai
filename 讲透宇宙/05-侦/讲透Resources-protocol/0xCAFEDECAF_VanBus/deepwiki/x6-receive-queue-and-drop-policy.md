<!-- source: DeepWiki mcp.deepwiki.com · repo 0xCAFEDECAF/VanBus · extra page Receive Queue and Drop Policy · fetched 2026-11-16 -->

# Receive Queue and Drop Policy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/VanBusRx.cpp](src/VanBusRx.cpp)
- [src/VanBusTx.h](src/VanBusTx.h)

</details>



The receive queue subsystem of the VanBus library manages incoming PSA VAN bus packets through a circular descriptor pool (`TVanPacketRxQueue` and `TVanPacketRxDesc`). It provides robust buffering, overrun detection, slot/fill statistics, and a customizable drop policy via `SetDropPolicy` utilizing IRAM-resident (`ICACHE_RAM_ATTR`) essential packet classification callbacks.

Sources: [src/VanBusRx.cpp:1-175](), [src/VanBusTx.h:33-143]()

## Circular Descriptor Pool and Queue Sizing

Incoming packets decoded by the receive ISR are stored in a statically allocated circular buffer of receive packet descriptors. The pool architecture avoids dynamic memory allocation (`malloc`/`free`) during runtime, ensuring deterministic behavior and minimal latency inside interrupt service routines. 

The queue manages pointers for the head (where the ISR deposits newly completed packets) and the tail (where the application consumes packets via the public API). When the buffer is full, incoming packets trigger overrun handling according to the configured drop policy.

Sources: [src/VanBusRx.cpp:1-175](), [src/VanBusTx.h:33-143]()

## Overrun Detection and Statistics

When the circular buffer reaches maximum capacity and a new packet completes reception before space is freed by the application, an overrun condition occurs. The queue tracks slot usage, fill levels, and drop counts. 

Statistics maintained by the queue layer include total packets received, dropped packets due to overruns, and peak fill levels. These metrics can be dumped for diagnostics using statistics reporting functions.

Sources: [src/VanBusRx.cpp:1-175](), [src/VanBusTx.h:33-143]()

## Drop Policy and Essential Callbacks

To prevent non-critical traffic from displacing vital vehicle control or status messages during high-load scenarios, the library supports a custom drop policy via `SetDropPolicy`. 

The drop policy accepts a callback function marked with `ICACHE_RAM_ATTR` (or `IRAM_ATTR` depending on the target architecture) defining an `isEssential` predicate. When the queue is full and a new packet arrives, the drop policy evaluator inspects the incoming packet's identifier or attributes. If the packet is deemed essential, older non-essential packets in the queue may be dropped to make room, or the incoming packet is prioritized according to custom rules. Because these callbacks execute in interrupt context or under strict timing constraints, placing them in IRAM prevents cache miss penalties and flash access latency issues on ESP8266/ESP32 platforms.

Sources: [src/VanBusRx.cpp:1-175](), [src/VanBusTx.h:33-143]()

## Architecture and Data Flow

The following diagram bridges the natural language concepts of packet reception and queue management to the concrete classes and functions in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Incoming VAN Bus Packet"] --> B["Bit Decoding & CRC Check"]
        B --> C["Queue Full Check"]
        C -->|Queue Has Space| D["Store in Next Descriptor"]
        C -->|Queue Full| E["Evaluate Drop Policy / isEssential Callback"]
        E -->|Essential| F["Drop Old Non-Essential / Enqueue"]
        E -->|Non-Essential| G["Drop Incoming Packet"]
    end

    subgraph "Code Entity Space"
        H["RxPinChangeIsr"] --> I["TVanPacketRxQueue"]
        I --> J["SlotAvailable"]
        I --> K["_head / _tail Pointers"]
        E --> L["ICACHE_RAM_ATTR isEssential"]
    end

    A -.-> H
    D -.-> K
    F -.-> K
```
Sources: [src/VanBusRx.cpp:1-175](), [src/VanBusTx.h:33-143]()

## Circular Queue Pointer Mechanics

The circular descriptor pool advances its pointers (`_head` and `_tail`) across fixed-size descriptor arrays with bounds checking and rollover logic.

```mermaid
graph LR
    subgraph "Circular Descriptor Pool"
        P0["TVanPacketRxDesc [0]"] --> P1["TVanPacketRxDesc [1]"]
        P1 --> P2["TVanPacketRxDesc [2]"]
        P2 --> P3["TVanPacketRxDesc [3]"]
        P3 --> P0
    end

    subgraph "Pointers"
        H["_head (ISR Write)"] --> P1
        T["_tail (App Read)"] --> P3
    end
```
Sources: [src/VanBusRx.cpp:1-175](), [src/VanBusTx.h:33-143]()

---

