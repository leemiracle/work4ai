<!-- source: DeepWiki mcp.deepwiki.com · repo 0xKoda/WireMCP · page 3 Network Analysis Tools · fetched 2026-11-16 -->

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

