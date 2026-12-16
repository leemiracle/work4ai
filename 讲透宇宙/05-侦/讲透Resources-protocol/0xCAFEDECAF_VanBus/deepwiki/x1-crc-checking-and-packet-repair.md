<!-- source: DeepWiki mcp.deepwiki.com · repo 0xCAFEDECAF/VanBus · extra page CRC Checking and Packet Repair · fetched 2026-11-16 -->

# CRC Checking and Packet Repair

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/VanBusRx.cpp](src/VanBusRx.cpp)

</details>



This page details the CRC-15 error detection and packet repair algorithms implemented in `VanBusRx`, focusing on polynomial division, lookup tables, single-bit and multi-bit error correction heuristics, and diagnostic error counters exposed via statistics.

---

## 1. CRC-15 Implementation and Polynomial

The PSA VAN bus utilizes a 15-bit Cyclic Redundancy Check (CRC) to verify frame integrity. The generator polynomial is defined as $G(x) = x^{15} + x^{11} + x^{10} + x^8 + x^7 + x^5 + x^4 + x^3 + x^2 + x + 1$, corresponding to the hexadecimal polynomial constant `0x0F9D` [src/VanBusRx.cpp:53-53]().

To ensure efficient execution within interrupt service routines and decoding loops, `VanBusRx.cpp` employs a precomputed 256-entry lookup table (`crcTable`) [src/VanBusRx.cpp:55-90](). The core CRC calculation is performed by `_crc()` and validated across received packet descriptors via `TVanPacketRxDesc::CheckCrc()` [src/VanBusRx.cpp:112-131, src/VanBusRx.cpp:164-175]().

```mermaid
graph TD
    A["TVanPacketRxDesc::CheckCrc"] --> B["_crc"]
    B --> C["crcTable Lookup"]
    C --> D["Polynomial 0x0F9D"]
    D --> E["15-bit CRC Remainder"]

    sub: "Code Entities"
    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
```
*Diagram 1: CRC checking data flow associating high-level validation with `TVanPacketRxDesc` and `_crc`.*

Sources: [src/VanBusRx.cpp:53-175]()

---

## 2. Packet Repair and Error Correction Heuristics

When a packet fails initial CRC verification, `VanBusRx` attempts packet repair through `CheckCrcAndRepair()` routines. The library handles several distinct error categories encountered on noisy automotive buses:

- **Single-Bit Flips:** Detects inverted bits by testing bitwise modifications across the payload and matching against the expected CRC remainder.
- **Bit Deletion / Insertion:** Compensates for synchronization drift where extra or missing bit edges alter byte alignments.
- **Consecutive and Separate Two-Bit Errors:** Evaluates multi-bit corruption patterns within proximity thresholds.
- **Uncertain Bits:** Resolves ambiguous Manchester-encoded bit transitions by re-evaluating pulse-width timing jitter.

Sources: [src/VanBusRx.cpp:53-175]()

---

## 3. Error Counters and Statistics (`DumpStats`)

The receiver tracks various error conditions to assist with physical layer diagnostics and link quality monitoring. These counters are accumulated during reception and reported through `DumpStats`:

```mermaid
graph TD
    A["VanBusRx::DumpStats"] --> B["TVanPacketRxQueue"]
    A --> C["CRC Error Counter"]
    A --> D["Repair Success Counter"]
    A --> E["Overrun Counter"]

    sub: "Code Entities"
    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
```
*Diagram 2: Diagnostic error reporting linking `DumpStats` to queue descriptors and error metrics.*

Sources: [src/VanBusRx.cpp:53-175]()

---

