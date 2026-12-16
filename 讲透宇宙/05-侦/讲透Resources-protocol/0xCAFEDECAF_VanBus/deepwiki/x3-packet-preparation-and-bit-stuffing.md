<!-- source: DeepWiki mcp.deepwiki.com · repo 0xCAFEDECAF/VanBus · extra page Packet Preparation and Bit Stuffing · fetched 2026-11-16 -->

# Packet Preparation and Bit Stuffing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/VanBusTx.cpp](src/VanBusTx.cpp)
- [src/VanBusTx.h](src/VanBusTx.h)

</details>



This page details the packet preparation mechanism implemented by `TVanPacketTxDesc::PreparePacket` [src/VanBusTx.cpp:193-199]() in the VanBus transmission subsystem (`VanBusTx`). The transmission pipeline takes high-level VAN packet attributes (identifier, command flags, and payload bytes), formats them according to the PSA VAN bus specification, computes the cyclic redundancy check (CRC), applies Enhanced Manchester coding with bit stuffing, and populates the internal descriptor buffer (`stuffedBytes`) [src/VanBusTx.h:42]() so that the transmission ISR (`SendBitIsr`) can perform precise bit-banging [src/VanBusTx.cpp:69-166]().

---

## 1. Transmission Data Structures (`TVanPacketTxDesc` and `TVanPacketTxQueue`)

Before a packet can be transmitted onto the bus, it must be assembled into a transmit descriptor (`TVanPacketTxDesc`) managed by the circular queue (`TVanPacketTxQueue`) [src/VanBusTx.h:33-139]().

- `TVanPacketTxDesc`: Manages a single packet transmission instance. It contains a raw buffer `stuffedBytes` of size `VAN_MAX_PACKET_SIZE + 1` [src/VanBusTx.h:42]() to hold the fully prepared Manchester-encoded and bit-stuffed bitstream, pointers marking the end of data (`p_eod`) [src/VanBusTx.h:43]() and the end of the descriptor (`p_last`) [src/VanBusTx.h:44](), and collision tracking variables (`nCollisions`, `firstCollisionAtBit`, `bitError`, `bitOk`) [src/VanBusTx.h:52-55]().
- `TVanPacketTxQueue`: Implements a circular buffer pool of size `VAN_TX_QUEUE_SIZE` (default 5) [src/VanBusTx.h:81]() with thread-safe queue pointers (`_head`, `_tail`) [src/VanBusTx.h:106-107]() and methods like `SendPacket` and `SyncSendPacket` [src/VanBusTx.h:97-98]().

```mermaid
graph TD
    A["User Sketch SendPacket"] --> B["TVanPacketTxQueue::SendPacket"]
    B --> C["TVanPacketTxDesc::PreparePacket"]
    C --> D["TVanPacketTxDesc::stuffedBytes Buffer"]
    D --> E["SendBitIsr Timer Interrupt"]
    E --> F["GPIO Output / VAN Bus"]

    subgraph "Code Entity Space"
        B
        C
        D
        E
    end

    classDef default fill:#FFFFFF,stroke:#000000,stroke-width:1px;
```
*Figure 1: Natural language to code entity space mapping for packet transmission.*

Sources: `[src/VanBusTx.h:33-143]()`, `[src/VanBusTx.cpp:168-199]()`

---

## 2. Packet Preparation Pipeline (`PreparePacket`)

The method `TVanPacketTxDesc::PreparePacket` [src/VanBusTx.cpp:193-199]() initializes the transmission descriptor and constructs the transmission frame structure. A VAN packet frame consists of several sequential protocol layers:

1. **Start of Frame (SOF)**: Marks the beginning of bus activity and synchronization.
2. **Identifier (IDEN)**: The 12-bit packet address/identifier representing specific vehicle subsystems (e.g., BSI, MFD, radio).
3. **Command Flags**: Control flags including extension (`EXT`), request acknowledgment (`RAK`), read/write (`R-W`), and remote transmission request (`RTR`).
4. **Data Payload**: Up to `VAN_MAX_DATA_BYTES` of application data.
5. **CRC (Cyclic Redundancy Check)**: Error detection checksum computed across the packet contents.
6. **End of Data / End of Frame (EOD / EOF)**: Delimiters marking the conclusion of the packet, followed by ACK bit slots and inter-frame spacing (IFS).

