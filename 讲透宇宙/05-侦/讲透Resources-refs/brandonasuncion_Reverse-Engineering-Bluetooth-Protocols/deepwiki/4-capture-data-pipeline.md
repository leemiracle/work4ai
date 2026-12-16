<!-- source: DeepWiki mcp.deepwiki.com · repo brandonasuncion/Reverse-Engineering-Bluetooth-Protocols · page 4 Capture Data Pipeline · fetched 2026-11-16 -->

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

