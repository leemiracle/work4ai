# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



The primary goal of this project is to reverse-engineer the Bluetooth RFCOMM communication protocol used by the Cobra iRAD 900 radar detector [README.md:1-2](). By intercepting and analyzing traffic between the detector and its official mobile application, this project successfully replaces the iOS/Android application with a custom Python client running on a Raspberry Pi [README.md:1-2](). This enables headless, automated alert handling and integration into custom automotive computing environments [README.md:1-2]().

```mermaid
graph TD
    A["BTServerCaptures/*.pklg"] -->|WiresharkExport| B["data.xml"]
    B -->|parseData.py| C["packetData.dat"]
    C -->|LoadedBy| D["radar.py"]
    D -->|RFCOMM| E["Cobra iRAD 900"]
    
    classDef default stroke:#000,fill:#fff;
```
*Sources: [README.md:11-14](), [README.md:60-64](), [README.md:73-76]()*

---

## Getting Started

Setting up a development or production environment to interface with the Cobra iRAD 900 requires specific hardware and software prerequisites, including a Linux-based Bluetooth stack (`Bluez`), Python Bluetooth libraries (`PyBluez`), and packet analysis tools like Wireshark [README.md:6-7](). The complete workflow guides a developer from capturing raw radio frequency logs to executing the primary client script `radar.py` [README.md:11-14](), [README.md:76]().

