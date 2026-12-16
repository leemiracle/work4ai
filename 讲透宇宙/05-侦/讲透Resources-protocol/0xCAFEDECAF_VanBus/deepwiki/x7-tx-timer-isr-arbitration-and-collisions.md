<!-- source: DeepWiki mcp.deepwiki.com · repo 0xCAFEDECAF/VanBus · extra page TX Timer ISR, Arbitration and Collisions · fetched 2026-11-16 -->

# TX Timer ISR, Arbitration and Collisions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/VanBusTx.cpp](src/VanBusTx.cpp)

</details>



This section covers the low-level transmission subsystem of the VanBus library, focusing on how packets are clocked out onto the VAN bus via timer interrupts (`SendBitIsr`), how bus access is arbitrated using Inter-Frame Space (IFS) and End-Of-Frame (EOF) timing, how collisions and bit errors are detected via RX-pin readback, and how transmission completion and retry backoff are managed (`FinishPacketTransmission`).

Sources: `[src/VanBusTx.cpp:36-166]()`

## Transmission State Machine and IFS/EOF Wait

When a packet is queued for transmission, its descriptor state starts in `VAN_TX_WAITING`. The transmission timer (configured at 5 MHz on ESP32 or via hardware timer 1 on ESP8266) periodically triggers `SendBitIsr()`. 

While in the `VAN_TX_WAITING` state, `SendBitIsr()` measures the elapsed CPU cycles since the last recorded media access (`VanBusRx.GetLastMediaAccessAt()`) to ensure compliance with the VAN protocol specification regarding Inter-Frame Space (IFS) and End-Of-Frame (EOF). The bus must remain idle for at least 5 bits (EOF) + 7 bits (IFS) + 1 safety bit before transmission can begin. If the bus is occupied, `busOccupied` is flagged and the ISR returns, effectively backing off until the next timer tick. Once the required idle period has passed, the interrupt for `VanBusRx.pin` is temporarily detached to prevent the MCU from processing its own transmitted signals, the inter-frame CPU cycles are recorded, and the state transitions to `VAN_TX_SENDING`.

```mermaid
graph TD
    subcode [Code Entities]
      S1[SendBitIsr]
      T1[TVanPacketTxDesc]
      R1[VanBusRx]
    end

    subgraph "State Flow"
      A[VAN_TX_WAITING] --> B{Elapsed Cycles >= (5+7+1) bits?}
      B -- No --> C[Set busOccupied = true and Return]
      B -- Yes --> D[Detach VanBusRx pin Interrupt]
      D --> E[Transition State to VAN_TX_SENDING]
      E --> F[Initialize bit counter atBit = 9]
    end

    subcode --- "State Flow"
```

Sources: `[src/VanBusTx.cpp:69-101]()`

## Bit-Banging and GPIO Pin Manipulation

Once transmission begins (`VAN_TX_SENDING`), `SendBitIsr()` iterates through the pre-stuffed bytes of the packet (`txDesc->stuffedBytes`). Each byte contains serialized bits transmitted sequentially from bit index 9 down to 0. 

Depending on the target architecture (ESP8266 vs ESP32), high-speed GPIO register writes are performed directly to toggle the pin level between dominant and recessive states (`VAN_BIT_DOMINANT` and `VAN_BIT_RECESSIVE`). For ESP32, `REG_WRITE(GPIO_OUT_W1TS_REG, ...)` and `REG_WRITE(GPIO_OUT_W1TC_REG, ...)` are utilized, while ESP8266 uses `GPOS` and `GPOC`.

