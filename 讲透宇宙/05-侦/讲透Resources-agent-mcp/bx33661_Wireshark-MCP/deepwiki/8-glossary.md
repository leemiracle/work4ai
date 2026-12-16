<!-- source: DeepWiki mcp.deepwiki.com · repo bx33661/Wireshark-MCP · page 8 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/sync_skills.py](scripts/sync_skills.py)
- [skills/manifest.json](skills/manifest.json)
- [src/wireshark_mcp/profiles.py](src/wireshark_mcp/profiles.py)
- [src/wireshark_mcp/tool_annotations.py](src/wireshark_mcp/tool_annotations.py)
- [src/wireshark_mcp/tools/anomaly.py](src/wireshark_mcp/tools/anomaly.py)
- [src/wireshark_mcp/tools/forensics.py](src/wireshark_mcp/tools/forensics.py)
- [src/wireshark_mcp/tools/formatting.py](src/wireshark_mcp/tools/formatting.py)
- [src/wireshark_mcp/tools/ics.py](src/wireshark_mcp/tools/ics.py)
- [src/wireshark_mcp/tools/iot.py](src/wireshark_mcp/tools/iot.py)
- [src/wireshark_mcp/tools/protocol.py](src/wireshark_mcp/tools/protocol.py)
- [src/wireshark_mcp/tools/registry.py](src/wireshark_mcp/tools/registry.py)
- [src/wireshark_mcp/tools/threat.py](src/wireshark_mcp/tools/threat.py)
- [src/wireshark_mcp/tshark/client.py](src/wireshark_mcp/tshark/client.py)
- [tests/test_advanced.py](tests/test_advanced.py)
- [tests/test_anomaly.py](tests/test_anomaly.py)
- [tests/test_client.py](tests/test_client.py)
- [tests/test_forensics.py](tests/test_forensics.py)
- [tests/test_skill_distribution.py](tests/test_skill_distribution.py)

</details>



This page defines codebase-specific terms, domain jargon, and abbreviations used throughout the Wireshark MCP project. It serves as a technical reference for onboarding engineers to understand the internal nomenclature and how these concepts map to implementation.

## Core Concepts

| Term | Definition | Code Pointer |
|:---|:---|:---|
| **Envelope** | The canonical JSON structure used to wrap all tool outputs, ensuring a consistent interface for LLMs and preventing raw binary/TSV data from being misparsed. | [src/wireshark_mcp/tshark/client.py:73-85]() |
| **Mixin Architecture** | The design pattern used to compose the `WiresharkSuiteClient` from specialized functional modules (Packets, Stats, Extraction, etc.). | [src/wireshark_mcp/tshark/client.py:27-35]() |
| **Tool Profile** | A configuration-driven filter (`full`, `analysis`, `core`) that determines which tools are advertised to the MCP client to manage context window costs. | [README.md:103-113]() |
| **Recommendation Engine** | A logic layer in `wireshark_open_file` that suggests specific tools based on the protocol hierarchy detected in a pcap. | [src/wireshark_mcp/tools/registry.py:38-156]() |
| **Result Cache** | An LRU cache keyed by file path, mtime, and command arguments to prevent redundant `tshark` executions. | [src/wireshark_mcp/tshark/client.py:65-65]() |

### Data Flow: Natural Language to Tool Execution

The following diagram bridges the "Natural Language Space" (user intent) to the "Code Entity Space" (specific functions and classes).

**Intent to Entity Mapping**
```mermaid
graph TD
    User["User: 'Analyze this pcap'"] -- "1. Intent" --> FastMCP["FastMCP App"]
    FastMCP -- "2. Dispatch" --> ToolRegistry["ToolRegistry.register()"]
    
    subgraph "Code Entity Space"
        ToolRegistry --> WOF["wireshark_open_file"]
        WOF -- "3. Inspect" --> TSClient["TSharkClient.get_file_info()"]
        WOF -- "4. Recommend" --> PTM["PROTOCOL_TOOL_MAP"]
        PTM -- "5. Suggest" --> WAP["wireshark_analyze_protocol"]
    end
    
    WAP -- "6. Execute" --> Handlers["ProtocolHandlers (e.g., _modbus, _tls_handshakes)"]
    Handlers -- "7. Wrap" --> Envelope["_ok() Envelope"]
```
Sources: [src/wireshark_mcp/tools/registry.py:159-204](), [src/wireshark_mcp/tools/ics.py:12-157](), [src/wireshark_mcp/tshark/client.py:73-85]()