For details, see [Getting Started](#1.1).

*Sources: [README.md:6-7](), [README.md:11-14](), [README.md:76]()*

---

## Reverse-Engineering Methodology

Because Bluetooth protocols often function as a black box [README.md:7](), specialized interception techniques are required. Traffic between an iOS device and the radar detector was captured using the `BTServer` PacketLogger utility on a jailbroken iOS device [README.md:11-12](). These captures (`.pklg` files) were subsequently filtered in Wireshark and exported into structured XML format (`data.xml`) for programmatic parsing and protocol deduction [README.md:11-14](), [README.md:60]().

For details, see [Reverse-Engineering Methodology](#1.2).

*Sources: [README.md:11-14](), [README.md:60]()`*

---

## Core System Architecture

The project bridges offline packet processing with a runtime client script. Raw packet logs are stored in `BTServerCaptures/` and parsed via `parseData.py` into a serialized database (`packetData.dat`) [README.md:60](), [README.md:73-75](). At runtime, `radar.py` loads this database to replay known handshake responses while dynamically computing sequence acknowledgments (`SEQ`/`ACK`) and counter decrements to maintain a stable RFCOMM session with the Cobra iRAD 900 [README.md:53-57](), [README.md:63-68](), [README.md:76]().

```mermaid
graph TD
    subgraph CapturePipeline
        F1["BTServerCaptures/*.pklg"] --> F2["parseData.py"]
        F2 --> F3["packetData.dat"]
    end
    subgraph RuntimeEngine
        F3 --> F4["radar.py"]
        F4 -->|SEQ/ACKValidation| F5["Cobra iRAD 900"]
    end
    
    classDef default stroke:#000,fill:#fff;
```
*Sources: [README.md:38-39](), [README.md:53-57](), [README.md:63-68](), [README.md:73-76]()*

*Sources: [README.md:38-39](), [README.md:53-57](), [README.md:63-68](), [README.md:73-76]()*

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [radar.py](radar.py)

</details>



## Purpose and Scope

This document details the hardware and software prerequisites, local environment configuration, and the end-to-end operational workflow required to set up and execute the `radar.py` runtime client. The scope covers installing Bluetooth host controllers and libraries (`Bluez`, `PyBluez`), packet inspection prerequisites (`Wireshark`), translating raw iOS `BTServer` packet logs into serialized packet databases, and running the proof-of-concept client.

Sources: `README.md:1-77`, `radar.py:1-15`

---

## Hardware and Software Prerequisites

To interface with the Cobra iRAD 900 radar detector via RFCOMM, specific host software and system packages must be installed. The proof-of-concept target device runs on a Raspberry Pi or compatible Linux environment equipped with a Bluetooth adapter.

### Software Dependencies
* **Bluez & Pi-Bluetooth**: The official Linux Bluetooth protocol stack. On Raspberry Pi hardware, the `pi-bluetooth` package handles UART firmware loading for the onboard Broadcom chip.
* **PyBluez**: A Python wrapper around Bluez enabling RFCOMM socket programming, service discovery (`find_service`), and socket lifecycle management (`BluetoothSocket`).
* **Wireshark**: Required for examining `.pklg` packet captures and exporting them into XML format (`data.xml`) for ingestion by `parseData.py`.

Installation commands for these prerequisites on a Debian/Raspberry Pi OS environment are defined in the codebase documentation:

```bash
sudo apt-get install pi-bluetooth
sudo apt-get install bluetooth bluez python-bluez
```

Sources: `README.md:6-10`, `radar.py:5-10`

---

## End-to-End Workflow Pipeline

The workflow transitions from capturing raw RFCOMM data on a jailbroken iOS device to executing the automated replay and response engine (`radar.py`). 

Title: Workflow Data Pipeline Architecture
```mermaid
graph TD
    BT["BTServerCaptures/*.pklg"] -->|WiresharkExport| XML["data.xml"]
    XML -->|parseData.py| DAT["packetData.dat"]
    DAT -->|pickle.load| RAD["radar.py"]
    RAD -->|BluetoothSocket.connect| DEV["CobraiRAD900"]
```

The pipeline stages consist of:
1. **Capture**: Bluetooth traffic is logged on an iOS device running `BTServer` and saved as `.pklg` files inside `BTServerCaptures/` [README.md:12-14, 73]().
2. **Export**: The capture logs are loaded into Wireshark and exported as an XML file named `data.xml` [README.md:60, 74]().
3. **Parse**: The `parseData.py` utility script processes `data.xml`, extracts packet directionality, handles fragment reassembly, and serializes the state machine into `packetData.dat` via Python's `pickle` module [README.md:60, 75]().
4. **Execute**: The `radar.py` script loads `packetData.dat`, connects to the hardware MAC address via RFCOMM, and runs the polling loop [README.md:63-66]().

Sources: `README.md:12-14`, `README.md:60-76`, `radar.py:20-21`

---

## Runtime Initialization and Connection Sequence

When `radar.py` is invoked, it establishes communication by parsing the pre-compiled packet database, querying the target Bluetooth device for its RFCOMM service port, and opening a socket.

Title: Runtime Initialization and RFCOMM Connection Sequence
```mermaid
sequenceDiagram
    participant RP as radar.py
    participant BS as BluetoothSocket
    participant DD as packetData.dat
    participant CD as Cobra iRAD 900

    RP->>DD: open("packetData.dat", "rb") / pickle.load()
    RP->>BS: find_service(uuid="00000000-deca-fade-deca-deafdecacaff", address="B8:92:1D:00:3F:61")
    BS-->>RP: service_matches[0] (port, host, name)
    RP->>BS: BluetoothSocket(RFCOMM)
    RP->>CD: sock.connect((host, port))
    loop Polling Loop
        CD->>RP: rx() / sock.recv(1024)
        RP->>RP: sendResponse(recv) or CUSTOM_RESPONSE fallback
        RP->>CD: tx(response) / sock.send(response)
    end
```

The script targets the hardcoded device MAC address `B8:92:1D:00:3F:61` and service UUID `00000000-deca-fade-deca-deafdecacaff` [radar.py:17-18](). It searches for active RFCOMM services using `find_service()` before attempting socket binding and connection [radar.py:23-38]().

Sources: `radar.py:17-41`

---

## Licensing

This project is open-source software licensed under the MIT License. Terms permit use, modification, and distribution under the condition that the original copyright and license notice are preserved.

Sources: `LICENSE:1-22`

---

# Page: Reverse-Engineering Methodology

# Reverse-Engineering Methodology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BTServerCaptures/BTServer - with alerts.pklg](BTServerCaptures/BTServer - with alerts.pklg)
- [BTServerCaptures/BTServer.pklg](BTServerCaptures/BTServer.pklg)
- [README.md](README.md)

</details>



This section outlines the workflow used to intercept, convert, and analyze Bluetooth RFCOMM traffic exchanged between the official iOS application and the Cobra iRAD 900 radar detector. By capturing packets via an iOS packet logger, exporting them into structured XML, and processing them with custom parsing logic, the underlying protocol mechanics—including command framing, sequence/acknowledgment tracking, and alert triggers—were successfully deduced.

---

## Intercepting Traffic with iOS BTServer PacketLogger

Because Bluetooth protocol exchanges act as a black box without specialized sniffing hardware or software debuggers, traffic interception relied on an iOS development environment (`README.md:7-12`). Specifically, an old jailbroken iPhone running `BTserver` logged all Bluetooth transactions sent and received by the official application `[README.md:11-12]`.

The logging mechanism outputs raw packet capture files in `.pklg` format, which are natively supported by Wireshark `[README.md:11-12]`. By applying specific source filters such as `bluetooth.src == B8:92:1D:00:3F:61`, raw command frames, Service Discovery Protocol (SDP) lookups for `SPP Dev` and `Wireless iAP`, and Apple Accessory MFi certificate handshakes were isolated `[README.md:14]`, `[BTServerCaptures/BTServer.pklg:17-26]`.

```mermaid
graph TD
  A["JailbrokeniOSDevice"] -->|RunBTserver| B["BTServerCaptures/*.pklg"]
  B -->|OpenInWireshark| C["WiresharkPacketFilter"]
  C -->|FilterBySourceMAC| D["RawRFCOMMPackets"]
  
  subclass A,B,C,D default
```
*Sources: [README.md:11-15](), [BTServerCaptures/BTServer.pklg:1-26]()*

---

## Wireshark XML Export and Data Pipeline

To analyze the captured communication programmatically without maintaining raw binary parsers for every packet type, the entire packet capture session was exported from Wireshark as an XML document named `data.xml` `[README.md:59-61]`. 

This XML file acts as an intermediate asset containing tree structures of protocol layers, RFCOMM payload segments, and metadata. A Python utility script, `parseData.py`, traverses this XML export, extracts packet fields using fake-field-wrapper parsing logic, determines packet direction based on Bluetooth MAC addresses, and serializes the processed message structures into `packetData.dat` `[README.md:60-61]`, `[README.md:72-77]`.

```mermaid
graph TD
  A["data.xml"] -->|ProcessedBy| B["parseData.py"]
  B -->|ExtractXMLTree| C["PacketParser"]
  C -->|FilterAndReassemble| D["packetData.dat"]
  
  subclass A,B,C,D default
```
*Sources: [README.md:59-61](), [README.md:72-77]()*

---

## Protocol Deduction and Payload Analysis

Manual inspection of the filtered RFCOMM stream revealed a deterministic half-duplex communication cycle `[README.md:16-18]`. Once the devices complete initial settings synchronization and MFi authentication, the radar detector transmits status frames at regular 500-millisecond intervals `[README.md:16-18]`.

### Detector-to-Phone Payload Structure

The incoming packet layout from the detector to the phone consists of a fixed preamble (`0x55`), a 2-byte payload length, action identifiers, sequence counters, and alert type specifiers `[README.md:19-41]`.

| Item | Value (hex) | Size | Description |
| :--- | :---: | :---: | :--- |
| Preamble | `55` | 1 byte | Indicates the start of a new payload frame `[README.md:21-36]` |
| Payload size | `xx xx` | 2 bytes | Size of the remaining message body `[README.md:21-36]` |
| Action | `xx` | 1 byte | Specifies the message action category `[README.md:21-36]` |
| Reserved | `00` | 1 byte | Padding / reserved byte `[README.md:21-26]` |
| SEQ | `xx` | 1 byte | Sequence number used for connection liveliness checking `[README.md:21-28]` |
| Reserved | `xx xx xx xx xx xx` | 6 bytes | Protocol padding `[README.md:21-28]` |
| Alert | `xx` | 1 byte | Alert flag (set to `0x41` when active) `[README.md:21-40]` |
| Alert Type | `xx` | 1 byte | Identifies the specific alert category (e.g., radar band or laser gun) `[README.md:21-40]` |

### Sequence and Acknowledgment Mechanism

A critical discovery during analysis was the liveliness validation enforced by the SEQ/ACK byte pair `[README.md:38]`. The radar detector increments and transmits a `SEQ` byte in every periodic message. The listening client *must* respond with an `ACK` matching that exact byte value; otherwise, the radar detector flags a protocol desynchronization and forcibly drops the Bluetooth RFCOMM link `[README.md:38]`.

*Sources: [README.md:16-41]*

---

# Page: The iRAD 900 Protocol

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

# Page: Packet Frame Formats

# Packet Frame Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [radar.py](radar.py)

</details>



## Purpose and Scope
This page details the binary packet frame formats utilized in the RFCOMM communication protocol between the Cobra iRAD 900 radar detector and the iOS/Android application (or emulated Raspberry Pi client). It defines the exact byte layouts for both directions of communication—Detector-to-Phone and Phone-to-Detector—including the framing preamble, payload sizing, action specifiers, sequence/acknowledgement (`SEQ`/`ACK`) numbers, alert triggers, and rolling counter bytes. 

---

## 1. Detector-to-Phone Packet Layout
When operating, the radar detector periodically transmits RFCOMM data packets to the connected mobile client [README.md:17-18]. Each incoming packet starts with a preamble byte of `0x55`, indicating the start of a new message frame [README.md:36].

### Byte Structure Table
| Item | Value (hex) | Size | Description |
| :--- | :---: | :---: | :--- |
| Preamble | `55` | 1 byte | Frame synchronization byte (`0x55`) [README.md:23, 36] |
| Payload size | `xx xx` | 2 bytes | Size of the message following the first 3 bytes [README.md:24, 36] |
| Action | `xx` | 1 byte | Specifies the type of information being sent [README.md:25, 36] |
| Reserved | `00` | 1 byte | Reserved/padding byte [README.md:26] |
| SEQ | `xx` | 1 byte | Sequence number used for connection health and ACK validation [README.md:27, 38] |
| Reserved | `xx xx xx xx xx xx` | 6 bytes | Reserved hardware/status bytes [README.md:28] |
| Alert | `xx` | 1 byte | Alert status flag (`0x41` for active alert, `0x4e` for normal/none) [README.md:29, 40, radar.py:95-97] |
| Alert Type | `xx` | 1 byte | Specific type of alert detected (e.g., radar band or laser) [README.md:30, 40, radar.py:98] |

### Packet Reception in Code
The raw bytes are read from the Bluetooth RFCOMM socket using `radar.py`'s `rx()` function, which continuously buffers incoming data until the header size constraints are met [radar.py:44-55].

```mermaid
graph TD
    A["BluetoothSocket"] -->|sock.recv| B["rx()"]
    B -->|Check length < 3| C["Buffer Accumulation"]
    C -->|Check length < ord(data[1]) + 3| B
    B -->|Return complete frame| D["Main Loop radar.py"]
    D -->|Validate recv[0] == 0x55| E["Parse SEQ and Alert Bytes"]

    sub: "Code Entity Space: radar.py"
        B
        C
        D
        E
    end
```
*Figure 1: Detector Packet Reception and Parsing Flow [radar.py:44-113]*.

Sources: [README.md:17-41](), [radar.py:44-113]()

---

## 2. Phone-to-Detector Packet Layout
To maintain connection stability and prevent the radar detector from timing out or disconnecting, the client must reply to specific detector packets [README.md:38-43]. The response payload is a compact 9-byte structure [README.md:43].

### Response Byte Structure Table
| Item | Value (hex) | Size | Description |
| :--- | :---: | :---: | :--- |
| Preamble | `55` | 1 byte | Frame synchronization byte (`0x55`) [README.md:49] |
| Payload size | `xx xx` | 2 bytes | Size of remaining payload (`0x06 0x00`) [README.md:50, radar.py:82] |
| Action | `02` | 1 byte | Action specifier for client response (`0x02`) [README.md:51, radar.py:82] |
| Reserved | `00` | 1 byte | Reserved byte (`0x00`) [README.md:52, radar.py:82] |
| ACK | `xx` | 1 byte | Acknowledgment byte matching the received `SEQ` [README.md:38, 53] |
| Reserved | `00 42` | 2 bytes | Static protocol padding bytes (`0x00 0x42`) [README.md:54, radar.py:82] |
| Counter | `xx` | 1 byte | Decrementing rolling counter byte (`counter = (counter - 1) % 256`) [README.md:55, 57, radar.py:107] |

### Response Generation Strategy
The client handles responses in two ways:
1. **Replay Strategy (`sendResponse`)**: Matches incoming raw packets against historical recordings stored in `packetData.dat`, replaying the corresponding recorded phone response [README.md:62-64, radar.py:61-76].
2. **Fallback Strategy (`CUSTOM_RESPONSE`)**: If no matching packet is found, a template response is dynamically adjusted by injecting the current detector `SEQ` byte and a decrementing `counter` byte using `replaceChar()`, then transmitted via `tx()` [README.md:68, radar.py:78-107].

```mermaid
graph TD
    A["Incoming Packet rx()"] -->|sendResponse| B{"Found in packetData.dat?"}
    B -->|Yes| C["Transmit Recorded Response tx()"]
    B -->|No| D["Load CUSTOM_RESPONSE template"]
    D -->|replaceChar SEQ value| E["Inject recv[5] into Byte 5"]
    E -->|replaceChar Counter value| F["Inject counter into Byte 8"]
    F -->|Decrement counter| G["Transmit Custom Packet tx()"]

    sub: "Code Entity Space: radar.py"
        B
        C
        D
        E
        F
        G
    end
```
*Figure 2: Response Generation and Injection Flow [radar.py:61-107]*.

Sources: [README.md:43-58](), [radar.py:61-107]()

---

## 3. Sequence Synchronization and Handshake Mechanics
The stability of the Bluetooth RFCOMM link relies on strict sequence validation:
* **`SEQ`/`ACK` Pairing**: The radar detector's `SEQ` byte (located at index 5 of the incoming frame) must be echoed back as the `ACK` byte in the phone's response [README.md:38, radar.py:103]. If the acknowledgment does not match, the detector terminates the session [README.md:38].
* **Rolling Counter**: The response frame includes a rolling `counter` initialized to `0xAE` in `radar.py` [radar.py:84], which decrements by `1` modulo `256` on every subsequent transmission cycle [README.md:57, radar.py:107].

Sources: [README.md:37-41](), [radar.py:82-108]()

---

# Page: Session Lifecycle and MFi Authentication

# Session Lifecycle and MFi Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BTServerCaptures/BTServer.pklg](BTServerCaptures/BTServer.pklg)
- [BTServerCaptures/BTServer2.pklg](BTServerCaptures/BTServer2.pklg)
- [packetData.dat](packetData.dat)

</details>



## Purpose and Scope
This page details the complete lifecycle of a Bluetooth RFCOMM session established with the Cobra iRAD 900 radar detector. It covers Bluetooth device discovery, SDP service binding for "SPP Dev" and "Wireless iAP", the Apple Made for iPhone (MFi) accessory certificate cryptographic handshake, initial device identification exchanges, and the subsequent 500ms polling loop used to maintain state synchronization.

Sources: `BTServerCaptures/BTServer.pklg()`, `packetData.dat()`

---

## 1. Bluetooth Discovery and Service Binding
When an iOS device or a replacement client (such as a Raspberry Pi running `radar.py`) connects to the Cobra iRAD 900, it performs a Service Discovery Protocol (SDP) query to locate specific RFCOMM channels. The device advertises two primary profiles:
- **SPP Dev**: Standard Serial Port Profile utilized for bidirectional command and telemetry frame transmission [BTServerCaptures/BTServer.pklg:31-31]().
- **Wireless iAP**: Apple's accessory protocol channel required for executing the MFi authentication challenge-response sequence [BTServerCaptures/BTServer.pklg:74-74]().

### Diagram: Service Discovery and Binding Flow
```mermaid
sequenceDiagram
    participant Pi as "PythonClient"
    participant BT as "BlueZ_RFCOMM"
    participant iRAD as "iRAD900_Device"

    Pi->>BT: "find_service(uuid=SPP)"
    BT->>iRAD: "SDP_Search_SPP_Dev"
    iRAD-->>BT: "Channel_1_SPP"
    Pi->>BT: "find_service(uuid=iAP)"
    BT->>iRAD: "SDP_Search_Wireless_iAP"
    iRAD-->>BT: "Channel_2_Wireless_iAP"
    Pi->>iRAD: "BluetoothSocket.connect((MAC, Port))"
```
Sources: `BTServerCaptures/BTServer.pklg:31-74()`

---

## 2. Apple Accessory Certificate Handshake
Following channel binding over the Wireless iAP channel, the iOS application initiates the Apple MFi authentication protocol. The accessory (or the emulated client responding on behalf of an authenticated device) must present its X.509 certificate chain and sign a challenge provided by the hardware coprocessor.

In the captured packet database (`packetData.dat`), this phase corresponds to large multi-packet chunks containing standard Apple Corporate Certificate Authority identifiers and cryptographic parameters:
- **Certificate Issuance**: Transmission of Apple Computer, Inc. root and intermediate certificates (`Apple Computer Certificate Authority`, `Apple iPod Accessories Certificate Authority`) [packetData.dat:9-12]().
- **Accessory ID Verification**: Presentation of the accessory serial identifier (`IPA_3434AA1117`) and cryptographic public keys [packetData.dat:12-15]().

### Diagram: MFi Authentication Handshake
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        A[InitiateWirelessiAPSession] --> B[RequestCertificateChain]
        B --> C[TransmitAppleRootAndIntermediateCerts]
        C --> D[ChallengeResponseSignatureExchange]
    end

    subgraph CodeEntitySpace
        E["packetData.dat:9-18"] --> F["55880015000102..."]
        F --> G["ParsedPacketParser_getResponse"]
    end

    A -.-> E
    D -.-> G
```
Sources: `packetData.dat:9-18()`, `BTServerCaptures/BTServer.pklg:79-81()`

---

## 3. Protocol Initialization and Device Identification
Once the MFi authentication handshake completes successfully, the session enters the application-level initialization phase. The host and the detector exchange identity payloads encapsulated in the custom `0x55` preamble packet format.

Key initialization frames include:
- **Device Info Query (`0x95`)**: The host requests device metadata, returning strings such as `com.cobra.irad`, the serial number `4HB646ZJST`, and hardware/firmware revisions [packetData.dat:6-8]().
- **Configuration Handshake (`0x43`, `0x3a`)**: Establishing operational parameters, feature flags, and display configurations over the active RFCOMM socket [packetData.dat:8-9]().

### Table: Initialization Frame Types
| Action / Opcode | Payload Summary | Description | Source Reference |
| :--- | :--- | :--- | :--- |
| `0x95` | `5595...` | Device identification and capabilities query | `[packetData.dat:6-8]()` |
| `0x43` | `5543...` | Configuration handshake and feature negotiation | `[packetData.dat:8-9]()` |
| `0x15` | `5588...` | Apple certificate fragment transmission | `[packetData.dat:9-18()`] |

Sources: `packetData.dat:6-18()`

---

## 4. The 500ms Polling Loop
After initialization and parameter exchange, the session transitions into a steady-state runtime loop. To ensure connection liveness and check for radar band detections or user setting changes, the client executes a periodic polling mechanism.

- **Polling Interval**: The client transmits status request frames or evaluates incoming RFCOMM buffers every 500 milliseconds.
- **State Maintenance**: Incoming frames are parsed using sequence (`SEQ`) and acknowledgment (`ACK`) counters embedded in the frame header to keep the state machine synchronized.

### Diagram: Runtime Polling Loop State Machine
```mermaid
stateDiagram-v2
    [*] --> Disconnected
    Disconnected --> Connected : "BluetoothSocket.connect()"
    Connected --> MFiAuth : "Wireless_iAP_Certificate_Handshake"
    MFiAuth --> Initialized : "Device_Info_Exchange"
    Initialized --> PollingLoop : "Start_500ms_Timer"
    
    state PollingLoop {
        [*] --> SendPoll
        SendPoll --> ReadResponse : "rx() / tx() framing"
        ReadResponse --> CheckAlerts : "Parse alert bytes"
        CheckAlerts --> Sleep500ms : "Delay 0.5s"
        Sleep500ms --> SendPoll
    }
    
    PollingLoop --> Disconnected : "Connection_Lost"
```
Sources: `packetData.dat:1-22()`

---

# Page: Runtime Client (radar.py)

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

# Page: Bluetooth Connection and I/O

# Bluetooth Connection and I/O

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [radar.py](radar.py)

</details>



## Purpose and Scope
This section covers the core Bluetooth connection establishment and low-level I/O framing routines implemented for the Cobra iRAD 900 client. It details how the runtime script targets the hardware using MAC addresses and UUIDs, provisions an RFCOMM socket via PyBluez, and executes custom length-based framing logic within the `rx()` and `tx()` functions to communicate with the detector.

Sources: `[radar.py:1-115]()`

---

## Bluetooth Targeting and Service Discovery
To connect with the Cobra iRAD 900 hardware, `radar.py` relies on a hardcoded Bluetooth MAC address and a specific service Universally Unique Identifier (UUID) associated with the device's Serial Port Profile (SPP) / Wireless iAP service.

The targeting parameters are defined as global strings at the initialization of the runtime script:
- `addr`: The hardware MAC address of the target device (`B8:92:1D:00:3F:61`) `[radar.py:17-17]()`.
- `uuid`: The service UUID (`00000000-deca-fade-deca-deafdecacaff`) `[radar.py:18-18]()`.

Service discovery is performed via PyBluez's `find_service()` function, which queries the Bluetooth stack to locate matching services published by the device:

```python
service_matches = find_service( uuid = uuid, address = addr )
```
`[radar.py:23-23]()`

If no matching services are returned, the script logs an error message and terminates execution `[radar.py:25-27]()`. Otherwise, the script extracts the communication port, service name, and host address from the first matching record `[radar.py:29-32]()`.

```
+-----------------------------------------------------------------+
|                    Connection & Discovery                       |
+-----------------------------------------------------------------+
```
```mermaid
graph TD
  Start["Start radar.py"] --> DefineVars["Define addr and uuid\n[radar.py:17-18]"]
  DefineVars --> FindServ["Call find_service\n[radar.py:23-23]"]
  FindServ --> CheckMatches{"len(service_matches) == 0?"}
  CheckMatches -- Yes --> ExitScript["Print error & sys.exit(0)\n[radar.py:25-27]"]
  CheckMatches -- No --> ExtractMeta["Extract port, name, host\n[radar.py:29-32]"]
  ExtractMeta --> InitSock["Initialize BluetoothSocket RFCOMM\n[radar.py:37-37]"]
  InitSock --> ConnectSock["Call sock.connect\n[radar.py:38-38]"]
```
Sources: `[radar.py:17-33]`, `[radar.py:37-38]()`

---

## RFCOMM Socket Initialization and Connection
Once the port and host are retrieved from service matching, a connection-oriented RFCOMM channel is established using PyBluez's `BluetoothSocket` class.

```python
try:
    sock=BluetoothSocket( RFCOMM )
    sock.connect((host, port))
except bluetooth.btcommon.BluetoothError:
    print("Unable to connect")
    exit
```
`[radar.py:36-42]()`

The socket wraps standard OS-level Bluetooth sockets (BlueZ on Linux/Raspberry Pi) operating over the RFCOMM protocol layer. If a `BluetoothError` exception is thrown during connection (e.g., if the device is out of range or powered off), the script intercepts the failure and handles it gracefully.

Sources: `[radar.py:36-42]()`

---

## Framing Logic: `rx()` and `tx()`
Because RFCOMM stream sockets do not preserve packet boundaries, the application layer must implement custom framing logic to demarcate incoming messages. The iRAD 900 protocol incorporates a length field within its packet header (specifically at byte index 1, where the value represents the payload size).

### The `rx()` Function
The `rx()` function ensures that incomplete reads are buffered and concatenated until a complete, well-formed frame is available in memory:
1. It loops until initial data is received via `sock.recv(1024)` `[radar.py:46-48]()`.
2. It enforces a minimum header length of 3 bytes (`while len(data) < 3`) `[radar.py:49-50]()`.
3. It parses the payload length indicator from `ord(data[1])` and continues reading until the total buffer length equals the payload size plus the 3-byte overhead (`ord(data[1]) + 3`) `[radar.py:51-52]`.
4. It catches `IOError` exceptions during read operations and returns the assembled byte string `[radar.py:53-55]()`.

```python
def rx():
    data = None
    try:
        while data == None:
            data = sock.recv(1024)
        while len(data) < 3:
            data = data + sock.recv(1024)
        while len(data) < ord(data[1]) + 3:
            data = data + sock.recv(1024)
    except IOError:
        print("IOError rx()")
    return data
```
`[radar.py:44-55]()`

### The `tx()` Function
The `tx()` function provides a clean wrapper for writing byte strings out to the socket `[radar.py:57-59]()`:
```python
def tx(data):
    sock.send(data)
```
`[radar.py:57-58]()`

```
+-----------------------------------------------------------------+
|                    Packet Reception State Machine               |
+-----------------------------------------------------------------+
```
```mermaid
graph TD
  RxStart["Call rx()\n[radar.py:44-44]"] --> InitialRecv["data = sock.recv(1024)\n[radar.py:47-48]"]
  InitialRecv --> CheckHeader{"len(data) < 3?"}
  CheckHeader -- Yes --> ReadHeader["data = data + sock.recv(1024)\n[radar.py:50-50]"]
  ReadHeader --> CheckHeader
  CheckHeader -- No --> CheckPayload{"len(data) < ord(data[1]) + 3?"}
  CheckPayload -- Yes --> ReadPayload["data = data + sock.recv(1024)\n[radar.py:52-52]"]
  ReadPayload --> CheckPayload
  CheckPayload -- No --> ReturnData["Return complete data frame\n[radar.py:55-55]"]
```
Sources: `[radar.py:44-59]()`

---

## Summary of I/O Constants and Functions

| Symbol / Function | Scope | Role in Connection & I/O |
| :--- | :--- | :--- |
| `addr` | Global String | Target device MAC address (`B8:92:1D:00:3F:61`) `[radar.py:17-17]()` |
| `uuid` | Global String | Target service UUID for SPP/RFCOMM matching `[radar.py:18-18]()` |
| `find_service()` | PyBluez API | Discovers active RFCOMM ports matching `addr` and `uuid` `[radar.py:23-23]()` |
| `BluetoothSocket(RFCOMM)` | PyBluez API | Instantiates a new RFCOMM socket handle `[radar.py:37-37]()` |
| `rx()` | Function | Accumulates raw socket data until a length-delimited frame is complete `[radar.py:44-55]()` |
| `tx()` | Function | Transmits raw byte sequences over the active socket `[radar.py:57-59]()` |

Sources: `[radar.py:17-59]()`

---

# Page: Replay and Custom Response Engine

# Replay and Custom Response Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packetData.dat](packetData.dat)
- [radar.py](radar.py)

</details>



## Purpose and Scope
This section details the runtime response architecture implemented in `radar.py`, which governs how the Raspberry Pi client interacts with the Cobra iRAD 900 Bluetooth RFCOMM session. The engine utilizes a dual-strategy approach: it first attempts to replay recorded packet sequences from a serialized database (`packetData.dat`), and upon a cache miss, falls back to a dynamic custom response mechanism featuring sequence number and rolling counter injection, alongside real-time alert detection.

---

## Packet Database and Loading
The engine initializes by loading a serialized trace of pre-recorded Bluetooth transactions stored in `packetData.dat` using Python's `pickle` module [radar.py:20-21](). Each entry in the loaded `packets` list is a dictionary containing metadata such as packet number, raw byte string, payload size, and a boolean `direction` flag (`False` for incoming detector-to-phone packets, `True` for outgoing phone-to-detector packets) [packetData.dat:1-22]().

Sources: [radar.py:17-21](), [packetData.dat:1-22]()

---

## The Replay Engine (`sendResponse`)
When an incoming packet is received from the detector, the function `sendResponse(data)` is invoked to search the pre-recorded packet database for an exact match of the incoming payload (`packet['direction'] == False`) [radar.py:61-66](). 

If a matching incoming packet is located at index `i`, the engine iterates through subsequent entries where `packet['direction']` is `True` (outgoing phone-to-detector packets) and transmits them sequentially using `tx(packets[j]['raw'])` [radar.py:68-75](). If a matching pattern is found and replayed, `sendResponse` returns `True`; otherwise, it returns `False` to trigger the fallback engine [radar.py:75-76]().

```mermaid
graph TD
    A["radar.py:85 rx()"] --> B["radar.py:91 check preamble 0x55"]
    B -->|Valid Preamble| C["radar.py:93 sendResponse(recv)"]
    C -->|Match Found| D["radar.py:70 iterate outgoing packets"]
    D --> E["radar.py:71 tx(packets[j]['raw'])"]
    C -->|No Match| F["radar.py:95 alert detection & fallback"]
```

Sources: [radar.py:61-76]()

---

## Custom Response Fallback and Injection
When `sendResponse()` fails to locate an exact replay match, the main loop falls back to generating a synthetic response [radar.py:93-105](). 

1. **Fallback Template**: A base hex string `CUSTOM_RESPONSE` is defined as `5506000200ff0042ff` [radar.py:82]().
2. **Sequence Number Injection**: The function `replaceChar(data, index, char)` [radar.py:78-79]() replaces the sequence byte in the template (at index 5) with the sequence value extracted from the incoming packet (`recv[5]`) [radar.py:103]().
3. **Rolling Counter Injection**: The counter byte (at index 8) is replaced with a dynamically decremented `counter` byte starting at `0xAE` and decrementing modulo 256 each iteration [radar.py:84](), [radar.py:104](), [radar.py:107]().
4. **Transmission**: The mutated custom packet is then sent to the detector via `tx(response)` [radar.py:105]().

```mermaid
graph TD
    A["radar.py:93 sendResponse returns False"] --> B["radar.py:103 replaceChar SEQ value from recv[5]"]
    B --> C["radar.py:104 replaceChar Counter value from counter"]
    C --> D["radar.py:105 tx(response)"]
    D --> E["radar.py:107 decrement counter"]
```

Sources: [radar.py:78-82](), [radar.py:103-107]()

---

## Alert Detection
Concurrently with the response fallback mechanism, incoming packets that miss the replay cache are inspected for radar alert bytes [radar.py:91-100](). 

The main loop verifies that the packet begins with the `0x55` preamble [radar.py:91]() and inspects byte offset `12` (`recv[12]`) [radar.py:95]():
* If `recv[12]` matches `0x4e`, it is treated as a standard heartbeat or non-alert state and passed [radar.py:95-96]().
* If `recv[12]` matches `0x41`, the client identifies an active alert condition and logs the alert type byte located at `recv[13]` (`print("ALERT: {}".format(hex(ord(recv[13]))))`) [radar.py:97-98]().
* Any other value at `recv[12]` triggers an `UNKNOWN ALERT` print statement [radar.py:99-100]().

```mermaid
graph TD
    A["radar.py:91 recv[0] == 0x55"] --> B["radar.py:93 sendResponse(recv)"]
    B -->|False| C["radar.py:95 check recv[12]"]
    C -->|0x4e| D["radar.py:95 pass normal state"]
    C -->|0x41| E["radar.py:97 print ALERT type from recv[13]"]
    C -->|Other| F["radar.py:100 print UNKNOWN ALERT"]
```

Sources: [radar.py:91-100]()

---

# Page: Capture Data Pipeline

# Capture Data Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [parseData.py](parseData.py)

</details>



## Purpose and Scope

The Capture Data Pipeline governs the offline processing workflow that converts raw Bluetooth packet captures from iOS into a structured, serialized database (`packetData.dat`). This pipeline is essential for analyzing the Cobra iRAD 900 protocol, as it ingests Apple `PacketLogger` logs, transforms them via Wireshark XML exports, and parses them using `PacketParser` to record message sequences, directions, and fragment reassemblies [parseData.py:1-11]().

For detailed technical specifications, refer to the child pages:
- For parsing logic, XML traversal, and fragment handling, see [parseData.py and PacketParser](#4.1).
- For asset formats, file structures, and database storage, see [Data Assets: captures, data.xml, packetData.dat](#4.2).

```mermaid
graph TD
    PKLG["BTServerCaptures/*.pklg"] -->|WiresharkExport| XML["data.xml"]
    XML -->|parseData.py:PacketParser| Parser["PacketParser class"]
    Parser -->|generateSerializedFile| DAT["packetData.dat"]
    DAT -->|LoadedAtRuntime| Radar["radar.py"]
```
*Sources: [parseData.py:1-80]()*

## Overview of the Pipeline Workflow

The offline processing workflow consists of three primary stages:
1. **Capture Collection**: Raw binary logs are captured from the iOS `BTServer` diagnostic tool and saved as `.pklg` files.
2. **Intermediate Export**: Captures are opened in Wireshark and exported into an XML format (`data.xml`) to facilitate programmatic text processing.
3. **Parsing and Serialization**: The script `parseData.py` reads `data.xml`, extracts hex payloads via the `PacketParser` class, determines packet direction based on Bluetooth MAC addresses, reassembles fragmented RFCOMM payloads, and dumps the parsed structures into `packetData.dat` via `pickle` [parseData.py:12-68]().

```mermaid
graph LR
    Sub1["1. Capture .pklg"] --> Sub2["2. Export data.xml"]
    Sub2 --> Sub3["3. Parse PacketParser"]
    Sub3 --> Sub4["4. Serialize packetData.dat"]
```
*Sources: [parseData.py:12-78]()*

## Related Child Pages

- **4.1 parseData.py and PacketParser**: Covers XML traversal, `fake-field-wrapper` extraction, direction determination by MAC address, fragment reassembly logic, `getResponse()`, and `pickle` output generation.
- **4.2 Data Assets: captures, data.xml, packetData.dat**: Covers the contents and roles of `BTServerCaptures/*.pklg`, the Wireshark XML export layout, and the serialized packet database used during runtime simulation.

---

# Page: parseData.py and PacketParser

# parseData.py and PacketParser

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data.xml](data.xml)
- [parseData.py](parseData.py)

</details>



## Purpose and Scope
The `parseData.py` script and its core class, `PacketParser`, form the offline data processing pipeline of the reverse-engineering framework. Their primary function is to parse Wireshark PDML XML exports (`data.xml`) generated from iOS `BTServer` packet captures (`.pklg`), extract raw Bluetooth RFCOMM payloads encapsulated within `fake-field-wrapper` XML nodes, determine transmission direction based on Bluetooth MAC addresses, reassemble fragmented packets, provide query interfaces via `getResponse()`, and serialize the processed packet database into `packetData.dat`.

Sources: `[parseData.py:1-80]`, `[data.xml:1-7]`

---

## 1. XML Parsing and Packet Extraction (`PacketParser.__init__`)

The initialization of `PacketParser` opens the XML file `data.xml` using Python's standard `xml.etree.ElementTree` module [parseData.py:14]. It iterates through each root XML element representing a captured frame [parseData.py:19-20]. 

For each packet entry, the parser performs the following extraction steps:
1. Extracts the frame sequence number (`num`) from the packet tree [parseData.py:20].
2. Evaluates the source or destination Bluetooth address to establish transmission direction [parseData.py:22]. A MAC address match of `b8:92:1d:00:3f:61` sets `sent` to `True` (indicating a phone-to-detector transmission) [parseData.py:22].
3. Locates the `fake-field-wrapper` node at the terminal position of the packet tree (`packet[-1]`) to retrieve the hex-encoded payload value [parseData.py:26-27]. If the node is missing, the packet is skipped [parseData.py:28-29].

```mermaid
graph TD
    A["XMLRoot"] --> B["PacketElement"]
    B --> C["ExtractNum [parseData.py:20]"]
    B --> D["CheckMAC [parseData.py:22]"]
    B --> E["ExtractFakeFieldWrapper [parseData.py:26]"]
    E --> F["BinasciiHexDecode [parseData.py:32]"]
    D --> G["DirectionAssignment [parseData.py:53]"]
    F --> H["RawBytes [parseData.py:32]"]
```
Sources: `[parseData.py:12-32]`, `[data.xml:1-75]`

---

## 2. Fragment Reassembly and Validation

Bluetooth RFCOMM messages captured in Wireshark can span multiple fragments across sequential frames. `PacketParser.__init__` handles fragment reassembly by inspecting the parsed raw byte array (`raw`) [parseData.py:32-50].

1. **Preamble Validation**: It verifies that the first byte of the raw payload matches the protocol preamble `0x55` [parseData.py:35-36]. If invalid, the packet is discarded.
2. **Payload Size Calculation**: The expected payload size is read from the second byte of the stream (`size = raw[1]`) [parseData.py:33].
3. **Fragment Aggregation**: If the length of `raw` is less than `size + 3`, the parser looks ahead at subsequent elements in the XML root (`root[j]`) [parseData.py:38-39]. If the subsequent frame shares the same MAC address direction and contains a `fake-field-wrapper`, its hex value is appended to both the string data and `raw` byte array until the complete packet length is satisfied [parseData.py:40-42].

```mermaid
graph TD
    A["CheckPreamble [parseData.py:35]"] -->|Valid 0x55| B["ReadSize [parseData.py:33]"]
    A -->|Invalid| C["DiscardPacket [parseData.py:36]"]
    B --> D["EvaluateLength [parseData.py:39]"]
    D -->|Length < Size + 3| E["InspectNextXMLNode [parseData.py:38]"]
    E --> F["AppendFakeFieldWrapper [parseData.py:41]"]
    F --> G["UpdateRawBytes [parseData.py:42]"]
    G --> D
    D -->|Length == Size + 3| H["StorePacketRecord [parseData.py:53]"]
```
Sources: `[parseData.py:32-54]`

---

## 3. Querying and Serialization

Once all packets are traversed and validated, `PacketParser` provides methods for querying responses and serializing the structured database [parseData.py:56-68].

### `getResponse()`
The `getResponse(received, direction = False)` method iterates through `self.packets` to find a packet matching the `received` raw byte sequence [parseData.py:56-59]. Upon a match, it scans subsequent packets to locate the first response travelling in the opposite transmission `direction`, returning its data payload [parseData.py:60-64].

### `generateSerializedFile()`
The `generateSerializedFile(filename)` method dumps the internal `self.packets` list into a binary file (`packetData.dat`) using Python's `pickle` module with protocol version 2 [parseData.py:66-68].

```mermaid
graph TD
    A["main [parseData.py:71]"] --> B["PacketParser.data.xml [parseData.py:72]"]
    B --> C["PacketParser.__init__ [parseData.py:13]"]
    C --> D["PopulatePacketsList [parseData.py:53]"]
    D --> E["PacketParser.getResponse [parseData.py:56]"]
    D --> F["PacketParser.generateSerializedFile [parseData.py:66]"]
    F --> G["PickleDumpPacketDataDat [parseData.py:67]"]
```
Sources: `[parseData.py:56-80]`

---

## Summary of Key Code Symbols

| Symbol / Function | File Path | Role |
| :--- | :--- | :--- |
| `PacketParser` | `[parseData.py:12-68]()` | Core class for XML ingestion, fragment reassembly, and serialization. |
| `__init__()` | `[parseData.py:13-54]()` | Parses XML elements, validates MAC addresses, extracts `fake-field-wrapper`, and reassembles fragments. |
| `getResponse()` | `[parseData.py:56-64]()` | Queries packet log for matching input sequences and returns corresponding responses. |
| `generateSerializedFile()` | `[parseData.py:66-68]()` | Serializes parsed packet dictionaries into `packetData.dat`. |
| `main()` | `[parseData.py:71-79]()` | Execution entry point initializing parser on `data.xml`. |

Sources: `[parseData.py:12-80]`

---

# Page: Data Assets: captures, data.xml, packetData.dat

# Data Assets: captures, data.xml, packetData.dat

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BTServerCaptures/BTServer - with alerts.pklg](BTServerCaptures/BTServer - with alerts.pklg)
- [data.xml](data.xml)
- [packetData.dat](packetData.dat)

</details>



This page covers the core data assets used in the reverse-engineering pipeline for the Cobra iRAD 900 protocol. It details the contents, internal structures, and lifecycle roles of the raw iOS PacketLogger captures (`BTServerCaptures/*.pklg`), the intermediate Wireshark PDML XML export (`data.xml`), and the final serialized Python packet database (`packetData.dat`).

---

## 1. Raw Binary Capture Files (`BTServerCaptures/*.pklg`)

The raw binary logs generated by the iOS `BTServer` daemon via Apple's PacketLogger utility serve as the primary source of truth for all recorded Bluetooth transactions [BTServerCaptures/BTServer - with alerts.pklg:1-46](). 

These files capture low-level HCI (Host Controller Interface) events, ACL data packets, L2CAP signaling, and RFCOMM multiplexer streams. Within `BTServerCaptures/BTServer - with alerts.pklg`, captured frames record the complete session establishment, including:
* Device discovery and inquiries [BTServerCaptures/BTServer - with alerts.pklg:27-32]()
* Service Discovery Protocol (SDP) records for SPP ("SPP Dev") and Wireless iAP ("Wireless iAP") [BTServerCaptures/BTServer - with alerts.pklg:27-33]()
* RFCOMM connection multiplexing and frame exchanges [BTServerCaptures/BTServer - with alerts.pklg:1-46]()
* Handshake payloads, alert triggers, and MFi authentication certificates [BTServerCaptures/BTServer - with alerts.pklg:4-5]()

Sources: `BTServerCaptures/BTServer - with alerts.pklg:1-46`

---

## 2. Intermediate Wireshark PDML XML Export (`data.xml`)

To bridge binary PacketLogger formats with programmatic parsing scripts, captures are exported to Wireshark's Packet Details Markup Language (PDML) XML format (`data.xml`). 

The XML structure wraps each captured packet in hierarchical protocol elements [data.xml:5-69]():
* `<proto name="geninfo">`: General packet metadata such as frame number (`num`), frame length (`len`), captured length (`caplen`), and precise epoch timestamps [data.xml:6-11]().
* `<proto name="frame">`: Frame-level encapsulation types (PacketLogger type `118`) and protocol layers present (`bluetooth:packetlogger:bthci_acl:btl2cap:btrfcomm`) [data.xml:12-26]().
* `<proto name="bluetooth">` and `<proto name="bthci_acl">`: Source and destination Bluetooth Device Addresses (BD_ADDR), link control states, connection handles, and packet boundary flags [data.xml:27-52]().
* `<proto name="btl2cap">`: L2CAP channel identifiers (`cid`), payload lengths, and Protocol/Service Multiplexers (`psm` for RFCOMM `0x0003`) [data.xml:53-58]().
* `<proto name="btrfcomm">`: RFCOMM multiplexer headers, Direction/Command flags, and Data Link Connection Identifiers (`dlci`) [data.xml:59-69]().

```mermaid
title "Capture Data Transformation Pipeline"
graph TD
  PKLG["BTServerCaptures/BTServer - with alerts.pklg"] -->|WiresharkExport| XML["data.xml"]
  XML -->|parseData.py| PKL["packetData.dat"]

  sub5["Parsed Data Structure"]
  PKL --> sub5
```
Sources: `BTServerCaptures/BTServer - with alerts.pklg:1-46`, `data.xml:1-69`, `packetData.dat:1-22`

---

## 3. Serialized Packet Database (`packetData.dat`)

The `packetData.dat` file is a Python `pickle`-serialized collection of parsed packet dictionaries [packetData.dat:1-22](). It serves as the offline repository used by the runtime client (`radar.py`) to query, replay, and match incoming radar detector frames.

Each entry in the pickled dataset contains structured metadata fields:
* `num`: The unique packet sequence number or frame ID string (e.g., `"272"`, `"282"`) [packetData.dat:1-5]().
* `data`: Hexadecimal string representation of the payload or formatted field mapping [packetData.dat:1-5]().
* `raw`: Encoded byte string containing raw packet contents, decoded via latin1 codecs [packetData.dat:1-6]().
* `direction`: Transmission direction flags indicating host-to-device or device-to-host flow [packetData.dat:1-6]().
* `size`: Integer byte size of the payload [packetData.dat:1-6]().

### Protocol Asset Storage
Beyond standard framing, `packetData.dat` stores critical initialization blocks such as:
* MFi authentication certificate chains [packetData.dat:9-19]()
* iAP identification attributes (firmware version strings like `S18m-4-bN`, device names like `iRadar`, and bundle identifiers like `com.cobra.irad`) [packetData.dat:6-20]()

```mermaid
title "Pickle Object Structure in packetData.dat"
graph TD
  DAT["packetData.dat"] -->|Unpickle| DICT["List of Packet Dictionaries"]
  DICT --> NUM["num: str"]
  DICT --> DATA["data: hex string"]
  DICT --> RAW["raw: latin1 encoded bytes"]
  DICT --> DIR["direction: int/bytes"]
  DICT --> SZ["size: int"]
```
Sources: `packetData.dat:1-22`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BTServerCaptures/BTServer.pklg](BTServerCaptures/BTServer.pklg)
- [README.md](README.md)
- [parseData.py](parseData.py)
- [radar.py](radar.py)

