<!-- source: DeepWiki mcp.deepwiki.com · repo thewhiteh4t/nexfil · page 6 Output and Logging · fetched 2026-11-19 -->

# Output and Logging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/nexfil/cli.py](src/nexfil/cli.py)
- [src/nexfil/printer.py](src/nexfil/printer.py)
- [src/nexfil/write_log.py](src/nexfil/write_log.py)

</details>



This document details how the Nexfil system handles output formatting, result collection, and error logging. Nexfil provides rich output capabilities including colored console output, progress indicators, and automatic result saving. It also implements robust logging to track exceptions and system events during execution.

## 1. Console Output

Nexfil uses a structured console output system with color-coded messages to provide clear visual feedback to users. The output system is primarily implemented in the `printer.py` module.

### 1.1 Message Types

Nexfil uses four main types of console messages:

| Function | Purpose | Prefix | Color |
|----------|---------|--------|-------|
| `smsg()` | Success messages | `[+]` | Green |
| `wmsg()` | Warning messages | `[!]` | Yellow |
| `emsg()` | Error messages | `[-]` | Red |
| `pprog()` | Progress indicators | `[>]` | Green |

In addition, the `clout()` function is used specifically for displaying found URLs with highlighted domains.

```mermaid
graph LR
    subgraph "Console Output Functions"
        smsg["smsg()"]
        wmsg["wmsg()"]
        emsg["emsg()"]
        pprog["pprog()"]
        clout["clout()"]
    end
    
    smsg --> |"Green [+]"| Console["Console"]
    wmsg --> |"Yellow [!]"| Console
    emsg --> |"Red [-]"| Console
    pprog --> |"Progress counter"| Console
    clout --> |"Highlighted URL"| Console
    clout --> |"Add to"| found["share.found list"]
```

Sources: [src/nexfil/printer.py:10-43]()

### 1.2 Example Output

The system displays various types of information during execution:

1. Banner and metadata at startup
2. Configuration information (target, timeout, proxy settings)
3. Progress updates during scanning
4. Found profile URLs as they're discovered
5. Summary statistics when completed

```mermaid
sequenceDiagram
    participant User
    participant CLI as "CLI Interface"
    participant Printer as "printer.py functions"
    participant Console as "Terminal Output"
    
    CLI->>Printer: print_banner()
    Printer->>Console: Display tool banner
    CLI->>Printer: smsg("Target: username", "+")
    Printer->>Console: Show target information
    CLI->>Printer: smsg("Timeout: 10 secs", "+")
    Printer->>Console: Show timeout setting
    CLI->>Printer: wmsg("Finding Profiles...")
    Printer->>Console: Display scanning status
    loop For each URL tested
        CLI->>Printer: pprog(counter)
        Printer->>Console: Update progress counter
    end
    Note over User,Console: When profile found
    CLI->>Printer: clout(found_url)
    Printer->>Console: Show highlighted URL
    Note over User,Console: After completion
    CLI->>Printer: smsg("Completed In: time", ">")
    CLI->>Printer: smsg("Total Profiles Found: count", ">")
    Printer->>Console: Display summary statistics
```

Sources: [src/nexfil/cli.py:147-165](), [src/nexfil/cli.py:357-361]()

## 2. Result Collection and Storage

Nexfil maintains an organized system for collecting and storing results throughout the scanning process.

### 2.1 In-Memory Result Collection

The system uses shared state variables in the `share.py` module to track:

- Found profiles (`share.found`)
- URLs that timed out (`share.timedout`)
- URLs that generated errors (`share.errors`)

These lists are updated asynchronously as the scanning tasks execute.

```mermaid
graph TD
    subgraph "Result Collection"
        query["query() function"]
        clout["clout() function"]
    end
    
    subgraph "Shared State (share.py)"
        found["found list"]
        timedout["timedout list"]
        errors["errors list"]
        counter["COUNTER variable"]
    end
    
    query -->|"Success"| clout
    clout -->|"Add URL"| found
    query -->|"TimeoutError"| timedout
    query -->|"ClientError/WebDriverException"| errors
    query -->|"Increment"| counter
```

Sources: [src/nexfil/cli.py:168-224](), [src/nexfil/printer.py:10-20]()

### 2.2 Automatic Result Saving

When Nexfil completes execution, it automatically saves results to a text file if any profiles were found. This functionality is implemented in the `autosave()` function.

- File location: `~/.local/share/nexfil/dumps/`
- Filename format: 
  - Single username mode: `username_timestamp.txt`
  - List/file mode: `session_timestamp.txt`

The file contains:
- Tool version
- Username(s) scanned
- Start and end timestamps
- Statistics (hits, timeouts, errors)
- Complete list of found URLs