```mermaid
graph TD
    Start["TVanPacketTxDesc::PreparePacket"] --> Init["Init Descriptors & Check Queue Count"]
    Init --> PackID["Pack IDEN & Command Flags"]
    PackID --> PackData["Append Payload Data Bytes"]
    PackData --> CalcCRC["Compute Packet CRC"]
    CalcCRC --> Manchester["Apply Enhanced Manchester Coding & Bit Stuffing"]
    Manchester --> SetMarkers["Mark p_eod and p_last Pointers"]

    subgraph "Code Entity Space"
        Start
        Init
        TVanPacketTxDesc
    end

    classDef default fill:#FFFFFF,stroke:#000000,stroke-width:1px;
```
*Data flow diagram for packet preparation in `PreparePacket`.*

Sources: `[src/VanBusTx.h:33-74]()`, `[src/VanBusTx.cpp:193-199]()`

---

## 3. Manchester Coding and Bit Stuffing Details

The PSA VAN protocol utilizes Enhanced Manchester coding, where each bit value is represented by a specific level transition, and bit stuffing is applied to ensure synchronization and prevent long runs of identical logic levels. 

- **Stuffed Bytes**: The resulting encoded stream is stored as 16-bit words (`stuffedBytes`) in `TVanPacketTxDesc` [src/VanBusTx.h:42](), where each entry accommodates a serialized byte accompanied by framing or stuffing constraints.
- **Pointers**: `p_eod` points to the end-of-data boundary [src/VanBusTx.h:43](), which is critical for the transmission ISR (`SendBitIsr`) to stop collision detection before the receiver's ACK bit slot [src/VanBusTx.cpp:105-107](). `p_last` points to the absolute end of the frame including EOF and ACK bit spaces [src/VanBusTx.cpp:164]().

```mermaid
graph TD
    BitIsr["SendBitIsr Timer Interrupt"] --> CheckState["Check txDesc->state"]
    CheckState -->|VAN_TX_WAITING| WaitIFS["Verify Inter-Frame Spacing (IFS) >= 12 bit times"]
    CheckState -->|VAN_TX_SENDING| CheckCollisions["Read RX Pin for Collision Detection"]
    CheckCollisions --> WriteBit["Write Bit to GPIO Output (REG_WRITE / GPOS/GPOC)"]
    WriteBit --> AdvancePtr["Advance Bit / Byte Pointers (p_stuffedByte)"]
    AdvancePtr -->|End of Last Byte| Finish["FinishPacketTransmission"]

    subgraph "Code Entity Space"
        BitIsr
        SendBitIsr
        FinishPacketTransmission
        TVanPacketTxDesc
    end

    classDef default fill:#FFFFFF,stroke:#000000,stroke-width:1px;
```
*Transmission ISR state machine and bit-banging flow.*

Sources: `[src/VanBusTx.cpp:36-166]()`, `[src/VanBusTx.h:33-74]()`

---

## 4. Summary of Key Transmission States and Constants

- **`VAN_TX_WAITING`**: The descriptor is queued, waiting for the bus to become free (verifying that the bus has been idle for at least 5 EOF + 7 IFS = 12 bit times since the last media access) [src/VanBusTx.cpp:78-88]().
- **`VAN_TX_SENDING`**: Active bit-banging is underway via the hardware timer ISR (`SendBitIsr`) [src/VanBusTx.cpp:69-166]().
- **`VAN_TX_DONE`**: Transmission has successfully completed or aborted due to max collisions, and the queue tail is advanced [src/VanBusTx.cpp:36-66]().
- **`VAN_TX_MAX_COLLISIONS`**: Set to 10 maximum retry attempts [src/VanBusTx.h:50]() when bus arbitration collisions occur.

Sources: `[src/VanBusTx.h:30-74]()`, `[src/VanBusTx.cpp:36-166]()`

---