</details>



## Purpose and Scope
This section defines the key networking terms, Bluetooth protocols, Apple MFi authentication artifacts, data capture formats, and internal codebase classes/variables used throughout the `Reverse-Engineering-Bluetooth-Protocols` repository. Each entry links its conceptual definition to its concrete implementation and references across the codebase files.

---

## Technical Term Definitions

### iRAD 900
The target hardware device—a Cobra Bluetooth-enabled radar detector whose communication protocol is reverse-engineered [README.md:1-2](). It communicates over RFCOMM and expects structured byte arrays matching specific sequence and ACK constraints [README.md:17-38]().

### RFCOMM
Radio Frequency Communication. A Bluetooth protocol providing emulated RS-232 serial ports (SPP), over which all raw telemetry, alert payloads, and acknowledgments are exchanged between the iRAD 900 and the client [README.md:17]().

### SPP
Serial Port Profile. A Bluetooth profile utilized by the detector and iOS application to establish a virtual serial data pipe [BTServerCaptures/BTServer.pklg:31]().

### iAP & MFi
Accessory Protocol (iAP) and Made for iPhone (MFi). Apple's proprietary authentication framework and protocol stack. During initial connection setup, the iOS app and iRAD 900 exchange Apple accessory certificates and handshakes before application-level polling begins [BTServerCaptures/BTServer.pklg:18-22]().

