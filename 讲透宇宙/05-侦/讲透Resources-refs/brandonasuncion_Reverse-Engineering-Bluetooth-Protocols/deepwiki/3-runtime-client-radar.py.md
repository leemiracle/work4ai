<!-- source: DeepWiki mcp.deepwiki.com · repo brandonasuncion/Reverse-Engineering-Bluetooth-Protocols · page 3 Runtime Client (radar.py) · fetched 2026-11-16 -->

# RuntimeClient(radar.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [radar.py](radar.py)

</details>



## Purpose and Scope
This page provides a high-level overview of `radar.py`, the proof-of-concept Python client designed to interface with the Cobra iRAD 900 radar detector via Bluetooth RFCOMM [radar.py:1-115](). Operating as a replacement for the official iOS application, `radar.py` connects to the device, manages network input/output framing, replays recorded packet responses, and handles incoming detector alerts. 

As a parent page, this document outlines the macro architecture of the runtime client. For detailed implementation mechanics, refer to the child pages:
- [Bluetooth Connection and I/O](#3.1)
- [Replay and Custom Response Engine](#3.2)

Sources: `radar.py:1-115`

---

## 3.1. Bluetooth Connection and I/O
The runtime client targets a specific Bluetooth hardware address and service UUID to locate and bind to the Cobra iRAD 900 [radar.py:17-18](). Using PyBluez utilities, the script queries the device services and opens an RFCOMM socket [radar.py:23-38](). 

Once connected, raw byte streams are managed through dedicated framing functions. The `rx()` loop accumulates incoming chunks until complete packets—verified via the header size byte—are assembled [radar.py:44-55](). Conversely, outbound transmission is handled by `tx()` [radar.py:57-59](). 

For comprehensive code patterns, socket error handling, and framing logic, see [Bluetooth Connection and I/O](#3.1).

```mermaid
graph TD
    subcode["Bluetooth Initialization"]
        A["BluetoothTargetMAC: addr"] -->|find_service| B["ServiceDiscovery: uuid"]
        B --> C["BluetoothSocket: sock"]
        C --> D["RFCOMMConnection: sock.connect"]
    end
    subcode["I/O Framing"]
        E["RawSocketInput: sock.recv"] --> F["PacketAssembler: rx()"]
        F --> G["PacketTransmitter: tx()"]
    end

    Sources: radar.py:17-59
```

Sources: `radar.py:17-59`

---

## 3.2. Replay and Custom Response Engine
During runtime execution, incoming frames from the detector are evaluated against a pre-recorded database of valid interactions stored in `packetData.dat` [radar.py:20-21, 85-91](). The `sendResponse()` function attempts to replay known valid response sequences matching the request payload [radar.py:61-76]().

If a direct match is unavailable, the engine falls back to a default `CUSTOM_RESPONSE` payload [radar.py:81-82, 93](). It dynamically injects the current sequence (`SEQ`) number and a decrementing counter byte into the custom packet using `replaceChar()` before transmitting it back to the detector [radar.py:78-79, 103-107](). Additionally, the main loop inspects incoming packets for specific alert codes (such as `0x41`) to print real-time warning states [radar.py:95-100]().

For detailed breakdowns of the fallback mechanism, sequence injection, and packet databases, see [Replay and Custom Response Engine](#3.2).

```mermaid
graph TD
    subcode["Response Engine Architecture"]
        A["IncomingPacket: recv"] --> B["PacketDatabaseLookup: sendResponse()"]
        B -->|MatchFound| C["ReplaySequence: tx(packets[j])"]
        B -->|NoMatch| D["FallbackHandler: CUSTOM_RESPONSE"]
        D --> E["StateInjector: replaceChar()"]
        E --> F["CounterDecrement: counter"]
        F --> G["CustomTransmit: tx(response)"]
    end

    Sources: radar.py:61-115
```

Sources: `radar.py:61-115`

---

