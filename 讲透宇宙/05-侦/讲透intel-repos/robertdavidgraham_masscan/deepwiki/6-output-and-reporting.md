<!-- source: DeepWiki mcp.deepwiki.com · repo robertdavidgraham/masscan · page 6 Output and Reporting · fetched 2026-11-19 -->

# Output and Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/in-binary.c](src/in-binary.c)
- [src/masscan.h](src/masscan.h)
- [src/out-binary.c](src/out-binary.c)
- [src/out-redis.c](src/out-redis.c)
- [src/output.c](src/output.c)
- [src/output.h](src/output.h)

</details>



The Output and Reporting system in masscan handles how scan results are processed, formatted, and written to various destinations. This system is responsible for saving results in multiple formats (XML, JSON, binary, etc.), transmitting results to external systems like Redis, and providing real-time output to the console.

## Architecture Overview

Masscan's output system uses a plugin-based architecture that allows different output formats to operate through a common interface. Each output format implements a set of functions for initialization, record writing, and cleanup.

### Output System Flow

```mermaid
graph TD
    Results["Scan Results"] --> OutputReportFn["output_report_status()/output_report_banner()"]
    OutputReportFn --> FormatHandler["Format-Specific Functions"]
    FormatHandler --> FileOut["File Output"]
    FormatHandler --> RedisOut["Redis Output"]
    FileOut --> RotationCheck["File Rotation"]
    
    subgraph "Main Output Flow"
        OutputReportFn
        FormatHandler
        FileOut
        RedisOut
        RotationCheck
    end
    
    class Results,OutputReportFn,FormatHandler,FileOut,RedisOut,RotationCheck note
```

Sources: [src/output.c:732-769](), [src/output.c:868-937]()

### Core Data Structures

The output system is built around two main structures:

```mermaid
classDiagram
    class Output {
        FILE* fp
        const OutputType* funcs
        unsigned format
        time_t when_scan_started
        unsigned is_virgin_file: 1
        struct rotate {...}
        unsigned is_banner: 1
        unsigned is_interactive: 1
        unsigned is_show_open: 1
        unsigned is_show_closed: 1
        struct counts {...}
        struct redis {...}
    }
    
    class OutputType {
        const char* file_extension
        void* (*create)(struct Output*)
        void (*open)(struct Output*, FILE*)
        void (*close)(struct Output*, FILE*)
        void (*status)(struct Output*, FILE*, time_t, int, ipaddress, unsigned, unsigned, unsigned, unsigned)
        void (*banner)(struct Output*, FILE*, time_t, ipaddress, unsigned, unsigned, enum ApplicationProtocol, unsigned, const unsigned char*, unsigned)
    }
    
    Output "1" *-- "1" OutputType : uses
```

Sources: [src/output.h:46-130](), [src/output.h:27-41]()

## Supported Output Formats

Masscan offers a variety of output formats to suit different use cases:

| Format | Enum Value | Command Option | Description |
|--------|------------|----------------|-------------|
| Interactive | `Output_Interactive` | `--interactive` | Live output to console (default) |
| Binary | `Output_Binary` | `-oB` | Efficient binary format (native) |
| XML | `Output_XML` | `-oX` | Standard XML format |
| JSON | `Output_JSON` | `-oJ` | JSON format |
| NDJSON | `Output_NDJSON` | `-oD` | Newline-delimited JSON |
| Grepable | `Output_Grepable` | `-oG` | Grep-friendly text format |
| Redis | `Output_Redis` | `--redis` | Output to Redis server |
| Unicornscan | `Output_Unicornscan` | `-oU` | Unicornscan-compatible format |
| Certs | `Output_Certs` | N/A | Certificate output format |
| Hostonly | `Output_Hostonly` | `-oH` | Only outputs host information |
| None | `Output_None` | `--output-format none` | Discards all output |

Sources: [src/masscan.h:49-66](), [src/output.c:420-458]()

### Format Selection and Registration

When an output structure is created, the appropriate output format handler is selected based on the format specified in the configuration:

```
switch (out->format) {
case Output_List:
    out->funcs = &text_output;
    break;
case Output_XML:
    out->funcs = &xml_output;
    break;
case Output_JSON:
    out->funcs = &json_output;
    break;
...
```

Sources: [src/output.c:420-458]()

## Binary Format (Native)

The binary format is masscan's native output format, optimized for efficiency and completeness. It uses a type-length-value (TLV) structure:

1. **Type field** (1+ bytes): Indicates record type (open port, closed port, banner)
2. **Length field** (1+ bytes): Size of the data portion
3. **Data**: Record contents including timestamp, IP, port, etc.

Binary records can be read back with `--readscan` to convert to other formats or filter results after scanning.

**Record Types:**
- `Out_Open2` (6): Open port (IPv4)
- `Out_Closed2` (7): Closed port (IPv4)
- `Out_Banner9` (9): Banner information (IPv4)
- `Out_Open6` (10): Open port (IPv6)
- `Out_Closed6` (11): Closed port (IPv6)
- `Out_Banner6` (13): Banner information (IPv6)

Sources: [src/out-binary.c:102-211](), [src/out-binary.c:293-355](), [src/in-binary.c:583-627]()

## File Management

### File Rotation

Masscan can automatically rotate output files based on time intervals or size limits:

```mermaid
flowchart TD
    Write["Writing Output"] --> Check["Check Rotation Needed?"]
    Check -->|Yes| Do["output_do_rotate()"]
    Check -->|No| Continue["Continue Writing"]
    
    Do --> Flush["Flush Current File"]
    Flush --> Rename["Rename with Timestamp"]
    Rename --> New["Create New File"]
    New --> Headers["Write Format Headers"]
    Headers --> Continue
```

Sources: [src/output.c:509-650](), [src/output.c:654-665]()

File rotation works in these steps:
1. Check if rotation is needed (time elapsed or file size exceeded)
2. Flush any pending output to the current file
3. Rename the current file with a timestamp or sequential index
4. Create a new file with the original name
5. Write format-specific headers to the new file

The rotation system is designed to be robust—if the rotation directory doesn't exist, the program continues writing to the current file and logs errors rather than failing.

### File Naming

When rotation occurs, files are renamed using this pattern:
- For time-based rotation: `YYMMDD-HHMMSS-filename`
- For size-based rotation: `filename-XXXXX.ext`

Sources: [src/output.c:571-603]()

## Redis Integration

Masscan can output results directly to a Redis server for real-time processing or integration with other systems:

```mermaid
graph TD
    Connect["Connect to Redis"] --> Auth["Authenticate (if password set)"]
    Auth --> Ping["Send PING"]
    Ping --> Send["Send Scan Results"]
    Send --> Queue["Queue Management"]
    
    subgraph "Redis Operations"
        Send -->|"SADD host ip"| AddHost["Add IP to hosts"]
        Send -->|"SADD ip port/proto"| AddPort["Add port to IP"]
        Send -->|"SADD ip:port details"| AddDetails["Add scan details"]
    end
```

Sources: [src/out-redis.c:149-192](), [src/out-redis.c:220-316]()

The Redis output mode:
1. Opens a TCP connection to the specified Redis server
2. Authenticates if a password is provided
3. Verifies connection with PING/PONG
4. For each result, sends multiple SADD commands to organize data
5. Manages response queue to ensure reliable delivery

## Output Creation and Processing Flow

### Initialization

When a scan starts, one `Output` structure is created per receive thread:

1. Allocate and initialize the output structure
2. Copy configuration options from the main masscan configuration
3. Link the appropriate output format handler
4. Open the output file (if applicable)
5. Set up rotation schedule (if enabled)

Sources: [src/output.c:376-501]()

### Result Reporting

Two primary functions handle reporting of scan results:

1. `output_report_status`: Reports port status (open/closed)
   - Filters based on configured options (show open/closed)
   - Updates statistics
   - Writes format-specific status record

2. `output_report_banner`: Reports service banner information
   - Normalizes banner data to escape problematic characters
   - Updates statistics
   - Writes format-specific banner record

Both functions check if file rotation is needed before writing output.

Sources: [src/output.c:732-848](), [src/output.c:868-937]()

### Banner Normalization

Service banners may contain control characters, HTML tags, or other problematic content. The `normalize_string` function ensures banner data is suitable for output by escaping non-printable characters:

```
const char *normalize_string(const unsigned char *px, size_t length,
                             char *buf, size_t buf_len)
```

Sources: [src/output.c:130-157]()

## Configuration Options

The output system is configured through several options in the masscan configuration structure:

```c
struct OutputStuff {
    enum OutputFormat format;
    char filename[256];
    char stylesheet[256];
    unsigned is_append: 1;
    bool is_status_ndjson;
    unsigned is_show_open: 1;
    unsigned is_show_closed: 1;
    unsigned is_show_host: 1;
    unsigned is_reason: 1;
    unsigned is_interactive: 1;
    unsigned is_status_updates: 1;
    struct {
        unsigned timeout;
        unsigned offset;
        uint64_t filesize;
        char directory[256];
    } rotate;
}
```

Sources: [src/masscan.h:269-369]()

## Usage Examples

Examples of common output configurations:

```
# Output to XML file
masscan -p 80,443 10.0.0.0/8 -oX scan-results.xml

# Output to binary file with hourly rotation
masscan -p 1-65535 192.168.0.0/16 -oB scan-results.scan --rotate-time 3600 --rotate-dir ./archives

# Output to Redis server
masscan -p 22,80,443 10.0.0.0/8 --redis 192.168.1.100:6379 --redis-password mysecret

# Output both to console and JSON file
masscan -p 80 192.168.0.0/24 -oJ scan-results.json --interactive

# Output only open ports in grepable format
masscan -p 1-1024 10.0.0.0/24 -oG results.grep --open
```

## Implementation of Output Formats

Each output format implements the `OutputType` interface with these functions:

- `open`: Writes format-specific headers
- `close`: Writes format-specific footers
- `status`: Reports port status in the specific format
- `banner`: Reports banner information in the specific format

The format implementations are registered in the output system:

```c
const struct OutputType binary_output = {
    "scan",
    0,
    binary_out_open,
    binary_out_close,
    binary_out_status,
    binary_out_banner,
};
```

Sources: [src/out-binary.c:360-367](), [src/out-redis.c:342-349]()

## Conclusion

The Output and Reporting system in masscan provides flexible options for recording scan results in various formats. Its plugin architecture allows for easy extension with new output formats, while features like file rotation and Redis integration support both long-running scans and integration with other systems.

To read scan results stored in binary format, use the `--readscan` option, which can convert binary output to any other supported format:

```
masscan --readscan previous-scan.scan -oX converted-results.xml
```

---

