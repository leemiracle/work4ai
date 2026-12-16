<!-- source: DeepWiki mcp.deepwiki.com · repo brandonasuncion/Reverse-Engineering-Bluetooth-Protocols · page 1 Overview · fetched 2026-11-16 -->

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