### BTServer
The internal iOS daemon responsible for managing Bluetooth connections and logging raw packet captures into `.pklg` format [README.md:12]().

### .pklg
Packet log file format generated by `BTServer` on jailbroken iOS devices, storing raw Bluetooth HCI and RFCOMM traffic. Stored in the repository under `BTServerCaptures/*.pklg` [README.md:12, 73]().

### Preamble
A mandatory 1-byte magic header value (`0x55`) that signals the beginning of a new payload packet, verified during both packet parsing (`parseData.py`) and runtime reception (`radar.py`) [README.md:23-36](), [parseData.py:35](), [radar.py:91]().

### SEQ & ACK
* **SEQ (Sequence Number):** A 1-byte counter sent by the radar detector in its telemetry frames [README.md:27-38]().
* **ACK (Acknowledgment):** A corresponding 1-byte value that the client (`radar.py`) must echo back inside response packets to prevent the detector from disconnecting [README.md:38-57](), [radar.py:103]().

### Counter
A 1-byte rolling counter value included in responses sent from the client to the radar detector (`iPhone -> Detector`), which decrements by 1 on each transmitted response frame (`counter = (counter - 1) % 256`) [README.md:55-57](), [radar.py:84, 107]().

### Alert Type
A specific byte value within detector telemetry frames indicating whether an alert is active (`0x41`) or idle (`0x4e`), along with a secondary subtype byte designating the alert category [README.md:29-41](), [radar.py:95-100]().

