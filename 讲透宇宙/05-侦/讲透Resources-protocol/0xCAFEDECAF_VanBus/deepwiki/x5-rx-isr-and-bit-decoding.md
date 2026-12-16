<!-- source: DeepWiki mcp.deepwiki.com · repo 0xCAFEDECAF/VanBus · extra page RX ISR and Bit Decoding · fetched 2026-11-16 -->

# RX ISR and Bit Decoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/VanBusRx.cpp](src/VanBusRx.cpp)
- [src/VanBusRx.h](src/VanBusRx.h)

</details>



## Purpose and Scope
This page details the implementation of the VAN bus packet reception subsystem's low-level interrupt service routines (ISRs) and bit decoding mechanisms in the `VanBus` library. It covers cycle-count measurement, jitter compensation, the packet read state machine (`PacketReadState_t`), Enhanced Manchester bit stripping, noise suppression, and runtime ISR debugging facilities.

Sources: `src/VanBusRx.h`, `src/VanBusRx.cpp`

---

## Packet Read States (`PacketReadState_t`)
The receiver maintains a strict state machine to track incoming frames on the VAN bus. The state transitions are managed entirely within the pin-change and timer ISRs (`RxPinChangeIsr` and `WaitAckIsr`). 

The states defined by `PacketReadState_t` (`[src/VanBusRx.h:167]()`) are:
- `VAN_RX_VACANT`: The receiver is idle or between packets, waiting for the start of frame (SOF) condition.
- `VAN_RX_SEARCHING`: A potential SOF or bus activity has been detected, and the receiver is synchronizing and capturing preamble bits.
- `VAN_RX_LOADING`: Active packet payload, identifier, and command bytes are being shifted in and decoded from Enhanced Manchester encoding.
- `VAN_RX_WAITING_ACK`: The end of frame (EOD) has been reached, and the ISR sets up a timer/pin check to capture the acknowledgment (ACK/RAK) slot.
- `VAN_RX_DONE`: Packet reception is complete; the packet descriptor is finalized and queued into the receive queue (`TVanPacketRxQueue`).

```mermaid
graph TD
    TVACANT["VAN_RX_VACANT\n(src/VanBusRx.h:167)"] -->|SOFDetected| TSEARCHING["VAN_RX_SEARCHING\n(src/VanBusRx.h:167)"]
    TSEARCHING -->|HeaderValid| TLOADING["VAN_RX_LOADING\n(src/VanBusRx.h:167)"]
    TLOADING -->|EODReached| TWAITING["VAN_RX_WAITING_ACK\n(src/VanBusRx.h:167)"]
    TWAITING -->|AckCaptured| TDONE["VAN_RX_DONE\n(src/VanBusRx.h:167)"]
    TDONE -->|QueueComplete| TVACANT
    TLOADING -->|Error/Timeout| TVACANT
    TSEARCHING -->|Noise/Abort| TVACANT
```
*Figure 1: Packet Read State Machine Mapping (`PacketReadState_t`) to Code Entities.*

Sources: `src/VanBusRx.h`

---

## ISR Architecture: `RxPinChangeIsr` and `WaitAckIsr`
Packet reception relies on hardware-level pin change interrupts attached to the configured receive pin via `VanBusRx.Setup(RECV_PIN)`. 

- `RxPinChangeIsr()` (`[src/VanBusRx.h:77]()`): Attached to the RX GPIO pin. Every edge transition triggers this ISR. It measures the time elapsed since the last edge in CPU cycles, evaluates bit durations, decodes Manchester symbols, advances the state machine, and stores raw bytes into the active packet descriptor.
- `WaitAckIsr()` (`[src/VanBusRx.h:76]()`): Used during the acknowledgment window following `VAN_RX_WAITING_ACK` to sample the ACK/RAK response state on the bus before transitioning to `VAN_RX_DONE`.

