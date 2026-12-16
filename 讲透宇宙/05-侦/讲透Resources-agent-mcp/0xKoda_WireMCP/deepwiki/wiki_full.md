# Page: Overview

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

# Page: Key Features and Use Cases

# Key Features and Use Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document details the specific capabilities and practical applications of WireMCP, including its seven network analysis tools, threat intelligence integration, and LLM-optimized data processing features. It covers both real-time network monitoring and static PCAP analysis use cases.

For architectural details on how these features are implemented, see [Architecture](#2). For technical setup requirements, see [System Requirements](#1.2).

## Core Network Analysis Capabilities

WireMCP provides seven specialized tools that transform raw network data into LLM-consumable formats. These tools are built on top of Wireshark's `tshark` engine and provide structured JSON outputs optimized for language model processing.

### Tool Categories and Functions

```mermaid
graph TB
    subgraph "Live Traffic Analysis"
        capture_packets["capture_packets<br/>Raw packet JSON extraction"]
        get_summary_stats["get_summary_stats<br/>Protocol hierarchy analysis"]  
        get_conversations["get_conversations<br/>TCP/UDP flow tracking"]
        check_threats["check_threats<br/>Real-time IOC detection"]
    end
    
    subgraph "Static PCAP Analysis"
        analyze_pcap["analyze_pcap<br/>Comprehensive file analysis"]
        extract_credentials["extract_credentials<br/>Protocol credential harvesting"]
    end
    
    subgraph "Threat Intelligence"
        check_ip_threats["check_ip_threats<br/>Multi-feed reputation lookup"]
    end
    
    subgraph "Core Processing Engine"
        tshark_engine["tshark execution engine"]
        json_processor["JSON data processor"]
        threat_apis["URLhaus + threat feed APIs"]
        temp_manager["Temporary file manager"]
    end
    
    capture_packets --> tshark_engine
    get_summary_stats --> tshark_engine  
    get_conversations --> tshark_engine
    check_threats --> tshark_engine
    check_threats --> threat_apis
    
    analyze_pcap --> tshark_engine
    extract_credentials --> tshark_engine
    check_ip_threats --> threat_apis
    
    tshark_engine --> json_processor
    tshark_engine --> temp_manager
    json_processor --> temp_manager
```

**Sources:** [README.md:10-16]()

## Live Traffic Analysis Features

### Real-Time Packet Capture

The `capture_packets` tool provides immediate access to live network traffic in structured JSON format. This capability enables LLMs to analyze packet-level details including IP addresses, ports, protocol information, and payload data in real-time.

| Feature | Description | Output Format |
|---------|-------------|---------------|
| Live capture | Captures packets from network interfaces | Raw JSON packet data |
| Protocol support | Handles TCP, UDP, HTTP, DNS, and other protocols | Structured protocol layers |
| Data filtering | Configurable capture filters and duration | Filtered packet streams |

### Network Statistics and Conversations

The `get_summary_stats` and `get_conversations` tools provide high-level network analysis capabilities:

- **Protocol Hierarchy Analysis**: Breakdown of traffic composition (TCP vs UDP ratios, application protocols)
- **Conversation Tracking**: TCP/UDP flows between specific endpoints with data volume metrics
- **Traffic Patterns**: Statistical analysis of communication patterns and anomalies

**Sources:** [README.md:11-12]()

## Static PCAP Analysis Features

### Comprehensive File Analysis

The `analyze_pcap` tool processes existing PCAP files to extract:

```mermaid
graph LR
    pcap_file["PCAP File Input"] --> analyze_pcap["analyze_pcap tool"]
    analyze_pcap --> ip_extraction["IP Address Extraction"]
    analyze_pcap --> protocol_analysis["Protocol Analysis"] 
    analyze_pcap --> packet_json["Complete Packet JSON"]
    
    ip_extraction --> unique_ips["Unique IP List"]
    protocol_analysis --> protocol_hierarchy["Protocol Hierarchy"]
    packet_json --> structured_output["LLM-Ready JSON Structure"]
    
    unique_ips --> llm_context["LLM Context"]
    protocol_hierarchy --> llm_context
    structured_output --> llm_context
```

### Credential Extraction Capabilities

The `extract_credentials` tool scans PCAP files for authentication data across multiple protocols:

| Protocol | Credential Type | Detection Method |
|----------|----------------|------------------|
| HTTP Basic Auth | Username/password pairs | Base64 decoded headers |
| FTP | Login credentials | Clear text command analysis |
| Telnet | Session data | Clear text payload extraction |
| Kerberos | Hash extraction | Protocol-specific parsing |

**Sources:** [README.md:15-16]()

## Threat Intelligence Integration

### URLhaus Blacklist Integration

The `check_threats` tool provides real-time threat detection by:

1. Extracting IP addresses from live traffic captures
2. Querying the URLhaus blacklist database
3. Returning threat intelligence context for suspicious IPs

### Multi-Feed IP Reputation

The `check_ip_threats` tool performs targeted threat intelligence lookups against multiple threat feeds, providing detailed reputation and threat data for specific IP addresses.

**Sources:** [README.md:13-14]()

## LLM Integration Features

### Data Processing and Optimization

WireMCP implements several LLM-specific optimizations:

```mermaid
graph TB
    raw_data["Raw Network Data"] --> tshark_processing["tshark JSON Output"]
    tshark_processing --> data_trimming["Data Trimming<br/>(720k char limit)"]
    data_trimming --> json_formatting["JSON Structure Formatting"]
    json_formatting --> llm_output["LLM-Optimized Output"]
    
    subgraph "Processing Features"
        context_aware["Context-Aware Prompts"]
        structured_schema["Structured Output Schema"]
        narrative_ready["Narrative-Ready Format"]
    end
    
    llm_output --> context_aware
    llm_output --> structured_schema  
    llm_output --> narrative_ready
```

### Narrative Generation Support

WireMCP transforms complex packet captures into formats that enable LLMs to:

- Generate natural language explanations of network activity
- Identify patterns and security concerns
- Provide context-aware recommendations
- Create human-readable network analysis reports

**Sources:** [README.md:20-24]()

## Primary Use Cases

### 1. Threat Hunting and Security Analysis

**Scenario**: Security teams investigating potential network intrusions

**Tools Used**: `check_threats`, `check_ip_threats`, `capture_packets`

**Workflow**:
1. Capture live traffic during suspicious activity windows
2. Extract IP addresses and check against threat intelligence feeds
3. Generate threat assessment reports with LLM-powered analysis

### 2. Network Diagnostics and Troubleshooting

**Scenario**: IT teams diagnosing network performance issues

**Tools Used**: `get_summary_stats`, `get_conversations`, `analyze_pcap`

**Workflow**:
1. Analyze protocol distribution and conversation patterns
2. Identify bandwidth-heavy connections and unusual traffic flows
3. Generate diagnostic reports with recommended remediation steps

### 3. Forensic Investigation

**Scenario**: Post-incident analysis of network traffic

**Tools Used**: `analyze_pcap`, `extract_credentials`, `check_ip_threats`

**Workflow**:
1. Process historical PCAP files from incident timeframes
2. Extract credentials and identify potential data exfiltration
3. Correlate findings with threat intelligence data

### 4. Security Audit and Compliance

**Scenario**: Regular security assessments and credential exposure detection

**Tools Used**: `extract_credentials`, `capture_packets`, `check_threats`

**Workflow**:
1. Monitor network traffic for clear text credentials
2. Identify insecure authentication methods
3. Generate compliance reports with security recommendations

**Sources:** [README.md:105-109]()

---

# Page: System Requirements

# System Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package.json](package.json)

</details>



This document outlines the technical requirements and dependencies necessary to deploy and operate WireMCP. It covers operating system compatibility, runtime environments, external tools, and package dependencies. For installation procedures and setup instructions, see [Installation and Dependencies](#5.1). For development environment configuration, see [Development Environment](#5.2).

## Core Dependencies Overview

WireMCP requires a multi-layered dependency stack to provide LLMs with network analysis capabilities. The system builds upon Node.js runtime, Wireshark's `tshark` binary, and several npm packages to create a bridge between network data and the Model Context Protocol.

```mermaid
graph TB
    subgraph "Operating System Layer"
        OS_WIN["Windows 10+"]
        OS_MAC["macOS 10.15+"] 
        OS_LINUX["Linux (Ubuntu 18.04+)"]
    end
    
    subgraph "Runtime Environment"
        NODE["Node.js v16+"]
        NPM["npm Package Manager"]
    end
    
    subgraph "Network Analysis Stack"
        WIRESHARK["Wireshark Installation"]
        TSHARK["tshark Binary"]
        PATH_ACCESS["PATH Environment Variable"]
    end
    
    subgraph "WireMCP Application"
        INDEX_JS["index.js"]
        PACKAGE_JSON["package.json Dependencies"]
        MCP_TOOLS["7 Network Analysis Tools"]
    end
    
    subgraph "External Services"
        URLHAUS["URLhaus API"]
        NETWORK_INTERFACES["Network Interfaces"]
        PCAP_FILES["PCAP File Access"]
    end
    
    OS_WIN --> NODE
    OS_MAC --> NODE
    OS_LINUX --> NODE
    
    NODE --> NPM
    NPM --> PACKAGE_JSON
    
    OS_WIN --> WIRESHARK
    OS_MAC --> WIRESHARK
    OS_LINUX --> WIRESHARK
    
    WIRESHARK --> TSHARK
    TSHARK --> PATH_ACCESS
    
    PACKAGE_JSON --> INDEX_JS
    PATH_ACCESS --> INDEX_JS
    INDEX_JS --> MCP_TOOLS
    
    MCP_TOOLS --> URLHAUS
    MCP_TOOLS --> NETWORK_INTERFACES
    MCP_TOOLS --> PCAP_FILES
```

**WireMCP Dependency Architecture**

Sources: [README.md:28-32](), [package.json:11-18]()

## Runtime Environment Requirements

### Node.js Runtime

WireMCP requires Node.js version 16 or higher to support modern JavaScript features and the Model Context Protocol SDK. The application is built around ES modules and uses async/await patterns extensively.

| Component | Minimum Version | Recommended Version | Notes |
|-----------|----------------|---------------------|-------|
| Node.js | v16.0.0 | v18.0.0+ | Required for MCP SDK compatibility |
| npm | 7.0.0 | 8.0.0+ | Package management and dependency resolution |

The Node.js runtime hosts the MCP server implementation in `index.js` and executes all network analysis tools through child processes.

Sources: [README.md:31](), [package.json:1-19]()

### Package Dependencies

WireMCP relies on several npm packages that provide core functionality:

```mermaid
graph LR
    subgraph "MCP Framework"
        MCP_SDK["@modelcontextprotocol/sdk v1.8.0"]
    end
    
    subgraph "Data Processing"
        ZOD["zod v3.24.2"]
        UTIL["util v0.12.5"]
    end
    
    subgraph "System Integration"
        WHICH["which v5.0.0"]
        CHILD_PROCESS["child_process v1.0.2"]
    end
    
    subgraph "Network Communication"
        AXIOS["axios v1.8.4"]
    end
    
    subgraph "WireMCP Core Functions"
        SERVER_SETUP["McpServer & StdioServerTransport"]
        VALIDATION["Input/Output Validation"]
        TOOL_EXECUTION["tshark Command Execution"]
        THREAT_INTEL["URLhaus API Calls"]
    end
    
    MCP_SDK --> SERVER_SETUP
    ZOD --> VALIDATION
    UTIL --> VALIDATION
    WHICH --> TOOL_EXECUTION
    CHILD_PROCESS --> TOOL_EXECUTION
    AXIOS --> THREAT_INTEL
```

**Package Dependency Mapping to Core Functions**

| Package | Version | Purpose in WireMCP |
|---------|---------|-------------------|
| `@modelcontextprotocol/sdk` | ^1.8.0 | Provides `McpServer` and `StdioServerTransport` classes |
| `zod` | ^3.24.2 | Schema validation for tool parameters and outputs |
| `axios` | ^1.8.4 | HTTP client for URLhaus and threat intelligence APIs |
| `which` | ^5.0.0 | Cross-platform `tshark` binary location detection |
| `child_process` | ^1.0.2 | Execution of `tshark` commands and system processes |
| `util` | ^0.12.5 | Utility functions for data processing and formatting |

Sources: [package.json:11-18]()

## Network Analysis Dependencies

### Wireshark/tshark Requirements

WireMCP's core functionality depends on Wireshark's `tshark` command-line tool for packet capture and analysis. The system includes robust detection mechanisms to locate `tshark` across different operating systems.

```mermaid
graph TD
    subgraph "tshark Discovery Process"
        WHICH_CMD["which('tshark')"]
        FALLBACK_PATHS["Platform-specific Fallback Paths"]
        VALIDATION["Binary Execution Validation"]
    end
    
    subgraph "Platform-specific Paths"
        MACOS_PATH["/Applications/Wireshark.app/Contents/MacOS/tshark"]
        WINDOWS_PATH["C:\\Program Files\\Wireshark\\tshark.exe"]
        LINUX_PATH["/usr/bin/tshark"]
    end
    
    subgraph "WireMCP Tool Integration"
        CAPTURE_PACKETS["capture_packets Tool"]
        GET_SUMMARY_STATS["get_summary_stats Tool"] 
        GET_CONVERSATIONS["get_conversations Tool"]
        CHECK_THREATS["check_threats Tool"]
        ANALYZE_PCAP["analyze_pcap Tool"]
        EXTRACT_CREDENTIALS["extract_credentials Tool"]
    end
    
    WHICH_CMD --> VALIDATION
    FALLBACK_PATHS --> MACOS_PATH
    FALLBACK_PATHS --> WINDOWS_PATH
    FALLBACK_PATHS --> LINUX_PATH
    
    MACOS_PATH --> VALIDATION
    WINDOWS_PATH --> VALIDATION
    LINUX_PATH --> VALIDATION
    
    VALIDATION --> CAPTURE_PACKETS
    VALIDATION --> GET_SUMMARY_STATS
    VALIDATION --> GET_CONVERSATIONS
    VALIDATION --> CHECK_THREATS
    VALIDATION --> ANALYZE_PCAP
    VALIDATION --> EXTRACT_CREDENTIALS
```

**tshark Binary Discovery and Tool Integration**

| Operating System | Default Installation Path | Alternative Paths |
|-----------------|---------------------------|-------------------|
| macOS | `/Applications/Wireshark.app/Contents/MacOS/tshark` | `/usr/local/bin/tshark` |
| Windows | `C:\Program Files\Wireshark\tshark.exe` | `C:\Program Files (x86)\Wireshark\tshark.exe` |
| Linux | `/usr/bin/tshark` | `/usr/local/bin/tshark`, `/opt/wireshark/bin/tshark` |

The `tshark` binary must support the following command-line options used by WireMCP:
- `-i` for interface specification
- `-c` for packet count limits
- `-w` for PCAP file output
- `-r` for PCAP file reading
- `-T json` for JSON output format
- `-z` for statistics generation

Sources: [README.md:30](), [README.md:51]()

## Hardware and Performance Requirements

### System Resources

WireMCP's resource requirements vary significantly based on network traffic volume and analysis scope:

| Operation Type | CPU | Memory | Disk Space | Network |
|---------------|-----|--------|------------|---------|
| Live packet capture (100 packets) | Low | 50-100MB | Minimal | Interface access required |
| PCAP analysis (< 1MB file) | Medium | 100-200MB | Temporary file storage | None |
| Threat intelligence queries | Low | 25-50MB | Minimal | Internet access required |
| Large PCAP processing (> 100MB) | High | 500MB+ | 2x file size | None |

### Temporary File Management

WireMCP creates temporary PCAP files during live capture operations. The system requires write access to the operating system's temporary directory and sufficient disk space for packet storage before JSON conversion.

Sources: [README.md:10-16]()

## Network and Security Requirements

### Network Interface Access

For live packet capture functionality, WireMCP requires:

- **Administrative/root privileges** on most systems for network interface access
- **Network interface availability** for the specified capture interface
- **Promiscuous mode support** for comprehensive traffic analysis (optional but recommended)

### External Service Dependencies

WireMCP integrates with external threat intelligence services:

| Service | Endpoint | Purpose | Availability Requirement |
|---------|----------|---------|-------------------------|
| URLhaus | `https://urlhaus.abuse.ch/api/` | IP threat validation | Internet access required |
| Future threat feeds | TBD | Enhanced threat intelligence | Optional |

### Firewall and Security Considerations

- **Outbound HTTPS access** required for threat intelligence APIs
- **Local network capture** may require firewall configuration adjustments
- **MCP protocol communication** occurs over stdio (no network ports)

Sources: [README.md:13-14](), [README.md:88-91]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [Wire-MCP.png](Wire-MCP.png)
- [index.js](index.js)

</details>



This document provides a comprehensive overview of WireMCP's system architecture, covering the MCP server implementation, network analysis pipeline, and external service integrations. The architecture enables Large Language Models to perform real-time network traffic analysis through a standardized Model Context Protocol interface.

For implementation details of individual tools and their execution patterns, see [Network Analysis Tools](#3). For setup and configuration specifics, see [Setup and Development](#5).

## System Overview

WireMCP implements a layered architecture centered around the Model Context Protocol server that orchestrates network analysis capabilities through `tshark` integration and external threat intelligence services.

### Core Architecture Components

```mermaid
graph TB
    subgraph "MCP Protocol Layer"
        McpServer["McpServer"]
        StdioServerTransport["StdioServerTransport"] 
    end
    
    subgraph "Application Layer"
        ToolRegistry["Tool Registration System"]
        PromptRegistry["Prompt Registration System"]
        ZodValidation["Zod Schema Validation"]
    end
    
    subgraph "Network Analysis Engine"
        findTshark["findTshark()"]
        execAsync["execAsync()"]
        TempFileManager["Temporary PCAP Management"]
    end
    
    subgraph "Data Processing Pipeline"
        JSONProcessor["JSON Processing"]
        DataTrimmer["Data Trimming (720k limit)"]
        OutputFormatter["Output Formatting"]
    end
    
    subgraph "External Services"
        TsharkBinary["tshark Binary"]
        URLhausAPI["URLhaus API"]
        NetworkInterfaces["Network Interfaces"]
        PCAPFiles["PCAP Files"]
    end
    
    McpServer --> StdioServerTransport
    McpServer --> ToolRegistry
    McpServer --> PromptRegistry
    ToolRegistry --> ZodValidation
    ToolRegistry --> findTshark
    findTshark --> execAsync
    execAsync --> TsharkBinary
    execAsync --> TempFileManager
    TsharkBinary --> NetworkInterfaces
    TsharkBinary --> PCAPFiles
    execAsync --> JSONProcessor
    JSONProcessor --> DataTrimmer
    DataTrimmer --> OutputFormatter
    ToolRegistry --> URLhausAPI
```

Sources: [index.js:1-663](), [README.md:1-128]()

### Tool and Prompt Architecture

```mermaid
graph LR
    subgraph "Tool Registration"
        server_tool["server.tool()"]
        capture_packets["'capture_packets'"]
        get_summary_stats["'get_summary_stats'"] 
        get_conversations["'get_conversations'"]
        check_threats["'check_threats'"]
        check_ip_threats["'check_ip_threats'"]
        analyze_pcap["'analyze_pcap'"]
        extract_credentials["'extract_credentials'"]
    end
    
    subgraph "Prompt Registration"
        server_prompt["server.prompt()"]
        capture_packets_prompt["'capture_packets_prompt'"]
        summary_stats_prompt["'summary_stats_prompt'"]
        conversations_prompt["'conversations_prompt'"]
        check_threats_prompt["'check_threats_prompt'"]
        check_ip_threats_prompt["'check_ip_threats_prompt'"]
        analyze_pcap_prompt["'analyze_pcap_prompt'"]
        extract_credentials_prompt["'extract_credentials_prompt'"]
    end
    
    server_tool --> capture_packets
    server_tool --> get_summary_stats
    server_tool --> get_conversations
    server_tool --> check_threats
    server_tool --> check_ip_threats
    server_tool --> analyze_pcap
    server_tool --> extract_credentials
    
    server_prompt --> capture_packets_prompt
    server_prompt --> summary_stats_prompt
    server_prompt --> conversations_prompt
    server_prompt --> check_threats_prompt
    server_prompt --> check_ip_threats_prompt
    server_prompt --> analyze_pcap_prompt
    server_prompt --> extract_credentials_prompt
```

Sources: [index.js:48-509](), [index.js:512-655]()

## MCP Server Core Implementation

The core server implementation uses the `@modelcontextprotocol/sdk` to provide a standards-compliant MCP interface for LLM communication.

### Server Initialization

The `McpServer` instance is configured with basic metadata and connects through `StdioServerTransport`:

| Component | Implementation | Purpose |
|-----------|---------------|---------|
| `McpServer` | `new McpServer({name: 'wiremcp', version: '1.0.0'})` | Core MCP protocol handler |
| `StdioServerTransport` | `new StdioServerTransport()` | Standard I/O communication transport |
| Connection | `server.connect(transport)` | Establishes LLM communication channel |

The server redirects `console.log` to `stderr` to prevent interference with the MCP protocol communication channel.

Sources: [index.js:8-14](), [index.js:42-45](), [index.js:658-663]()

### Tool Registration Pattern

Each tool follows a consistent registration pattern using `server.tool()`:

```mermaid
graph TD
    ToolDefinition["Tool Definition"]
    ToolName["Tool Name (string)"]
    ToolDescription["Description (string)"]
    ZodSchema["Zod Parameter Schema"]
    AsyncHandler["Async Handler Function"]
    
    ToolDefinition --> ToolName
    ToolDefinition --> ToolDescription  
    ToolDefinition --> ZodSchema
    ToolDefinition --> AsyncHandler
    
    ZodSchema --> z_string["z.string()"]
    ZodSchema --> z_number["z.number()"]
    ZodSchema --> z_optional["z.optional()"]
    ZodSchema --> z_default["z.default()"]
    ZodSchema --> z_regex["z.regex()"]
    
    AsyncHandler --> findTshark_call["await findTshark()"]
    AsyncHandler --> execAsync_call["await execAsync()"]
    AsyncHandler --> ErrorHandling["try/catch Error Handling"]
    AsyncHandler --> ReturnFormat["Return {content: [{type: 'text', text: ...}]}"]
```

Sources: [index.js:48-97](), [index.js:100-138](), [index.js:141-179]()

## Network Analysis Engine

The network analysis engine provides the core functionality for packet capture and analysis through `tshark` integration.

### tshark Discovery and Execution

```mermaid
graph TB
    findTshark_start["findTshark() called"]
    which_tshark["which('tshark')"]
    which_success["tshark found in PATH"]
    which_failure["which() throws error"]
    
    fallback_paths["Check fallback paths"]
    win32_paths["Windows: C:\\Program Files\\Wireshark\\tshark.exe"]
    unix_paths["Unix: /usr/bin/tshark, /usr/local/bin/tshark, /opt/homebrew/bin/tshark"]
    macos_paths["macOS: /Applications/Wireshark.app/Contents/MacOS/tshark"]
    
    test_fallback["execAsync(path + ' -v')"]
    fallback_success["Fallback path works"]
    fallback_failure["Fallback path fails"]
    
    return_path["Return working tshark path"]
    throw_error["Throw 'tshark not found' error"]
    
    findTshark_start --> which_tshark
    which_tshark --> which_success
    which_tshark --> which_failure
    which_success --> return_path
    which_failure --> fallback_paths
    
    fallback_paths --> win32_paths
    fallback_paths --> unix_paths  
    fallback_paths --> macos_paths
    
    win32_paths --> test_fallback
    unix_paths --> test_fallback
    macos_paths --> test_fallback
    
    test_fallback --> fallback_success
    test_fallback --> fallback_failure
    fallback_success --> return_path
    fallback_failure --> throw_error
```

Sources: [index.js:16-39]()

### Temporary File Management

Live packet capture tools use a consistent temporary file workflow:

| Step | Implementation | Purpose |
|------|---------------|---------|
| 1. Capture | `tshark -i ${interface} -w ${tempPcap} -a duration:${duration}` | Write packets to temporary PCAP file |
| 2. Process | `tshark -r "${tempPcap}" -T json ...` | Convert PCAP to JSON format |
| 3. Cleanup | `fs.unlink(tempPcap).catch(...)` | Remove temporary file |

The temporary PCAP file (`temp_capture.pcap`) is created in the current working directory and automatically cleaned up after processing.

Sources: [index.js:59-84](), [index.js:111-125](), [index.js:152-166]()

## Data Processing Pipeline

The data processing pipeline handles JSON output formatting, size limitations, and structured response generation.

### JSON Processing and Trimming

```mermaid
graph TD
    RawOutput["Raw tshark JSON Output"]
    ParseJSON["JSON.parse(stdout)"]
    CheckSize["Check if jsonString.length > 720000"]
    CalculateTrim["trimFactor = 720000 / jsonString.length"]
    TrimPackets["packets = packets.slice(0, trimCount)"]
    FormatResponse["Format MCP Response"]
    
    RawOutput --> ParseJSON
    ParseJSON --> CheckSize
    CheckSize -->|"Size OK"| FormatResponse
    CheckSize -->|"Too Large"| CalculateTrim
    CalculateTrim --> TrimPackets
    TrimPackets --> FormatResponse
    
    FormatResponse --> ContentArray["content: [...]"]
    ContentArray --> TextObject["{type: 'text', text: ...}"]
```

The 720,000 character limit ensures LLM compatibility while preserving maximum data fidelity.

Sources: [index.js:74-82](), [index.js:338-346]()

### Output Format Standardization

All tools return responses in the standardized MCP format:

```json
{
  "content": [{
    "type": "text", 
    "text": "Tool-specific formatted output"
  }],
  "isError": false
}
```

Error responses include `isError: true` and error message details.

Sources: [index.js:86-95](), [index.js:134-136]()

## External Service Integration

WireMCP integrates with external services for enhanced network analysis capabilities.

### URLhaus Threat Intelligence Integration

```mermaid
graph LR
    ThreatCheck["check_threats / check_ip_threats"]
    URLhausAPI["https://urlhaus.abuse.ch/downloads/text/"]
    AxiosGet["axios.get(urlhausUrl)"]
    ParseIPs["Extract IPs with regex"]
    CompareIPs["Compare captured IPs"]
    FormatResults["Format threat results"]
    
    ThreatCheck --> AxiosGet
    AxiosGet --> URLhausAPI
    URLhausAPI --> ParseIPs
    ParseIPs --> CompareIPs
    CompareIPs --> FormatResults
```

The URLhaus integration uses a regex pattern (`/\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b/`) to extract IP addresses from the text-based blacklist feed.

Sources: [index.js:208-230](), [index.js:261-283]()

### Environment Configuration

The system dynamically configures PATH environments for `tshark` execution:

```javascript
{
  env: { 
    ...process.env, 
    PATH: `${process.env.PATH}:/usr/bin:/usr/local/bin:/opt/homebrew/bin` 
  }
}
```

This ensures `tshark` can be found across different installation locations.

Sources: [index.js:64](), [index.js:116](), [index.js:157]()

## Data Flow Patterns

### Live Traffic Analysis Flow

```mermaid
sequenceDiagram
    participant LLM as "LLM Client"
    participant Server as "McpServer"
    participant TShark as "tshark Binary"
    participant FileSystem as "File System"
    participant Processor as "Data Processor"
    
    LLM->>Server: "Tool request (capture_packets)"
    Server->>Server: "Validate with Zod schema"
    Server->>TShark: "tshark -i interface -w temp.pcap"
    TShark->>FileSystem: "Write temporary PCAP"
    Server->>TShark: "tshark -r temp.pcap -T json"
    TShark-->>Server: "Raw JSON packet data"
    Server->>Processor: "Process and trim JSON"
    Processor-->>Server: "Formatted response"
    Server->>FileSystem: "fs.unlink(temp.pcap)"
    Server-->>LLM: "MCP response with packet data"
```

### Static PCAP Analysis Flow

```mermaid
sequenceDiagram
    participant LLM as "LLM Client"
    participant Server as "McpServer" 
    participant TShark as "tshark Binary"
    participant FileSystem as "File System"
    
    LLM->>Server: "Tool request (analyze_pcap)"
    Server->>FileSystem: "fs.access(pcapPath)"
    FileSystem-->>Server: "File exists confirmation"
    Server->>TShark: "tshark -r pcapPath -T json"
    TShark-->>Server: "Complete packet analysis"
    Server->>Server: "Extract IPs, URLs, protocols"
    Server-->>LLM: "Analysis summary + JSON data"
```

Sources: [index.js:55-96](), [index.js:307-361]()

---

# Page: MCP Integration

# MCP Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [index.js](index.js)

</details>



This document explains how WireMCP implements the Model Context Protocol (MCP) to enable Large Language Models to access network analysis capabilities. It covers the MCP server setup, transport mechanisms, tool and prompt registration, and communication patterns between LLMs and the network analysis engine.

For information about the actual network analysis tools and their functionality, see [Network Analysis Tools](#3). For implementation details of the underlying network processing pipeline, see [Network Analysis Pipeline](#2.2).

## MCP Server Architecture

WireMCP implements MCP through the `McpServer` class from the official MCP SDK, configured as a stdio-based server that communicates with LLM clients through standard input/output streams.

**MCP Server Core Components**

```mermaid
graph TB
    subgraph "MCP SDK Layer"
        McpServer["McpServer<br/>@modelcontextprotocol/sdk"]
        StdioServerTransport["StdioServerTransport<br/>@modelcontextprotocol/sdk"]
    end
    
    subgraph "WireMCP Application Layer"
        ServerInstance["server<br/>McpServer instance"]
        ToolRegistrations["7 server.tool() calls"]
        PromptRegistrations["7 server.prompt() calls"]
        ServerConnect["server.connect()"]
    end
    
    subgraph "External Communication"
        LLMClients["LLM Clients<br/>Claude, GPT, etc."]
        StdioInterface["stdin/stdout/stderr"]
    end
    
    subgraph "Validation Layer"
        ZodSchemas["Zod Schemas<br/>Parameter validation"]
        InputValidation["Input validation"]
        OutputFormatting["Output formatting"]
    end
    
    McpServer --> ServerInstance
    StdioServerTransport --> ServerConnect
    ServerInstance --> ToolRegistrations
    ServerInstance --> PromptRegistrations
    ServerInstance --> ServerConnect
    
    ToolRegistrations --> ZodSchemas
    ZodSchemas --> InputValidation
    InputValidation --> OutputFormatting
    
    ServerConnect --> StdioInterface
    StdioInterface --> LLMClients
    
    OutputFormatting --> StdioInterface
```

The server is instantiated with basic metadata and configured to handle seven network analysis tools and corresponding prompts.

Sources: [index.js:8-9](), [index.js:42-45](), [index.js:658-663]()

## Transport Layer Implementation

WireMCP uses `StdioServerTransport` to enable communication over standard input/output streams, making it compatible with any MCP client that supports the stdio transport method.

**Stdio Transport Configuration**

```mermaid
sequenceDiagram
    participant LLM as "LLM Client"
    participant Transport as "StdioServerTransport"
    participant Server as "McpServer"
    participant Console as "console.error"
    
    Note over LLM,Console: Server Initialization
    Server->>Transport: new StdioServerTransport()
    Server->>Server: server.connect(transport)
    Server->>Console: "WireMCP Server is running..."
    
    Note over LLM,Console: Tool Execution Flow
    LLM->>Transport: MCP tool request (stdin)
    Transport->>Server: parsed MCP message
    Server->>Server: validate with Zod schema
    Server->>Server: execute tool function
    Server->>Transport: formatted response
    Transport->>LLM: MCP response (stdout)
    
    Note over LLM,Console: Error Handling
    Server->>Console: debug info (stderr)
    Server->>Transport: error response if needed
```

The transport layer includes console redirection to ensure diagnostic information goes to stderr while keeping stdout clean for MCP communication.

Sources: [index.js:9](), [index.js:12-14](), [index.js:658-663]()

## Tool Registration System

Each network analysis capability is registered as an MCP tool using the `server.tool()` method with standardized parameter validation and response formatting.

**Tool Registration Pattern**

| Tool Name | Purpose | Key Parameters | Validation Schema |
|-----------|---------|----------------|-------------------|
| `capture_packets` | Live packet capture | `interface`, `duration` | z.string(), z.number() |
| `get_summary_stats` | Protocol statistics | `interface`, `duration` | z.string(), z.number() |
| `get_conversations` | Connection analysis | `interface`, `duration` | z.string(), z.number() |
| `check_threats` | URLhaus threat check | `interface`, `duration` | z.string(), z.number() |
| `check_ip_threats` | IP reputation lookup | `ip` | z.string().regex() |
| `analyze_pcap` | PCAP file analysis | `pcapPath` | z.string() |
| `extract_credentials` | Credential extraction | `pcapPath` | z.string() |

**Tool Registration Architecture**

```mermaid
graph LR
    subgraph "Tool Registration Process"
        ServerTool["server.tool()"]
        ToolName["Tool name string"]
        ToolDescription["Description string"]
        ZodSchema["Zod parameter schema"]
        AsyncFunction["async (args) => {}"]
    end
    
    subgraph "Runtime Execution"
        ParameterValidation["Zod validation"]
        FunctionExecution["Tool function execution"]
        ResponseFormatting["MCP response format"]
        ErrorHandling["Error catching & formatting"]
    end
    
    subgraph "Tool Functions"
        FindTshark["findTshark()"]
        ExecAsync["execAsync()"]
        AxiosRequests["axios.get()"]
        FileOperations["fs operations"]
    end
    
    ServerTool --> ToolName
    ServerTool --> ToolDescription
    ServerTool --> ZodSchema
    ServerTool --> AsyncFunction
    
    ZodSchema --> ParameterValidation
    AsyncFunction --> FunctionExecution
    FunctionExecution --> ResponseFormatting
    FunctionExecution --> ErrorHandling
    
    FunctionExecution --> FindTshark
    FunctionExecution --> ExecAsync
    FunctionExecution --> AxiosRequests
    FunctionExecution --> FileOperations
```

Each tool follows a consistent pattern: parameter validation, tshark execution or external API calls, data processing, and standardized response formatting.

Sources: [index.js:48-97](), [index.js:100-138](), [index.js:300-362](), [index.js:365-509]()

## Prompt System Integration

WireMCP provides structured prompts for each tool to guide LLM interactions and provide context-aware suggestions for network analysis tasks.

**Prompt Registration Structure**

```mermaid
graph TB
    subgraph "Prompt Registration"
        ServerPrompt["server.prompt()"]
        PromptName["Prompt identifier"]
        ParameterSchema["Input parameters"]
        PromptFunction["Prompt generator function"]
    end
    
    subgraph "Prompt Content"
        UserRole["role: 'user'"]
        ContentType["type: 'text'"]
        AnalysisGuidance["Structured analysis guidance"]
        SecurityFocus["Security-focused questions"]
    end
    
    subgraph "Analysis Categories"
        TrafficPatterns["Traffic patterns"]
        ProtocolAnalysis["Protocol analysis"]
        ThreatDetection["Threat detection"]
        SecurityRecommendations["Security recommendations"]
    end
    
    ServerPrompt --> PromptName
    ServerPrompt --> ParameterSchema
    ServerPrompt --> PromptFunction
    
    PromptFunction --> UserRole
    PromptFunction --> ContentType
    PromptFunction --> AnalysisGuidance
    
    AnalysisGuidance --> TrafficPatterns
    AnalysisGuidance --> ProtocolAnalysis
    AnalysisGuidance --> ThreatDetection
    AnalysisGuidance --> SecurityRecommendations
```

Each prompt provides structured guidance for LLMs to analyze network data effectively, focusing on security patterns, anomaly detection, and actionable insights.

Sources: [index.js:512-531](), [index.js:534-552](), [index.js:575-594](), [index.js:637-655]()

## Communication Flow

The MCP communication follows a request-response pattern with comprehensive error handling and data formatting optimized for LLM consumption.

**Complete MCP Communication Flow**

```mermaid
sequenceDiagram
    participant LLM as "LLM Client"
    participant MCP as "MCP Protocol Layer"
    participant Server as "WireMCP Server"
    participant Validation as "Zod Validation"
    participant Tools as "Network Tools"
    participant FileSystem as "Temporary Files"
    
    Note over LLM,FileSystem: Tool Request Flow
    LLM->>MCP: Tool request with parameters
    MCP->>Server: Parsed MCP message
    Server->>Validation: Validate parameters
    Validation-->>Server: Validated input or error
    
    alt Valid Parameters
        Server->>Tools: Execute network analysis
        Tools->>FileSystem: Create temp files if needed
        Tools->>Tools: Process network data
        Tools->>FileSystem: Cleanup temp files
        Tools-->>Server: Analysis results
        Server->>Server: Format for LLM consumption
        Server->>Server: Trim if > 720k chars
        Server->>MCP: Structured response
        MCP->>LLM: Analysis results
    else Invalid Parameters
        Server->>MCP: Error response
        MCP->>LLM: Validation error
    end
    
    Note over LLM,FileSystem: Error Handling
    Server->>Server: console.error for debugging
    Server->>MCP: isError flag if needed
```

The communication includes automatic data trimming for large responses and comprehensive error reporting to maintain reliable LLM interactions.

Sources: [index.js:74-83](), [index.js:338-346](), [index.js:84-96](), [index.js:133-137]()

## Error Handling and Validation

WireMCP implements multiple layers of error handling and data validation to ensure robust operation in diverse network environments.

**Validation and Error Handling Architecture**

```mermaid
graph TB
    subgraph "Input Validation"
        ZodSchemas["Zod Parameter Schemas"]
        RegexValidation["IP address regex validation"]
        FileAccessCheck["fs.access() for PCAP files"]
        InterfaceValidation["Network interface validation"]
    end
    
    subgraph "Execution Error Handling"
        TsharkPathResolution["findTshark() with fallbacks"]
        ExecAsyncErrors["execAsync() error catching"]
        NetworkTimeouts["Network request timeouts"]
        FileSystemErrors["File operation error handling"]
    end
    
    subgraph "Response Formatting"
        DataTrimming["720k character limit"]
        JSONValidation["JSON.parse() error handling"]
        ConsoleRedirection["console.error() for debugging"]
        MCPErrorFormat["MCP-compliant error responses"]
    end
    
    subgraph "Cleanup Operations"
        TempFileCleanup["Automatic temp file deletion"]
        ProcessCleanup["Process termination handling"]
        MemoryManagement["Large data structure cleanup"]
    end
    
    ZodSchemas --> RegexValidation
    ZodSchemas --> FileAccessCheck
    ZodSchemas --> InterfaceValidation
    
    TsharkPathResolution --> ExecAsyncErrors
    ExecAsyncErrors --> NetworkTimeouts
    NetworkTimeouts --> FileSystemErrors
    
    FileSystemErrors --> DataTrimming
    DataTrimming --> JSONValidation
    JSONValidation --> ConsoleRedirection
    ConsoleRedirection --> MCPErrorFormat
    
    MCPErrorFormat --> TempFileCleanup
    TempFileCleanup --> ProcessCleanup
    ProcessCleanup --> MemoryManagement
```

The error handling system includes fallback mechanisms for tshark discovery, automatic cleanup of temporary files, and standardized error responses that provide meaningful feedback to LLM clients.

Sources: [index.js:17-39](), [index.js:84-96](), [index.js:254-255](), [index.js:313-314]()

---

# Page: Network Analysis Pipeline

# Network Analysis Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [index.js](index.js)

</details>



This document describes the core data processing pipeline that transforms raw network traffic into LLM-consumable insights within WireMCP. The pipeline encompasses the complete flow from parameter validation through tshark execution to formatted output delivery.

For information about the MCP protocol integration aspects, see [MCP Integration](#2.1). For details about external service dependencies, see [External Dependencies](#2.3).

## Pipeline Overview

The network analysis pipeline is the central data processing mechanism that coordinates between the MCP server layer and the underlying Wireshark tshark engine. Each tool follows a consistent processing pattern that ensures reliable data capture, transformation, and delivery.

### Core Pipeline Stages

```mermaid
flowchart TD
    INPUT["Input Parameters"] --> VALIDATION["Zod Schema Validation"]
    VALIDATION --> TSHARK_FIND["findTshark() Resolution"]
    TSHARK_FIND --> EXECUTION["tshark Command Execution"]
    EXECUTION --> TEMP_MGMT["Temporary File Management"]
    TEMP_MGMT --> DATA_PROC["Data Processing & Transformation"]
    DATA_PROC --> TRIM["JSON Trimming (720KB limit)"]
    TRIM --> FORMAT["MCP Response Formatting"]
    FORMAT --> CLEANUP["Temporary File Cleanup"]
    CLEANUP --> OUTPUT["Structured Output"]
    
    VALIDATION -->|"Invalid"| ERROR["Error Response"]
    EXECUTION -->|"Command Failed"| ERROR
    DATA_PROC -->|"Processing Error"| ERROR
```

**Pipeline Flow Architecture**

The pipeline ensures consistent error handling and resource cleanup across all seven network analysis tools. Each stage has specific responsibilities and fallback mechanisms.

Sources: [index.js:1-663]()

### Data Flow Patterns

WireMCP implements three distinct data flow patterns depending on the tool type:

```mermaid
flowchart LR
    subgraph LIVE["Live Traffic Pattern"]
        L1["capture_packets"] --> L2["Temporary PCAP Creation"]
        L2 --> L3["JSON Conversion"]
        L3 --> L4["Data Trimming"]
    end
    
    subgraph STATIC["Static Analysis Pattern"]
        S1["analyze_pcap"] --> S2["File Access Validation"]
        S2 --> S3["Direct tshark Processing"]
        S3 --> S4["Multi-format Output"]
    end
    
    subgraph THREAT["Threat Intelligence Pattern"]
        T1["check_threats"] --> T2["IP Extraction"]
        T2 --> T3["External API Calls"]
        T3 --> T4["Threat Correlation"]
    end
    
    LIVE --> COMMON["Common Output Formatting"]
    STATIC --> COMMON
    THREAT --> COMMON
    COMMON --> MCP["MCP Response Structure"]
```

**Data Flow Categorization**

Each pattern optimizes for different use cases while maintaining consistent output formatting for LLM consumption.

Sources: [index.js:47-509]()

## tshark Integration Layer

The pipeline's core relies on dynamic tshark discovery and execution management. The `findTshark()` function implements a robust discovery mechanism with platform-specific fallbacks.

### tshark Discovery Process

```mermaid
flowchart TD
    START["findTshark() Called"] --> WHICH["which('tshark') Lookup"]
    WHICH -->|"Success"| FOUND["Return tshark Path"]
    WHICH -->|"Failure"| PLATFORM["Check process.platform"]
    
    PLATFORM -->|"win32"| WIN_FALLBACKS["Windows Fallback Paths"]
    PLATFORM -->|"Other"| UNIX_FALLBACKS["Unix/macOS Fallback Paths"]
    
    WIN_FALLBACKS --> WIN_PATHS["C:\\Program Files\\Wireshark\\tshark.exe<br/>C:\\Program Files (x86)\\Wireshark\\tshark.exe"]
    UNIX_FALLBACKS --> UNIX_PATHS["/usr/bin/tshark<br/>/usr/local/bin/tshark<br/>/opt/homebrew/bin/tshark<br/>/Applications/Wireshark.app/Contents/MacOS/tshark"]
    
    WIN_PATHS --> TEST["execAsync Test Each Path"]
    UNIX_PATHS --> TEST
    TEST -->|"Success"| FOUND
    TEST -->|"All Failed"| ERROR["Throw tshark Not Found Error"]
```

**tshark Path Resolution Mechanism**

The discovery process ensures cross-platform compatibility with comprehensive fallback coverage for standard Wireshark installation locations.

Sources: [index.js:17-39]()

### Command Execution Environment

Each tshark execution includes environment variable augmentation to ensure binary accessibility:

| Environment Variable | Augmented Paths |
|---------------------|----------------|
| `PATH` | `/usr/bin:/usr/local/bin:/opt/homebrew/bin` |
| `env` | `process.env` inheritance |

The pipeline executes tshark commands using `execAsync` with consistent environment configuration across all tools.

Sources: [index.js:64-65](), [index.js:116-117](), [index.js:157-158]()

## Data Processing Components

### Input Validation Schema System

WireMCP uses Zod schemas for comprehensive parameter validation across all tools:

```mermaid
graph LR
    subgraph SCHEMAS["Zod Schema Definitions"]
        INTERFACE["z.string().optional().default('en0')"]
        DURATION["z.number().optional().default(5)"]
        PCAP_PATH["z.string().describe('Path to PCAP')"]
        IP_REGEX["z.string().regex(/IP_PATTERN/)"]
    end
    
    subgraph VALIDATION["Validation Process"]
        PARAMS["Tool Parameters"] --> SCHEMA_CHECK["Schema Validation"]
        SCHEMA_CHECK -->|"Valid"| PROCEED["Continue Pipeline"]
        SCHEMA_CHECK -->|"Invalid"| REJECT["Return Validation Error"]
    end
    
    SCHEMAS --> SCHEMA_CHECK
```

**Parameter Validation Architecture**

Each tool defines specific validation rules that ensure data integrity before expensive tshark operations.

Sources: [index.js:52-54](), [index.js:254](), [index.js:305]()

### Temporary File Management

The pipeline implements a consistent temporary file lifecycle for live traffic analysis:

```mermaid
sequenceDiagram
    participant TOOL as "Tool Function"
    participant TSHARK as "tshark Process"
    participant FS as "File System"
    participant CLEANUP as "Cleanup Handler"
    
    TOOL->>FS: Create temp_capture.pcap
    TOOL->>TSHARK: Execute capture command
    TSHARK->>FS: Write packet data to temp file
    TSHARK-->>TOOL: Capture complete
    TOOL->>TSHARK: Execute read/convert command
    TSHARK->>FS: Read temp_capture.pcap
    TSHARK-->>TOOL: Return processed data
    TOOL->>CLEANUP: fs.unlink(temp_capture.pcap)
    CLEANUP->>FS: Delete temporary file
    CLEANUP-->>TOOL: Cleanup complete
```

**Temporary File Lifecycle Management**

The pipeline ensures reliable cleanup even when processing errors occur, preventing temporary file accumulation.

Sources: [index.js:59](), [index.js:84](), [index.js:111](), [index.js:125]()

### JSON Processing and Data Trimming

Large network captures require processing to fit within LLM context windows. The pipeline implements a proportional trimming algorithm:

```javascript
const maxChars = 720000;
let jsonString = JSON.stringify(packets);
if (jsonString.length > maxChars) {
    const trimFactor = maxChars / jsonString.length;
    const trimCount = Math.floor(packets.length * trimFactor);
    packets = packets.slice(0, trimCount);
    jsonString = JSON.stringify(packets);
}
```

**Data Size Management Algorithm**

The trimming maintains data representativeness by preserving the earliest packets while ensuring output fits within the 720KB character limit.

Sources: [index.js:74-82](), [index.js:338-346]()

## Output Formatting System

### MCP Response Structure

All tools return responses conforming to the MCP protocol specification:

```mermaid
graph TD
    TOOL_OUTPUT["Tool Processing Result"] --> CONTENT_ARRAY["content: Array"]
    CONTENT_ARRAY --> TEXT_OBJECT["type: 'text'"]
    TEXT_OBJECT --> TEXT_CONTENT["text: string"]
    
    ERROR_PATH["Processing Error"] --> ERROR_CONTENT["content: Array + isError: true"]
    ERROR_CONTENT --> ERROR_TEXT["type: 'text', text: Error message"]
```

**MCP Protocol Response Formatting**

The pipeline ensures all outputs conform to MCP specifications for seamless LLM integration.

Sources: [index.js:86-91](), [index.js:354-356]()

### Tool-Specific Output Formats

Different tools generate specialized output formats optimized for their analysis type:

| Tool Category | Output Format | Example Content |
|---------------|---------------|-----------------|
| Live Traffic | JSON packet arrays | `{"layers": {"ip.src": ["192.168.1.1"]}}` |
| Statistics | Protocol hierarchy text | `eth:ethertype:ip:tcp` |
| Threat Intelligence | Structured threat reports | `Captured IPs:\n192.168.1.1\n\nThreat status...` |
| Static Analysis | Combined IP/URL/protocol summary | `Unique IPs:\n...\nURLs:\n...\nProtocols:\n...` |

Each format balances human readability with structured data for LLM processing.

Sources: [index.js:232-235](), [index.js:348-352](), [index.js:481-499]()

## Error Handling and Resilience

### Pipeline Error Management

The pipeline implements comprehensive error handling with consistent error response formatting:

```mermaid
flowchart TD
    OPERATION["Pipeline Operation"] --> SUCCESS_CHECK{"Success?"}
    SUCCESS_CHECK -->|"Yes"| FORMAT_SUCCESS["Format Success Response"]
    SUCCESS_CHECK -->|"No"| CATCH_ERROR["Catch Exception"]
    
    CATCH_ERROR --> LOG_ERROR["console.error() Logging"]
    LOG_ERROR --> FORMAT_ERROR["Format Error Response"]
    FORMAT_ERROR --> ERROR_RESPONSE["Return {content: [{type: 'text', text: 'Error: ...'}], isError: true}"]
    
    FORMAT_SUCCESS --> SUCCESS_RESPONSE["Return Standard MCP Response"]
```

**Error Handling Flow**

All pipeline errors are caught, logged, and formatted consistently for LLM interpretation.

Sources: [index.js:92-96](), [index.js:134-137](), [index.js:242-246]()

### Resource Cleanup Guarantees

The pipeline ensures cleanup operations execute regardless of processing outcomes:

```javascript
await fs.unlink(tempPcap).catch(err => 
    console.error(`Failed to delete ${tempPcap}: ${err.message}`)
);
```

**Cleanup Error Tolerance**

Cleanup operations use `.catch()` handlers to prevent cleanup failures from propagating as primary errors.

Sources: [index.js:84](), [index.js:125](), [index.js:166](), [index.js:237]()

---

# Page: External Dependencies

# External Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [index.js](index.js)
- [package.json](package.json)

</details>



This document explains WireMCP's external dependencies and how the system discovers, validates, and integrates with them. WireMCP requires both Node.js packages and system-level tools to provide network analysis capabilities to LLM clients.

For information about the overall system architecture, see [Architecture](#2). For details about specific tool implementations, see [Network Analysis Tools](#3).

## Overview

WireMCP has three categories of external dependencies:

| Category | Purpose | Discovery Method |
|----------|---------|------------------|
| Node.js Packages | Core functionality and utilities | npm/package.json |
| System Tools | Network packet capture and analysis | Dynamic path resolution |
| External Services | Threat intelligence feeds | HTTP API calls |

## Node.js Package Dependencies

WireMCP relies on several Node.js packages that provide core functionality for the MCP server, network operations, and data validation.

### Core MCP Framework

```mermaid
graph TB
    WireMCP["WireMCP Server<br/>index.js"] --> MCP_SDK["@modelcontextprotocol/sdk"]
    MCP_SDK --> McpServer["McpServer class"]
    MCP_SDK --> StdioTransport["StdioServerTransport"]
    
    McpServer --> ToolRegistration["Tool Registration"]
    McpServer --> PromptRegistration["Prompt Registration"]
    StdioTransport --> LLMClient["LLM Client Communication"]
```

**MCP SDK Integration**

The `@modelcontextprotocol/sdk` package provides the foundational MCP protocol implementation. WireMCP uses two key classes:

- `McpServer` - Core server functionality for tool and prompt registration
- `StdioServerTransport` - Standard input/output communication transport

Sources: [index.js:8](), [index.js:9](), [index.js:42-45](), [index.js:658]()

### Data Validation and Processing

```mermaid
graph LR
    InputValidation["Input Validation"] --> ZodSchemas["zod schemas"]
    ZodSchemas --> ParameterTypes["Parameter Types"]
    ParameterTypes --> ToolExecution["Tool Execution"]
    
    NetworkRequests["Network Requests"] --> AxiosClient["axios HTTP client"]
    AxiosClient --> URLhausAPI["URLhaus API"]
    
    SystemCommands["System Commands"] --> ChildProcess["child_process"]
    ChildProcess --> TsharkExecution["tshark execution"]
    
    PathResolution["Path Resolution"] --> WhichCommand["which package"]
    WhichCommand --> TsharkDiscovery["tshark discovery"]
```

**Package Functions**

| Package | Usage | Key Functions |
|---------|-------|---------------|
| `zod` | Parameter validation | Schema definition for all tool parameters |
| `axios` | HTTP requests | URLhaus API calls for threat intelligence |
| `child_process` | System execution | Running tshark commands |
| `util` | Utilities | Promise-based command execution |
| `which` | Path resolution | Finding tshark binary location |

Sources: [package.json:11-18](), [index.js:2](), [index.js:3-7](), [index.js:10]()

## System Dependencies

### Wireshark/tshark Discovery

WireMCP implements a robust discovery mechanism for the `tshark` binary, which is essential for all network analysis operations.

```mermaid
graph TD
    FindTshark["findTshark()"] --> WhichLookup["which('tshark')"]
    WhichLookup -->|Success| TsharkFound["Return tshark path"]
    WhichLookup -->|Failure| FallbackPaths["Platform-specific fallbacks"]
    
    FallbackPaths --> WindowsPaths["Windows paths"]
    FallbackPaths --> UnixPaths["Unix/macOS paths"]
    
    WindowsPaths --> WinPath1["C:\\Program Files\\Wireshark\\tshark.exe"]
    WindowsPaths --> WinPath2["C:\\Program Files (x86)\\Wireshark\\tshark.exe"]
    
    UnixPaths --> UnixPath1["/usr/bin/tshark"]
    UnixPaths --> UnixPath2["/usr/local/bin/tshark"]
    UnixPaths --> UnixPath3["/opt/homebrew/bin/tshark"]
    UnixPaths --> MacPath["/Applications/Wireshark.app/Contents/MacOS/tshark"]
    
    WinPath1 --> Validation["execAsync tshark -v"]
    WinPath2 --> Validation
    UnixPath1 --> Validation
    UnixPath2 --> Validation
    UnixPath3 --> Validation
    MacPath --> Validation
    
    Validation -->|Success| TsharkFound
    Validation -->|Failure| NextFallback["Try next fallback"]
    NextFallback --> NotFound["Throw 'tshark not found'"]
```

**Discovery Algorithm**

The `findTshark()` function implements a two-stage discovery process:

1. **Primary Discovery**: Uses the `which` package to locate `tshark` in the system PATH
2. **Fallback Discovery**: Tests platform-specific installation locations

Sources: [index.js:16-39]()

### Cross-Platform Path Handling

```mermaid
graph LR
    PlatformCheck["process.platform"] --> Windows["win32"]
    PlatformCheck --> Unix["linux/darwin"]
    
    Windows --> WindowsFallbacks["Windows fallback paths"]
    Unix --> UnixFallbacks["Unix fallback paths"]
    
    WindowsFallbacks --> ProgramFiles["Program Files directories"]
    UnixFallbacks --> SystemBins["System bin directories"]
    UnixFallbacks --> HomebrewPath["Homebrew installation"]
    UnixFallbacks --> MacOSApp["macOS application bundle"]
```

**Platform-Specific Paths**

| Platform | Fallback Locations |
|----------|-------------------|
| Windows | `C:\Program Files\Wireshark\tshark.exe`<br/>`C:\Program Files (x86)\Wireshark\tshark.exe` |
| Unix/Linux | `/usr/bin/tshark`<br/>`/usr/local/bin/tshark`<br/>`/opt/homebrew/bin/tshark` |
| macOS | All Unix paths plus<br/>`/Applications/Wireshark.app/Contents/MacOS/tshark` |

Sources: [index.js:24-26]()

### Environment Path Enhancement

All `tshark` executions include enhanced PATH variables to ensure binary discovery across different installation scenarios:

```javascript
{ env: { ...process.env, PATH: `${process.env.PATH}:/usr/bin:/usr/local/bin:/opt/homebrew/bin` } }
```

Sources: [index.js:64](), [index.js:116](), [index.js:157](), [index.js:198]()

## External Service Dependencies

### URLhaus Threat Intelligence

WireMCP integrates with the URLhaus malware repository provided by abuse.ch for threat intelligence capabilities.

```mermaid
graph TB
    ThreatCheck["check_threats tool"] --> CaptureTraffic["Capture network traffic"]
    ThreatCheck["check_ip_threats tool"] --> DirectIP["Direct IP input"]
    
    CaptureTraffic --> ExtractIPs["Extract unique IPs"]
    DirectIP --> IPValidation["IP validation"]
    ExtractIPs --> URLhausRequest["axios.get(urlhaus.abuse.ch)"]
    IPValidation --> URLhausRequest
    
    URLhausRequest --> ResponseProcessing["Parse response data"]
    ResponseProcessing --> IPExtraction["Extract IPs with regex"]
    IPExtraction --> ThreatComparison["Compare captured IPs"]
    ThreatComparison --> ThreatReport["Generate threat report"]
    
    URLhausRequest -->|Network Error| FallbackEmpty["Empty threat list"]
    FallbackEmpty --> SafeOperation["Continue with no threats"]
```

**URLhaus Integration Details**

| Component | Implementation | Error Handling |
|-----------|----------------|----------------|
| API Endpoint | `https://urlhaus.abuse.ch/downloads/text/` | Network failure fallback |
| Data Processing | IP address regex extraction | Empty dataset handling |
| Response Validation | HTTP status and data length checks | Graceful degradation |

**IP Extraction Logic**

URLhaus responses are processed using a regex pattern to extract IP addresses:

```javascript
const ipRegex = /\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b/;
```

Sources: [index.js:208-230](), [index.js:261-283](), [index.js:216](), [index.js:269]()

### Error Handling and Resilience

```mermaid
graph LR
    URLhausCall["URLhaus API Call"] --> SuccessPath["Success Response"]
    URLhausCall --> ErrorPath["Network/API Error"]
    
    SuccessPath --> ProcessData["Process threat data"]
    ErrorPath --> LogError["Log error message"]
    ErrorPath --> EmptyArray["Set empty threat array"]
    
    ProcessData --> ThreatAnalysis["Threat comparison"]
    EmptyArray --> SafeContinue["Continue operation safely"]
    
    ThreatAnalysis --> ResultReport["Generate report"]
    SafeContinue --> NoThreatsReport["Report: No threats checked"]
```

The system implements graceful degradation when external services are unavailable, ensuring core functionality remains operational.

Sources: [index.js:227-230](), [index.js:280-283]()

## Dependency Validation and Health Checks

### Runtime Dependency Verification

```mermaid
graph TD
    ServerStart["Server Startup"] --> ToolRegistration["Tool Registration"]
    ToolRegistration --> FirstToolCall["First Tool Execution"]
    
    FirstToolCall --> FindTsharkCall["findTshark() execution"]
    FindTsharkCall --> TsharkValidation["tshark -v validation"]
    TsharkValidation -->|Success| ToolExecution["Proceed with tool"]
    TsharkValidation -->|Failure| ErrorResponse["Return error to LLM"]
    
    ToolExecution --> ExternalAPICall["URLhaus API call"]
    ExternalAPICall -->|Success| CompleteOperation["Complete operation"]
    ExternalAPICall -->|Failure| DegradedOperation["Degraded mode operation"]
```

**Validation Strategy**

WireMCP performs lazy validation of dependencies - they are checked only when first needed rather than at startup. This approach provides:

- Faster server startup times
- Detailed error reporting to LLM clients
- Graceful handling of missing dependencies

Sources: [index.js:55-96](), [index.js:107-137]()

### Error Propagation to LLM Clients

When dependencies fail, WireMCP provides structured error responses that help LLM clients understand the issue:

```javascript
return { content: [{ type: 'text', text: `Error: ${error.message}` }], isError: true };
```

Common error scenarios include:
- `tshark not found. Please install Wireshark`
- `Failed to fetch URLhaus data: ${e.message}`
- Network interface access denied

Sources: [index.js:37](), [index.js:94](), [index.js:134](), [index.js:228]()

---

# Page: Network Analysis Tools

# Network Analysis Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [index.js](index.js)

</details>



This document provides a comprehensive guide to all seven network analysis tools provided by WireMCP, their purposes, parameters, and expected outputs. These tools serve as the primary interface between Large Language Models and network traffic analysis capabilities, transforming raw network data into structured, LLM-consumable formats.

For detailed information about live traffic analysis tools, see [Live Traffic Analysis](#3.1). For static PCAP analysis capabilities, see [Static PCAP Analysis](#3.2). For threat intelligence integration features, see [Threat Intelligence Integration](#3.3).

## Tool Categories and Architecture

WireMCP implements seven distinct network analysis tools, each registered with the MCP server using the `server.tool()` method. These tools are categorized into three functional groups based on their data sources and analysis approaches:

```mermaid
graph TB
    subgraph "Live Traffic Analysis Tools"
        CPT["capture_packets<br/>(lines 48-97)"]
        GSS["get_summary_stats<br/>(lines 100-138)"]
        GCV["get_conversations<br/>(lines 141-179)"]
        CHT["check_threats<br/>(lines 182-247)"]
    end
    
    subgraph "Static PCAP Analysis Tools"
        APC["analyze_pcap<br/>(lines 301-362)"]
        EXT["extract_credentials<br/>(lines 365-509)"]
    end
    
    subgraph "Targeted Intelligence Tools"
        CIT["check_ip_threats<br/>(lines 250-298)"]
    end
    
    subgraph "Core Processing Components"
        FINDTSHARK["findTshark()<br/>(lines 17-39)"]
        EXECASYNC["execAsync"]
        AXIOS["axios.get()"]
        ZOD["z.string(), z.number()"]
    end
    
    subgraph "Data Sources"
        LIVEINT["Live Network Interface"]
        PCAPFILE["PCAP Files"]
        URLHAUS["URLhaus API"]
    end
    
    CPT --> FINDTSHARK
    GSS --> FINDTSHARK
    GCV --> FINDTSHARK
    CHT --> FINDTSHARK
    
    APC --> FINDTSHARK
    EXT --> FINDTSHARK
    
    CIT --> AXIOS
    CHT --> AXIOS
    
    FINDTSHARK --> EXECASYNC
    EXECASYNC --> LIVEINT
    EXECASYNC --> PCAPFILE
    
    AXIOS --> URLHAUS
    
    CPT --> ZOD
    GSS --> ZOD
    GCV --> ZOD
    CHT --> ZOD
    APC --> ZOD
    EXT --> ZOD
    CIT --> ZOD
```

**Sources:** [index.js:1-663]()

## Tool Registration and Schema Validation

All tools follow a consistent registration pattern using the MCP SDK's `server.tool()` method with Zod schema validation for parameters:

| Tool | Primary Parameters | Validation Schema | Output Format |
|------|-------------------|------------------|---------------|
| `capture_packets` | `interface`, `duration` | `z.string().optional().default('en0')`, `z.number().optional().default(5)` | JSON packet data |
| `get_summary_stats` | `interface`, `duration` | `z.string().optional().default('en0')`, `z.number().optional().default(5)` | Protocol hierarchy text |
| `get_conversations` | `interface`, `duration` | `z.string().optional().default('en0')`, `z.number().optional().default(5)` | TCP/UDP conversation text |
| `check_threats` | `interface`, `duration` | `z.string().optional().default('en0')`, `z.number().optional().default(5)` | Threat analysis text |
| `check_ip_threats` | `ip` | `z.string().regex(/\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b/)` | IP threat status text |
| `analyze_pcap` | `pcapPath` | `z.string().describe()` | JSON packet data + analysis |
| `extract_credentials` | `pcapPath` | `z.string().describe()` | Credential extraction report |

**Sources:** [index.js:48-509]()

## Data Processing Pipeline

The tools implement a standardized data processing pipeline that ensures consistent output formatting and error handling:

```mermaid
sequenceDiagram
    participant MCP as "McpServer"
    participant TOOL as "Tool Function"
    participant TSHARK as "findTshark()"
    participant EXEC as "execAsync()"
    participant PROC as "Data Processor"
    participant TRIM as "JSON Trimmer"
    
    Note over MCP,TRIM: Tool Execution Flow
    MCP->>TOOL: "server.tool() invocation"
    TOOL->>TSHARK: "await findTshark()"
    TSHARK-->>TOOL: "tshark path resolved"
    TOOL->>EXEC: "execAsync(tshark command)"
    EXEC-->>TOOL: "stdout, stderr"
    TOOL->>PROC: "JSON.parse(stdout)"
    PROC->>TRIM: "Check jsonString.length > 720000"
    
    alt "JSON too large"
        TRIM->>TRIM: "packets.slice(0, trimCount)"
        TRIM-->>TOOL: "Trimmed packet data"
    else "JSON fits"
        TRIM-->>TOOL: "Original packet data"
    end
    
    TOOL->>MCP: "{ content: [{ type: 'text', text: output }] }"
    
    Note over MCP,TRIM: Error Handling
    EXEC-->>TOOL: "Error thrown"
    TOOL->>MCP: "{ content: [...], isError: true }"
```

**Sources:** [index.js:74-82](), [index.js:338-346]()

## tshark Integration and Command Execution

All network analysis tools depend on the `findTshark()` function for locating and executing the Wireshark tshark binary:

```mermaid
graph TD
    START["Tool Execution Start"]
    FINDTSHARK["findTshark()"]
    WHICH["which('tshark')"]
    FALLBACK["Platform-specific fallbacks"]
    VALIDATE["execAsync(tshark -v)"]
    
    subgraph "Fallback Paths"
        WIN32["Windows:<br/>C:\\Program Files\\Wireshark\\tshark.exe<br/>C:\\Program Files (x86)\\Wireshark\\tshark.exe"]
        UNIX["Unix/macOS:<br/>/usr/bin/tshark<br/>/usr/local/bin/tshark<br/>/opt/homebrew/bin/tshark<br/>/Applications/Wireshark.app/Contents/MacOS/tshark"]
    end
    
    START --> FINDTSHARK
    FINDTSHARK --> WHICH
    WHICH -->|"Success"| VALIDATE
    WHICH -->|"Failure"| FALLBACK
    FALLBACK --> WIN32
    FALLBACK --> UNIX
    WIN32 --> VALIDATE
    UNIX --> VALIDATE
    VALIDATE -->|"Success"| EXECUTE["Execute tshark command"]
    VALIDATE -->|"Failure"| ERROR["Throw Error: tshark not found"]
    
    EXECUTE --> TEMPFILE["Create temp_capture.pcap"]
    EXECUTE --> CAPTURE["tshark -i interface -w tempPcap"]
    EXECUTE --> ANALYZE["tshark -r tempPcap [analysis flags]"]
    EXECUTE --> CLEANUP["fs.unlink(tempPcap)"]
```

**Sources:** [index.js:17-39](), [index.js:24-26]()

## Output Format Standardization

All tools return responses conforming to the MCP content format with consistent error handling:

```javascript
// Standard success response
{
  content: [{
    type: 'text',
    text: 'Tool-specific formatted output'
  }]
}

// Standard error response  
{
  content: [{
    type: 'text', 
    text: `Error: ${error.message}`
  }],
  isError: true
}
```

The JSON data trimming mechanism ensures LLM compatibility by limiting output to 720,000 characters:

```javascript
const maxChars = 720000;
let jsonString = JSON.stringify(packets);
if (jsonString.length > maxChars) {
  const trimFactor = maxChars / jsonString.length;
  const trimCount = Math.floor(packets.length * trimFactor);
  packets = packets.slice(0, trimCount);
}
```

**Sources:** [index.js:74-82](), [index.js:338-346](), [index.js:86-95]()

## Temporary File Management

Live traffic analysis tools utilize a consistent temporary file management pattern for PCAP capture and processing:

| Operation | File Pattern | Cleanup Method |
|-----------|-------------|----------------|
| Packet Capture | `temp_capture.pcap` | `fs.unlink(tempPcap).catch()` |
| Processing | `tshark -r tempPcap` | Automatic after analysis |
| Error Handling | Cleanup in catch blocks | `console.error()` logging |

**Sources:** [index.js:59](), [index.js:84](), [index.js:111](), [index.js:152](), [index.js:193]()

---

# Page: Live Traffic Analysis

# Live Traffic Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [index.js](index.js)

</details>



This document covers WireMCP's four live traffic analysis tools that capture and analyze real-time network traffic using `tshark`. These tools provide LLMs with structured data about ongoing network activity for threat detection, diagnostics, and pattern analysis.

For static analysis of existing PCAP files, see [Static PCAP Analysis](#3.2). For threat intelligence integration details, see [Threat Intelligence Integration](#3.3).

## Live Traffic Analysis Architecture

WireMCP's live traffic analysis tools follow a consistent pattern of capturing network traffic to temporary PCAP files, processing the data with `tshark`, and formatting the output for LLM consumption.

### Live Traffic Processing Flow

```mermaid
sequenceDiagram
    participant LLM as "LLM Client"
    participant Tool as "capture_packets<br/>get_summary_stats<br/>get_conversations<br/>check_threats"
    participant TsharkFinder as "findTshark()"
    participant TsharkBinary as "tshark Binary"
    participant TempFile as "temp_capture.pcap"
    participant URLhaus as "URLhaus API"
    
    LLM->>Tool: "Tool invocation with params"
    Tool->>TsharkFinder: "Locate tshark executable"
    TsharkFinder-->>Tool: "tshark path"
    Tool->>TsharkBinary: "tshark -i interface -w temp_capture.pcap"
    TsharkBinary->>TempFile: "Write captured packets"
    TsharkBinary-->>Tool: "Capture complete"
    Tool->>TsharkBinary: "Process with tool-specific flags"
    TsharkBinary->>TempFile: "Read PCAP data"
    TsharkBinary-->>Tool: "Processed output"
    
    alt check_threats tool
        Tool->>URLhaus: "GET blacklist data"
        URLhaus-->>Tool: "Threat intelligence"
    end
    
    Tool->>Tool: "Format for LLM consumption"
    Tool->>TempFile: "Cleanup temporary file"
    Tool-->>LLM: "Structured analysis results"
```

Sources: [index.js:48-247](), [index.js:17-39]()

### Tool Registration and Parameter Schema

All live traffic analysis tools share common parameters and follow the MCP server tool registration pattern:

| Tool | Purpose | Interface Param | Duration Param | Additional Params |
|------|---------|----------------|----------------|-------------------|
| `capture_packets` | Raw packet JSON data | ✓ (default: en0) | ✓ (default: 5s) | None |
| `get_summary_stats` | Protocol hierarchy stats | ✓ (default: en0) | ✓ (default: 5s) | None |
| `get_conversations` | TCP/UDP conversation data | ✓ (default: en0) | ✓ (default: 5s) | None |
| `check_threats` | IP threat analysis | ✓ (default: en0) | ✓ (default: 5s) | None |

Sources: [index.js:52-54](), [index.js:104-106](), [index.js:144-146](), [index.js:185-187]()

## capture_packets Tool

The `capture_packets` tool provides raw packet data in JSON format for detailed LLM analysis of individual network packets.

### Implementation Details

```mermaid
flowchart TD
    Start["capture_packets invocation"] --> FindTshark["findTshark()"]
    FindTshark --> Capture["tshark -i interface -w temp_capture.pcap -a duration:X"]
    Capture --> Convert["tshark -r temp_capture.pcap -T json -e fields"]
    Convert --> Parse["JSON.parse(stdout)"]
    Parse --> CheckSize{"JSON length > 720k chars?"}
    CheckSize -->|Yes| Trim["Trim packets array"]
    CheckSize -->|No| Format["Format output"]
    Trim --> Format
    Format --> Cleanup["fs.unlink(temp_capture.pcap)"]
    Cleanup --> Return["Return JSON to LLM"]
    
    style Start fill:#e1f5fe
    style Return fill:#e8f5e8
```

The tool extracts specific packet fields using `tshark` field extraction:

- `frame.number` - Packet sequence number
- `ip.src`, `ip.dst` - Source and destination IP addresses  
- `tcp.srcport`, `tcp.dstport` - TCP port information
- `tcp.flags` - TCP flag details
- `frame.time` - Timestamp information
- `http.request.method`, `http.response.code` - HTTP-specific data

Sources: [index.js:48-97](), [index.js:68-70]()

### Data Trimming for LLM Consumption

The tool implements automatic data trimming to ensure output remains within LLM context limits:

```javascript
const maxChars = 720000;
let jsonString = JSON.stringify(packets);
if (jsonString.length > maxChars) {
  const trimFactor = maxChars / jsonString.length;
  const trimCount = Math.floor(packets.length * trimFactor);
  packets = packets.slice(0, trimCount);
}
```

Sources: [index.js:74-82]()

## get_summary_stats Tool

The `get_summary_stats` tool provides protocol hierarchy statistics using `tshark`'s built-in protocol hierarchy analysis.

### tshark Command Execution

The tool uses the `-qz io,phs` option to generate protocol hierarchy statistics:

```mermaid
graph LR
    Input["Network Interface"] --> Capture["tshark -i interface -w temp.pcap"]
    Capture --> Stats["tshark -r temp.pcap -qz io,phs"]
    Stats --> Output["Protocol Hierarchy Text"]
    
    subgraph "Protocol Stats Output"
        PHS["Protocol Hierarchy Statistics<br/>- Frame count by protocol<br/>- Byte count by protocol<br/>- Percentage distribution"]
    end
    
    Output --> PHS
```

The output provides LLMs with traffic composition data including TCP vs UDP usage, HTTP traffic volume, and protocol distribution patterns.

Sources: [index.js:100-138](), [index.js:120]()

## get_conversations Tool

The `get_conversations` tool analyzes TCP/UDP communication flows between network endpoints using `tshark` conversation statistics.

### Conversation Analysis Implementation

```mermaid
flowchart LR
    Capture["Live Traffic Capture"] --> ConvAnalysis["tshark -r pcap -qz conv,tcp"]
    ConvAnalysis --> ConvData["TCP Conversation Statistics"]
    
    subgraph "Conversation Data"
        Endpoints["IP:Port Pairs"]
        DataVolume["Bytes Transferred"]
        PacketCount["Packet Counts"]
        Duration["Conversation Duration"]
    end
    
    ConvData --> Endpoints
    ConvData --> DataVolume
    ConvData --> PacketCount  
    ConvData --> Duration
```

This enables LLMs to identify the most active communication pairs, unusual traffic patterns, and potential network issues based on conversation metrics.

Sources: [index.js:141-179](), [index.js:161]()

## check_threats Tool

The `check_threats` tool combines live traffic capture with threat intelligence analysis against the URLhaus blacklist.

### Threat Analysis Workflow

```mermaid
sequenceDiagram
    participant Tool as "check_threats"
    participant Tshark as "tshark"
    participant URLhaus as "urlhaus.abuse.ch"
    participant Processing as "IP Extraction & Analysis"
    
    Tool->>Tshark: "Capture live traffic"
    Tshark-->>Tool: "temp_capture.pcap"
    Tool->>Tshark: "tshark -r pcap -T fields -e ip.src -e ip.dst"
    Tshark-->>Tool: "IP address list"
    Tool->>Processing: "Extract unique IPs"
    Processing-->>Tool: "Deduplicated IP set"
    Tool->>URLhaus: "GET /downloads/text/"
    URLhaus-->>Tool: "Blacklist data"
    Tool->>Processing: "Compare IPs against blacklist"
    Processing-->>Tool: "Threat analysis results"
```

### IP Extraction and Threat Matching

The tool extracts IPs from captured traffic and processes them for threat analysis:

```javascript
const { stdout } = await execAsync(
  `${tsharkPath} -r "${tempPcap}" -T fields -e ip.src -e ip.dst`
);
const ips = [...new Set(stdout.split('\n').flatMap(line => line.split('\t')).filter(ip => ip && ip !== 'unknown'))];
```

The URLhaus integration fetches the current blacklist and extracts IP addresses using regex pattern matching for threat correlation.

Sources: [index.js:182-247](), [index.js:201-206](), [index.js:208-230]()

## Common Processing Components

### tshark Path Resolution

All live traffic tools depend on the `findTshark()` function for executable discovery:

```mermaid
flowchart TD
    Start["findTshark()"] --> Which["which('tshark')"]
    Which -->|Success| Found["Return tshark path"]
    Which -->|Failure| Fallback["Check platform-specific paths"]
    
    Fallback --> Windows{"process.platform === 'win32'"}
    Windows -->|Yes| WinPaths["C:\\Program Files\\Wireshark\\<br/>C:\\Program Files (x86)\\Wireshark\\"]
    Windows -->|No| UnixPaths["/usr/bin/tshark<br/>/usr/local/bin/tshark<br/>/opt/homebrew/bin/tshark<br/>/Applications/Wireshark.app/..."]
    
    WinPaths --> TestPath["execAsync('path -v')"]
    UnixPaths --> TestPath
    TestPath -->|Success| Found
    TestPath -->|Failure| Error["Throw: tshark not found"]
```

Sources: [index.js:17-39]()

### Temporary File Management

All tools follow a consistent pattern for temporary PCAP file handling:

1. Create temporary file: `temp_capture.pcap`
2. Capture traffic with `tshark -i interface -w tempfile`
3. Process captured data with tool-specific `tshark` commands
4. Clean up with `fs.unlink(tempPcap).catch()`

This ensures no temporary files persist after tool execution, even in error conditions.

Sources: [index.js:59](), [index.js:84](), [index.js:111](), [index.js:125](), [index.js:152](), [index.js:166](), [index.js:193](), [index.js:237]()

### Error Handling Pattern

All live traffic analysis tools implement consistent error handling:

```javascript
try {
  // Tool execution logic
} catch (error) {
  console.error(`Error in tool_name: ${error.message}`);
  return { content: [{ type: 'text', text: `Error: ${error.message}` }], isError: true };
}
```

This ensures LLMs receive clear error information when network capture or analysis fails.

Sources: [index.js:92-95](), [index.js:133-136](), [index.js:174-177](), [index.js:242-246]()

---

# Page: Static PCAP Analysis

# Static PCAP Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [index.js](index.js)

</details>



This document covers WireMCP's capabilities for analyzing existing PCAP files through two specialized tools: `analyze_pcap` and `extract_credentials`. These tools provide forensic analysis capabilities for historical network traffic stored in packet capture files, enabling comprehensive post-incident analysis and security investigations.

For information about live traffic analysis tools, see [Live Traffic Analysis](#3.1). For threat intelligence integration details, see [Threat Intelligence Integration](#3.3).

## Overview

WireMCP provides two distinct static analysis tools that process existing PCAP files to extract meaningful information for LLM consumption. Unlike the live traffic analysis tools, these operate on pre-captured network data and focus on comprehensive forensic analysis and credential extraction.

## Tool Architecture

The static PCAP analysis tools integrate with the WireMCP MCP server through a standardized tool registration pattern and leverage `tshark` for packet processing.

### Static Analysis Tool Integration

```mermaid
graph TB
    subgraph "MCP Server Core"
        SERVER["McpServer instance"]
        STDIO["StdioServerTransport"]
    end
    
    subgraph "Static Analysis Tools"
        ANALYZE["analyze_pcap tool"]
        EXTRACT["extract_credentials tool"]
    end
    
    subgraph "Core Functions"
        FIND_TSHARK["findTshark()"]
        VALIDATION["Zod Schema Validation"]
    end
    
    subgraph "Processing Pipeline"
        FILE_ACCESS["fs.access()"]
        TSHARK_EXEC["execAsync() with tshark"]
        JSON_PARSE["JSON.parse()"]
        DATA_TRIM["Data Trimming Logic"]
    end
    
    subgraph "Output Formatting"
        IP_EXTRACTION["IP Address Extraction"]
        URL_EXTRACTION["URL Extraction"]
        PROTOCOL_ANALYSIS["Protocol Analysis"]
        CRED_PROCESSING["Credential Processing"]
    end
    
    SERVER --> ANALYZE
    SERVER --> EXTRACT
    
    ANALYZE --> VALIDATION
    EXTRACT --> VALIDATION
    
    ANALYZE --> FIND_TSHARK
    EXTRACT --> FIND_TSHARK
    
    FIND_TSHARK --> FILE_ACCESS
    FILE_ACCESS --> TSHARK_EXEC
    TSHARK_EXEC --> JSON_PARSE
    JSON_PARSE --> DATA_TRIM
    
    ANALYZE --> IP_EXTRACTION
    ANALYZE --> URL_EXTRACTION
    ANALYZE --> PROTOCOL_ANALYSIS
    
    EXTRACT --> CRED_PROCESSING
    
    DATA_TRIM --> STDIO
    IP_EXTRACTION --> STDIO
    URL_EXTRACTION --> STDIO
    PROTOCOL_ANALYSIS --> STDIO
    CRED_PROCESSING --> STDIO
```

Sources: [index.js:301-509]()

### Data Processing Flow

```mermaid
sequenceDiagram
    participant LLM as "LLM Client"
    participant MCP as "WireMCP Server"
    participant ZOD as "Zod Validation"
    participant FS as "fs.access()"
    participant TSH as "tshark Binary"
    participant PROC as "Data Processor"
    
    Note over LLM,PROC: analyze_pcap Flow
    LLM->>MCP: "analyze_pcap request"
    MCP->>ZOD: "Validate pcapPath parameter"
    ZOD-->>MCP: "Validated input"
    MCP->>FS: "Check file existence"
    FS-->>MCP: "File accessible"
    MCP->>TSH: "Execute tshark with JSON output"
    TSH-->>MCP: "Raw JSON packet data"
    MCP->>PROC: "Extract IPs, URLs, protocols"
    PROC->>PROC: "Apply 720k character limit"
    PROC-->>LLM: "Formatted analysis report"
    
    Note over LLM,PROC: extract_credentials Flow
    LLM->>MCP: "extract_credentials request"
    MCP->>ZOD: "Validate pcapPath parameter"
    ZOD-->>MCP: "Validated input"
    MCP->>FS: "Check file existence"
    FS-->>MCP: "File accessible"
    MCP->>TSH: "Execute plaintext extraction"
    TSH-->>MCP: "HTTP/FTP/Telnet data"
    MCP->>TSH: "Execute Kerberos extraction"
    TSH-->>MCP: "Kerberos authentication data"
    MCP->>PROC: "Process credential formats"
    PROC-->>LLM: "Structured credential report"
```

Sources: [index.js:307-361](), [index.js:371-508]()

## analyze_pcap Tool

The `analyze_pcap` tool provides comprehensive analysis of PCAP files, extracting key network information and presenting it in an LLM-friendly format.

### Parameters and Validation

| Parameter | Type | Required | Description | Validation |
|-----------|------|----------|-------------|------------|
| `pcapPath` | string | Yes | Path to PCAP file | `z.string().describe()` |

### tshark Field Extraction

The tool extracts specific fields using the following `tshark` command pattern:

```bash
tshark -r "${pcapPath}" -T json -e frame.number -e ip.src -e ip.dst -e tcp.srcport -e tcp.dstport -e udp.srcport -e udp.dstport -e http.host -e http.request.uri -e frame.protocols
```

### Data Processing Logic

The tool implements several data processing stages:

1. **IP Address Extraction**: Collects unique source and destination IP addresses
2. **URL Reconstruction**: Combines `http.host` and `http.request.uri` fields  
3. **Protocol Analysis**: Extracts protocol hierarchy from `frame.protocols`
4. **Data Trimming**: Applies 720,000 character limit for LLM consumption

```mermaid
graph LR
    subgraph "analyze_pcap Processing"
        INPUT["PCAP File Input"]
        TSHARK_CMD["tshark JSON Extraction"]
        PARSE["JSON.parse()"]
        
        subgraph "Data Extraction"
            IP_PROC["IP Address Collection"]
            URL_PROC["URL Reconstruction"]
            PROTO_PROC["Protocol Analysis"]
        end
        
        TRIM["Data Trimming Logic"]
        OUTPUT["Formatted Response"]
    end
    
    INPUT --> TSHARK_CMD
    TSHARK_CMD --> PARSE
    PARSE --> IP_PROC
    PARSE --> URL_PROC
    PARSE --> PROTO_PROC
    
    IP_PROC --> TRIM
    URL_PROC --> TRIM
    PROTO_PROC --> TRIM
    
    TRIM --> OUTPUT
```

Sources: [index.js:316-352]()

### Output Format

The tool returns a structured text response containing:

- **File Path**: Original PCAP file location
- **Unique IPs**: Deduplicated list of IP addresses
- **URLs**: Reconstructed HTTP URLs from traffic
- **Protocols**: Protocol hierarchy information
- **Packet Data**: JSON-formatted packet details (trimmed if necessary)

## extract_credentials Tool

The `extract_credentials` tool specializes in identifying and extracting authentication credentials from network traffic, supporting both plaintext and encrypted credential formats.

### Supported Credential Types

| Type | Protocol | Extraction Method | Output Format |
|------|----------|------------------|---------------|
| HTTP Basic Auth | HTTP | Base64 decode of `http.authbasic` | `username:password` |
| FTP Credentials | FTP | `USER`/`PASS` command parsing | `username:password` |
| Telnet Data | Telnet | `telnet.data` pattern matching | `username:password` |
| Kerberos Hashes | Kerberos | Multiple field extraction | Hashcat-compatible format |

### tshark Extraction Commands

The tool executes two separate `tshark` commands for different credential types:

**Plaintext Credentials:**
```bash
tshark -r "${pcapPath}" -T fields -e http.authbasic -e ftp.request.command -e ftp.request.arg -e telnet.data -e frame.number
```

**Kerberos Credentials:**
```bash
tshark -r "${pcapPath}" -T fields -e kerberos.CNameString -e kerberos.realm -e kerberos.cipher -e kerberos.type -e kerberos.msg_type -e frame.number
```

### Credential Processing Pipeline

```mermaid
graph TB
    subgraph "extract_credentials Processing"
        INPUT["PCAP File Input"]
        
        subgraph "Parallel Extraction"
            PLAIN_TSH["Plaintext tshark Command"]
            KERB_TSH["Kerberos tshark Command"]
        end
        
        subgraph "Processing Logic"
            HTTP_PROC["HTTP Basic Auth Processing"]
            FTP_PROC["FTP Command Processing"]
            TELNET_PROC["Telnet Data Processing"]
            KERB_PROC["Kerberos Hash Processing"]
        end
        
        subgraph "Output Categories"
            PLAIN_CREDS["credentials.plaintext[]"]
            ENC_CREDS["credentials.encrypted[]"]
        end
        
        FORMAT["Output Formatting"]
        RESPONSE["Structured Response"]
    end
    
    INPUT --> PLAIN_TSH
    INPUT --> KERB_TSH
    
    PLAIN_TSH --> HTTP_PROC
    PLAIN_TSH --> FTP_PROC
    PLAIN_TSH --> TELNET_PROC
    KERB_TSH --> KERB_PROC
    
    HTTP_PROC --> PLAIN_CREDS
    FTP_PROC --> PLAIN_CREDS
    TELNET_PROC --> PLAIN_CREDS
    KERB_PROC --> ENC_CREDS
    
    PLAIN_CREDS --> FORMAT
    ENC_CREDS --> FORMAT
    FORMAT --> RESPONSE
```

Sources: [index.js:379-477]()

### Kerberos Hash Format Generation

The tool generates hashcat-compatible hash formats based on Kerberos message types:

- **AS-REQ/TGS-REQ (msgType 10/30)**: `$krb5pa$23$` format for hashcat mode 7500
- **AS-REP (msgType 11)**: `$krb5asrep$23$` format for hashcat mode 18200

### Output Structure

The tool returns formatted credential information including:

- **Plaintext Credentials**: Username/password pairs with frame numbers
- **Encrypted Credentials**: Kerberos hashes with cracking commands
- **Cracking Instructions**: Specific hashcat/John the Ripper commands

## Error Handling and Validation

Both tools implement comprehensive error handling:

### File Validation
```javascript
await fs.access(pcapPath);
```

### tshark Execution Error Handling
- Captures `stderr` output for debugging
- Provides meaningful error messages to LLM clients
- Includes `isError: true` flag in error responses

### Data Processing Safeguards
- JSON parsing error handling
- Empty result set handling
- Character limit enforcement

Sources: [index.js:314](), [index.js:377](), [index.js:357-360](), [index.js:504-507]()

## Integration with MCP Protocol

Both static analysis tools follow the standard WireMCP tool registration pattern and include corresponding prompt definitions for LLM guidance.

### Tool Registration Schema

```mermaid
graph LR
    subgraph "Tool Registration Pattern"
        TOOL_DEF["server.tool()"]
        NAME["Tool Name"]
        DESC["Description"]
        SCHEMA["Zod Parameter Schema"]
        HANDLER["Async Handler Function"]
    end
    
    subgraph "Prompt Registration"
        PROMPT_DEF["server.prompt()"]
        PROMPT_NAME["Prompt Name"]
        PROMPT_SCHEMA["Prompt Parameters"]
        PROMPT_HANDLER["Prompt Handler"]
    end
    
    TOOL_DEF --> NAME
    TOOL_DEF --> DESC
    TOOL_DEF --> SCHEMA
    TOOL_DEF --> HANDLER
    
    PROMPT_DEF --> PROMPT_NAME
    PROMPT_DEF --> PROMPT_SCHEMA
    PROMPT_DEF --> PROMPT_HANDLER
```

Sources: [index.js:301-306](), [index.js:365-370](), [index.js:617-635](), [index.js:637-655]()

## Performance Considerations

### Data Trimming Logic

Both tools implement a 720,000 character limit to ensure LLM compatibility:

```javascript
const maxChars = 720000;
let jsonString = JSON.stringify(packets);
if (jsonString.length > maxChars) {
  const trimFactor = maxChars / jsonString.length;
  const trimCount = Math.floor(packets.length * trimFactor);
  packets.splice(trimCount);
  jsonString = JSON.stringify(packets);
}
```

### File System Operations

- Uses `fs.access()` for non-blocking file existence checks
- No temporary file creation (unlike live capture tools)
- Direct PCAP file processing without intermediate storage

Sources: [index.js:338-346](), [index.js:314]()

---

# Page: Threat Intelligence Integration

# Threat Intelligence Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [index.js](index.js)

</details>



This document explains WireMCP's threat intelligence capabilities, including current URLhaus integration, IP reputation checking mechanisms, and planned expansion to additional threat feeds. The threat intelligence system provides LLMs with security context about IP addresses observed in network traffic.

For information about general network analysis tools, see [Network Analysis Tools](#3). For details about live traffic analysis capabilities, see [Live Traffic Analysis](#3.1).

## Current Threat Intelligence Capabilities

WireMCP currently integrates with URLhaus, a project by abuse.ch that maintains a blacklist of malicious URLs and associated IP addresses. The system provides two primary threat intelligence tools that enable LLMs to assess security risks in network traffic.

### URLhaus Integration

The threat intelligence system fetches real-time data from URLhaus's text-based blacklist API endpoint. This integration supports both live traffic analysis and targeted IP reputation checks.

**URLhaus Integration Architecture**

```mermaid
graph TB
    subgraph "WireMCP Threat Intelligence"
        check_threats["check_threats tool"]
        check_ip_threats["check_ip_threats tool"]
        axios_client["axios HTTP client"]
        ip_extraction["IP extraction logic"]
        threat_comparison["Threat comparison engine"]
    end
    
    subgraph "External Services"
        urlhaus_api["URLhaus API<br/>urlhaus.abuse.ch/downloads/text/"]
    end
    
    subgraph "Network Data Sources"
        live_traffic["Live network capture"]
        tshark_output["tshark IP extraction"]
    end
    
    subgraph "Output Processing"
        threat_results["Threat analysis results"]
        llm_context["LLM-formatted context"]
    end
    
    check_threats --> ip_extraction
    check_threats --> axios_client
    check_ip_threats --> axios_client
    
    ip_extraction --> tshark_output
    tshark_output --> live_traffic
    
    axios_client --> urlhaus_api
    axios_client --> threat_comparison
    
    threat_comparison --> threat_results
    threat_results --> llm_context
```

Sources: [index.js:182-247](), [index.js:250-298](), [README.md:13-14]()

### Threat Detection Tools

WireMCP provides two complementary threat intelligence tools that integrate URLhaus data with network analysis capabilities.

| Tool | Purpose | Input Source | Output Format |
|------|---------|--------------|---------------|
| `check_threats` | Live traffic threat analysis | Network interface capture | IP list + threat status |
| `check_ip_threats` | Targeted IP reputation check | Specific IP address | Individual IP threat status |

**Tool Implementation Details**

The `check_threats` tool follows a capture-then-analyze workflow:

```mermaid
sequenceDiagram
    participant LLM as "LLM Client"
    participant check_threats as "check_threats"
    participant tshark as "tshark"
    participant axios as "axios"
    participant urlhaus as "URLhaus API"
    participant fs as "File System"
    
    LLM->>check_threats: "interface, duration"
    check_threats->>tshark: "Capture to temp_capture.pcap"
    tshark->>fs: "Write PCAP file"
    check_threats->>tshark: "Extract IP fields"
    tshark-->>check_threats: "IP addresses list"
    check_threats->>axios: "GET urlhaus blacklist"
    axios->>urlhaus: "HTTPS request"
    urlhaus-->>axios: "Text-based IP blacklist"
    axios-->>check_threats: "URLhaus data"
    check_threats->>check_threats: "Compare IPs against blacklist"
    check_threats->>fs: "Cleanup temp files"
    check_threats-->>LLM: "Threat analysis results"
```

Sources: [index.js:182-247](), [index.js:194-206](), [index.js:208-230]()

## IP Extraction and Processing

The threat intelligence system extracts IP addresses from network traffic using `tshark` field extraction capabilities. The system processes both source and destination IP addresses from captured packets.

### IP Extraction Mechanism

The `check_threats` tool uses `tshark` with specific field extractors to identify IP addresses in network traffic:

```bash
tshark -r "${tempPcap}" -T fields -e ip.src -e ip.dst
```

The extracted IPs undergo deduplication and filtering to remove invalid entries before threat analysis.

**IP Processing Pipeline**

```mermaid
graph LR
    subgraph "Network Capture"
        temp_pcap["temp_capture.pcap"]
        tshark_extract["tshark field extraction"]
    end
    
    subgraph "IP Processing"
        raw_output["Raw tshark output"]
        split_lines["Split by newlines"]
        split_tabs["Split by tabs"]
        filter_empty["Filter empty/unknown"]
        deduplicate["Remove duplicates"]
    end
    
    subgraph "Threat Analysis"
        unique_ips["Unique IP list"]
        urlhaus_check["URLhaus comparison"]
        threat_results["Threat status"]
    end
    
    temp_pcap --> tshark_extract
    tshark_extract --> raw_output
    raw_output --> split_lines
    split_lines --> split_tabs
    split_tabs --> filter_empty
    filter_empty --> deduplicate
    deduplicate --> unique_ips
    unique_ips --> urlhaus_check
    urlhaus_check --> threat_results
```

Sources: [index.js:201-206](), [index.js:205]()

### URLhaus Data Processing

The system fetches URLhaus blacklist data and extracts IP addresses using regex pattern matching. The URLhaus API returns a text-based format containing URLs and associated IP addresses.

The IP extraction regex pattern used is:
```javascript
const ipRegex = /\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b/;
```

Sources: [index.js:216-222](), [index.js:269-275]()

## Threat Intelligence Validation

WireMCP implements validation schemas for threat intelligence tools using Zod to ensure proper input formatting and security.

### Input Validation Schemas

The `check_ip_threats` tool includes IP address format validation:

```javascript
ip: z.string().regex(/\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b/).describe('IP address to check (e.g., 192.168.1.1)')
```

This validation ensures that only properly formatted IPv4 addresses are processed by the threat intelligence system.

Sources: [index.js:254]()

## Error Handling and Resilience

The threat intelligence system includes robust error handling to maintain functionality when external services are unavailable.

### URLhaus Fallback Behavior

When URLhaus API requests fail, the system continues operation with graceful degradation:

```javascript
try {
  const response = await axios.get(urlhausUrl);
  // Process URLhaus data
} catch (e) {
  console.error(`Failed to fetch URLhaus data: ${e.message}`);
  urlhausData = [];
}
```

The system logs the error and returns results indicating that threat intelligence data was unavailable rather than failing completely.

Sources: [index.js:227-230](), [index.js:281-283]()

## Future Threat Feed Integration

The README indicates planned expansion to additional threat intelligence sources beyond URLhaus. The current architecture supports this expansion through the modular threat checking design.

### Planned Threat Feed Expansion

**Future Multi-Feed Architecture**

```mermaid
graph TB
    subgraph "Current Implementation"
        urlhaus_only["URLhaus Only"]
    end
    
    subgraph "Planned Multi-Feed System"
        feed_manager["Threat Feed Manager"]
        urlhaus_feed["URLhaus Feed"]
        ipsum_feed["IPsum Feed"]
        emerging_threats["Emerging Threats Feed"]
        custom_feeds["Custom Feed Support"]
    end
    
    subgraph "Aggregation Layer"
        threat_aggregator["Threat Score Aggregator"]
        confidence_scoring["Confidence Scoring"]
        feed_priority["Feed Priority Logic"]
    end
    
    urlhaus_only -.-> feed_manager
    feed_manager --> urlhaus_feed
    feed_manager --> ipsum_feed
    feed_manager --> emerging_threats
    feed_manager --> custom_feeds
    
    urlhaus_feed --> threat_aggregator
    ipsum_feed --> threat_aggregator
    emerging_threats --> threat_aggregator
    custom_feeds --> threat_aggregator
    
    threat_aggregator --> confidence_scoring
    confidence_scoring --> feed_priority
```

Sources: [README.md:113]()

The planned expansion will enable:
- Multiple threat feed correlation
- Confidence scoring based on feed consensus
- Configurable feed prioritization
- Support for custom threat intelligence sources

Sources: [README.md:113]()

---

# Page: Implementation Guide

# Implementation Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [index.js](index.js)

</details>



This document provides a technical deep dive into WireMCP's implementation architecture, covering the MCP server setup, tool registration mechanisms, data processing pipelines, and output formatting strategies. It focuses on the actual code structures, execution patterns, and internal data flows that enable WireMCP to bridge network analysis capabilities with LLM consumption.

For information about the individual network analysis tools and their parameters, see [Network Analysis Tools](#3). For setup and deployment guidance, see [Setup and Development](#5).

## Server Core Implementation

WireMCP implements a Model Context Protocol server using the `@modelcontextprotocol/sdk` framework. The core server architecture establishes the foundation for tool registration, communication transport, and lifecycle management.

### MCP Server Initialization

The server core is initialized using the `McpServer` class with basic identification metadata:

```mermaid
graph TB
    INIT["McpServer({name: 'wiremcp', version: '1.0.0'})"] --> SERVER["server instance"]
    SERVER --> TOOLS["Tool Registration Phase"]
    SERVER --> PROMPTS["Prompt Registration Phase"]
    SERVER --> TRANSPORT["StdioServerTransport Connection"]
    
    TOOLS --> TOOL1["capture_packets"]
    TOOLS --> TOOL2["get_summary_stats"]
    TOOLS --> TOOL3["get_conversations"]
    TOOLS --> TOOL4["check_threats"]
    TOOLS --> TOOL5["check_ip_threats"]
    TOOLS --> TOOL6["analyze_pcap"]
    TOOLS --> TOOL7["extract_credentials"]
    
    PROMPTS --> PROMPT1["capture_packets_prompt"]
    PROMPTS --> PROMPT2["summary_stats_prompt"]
    PROMPTS --> PROMPT3["conversations_prompt"]
    PROMPTS --> PROMPT4["check_threats_prompt"]
    PROMPTS --> PROMPT5["check_ip_threats_prompt"]
    PROMPTS --> PROMPT6["analyze_pcap_prompt"]
    PROMPTS --> PROMPT7["extract_credentials_prompt"]
    
    TRANSPORT --> STDIO["process.stdin/stdout communication"]
```

**Sources:** [index.js:42-45](), [index.js:658-662]()

### Communication Transport Layer

WireMCP uses `StdioServerTransport` for MCP protocol communication, enabling seamless integration with LLM clients through standard input/output streams:

```mermaid
sequenceDiagram
    participant LLM as "LLM Client"
    participant STDIO as "StdioServerTransport"
    participant SERVER as "McpServer instance"
    participant TOOL as "Tool Handler Function"
    
    LLM->>STDIO: "MCP Protocol Message"
    STDIO->>SERVER: "Parsed Tool Request"
    SERVER->>TOOL: "execute(args)"
    TOOL->>TOOL: "Process & Validate"
    TOOL-->>SERVER: "Response Object"
    SERVER-->>STDIO: "Formatted Response"
    STDIO-->>LLM: "MCP Protocol Response"
```

**Sources:** [index.js:658](), [index.js:9]()

### Console Output Redirection

The implementation redirects `console.log` to `stderr` to prevent interference with MCP protocol communication over `stdout`:

**Sources:** [index.js:12-14]()

## Tool Registration and Execution

WireMCP registers seven distinct tools using the `server.tool()` method, each with specific Zod schema validation and execution handlers.

### Tool Registration Pattern

Each tool follows a consistent registration pattern with schema validation:

```mermaid
graph LR
    REGISTRATION["server.tool()"] --> NAME["Tool Name String"]
    REGISTRATION --> DESC["Description String"]
    REGISTRATION --> SCHEMA["Zod Schema Object"]
    REGISTRATION --> HANDLER["Async Handler Function"]
    
    SCHEMA --> ZOD_VALIDATION["z.string(), z.number(), etc."]
    HANDLER --> TSHARK_EXEC["tshark Command Execution"]
    HANDLER --> DATA_PROC["Data Processing Logic"]
    HANDLER --> RESPONSE["Response Object Construction"]
    
    ZOD_VALIDATION --> OPTIONAL["optional().default()"]
    ZOD_VALIDATION --> REGEX["regex() validation"]
    ZOD_VALIDATION --> DESCRIBE["describe() metadata"]
```

**Sources:** [index.js:48-97](), [index.js:250-298]()

### Parameter Validation Schemas

WireMCP uses Zod schemas for runtime parameter validation across all tools:

| Tool | Key Parameters | Validation Pattern |
|------|----------------|-------------------|
| `capture_packets` | `interface`, `duration` | `z.string().optional().default('en0')`, `z.number().optional().default(5)` |
| `check_ip_threats` | `ip` | `z.string().regex(/\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b/)` |
| `analyze_pcap` | `pcapPath` | `z.string().describe('Path to PCAP file')` |
| `extract_credentials` | `pcapPath` | `z.string().describe('Path to PCAP file')` |

**Sources:** [index.js:52-54](), [index.js:254](), [index.js:305](), [index.js:369]()

### Tool Execution Lifecycle

The tool execution follows a standardized lifecycle pattern:

```mermaid
sequenceDiagram
    participant CLIENT as "MCP Client"
    participant HANDLER as "Tool Handler"
    participant TSHARK_FINDER as "findTshark()"
    participant TSHARK as "tshark Binary"
    participant VALIDATOR as "Zod Schema"
    participant FORMATTER as "Response Formatter"
    
    CLIENT->>HANDLER: "Tool Invocation with args"
    HANDLER->>VALIDATOR: "Validate Parameters"
    VALIDATOR-->>HANDLER: "Validated args or Error"
    HANDLER->>TSHARK_FINDER: "Locate tshark binary"
    TSHARK_FINDER-->>HANDLER: "tshark path or Error"
    HANDLER->>TSHARK: "Execute command with args"
    TSHARK-->>HANDLER: "stdout/stderr data"
    HANDLER->>FORMATTER: "Process raw output"
    FORMATTER-->>HANDLER: "Formatted response object"
    HANDLER-->>CLIENT: "MCP Response"
```

**Sources:** [index.js:55-96](), [index.js:17-39]()

## Data Processing and Output Formatting

WireMCP implements sophisticated data processing pipelines to transform raw network analysis output into LLM-consumable formats.

### tshark Binary Discovery

The `findTshark()` function implements a robust binary discovery mechanism:

```mermaid
flowchart TD
    START["findTshark() execution"] --> WHICH["which('tshark')"]
    WHICH -->|Success| FOUND["Return tshark path"]
    WHICH -->|Failure| PLATFORM{"process.platform"}
    
    PLATFORM -->|win32| WIN_FALLBACKS["Windows fallback paths"]
    PLATFORM -->|Other| UNIX_FALLBACKS["Unix/macOS fallback paths"]
    
    WIN_FALLBACKS --> WIN_PATHS["C:\\Program Files\\Wireshark\\tshark.exe<br/>C:\\Program Files (x86)\\Wireshark\\tshark.exe"]
    UNIX_FALLBACKS --> UNIX_PATHS["/usr/bin/tshark<br/>/usr/local/bin/tshark<br/>/opt/homebrew/bin/tshark<br/>/Applications/Wireshark.app/Contents/MacOS/tshark"]
    
    WIN_PATHS --> TEST_EXEC["execAsync('path -v')"]
    UNIX_PATHS --> TEST_EXEC
    TEST_EXEC -->|Success| FOUND
    TEST_EXEC -->|All Fail| ERROR["Throw Error"]
```

**Sources:** [index.js:17-39]()

### JSON Data Processing and Trimming

WireMCP implements intelligent data trimming to ensure LLM compatibility:

```mermaid
graph TB
    RAW_JSON["Raw tshark JSON output"] --> PARSE["JSON.parse(stdout)"]
    PARSE --> SIZE_CHECK{"jsonString.length > 720000?"}
    
    SIZE_CHECK -->|No| DIRECT["Direct JSON output"]
    SIZE_CHECK -->|Yes| CALCULATE["Calculate trim factor"]
    
    CALCULATE --> TRIM_FACTOR["trimFactor = 720000 / jsonString.length"]
    TRIM_FACTOR --> TRIM_COUNT["trimCount = Math.floor(packets.length * trimFactor)"]
    TRIM_COUNT --> SLICE["packets = packets.slice(0, trimCount)"]
    SLICE --> RESERIALIZE["jsonString = JSON.stringify(packets)"]
    
    DIRECT --> OUTPUT["Final JSON Response"]
    RESERIALIZE --> OUTPUT
```

**Sources:** [index.js:74-82](), [index.js:338-346]()

### Temporary File Management

Live traffic capture tools implement temporary file lifecycle management:

```mermaid
sequenceDiagram
    participant TOOL as "Tool Handler"
    participant FS as "File System"
    participant TSHARK as "tshark Binary"
    participant CLEANUP as "Cleanup Handler"
    
    TOOL->>FS: "Generate temp filename"
    Note over FS: "temp_capture.pcap"
    TOOL->>TSHARK: "tshark -i interface -w temp_capture.pcap"
    TSHARK->>FS: "Write packet data"
    TOOL->>TSHARK: "tshark -r temp_capture.pcap -T json"
    TSHARK-->>TOOL: "JSON packet data"
    TOOL->>CLEANUP: "Process complete"
    CLEANUP->>FS: "fs.unlink(tempPcap)"
    FS-->>CLEANUP: "File deleted or error logged"
```

**Sources:** [index.js:59-84](), [index.js:111-125]()

### Response Object Structure

All tools return standardized MCP response objects:

```mermaid
graph LR
    RESPONSE["Response Object"] --> CONTENT["content array"]
    CONTENT --> TEXT_ITEM["text item object"]
    TEXT_ITEM --> TYPE["type: 'text'"]
    TEXT_ITEM --> TEXT_DATA["text: processed data"]
    
    RESPONSE --> ERROR_HANDLING["Error Response"]
    ERROR_HANDLING --> ERROR_CONTENT["content with error message"]
    ERROR_HANDLING --> IS_ERROR["isError: true flag"]
```

**Sources:** [index.js:86-91](), [index.js:93-95]()

### Credential Extraction Processing

The `extract_credentials` tool implements specialized credential parsing logic:

```mermaid
flowchart TD
    START["extract_credentials execution"] --> HTTP_AUTH["Extract HTTP Basic Auth"]
    START --> FTP_CREDS["Extract FTP credentials"]
    START --> TELNET_CREDS["Extract Telnet data"]
    START --> KERBEROS["Extract Kerberos hashes"]
    
    HTTP_AUTH --> BASE64_DECODE["Buffer.from(authBasic, 'base64')"]
    BASE64_DECODE --> SPLIT_CREDS["split(':') for username:password"]
    
    FTP_CREDS --> USER_CMD["Process 'USER' command"]
    FTP_CREDS --> PASS_CMD["Process 'PASS' command"]
    USER_CMD --> MATCH_PAIR["Match USER/PASS pairs"]
    PASS_CMD --> MATCH_PAIR
    
    KERBEROS --> HASH_FORMAT["Format Kerberos hashes"]
    HASH_FORMAT --> MSG_TYPE{"Message Type"}
    MSG_TYPE -->|10,30| AS_REQ["$krb5pa$23$ format"]
    MSG_TYPE -->|11| AS_REP["$krb5asrep$23$ format"]
    
    SPLIT_CREDS --> PLAINTEXT["credentials.plaintext array"]
    MATCH_PAIR --> PLAINTEXT
    AS_REQ --> ENCRYPTED["credentials.encrypted array"]
    AS_REP --> ENCRYPTED
```

**Sources:** [index.js:408-477]()

---

# Page: Server Core Implementation

# Server Core Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [index.js](index.js)

</details>



This document covers the technical implementation of WireMCP's MCP server core, including server initialization, transport configuration, and connection lifecycle management. For details about individual tool registration and execution, see [Tool Registration and Execution](#4.2). For the broader system architecture overview, see [Architecture](#2).

## Server Initialization and Configuration

WireMCP's core server implementation is built on the Model Context Protocol SDK, specifically using the `McpServer` class and `StdioServerTransport` for communication with LLM clients.

### MCP Server Instance Creation

The server is initialized as a singleton instance with basic metadata:

```javascript
const server = new McpServer({
  name: 'wiremcp',
  version: '1.0.0',
});
```

This creates the foundational MCP server instance that will handle all tool and prompt registrations, as well as client communication.

**Server Initialization Flow**

```mermaid
graph TD
    START["Application Start"] --> IMPORTS["Import Dependencies"]
    IMPORTS --> CONSOLE["Redirect console.log to stderr"]
    CONSOLE --> SERVER_INIT["new McpServer()"]
    SERVER_INIT --> TSHARK_INIT["Initialize tshark finder"]
    TSHARK_INIT --> TOOL_REG["Register 7 tools"]
    TOOL_REG --> PROMPT_REG["Register 7 prompts"] 
    PROMPT_REG --> TRANSPORT["new StdioServerTransport()"]
    TRANSPORT --> CONNECT["server.connect()"]
    CONNECT --> RUNNING["Server Running"]
    
    SERVER_INIT --> |"name: 'wiremcp'"| SERVER_CONFIG["Server Configuration"]
    SERVER_INIT --> |"version: '1.0.0'"| SERVER_CONFIG
```

Sources: [index.js:42-45]()

### Console Output Redirection

A critical early configuration step redirects `console.log` output to `stderr` to prevent interference with the MCP protocol communication, which uses `stdout` for structured data exchange:

```javascript
const originalConsoleLog = console.log;
console.log = (...args) => console.error(...args);
```

This ensures that debug and logging information doesn't corrupt the JSON-based MCP protocol messages sent to LLM clients.

Sources: [index.js:12-14]()

## Transport Layer Configuration

WireMCP uses the `StdioServerTransport` class to enable communication between the server and LLM clients through standard input/output streams. This transport mechanism is established during the connection phase rather than initialization.

**Transport and Communication Architecture**

```mermaid
graph LR
    LLM_CLIENT["LLM Client"] <--> |"stdin/stdout"| STDIO_TRANSPORT["StdioServerTransport"]
    STDIO_TRANSPORT <--> |"MCP Protocol"| MCP_SERVER["McpServer Instance"]
    MCP_SERVER --> |"Registered Tools"| TOOLS["7 Network Analysis Tools"]
    MCP_SERVER --> |"Registered Prompts"| PROMPTS["7 LLM Prompts"]
    
    TOOLS --> TSHARK_PATH["findTshark()"]
    TOOLS --> ZOD_VALIDATION["Zod Schema Validation"]
    TOOLS --> NETWORK_OPS["Network Operations"]
```

The transport layer handles:
- Bidirectional JSON message exchange
- Protocol compliance with MCP specifications  
- Error propagation between client and server
- Graceful connection management

Sources: [index.js:658-663]()

## Tshark Path Resolution System

A core infrastructure component is the `findTshark()` function, which dynamically locates the tshark binary across different operating systems and installation paths.

**Tshark Discovery Process**

```mermaid
flowchart TD
    START["findTshark() called"] --> WHICH["which('tshark')"]
    WHICH --> |"Success"| FOUND_WHICH["Return tshark path"]
    WHICH --> |"Error"| PLATFORM_CHECK["Check process.platform"]
    
    PLATFORM_CHECK --> |"win32"| WIN_FALLBACKS["Windows fallback paths"]
    PLATFORM_CHECK --> |"other"| UNIX_FALLBACKS["Unix/macOS fallback paths"]
    
    WIN_FALLBACKS --> WIN_PATHS["C:\\Program Files\\Wireshark\\tshark.exe<br/>C:\\Program Files (x86)\\Wireshark\\tshark.exe"]
    UNIX_FALLBACKS --> UNIX_PATHS["/usr/bin/tshark<br/>/usr/local/bin/tshark<br/>/opt/homebrew/bin/tshark<br/>/Applications/Wireshark.app/Contents/MacOS/tshark"]
    
    WIN_PATHS --> TEST_PATHS["Test each path with execAsync"]
    UNIX_PATHS --> TEST_PATHS
    TEST_PATHS --> |"Success"| FOUND_FALLBACK["Return working path"]
    TEST_PATHS --> |"All fail"| ERROR["Throw Error: tshark not found"]
```

The discovery process includes:

1. **Primary Discovery**: Uses the `which` package to locate tshark in the system PATH
2. **Platform-Specific Fallbacks**: Tests common installation directories for Windows, macOS, and Linux
3. **Verification**: Each potential path is validated by executing `tshark -v`
4. **Error Handling**: Provides informative error messages with installation guidance

Sources: [index.js:16-39]()

## Server Connection and Lifecycle

The server connection process establishes the runtime environment and begins listening for MCP protocol messages from LLM clients.

### Connection Establishment

```javascript
server.connect(new StdioServerTransport())
  .then(() => console.error('WireMCP Server is running...'))
  .catch(err => {
    console.error('Failed to start WireMCP:', err);
    process.exit(1);
  });
```

This connection pattern:
- Creates a new `StdioServerTransport` instance
- Establishes the bidirectional communication channel
- Provides success/failure logging
- Implements fail-fast behavior on connection errors

**Server Lifecycle States**

```mermaid
stateDiagram-v2
    [*] --> Initializing: "Application Start"
    Initializing --> Configuring: "Server Created"
    Configuring --> Registering: "Console Redirected"
    Registering --> Ready: "Tools/Prompts Registered"
    Ready --> Connecting: "connect() called"
    Connecting --> Running: "Transport Connected"
    Connecting --> Failed: "Connection Error"
    Failed --> [*]: "process.exit(1)"
    Running --> Handling: "MCP Messages"
    Handling --> Running: "Response Sent"
    Running --> [*]: "Client Disconnect"
```

### Error Handling Strategy

The server implements a fail-fast approach for critical initialization errors:
- **Connection Failures**: Immediately exit with error code 1
- **Tool Execution Errors**: Return structured error responses to maintain client connection
- **tshark Discovery Failures**: Throw descriptive errors with installation guidance

Individual tool executions handle errors gracefully, returning error responses rather than crashing the server, ensuring continuous availability for other operations.

Sources: [index.js:658-663]()

## Core Dependencies and Imports

WireMCP's server core relies on several key Node.js modules and external packages:

| Module | Purpose | Usage |
|--------|---------|-------|
| `@modelcontextprotocol/sdk/server/mcp.js` | MCP server implementation | Core server functionality |
| `@modelcontextprotocol/sdk/server/stdio.js` | Stdio transport layer | Client communication |
| `zod` | Schema validation | Parameter validation for tools |
| `which` | Binary location | Finding tshark executable |
| `axios` | HTTP client | URLhaus threat intelligence |
| `child_process` | Process execution | Running tshark commands |
| `fs.promises` | File system operations | PCAP file access and cleanup |

The modular import structure enables clean separation of concerns between network operations, validation, communication, and file management.

Sources: [index.js:1-10]()

---

# Page: Tool Registration and Execution

# Tool Registration and Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [index.js](index.js)

</details>



This document explains how WireMCP registers its seven network analysis tools with the MCP server and executes them when requested by LLM clients. It covers the tool registration pattern, parameter validation using Zod schemas, the execution lifecycle, response formatting, and error handling mechanisms.

For information about the core server setup and transport configuration, see [Server Core Implementation](#4.1). For details about data processing and output formatting strategies, see [Data Processing and Output Formatting](#4.3).

## Tool Registration Architecture

WireMCP uses the MCP SDK's `McpServer` class to register tools that provide network analysis capabilities to LLM clients. Each tool follows a consistent registration pattern with standardized parameter validation and response formatting.

### Tool Registration Pattern

```mermaid
graph TB
    Server["McpServer Instance<br/>(wiremcp v1.0.0)"]
    
    subgraph "Tool Registration Components"
        ToolName["Tool Name<br/>(capture_packets, etc.)"]
        Description["Tool Description<br/>(Human-readable purpose)"]
        ZodSchema["Zod Parameter Schema<br/>(Type validation & defaults)"]
        Handler["Async Handler Function<br/>(Tool execution logic)"]
    end
    
    subgraph "Registration Method"
        ServerTool["server.tool()<br/>Method Call"]
    end
    
    Server --> ServerTool
    ToolName --> ServerTool
    Description --> ServerTool
    ZodSchema --> ServerTool
    Handler --> ServerTool
    
    ServerTool --> RegisteredTool["Registered Tool<br/>(Available to LLM clients)"]
```

Sources: [index.js:42-45](), [index.js:48-54](), [index.js:100-106]()

The `McpServer` instance is initialized with identifying metadata and serves as the container for all tool registrations. Each tool registration call follows the pattern `server.tool(name, description, schema, handler)` where the components provide different aspects of the tool's interface and behavior.

### Parameter Validation System

WireMCP uses Zod schemas to define and validate tool parameters before execution. The validation system ensures type safety, provides default values, and generates helpful descriptions for LLM clients.

```mermaid
graph LR
    subgraph "Parameter Definition"
        ZodString["z.string()"]
        ZodNumber["z.number()"]
        ZodRegex["z.string().regex()"]
        Optional[".optional()"]
        Default[".default(value)"]
        Describe[".describe(text)"]
    end
    
    subgraph "Common Schema Patterns"
        InterfaceParam["interface: z.string()<br/>.optional().default('en0')<br/>.describe('Network interface')"]
        DurationParam["duration: z.number()<br/>.optional().default(5)<br/>.describe('Capture duration')"]
        IpParam["ip: z.string()<br/>.regex(/ip_pattern/)<br/>.describe('IP address')"]
        PathParam["pcapPath: z.string()<br/>.describe('PCAP file path')"]
    end
    
    ZodString --> InterfaceParam
    ZodString --> PathParam
    ZodNumber --> DurationParam
    ZodRegex --> IpParam
    Optional --> InterfaceParam
    Optional --> DurationParam
    Default --> InterfaceParam
    Default --> DurationParam
    Describe --> InterfaceParam
    Describe --> DurationParam
    Describe --> IpParam
    Describe --> PathParam
```

Sources: [index.js:52-54](), [index.js:254](), [index.js:305](), [index.js:369]()

The validation system provides several key capabilities: type enforcement at runtime, automatic default value assignment, parameter documentation for LLM understanding, and regex pattern matching for specific formats like IP addresses.

## Tool Execution Lifecycle

The execution lifecycle for WireMCP tools follows a consistent pattern from parameter validation through response delivery, with comprehensive error handling and resource cleanup.

### Execution Flow

```mermaid
sequenceDiagram
    participant LLM as "LLM Client"
    participant MCP as "McpServer"
    participant Zod as "Zod Validator"
    participant Handler as "Tool Handler"
    participant TSK as "findTshark()"
    participant EXT as "External Services"
    participant FS as "File System"
    
    LLM->>MCP: "Tool call with parameters"
    MCP->>Zod: "Validate parameters"
    alt "Validation Success"
        Zod-->>MCP: "Validated args object"
        MCP->>Handler: "Execute handler(args)"
        Handler->>TSK: "Resolve tshark path"
        TSK-->>Handler: "tshark binary path"
        Handler->>FS: "Create temp files (if needed)"
        Handler->>EXT: "External API calls (if needed)"
        Handler->>FS: "Cleanup temp files"
        Handler-->>MCP: "Success response object"
        MCP-->>LLM: "Formatted tool response"
    else "Validation Error"
        Zod-->>MCP: "Validation error"
        MCP-->>LLM: "Parameter error response"
    else "Execution Error"
        Handler-->>MCP: "Error response with isError: true"
        MCP-->>LLM: "Error response"
    end
```

Sources: [index.js:55-96](), [index.js:17-39](), [index.js:92-95]()

### Response Format Standard

All WireMCP tools return responses in a consistent format that optimizes compatibility with MCP clients and LLM processing requirements.

| Response Component | Type | Purpose | Example |
|-------------------|------|---------|---------|
| `content` | Array | Container for response data | `[{type: 'text', text: 'data'}]` |
| `content[].type` | String | Content type identifier | `'text'` |
| `content[].text` | String | Actual response data | JSON or formatted text |
| `isError` | Boolean | Error indicator (optional) | `true` for error responses |

Sources: [index.js:86-91](), [index.js:127-132](), [index.js:239-241]()

## Tool Categories and Execution Patterns

WireMCP's seven tools follow different execution patterns based on their data sources and processing requirements.

### Live Traffic Analysis Tools

```mermaid
graph TB
    subgraph "Live Traffic Tools"
        CPT["capture_packets<br/>(Raw packet JSON)"]
        GSS["get_summary_stats<br/>(Protocol hierarchy)"]
        GCV["get_conversations<br/>(TCP/UDP flows)"]
        CHT["check_threats<br/>(URLhaus validation)"]
    end
    
    subgraph "Common Execution Pattern"
        TsharkCapture["tshark -i interface -w temp.pcap"]
        TempFile["temp_capture.pcap"]
        TsharkRead["tshark -r temp.pcap [options]"]
        Cleanup["fs.unlink(temp.pcap)"]
    end
    
    subgraph "Processing Variations"
        JsonProc["JSON packet data<br/>(-T json)"]
        StatsProc["Statistics output<br/>(-qz io,phs)"]
        ConvProc["Conversation data<br/>(-qz conv,tcp)"]
        ThreatProc["IP extraction +<br/>URLhaus API"]
    end
    
    CPT --> TsharkCapture
    GSS --> TsharkCapture
    GCV --> TsharkCapture
    CHT --> TsharkCapture
    
    TsharkCapture --> TempFile
    TempFile --> TsharkRead
    TsharkRead --> JsonProc
    TsharkRead --> StatsProc
    TsharkRead --> ConvProc
    TsharkRead --> ThreatProc
    TsharkRead --> Cleanup
```

Sources: [index.js:55-96](), [index.js:107-137](), [index.js:148-178](), [index.js:189-246]()

Live traffic tools follow a capture-analyze-cleanup pattern where temporary PCAP files are created during network capture, processed with specific tshark analysis commands, and automatically cleaned up after processing.

### Static Analysis Tools

```mermaid
graph TB
    subgraph "Static Analysis Tools"
        APC["analyze_pcap<br/>(Comprehensive analysis)"]
        EXT["extract_credentials<br/>(Auth data extraction)"]
    end
    
    subgraph "File Processing Pattern"
        FileAccess["fs.access(pcapPath)<br/>(Verify file exists)"]
        DirectRead["tshark -r pcapPath [options]<br/>(No temp files)"]
        Processing["Data extraction &<br/>formatting"]
    end
    
    subgraph "Analysis Types"
        CompAnalysis["IP/URL/Protocol extraction<br/>+ JSON packet data"]
        CredAnalysis["HTTP Basic Auth<br/>FTP credentials<br/>Telnet data<br/>Kerberos hashes"]
    end
    
    APC --> FileAccess
    EXT --> FileAccess
    FileAccess --> DirectRead
    DirectRead --> CompAnalysis
    DirectRead --> CredAnalysis
    CompAnalysis --> Processing
    CredAnalysis --> Processing
```

Sources: [index.js:307-361](), [index.js:371-508]()

Static analysis tools work directly with existing PCAP files, validating file accessibility before processing and avoiding temporary file creation since the source data already exists on disk.

### Threat Intelligence Integration

```mermaid
graph LR
    subgraph "Threat Intelligence Tools"
        CHT_TI["check_threats"]
        CIT["check_ip_threats"]
    end
    
    subgraph "URLhaus Integration"
        UrlhausAPI["URLhaus API<br/>https://urlhaus.abuse.ch/downloads/text/"]
        IPExtraction["IP regex extraction<br/>/\\b\\d{1,3}\\.\\d{1,3}\\.\\d{1,3}\\.\\d{1,3}\\b/"]
        ThreatCheck["includes() lookup<br/>against blacklist IPs"]
    end
    
    subgraph "Error Handling"
        APIFallback["Empty array fallback<br/>on API failure"]
        LoggedErrors["console.error() logging<br/>for debugging"]
    end
    
    CHT_TI --> UrlhausAPI
    CIT --> UrlhausAPI
    UrlhausAPI --> IPExtraction
    IPExtraction --> ThreatCheck
    UrlhausAPI --> APIFallback
    APIFallback --> LoggedErrors
```

Sources: [index.js:208-230](), [index.js:261-283](), [index.js:216-222](), [index.js:270-276]()

Threat intelligence tools integrate external API data with network analysis, implementing robust error handling to ensure tool functionality even when external services are unavailable.

## Error Handling and Debugging

WireMCP implements comprehensive error handling and debugging mechanisms across all tool execution paths.

### Error Handling Strategy

| Error Type | Detection Method | Response Strategy | Example |
|------------|------------------|-------------------|---------|
| Parameter Validation | Zod schema failure | Automatic MCP error response | Invalid IP format |
| File Access | `fs.access()` failure | Error response with message | PCAP file not found |
| Tshark Execution | `execAsync()` stderr/error | Error response with details | Interface not available |
| External API | HTTP request failure | Fallback with empty data + logging | URLhaus API timeout |
| JSON Processing | `JSON.parse()` failure | Error response with parsing details | Malformed tshark output |

Sources: [index.js:92-95](), [index.js:314](), [index.js:227-230](), [index.js:358-360]()

### Debugging and Logging

WireMCP redirects all logging to stderr to avoid interfering with MCP protocol communication while providing comprehensive debugging information.

```mermaid
graph TB
    subgraph "Logging Infrastructure"
        ConsoleRedirect["console.log = console.error<br/>(Line 14)"]
        StderrOutput["All debug output to stderr"]
    end
    
    subgraph "Debug Information Categories"
        PathResolution["Tshark path discovery<br/>Success/failure logging"]
        APIInteraction["URLhaus API responses<br/>Status codes & data samples"]
        FileOperations["Temp file creation/cleanup<br/>Success/failure tracking"]
        DataProcessing["Packet counts, trimming info<br/>Processing statistics"]
    end
    
    ConsoleRedirect --> StderrOutput
    PathResolution --> StderrOutput
    APIInteraction --> StderrOutput
    FileOperations --> StderrOutput
    DataProcessing --> StderrOutput
```

Sources: [index.js:13-14](), [index.js:20-21](), [index.js:214-226](), [index.js:60](), [index.js:84]()

The logging system provides detailed execution traces while maintaining MCP protocol compliance by ensuring all debug output goes to stderr rather than stdout, which is reserved for MCP communication.

---

# Page: Data Processing and Output Formatting

# Data Processing and Output Formatting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [index.js](index.js)

</details>



This page covers WireMCP's data processing pipeline and output formatting mechanisms. It details how raw network data is transformed into LLM-consumable formats, including JSON processing, data trimming, temporary file management, and standardized output structures. For information about tool registration and execution mechanics, see [4.2](#4.2). For details about MCP protocol compliance and server architecture, see [4.1](#4.1).

## Data Processing Pipeline Overview

WireMCP implements a multi-stage data processing pipeline that transforms raw network capture data into structured, LLM-optimized output formats. The pipeline handles various data sources including live traffic captures, static PCAP files, and external threat intelligence feeds.

### Core Processing Flow

```mermaid
flowchart TD
    subgraph "Data Sources"
        LIVE["Live Network Traffic"]
        PCAP["Static PCAP Files"] 
        URLHAUS["URLhaus API"]
    end
    
    subgraph "Capture Layer"
        TSHARK["tshark Execution"]
        TEMP["Temporary File Creation"]
    end
    
    subgraph "Processing Layer"
        JSON_PARSE["JSON.parse()"]
        DATA_EXTRACT["Data Extraction"]
        TRIM["JSON Trimming"]
        FORMAT["Output Formatting"]
    end
    
    subgraph "Output Layer"
        MCP_RESPONSE["MCP Response Structure"]
        CLEANUP["Temporary File Cleanup"]
    end
    
    LIVE --> TSHARK
    PCAP --> TSHARK
    TSHARK --> TEMP
    TEMP --> JSON_PARSE
    URLHAUS --> DATA_EXTRACT
    
    JSON_PARSE --> DATA_EXTRACT
    DATA_EXTRACT --> TRIM
    TRIM --> FORMAT
    FORMAT --> MCP_RESPONSE
    FORMAT --> CLEANUP
```

Sources: [index.js:55-96](), [index.js:307-361](), [index.js:189-247]()

## JSON Processing and Trimming

WireMCP implements sophisticated JSON processing to handle large network datasets while respecting LLM context limitations. The system applies a consistent 720,000 character limit across all tools that generate JSON output.

### Trimming Algorithm

The trimming mechanism uses a proportional reduction strategy to maintain data representativeness while fitting within size constraints:

```mermaid
flowchart LR
    subgraph "JSON Trimming Process"
        INPUT["Raw JSON Data"]
        CHECK{"Length > 720k chars?"}
        CALCULATE["Calculate trim factor"]
        SLICE["Array.slice()"]
        STRINGIFY["JSON.stringify()"]
        OUTPUT["Trimmed JSON"]
    end
    
    INPUT --> CHECK
    CHECK -->|"Yes"| CALCULATE
    CHECK -->|"No"| OUTPUT
    CALCULATE --> SLICE
    SLICE --> STRINGIFY
    STRINGIFY --> OUTPUT
```

The algorithm implementation follows this pattern:

| Operation | Code Location | Purpose |
|-----------|---------------|---------|
| Size Check | [index.js:74-76]() | Determine if trimming is needed |
| Trim Factor Calculation | [index.js:77]() | Proportional reduction ratio |
| Array Slicing | [index.js:78-79]() | Reduce packet count |
| Re-serialization | [index.js:80]() | Generate final JSON string |

Sources: [index.js:74-82](), [index.js:338-346]()

### Data Structure Preservation

The trimming process maintains the original JSON structure while reducing array length. This ensures that LLMs receive representative samples that preserve data patterns and relationships.

## Temporary File Management

WireMCP implements a robust temporary file management system for handling PCAP data during live captures. The system creates, processes, and cleans up temporary files systematically across all capture operations.

### File Lifecycle Management

```mermaid
sequenceDiagram
    participant Tool as "Tool Function"
    participant tshark as "tshark Process"
    participant FS as "File System"
    participant Cleanup as "Cleanup Handler"
    
    Tool->>FS: Create temp_capture.pcap
    Tool->>tshark: Execute capture command
    tshark->>FS: Write PCAP data
    tshark-->>Tool: Capture complete
    Tool->>tshark: Read PCAP as JSON
    tshark-->>Tool: JSON packet data
    Tool->>Cleanup: Schedule file deletion
    Cleanup->>FS: fs.unlink(tempPcap)
    FS-->>Cleanup: File deleted
```

### Cleanup Implementation

Each tool implements consistent cleanup patterns using the Node.js `fs.unlink()` method with error handling:

```javascript
// Pattern used across all capture tools
await fs.unlink(tempPcap).catch(err => 
  console.error(`Failed to delete ${tempPcap}: ${err.message}`)
);
```

| Tool | Temp File Usage | Cleanup Location |
|------|----------------|------------------|
| `capture_packets` | [index.js:59]() | [index.js:84]() |
| `get_summary_stats` | [index.js:111]() | [index.js:125]() |
| `get_conversations` | [index.js:152]() | [index.js:166]() |
| `check_threats` | [index.js:193]() | [index.js:237]() |

Sources: [index.js:84](), [index.js:125](), [index.js:166](), [index.js:237]()

## Output Formatting Strategies

WireMCP standardizes all tool outputs using the MCP protocol response format. Each tool returns a consistent structure regardless of the underlying data type or processing complexity.

### MCP Response Structure

```mermaid
classDiagram
    class MCPResponse {
        +content: Array~ContentItem~
        +isError?: boolean
    }
    
    class ContentItem {
        +type: "text"
        +text: string
    }
    
    class ErrorResponse {
        +content: Array~ContentItem~
        +isError: true
    }
    
    MCPResponse --> ContentItem
    MCPResponse <|-- ErrorResponse
```

### Tool-Specific Formatting Patterns

Different tools apply specialized formatting to optimize output for LLM consumption:

| Tool Category | Format Pattern | Example Location |
|---------------|----------------|------------------|
| Raw Packet Data | JSON + metadata prefix | [index.js:86-91]() |
| Statistics | Text summary format | [index.js:127-132]() |
| Threat Intelligence | Structured report | [index.js:232-241]() |
| Credential Extraction | Categorized listing | [index.js:481-503]() |

Sources: [index.js:86-91](), [index.js:127-132](), [index.js:232-241](), [index.js:481-503]()

## Data Extraction and Transformation

WireMCP implements sophisticated data extraction patterns that transform raw network data into structured, analyzable formats. Each tool category applies specific extraction logic optimized for its use case.

### IP Address Extraction

```mermaid
flowchart TD
    subgraph "IP Extraction Pipeline"
        RAW["Raw tshark Output"]
        SPLIT["Split by newlines/tabs"]
        FILTER["Filter empty values"]
        DEDUPE["Set deduplication"]
        VALIDATE["IP format validation"]
        RESULT["Unique IP Array"]
    end
    
    RAW --> SPLIT
    SPLIT --> FILTER
    FILTER --> DEDUPE
    DEDUPE --> VALIDATE
    VALIDATE --> RESULT
```

The implementation uses functional programming patterns for robust data transformation:

```javascript
// IP extraction pattern from check_threats tool
const ips = [...new Set(stdout.split('\n')
  .flatMap(line => line.split('\t'))
  .filter(ip => ip && ip !== 'unknown'))];
```

Sources: [index.js:205](), [index.js:324-327]()

### Credential Processing

The `extract_credentials` tool implements multi-protocol credential extraction with specialized parsing for different authentication mechanisms:

| Protocol | Extraction Method | Processing Logic |
|----------|------------------|------------------|
| HTTP Basic Auth | Base64 decoding | [index.js:409-414]() |
| FTP | Command sequence tracking | [index.js:417-425]() |
| Telnet | Pattern matching | [index.js:428-444]() |
| Kerberos | Hash formatting | [index.js:447-477]() |

Sources: [index.js:409-477]()

## Error Handling and Validation

WireMCP implements comprehensive error handling throughout the data processing pipeline, ensuring robust operation and informative error reporting.

### Error Response Pattern

```mermaid
flowchart LR
    subgraph "Error Handling Flow"
        OPERATION["Tool Operation"]
        TRYCATCH["try-catch Block"]
        LOG["console.error()"]
        FORMAT["Error Response Format"]
        RETURN["Return to MCP"]
    end
    
    OPERATION --> TRYCATCH
    TRYCATCH --> LOG
    LOG --> FORMAT
    FORMAT --> RETURN
```

All tools follow a consistent error handling pattern:

```javascript
// Standard error handling pattern
try {
  // Tool processing logic
} catch (error) {
  console.error(`Error in ${toolName}: ${error.message}`);
  return { 
    content: [{ type: 'text', text: `Error: ${error.message}` }], 
    isError: true 
  };
}
```

### Validation Integration

Input validation using Zod schemas occurs before data processing, ensuring that malformed inputs are caught early in the pipeline. The validation results integrate seamlessly with the error handling system.

Sources: [index.js:92-95](), [index.js:134-136](), [index.js:242-245](), [index.js:357-360]()

## Memory Management Considerations

WireMCP implements several memory management strategies to handle large network datasets efficiently:

### Buffer Management

- **Streaming Processing**: Large PCAP files are processed in streams rather than loaded entirely into memory
- **Immediate Cleanup**: Temporary files are deleted immediately after processing
- **JSON Trimming**: Large datasets are reduced before JSON serialization to prevent memory exhaustion

### Performance Optimization

The system balances memory usage with processing speed through strategic data handling:

```mermaid
graph LR
    subgraph "Memory Optimization Strategies"
        STREAM["Stream Processing"]
        TRIM["Data Trimming"]
        CLEANUP["Immediate Cleanup"]
        LIMIT["Size Limiting"]
    end
    
    STREAM --> TRIM
    TRIM --> CLEANUP
    CLEANUP --> LIMIT
```

Sources: [index.js:74-82](), [index.js:84](), [index.js:338-346]()

---

# Page: Setup and Development

# Setup and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [package.json](package.json)

</details>



This document provides a comprehensive guide for setting up WireMCP for both development and deployment environments. It covers the complete workflow from initial installation through development environment configuration and project understanding.

For detailed installation steps and dependency management, see [Installation and Dependencies](#5.1). For advanced development environment configuration and project structure details, see [Development Environment](#5.2).

## Prerequisites Overview

WireMCP requires a specific technology stack to function properly. The system depends on both Node.js runtime environment and Wireshark's `tshark` binary for network analysis capabilities.

| Component | Requirement | Purpose |
|-----------|-------------|---------|
| Operating System | Mac/Windows/Linux | Cross-platform support |
| Node.js | v16+ recommended | JavaScript runtime for MCP server |
| npm | Latest version | Package management |
| Wireshark | Latest stable | Provides `tshark` binary |
| tshark | Accessible in PATH | Core network analysis engine |

**System Architecture and Dependencies**

```mermaid
graph TB
    subgraph "Development Environment"
        DEV_MACHINE["Development Machine"]
        NODE_RUNTIME["Node.js Runtime v16+"]
        NPM_CLI["npm CLI"]
        WIRESHARK_INSTALL["Wireshark Installation"]
    end
    
    subgraph "WireMCP Project Structure"
        PACKAGE_JSON["package.json"]
        INDEX_JS["index.js"]
        GITIGNORE[".gitignore"]
        README_MD["README.md"]
    end
    
    subgraph "Runtime Dependencies"
        MCP_SDK["@modelcontextprotocol/sdk"]
        AXIOS["axios"]
        CHILD_PROCESS["child_process"]
        WHICH["which"]
        ZOD["zod"]
        UTIL["util"]
    end
    
    subgraph "External Binaries"
        TSHARK_BINARY["tshark binary"]
        SYSTEM_PATH["System PATH"]
        FALLBACK_PATHS["Fallback Locations"]
    end
    
    DEV_MACHINE --> NODE_RUNTIME
    DEV_MACHINE --> WIRESHARK_INSTALL
    NODE_RUNTIME --> NPM_CLI
    
    NPM_CLI --> PACKAGE_JSON
    PACKAGE_JSON --> MCP_SDK
    PACKAGE_JSON --> AXIOS
    PACKAGE_JSON --> CHILD_PROCESS
    PACKAGE_JSON --> WHICH
    PACKAGE_JSON --> ZOD
    PACKAGE_JSON --> UTIL
    
    INDEX_JS --> MCP_SDK
    INDEX_JS --> TSHARK_BINARY
    
    WHICH --> SYSTEM_PATH
    WHICH --> FALLBACK_PATHS
    WIRESHARK_INSTALL --> TSHARK_BINARY
    TSHARK_BINARY --> SYSTEM_PATH
```

Sources: [package.json:1-19](), [README.md:28-32]()

## Quick Start Guide

The basic setup process involves cloning the repository, installing dependencies, and running the MCP server. WireMCP automatically handles `tshark` binary discovery and provides fallback mechanisms for common installation locations.

**Setup Process Flow**

```mermaid
sequenceDiagram
    participant DEV as "Developer"
    participant GIT as "Git Repository"
    participant NPM as "npm Package Manager"
    participant WIREMCP as "WireMCP Server"
    participant TSHARK as "tshark Binary"
    participant MCP_CLIENT as "MCP Client"
    
    DEV->>GIT: "git clone https://github.com/0xkoda/WireMCP.git"
    GIT-->>DEV: "Repository cloned to ./WireMCP"
    
    DEV->>DEV: "cd WireMCP"
    DEV->>NPM: "npm install"
    NPM->>NPM: "Read package.json dependencies"
    NPM-->>DEV: "Dependencies installed to node_modules/"
    
    DEV->>WIREMCP: "node index.js"
    WIREMCP->>TSHARK: "Discover tshark binary location"
    TSHARK-->>WIREMCP: "Binary path resolved"
    WIREMCP-->>DEV: "MCP server listening on stdio"
    
    MCP_CLIENT->>WIREMCP: "MCP protocol connection"
    WIREMCP-->>MCP_CLIENT: "Tools and prompts available"
```

Sources: [README.md:35-49](), [package.json:11-18]()

## Development Workflow

WireMCP follows a standard Node.js development pattern with MCP protocol integration. The development workflow centers around the main entry point and dependency management through npm.

### Core Development Commands

| Command | Purpose | Configuration |
|---------|---------|---------------|
| `npm install` | Install dependencies | Reads [package.json:11-18]() |
| `node index.js` | Start MCP server | Main entry point [package.json:5]() |
| `git status` | Check development changes | Respects [.gitignore:1-55]() |

### File Exclusion Strategy

WireMCP uses a comprehensive `.gitignore` configuration to exclude sensitive and temporary files from version control:

- **Network Data**: PCAP files (`*.pcap`, `*.pcapng`) and capture directories are excluded
- **Dependencies**: `node_modules/` and package lock files
- **Temporary Files**: Logs, temporary directories, and system files
- **Environment Data**: `.env` files and local configuration

Sources: [.gitignore:1-55](), [package.json:6-8]()

## Project Structure and Entry Points

WireMCP's architecture centers around a single main entry point that orchestrates MCP server functionality, tool registration, and external binary integration.

**Core Project Components**

```mermaid
graph LR
    subgraph "Entry Point"
        INDEX_JS["index.js<br/>Main MCP Server"]
    end
    
    subgraph "Configuration Files"
        PACKAGE_JSON["package.json<br/>Dependencies & Metadata"]
        GITIGNORE[".gitignore<br/>File Exclusions"]
        README_MD["README.md<br/>Setup Instructions"]
    end
    
    subgraph "Runtime Dependencies"
        MCP_SDK_DEP["@modelcontextprotocol/sdk<br/>MCP Protocol Implementation"]
        AXIOS_DEP["axios<br/>HTTP Client for Threat Intel"]
        WHICH_DEP["which<br/>Binary Path Resolution"]
        ZOD_DEP["zod<br/>Schema Validation"]
    end
    
    subgraph "External Integration"
        TSHARK_RESOLUTION["tshark Path Discovery"]
        URLHAUS_API["URLhaus Threat API"]
        SYSTEM_INTERFACES["Network Interfaces"]
    end
    
    INDEX_JS --> MCP_SDK_DEP
    INDEX_JS --> AXIOS_DEP
    INDEX_JS --> WHICH_DEP
    INDEX_JS --> ZOD_DEP
    
    PACKAGE_JSON --> MCP_SDK_DEP
    PACKAGE_JSON --> AXIOS_DEP
    PACKAGE_JSON --> WHICH_DEP
    PACKAGE_JSON --> ZOD_DEP
    
    INDEX_JS --> TSHARK_RESOLUTION
    AXIOS_DEP --> URLHAUS_API
    TSHARK_RESOLUTION --> SYSTEM_INTERFACES
```

Sources: [package.json:1-19](), [README.md:1-128]()

## Configuration and Environment Setup

WireMCP supports multiple deployment configurations through MCP client integration. The server operates as a command-line process that communicates via stdio transport with MCP-compliant clients.

### MCP Client Configuration

Different MCP clients require specific configuration formats. The server command remains consistent across clients:

**Command**: `node /path/to/WireMCP/index.js`

### Environment Considerations

| Aspect | Requirement | Notes |
|--------|-------------|-------|
| `tshark` PATH | Auto-discovery | Fallback to common locations |
| Network Permissions | Elevated for live capture | Required for interface access |
| File System Access | Read/write for PCAP files | Temporary file management |
| Internet Access | URLhaus API calls | Optional threat intelligence |

### Binary Discovery Process

WireMCP implements robust `tshark` binary discovery using the `which` package with fallback locations:

1. System PATH search via `which tshark`
2. Common installation paths (e.g., `/Applications/Wireshark.app/Contents/MacOS/tshark` on macOS)
3. Error handling for missing installations

Sources: [README.md:50-78](), [package.json:16]()

## Development Best Practices

### File Management
- PCAP files are automatically excluded from version control
- Temporary files are cleaned up after analysis
- Log files are ignored to prevent repository bloat

### Dependency Management
- Pin specific versions for stability
- Use `npm install` for clean dependency installation
- Monitor for security updates in network-related packages

### Testing Considerations
- Live network capture requires appropriate permissions
- PCAP file analysis can be tested with sample files
- Threat intelligence features require internet connectivity

Sources: [.gitignore:16-19](), [package.json:11-18]()

---

# Page: Installation and Dependencies

# Installation and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package.json](package.json)

</details>



This document provides a comprehensive guide for installing WireMCP and setting up all required dependencies. It covers Node.js package dependencies, system prerequisites, and platform-specific installation procedures.

For information about system requirements and compatibility, see [System Requirements](#1.2). For setting up a development environment after installation, see [Development Environment](#5.2). For details about external service integrations, see [External Dependencies](#2.3).

## System Prerequisites

WireMCP requires several system-level components to function properly. The core requirement is the Wireshark ecosystem, specifically the `tshark` command-line tool that powers all network analysis capabilities.

### Required Components

| Component | Version | Purpose |
|-----------|---------|---------|
| **Wireshark/tshark** | Latest stable | Network packet capture and analysis |
| **Node.js** | v16+ | JavaScript runtime environment |
| **npm** | Bundled with Node.js | Package dependency management |

### Operating System Support

WireMCP supports cross-platform deployment with automatic `tshark` path resolution:

- **macOS**: Supports standard Homebrew and official Wireshark.app installations
- **Linux**: Compatible with package manager installations (apt, yum, pacman)
- **Windows**: Works with official Wireshark installer

## Dependency Resolution Architecture

The system employs a robust dependency discovery mechanism that handles various installation scenarios:

```mermaid
graph TD
    START["WireMCP Startup"] --> PATH_CHECK["Check PATH for tshark"]
    PATH_CHECK --> |"Found"| TSHARK_READY["tshark Available"]
    PATH_CHECK --> |"Not Found"| FALLBACK["Fallback Path Resolution"]
    
    FALLBACK --> MACOS_CHECK["/Applications/Wireshark.app/Contents/MacOS/tshark"]
    FALLBACK --> LINUX_CHECK["/usr/bin/tshark"]
    FALLBACK --> WINDOWS_CHECK["C:/Program Files/Wireshark/tshark.exe"]
    
    MACOS_CHECK --> |"Found"| TSHARK_READY
    LINUX_CHECK --> |"Found"| TSHARK_READY
    WINDOWS_CHECK --> |"Found"| TSHARK_READY
    
    MACOS_CHECK --> |"Not Found"| ERROR["Installation Error"]
    LINUX_CHECK --> |"Not Found"| ERROR
    WINDOWS_CHECK --> |"Not Found"| ERROR
    
    TSHARK_READY --> WIREMCP_START["WireMCP Server Ready"]
```

**tshark Path Resolution Flow**

Sources: [README.md:51]()

## Node.js Dependencies

WireMCP's functionality is built on a carefully selected set of Node.js packages, each serving specific roles in the network analysis pipeline:

```mermaid
graph TB
    subgraph "Core MCP Framework"
        MCP_SDK["@modelcontextprotocol/sdk:^1.8.0"]
    end
    
    subgraph "Data Processing & Validation"
        ZOD["zod:^3.24.2"]
        UTIL["util:^0.12.5"]
    end
    
    subgraph "External Communications"
        AXIOS["axios:^1.8.4"]
    end
    
    subgraph "System Integration"
        WHICH["which:^5.0.0"] 
        CHILD_PROCESS["child_process:^1.0.2"]
    end
    
    subgraph "WireMCP Application"
        INDEX_JS["index.js"]
        TOOLS["Network Analysis Tools"]
        THREAT_INTEL["Threat Intelligence"]
    end
    
    MCP_SDK --> INDEX_JS
    ZOD --> TOOLS
    UTIL --> INDEX_JS
    AXIOS --> THREAT_INTEL
    WHICH --> INDEX_JS
    CHILD_PROCESS --> TOOLS
    
    INDEX_JS --> TOOLS
    INDEX_JS --> THREAT_INTEL
```

**Node.js Dependency Graph**

### Package Specifications

| Package | Version | Role | Usage Context |
|---------|---------|------|---------------|
| `@modelcontextprotocol/sdk` | ^1.8.0 | MCP server implementation | Core protocol handling and client communication |
| `zod` | ^3.24.2 | Schema validation | Input parameter validation for all tools |
| `axios` | ^1.8.4 | HTTP client | URLhaus API calls and threat intelligence |
| `which` | ^5.0.0 | Executable location | `tshark` binary discovery across platforms |
| `child_process` | ^1.0.2 | Process execution | `tshark` command execution and output capture |
| `util` | ^0.12.5 | Core utilities | Promise-based process execution |

Sources: [package.json:11-18]()

## Installation Process

### Step 1: Repository Setup

Clone the WireMCP repository and navigate to the project directory:

```bash
git clone https://github.com/0xkoda/WireMCP.git
cd WireMCP
```

### Step 2: Dependency Installation

Install all Node.js dependencies using npm:

```bash
npm install
```

This command processes [package.json:11-18]() and installs all required packages with their specified version constraints.

### Step 3: System Verification

Verify that `tshark` is accessible by running the server:

```bash
node index.js
```

The server will perform automatic `tshark` discovery and report any configuration issues.

Sources: [README.md:35-49]()

## Platform-Specific Considerations

### macOS Installation

**Homebrew Method (Recommended):**
```bash
brew install wireshark
```

**Official Installer Method:**
1. Download from https://www.wireshark.org/download.html
2. Install Wireshark.app to `/Applications/`
3. WireMCP automatically detects the installation at `/Applications/Wireshark.app/Contents/MacOS/tshark`

### Linux Installation

**Ubuntu/Debian:**
```bash
sudo apt update
sudo apt install tshark
```

**Red Hat/CentOS:**
```bash
sudo yum install wireshark-cli
```

**Arch Linux:**
```bash
sudo pacman -S wireshark-cli
```

### Windows Installation

1. Download the official Wireshark installer
2. Run installer with administrator privileges
3. Ensure `tshark.exe` is added to system PATH, or WireMCP will detect it at `C:\Program Files\Wireshark\tshark.exe`

Sources: [README.md:28-31](), [README.md:51]()

## Verification and Troubleshooting

### Installation Verification

After installation, verify the setup by testing core functionality:

1. **tshark Access Test:**
   ```bash
   tshark --version
   ```

2. **WireMCP Server Test:**
   ```bash
   node index.js
   ```
   Server should start without errors and display MCP server initialization.

3. **Dependency Verification:**
   ```bash
   npm list --depth=0
   ```

### Common Issues

| Issue | Symptoms | Resolution |
|-------|----------|------------|
| **tshark not found** | "tshark command not found" error | Add Wireshark to PATH or verify installation |
| **Permission denied** | tshark execution fails | Run with appropriate privileges or configure capture permissions |
| **Node.js version** | Package compatibility errors | Upgrade to Node.js v16 or higher |
| **Network interface access** | Capture tools fail | Ensure proper network interface permissions |

### Permission Configuration (Linux)

For non-root packet capture on Linux:

```bash
sudo setcap cap_net_raw,cap_net_admin=eip /usr/bin/tshark
```

This grants the necessary capabilities for network interface access without requiring root privileges.

Sources: [README.md:51](), [package.json:1-19]()

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [package.json](package.json)

</details>



This section covers setting up and understanding the development environment for WireMCP, including project structure, development workflows, and tooling configurations. This guide assumes you have already completed the installation steps covered in [Installation and Dependencies](#5.1).

For deployment and production setup considerations, see [Setup and Development](#5).

## Project Structure Overview

WireMCP follows a straightforward Node.js project structure designed for MCP server development. The project is organized as a single-file server implementation with clear separation of concerns for network analysis tools.

### Directory Structure

```mermaid
graph TD
    ROOT["wiremcp/"]
    ROOT --> PKG["package.json"]
    ROOT --> MAIN["index.js"]
    ROOT --> GIT[".gitignore"]
    ROOT --> README["README.md"]
    
    ROOT --> EXCLUDED["Excluded Files"]
    EXCLUDED --> NODE["node_modules/"]
    EXCLUDED --> LOGS["logs/"]
    EXCLUDED --> PCAP["*.pcap files"]
    EXCLUDED --> ENV[".env files"]
    EXCLUDED --> TEMP["tmp/, temp/"]
    EXCLUDED --> BUILD["dist/, build/"]
    
    style MAIN fill:#e1f5fe
    style PKG fill:#fff3e0
    style EXCLUDED fill:#ffebee
```

**Project Structure Analysis**
The WireMCP project uses a minimalist structure focused on the core MCP server implementation. All network analysis logic is contained within the main server file, with external dependencies managed through npm.

Sources: [.gitignore:1-55](), [package.json:1-19]()

### Core Development Files

| File | Purpose | Development Role |
|------|---------|------------------|
| `index.js` | Main MCP server implementation | Primary development file containing all tools and server logic |
| `package.json` | Node.js project configuration | Dependency management and project metadata |
| `.gitignore` | Version control exclusions | Defines development artifacts to exclude from repository |

Sources: [package.json:5](), [.gitignore:1-55]()

## Development Environment Configuration

### Node.js Environment Setup

WireMCP requires a Node.js development environment with specific dependencies for MCP protocol implementation and network analysis capabilities.

```mermaid
graph LR
    subgraph "Development Dependencies"
        SDK["@modelcontextprotocol/sdk"]
        HTTP["axios"]
        PROC["child_process"]
        UTIL["util"]
        PATH["which"]
        VALID["zod"]
    end
    
    subgraph "Runtime Environment"
        NODE["Node.js Runtime"]
        NPM["npm Package Manager"]
        ENTRY["index.js Entry Point"]
    end
    
    subgraph "Development Tools"
        GIT["Git Version Control"]
        EDITOR["Code Editor/IDE"]
        DEBUGGER["Node.js Debugger"]
    end
    
    NODE --> SDK
    NODE --> HTTP
    NODE --> PROC
    NODE --> UTIL
    NODE --> PATH
    NODE --> VALID
    
    NPM --> SDK
    NPM --> HTTP
    NPM --> VALID
    
    ENTRY --> SDK
    ENTRY --> HTTP
    ENTRY --> PROC
    ENTRY --> UTIL
    ENTRY --> PATH
    ENTRY --> VALID
```

**Dependency Analysis**
The development environment centers around the MCP SDK for protocol implementation, with additional dependencies for HTTP requests (`axios`), system process management (`child_process`), path resolution (`which`), and data validation (`zod`).

Sources: [package.json:11-18]()

### Environment Variables and Configuration

WireMCP supports environment-based configuration for development and deployment flexibility. The `.gitignore` configuration excludes sensitive environment files from version control.

```mermaid
graph TD
    subgraph "Environment Configuration"
        ENV_BASE[".env"]
        ENV_LOCAL[".env.local"]
        ENV_SPECIFIC[".env.*.local"]
    end
    
    subgraph "Development Artifacts"
        PCAP_FILES["*.pcap, *.pcapng"]
        CAPTURE_DIR["captures/"]
        LOG_FILES["*.log"]
        TEMP_FILES["tmp/, temp/"]
    end
    
    subgraph "Build Artifacts"
        NODE_MODULES["node_modules/"]
        LOCK_FILES["package-lock.json, yarn.lock"]
        BUILD_OUTPUT["dist/, build/, out/"]
        COVERAGE["coverage/"]
    end
    
    ENV_BASE -.->|"Excluded from VCS"| GIT_IGNORE[".gitignore"]
    ENV_LOCAL -.->|"Excluded from VCS"| GIT_IGNORE
    ENV_SPECIFIC -.->|"Excluded from VCS"| GIT_IGNORE
    
    PCAP_FILES -.->|"Excluded from VCS"| GIT_IGNORE
    CAPTURE_DIR -.->|"Excluded from VCS"| GIT_IGNORE
    LOG_FILES -.->|"Excluded from VCS"| GIT_IGNORE
    
    style GIT_IGNORE fill:#ffebee
```

**Environment Configuration Strategy**
The development environment excludes sensitive files like PCAP captures and environment variables from version control, ensuring security and preventing large binary files from entering the repository.

Sources: [.gitignore:11-19](), [.gitignore:37-42](), [.gitignore:52-54]()

## Development Workflow

### Core Development Loop

The WireMCP development workflow centers around the single `index.js` file containing the complete MCP server implementation. This design simplifies development while maintaining clear separation between network analysis tools.

```mermaid
sequenceDiagram
    participant DEV as "Developer"
    participant FILE as "index.js"
    participant NODE as "Node.js Runtime"
    participant TSHARK as "tshark Binary"
    participant MCP as "MCP Client"
    
    Note over DEV,MCP: Development Workflow
    DEV->>FILE: "Modify tool implementation"
    DEV->>NODE: "node index.js"
    NODE->>FILE: "Load and validate syntax"
    NODE->>TSHARK: "Verify tshark availability"
    NODE->>MCP: "Start MCP server transport"
    
    Note over DEV,MCP: Testing Loop
    MCP->>NODE: "Send tool request"
    NODE->>FILE: "Execute tool function"
    FILE->>TSHARK: "Execute network analysis"
    TSHARK-->>FILE: "Return analysis data"
    FILE-->>NODE: "Format and validate output"
    NODE-->>MCP: "Return structured response"
    
    Note over DEV,MCP: Debug and Iterate
    DEV->>FILE: "Add logging or modify logic"
    DEV->>NODE: "Restart server process"
```

**Development Process Analysis**
The development workflow is streamlined around the single-file architecture, with rapid iteration cycles enabled by Node.js's quick startup time and the MCP protocol's real-time communication.

Sources: [package.json:5]()

### Testing and Validation

Currently, WireMCP uses a minimal testing setup with placeholder test scripts. The development process relies on manual testing through MCP client interactions and tshark validation.

| Development Task | Current Implementation | Files Involved |
|------------------|----------------------|----------------|
| Unit Testing | Placeholder script in package.json | [package.json:6-8]() |
| Integration Testing | Manual MCP client testing | `index.js` |
| Network Tool Validation | Live tshark execution testing | `index.js`, system tshark |
| Output Validation | Zod schema validation at runtime | `index.js` (zod imports) |

Sources: [package.json:6-8](), [package.json:17]()

### File Management and Exclusions

The development environment carefully manages temporary files and sensitive data to maintain security and repository cleanliness.

```mermaid
graph LR
    subgraph "Source Files (Tracked)"
        MAIN["index.js"]
        CONFIG["package.json"]
        DOCS["README.md"]
        GIT_CONFIG[".gitignore"]
    end
    
    subgraph "Development Artifacts (Excluded)"
        DEPS["node_modules/"]
        LOCKS["*.lock files"]
        LOGS["logs/, *.log"]
    end
    
    subgraph "Network Data (Excluded)"
        PCAP["*.pcap, *.pcapng"]
        CAPTURES["captures/"]
        TEMP_NET["tmp/ network files"]
    end
    
    subgraph "Environment (Excluded)"
        ENV_FILES[".env*"]
        IDE_FILES[".vscode/, .idea/"]
        OS_FILES[".DS_Store, Thumbs.db"]
    end
    
    style MAIN fill:#e1f5fe
    style PCAP fill:#ffebee
    style ENV_FILES fill:#fff3e0
```

**File Management Strategy**
The `.gitignore` configuration ensures that sensitive network data, environment configurations, and development artifacts remain local to the development environment while maintaining a clean repository structure.

Sources: [.gitignore:1-10](), [.gitignore:16-19](), [.gitignore:30-35](), [.gitignore:44-50]()

## Development Tools and IDE Setup

### Recommended Development Environment

WireMCP development works well with standard Node.js development tools and IDEs that provide JavaScript/Node.js support.

| Tool Category | Recommendations | Configuration Notes |
|---------------|----------------|-------------------|
| Code Editors | VS Code, WebStorm, Vim | `.vscode/` and `.idea/` excluded from VCS |
| Debugging | Node.js built-in debugger | Direct integration with `index.js` |
| Network Testing | Wireshark GUI | For validating tshark output |
| MCP Testing | MCP-compatible LLM clients | Claude Desktop, custom MCP clients |

### Development Dependencies Management

The project uses npm for dependency management with a focused set of production dependencies. Development dependencies are minimal, relying on Node.js built-in tooling.

```mermaid
graph TD
    subgraph "Production Dependencies"
        MCP_SDK["@modelcontextprotocol/sdk@^1.8.0"]
        AXIOS["axios@^1.8.4"]
        CHILD_PROC["child_process@^1.0.2"]
        UTIL["util@^0.12.5"]
        WHICH["which@^5.0.0"]
        ZOD["zod@^3.24.2"]
    end
    
    subgraph "Development Tools (Built-in)"
        NODE_DEBUG["Node.js Debugger"]
        NPM_SCRIPTS["npm Scripts"]
        CONSOLE_LOG["console.log Debugging"]
    end
    
    subgraph "External Tools (Required)"
        TSHARK_BIN["tshark Binary"]
        WIRESHARK["Wireshark (optional)"]
        GIT["Git VCS"]
    end
    
    MCP_SDK --> NODE_DEBUG
    AXIOS --> NODE_DEBUG
    ZOD --> NODE_DEBUG
    
    style MCP_SDK fill:#e1f5fe
    style TSHARK_BIN fill:#e8f5e8
```

**Dependency Strategy**
WireMCP maintains a minimal dependency footprint with carefully selected packages for core functionality, avoiding development-time dependencies in favor of Node.js built-in tooling.

Sources: [package.json:11-18]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [index.js](index.js)

</details>



This document provides a complete technical reference for all WireMCP tools, including parameter specifications, validation schemas, output formats, and error handling mechanisms. It covers the seven network analysis tools exposed through the Model Context Protocol (MCP) interface and their corresponding prompts.

For implementation details about server architecture and tool registration, see [Implementation Guide](#4). For setup and development information, see [Setup and Development](#5).

## Tool Registry Overview

WireMCP exposes seven network analysis tools through the MCP server interface, each designed for specific network analysis use cases. The tools are categorized into three functional groups: live traffic analysis, static PCAP analysis, and threat intelligence.

### Tool Registration Architecture

```mermaid
graph TB
    subgraph "MCP Server Registration"
        SERVER["McpServer"]
        TRANSPORT["StdioServerTransport"]
    end
    
    subgraph "Tool Registration System"
        TOOL_REG["server.tool()"]
        PROMPT_REG["server.prompt()"]
        ZOD_SCHEMA["Zod Schema Validation"]
    end
    
    subgraph "Live Traffic Tools"
        CAPTURE["capture_packets"]
        SUMMARY["get_summary_stats"] 
        CONV["get_conversations"]
        THREATS["check_threats"]
    end
    
    subgraph "Static Analysis Tools"
        ANALYZE["analyze_pcap"]
        EXTRACT["extract_credentials"]
    end
    
    subgraph "Threat Intelligence Tools"
        IP_THREATS["check_ip_threats"]
    end
    
    subgraph "Core Processing"
        TSHARK_FINDER["findTshark()"]
        EXEC_ASYNC["execAsync()"]
        FS_ACCESS["fs.access()"]
        AXIOS_GET["axios.get()"]
    end
    
    SERVER --> TOOL_REG
    SERVER --> PROMPT_REG
    TOOL_REG --> ZOD_SCHEMA
    
    TOOL_REG --> CAPTURE
    TOOL_REG --> SUMMARY
    TOOL_REG --> CONV
    TOOL_REG --> THREATS
    TOOL_REG --> ANALYZE
    TOOL_REG --> EXTRACT
    TOOL_REG --> IP_THREATS
    
    CAPTURE --> TSHARK_FINDER
    SUMMARY --> TSHARK_FINDER
    CONV --> TSHARK_FINDER
    THREATS --> TSHARK_FINDER
    ANALYZE --> TSHARK_FINDER
    EXTRACT --> TSHARK_FINDER
    
    THREATS --> AXIOS_GET
    IP_THREATS --> AXIOS_GET
    
    ANALYZE --> FS_ACCESS
    EXTRACT --> FS_ACCESS
    
    TSHARK_FINDER --> EXEC_ASYNC
```

**Sources:** [index.js:42-45](), [index.js:48-97](), [index.js:100-138](), [index.js:141-179](), [index.js:182-247](), [index.js:250-298](), [index.js:301-362](), [index.js:365-509]()

### Tool Parameter Validation System

WireMCP uses Zod schemas for runtime parameter validation. Each tool defines its parameter schema using Zod types with descriptions for MCP client introspection.

```mermaid
graph LR
    subgraph "Parameter Types"
        INTERFACE["interface: z.string().optional().default('en0')"]
        DURATION["duration: z.number().optional().default(5)"]
        IP_ADDR["ip: z.string().regex(IP_REGEX)"]
        PCAP_PATH["pcapPath: z.string()"]
    end
    
    subgraph "Validation Flow"
        MCP_INPUT["MCP Tool Call"]
        ZOD_VALIDATE["Zod Schema Validation"]
        TOOL_EXEC["Tool Execution"]
        ERROR_HANDLE["Error Response"]
    end
    
    MCP_INPUT --> ZOD_VALIDATE
    ZOD_VALIDATE --> TOOL_EXEC
    ZOD_VALIDATE --> ERROR_HANDLE
    
    INTERFACE --> ZOD_VALIDATE
    DURATION --> ZOD_VALIDATE
    IP_ADDR --> ZOD_VALIDATE
    PCAP_PATH --> ZOD_VALIDATE
```

**Sources:** [index.js:52-54](), [index.js:104-106](), [index.js:254](), [index.js:305]()

## Tool Specifications

### Live Traffic Analysis Tools

#### capture_packets
Captures live network traffic and returns raw packet data in JSON format for LLM analysis.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `interface` | `string` (optional) | `'en0'` | Network interface to capture from |
| `duration` | `number` (optional) | `5` | Capture duration in seconds |

**tshark Command Pattern:**
- Capture: `tshark -i ${interface} -w ${tempPcap} -a duration:${duration}`
- Export: `tshark -r "${tempPcap}" -T json -e frame.number -e ip.src -e ip.dst -e tcp.srcport -e tcp.dstport -e tcp.flags -e frame.time -e http.request.method -e http.response.code`

**Sources:** [index.js:48-97]()

#### get_summary_stats
Provides protocol hierarchy statistics from live traffic capture.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `interface` | `string` (optional) | `'en0'` | Network interface to capture from |
| `duration` | `number` (optional) | `5` | Capture duration in seconds |

**tshark Command Pattern:**
- Analysis: `tshark -r "${tempPcap}" -qz io,phs`

**Sources:** [index.js:100-138]()

#### get_conversations
Delivers TCP/UDP conversation statistics from live traffic.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `interface` | `string` (optional) | `'en0'` | Network interface to capture from |
| `duration` | `number` (optional) | `5` | Capture duration in seconds |

**tshark Command Pattern:**
- Analysis: `tshark -r "${tempPcap}" -qz conv,tcp`

**Sources:** [index.js:141-179]()

#### check_threats
Captures live traffic and checks extracted IPs against URLhaus blacklist.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `interface` | `string` (optional) | `'en0'` | Network interface to capture from |
| `duration` | `number` (optional) | `5` | Capture duration in seconds |

**API Integration:**
- URLhaus API: `https://urlhaus.abuse.ch/downloads/text/`
- IP Extraction: `tshark -r "${tempPcap}" -T fields -e ip.src -e ip.dst`

**Sources:** [index.js:182-247]()

### Static Analysis Tools

#### analyze_pcap
Analyzes existing PCAP files and provides comprehensive packet data in JSON format.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `pcapPath` | `string` (required) | - | Path to the PCAP file to analyze |

**tshark Command Pattern:**
- Analysis: `tshark -r "${pcapPath}" -T json -e frame.number -e ip.src -e ip.dst -e tcp.srcport -e tcp.dstport -e udp.srcport -e udp.dstport -e http.host -e http.request.uri -e frame.protocols`

**Sources:** [index.js:301-362]()

#### extract_credentials
Scans PCAP files for potential credentials from various protocols.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `pcapPath` | `string` (required) | - | Path to the PCAP file to analyze |

**Credential Extraction Patterns:**
- HTTP Basic Auth: `http.authbasic` field with Base64 decoding
- FTP: `ftp.request.command` and `ftp.request.arg` fields
- Telnet: `telnet.data` field pattern matching
- Kerberos: `kerberos.CNameString`, `kerberos.realm`, `kerberos.cipher` fields

**Sources:** [index.js:365-509]()

### Threat Intelligence Tools

#### check_ip_threats
Performs targeted threat intelligence lookups for specific IP addresses.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `ip` | `string` (required) | - | IP address to check (validated with regex pattern) |

**Validation Pattern:** `/\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b/`

**Sources:** [index.js:250-298]()

## Output Format System

### Response Structure
All tools return responses following the MCP content format:

```typescript
interface ToolResponse {
  content: Array<{
    type: 'text';
    text: string;
  }>;
  isError?: boolean;
}
```

### Data Trimming Mechanism
For large JSON outputs, WireMCP implements automatic data trimming to ensure LLM compatibility:

```mermaid
graph LR
    subgraph "Data Processing Pipeline"
        JSON_GEN["JSON Generation"]
        SIZE_CHECK["Size Check (720k chars)"]
        TRIM_CALC["Trim Factor Calculation"]
        ARRAY_SLICE["Array Slicing"]
        FINAL_JSON["Final JSON Output"]
    end
    
    JSON_GEN --> SIZE_CHECK
    SIZE_CHECK -->|"> 720k"| TRIM_CALC
    SIZE_CHECK -->|"<= 720k"| FINAL_JSON
    TRIM_CALC --> ARRAY_SLICE
    ARRAY_SLICE --> FINAL_JSON
```

**Implementation:** 
- Maximum character limit: 720,000 characters
- Trim factor: `maxChars / jsonString.length`
- Trim count: `Math.floor(packets.length * trimFactor)`

**Sources:** [index.js:74-82](), [index.js:338-346]()

## Error Handling System

### Error Response Format
All tools implement consistent error handling with logging to stderr:

```javascript
catch (error) {
  console.error(`Error in ${toolName}: ${error.message}`);
  return { 
    content: [{ type: 'text', text: `Error: ${error.message}` }], 
    isError: true 
  };
}
```

### Dependency Resolution
WireMCP includes robust fallback mechanisms for external dependencies:

#### tshark Discovery Process
The `findTshark()` function implements a multi-stage discovery process:

1. **PATH Resolution:** Uses `which('tshark')` to find tshark in system PATH
2. **Platform-Specific Fallbacks:** 
   - Windows: `C:\Program Files\Wireshark\tshark.exe`, `C:\Program Files (x86)\Wireshark\tshark.exe`
   - Unix-like: `/usr/bin/tshark`, `/usr/local/bin/tshark`, `/opt/homebrew/bin/tshark`, `/Applications/Wireshark.app/Contents/MacOS/tshark`
3. **Validation:** Each candidate path is tested with `tshark -v` command

**Sources:** [index.js:17-39]()

### Temporary File Management
Live traffic tools create temporary PCAP files with automatic cleanup:

```javascript
const tempPcap = 'temp_capture.pcap';
// ... tshark operations ...
await fs.unlink(tempPcap).catch(err => 
  console.error(`Failed to delete ${tempPcap}: ${err.message}`)
);
```

**Sources:** [index.js:84](), [index.js:125](), [index.js:166](), [index.js:237]()

## Prompt Integration System

WireMCP provides seven corresponding prompts that guide LLM interaction with each tool. Each prompt is registered using `server.prompt()` and includes parameter schemas and contextual messaging.

### Prompt Registration Pattern
```javascript
server.prompt(
  'tool_name_prompt',
  { /* parameter schema */ },
  (args) => ({
    messages: [{
      role: 'user',
      content: {
        type: 'text',
        text: `Structured prompt text with ${args.parameter} interpolation`
      }
    }]
  })
);
```

**Registered Prompts:**
- `capture_packets_prompt`
- `summary_stats_prompt` 
- `conversations_prompt`
- `check_threats_prompt`
- `check_ip_threats_prompt`
- `analyze_pcap_prompt`
- `extract_credentials_prompt`

**Sources:** [index.js:512-655]()

---

# Page: Tool Parameters and Schemas

# Tool Parameters and Schemas

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [index.js](index.js)

</details>



This document provides a comprehensive reference for all tool parameters and their validation schemas in WireMCP. It covers the Zod-based parameter validation system, default values, and parameter requirements for each of the seven network analysis tools. For information about tool output formats and response structures, see [Output Formats and Examples](#6.2). For details about tool registration and execution mechanisms, see [Tool Registration and Execution](#4.2).

## Schema Validation System

WireMCP uses Zod schemas to define and validate parameters for all tools. The validation system ensures type safety, provides default values, and generates descriptive error messages for LLM clients.

### Zod Integration Architecture

```mermaid
graph TB
    subgraph "MCP Server Layer"
        server_tool["server.tool()"]
        tool_registry["Tool Registry"]
    end
    
    subgraph "Schema Definition Layer"
        zod_import["z (Zod import)"]
        schema_objects["Parameter Schema Objects"]
    end
    
    subgraph "Validation Layer"
        param_validation["Parameter Validation"]
        type_checking["Type Checking"]
        default_application["Default Value Application"]
    end
    
    subgraph "Tool Execution Layer"
        validated_args["Validated Arguments"]
        tool_functions["Tool Implementation Functions"]
    end
    
    zod_import --> schema_objects
    schema_objects --> server_tool
    server_tool --> tool_registry
    tool_registry --> param_validation
    param_validation --> type_checking
    param_validation --> default_application
    type_checking --> validated_args
    default_application --> validated_args
    validated_args --> tool_functions
```

**Sources:** [index.js:10](), [index.js:48-54](), [index.js:100-106]()

## Parameter Categories

WireMCP tools use four distinct parameter patterns based on their operational requirements:

| Parameter Category | Tools Using It | Schema Pattern | Purpose |
|-------------------|-----------------|----------------|---------|
| Live Traffic Parameters | `capture_packets`, `get_summary_stats`, `get_conversations`, `check_threats` | `interface`, `duration` | Control live network capture |
| File Analysis Parameters | `analyze_pcap`, `extract_credentials` | `pcapPath` | Specify existing PCAP files |
| IP Lookup Parameters | `check_ip_threats` | `ip` | Target specific IP addresses |
| No Parameters | Future tools | `{}` | Tools requiring no input |

### Live Traffic Parameter Schema

```mermaid
graph LR
    subgraph "Live Traffic Tools"
        capture_packets["capture_packets"]
        get_summary_stats["get_summary_stats"]
        get_conversations["get_conversations"]
        check_threats["check_threats"]
    end
    
    subgraph "Shared Schema Pattern"
        interface_param["interface: z.string().optional().default('en0')"]
        duration_param["duration: z.number().optional().default(5)"]
    end
    
    capture_packets --> interface_param
    capture_packets --> duration_param
    get_summary_stats --> interface_param
    get_summary_stats --> duration_param
    get_conversations --> interface_param
    get_conversations --> duration_param
    check_threats --> interface_param
    check_threats --> duration_param
```

**Sources:** [index.js:52-54](), [index.js:104-106](), [index.js:145-147](), [index.js:186-188]()

## Individual Tool Schemas

### Live Traffic Analysis Tools

#### capture_packets
- **interface**: `z.string().optional().default('en0')`
  - Description: "Network interface to capture from (e.g., eth0, en0)"
  - Default: `'en0'`
  - Validation: String type with optional specification

- **duration**: `z.number().optional().default(5)`
  - Description: "Capture duration in seconds"
  - Default: `5`
  - Validation: Numeric type with optional specification

#### get_summary_stats
- **interface**: `z.string().optional().default('en0')`
  - Description: "Network interface to capture from (e.g., eth0, en0)"
  - Default: `'en0'`
  - Validation: String type with optional specification

- **duration**: `z.number().optional().default(5)`
  - Description: "Capture duration in seconds"
  - Default: `5`
  - Validation: Numeric type with optional specification

#### get_conversations
- **interface**: `z.string().optional().default('en0')`
  - Description: "Network interface to capture from (e.g., eth0, en0)"
  - Default: `'en0'`
  - Validation: String type with optional specification

- **duration**: `z.number().optional().default(5)`
  - Description: "Capture duration in seconds"
  - Default: `5`
  - Validation: Numeric type with optional specification

#### check_threats
- **interface**: `z.string().optional().default('en0')`
  - Description: "Network interface to capture from (e.g., eth0, en0)"
  - Default: `'en0'`
  - Validation: String type with optional specification

- **duration**: `z.number().optional().default(5)`
  - Description: "Capture duration in seconds"
  - Default: `5`
  - Validation: Numeric type with optional specification

**Sources:** [index.js:52-54](), [index.js:104-106](), [index.js:145-147](), [index.js:186-188]()

### Threat Intelligence Tools

#### check_ip_threats
- **ip**: `z.string().regex(/\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b/)`
  - Description: "IP address to check (e.g., 192.168.1.1)"
  - Validation: String with IPv4 regex pattern
  - Required: Yes (no default value)
  - Regex Pattern: `/\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b/`

**Sources:** [index.js:254]()

### Static Analysis Tools

#### analyze_pcap
- **pcapPath**: `z.string()`
  - Description: "Path to the PCAP file to analyze (e.g., ./demo.pcap)"
  - Validation: String type
  - Required: Yes (no default value)

#### extract_credentials  
- **pcapPath**: `z.string()`
  - Description: "Path to the PCAP file to analyze (e.g., ./demo.pcap)"
  - Validation: String type
  - Required: Yes (no default value)

**Sources:** [index.js:305](), [index.js:369]()

## Parameter Validation Flow

```mermaid
sequenceDiagram
    participant LLM as "LLM Client"
    participant MCP as "MCP Server"
    participant ZOD as "Zod Validator"
    participant TOOL as "Tool Function"
    
    LLM->>MCP: "Tool call with parameters"
    MCP->>ZOD: "Validate against schema"
    
    alt "Valid Parameters"
        ZOD->>ZOD: "Apply defaults"
        ZOD->>ZOD: "Type coercion"
        ZOD-->>MCP: "Validated args object"
        MCP->>TOOL: "Execute with validated args"
        TOOL-->>MCP: "Tool result"
        MCP-->>LLM: "Tool response"
    else "Invalid Parameters"
        ZOD-->>MCP: "Validation error"
        MCP-->>LLM: "Error response with details"
    end
```

**Sources:** [index.js:48-97](), [index.js:55-96]()

## Schema Patterns and Conventions

### Default Value Strategy

All optional parameters follow a consistent pattern for default values:
- Network interfaces default to `'en0'` (macOS convention)
- Capture durations default to `5` seconds
- Required parameters (file paths, IP addresses) have no defaults

### Validation Patterns

| Parameter Type | Validation Method | Example |
|---------------|------------------|---------|
| Network Interface | `z.string().optional().default('en0')` | `interface` parameter |
| Duration | `z.number().optional().default(5)` | `duration` parameter |
| File Path | `z.string()` | `pcapPath` parameter |
| IP Address | `z.string().regex(ipv4Pattern)` | `ip` parameter |

### Description Conventions

All parameter descriptions follow these patterns:
- Include example values in parentheses
- Specify common interface names for network parameters
- Use descriptive file path examples for file parameters
- Provide IP address format examples for IP parameters

**Sources:** [index.js:52-54](), [index.js:254](), [index.js:305](), [index.js:369]()

## Error Handling and Validation

### Schema Validation Errors

Zod automatically generates validation errors when:
- Required parameters are missing
- Parameter types don't match schema expectations
- Regex patterns fail (e.g., invalid IP address format)
- Numeric constraints are violated

### Runtime Validation

Beyond schema validation, tools perform additional runtime checks:
- File existence verification for `pcapPath` parameters
- Network interface availability for `interface` parameters
- IP address format validation for threat intelligence lookups

**Sources:** [index.js:314](), [index.js:377]()

---

# Page: Output Formats and Examples

# Output Formats and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [index.js](index.js)

</details>



This document provides comprehensive documentation of WireMCP's tool output formats, JSON structures, example responses, and guidance for LLM interpretation. It covers the standardized MCP response format, tool-specific output schemas, data processing mechanisms, and best practices for consuming WireMCP outputs in LLM applications.

For information about tool parameters and input validation schemas, see [Tool Parameters and Schemas](#6.1). For implementation details of the data processing pipeline, see [Data Processing and Output Formatting](#4.3).

## MCP Response Structure

All WireMCP tools return responses in the standardized Model Context Protocol format. The base structure consists of a `content` array containing response objects, with optional error handling.

```mermaid
graph TB
    subgraph "MCP Response Format"
        RESPONSE[McpResponse]
        CONTENT[content Array]
        TEXT_CONTENT[TextContent Object]
        ERROR_FLAG[isError boolean]
    end
    
    subgraph "TextContent Structure"
        TYPE[type: "text"]
        TEXT_DATA[text: string]
    end
    
    RESPONSE --> CONTENT
    RESPONSE --> ERROR_FLAG
    CONTENT --> TEXT_CONTENT
    TEXT_CONTENT --> TYPE
    TEXT_CONTENT --> TEXT_DATA
    
    style RESPONSE fill:#e1f5fe
    style CONTENT fill:#fff3e0
    style TEXT_CONTENT fill:#e8f5e8
```

**Sources:** [index.js:86-96](), [index.js:127-137](), [index.js:354-361]()

The standard response format used across all tools:

| Field | Type | Description |
|-------|------|-------------|
| `content` | Array | Array of content objects containing response data |
| `content[].type` | String | Always "text" for WireMCP responses |
| `content[].text` | String | The actual response data (JSON, statistics, or formatted text) |
| `isError` | Boolean | Optional field indicating error state |

## Live Traffic Analysis Output Formats

### capture_packets Output

The `capture_packets` tool returns raw packet data in JSON format, optimized for LLM analysis with automatic data trimming.

```mermaid
flowchart LR
    subgraph "capture_packets Flow"
        TSHARK_JSON[tshark JSON Output]
        SIZE_CHECK[Size Check 720k chars]
        TRIM_LOGIC[Trim Calculation]
        FINAL_JSON[Final JSON Response]
    end
    
    subgraph "JSON Packet Structure"
        LAYERS[_source.layers Object]
        FRAME_NUM[frame.number]
        IP_SRC[ip.src]
        IP_DST[ip.dst]
        TCP_PORTS[tcp.srcport/dstport]
        HTTP_DATA[http.request.method/response.code]
    end
    
    TSHARK_JSON --> SIZE_CHECK
    SIZE_CHECK --> TRIM_LOGIC
    TRIM_LOGIC --> FINAL_JSON
    FINAL_JSON --> LAYERS
    LAYERS --> FRAME_NUM
    LAYERS --> IP_SRC
    LAYERS --> IP_DST
    LAYERS --> TCP_PORTS
    LAYERS --> HTTP_DATA
```

**Sources:** [index.js:47-97](), [index.js:68-82]()

Example `capture_packets` response:
```json
{
  "content": [{
    "type": "text",
    "text": "Captured packet data (JSON for LLM analysis):\n[{\"_source\":{\"layers\":{\"frame.number\":[\"1\"],\"ip.src\":[\"192.168.1.100\"],\"ip.dst\":[\"8.8.8.8\"],\"tcp.srcport\":[\"54321\"],\"tcp.dstport\":[\"443\"],\"tcp.flags\":[\"0x00000018\"],\"frame.time\":[\"2024-01-15 10:30:00.123456\"]}}}]"
  }]
}
```

### get_summary_stats Output

Returns protocol hierarchy statistics in human-readable format from tshark's `-qz io,phs` option.

Example `get_summary_stats` response:
```json
{
  "content": [{
    "type": "text",
    "text": "Protocol hierarchy statistics for LLM analysis:\n\nProtocol Hierarchy Statistics\nFilter: \n\neth                                      frames:50 bytes:3200\n  ip                                     frames:48 bytes:3100\n    tcp                                  frames:40 bytes:2800\n      http                               frames:15 bytes:1200\n      tls                                frames:25 bytes:1600\n    udp                                  frames:8 bytes:300\n      dns                                frames:8 bytes:300"
  }]
}
```

**Sources:** [index.js:99-138](), [index.js:119-122]()

### get_conversations Output

Returns TCP/UDP conversation statistics showing communication flows between endpoints.

Example `get_conversations` response:
```json
{
  "content": [{
    "type": "text", 
    "text": "TCP/UDP conversation statistics for LLM analysis:\n\nTCP Conversations\nFilter:<No Filter>\n                                               |       <-      | |       ->      | |     Total     |\nAddress A        Address B                    Frames  Bytes | Frames  Bytes | Frames  Bytes |\n192.168.1.100    8.8.8.8:443                     12   1024      18   1536      30   2560"
  }]
}
```

**Sources:** [index.js:140-179](), [index.js:160-163]()

## Threat Intelligence Output Formats

### check_threats Output

Combines captured IP addresses with URLhaus blacklist threat analysis in structured text format.

```mermaid
graph TB
    subgraph "check_threats Processing"
        IP_EXTRACTION[IP Extraction from Traffic]
        URLHAUS_FETCH[URLhaus Blacklist Fetch]
        THREAT_COMPARISON[IP Threat Comparison]
        FORMATTED_OUTPUT[Formatted Text Output]
    end
    
    subgraph "Output Structure"
        CAPTURED_IPS["Captured IPs Section"]
        THREAT_RESULTS["Threat Check Results"]
        THREAT_STATUS["Threat Status Message"]
    end
    
    IP_EXTRACTION --> THREAT_COMPARISON
    URLHAUS_FETCH --> THREAT_COMPARISON
    THREAT_COMPARISON --> FORMATTED_OUTPUT
    FORMATTED_OUTPUT --> CAPTURED_IPS
    FORMATTED_OUTPUT --> THREAT_RESULTS
    FORMATTED_OUTPUT --> THREAT_STATUS
```

**Sources:** [index.js:181-247](), [index.js:201-235]()

Example `check_threats` response:
```json
{
  "content": [{
    "type": "text",
    "text": "Captured IPs:\n192.168.1.100\n8.8.8.8\n1.1.1.1\n\nThreat check against URLhaus blacklist:\nNo threats detected in URLhaus blacklist."
  }]
}
```

### check_ip_threats Output

Provides targeted threat intelligence for a specific IP address.

Example `check_ip_threats` response:
```json
{
  "content": [{
    "type": "text",
    "text": "IP checked: 192.168.1.100\n\nThreat check against URLhaus blacklist:\nNo threat detected in URLhaus blacklist."
  }]
}
```

**Sources:** [index.js:249-298](), [index.js:285-288]()

## Static Analysis Output Formats

### analyze_pcap Output

Provides comprehensive PCAP analysis with extracted metadata and full packet JSON data.

```mermaid
flowchart TD
    subgraph "analyze_pcap Data Flow"
        PCAP_INPUT[PCAP File Input]
        TSHARK_ANALYSIS[tshark JSON Analysis]
        METADATA_EXTRACTION[Metadata Extraction]
        JSON_TRIMMING[JSON Size Trimming]
        FORMATTED_RESPONSE[Formatted Response]
    end
    
    subgraph "Extracted Metadata"
        UNIQUE_IPS[Unique IP Addresses]
        EXTRACTED_URLS[HTTP URLs]
        PROTOCOL_LIST[Protocol Hierarchy]
        PACKET_JSON[Raw Packet JSON]
    end
    
    PCAP_INPUT --> TSHARK_ANALYSIS
    TSHARK_ANALYSIS --> METADATA_EXTRACTION
    METADATA_EXTRACTION --> JSON_TRIMMING
    JSON_TRIMMING --> FORMATTED_RESPONSE
    
    METADATA_EXTRACTION --> UNIQUE_IPS
    METADATA_EXTRACTION --> EXTRACTED_URLS
    METADATA_EXTRACTION --> PROTOCOL_LIST
    METADATA_EXTRACTION --> PACKET_JSON
```

**Sources:** [index.js:300-362](), [index.js:317-352]()

Example `analyze_pcap` response:
```json
{
  "content": [{
    "type": "text",
    "text": "Analyzed PCAP: ./demo.pcap\n\nUnique IPs:\n192.168.1.100\n8.8.8.8\n\nURLs:\nhttp://example.com/api/data\nhttp://test.com/login\n\nProtocols:\neth:ethertype:ip:tcp:http\neth:ethertype:ip:tcp:tls\n\nPacket Data (JSON for LLM):\n[{\"_source\":{\"layers\":{\"frame.number\":[\"1\"],\"ip.src\":[\"192.168.1.100\"],\"ip.dst\":[\"8.8.8.8\"]}}}]"
  }]
}
```

### extract_credentials Output

Returns structured credential extraction results for both plaintext and encrypted authentication data.

Example `extract_credentials` response:
```json
{
  "content": [{
    "type": "text",
    "text": "Analyzed PCAP: ./demo.pcap\n\nPlaintext Credentials:\nHTTP Basic Auth: john:password123 (Frame 15)\nFTP: admin:secret (Frame 23)\nTelnet: user:12345 (Frame 45)\n\nEncrypted/Hashed Credentials:\nKerberos: User=alice Realm=EXAMPLE.COM (Frame 67)\nHash=$krb5pa$23$alice$EXAMPLE.COM$a1b2c3d4e5f6...\nCracking Command: hashcat -m 7500\n\nNote: Encrypted credentials can be cracked using tools like John the Ripper or hashcat."
  }]
}
```

**Sources:** [index.js:364-509](), [index.js:481-499]()

## Data Processing Mechanisms

### JSON Size Trimming

WireMCP implements automatic data trimming to ensure responses remain within LLM token limits while preserving data integrity.

| Tool | Size Limit | Trimming Strategy |
|------|------------|-------------------|
| `capture_packets` | 720,000 characters | Proportional packet reduction |
| `analyze_pcap` | 720,000 characters | Proportional packet reduction |
| Others | No limit | Text-based, typically small |

The trimming algorithm calculates a reduction factor and removes packets from the end of the array:

```
trimFactor = maxChars / jsonString.length
trimCount = Math.floor(packets.length * trimFactor)
packets = packets.slice(0, trimCount)
```

**Sources:** [index.js:74-82](), [index.js:338-346]()

### Error Handling Format

All tools use consistent error response formatting with the `isError` flag:

```json
{
  "content": [{
    "type": "text",
    "text": "Error: tshark not found. Please install Wireshark and ensure tshark is in your PATH."
  }],
  "isError": true
}
```

**Sources:** [index.js:92-95](), [index.js:134-136](), [index.js:357-360]()

## LLM Interpretation Guidelines

### JSON Packet Data Structure

The packet JSON follows tshark's standard format with a `_source.layers` structure containing field arrays:

```mermaid
graph TB
    subgraph "Packet JSON Schema"
        PACKET_ROOT[Packet Object]
        SOURCE[_source]
        LAYERS[layers]
        FIELD_ARRAYS[Field Arrays]
    end
    
    subgraph "Common Fields"
        FRAME_NUM["frame.number: [\"1\"]"]
        IP_SRC["ip.src: [\"192.168.1.1\"]"]
        IP_DST["ip.dst: [\"8.8.8.8\"]"]
        TCP_SRC["tcp.srcport: [\"12345\"]"]
        TCP_DST["tcp.dstport: [\"443\"]"]
        HTTP_METHOD["http.request.method: [\"GET\"]"]
    end
    
    PACKET_ROOT --> SOURCE
    SOURCE --> LAYERS
    LAYERS --> FIELD_ARRAYS
    FIELD_ARRAYS --> FRAME_NUM
    FIELD_ARRAYS --> IP_SRC
    FIELD_ARRAYS --> IP_DST
    FIELD_ARRAYS --> TCP_SRC
    FIELD_ARRAYS --> TCP_DST
    FIELD_ARRAYS --> HTTP_METHOD
```

**Sources:** [index.js:68-69](), [index.js:317-319]()

### Processing Recommendations for LLMs

1. **JSON Parsing**: Always parse the JSON data after the descriptive text prefix
2. **Array Handling**: Field values are arrays - use `[0]` to access the first/primary value
3. **Data Completeness**: Check for trimming indicators in large datasets
4. **Error Handling**: Look for `isError` flag and handle gracefully
5. **Correlation**: Cross-reference IP addresses and ports across packets for flow analysis

### Security Analysis Context

WireMCP outputs are optimized for security analysis workflows:

- **Threat Intelligence**: URLhaus integration provides immediate IOC context
- **Credential Exposure**: Structured extraction of authentication data
- **Traffic Patterns**: Protocol and conversation statistics enable anomaly detection
- **Forensic Analysis**: Frame numbers allow correlation with original PCAP data

**Sources:** [index.js:208-235](), [index.js:403-477](), [index.js:324-336]()

---

# Page: Legal and Licensing

# Legal and Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This document covers the licensing terms, usage permissions, and legal considerations for WireMCP. It provides essential information for developers, organizations, and users who wish to deploy, modify, or distribute WireMCP in compliance with applicable licenses.

For technical implementation details about WireMCP setup and dependencies, see [Setup and Development](#5). For information about external service integrations and their terms, see [External Dependencies](#2.3).

## License Overview

WireMCP is distributed under the MIT License, which provides broad permissions for use, modification, and distribution. The project maintains a clear licensing structure that extends to its dependencies and third-party integrations.

### Primary License

WireMCP is licensed under the MIT License as specified in [LICENSE:1-21](). This license grants the following permissions:

| Permission | Description |
|------------|-------------|
| **Use** | Use the software for any purpose, including commercial applications |
| **Modify** | Modify the source code and create derivative works |
| **Distribute** | Distribute original or modified versions |
| **Sublicense** | Include in projects with different licensing terms |
| **Sell** | Commercialize the software or derivative works |

**Copyright Holder**: WireMCP (2024)

**License Text Location**: [LICENSE:1-21]()

## Licensing Architecture

```mermaid
graph TB
    subgraph "WireMCP Core"
        CORE["WireMCP Core<br/>MIT License<br/>index.js"]
        LICENSE_FILE["LICENSE<br/>MIT License Text"]
    end
    
    subgraph "Node.js Dependencies"
        MCP_SDK["@modelcontextprotocol/sdk<br/>Apache-2.0"]
        AXIOS["axios<br/>MIT License"]
        ZOD["zod<br/>MIT License"] 
        UTIL["util<br/>MIT License"]
    end
    
    subgraph "External Tools"
        TSHARK["tshark/Wireshark<br/>GPL v2"]
        NODE_RUNTIME["Node.js Runtime<br/>MIT License"]
    end
    
    subgraph "External Services"
        URLHAUS["URLhaus API<br/>Public Domain"]
        THREAT_FEEDS["Threat Intelligence APIs<br/>Various Terms"]
    end
    
    CORE --> LICENSE_FILE
    CORE --> MCP_SDK
    CORE --> AXIOS
    CORE --> ZOD
    CORE --> UTIL
    
    CORE -.->|"Executes via shell"| TSHARK
    CORE -.->|"Runtime dependency"| NODE_RUNTIME
    
    CORE -.->|"HTTP requests"| URLHAUS
    CORE -.->|"HTTP requests"| THREAT_FEEDS
```

**WireMCP Licensing Dependencies**

Sources: [LICENSE:1-21]()

## Usage Permissions and Restrictions

### Permitted Use Cases

Under the MIT License, WireMCP may be used in the following scenarios without additional permissions:

#### Commercial Applications
- Network security monitoring in enterprise environments
- Integration into commercial security platforms
- Network analysis services and consulting
- Educational and training platforms

#### Modification and Distribution
- Creating custom network analysis tools based on WireMCP
- Extending functionality with additional MCP tools
- Distributing modified versions with attribution
- Including in larger software distributions

#### Integration Scenarios
- Embedding in security orchestration platforms
- Integration with SIEM systems
- Incorporation into incident response workflows
- Use in threat hunting platforms

### Attribution Requirements

The MIT License requires that the copyright notice and license text from [LICENSE:1-21]() be included in all copies or substantial portions of the software. This applies to:

- Binary distributions
- Source code distributions
- Modified versions
- Derivative works

## Third-Party Dependencies

WireMCP relies on several third-party components with their own licensing terms:

### Direct Dependencies

| Dependency | License | Implications |
|------------|---------|--------------|
| `@modelcontextprotocol/sdk` | Apache-2.0 | Compatible with MIT, requires NOTICE file |
| `axios` | MIT | Fully compatible |
| `zod` | MIT | Fully compatible |
| `util` | MIT | Fully compatible |

### External Tool Dependencies

```mermaid
graph LR
    subgraph "GPL Licensed Tools"
        WIRESHARK["Wireshark/tshark<br/>GPL v2"]
        SHELL_EXEC["Shell Execution<br/>Subprocess"]
    end
    
    subgraph "WireMCP Process"
        WIREMCP["WireMCP<br/>MIT License"]
        TSHARK_FINDER["findTshark()<br/>Path Resolution"]
        TOOL_EXEC["Tool Execution<br/>child_process"]
    end
    
    WIREMCP --> TSHARK_FINDER
    TSHARK_FINDER --> TOOL_EXEC
    TOOL_EXEC -.->|"Subprocess execution"| SHELL_EXEC
    SHELL_EXEC -.->|"Invokes external binary"| WIRESHARK
    
    style WIRESHARK fill:#ffe0e0
    style WIREMCP fill:#e0f0ff
```

**External Tool Licensing Relationship**

#### Wireshark/tshark GPL Considerations

WireMCP executes `tshark` as an external subprocess rather than linking to Wireshark libraries. This architectural choice has important licensing implications:

- **No GPL Contamination**: WireMCP remains MIT-licensed because it doesn't link to GPL code
- **Runtime Dependency**: Users must install Wireshark/tshark separately
- **Distribution Separation**: WireMCP can be distributed without including GPL components

**Implementation Reference**: Path resolution occurs in the `findTshark()` function which searches standard installation paths.

Sources: [LICENSE:1-21]()

## External Service Terms

### URLhaus Integration

WireMCP integrates with the URLhaus malware URL database provided by abuse.ch:

- **Service Terms**: Public domain data with attribution requested
- **API Usage**: No authentication required for basic queries
- **Rate Limiting**: Subject to abuse.ch fair use policies
- **Data Usage**: Threat intelligence data for security analysis

### Future Threat Intelligence Integrations

Planned integrations with additional threat intelligence sources will require compliance with individual service terms:

- Commercial threat feeds may require subscription agreements
- API keys and authentication may be required
- Rate limiting and usage quotas may apply
- Data retention and sharing restrictions may apply

## Compliance Considerations

### Enterprise Deployment

Organizations deploying WireMCP should consider:

#### Security Clearance Requirements
- Network analysis capabilities may require security review
- Data collection and storage policies must comply with organizational requirements
- Cross-border data transfer restrictions may apply

#### Privacy and Data Protection
- Network traffic analysis may involve personal data
- GDPR, CCPA, and other privacy regulations may apply
- Data retention and deletion policies should be established

#### Export Control
- Network analysis tools may be subject to export restrictions
- Deployment in certain jurisdictions may require additional approvals

### Modification and Distribution

When modifying or redistributing WireMCP:

1. **Maintain Attribution**: Include original copyright notice from [LICENSE:1-21]()
2. **Document Changes**: Clearly identify modifications in derivative works
3. **License Compatibility**: Ensure additional components are MIT-compatible
4. **Dependency Management**: Verify third-party license compliance

## Legal Disclaimers

### Warranty Disclaimer

As specified in [LICENSE:15-17](), WireMCP is provided "AS IS" without warranty of any kind. This includes:

- No guarantee of fitness for particular purposes
- No warranty of merchantability
- No assurance of uninterrupted operation
- No liability for data loss or system damage

### Limitation of Liability

The MIT License limits liability as defined in [LICENSE:18-21]():

- No liability for direct, indirect, or consequential damages
- No responsibility for claims arising from software use
- Users assume full responsibility for deployment and operation

### Responsible Use

Users are responsible for:

- Complying with applicable laws and regulations
- Obtaining necessary permissions for network monitoring
- Respecting privacy and data protection requirements
- Following organizational security policies

Sources: [LICENSE:1-21]()