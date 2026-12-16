<!-- source: DeepWiki mcp.deepwiki.com · repo 0xKoda/WireMCP · page 6 API Reference · fetched 2026-11-16 -->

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

