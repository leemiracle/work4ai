<!-- source: DeepWiki mcp.deepwiki.com · repo 0xCAFEDECAF/VanBus · page 2 Library Core (src/) · fetched 2026-11-16 -->

# Library Core (src/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/VanBus.h](src/VanBus.h)
- [src/VanBusRx.h](src/VanBusRx.h)
- [src/VanBusTx.h](src/VanBusTx.h)

</details>



The `src/` directory contains the core implementation of the VanBus library, providing packet reception, packet transmission, and a unified facade interface for ESP8266 and ESP32 platforms. 

This page provides a high-level overview of the library's core components and public API surface. For detailed technical mechanisms, refer to the child pages:
- [Receiver: VanBusRx](#2.1)
- [Transmitter: VanBusTx](#2.2)
- [Platform Abstraction (ESP8266 vs ESP32)](#2.3)

---

## 1. Unified API Facade (`VanBus.h`)

The public entry point for sketches is `VanBus.h`, which defines the `TVanBus` class [src/VanBus.h:35-85](). Rather than requiring users to interact separately with the receiver and transmitter subsystems, `TVanBus` (instantiated as the global `VanBus` object) aggregates configuration, status dumping, reception polling, and packet transmission into a single interface [src/VanBus.h:35-85]().

```mermaid
graph TD
    UserSketch["User Sketch"] -->|Calls methods on| TVanBus["TVanBus (VanBus.h)"]
    TVanBus -->|Delegates RX| TVanPacketRxQueue["TVanPacketRxQueue (VanBusRx.h)"]
    TVanBus -->|Delegates TX| TVanPacketTxQueue["TVanPacketTxQueue (VanBusTx.h)"]
```
*Figure 1: Relationship between the user sketch, the `TVanBus` facade, and underlying subsystems.*

Sources: `[src/VanBus.h:35-85]()`

---

## 2. Reception Subsystem (`VanBusRx`)

The reception subsystem handles asynchronous bit-level capture of Enhanced Manchester-coded packets from the VAN bus via GPIO edge interrupts, decodes byte streams, checks and repairs cyclic redundancy checks (CRCs), and manages a circular drop-policy-aware packet queue.

For deep technical details on interrupt routines, bit timings, CRC repair logic, and queue drop policies, see [Receiver: VanBusRx](#2.1).

```mermaid
graph LR
    VanBusRxPin["VanBusRx Setup"] --> RxPinChangeIsr["RxPinChangeIsr Edge Interrupt"]
    RxPinChangeIsr --> TVanPacketRxQueue["TVanPacketRxQueue TVanPacketRxDesc"]
    TVanPacketRxQueue --> UserReceive["VanBus.Receive()"]
```
*Figure 2: Data flow from physical pin transitions to application-level packet consumption.*

Sources: `[src/VanBusRx.h:172-200]()`

---

## 3. Transmission Subsystem (`VanBusTx`)

The transmission subsystem provides facilities for queuing and transmitting packets onto the VAN bus. It handles packet preparation (packet ID encoding, command flags, CRC generation, and bit stuffing) as well as cycle-accurate bit-banging via timer interrupts (`SendBitIsr`), bus arbitration, collision detection, and inter-frame spacing (IFS) management.

For implementation details on packet serialization, bit stuffing, retry logic, and collision counters, see [Transmitter: VanBusTx](#2.2).

Sources: `[src/VanBusTx.h:33-141]()`

---

## 4. Platform Abstraction Layer

The library supports both ESP8266 and ESP32 architectures through conditional compilation, abstracting platform-specific hardware timers, memory placement attributes (`IRAM_ATTR` / `ICACHE_RAM_ATTR`), and CPU cycle-counting macros [src/VanBusRx.h:60-70]().

For details on how platform-specific timer drivers and fast GPIO operations are implemented across ESP-IDF versions, see [Platform Abstraction (ESP8266 vs ESP32)](#2.3).

Sources: `[src/VanBusRx.h:60-70]()`

---