```mermaid
graph TD
    subcode [Code Entities]
      S2[SendBitIsr]
      D2[TVanPacketTxDesc]
    end

    subgraph "Bit Serialization Flow"
      G[Fetch current stuffed byte p_stuffedByte] --> H[Extract bit via bit mask atBit]
      H --> I{Bit != 0?}
      I -- Yes --> J[Write Recessive Level to txPin]
      I -- No --> K[Write Dominant Level to txPin]
      J --> L[Advance Bit Counter atBit]
      K --> L
      L --> M{atBit == 0?}
      M -- Yes --> N[Advance to Next Byte p_stuffedByte]
      N --> O{Reached p_last?}
      O -- Yes --> P[Call FinishPacketTransmission]
      O -- No --> Q[Return from ISR]
      M -- No --> Q
    end

    subcode --- "Bit Serialization Flow"
```

Sources: `[src/VanBusTx.cpp:134-166]()`

## Bus Arbitration and Collision Detection

To support multi-master bus arbitration (where multiple nodes might attempt to transmit simultaneously), the transmitter performs readback validation on every bit sent up until the End of Data (EOD) marker. Reading past EOD is omitted to prevent interpreting the receiver's acknowledgment (ACK) bit as a collision.

Inside `SendBitIsr()`, immediately before driving the next bit, the code reads the current level of `VanBusRx.pin`. If a recessive bit was driven (`lastSetLevel == VAN_BIT_RECESSIVE`) but the pin level is read as dominant (`pinLevel == VAN_BIT_DOMINANT`), another node is driving the bus, signifying a collision.

When a collision is detected:
1. The collision counter `nCollisions` is incremented.
2. If it is the first collision (`nCollisions == 1`), `firstCollisionAtBit` is calculated and stored.
3. The packet state is reverted back to `VAN_TX_WAITING` to trigger a backoff and retry cycle.
4. Bit errors (`bitError`) and successful bit validations (`bitOk`) are tracked when discrepancies between expected and read levels occur elsewhere.

```mermaid
graph TD
    subcode [Code Entities]
      S3[SendBitIsr]
      R3[VanBusRx]
      D3[TVanPacketTxDesc]
    end

    subgraph "Collision Detection Logic"
      R[Read VanBusRx pin level] --> C1{p_stuffedByte < txDesc->p_eod?}
      C1 -- Yes --> C2{pinLevel == DOMINANT && lastSetLevel == RECESSIVE?}
      C2 -- Yes --> C3[Increment nCollisions and set firstCollisionAtBit]
      C3 --> C4[Transition State back to VAN_TX_WAITING]
      C2 -- No --> C5{pinLevel == RECESSIVE && lastSetLevel == DOMINANT?}
      C5 -- Yes --> C6[Mark bitError = true]
      C5 -- No --> C7[Mark bitOk = true]
    end

    subcode --- "Collision Detection Logic"
```

Sources: `[src/VanBusTx.cpp:103-132]()`

## Packet Completion and Cleanup (`FinishPacketTransmission`)

When the final byte/bit of a packet (`p_last`) is successfully transmitted without unrecoverable arbitration loss, `FinishPacketTransmission(TVanPacketTxDesc* txDesc)` is invoked.

This function handles:
- **Statistics Update**: Increments single or multiple collision counters (`VanBusTx.nSingleCollisions` or `VanBusTx.nMultipleCollisions`) if collisions occurred during transmission.
- **Queue Advancement**: Advances the transmission queue tail pointer via `VanBusTx._AdvanceTail()`.
- **Timer Disabling**: If no further packets remain in the transmission queue (`VanBusTx._tail->state == VAN_TX_DONE`), the TX timer interrupt is detached/stopped (`timerStop`, `timerDisable`, or `timer1_disable`).
- **Media Access Timestamp**: Updates `VanBusRx.SetLastMediaAccessAt()` to the current CPU cycle count, marking the local node as the last writer to the bus.
- **Receiver Restoration**: Re-attaches the RX pin interrupt (`attachInterrupt(digitalPinToInterrupt(VanBusRx.pin), RxPinChangeIsr, CHANGE)`) to resume normal packet reception from other bus devices.

Sources: `[src/VanBusTx.cpp:36-66]()`

---