```mermaid
graph TD
    PinEdge["GPIO Pin Edge Change"] --> RxIsr["RxPinChangeIsr()\n(src/VanBusRx.h:77)"]
    RxIsr --> Measure["Measure CPU Cycles (ESP.getCycleCount())"]
    Measure --> StateSwitch{"PacketReadState_t"}
    StateSwitch -->|VAN_RX_VACANT| HandleVacant["Detect SOF"]
    StateSwitch -->|VAN_RX_SEARCHING| HandleSearch["Verify Preamble"]
    StateSwitch -->|VAN_RX_LOADING| HandleLoad["Decode Manchester Bits"]
    StateSwitch -->|VAN_RX_WAITING_ACK| SetupAck["Schedule WaitAckIsr()\n(src/VanBusRx.h:76)"]
```
*File-to-Code Mapping: ISR Event Dispatch and Processing Flow.*

Sources: `src/VanBusRx.h`, `src/VanBusRx.cpp`

---

## Cycle-Count Measurement and Jitter Compensation
To achieve reliable 125 kbit/s Enhanced Manchester decoding without a dedicated UART, the library measures high-resolution CPU cycles using platform-specific intrinsics (such as `ESP.getCycleCount()`). 

- **Time Slots (TS):** The VAN bus operates on time slots (e.g., 1 TS corresponds to a specific number of clock cycles depending on `F_CPU` and `TIMER_BASE_CLK` macros defined in `[src/VanBusRx.h:60-65]()`).
- **Jitter Compensation:** Because interrupt latency and propagation delays introduce jitter, measured cycle counts are mapped to expected bit widths with tolerance bands. If an edge arrives slightly early or late due to bus capacitance or transceiver slew rates, the decoding logic compensates by adjusting the bit count (`nBits`) rather than failing immediately, recording jitter metrics if debugging is enabled (`[src/VanBusRx.h:89-103]()`).

Sources: `src/VanBusRx.h`, `src/VanBusRx.cpp`

---

## Manchester Bit Decoding and Bit Stripping
The VAN protocol utilizes Enhanced Manchester coding, where data and clock are combined, and transitions occur in the middle of bit cells.
- The ISR tracks level changes (`VAN_LOGICAL_LOW` / `VAN_LOGICAL_HIGH`, defined in `[src/VanBusRx.h:55-56]`).
- Based on the elapsed cycle count between edges, the decoder determines whether a half-bit or full-bit interval has occurred.
- **Bit Stripping:** The raw level transitions are translated into logical stream bits, stripping out framing overhead, and packed into byte arrays (`TVanPacketRxDesc`) representing the IDEN, command flags, data payload, and CRC (`[src/VanBusRx.h:177-184]`).

Sources: `src/VanBusRx.h`, `src/VanBusRx.cpp`

---

## Noise Suppression and Error Handling
To prevent spurious glitches from corrupting the receive queue:
- Short spikes that do not conform to valid VAN bit timings are treated as noise, causing the state machine to abort or reset to `VAN_RX_VACANT`.
- Packet validation errors increment internal error counters (such as bit-count errors `VAN_RX_ERROR_NBITS`, Manchester decoding errors `VAN_RX_ERROR_MANCHESTER`, or max-size violations `VAN_RX_ERROR_MAX_PACKET`, defined in `[src/VanBusRx.h:168]()`).

Sources: `src/VanBusRx.h`, `src/VanBusRx.cpp`

---

## ISR Debugging (`VAN_RX_ISR_DEBUGGING`)
When troubleshooting bit timing or decoding anomalies, developers can uncomment `#define VAN_RX_ISR_DEBUGGING` in `[src/VanBusRx.h:30]()`.

- **`TIsrDebugData`:** Captures snapshot telemetry for each ISR invocation, including measured cycles (`nCyclesMeasured`), jitter bounds (`fromJitter`, `toJitter`), bit counts (`nBits`), pin levels, and state transitions (`fromState`, `toState`) (`[src/VanBusRx.h:89-103]()`).
- **`TIsrDebugPacket`:** Buffers up to `VAN_ISR_DEBUG_BUFFER_SIZE` (300) samples per packet (`[src/VanBusRx.h:118-119]()`), which can be dumped via serial to analyze edge timings and state flow.

Sources: `src/VanBusRx.h`, `src/VanBusRx.cpp`

---

