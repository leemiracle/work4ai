<!-- source: DeepWiki mcp.deepwiki.com · repo thewhiteh4t/nexfil · page 7 Advanced Features · fetched 2026-11-19 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [src/nexfil/cli.py](src/nexfil/cli.py)

</details>



This document provides an in-depth overview of Nexfil's advanced features that enhance its functionality beyond basic username searches. These features include proxy configuration, batch processing of multiple usernames, and other operational capabilities that improve the tool's flexibility and efficiency in OSINT investigations.

For basic usage information, see [Overview](#1) and [Command Line Interface](#3). For details on the core testing methods, refer to [URL Testing Methods](#5).

## 1. Proxy Configuration

Nexfil supports HTTP and HTTPS proxies to route requests through alternative network paths. This capability is useful for:

- Avoiding IP-based rate limiting
- Accessing geo-restricted platforms
- Maintaining anonymity during OSINT operations

### 1.1 Proxy Command Line Arguments

The following command line arguments control proxy functionality:

| Argument | Description | Default |
|----------|-------------|---------|
| `-pm` | Proxy mode (`single` or `file`) | `single` |
| `-proto` | Proxy protocol (`http` or `https`) | `http` |
| `-ph` | Proxy hostname | None |
| `-pp` | Proxy port | None |

When both `-ph` and `-pp` are provided, proxy functionality is enabled automatically.

### 1.2 Proxy Implementation

```mermaid
sequenceDiagram
    participant "User" as user
    participant "CLI" as cli
    participant "Connection Manager" as conn
    participant "Test Methods" as methods
    participant "Website" as web

    user->>cli: nexfil -u username -ph proxy.example.com -pp 8080
    cli->>cli: Set USE_PROXY = True
    cli->>cli: Display proxy configuration
    cli->>conn: Initialize session with proxy
    conn->>methods: Pass proxy URL to test methods
    
    loop For each website
        methods->>web: Send request via proxy
        web-->>methods: Return response
    end
```

Proxy configuration is processed in the CLI module and then passed to each test method. When a proxy is configured, Nexfil logs this information for troubleshooting purposes.

Sources: [src/nexfil/cli.py:12-15](), [src/nexfil/cli.py:43-45](), [src/nexfil/cli.py:168-172](), [src/nexfil/cli.py:268-276]()

## 2. Batch Processing

Nexfil offers multiple ways to process multiple usernames in a single execution, saving time when conducting investigations across multiple potential identities.

### 2.1 Batch Processing Modes

```mermaid
graph TD
    A["Start Nexfil"] --> B{"Choose Mode"}
    
    B -->|"-u username"| C["Single Mode"]
    B -->|"-l user1,user2,user3"| D["List Mode"]
    B -->|"-f usernames.txt"| E["File Mode"]
    
    C --> F["Process Single Username"]
    D --> G["Split Comma-Separated List"]
    G --> H["Process Each Username"]
    E --> I["Read Usernames from File"]
    I --> J["Process Each Username"]
    
    F & H & J --> K["Save Results"]
```

### 2.2 Single Username Mode

The most basic mode processes a single username:

```
nexfil -u username
```

### 2.3 Multiple Username Mode

Process multiple comma-separated usernames:

```
nexfil -l "user1,user2,user3"
```

This mode:
1. Parses the comma-separated list
2. Processes each username sequentially
3. Combines results in a single output file

### 2.4 File Input Mode

Process usernames from a file (one username per line):

```
nexfil -f usernames.txt
```

The file processing:
1. Reads each line from the specified file
2. Strips whitespace
3. Processes each username sequentially

Sources: [src/nexfil/cli.py:6-8](), [src/nexfil/cli.py:85-105](), [src/nexfil/cli.py:329-348]()

## 3. Runtime Configuration

### 3.1 Timeout Settings

Set custom timeout values for network requests using the `-t` parameter:

```
nexfil -u username -t 15
```

This value (in seconds) controls:
- Socket connection timeout
- Socket read timeout
- Headless browser operations timeout

Default timeout is 10 seconds if not specified.

```mermaid
graph LR
    A["CLI Timeout Parameter"] --> B["aiohttp.ClientTimeout"]
    A --> C["Headless Browser Timeout"]
    
    B --> D["Socket Connect Timeout"]
    B --> E["Socket Read Timeout"]
    
    D & E & C --> F["Error Handling"]
    F --> G["Timeout Lists"]
    F --> H["Log Writer"]
```

Sources: [src/nexfil/cli.py:9](), [src/nexfil/cli.py:265](), [src/nexfil/cli.py:214-215]()

### 3.2 Update Checking

Nexfil includes a mechanism to check for new versions:

```
nexfil -U
```

This feature:
1. Fetches metadata from the GitHub repository
2. Compares the current version with the latest version
3. Notifies the user if an update is available

Sources: [src/nexfil/cli.py:11](), [src/nexfil/cli.py:53-70]()

## 4. Result Management

### 4.1 Automatic Result Saving

Nexfil automatically saves results to a file in the user's local data directory:

| Mode | Filename Format |
|------|-----------------|
| Single username | `username_timestamp.txt` |
| List/File mode | `session_timestamp.txt` |

The saved file includes:
- Tool version
- Username(s) processed
- Start and end times
- Total hits, timeouts, and errors
- All discovered profile URLs

For Linux systems, results are saved to `$HOME/.local/share/nexfil/dumps/`
For Windows systems, results are saved to the current working directory.

### 4.2 Output Structure

```
nexfil v1.0.6
----------------------------------------
Username : username
Start Time : Sun Jan 21 12:34:56 2024
End Time : Sun Jan 21 12:35:15 2024
Total Hits : 42
Total Timeouts : 3
Total Errors : 5

URLs : 

https://example.com/username
https://another-site.com/user/username
...
----------------------------------------
```

Sources: [src/nexfil/cli.py:138-142](), [src/nexfil/cli.py:227-253](), [src/nexfil/cli.py:364-367]()

## 5. Error Handling and Logging

Nexfil includes comprehensive error handling and logging mechanisms to maintain a record of issues encountered during execution.

### 5.1 Exception Logging

All exceptions are logged to `$HOME/.local/share/nexfil/exceptions.log`. This includes:
- Network errors
- Timeouts
- Headless browser exceptions
- File handling errors

This logging facilitates troubleshooting when running batch operations or when using proxy configurations.

```mermaid
graph TD
    A["Exception Occurs"] --> B{"Exception Type"}
    
    B -->|"TimeoutError"| C["Add to timeouts list"]
    B -->|"ClientError"| D["Add to errors list"]
    B -->|"WebDriverException"| E["Add to errors list"]
    
    C & D & E --> F["Write to log file"]
    F --> G["Continue processing"]
    
    H["Program End"] --> I["Display Statistics"]
    I --> J["Save Results"]
```

Sources: [src/nexfil/cli.py:138](), [src/nexfil/cli.py:214-221](), [src/nexfil/cli.py:365-373]()

## 6. Planned Features

According to the project documentation, several advanced features are planned for future releases:

1. **Enhanced Proxy Support**: The existing `-pm file` option suggests planned support for using multiple proxies from a file.

2. **Additional Output Formats**: JSON and CSV file formats for easier integration with other tools and better data analysis.

3. **Tor Support**: Integration with the Tor network for enhanced anonymity during OSINT operations.

Sources: [README.md:41-47]()

These advanced features make Nexfil a versatile and powerful tool for OSINT investigations, providing flexibility in how searches are conducted, managing network requests through proxies, and efficiently handling results from multiple platforms.

---

