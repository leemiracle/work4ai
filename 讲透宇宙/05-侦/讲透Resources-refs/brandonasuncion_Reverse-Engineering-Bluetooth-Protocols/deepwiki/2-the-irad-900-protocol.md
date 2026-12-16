<!-- source: DeepWiki mcp.deepwiki.com · repo brandonasuncion/Reverse-Engineering-Bluetooth-Protocols · page 2 The iRAD 900 Protocol · fetched 2026-11-16 -->

# The iRAD 900 Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page provides a high-level overview of the Bluetooth RFCOMM message protocol utilized by the Cobra iRAD 900 radar detector [README.md:1-17](). The protocol governs the bidirectional communication channel between the hardware detector and a client application (traditionally the iOS/Android app, or alternatively the Raspberry Pi `radar.py` client) [README.md:2-17](). 

This is a parent page. Detailed breakdowns of specific byte layouts and session handshakes are delegated to its child pages:
- For detector-to-phone and phone-to-detector frame layouts, see [Packet Frame Formats](#2.1) [README.md:19-56]().
- For connection discovery, wireless iAP binding, and the polling loop, see [Session Lifecycle and MFi Authentication](#2.2) [README.md:59-64]().

---

## RFCOMM Messaging Architecture

Communication between the Cobra iRAD 900 and the host client takes place over a Bluetooth RFCOMM channel [README.md:17](). Once bonded, the radar detector drives the session by transmitting status frames at regular 500-millisecond intervals [README.md:17](). The client must process incoming frames, validate synchronization tokens, and reply promptly to maintain the active link [README.md:37-39]().

### Diagram: Protocol Message Flow and Component Interaction

```mermaid
graph TD
    subgraph Hardware_Layer ["Radar Detector Hardware"]
        Detector["iRAD 900 Detector"]
    end

    subgraph Protocol_Layer ["RFCOMM Protocol"]
        RFCOMM["Bluetooth RFCOMM Socket"]
    end

    subgraph Client_Layer ["Runtime Client (radar.py)"]
        Parser["Response Engine"]
        DB["packetData.dat"]
    end

    Detector -->| "Periodic 500ms Frames (SEQ)" | RFCOMM
    RFCOMM -->| "rx() Stream" | Parser
    Parser -->| "Lookup Match" | DB
    Parser -->| "Tx Response (ACK, Counter)" | RFCOMM
    RFCOMM -->| "Command / ACK" | Detector

    style Detector fill:#none,stroke:#333,stroke-width:2px
    style RFCOMM fill:#none,stroke:#333,stroke-width:2px
    style Parser fill:#none,stroke:#333,stroke-width:2px
    style DB fill:#none,stroke:#333,stroke-width:2px
```

Sources: [README.md:16-18](), [README.md:37-64]()

---

## Packet Frame Formats

The protocol relies on structured binary payloads flowing in both directions [README.md:19-56](). Every transmission begins with a preamble byte (`0x55`) indicating the start of a fresh payload message, followed by a 2-byte payload size descriptor [README.md:36](). 

Frames originating from the detector carry sequence numbers (`SEQ`) that require explicit acknowledgment (`ACK`) from the client to prevent a session teardown [README.md:37-39](). Client-to-detector responses mirror this synchronization while incorporating decrementing counters [README.md:57]().

For detailed structural specifications, field offsets, action types, and alert byte definitions, refer to [Packet Frame Formats](#2.1) [README.md:19-56]().

Sources: [README.md:19-58]()

---

## Session Lifecycle and MFi Authentication

When a client application initiates contact with the Cobra iRAD 900, the connection sequence goes through initial setup phases before entering the steady-state polling loop [README.md:59-64](). This includes service discovery over RFCOMM, SPP/Wireless iAP binding, and potentially Apple accessory certificate handshakes [README.md:17]().

Once the initial synchronization completes, the system transitions into the continuous 500ms operational loop where pre-recorded or dynamically generated responses keep the RFCOMM socket alive [README.md:17](), [README.md:63-68]().

For full details on discovery, authentication handshakes, and session management, see [Session Lifecycle and MFi Authentication](#2.2) [README.md:59-64]().

Sources: [README.md:17](), [README.md:59-64]()

---

