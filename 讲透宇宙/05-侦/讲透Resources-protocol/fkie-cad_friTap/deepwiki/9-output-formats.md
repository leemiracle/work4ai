<!-- source: DeepWiki mcp.deepwiki.com · repo fkie-cad/friTap · page 9 Output Formats · fetched 2026-11-16 -->

# Output Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [friTap/_ssl_log.js](friTap/_ssl_log.js)
- [friTap/about.py](friTap/about.py)
- [friTap/android.py](friTap/android.py)
- [friTap/friTap.py](friTap/friTap.py)
- [friTap/fritap_utility.py](friTap/fritap_utility.py)
- [friTap/pcap.py](friTap/pcap.py)
- [friTap/ssl_logger.py](friTap/ssl_logger.py)
- [package.json](package.json)

</details>



This page documents the various output formats that friTap produces when intercepting and logging SSL/TLS traffic. friTap provides multiple output formats to support different analysis workflows and integration with tools like Wireshark, tcpdump, and custom analysis scripts.

For information about command-line options that control these outputs, see [Command-Line Interface Reference](#8). For integration with analysis tools, see the relevant sections below.

---

## Overview

friTap generates the following output formats:

| Format | Purpose | File Extension | CLI Flag | Key Features |
|--------|---------|----------------|----------|--------------|
| **NSS Key Log** | TLS key material for decryption | `.log`, `.keys` | `-k`, `--keylog` | Standard format compatible with Wireshark/browsers |
| **PCAP (Plaintext)** | Decrypted TLS payload packets | `.pcap` | `-p`, `--pcap` | Contains only decrypted application data |
| **PCAP (Full Capture)** | Complete network traffic | `.pcap` | `-p` + `--full_capture` | All packets including encrypted traffic |
| **JSON Metadata** | Session and connection metadata | `.json` | `-j`, `--json` | Structured data for automated analysis |
| **Console Output** | Real-time logging to terminal | N/A | `-v`, `--verbose` | Human-readable status and data |
| **Named Pipe** | Live Wireshark integration | `/tmp/sharkfin` | `-l`, `--live` | Stream packets directly to Wireshark |
| **Socket Trace** | Connection filtering data | Text/File | `-sot`, `--socket_tracing` | Wireshark display filters |

```mermaid
graph TB
    subgraph "friTap Data Flow"
        Agent[Frida Agent<br/>agent/ssl_log.ts]
        Handler[on_fritap_message<br/>ssl_logger.py]
    end
    
    subgraph "Output Writers"
        KeylogWriter[Keylog Writer<br/>ssl_logger.py:530-534]
        PCAPWriter[PCAP Writer<br/>pcap.py:254-374]
        JSONWriter[JSON Writer<br/>ssl_logger.py:451-518]
        ConsoleWriter[Console Logger<br/>ssl_logger.py:434-501]
    end
    
    subgraph "Output Files"
        KeylogFile[keys.log<br/>NSS Key Log Format]
        PCAPFile[traffic.pcap<br/>Plaintext or Full]
        JSONFile[metadata.json<br/>Session Data]
        LivePipe[/tmp/sharkfin<br/>Named Pipe]
        Console[Terminal Output]
    end
    
    Agent -->|Message<br/>payload + data| Handler
    
    Handler -->|contentType: keylog| KeylogWriter
    Handler -->|contentType: datalog| PCAPWriter
    Handler -->|All events| JSONWriter
    Handler -->|Verbose mode| ConsoleWriter
    
    KeylogWriter --> KeylogFile
    PCAPWriter --> PCAPFile
    PCAPWriter --> LivePipe
    JSONWriter --> JSONFile
    ConsoleWriter --> Console
```

**Sources:** [friTap/ssl_logger.py:381-560](), [friTap/pcap.py:1-474](), [README.md:20-30]()

---

## NSS Key Log Format

The NSS Key Log format is the industry-standard format for logging TLS key material, compatible with Wireshark, Firefox, Chrome, and other tools that decrypt TLS traffic.

### Format Specification

Each line in the keylog file contains space-separated values in one of these formats:

```
CLIENT_RANDOM <64 hex digits> <96 hex digits>
RSA <128 hex digits> <96 hex digits>
CLIENT_EARLY_TRAFFIC_SECRET <64 hex digits> <64 hex digits>
CLIENT_HANDSHAKE_TRAFFIC_SECRET <64 hex digits> <64 hex digits>
SERVER_HANDSHAKE_TRAFFIC_SECRET <64 hex digits> <64 hex digits>
CLIENT_TRAFFIC_SECRET_0 <64 hex digits> <64 hex digits>
SERVER_TRAFFIC_SECRET_0 <64 hex digits> <64 hex digits>
EXPORTER_SECRET <64 hex digits> <64 hex digits>
```

### Key Extraction Flow

```mermaid
graph LR
    subgraph "Target Application"
        KeyGen[Key Generation<br/>SSL_CTX_keylog_callback<br/>ssl_log_secret]
    end
    
    subgraph "Frida Hooks"
        KeyHook[Key Callback Hook<br/>SSL_CTX_set_keylog_callback]
        DirectHook[Direct Key Hook<br/>ssl_log_secret]
    end
    
    subgraph "Message Creation"
        KeylogMsg[Keylog Message<br/>contentType: keylog<br/>payload.keylog]
    end
    
    subgraph "Python Handler"
        MsgHandler[on_fritap_message<br/>ssl_logger.py:530-534]
        Dedup[Deduplication<br/>keydump_Set]
    end
    
    subgraph "Output"
        FileWrite[File Write<br/>keylog_file.write]
        FileFlush[Flush<br/>keylog_file.flush]
    end
    
    KeyGen --> KeyHook
    KeyGen --> DirectHook
    KeyHook --> KeylogMsg
    DirectHook --> KeylogMsg
    KeylogMsg --> MsgHandler
    MsgHandler --> Dedup
    Dedup -->|New key| FileWrite
    FileWrite --> FileFlush
```

### Implementation Details

The keylog writer is implemented in [friTap/ssl_logger.py:530-534]():

```python
if self.keylog and payload["contentType"] == "keylog":
    if payload["keylog"] not in self.keydump_Set:
        self.keylog_file.write(payload["keylog"] + "\n")
        self.keylog_file.flush()
        self.keydump_Set.add(payload["keylog"])
```

**Key Features:**
- **Deduplication**: Uses `keydump_Set` to prevent duplicate key entries
- **Immediate flushing**: Calls `flush()` after each write for real-time availability
- **Newline-terminated**: Each key entry ends with `\n`
- **Verbose logging**: Optionally prints keys to console in verbose mode [friTap/ssl_logger.py:445-449]()

### Usage Examples

**Basic key extraction:**
```bash
fritap -k keys.log -m com.example.app
```

**With PCAP for complete analysis:**
```bash
fritap -k keys.log -p traffic.pcap -m com.example.app
```

**Full capture + keys (recommended for encrypted traffic):**
```bash
fritap -k keys.log --full_capture -p complete.pcap -m com.example.app
```

### Wireshark Integration

To decrypt traffic in Wireshark using the keylog:

1. Open Wireshark preferences: **Edit → Preferences → Protocols → TLS**
2. Set **(Pre)-Master-Secret log filename** to your keylog file path
3. Wireshark automatically decrypts matching TLS sessions
4. Decrypted data appears in "Decrypted TLS" layer

**Sources:** [friTap/ssl_logger.py:530-534](), [friTap/ssl_logger.py:445-449](), [friTap/ssl_logger.py:115](), [README.md:24]()

---

## PCAP Format

friTap generates PCAP (Packet Capture) files in two modes: **plaintext-only** and **full capture**.

### Plaintext PCAP Mode

In plaintext mode, friTap constructs synthetic IP/TCP packets containing only the decrypted TLS payload, without capturing actual network traffic.

#### PCAP Structure

```mermaid
graph TB
    subgraph "PCAP File Structure"
        Header[PCAP Global Header<br/>pcap.py:236-246]
        
        subgraph "Packet Records"
            PktHdr1[Packet Header<br/>Timestamp, Length]
            IPHdr1[IP Header<br/>IPv4 or IPv6]
            TCPHdr1[TCP Header<br/>Synthetic Seq/Ack]
            Payload1[Decrypted Payload<br/>Application Data]
            
            PktHdr2[Packet Header]
            IPHdr2[IP Header]
            TCPHdr2[TCP Header]
            Payload2[Decrypted Payload]
        end
    end
    
    Header --> PktHdr1
    PktHdr1 --> IPHdr1
    IPHdr1 --> TCPHdr1
    TCPHdr1 --> Payload1
    Payload1 --> PktHdr2
    PktHdr2 --> IPHdr2
```

#### PCAP Header Format

The PCAP global header is written by [friTap/pcap.py:236-246]():

| Field | Size | Value | Description |
|-------|------|-------|-------------|
| Magic Number | 4 bytes | `0xa1b2c3d4` | PCAP file identifier |
| Major Version | 2 bytes | `2` | PCAP format version |
| Minor Version | 2 bytes | `4` | PCAP format version |
| GMT Offset | 4 bytes | `time.timezone` | Timezone correction |
| Timestamp Accuracy | 4 bytes | `0` | Timestamp precision |
| Snapshot Length | 4 bytes | `65535` | Max packet length |
| Link Type | 4 bytes | `101` | LINKTYPE_RAW (IP packets) |

#### Packet Construction

For each intercepted SSL_read/SSL_write call, friTap constructs a packet with:

**IPv4 Packet** [friTap/pcap.py:288-328]():
- **PCAP Record Header**: Timestamp (seconds + microseconds), captured length, actual length
- **IPv4 Header**: Version (4), header length (20 bytes), total length, protocol (TCP=6)
- **TCP Header**: Source/dest ports, sequence/ack numbers, flags (PSH+ACK), window size
- **Payload**: Decrypted application data

**IPv6 Packet** [friTap/pcap.py:330-365]():
- Similar structure with IPv6 header (40 bytes instead of 20)
- Source/dest addresses as 16-byte values

#### Session Management

friTap maintains TCP state using `ssl_sessions` dictionary [friTap/pcap.py:78]():

```python
ssl_sessions[unique_key] = (client_sent_bytes, server_sent_bytes)
```

**Sequence Number Tracking:**
- Each unique connection gets random initial sequence/acknowledgment numbers
- Sequence numbers increment by payload length for each packet
- Ensures Wireshark can reassemble streams correctly

**Session Key Format** [friTap/pcap.py:271-275]():
```python
# For SSL_read: src_addr + src_port + dst_addr + dst_port
# For SSL_write: dst_addr + dst_port + src_addr + src_port
session_unique_key = str(src_addr) + str(src_port) + str(dst_addr) + str(dst_port)
```

**Sources:** [friTap/pcap.py:236-374](), [friTap/pcap.py:61-92]()

---

### Full Capture Mode

Full capture mode records all network traffic from the target application, not just decrypted payloads. This is useful when the SSL/TLS library only supports key extraction (not payload interception).

#### Architecture

```mermaid
graph TB
    subgraph "Target Application"
        App[Application<br/>Network Activity]
    end
    
    subgraph "Capture Methods"
        LocalCapture[Local Capture<br/>Scapy L2listen<br/>pcap.py:156-183]
        AndroidCapture[Android Capture<br/>tcpdump via ADB<br/>pcap.py:219-226]
    end
    
    subgraph "Capture Thread"
        Thread[FullCaptureThread<br/>pcap.py:100-232]
        PacketWriter[write_packet_to_pcap<br/>wrpcap append]
        StopFilter[stop_capture_thread<br/>Event-based]
    end
    
    subgraph "Post-Processing"
        Filter[BPF Filter Generation<br/>pcap.py:377-406]
        Reduction[Traffic Reduction<br/>pcap.py:412-456]
    end
    
    subgraph "Output"
        TempPCAP[_traffic.pcap<br/>All Traffic]
        FinalPCAP[traffic.pcap<br/>Filtered Traffic]
    end
    
    App --> LocalCapture
    App --> AndroidCapture
    
    LocalCapture --> Thread
    AndroidCapture --> Thread
    
    Thread --> PacketWriter
    PacketWriter --> TempPCAP
    
    TempPCAP --> Filter
    Filter --> Reduction
    Reduction --> FinalPCAP
    
    StopFilter -.->|Controls| Thread
```

#### Local Capture (Linux/macOS/Windows)

Uses Scapy's L2listen to capture packets [friTap/pcap.py:156-183]():

```python
self.socket = conf.L2listen(type=ETH_P_ALL)
sniff(
    opened_socket=self.socket,
    prn=self.write_packet_to_pcap,
    stop_filter=self.stop_capture_thread
)
```

**Requirements:**
- Root/administrator privileges
- Access to `/dev/bpf` (macOS) or raw sockets (Linux)
- Scapy library installed

#### Android Capture

Deploys platform-specific tcpdump binary [friTap/pcap.py:219-226](), [friTap/android.py:188-196]():

**tcpdump Command:**
```bash
tcpdump -U -i any -s 0 -w /data/local/tmp/_capture.pcap \
  "not (tcp port 5555 or tcp port 27042)"
```

**Flags:**
- `-U`: Packet-buffered output (real-time)
- `-i any`: Capture on all interfaces
- `-s 0`: Capture full packets (no truncation)
- `-w`: Output file path
- Filter excludes ADB (5555) and frida-server (27042) ports

**tcpdump Binary Selection** [friTap/android.py:16-21]():

| Architecture | Binary | Detection Method |
|--------------|--------|------------------|
| ARM64 | `tcpdump_arm64_android` | `frida_device.query_system_parameters()['arch']` |
| ARM32 | `tcpdump_arm32_android` | Device architecture query |
| x86 | `tcpdump_x86_android` | Device architecture query |
| x86_64 | `tcpdump_x86_64_android` | Device architecture query |

#### Traffic Filtering

After capture, friTap can filter the PCAP to include only application traffic using BPF filters [friTap/pcap.py:412-456]():

**Filter Generation Process:**
1. Collect socket information from traced connections
2. Generate BPF filter for each unique source/destination pair
3. Apply filter using Scapy's `sniff(offline=..., filter=...)`
4. Write filtered packets to final PCAP

**BPF Filter Format** [friTap/pcap.py:470-473]():
```
(src host 192.168.1.100 and dst host 93.184.216.34) or
(src host 192.168.1.100 and dst host 93.184.216.35) or ...
```

**Wireshark Display Filter Format** [friTap/pcap.py:465-466]():
```
ip.src == 192.168.1.100 and ip.dst == 93.184.216.34
```

#### Usage Examples

**Full capture with key extraction:**
```bash
fritap -m --full_capture -p full.pcap -k keys.log com.example.app
```

**Android full capture:**
```bash
# Automatically installs tcpdump if not present
fritap -m --full_capture -p android_full.pcap com.android.app
```

**Sources:** [friTap/pcap.py:96-233](), [friTap/pcap.py:412-474](), [friTap/android.py:188-226]()

---

## JSON Metadata Format

friTap can export structured session metadata in JSON format, useful for automated analysis and integration with other tools.

### JSON Schema

The JSON output follows this structure, defined in [friTap/ssl_logger.py:119-141]():

```mermaid
graph TB
    subgraph "JSON Document Root"
        Root[session_data]
    end
    
    subgraph "Top-Level Fields"
        Version[friTap_version]
        SessionInfo[session_info]
        SSLSessions[ssl_sessions]
        Connections[connections]
        KeyExtractions[key_extractions]
        Errors[errors]
        Stats[statistics]
    end
    
    subgraph "session_info"
        StartTime[start_time]
        TargetApp[target_app]
        Mobile[mobile]
        Spawn[spawn]
        Verbose[verbose]
    end
    
    subgraph "connections Array"
        Conn1[Connection Entry]
        Conn2[Connection Entry]
        ConnN[...]
    end
    
    subgraph "Connection Entry"
        Timestamp[timestamp]
        Function[function]
        SSLSession[ssl_session_id]
        SrcAddr[src_addr]
        SrcPort[src_port]
        DstAddr[dst_addr]
        DstPort[dst_port]
        DataLen[data_length]
    end
    
    Root --> Version
    Root --> SessionInfo
    Root --> SSLSessions
    Root --> Connections
    Root --> KeyExtractions
    Root --> Errors
    Root --> Stats
    
    SessionInfo --> StartTime
    SessionInfo --> TargetApp
    SessionInfo --> Mobile
    
    Connections --> Conn1
    Connections --> Conn2
    Connections --> ConnN
    
    Conn1 --> Timestamp
    Conn1 --> Function
    Conn1 --> SSLSession
    Conn1 --> SrcAddr
```

### Complete JSON Example

```json
{
  "friTap_version": "1.4.1.5",
  "session_info": {
    "start_time": "2024-01-15T14:30:00.123456+00:00",
    "target_app": "com.example.app",
    "mobile": true,
    "spawn": false,
    "verbose": true,
    "live": false,
    "debug": false
  },
  "ssl_sessions": [],
  "connections": [
    {
      "timestamp": "2024-01-15T14:30:05.789012+00:00",
      "function": "SSL_read",
      "ssl_session_id": "0x7f8a4c001234",
      "src_addr": "93.184.216.34",
      "src_port": 443,
      "dst_addr": "192.168.1.100",
      "dst_port": 54321,
      "ss_family": "AF_INET",
      "data_length": 1024
    },
    {
      "timestamp": "2024-01-15T14:30:06.123456+00:00",
      "function": "SSL_write",
      "ssl_session_id": "0x7f8a4c001234",
      "src_addr": "192.168.1.100",
      "src_port": 54321,
      "dst_addr": "93.184.216.34",
      "dst_port": 443,
      "ss_family": "AF_INET",
      "data_length": 256
    }
  ],
  "key_extractions": [
    {
      "timestamp": "2024-01-15T14:30:05.500000+00:00",
      "type": "key_extraction",
      "key_data": "CLIENT_RANDOM 1234567890abcdef... master_secret..."
    }
  ],
  "errors": [
    {
      "timestamp": "2024-01-15T14:30:10.000000+00:00",
      "type": "frida_script_error",
      "description": "Failed to hook function",
      "file": "ssl_log.js",
      "line": 1234,
      "column": 56,
      "stack": "Error: Unable to find function\n  at ..."
    }
  ],
  "statistics": {
    "total_sessions": 1,
    "total_connections": 2,
    "total_bytes_captured": 1280,
    "libraries_detected": ["OpenSSL 1.1.1", "BoringSSL"]
  }
}
```

### Data Collection Points

JSON data is collected at multiple points in [friTap/ssl_logger.py]():

**Connection Logging** [friTap/ssl_logger.py:503-518]():
```python
connection_entry = {
    "timestamp": datetime.now(timezone.utc).isoformat(),
    "function": payload["function"],
    "ssl_session_id": payload.get("ssl_session_id"),
    "src_addr": src_addr,
    "src_port": payload["src_port"],
    "dst_addr": dst_addr,
    "dst_port": payload["dst_port"],
    "ss_family": payload["ss_family"],
    "data_length": len(data) if data else 0
}
self.session_data["connections"].append(connection_entry)
```

**Key Extraction Logging** [friTap/ssl_logger.py:451-458]():
```python
key_entry = {
    "timestamp": datetime.now(timezone.utc).isoformat(),
    "type": "key_extraction",
    "key_data": payload["keylog"]
}
self.session_data["key_extractions"].append(key_entry)
```

**Error Logging** [friTap/ssl_logger.py:337-346]():
```python
error_entry = {
    "timestamp": datetime.now(timezone.utc).isoformat(),
    "type": "frida_script_error",
    "description": error_msg,
    "file": file,
    "line": line,
    "column": column,
    "stack": stack
}
self.session_data["errors"].append(error_entry)
```

### JSON File Writing

The JSON file is written at session end using the `_log_session_end()` method (implementation varies but follows the pattern of collecting session_data and writing to json_file).

**Usage:**
```bash
fritap -j session.json -m com.example.app
```

**Sources:** [friTap/ssl_logger.py:119-141](), [friTap/ssl_logger.py:202-204](), [friTap/ssl_logger.py:451-518]()

---

## Console Output

friTap provides real-time console output with multiple verbosity levels and color-coded logging.

### Logging Architecture

```mermaid
graph TB
    subgraph "Frida Agent Messages"
        ConsoleMsg[console payload<br/>contentType: console]
        ConsoleDevMsg[console_dev payload<br/>contentType: console_dev]
        DatalogMsg[datalog payload<br/>contentType: datalog]
        KeylogMsg[keylog payload<br/>contentType: keylog]
    end
    
    subgraph "Message Handler"
        Handler[on_fritap_message<br/>ssl_logger.py:381-560]
    end
    
    subgraph "Logging System"
        Logger[Python Logger<br/>logging.getLogger]
        Formatter[CustomFormatter<br/>fritap_utility.py:79-111]
        ColorDetect[Color Detection<br/>supports_color]
    end
    
    subgraph "Output Levels"
        Info[INFO Level<br/>Prefix: star]
        Debug[DEBUG Level<br/>Prefix: exclamation]
        Warning[WARNING Level<br/>Prefix: -]
        Error[ERROR Level<br/>Prefix: -]
    end
    
    subgraph "Console Output"
        Terminal[Terminal<br/>ANSI Colors]
    end
    
    ConsoleMsg --> Handler
    ConsoleDevMsg --> Handler
    DatalogMsg --> Handler
    KeylogMsg --> Handler
    
    Handler --> Logger
    Logger --> Formatter
    Formatter --> ColorDetect
    
    Formatter --> Info
    Formatter --> Debug
    Formatter --> Warning
    Formatter --> Error
    
    Info --> Terminal
    Debug --> Terminal
    Warning --> Terminal
    Error --> Terminal
```

### Console Message Types

**Standard Console Messages** [friTap/ssl_logger.py:433-437]():
- Prefixed with `[*]` or custom prefix from agent
- Always displayed (not debug-only)
- Examples: "Attached to process", "Library detected"

**Developer Console Messages** [friTap/ssl_logger.py:438-443]():
- Only shown with `--debug` or `--debugoutput` flags
- Contains detailed hooking information
- Prefixed with `[!]` in debug mode

**Data Traffic Logs** (Verbose Mode) [friTap/ssl_logger.py:462-501]():
- Shows function name, source/dest addresses and ports
- Includes hexdump of decrypted data (if hexdump module available)
- Format: `[SSL_read] 192.168.1.100:54321 --> 93.184.216.34:443`

**Key Extraction Logs** (Verbose Mode) [friTap/ssl_logger.py:445-449]():
- Displays extracted TLS keys
- Only shown once per unique key (deduplicated)
- Format: NSS Key Log format string

### Color-Coded Output

The `CustomFormatter` class [friTap/fritap_utility.py:79-111]() provides ANSI color coding:

| Log Level | Prefix | Color | ANSI Code |
|-----------|--------|-------|-----------|
| INFO | `[*]` | Green | `\x1b[32m` |
| DEBUG | `[!]` | Magenta | `\x1b[95m` |
| WARNING | `[-]` | Yellow | `\x1b[33m` |
| ERROR | `[-]` | Red | `\x1b[31m` |
| CRITICAL | `[-]` | Bright Red | `\x1b[31;1m` |

**Color Detection** [friTap/fritap_utility.py:68-76]():
- Checks if terminal supports ANSI colors (`isatty()`)
- Respects `NO_COLOR` environment variable
- Checks `TERM` environment variable

### Message Formatting

The `print_fritap_message()` method [friTap/ssl_logger.py:259-325]() handles structured messages from the Frida agent:

**Message Components:**
- **Timestamp**: ISO 8601 format with timezone
- **File/Line**: Source location in agent code
- **Function**: Function name where message originated
- **Level**: Logging level (debug, info, warn, error)
- **Message**: The actual log message

**Example Output:**
```
[*] [2024-01-15 14:30:05.123456] [File: openssl.ts:234, fn=hook_SSL_read] Hooked SSL_read successfully
[!] [2024-01-15 14:30:06.789012] [File: ssl_log.ts:567] Found library: libssl.so.1.1
[*] [SSL_read] 192.168.1.100:54321 --> 93.184.216.34:443
```

### Usage Examples

**Standard output (non-verbose):**
```bash
fritap -m com.example.app
# Shows basic status messages only
```

**Verbose output:**
```bash
fritap -v -m com.example.app
# Shows data traffic and key extractions
```

**Debug output:**
```bash
fritap --debugoutput -m com.example.app
# Shows all internal debugging information
```

**Debug mode with Chrome Inspector:**
```bash
fritap -d -m com.example.app
# Full debug + remote debugging on port 9229
```

**Sources:** [friTap/ssl_logger.py:259-325](), [friTap/ssl_logger.py:433-501](), [friTap/fritap_utility.py:79-111]()

---

## Live Analysis with Named Pipes

friTap supports streaming decrypted traffic directly to Wireshark through a named pipe (FIFO), enabling real-time analysis without writing to disk.

### Named Pipe Architecture

```mermaid
graph LR
    subgraph "friTap Process"
        Agent[Frida Agent<br/>Decrypts Traffic]
        Handler[Message Handler]
        PCAPWriter[PCAP Writer<br/>pcap.py:254-374]
    end
    
    subgraph "Named Pipe"
        FIFO[/tmp/sharkfin<br/>FIFO File<br/>mkfifo]
    end
    
    subgraph "Wireshark Process"
        WireShark[Wireshark<br/>wireshark -k -i]
        Dissector[Protocol Dissectors]
        Display[Live Display]
    end
    
    Agent --> Handler
    Handler --> PCAPWriter
    PCAPWriter -->|Write PCAP| FIFO
    FIFO -->|Read PCAP| WireShark
    WireShark --> Dissector
    Dissector --> Display
```

### Implementation

**Named Pipe Creation** [friTap/ssl_logger.py:371-378]():

```python
def temp_fifo(self):
    self.tmpdir = tempfile.mkdtemp()
    self.filename = os.path.join(self.tmpdir, 'fritap_sharkfin')
    os.mkfifo(self.filename)  # Create FIFO
    return self.filename
```

**PCAP Writer Configuration** [friTap/ssl_logger.py:206-214]():

When live mode is enabled:
1. Creates named pipe at `/tmp/<random>/fritap_sharkfin`
2. Initializes PCAP writer with FIFO path instead of regular file
3. Blocks until Wireshark opens the pipe for reading
4. Writes PCAP packets to pipe as they're intercepted

**Error Handling** [friTap/ssl_logger.py:523-528]():
```python
try:
    self.pcap_obj.log_plaintext_payload(...)
except (BrokenPipeError, IOError):
    # Wireshark closed - gracefully shutdown
    self.detach_with_timeout(self.process)
    self.cleanup(...)
```

### Usage Workflow

**Step 1: Start friTap in live mode**
```bash
fritap -l -m com.example.app
```

**Output:**
```
[*] friTap live view on Wireshark
[*] Created named pipe for Wireshark live view to /tmp/tmpXXXXXX/fritap_sharkfin
[*] Now open this named pipe with Wireshark in another terminal: 
    sudo wireshark -k -i /tmp/tmpXXXXXX/fritap_sharkfin
[*] friTap will continue after the named pipe is ready....
```

**Step 2: Open Wireshark**
```bash
sudo wireshark -k -i /tmp/tmpXXXXXX/fritap_sharkfin
```

**Wireshark Flags:**
- `-k`: Start capture immediately
- `-i`: Specify capture interface (the named pipe)

**Step 3: Analyze traffic in real-time**
- Decrypted packets appear in Wireshark as they're intercepted
- Apply display filters as needed
- Save capture from Wireshark if desired

### Limitations and Notes

**Cannot combine with regular PCAP:**
- The `-l` (live) and `-p` (PCAP file) flags are mutually exclusive
- Warning shown if both specified [friTap/ssl_logger.py:207-208]()

**Pipe Behavior:**
- friTap blocks until Wireshark opens the pipe
- If Wireshark closes, friTap detects `BrokenPipeError` and shuts down gracefully
- Pipe is automatically cleaned up on exit

**Performance:**
- No disk I/O overhead
- Packets streamed directly from memory
- Suitable for long-running captures where disk space is limited

**Sources:** [friTap/ssl_logger.py:206-214](), [friTap/ssl_logger.py:371-378](), [friTap/ssl_logger.py:523-528]()

---

## Socket Trace Output

Socket tracing provides connection metadata useful for filtering and analyzing network traffic, particularly in full capture mode.

### Socket Trace Data Structure

friTap maintains two sets for tracking connections [friTap/ssl_logger.py:116-117]():

**Display Filter Set** (`traced_Socket_Set`):
- Contains full connection details for Wireshark display filters
- Includes: `src_addr`, `dst_addr`, `src_port`, `dst_port`, `ss_family`

**Scapy Filter Set** (`traced_scapy_socket_Set`):
- Contains address-only details for BPF filters
- Includes: `src_addr`, `dst_addr`, `ss_family`

### Data Collection

```mermaid
graph TB
    subgraph "SSL Function Interception"
        ReadHook[SSL_read Hook]
        WriteHook[SSL_write Hook]
    end
    
    subgraph "Socket Info Extraction"
        GetSockName[getsockname]
        GetPeerName[getpeername]
        FDInfo[File Descriptor<br/>Socket Info]
    end
    
    subgraph "Message Payload"
        SrcAddr[src_addr]
        SrcPort[src_port]
        DstAddr[dst_addr]
        DstPort[dst_port]
        Family[ss_family]
    end
    
    subgraph "Python Sets"
        DisplaySet[traced_Socket_Set<br/>With Ports]
        ScapySet[traced_scapy_socket_Set<br/>Address Only]
    end
    
    ReadHook --> GetSockName
    ReadHook --> GetPeerName
    WriteHook --> GetSockName
    WriteHook --> GetPeerName
    
    GetSockName --> FDInfo
    GetPeerName --> FDInfo
    
    FDInfo --> SrcAddr
    FDInfo --> SrcPort
    FDInfo --> DstAddr
    FDInfo --> DstPort
    FDInfo --> Family
    
    SrcAddr --> DisplaySet
    SrcPort --> DisplaySet
    DstAddr --> DisplaySet
    DstPort --> DisplaySet
    Family --> DisplaySet
    
    SrcAddr --> ScapySet
    DstAddr --> ScapySet
    Family --> ScapySet
```

**Socket Info Collection** [friTap/ssl_logger.py:477-491]():

```python
if self.full_capture or self.socket_trace:
    src_addr = get_addr_string(payload["src_addr"], payload["ss_family"])
    dst_addr = get_addr_string(payload["dst_addr"], payload["ss_family"])
    
    # For display filters (includes ports)
    display_filter_entry = {
        "src_addr": src_addr,
        "dst_addr": dst_addr,
        "src_port": payload["src_port"],
        "dst_port": payload["dst_port"],
        "ss_family": payload["ss_family"]
    }
    self.traced_Socket_Set.add(frozenset(display_filter_entry.items()))
    
    # For BPF filters (addresses only)
    scapy_filter_entry = {
        "src_addr": src_addr,
        "dst_addr": dst_addr,
        "ss_family": payload["ss_family"]
    }
    self.traced_scapy_socket_Set.add(frozenset(scapy_filter_entry.items()))
```

### Filter Generation

**BPF Filter Generation** [friTap/pcap.py:377-406](), [friTap/pcap.py:470-473]():

```python
@staticmethod
def get_filter_from_traced_sockets(traced_Socket_Set, filter_type="bpf"):
    filters = []
    for socket_info in traced_Socket_Set:
        socket_dict = dict(socket_info)
        src_addr = socket_dict.get("src_addr", "0.0.0.0")
        dst_addr = socket_dict.get("dst_addr", "0.0.0.0")
        
        if filter_type == "bpf":
            filter_part = f"(src host {src_addr} and dst host {dst_addr})"
        elif filter_type == "display":
            filter_part = f"ip.src == {src_addr} and ip.dst == {dst_addr}"
        
        filters.append(filter_part)
    
    return " or ".join(filters)
```

**Example BPF Filter:**
```
(src host 192.168.1.100 and dst host 93.184.216.34) or
(src host 192.168.1.100 and dst host 93.184.216.35) or
(src host 192.168.1.100 and dst host 172.217.14.206)
```

**Example Wireshark Display Filter:**
```
ip.src == 192.168.1.100 and ip.dst == 93.184.216.34 or
ip.src == 192.168.1.100 and ip.dst == 93.184.216.35 or
ip.src == 192.168.1.100 and ip.dst == 172.217.14.206
```

### Socket Trace Output Modes

**Console Output Mode** (`--socket_tracing` without path) [friTap/ssl_logger.py:494]():
```bash
fritap -m --socket_tracing com.example.app
```

Output shows traced connections:
```
[socket_trace] 192.168.1.100:54321 --> 93.184.216.34:443
[socket_trace] 192.168.1.100:54322 --> 93.184.216.35:443
[socket_trace] 192.168.1.100:54323 --> 172.217.14.206:443
```

**File Output Mode** (`--socket_tracing <path>`):
```bash
fritap -m --socket_tracing socket_trace.txt com.example.app
```

Writes traced socket information to file with generated filters.

### Integration with Full Capture

In full capture mode, socket trace data is used to filter the complete PCAP [friTap/pcap.py:412-456]():

1. **Capture Phase**: tcpdump/Scapy captures all traffic to `_capture.pcap`
2. **Trace Phase**: friTap collects socket information during SSL interception
3. **Filter Phase**: Generate BPF filter from traced sockets
4. **Reduction Phase**: Apply filter to reduce PCAP to application traffic only
5. **Output Phase**: Write filtered PCAP to final output file

**Usage Example:**
```bash
# Full capture with automatic filtering
fritap -m --full_capture -p filtered.pcap --socket_tracing com.example.app
```

This produces:
- `filtered.pcap`: Contains only traffic from traced connections
- Console output: Shows traced socket information during capture

**Sources:** [friTap/ssl_logger.py:477-559](), [friTap/pcap.py:377-474]()

---

## Integration with Analysis Tools

### Wireshark Integration

**Decrypting TLS with Key Log:**
1. Capture traffic: `fritap -k keys.log -p traffic.pcap -m app`
2. Open PCAP in Wireshark
3. Configure key log: **Edit → Preferences → Protocols → TLS → (Pre)-Master-Secret log filename**
4. Browse to `keys.log`
5. View decrypted traffic in "Decrypted TLS" or "Decrypted Application Data" layers

**Live Capture:**
```bash
# Terminal 1: Start friTap
fritap -l -m com.example.app

# Terminal 2: Start Wireshark
sudo wireshark -k -i /tmp/tmpXXXXXX/fritap_sharkfin
```

**Display Filters from Socket Trace:**
Copy the display filter output from socket trace mode and paste into Wireshark's filter bar.

### tcpdump Integration

**Post-Processing with tcpdump:**
```bash
# Generate filtered PCAP
tcpdump -r full_capture.pcap -w filtered.pcap \
  "(src host 192.168.1.100 and dst host 93.184.216.34)"
```

### tshark Integration

**Automated Analysis:**
```bash
# Extract TLS handshakes
tshark -r traffic.pcap -Y "tls.handshake" -T fields \
  -e frame.number -e ip.src -e ip.dst -e tls.handshake.type

# Export decrypted HTTP data
tshark -r traffic.pcap -o tls.keylog_file:keys.log -Y http \
  -T fields -e http.request.uri -e http.response.code
```

### Python/Scapy Integration

**Load PCAP for Analysis:**
```python
from scapy.all import rdpcap, TCP, IP

packets = rdpcap("traffic.pcap")
for pkt in packets:
    if TCP in pkt and pkt[TCP].dport == 443:
        print(f"Decrypted: {bytes(pkt[TCP].payload)}")
```

**Sources:** [README.md:73-107](), [friTap/pcap.py:377-474]()

---

