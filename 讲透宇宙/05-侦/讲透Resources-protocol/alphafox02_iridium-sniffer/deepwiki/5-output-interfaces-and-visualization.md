<!-- source: DeepWiki mcp.deepwiki.com · repo alphafox02/iridium-sniffer · page 5 Output Interfaces and Visualization · fetched 2026-11-16 -->

# Output Interfaces and Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [basestation.c](basestation.c)
- [burst_detect.h](burst_detect.h)
- [frame_output.c](frame_output.c)
- [frame_output.h](frame_output.h)
- [gsmtap.c](gsmtap.c)
- [net_util.h](net_util.h)
- [web_map.c](web_map.c)
- [web_map.h](web_map.h)

</details>



The `iridium-sniffer` pipeline produces a variety of data products, ranging from raw demodulated bitstreams to high-level application layer messages like ACARS and aircraft positions. This page provides a high-level overview of the available output sinks and visualization tools.

Beyond the standard `stdout` RAW format used for compatibility with the `iridium-toolkit`, the system supports real-time web-based mapping, network-based protocol feeds, and industry-standard aircraft tracking interfaces.

## Output Architecture Overview

The `frame_output.c` module serves as the primary dispatcher for demodulated frames [frame_output.c:160-161](). It handles the serialization of frames into the `iridium-toolkit` RAW format [frame_output.c:182-192]() and optionally broadcasts them over a ZMQ PUB socket [frame_output.c:89-96]().

### Data Flow Diagram: Output Dispatching

This diagram illustrates how data flows from the `frame_consumer` thread into various output interfaces.

"Output Dispatch Architecture"
```mermaid
graph TD
    subgraph "Code Entity Space"
        FC["frame_consumer_thread"]
        FO["frame_output_print"]
        FOI["frame_output_print_ida"]
        ZMQ["zmq_send (PUB)"]
        WM["web_map_add_*"]
        GS["gsmtap_send"]
        BS["basestation_send"]
    end

    subgraph "Natural Language Space"
        FC -->|demod_frame_t| FO
        FO -->|RAW String| STDOUT["stdout (RAW)"]
        FO -->|RAW String| ZMQ
        
        FC -->|ida_burst_t| FOI
        FOI -->|IDA String| STDOUT
        
        FC -->|ira_data_t| WM
        FC -->|ibc_data_t| WM
        FC -->|aircraft_pos| WM
        
        FC -->|LAPDm Payload| GS
        FC -->|SBS MSG,3| BS
    end
```
Sources: [frame_output.c:160-199](), [frame_output.c:203-242](), [web_map.c:207-240](), [gsmtap.c:59-62](), [basestation.c:286-300]()

## Web Map Server

The `iridium-sniffer` includes an embedded HTTP server [web_map.c:11-20]() that provides a real-time visualization of the Iridium constellation and captured traffic. It uses a Leaflet.js single-page application (SPA) to render satellites, beam centers, and aircraft positions on an OpenStreetMap base.

Key features of the Web Map:
* **Real-time Updates**: Uses Server-Sent Events (SSE) via the `/api/events` endpoint to push JSON updates at 1 Hz [web_map.c:19]().
* **State Management**: Maintains circular buffers for Ring Alerts (IRA), Beam centers, Mobile Terminal (MT) positions, and Aircraft tracks [web_map.c:126-155]().
* **Coordinate Conversion**: Handles the conversion of Iridium geocentric XYZ coordinates into Latitude/Longitude for mapping [web_map.h:46-48]().

For implementation details on the HTTP server, JSON serialization, and aircraft tracking logic, see [Web Map Server](#5.1).

Sources: [web_map.c:11-20](), [web_map.c:126-155](), [web_map.h:11-13]()

## Auxiliary Output Interfaces

Several auxiliary interfaces allow `iridium-sniffer` to integrate with external protocol analyzers and aggregators.

### GSMTAP (Wireshark Integration)
The system can encapsulate reassembled Iridium LAPDm frames into GSMTAP headers [gsmtap.c:23-36](). These are sent via UDP to port 4729, allowing real-time protocol analysis in Wireshark [gsmtap.c:5-6](). The ARFCN field is mapped from the Iridium L-band frequency [gsmtap.c:66-69]().

### BaseStation SBS
For aircraft tracking, the system implements the BaseStation SBS-1 format [basestation.c:4-6](). It can act as a TCP server or a push client [basestation.c:52-53](), sending `MSG,3` lines containing aircraft hex codes, positions, altitudes, and headings [basestation.c:286-310]().

### ZMQ Publishing
If compiled with `HAVE_ZMQ`, the sniffer can publish RAW format lines over a ZMQ PUB socket [frame_output.c:107-129](). This enables multi-consumer architectures where multiple `iridium-toolkit` scripts can process the same stream simultaneously.

For details on configuring these feeds and their packet formats, see [Auxiliary Output Interfaces](#5.2).

Sources: [gsmtap.c:23-36](), [basestation.c:286-310](), [frame_output.c:107-129]()

## Interface Comparison

| Interface | Protocol | Data Type | Primary Use Case |
|-----------|----------|-----------|------------------|
| **stdout** | Pipe/Text | RAW / IDA | CLI logging, `iridium-toolkit` |
| **Web Map** | HTTP/SSE | JSON | Real-time visual monitoring |
| **GSMTAP** | UDP | LAPDm | Wireshark protocol analysis |
| **SBS** | TCP | MSG,3 | Virtual Radar Server (VRS) |
| **ZMQ** | ZMQ PUB | RAW | Distributed processing |

Sources: [frame_output.c:182-192](), [web_map.c:19](), [gsmtap.c:5-6](), [basestation.c:4-6](), [frame_output.c:31-35]()

## System Entity Mapping

This diagram maps the high-level output concepts to the specific C functions and structures responsible for generating them.

"Output Entity Mapping"
```mermaid
graph LR
    subgraph "Visualization"
        WM["web_map.c"]
        WM_INIT["web_map_init()"]
        WM_JSON["build_json()"]
    end

    subgraph "Network Feeds"
        GS["gsmtap.c"]
        GS_SEND["gsmtap_send()"]
        BS["basestation.c"]
        BS_SEND["basestation_send_pos()"]
    end

    subgraph "Core Output"
        FO["frame_output.c"]
        FO_RAW["frame_output_print()"]
        FO_IDA["frame_output_print_ida()"]
    end

    FO_RAW -.->|calls| WM
    FO_IDA -.->|calls| GS
    FO_IDA -.->|calls| BS
```
Sources: [frame_output.c:160](), [frame_output.c:203](), [web_map.c:24](), [gsmtap.c:59](), [basestation.c:286]()

---

