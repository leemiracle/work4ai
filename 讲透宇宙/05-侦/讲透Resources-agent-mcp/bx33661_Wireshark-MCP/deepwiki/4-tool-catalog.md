<!-- source: DeepWiki mcp.deepwiki.com · repo bx33661/Wireshark-MCP · page 4 Tool Catalog · fetched 2026-11-16 -->

# Tool Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.python-version](.python-version)
- [src/wireshark_mcp/tools/__init__.py](src/wireshark_mcp/tools/__init__.py)
- [src/wireshark_mcp/tools/formatting.py](src/wireshark_mcp/tools/formatting.py)
- [src/wireshark_mcp/tools/registry.py](src/wireshark_mcp/tools/registry.py)

</details>



The Wireshark MCP Tool Catalog provides a high-level overview of the 51 specialized tools available to the AI agent. These tools are thin wrappers around the `TSharkClient`, providing structured access to packet data, protocol statistics, security analysis, and file manipulation.

All tools follow a consistent naming convention (`wireshark_<action>_<subject>`) and return a standardized envelope containing the execution status, the raw command executed, and the formatted output [src/wireshark_mcp/tools/envelope.py:1-20]().

### Tool Registration and Discovery
Tools are registered during server startup via the `ToolRegistry` [src/wireshark_mcp/tools/registry.py:159-167](). The registry uses a set of factory functions to assemble the tool surface. While the tool surface is static, the `wireshark_open_file` tool uses the `PROTOCOL_TOOL_MAP` to recommend specific tools based on the protocol hierarchy found in a given PCAP [src/wireshark_mcp/tools/registry.py:46-156]().

### System Architecture: Tool Dispatch
The following diagram illustrates how natural language requests from the LLM are mapped to internal code entities and eventually to Wireshark binaries.

**Tool Dispatch Workflow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL["LLM Request: 'Show me HTTP traffic'"]
    end

    subgraph "Code Entity Space (MCP Server)"
        App["WiresharkMCP (FastMCP)"]
        Registry["ToolRegistry"]
        ToolFn["wireshark_extract_http_requests"]
    end

    subgraph "Execution Layer (TShark Client)"
        Client["TSharkClient (WiresharkSuiteClient)"]
        Mixin["ExtractionMixin"]
        Cmd["_run_command()"]
    end

    subgraph "Binary Space"
        TS["tshark binary"]
    end

    NL -->|Calls| App
    App -->|Lookup| Registry
    Registry -->|Invokes| ToolFn
    ToolFn -->|Calls| Mixin
    Mixin -->|Formats Args| Cmd
    Cmd -->|Executes| TS
```
Sources: [src/wireshark_mcp/tools/registry.py:168-190](), [src/wireshark_mcp/tshark/client.py:17-45]()

---

### 4.1 Packet Extraction and Navigation Tools
These tools provide the primary means of exploring a capture file. They allow for retrieving packet lists, viewing full dissection details, and searching for specific strings or hex patterns within the frame data.

*   **Key Tools:** `wireshark_get_packet_list`, `wireshark_get_packet_details`, `wireshark_search_packets`, `wireshark_follow_stream`.
*   **Purpose:** Navigating the "Packet List" and "Packet Details" panes of a traditional Wireshark GUI via text.

For details, see [Packet Extraction and Navigation Tools](#4.1).

### 4.2 Statistics Tools
Statistics tools provide high-level summaries of capture content, allowing the agent to identify top talkers, protocol distribution, and timing issues without reading individual packets.

*   **Key Tools:** `wireshark_stats_protocol_hierarchy`, `wireshark_stats_conversations`, `wireshark_quick_analysis`.
*   **Purpose:** Triage and overview of large capture files.

For details, see [Statistics Tools](#4.2).

### 4.3 Protocol Analysis Tool
The `wireshark_analyze_protocol` tool is a polymorphic entry point that dispatches specialized analysis logic based on a `ProtocolLiteral` enum. It supports a wide range of protocols from standard IT (TLS, DHCP) to IoT (Zigbee, CoAP) and Industrial Control Systems (Modbus, S7comm, DNP3).

**Protocol Handler Dispatch**
```mermaid
graph LR
    subgraph "wireshark_analyze_protocol"
        P["Protocol Argument"]
    end

    subgraph "Factory Dispatchers"
        F1["make_protocol_handlers"]
        F2["make_ics_handlers"]
        F3["make_iot_handlers"]
    end

    subgraph "Specialized Logic"
        L1["TLS Handshake Analysis"]
        L2["MQTT Topic Analysis"]
        L3["Modbus Register Scan"]
    end

    P --> F1 & F2 & F3
    F1 --> L1
    F2 --> L3
    F3 --> L2
```
Sources: [src/wireshark_mcp/tools/protocol.py:1-50]()

For details, see [Protocol Analysis Tool](#4.3).

### 4.4 Security and Anomaly Detection Tools
These tools implement heuristics to detect malicious or anomalous behavior, such as potential data exfiltration, beaconing patterns, port scanning, and ARP spoofing.

*   **Key Tools:** `wireshark_detect_beaconing`, `wireshark_detect_exfiltration`, `wireshark_extract_credentials`.
*   **Purpose:** Automated threat hunting and security auditing.

For details, see [Security and Anomaly Detection Tools](#4.4).

### 4.5 Forensics, Enrichment, and Advanced Tools
Advanced tools provide deeper insights through external enrichment (GeoIP), cryptographic fingerprinting (JA3), and signature matching (YARA). They also allow for modifying how TShark interprets data via `decode_as` overrides.

*   **Key Tools:** `wireshark_extract_fingerprints`, `wireshark_geoip_enrich`, `wireshark_yara_scan`.
*   **Purpose:** Deep-dive forensics and protocol debugging.

For details, see [Forensics, Enrichment, and Advanced Tools](#4.5).

### 4.6 File Manipulation and Capture Tools
These tools interact with the filesystem and network interfaces. They enable the merging of multiple PCAPs, trimming large files for easier analysis, and performing live captures.

*   **Key Tools:** `wireshark_merge_pcaps`, `wireshark_editcap_trim`, `wireshark_capture`.
*   **Purpose:** Capture management and data preparation.

For details, see [File Manipulation and Capture Tools](#4.6).

---

### Output Management
To prevent overwhelming the LLM's context window, all tool outputs are processed by `smart_truncate` [src/wireshark_mcp/tools/formatting.py:32-60](). Tabular data is further managed by `summarize_tabular`, which limits the number of rows displayed while providing hints for pagination [src/wireshark_mcp/tools/formatting.py:63-72]().

**Sources:**
- [src/wireshark_mcp/tools/registry.py:38-156]() (Protocol Map)
- [src/wireshark_mcp/tools/registry.py:168-190]() (Tool Factories)
- [src/wireshark_mcp/tools/formatting.py:9-72]() (Formatting Utilities)
- [src/wireshark_mcp/tools/envelope.py:1-20]() (Response Format)

---

