<!-- source: DeepWiki mcp.deepwiki.com · repo 0xCAFEDECAF/VanBus · page 5 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/PacketParser/PacketFilter.ino](examples/PacketParser/PacketFilter.ino)
- [examples/PacketParser/PacketParser.ino](examples/PacketParser/PacketParser.ino)
- [keywords.txt](keywords.txt)
- [src/VanBusRx.cpp](src/VanBusRx.cpp)
- [src/VanBusTx.cpp](src/VanBusTx.cpp)
- [src/VanBusTx.h](src/VanBusTx.h)

</details>



## Purpose and Scope
This section provides precise definitions of vehicle bus protocols, PSA vehicle modules, physical transceivers, and core codebase entities used throughout the `VanBus` library. Each term references its domain context and corresponding implementation artifacts within the source tree.

---

## Protocol and Bus Terminology

* **VAN (Vehicle Area Network)**: The 125 kbit/s multiplexed communication bus utilized by the PSA group (Peugeot, Citroën) for comfort-related electronic equipment [README.md:34].
* **IDEN**: The packet identifier field (typically 12 bits) used on the VAN bus to determine message type and priority. Handled in code via helper macros and parsed in example sketches [examples/PacketParser/PacketParser.ino:90-125].
* **SOF (Start of Frame)**: The unique starting byte (`0x0E`) that flags the beginning of a VAN packet, skipped during CRC computation [src/VanBusRx.cpp:116].
* **EOD (End of Data)**: The marker indicating the conclusion of the data payload and transition into CRC/ACK transmission phases [src/VanBusTx.cpp:107].
* **EOF (End of Frame)**: The final idle period concluding packet transmission [src/VanBusTx.cpp:80].
* **IFS (Inter-Frame Spacing)**: The mandatory idle bit time required between consecutive packets on the bus (`7` bits after `EOF`) to prevent bus contention [src/VanBusTx.cpp:80].
* **ACK / RAK (Acknowledge / Request AcK)**: Acknowledgement bit mechanics where `RAK` (`TVanPacketRxDesc::CommandFlags()`) indicates whether an acknowledging receiver should respond (`src/VanBusRx.cpp:138`).
* **RTR (Remote Transmission Request)**: A command flag bit indicating a request for an in-frame response, extracted via `TVanPacketRxDesc::CommandFlags()` [src/VanBusRx.cpp:140].
* **Enhanced Manchester**: The clock-embedded line coding scheme used on the VAN physical layer requiring specialized edge-timing measurements in the receiver ISR.
* **Bit Stuffing**: The insertion of complementary bits into the bitstream after a specific count of identical consecutive bits to maintain clock synchronization.
* **Dominant / Recessive**: The logical bus states. Dominant corresponds to an active low/grounded pin state (`VAN_BIT_DOMINANT`), while recessive represents a released/pulled-up state (`VAN_BIT_RECESSIVE`) [src/VanBusTx.cpp:117, src/VanBusTx.cpp:174].
* **PI/PTY codes**: Program Identification and Program Type codes transmitted within radio and head-unit data packets.

### Diagram 1: Protocol Entities to Code Space Mapping
```mermaid
graph TD
  subgraph NaturalLanguage["Natural Language Space"]
    NL_SOF["SOF Byte (0x0E)"]
    NL_IDEN["IDEN Field"]
    NL_CMD["Command Flags (RAK, RTR)"]
    NL_DATA["Data Payload"]
    NL_CRC["CRC Field"]
  end

  subgraph CodeSpace["Code Entity Space"]
    CP_CRC["_crc() / TVanPacketRxDesc::Crc()"]:::code
    CP_FLAG["TVanPacketRxDesc::CommandFlags()"]:::code
    CP_DATA["TVanPacketRxDesc::Data()"]:::code
    CP_LEN["TVanPacketRxDesc::DataLen()"]:::code
  end

  NL_SOF --> CP_CRC
  NL_IDEN --> CP_DATA
  NL_CMD --> CP_FLAG
  NL_DATA --> CP_DATA
  NL_DATA --> CP_LEN
  NL_CRC --> CP_CRC
```
Sources: [src/VanBusRx.cpp:113-161]()

---

## Vehicle Hardware and Modules

* **BSI (Built-in Systems Interface)**: The central body computer and master node of the vehicle multiplexed network.
* **MFD (Multi-Function Display)**: The dashboard screen displaying trip computer, audio, and climate status, often targeted by notification sketches [examples/DisplayNotifications/DisplayNotifications.ino:1-10].
* **COM2000**: The integrated steering column module containing stalk switches and lighting controls [examples/PacketParser/PacketParser.ino:119].
* **SatNav (Satellite Navigation)**: Integrated navigation systems (e.g., RT3/RT4) communicating via dedicated VAN IDENs [examples/PacketParser/PacketParser.ino:106-116].
* **MCP2551**: A high-speed 5V CAN transceiver utilized with a level converter to interface ESP8266/ESP32 boards to the VAN bus [README.md:52-56].
* **SN65HVD230**: A 3.3V CAN transceiver capable of direct connection to ESP8266/ESP32 GPIO pins without an external level shifter [README.md:82-85].

### Diagram 2: Hardware and Driver Entities to Code Space Mapping
```mermaid
graph TD
  subgraph HardwareSpace["Hardware & Transceiver Space"]
    HW_MCP["MCP2551 / SN65HVD230 Transceiver"]
    HW_GPIO["ESP8266 / ESP32 GPIO Pins"]
    HW_TIMER["Hardware Timer (ESP32/ESP8266)"]
  end

  subgraph DriverCodeSpace["Code Entity Space"]
    CD_RX["VanBusRx (RxPinChangeIsr)"]:::code
    CD_TX["TVanPacketTxQueue::Setup()"]:::code
    CD_ISR["SendBitIsr()"]:::code
  end

  HW_MCP --> HW_GPIO
  HW_GPIO --> CD_RX
  HW_GPIO --> CD_TX
  HW_TIMER --> CD_ISR
  CD_TX --> CD_ISR
```
Sources: [README.md:52-105](), [src/VanBusTx.cpp:69-190]()

---

## Library and Codebase Concepts

* **TVanPacketRxDesc / TVanPacketTxDesc**: Core data structures representing received and transmitting packet descriptors, managing byte buffers, sizes, and states [src/VanBusRx.h:1-50, src/VanBusTx.h:32-74].
* **Drop Policy**: The strategy employed by `TVanPacketRxQueue` when incoming traffic exceeds buffer capacity, customizable via callbacks [src/VanBusRx.cpp:1-50].
* **Jitter**: Microsecond-scale timing variations on the physical bus compensated via cycle-counting algorithms within the receiver interrupt service routines [src/VanBusRx.cpp:1-50].
* **IRAM_ATTR**: A compiler macro (`ICACHE_RAM_ATTR` on ESP8266) placing time-critical ISR functions into Instruction RAM to avoid flash-access latency penalties during high-speed bit-banging [src/VanBusTx.cpp:36].

Sources: [src/VanBusRx.h:1-50](), [src/VanBusTx.h:32-74](), [src/VanBusTx.cpp:36]()