### Replay Attack
The core simulation strategy implemented in `radar.py`. Rather than fully implementing initial state machine negotiation, the client matches incoming detector packets against a serialized history (`packetData.dat`) and replays pre-recorded valid responses [README.md:62-66](), [radar.py:61-76]().

### PacketParser
A Python class defined in `parseData.py` that processes Wireshark XML exports (`data.xml`), extracts hex payloads via `fake-field-wrapper`, handles message fragmentation, and serializes records into `packetData.dat` [parseData.py:12-68]().

### fake-field-wrapper
An XML element tag generated in Wireshark packet exports that encapsulates raw protocol field values, parsed by `PacketParser` to extract raw hex strings [parseData.py:26-27]().

### PyBluez
A Python Bluetooth wrapper library (`import bluetooth`) utilized in `radar.py` to discover services via UUID/MAC addressing, establish `BluetoothSocket` connections over `RFCOMM`, and handle socket I/O [radar.py:13, 37]().

### com.cobra.irad
The iOS application bundle identifier associated with the official Cobra iRadar client, discovered within MFi and SPP service negotiation logs [BTServerCaptures/BTServer.pklg:17, 26]().

---

## Architecture Mapping Diagrams

### Term-to-Code Mapping: Parsing and Serialization
The following diagram maps high-level reverse-engineering concepts to their respective code entities in `parseData.py`.