---

## Domain Terms & Jargon

### Beaconing
A periodic communication pattern typically associated with Command and Control (C2) traffic. In this codebase, it is detected by calculating the **Jitter Coefficient**.
*   **Implementation:** `_compute_jitter` calculates `stddev / mean` of connection intervals. A value near 0.0 indicates high periodicity.
*   **Code:** [src/wireshark_mcp/tools/anomaly.py:16-23]()
*   **Tests:** [tests/test_anomaly.py:38-58]()

### JA3 / JA3S Fingerprinting
A method for fingerprinting TLS clients (JA3) and servers (JA3S) by hashing fields in the `Client Hello` and `Server Hello` messages.
*   **Implementation:** `wireshark_extract_fingerprints` runs two separate `tshark` passes because JA3 requires `tls.handshake.type == 1` and JA3S requires `type == 2`.
*   **Database:** Loaded from `~/.wireshark-mcp/fingerprints/*.json`.
*   **Code:** [src/wireshark_mcp/tools/forensics.py:54-115]()
*   **Sources:** [tests/test_forensics.py:59-145]()

### Protocol Handler
A specialized async function designed to extract domain-specific fields for a single protocol (e.g., S7comm, Modbus, MQTT).
*   **Implementation:** These are gathered via `make_protocol_handlers`, `make_ics_handlers`, and `make_iot_handlers`.
*   **Logic:** They map human-readable requests to complex `tshark` display filters and field extractions.
*   **Code:** [src/wireshark_mcp/tools/ics.py:12-157](), [src/wireshark_mcp/tools/iot.py:12-136]()

### Sandbox (Path Sandbox)
A security feature that restricts `tshark` and other binaries to reading/writing files only within specific allowed directories.
*   **Implementation:** Managed by `ValidationMixin` and enforced in `TSharkClient.__init__`.
*   **Code:** [src/wireshark_mcp/tshark/client.py:67-70]()
*   **Tests:** [tests/test_client.py:47-80]()

---

## Technical Component Interaction

This diagram illustrates the relationship between the high-level MCP tools and the underlying `TSharkClient` mixin architecture.

**Tool to Mixin Interaction**
```mermaid
graph TD
    subgraph "MCP Tool Layer"
        DetectBeacon["wireshark_detect_beaconing"]
        ExtractFields["wireshark_extract_fields"]
        TCPHealth["wireshark_analyze_tcp_health"]
    end

    subgraph "WiresharkSuiteClient (TSharkClient)"
        EM["ExtractionMixin.extract_fields()"]
        PM["PacketsMixin.get_packet_list()"]
        SM["StatsMixin.get_protocol_stats()"]
    end

    DetectBeacon -- "Calls" --> EM
    ExtractFields -- "Calls" --> EM
    TCPHealth -- "Calls" --> PM
    TCPHealth -- "Calls" --> EM

    EM -- "Runs" --> RC["_run_command()"]
    PM -- "Runs" --> RC
    RC -- "Consults" --> Cache["ResultCache"]
```
Sources: [src/wireshark_mcp/tshark/client.py:27-35](), [src/wireshark_mcp/tools/anomaly.py:34-42](), [src/wireshark_mcp/tools/protocol.py:25-79]()

---

## Abbreviations

*   **C2:** Command and Control.
*   **ICS / SCADA:** Industrial Control Systems / Supervisory Control and Data Acquisition (e.g., Modbus, S7comm). [src/wireshark_mcp/tools/ics.py:1-3]()
*   **IOT:** Internet of Things (e.g., CoAP, Zigbee). [src/wireshark_mcp/tools/iot.py:1-3]()
*   **TSV:** Tab-Separated Values. The default format for `tshark -T fields`. [src/wireshark_mcp/tools/formatting.py:60-90]()
*   **LRU:** Least Recently Used. The eviction policy for the `ResultCache`. [src/wireshark_mcp/tshark/cache.py:1-20]()

Sources: [src/wireshark_mcp/tools/anomaly.py](), [src/wireshark_mcp/tools/registry.py](), [src/wireshark_mcp/tshark/client.py](), [src/wireshark_mcp/tools/ics.py](), [src/wireshark_mcp/tools/iot.py](), [tests/test_anomaly.py](), [tests/test_forensics.py](), [tests/test_client.py]()