```mermaid
graph TD
    subgraph "cli.py"
        main["main() function"]
        cli["cli() function"]
        autosave["autosave() function"]
    end
    
    subgraph "Shared State"
        found["share.found"]
        timedout["share.timedout"]
        errors["share.errors"]
    end
    
    cli -->|"Execution complete"| decision{"Found profiles?"}
    decision -->|"Yes"| autosave
    decision -->|"No"| exit["Exit"]
    
    found --> autosave
    timedout --> autosave
    errors --> autosave
    
    autosave -->|"Write to"| file["Output File"]
```

Sources: [src/nexfil/cli.py:227-253](), [src/nexfil/cli.py:364-367]()

## 3. Error Handling and Logging

Nexfil implements a robust logging system to track exceptions and important events during execution.

### 3.1 Exception Handling

The system handles various types of exceptions that can occur during scanning:

1. **Timeout Exceptions**: When a request exceeds the configured timeout
2. **Client Errors**: HTTP client-related errors
3. **WebDriver Exceptions**: Errors from headless browser automation
4. **Keyboard Interrupts**: When the user terminates execution

All exceptions are:
1. Added to appropriate tracking lists 
2. Logged to the exception log file
3. In some cases, displayed to the user

```mermaid
graph TD
    subgraph "Exception Handling"
        query["query() function"]
        cli["cli() function"]
    end
    
    subgraph "Exception Types"
        timeout["asyncio.exceptions.TimeoutError"]
        client["aiohttp.ClientError"]
        driver["WebDriverException"]
        keyboard["KeyboardInterrupt"]
    end
    
    query --> timeout
    query --> client
    query --> driver
    cli --> keyboard
    
    timeout -->|"Log + Add to"| timedout["share.timedout"]
    client -->|"Log + Add to"| errors["share.errors"]
    driver -->|"Log + Add to"| errors
    keyboard -->|"Log + Exit"| exit["System Exit"]
```

Sources: [src/nexfil/cli.py:213-221](), [src/nexfil/cli.py:369-374]()

### 3.2 Logging System

Nexfil uses Python's built-in `logging` module to maintain a detailed log of system events and exceptions.

- **Log file location**: `~/.local/share/nexfil/exceptions.log`
- **Log level**: INFO
- **Log format**: `[timestamp] : message`

The `log_writer()` function in `write_log.py` provides a consistent interface for logging throughout the application.

```mermaid
graph LR
    subgraph "Logging Sources"
        query["query() function"]
        cli["cli() function"]
        update["chk_update() function"]
        other["Other functions"]
    end
    
    subgraph "Logging System"
        log_writer["log_writer() function"]
    end
    
    query -->|"Exception details"| log_writer
    cli -->|"Start/End events"| log_writer
    update -->|"Update errors"| log_writer
    other -->|"Various events"| log_writer
    
    log_writer -->|"Write to"| log_file["exceptions.log"]
```

Sources: [src/nexfil/write_log.py:5-13](), [src/nexfil/cli.py:315](), [src/nexfil/cli.py:368]()

### 3.3 Common Logged Events

The system logs various types of events:

| Event Type | Description | Examples |
|------------|-------------|----------|
| System Events | General operational events | Start/end of execution |
| Exceptions | Runtime errors | Timeouts, HTTP errors |
| Configuration | System configuration | Proxy usage notification |
| User Actions | User-triggered events | Keyboard interrupts |

Sources: [src/nexfil/cli.py:315](), [src/nexfil/cli.py:368-373](), [src/nexfil/cli.py:213-221](), [src/nexfil/cli.py:273-275]()

## 4. Output and Logging Flow

The overall flow of output and logging in Nexfil can be visualized as follows:

```mermaid
graph TD
    start["Start Execution"] --> banner["Display Banner"]
    banner --> config["Show Configuration"]
    config --> scan["Begin Scanning"]
    
    scan --> progress["Update Progress"]
    scan --> result{"URL Result"}
    
    result -->|"Found"| found_url["Display URL + Add to found list"]
    result -->|"Timeout"| timeout["Add to timedout list + Log"]
    result -->|"Error"| error["Add to errors list + Log"]
    
    found_url & timeout & error --> more{"More URLs?"}
    more -->|"Yes"| scan
    more -->|"No"| summary["Display Summary Statistics"]
    
    summary --> has_found{"Found any profiles?"}
    has_found -->|"Yes"| save["Save results to file"]
    has_found -->|"No"| complete["Complete execution"]
    save --> complete
    
    complete --> end["End Execution + Log"]
```

Sources: [src/nexfil/cli.py:313-374]()

## 5. Output File Structure

The output files generated by Nexfil follow a consistent structure:

```
nexfil v1.0.6
----------------------------------------
Username : username
Start Time : Mon Jan 01 12:34:56 2023
End Time : Mon Jan 01 12:36:45 2023
Total Hits : 15
Total Timeouts : 3
Total Errors : 2

URLs : 

https://example.com/username
https://another-site.com/user/username
...
----------------------------------------
```

Sources: [src/nexfil/cli.py:236-252]()

## 6. Integration with Command Line Interface

For more information about how output and logging integrate with the command line interface, see [Command Line Interface](#3).

Sources: [src/nexfil/cli.py:313-374]()

---