```mermaid
graph TD
    A["WiresharkXML (data.xml)"] --> B["PacketParser (parseData.py:12)"]
    B --> C["fake-field-wrapper (parseData.py:26)"]
    C --> D["Raw Hex Extraction (parseData.py:32)"]
    D --> E["Preamble Validation 0x55 (parseData.py:35)"]
    E --> F["Fragment Reassembly (parseData.py:39)"]
    F --> G["Serialized Database (packetData.dat)"]

    sub: Sources
    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
    style F fill:none
    style G fill:none
```
Sources: [parseData.py:12-68]()

### Runtime Flow Mapping: Client Socket and Replay Engine
This diagram links protocol elements (`SEQ`, `ACK`, `Counter`, `Alert Type`) to runtime functions in `radar.py`.

```mermaid
graph TD
    H["Bluetooth Device (iRAD 900)"] -->|RFCOMM stream| I["rx() (radar.py:44)"]
    I --> J["Preamble & SEQ Check (radar.py:91)"]
    J -->|Alert Byte 0x41| K["Alert Detection (radar.py:97)"]
    J -->|Known Packet| L["sendResponse() (radar.py:61)"]
    J -->|Unknown Fallback| M["CUSTOM_RESPONSE (radar.py:82)"]
    M --> N["replaceChar SEQ injection (radar.py:103)"]
    M --> O["replaceChar Counter injection (radar.py:104)"]
    N --> P["tx() (radar.py:57)"]
    O --> P
    P -->|ACK & Counter| H

    sub: Sources
    style H fill:none
    style I fill:none
    style J fill:none
    style K fill:none
    style L fill:none
    style M fill:none
    style N fill:none
    style O fill:none
    style P fill:none
```
Sources: [radar.py:44-113]()