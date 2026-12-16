<!-- source: DeepWiki mcp.deepwiki.com · repo Alia5/PiCCANTE · page 3 Communication Protocols · fetched 2026-11-16 -->

# Communication Protocols

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PiCCANTE.code-workspace](PiCCANTE.code-workspace)
- [src/CommProto/gvret/gvret.cpp](src/CommProto/gvret/gvret.cpp)
- [src/CommProto/gvret/handler.cpp](src/CommProto/gvret/handler.cpp)
- [src/CommProto/gvret/handler.hpp](src/CommProto/gvret/handler.hpp)
- [src/CommProto/gvret/states/build_can_frame.hpp](src/CommProto/gvret/states/build_can_frame.hpp)
- [src/CommProto/gvret/states/echo_can_frame.hpp](src/CommProto/gvret/states/echo_can_frame.hpp)
- [src/CommProto/slcan/slcan.cpp](src/CommProto/slcan/slcan.cpp)
- [src/CommProto/slcan/slcan.hpp](src/CommProto/slcan/slcan.hpp)
- [src/ELM327/at_commands/commands.cpp](src/ELM327/at_commands/commands.cpp)
- [src/ELM327/emulator.cpp](src/ELM327/emulator.cpp)
- [src/ELM327/emulator.hpp](src/ELM327/emulator.hpp)

</details>



PiCCANTE exposes multiple protocol translation layers over its communication interfaces (USB CDC, Telnet, and Bluetooth SPP) to bridge host-side automotive tools—such as SavvyCAN, standard `slcand` utilities, and OBD-II diagnostic scanners—directly to the underlying Controller Area Network (CAN) bus subsystem. This parent page provides a high-level architectural overview of these translation layers and links to their respective child pages for detailed command states and parser mechanics.

## Protocol Translation Architecture

The firmware decouples physical transport streams (handled via USB virtual COM ports, network sockets, or Bluetooth serial port profiles) from protocol logic. Incoming bytes are routed into specific protocol handlers (`piccante::gvret::handler`, `piccante::slcan::handler`, or `piccante::elm327::emulator`), which parse commands or binary frames and interact with the CAN subsystem (`piccante::can`).

```mermaid
graph TD
    subgraph Transports["Transport Streams"]
        USB["USB CDC Stream"]
        TELNET["Telnet Server Socket"]
        BT["Bluetooth SPP Stream"]
    end

    subgraph ProtocolLayers["Protocol Translation Layers"]
        GVRET["GVRET Binary/ASCII Handler\n`piccante::gvret::handler`"]
        SLCAN["SLCAN Command Handler\n`piccante::slcan::handler`"]
        ELM["ELM327 Emulator\n`piccante::elm327::emulator`"]
    end

    subgraph CANSubsystem["CAN Core"]
        CANAPI["CAN Bus Driver\n`piccante::can`"]
    end

    USB --> GVRET
    USB --> SLCAN
    USB --> ELM
    TELNET --> ELM
    BT --> ELM

    GVRET --> CANAPI
    SLCAN --> CANAPI
    ELM --> CANAPI

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```

Sources: [src/CommProto/gvret/handler.hpp:40-84](), [src/CommProto/slcan/slcan.hpp:70-102](), [src/ELM327/emulator.hpp:42-150]()

---

## 3.1. GVRET Protocol

The GVRET protocol implementation handles both binary-mode streaming and ASCII command exchanges, heavily utilized by tools like SavvyCAN for high-speed logging, bus parameter configuration, and device status queries. The `piccante::gvret::handler` class manages state machine transitions through a robust Finite State Machine (`fsm::StateMachine`) framework that processes incoming bytes and constructs outgoing frame streams with microsecond-level timestamps.

For complete technical details, state machine architectures, and command mappings, see [GVRET Protocol](#3.1).

Sources: [src/CommProto/gvret/handler.hpp:40-84](), [src/CommProto/gvret/handler.cpp:27-63]()

---

## 3.2. SLCAN Interfaces

The SLCAN subsystem (`piccante::slcan::handler`) implements the standard CAN232 / SLCAN ASCII command set used across Linux `slcand` interfaces and various automotive utilities. It parses short single-character commands (such as channel open/close and polling) as well as long multi-character command strings (such as standard `t` and extended `T` CAN frame transmissions, baud rate adjustments, and V2 extended multi-bus routing) [src/CommProto/slcan/slcan.cpp:58-181](). Each instance maps 1-to-1 with a CDC or network stream channel [src/CommProto/slcan/slcan.hpp:70-102]().

For detailed command specifications, per-CDC-channel mappings, and SocketCAN interoperability, see [SLCAN Interfaces](#3.2).

Sources: [src/CommProto/slcan/slcan.hpp:70-102](), [src/CommProto/slcan/slcan.cpp:58-181]()

---

## 3.3. ELM327 Emulator

PiCCANTE includes a fully-featured ELM327 emulator (`piccante::elm327::emulator`) designed to respond to standard AT and ST command sets, translate OBD-II PID requests into ISO-15765-4 (ISO-TP) CAN frames, handle flow control/reassembly, and support monitor modes (`ATMA`) [src/ELM327/emulator.hpp:42-150](), [src/ELM327/emulator.cpp:69-154](). Running as a dedicated FreeRTOS task [src/ELM327/emulator.cpp:40-41](), it can be accessed over USB, network sockets, or Bluetooth SPP.

For detailed information on the emulator task loop, PID parsing, ISO-TP flow control, and AT/ST command reference tables, see [ELM327 Emulator](#3.3).

Sources: [src/ELM327/emulator.hpp:42-150](), [src/ELM327/emulator.cpp:33-154]()

---

