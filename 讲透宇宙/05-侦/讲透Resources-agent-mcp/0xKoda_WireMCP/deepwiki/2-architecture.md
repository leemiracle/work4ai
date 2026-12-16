<!-- source: DeepWiki mcp.deepwiki.com · repo 0xKoda/WireMCP · page 2 Architecture · fetched 2026-11-16 -->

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

