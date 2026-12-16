<!-- source: DeepWiki mcp.deepwiki.com · repo 0xKoda/WireMCP · page 4 Implementation Guide · fetched 2026-11-16 -->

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

