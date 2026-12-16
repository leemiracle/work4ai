<!-- source: DeepWiki mcp.deepwiki.com · repo 0xKoda/WireMCP · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package.json](package.json)

</details>



## Purpose and Scope

This document provides a high-level introduction to WireMCP, explaining its core purpose as a Model Context Protocol (MCP) server for network analysis and how it enables Large Language Models to perform network traffic analysis and threat detection. For detailed information about individual network analysis tools, see [Network Analysis Tools](#3). For comprehensive architectural details, see [Architecture](#2). For installation and setup instructions, see [Setup and Development](#5).

## What is WireMCP

WireMCP is an MCP server that bridges the gap between Large Language Models and network analysis capabilities. It exposes seven specialized network analysis tools through the Model Context Protocol, allowing LLMs to capture live network traffic, analyze PCAP files, perform threat intelligence lookups, and extract security-relevant information from network data.

The system leverages Wireshark's `tshark` command-line tool as its core network analysis engine, transforming raw packet data into structured JSON outputs that LLMs can interpret and reason about. This enables LLMs to assist with network diagnostics, threat hunting, anomaly detection, and security analysis tasks.

**Sources:** [README.md:1-25](), [package.json:1-19]()

## Core Architecture Overview

WireMCP operates as a standalone MCP server that communicates with LLM clients through the standardized MCP protocol. The following diagram illustrates the core system components and their relationships:

### WireMCP Core System Architecture

```mermaid
graph TB
    subgraph "LLM_Client_Layer" ["LLM Client Layer"]
        LLM_CLIENTS["LLM Clients<br/>(Claude, GPT, Cursor)"]
    end
    
    subgraph "MCP_Protocol_Layer" ["MCP Protocol Layer"]
        MCP_SERVER["McpServer<br/>(index.js)"]
        STDIO_TRANSPORT["StdioServerTransport"]
    end
    
    subgraph "Tool_Registry" ["Tool Registry"]
        CAPTURE_PACKETS["capture_packets"]
        GET_SUMMARY_STATS["get_summary_stats"]
        GET_CONVERSATIONS["get_conversations"]
        CHECK_THREATS["check_threats"]
        CHECK_IP_THREATS["check_ip_threats"]
        ANALYZE_PCAP["analyze_pcap"]
        EXTRACT_CREDENTIALS["extract_credentials"]
    end
    
    subgraph "Processing_Engine" ["Processing Engine"]
        TSHARK_EXECUTOR["tshark Executor"]
        THREAT_INTEL["Threat Intelligence APIs"]
        DATA_PROCESSOR["JSON Data Processor"]
        ZOD_VALIDATOR["Zod Schema Validator"]
    end
    
    subgraph "External_Dependencies" ["External Dependencies"]
        TSHARK_BINARY["tshark Binary"]
        URLHAUS_API["URLhaus API"]
        NETWORK_INTERFACES["Network Interfaces"]
        PCAP_FILES["PCAP Files"]
    end
    
    LLM_CLIENTS <--> STDIO_TRANSPORT
    STDIO_TRANSPORT <--> MCP_SERVER
    MCP_SERVER --> CAPTURE_PACKETS
    MCP_SERVER --> GET_SUMMARY_STATS
    MCP_SERVER --> GET_CONVERSATIONS
    MCP_SERVER --> CHECK_THREATS
    MCP_SERVER --> CHECK_IP_THREATS
    MCP_SERVER --> ANALYZE_PCAP
    MCP_SERVER --> EXTRACT_CREDENTIALS
    
    CAPTURE_PACKETS --> TSHARK_EXECUTOR
    GET_SUMMARY_STATS --> TSHARK_EXECUTOR
    GET_CONVERSATIONS --> TSHARK_EXECUTOR
    CHECK_THREATS --> TSHARK_EXECUTOR
    CHECK_THREATS --> THREAT_INTEL
    CHECK_IP_THREATS --> THREAT_INTEL
    ANALYZE_PCAP --> TSHARK_EXECUTOR
    EXTRACT_CREDENTIALS --> TSHARK_EXECUTOR
    
    TSHARK_EXECUTOR --> ZOD_VALIDATOR
    THREAT_INTEL --> ZOD_VALIDATOR
    ZOD_VALIDATOR --> DATA_PROCESSOR
    
    TSHARK_EXECUTOR --> TSHARK_BINARY
    THREAT_INTEL --> URLHAUS_API
    TSHARK_BINARY --> NETWORK_INTERFACES
    TSHARK_BINARY --> PCAP_FILES
```

The architecture demonstrates how WireMCP's `McpServer` instance registers seven distinct tools, each leveraging either the `tshark` executor for network analysis or threat intelligence APIs for security lookups. All data flows through Zod validation and JSON processing to ensure LLM-compatible output formats.

**Sources:** [README.md:8-17](), [package.json:11-18]()

## Tool Categories and Functional Mapping

WireMCP's seven tools can be categorized into three functional areas, each serving distinct network analysis use cases:

### Tool Category Architecture

```mermaid
graph LR
    subgraph "Live_Traffic_Analysis" ["Live Traffic Analysis"]
        capture_packets["capture_packets<br/>Raw packet capture"]
        get_summary_stats["get_summary_stats<br/>Protocol statistics"]
        get_conversations["get_conversations<br/>TCP/UDP flows"]
        check_threats["check_threats<br/>Live threat detection"]
    end
    
    subgraph "Static_Analysis" ["Static PCAP Analysis"]
        analyze_pcap["analyze_pcap<br/>Comprehensive analysis"]
        extract_credentials["extract_credentials<br/>Credential extraction"]
    end
    
    subgraph "Threat_Intelligence" ["Threat Intelligence"]
        check_ip_threats["check_ip_threats<br/>IP reputation lookup"]
    end
    
    subgraph "Core_Engines" ["Core Processing Engines"]
        tshark_engine["tshark Command Engine"]
        axios_client["axios HTTP Client"]
        zod_schemas["Zod Validation Schemas"]
        json_processor["JSON Output Processor"]
    end
    
    subgraph "Output_Types" ["Output Format Types"]
        packet_json["Packet Data JSON"]
        stats_summary["Statistical Summaries"]
        threat_reports["Threat Intelligence Reports"]
        credential_data["Extracted Credentials"]
    end
    
    capture_packets --> tshark_engine
    get_summary_stats --> tshark_engine
    get_conversations --> tshark_engine
    check_threats --> tshark_engine
    check_threats --> axios_client
    
    analyze_pcap --> tshark_engine
    extract_credentials --> tshark_engine
    
    check_ip_threats --> axios_client
    
    tshark_engine --> zod_schemas
    axios_client --> zod_schemas
    zod_schemas --> json_processor
    
    json_processor --> packet_json
    json_processor --> stats_summary
    json_processor --> threat_reports
    json_processor --> credential_data
```

This categorization shows how tools map to specific processing engines and output formats. Live traffic analysis tools primarily use the `tshark` engine for real-time capture, while threat intelligence tools leverage the `axios` HTTP client for API integrations.

**Sources:** [README.md:10-16](), [package.json:12-17]()

## LLM Integration and Data Flow

WireMCP transforms complex network data into structured formats that LLMs can interpret and reason about. The system addresses several key challenges in making network analysis accessible to AI systems:

### Key Integration Benefits

| Integration Aspect | Implementation | LLM Benefit |
|-------------------|----------------|-------------|
| **Data Contextualization** | Converts raw packets to structured JSON | LLMs can parse and analyze packet details |
| **Threat Intelligence** | Integrates URLhaus blacklist checks | Provides security context for IP analysis |
| **Protocol Analysis** | Generates protocol hierarchy statistics | Enables traffic composition understanding |
| **Narrative Generation** | Structured outputs support story creation | LLMs can explain complex network patterns |
| **Real-time Processing** | Live capture with immediate JSON output | Supports dynamic network monitoring |

The system implements data trimming mechanisms to ensure outputs remain within LLM context window limits while preserving essential analytical information. Large JSON responses are automatically truncated to approximately 720,000 characters to maintain processing efficiency.

**Sources:** [README.md:19-25](), [README.md:105-109]()

## Core Dependencies and Technology Stack

WireMCP relies on several key external dependencies that enable its network analysis capabilities:

### Primary Dependencies

- **@modelcontextprotocol/sdk**: Provides the MCP server framework and protocol implementation
- **tshark/Wireshark**: Core network packet analysis engine (external binary dependency)
- **axios**: HTTP client for threat intelligence API integrations
- **zod**: Schema validation for tool parameters and output data
- **which**: Dynamic resolution of `tshark` binary location across platforms

### External Services

- **URLhaus API** (https://urlhaus.abuse.ch): Primary threat intelligence source for malicious URL and IP detection
- **Network Interfaces**: Direct access to system network interfaces for live traffic capture
- **PCAP Files**: Support for analyzing existing packet capture files

The system includes robust fallback mechanisms for `tshark` discovery, checking common installation paths across macOS, Windows, and Linux platforms when the binary is not found in the system PATH.

**Sources:** [package.json:11-18](), [README.md:28-33](), [README.md:51]()

## Next Steps

For detailed information about specific network analysis capabilities, see [Network Analysis Tools](#3). To understand the technical implementation and architecture patterns, see [Architecture](#2). For installation and configuration guidance, see [Setup and Development](#5).

---

