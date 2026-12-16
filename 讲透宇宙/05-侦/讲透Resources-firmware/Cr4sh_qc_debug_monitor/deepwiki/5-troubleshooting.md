<!-- source: DeepWiki mcp.deepwiki.com · repo Cr4sh/qc_debug_monitor · page 5 Troubleshooting · fetched 2026-11-16 -->

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.MD](README.MD)
- [qc_debug_monitor.py](qc_debug_monitor.py)

</details>



This page provides solutions for common issues encountered when using the QC Debug Monitor tool. For information about installation and setup, see [Installation and Setup](#1.1). For command-line interface details, see [Command-Line Interface](#1.2).

## Common Connection Issues

When connecting to Qualcomm modems via the DIAG protocol, several issues may arise that prevent proper communication.

### Serial Port Access Problems

```mermaid
flowchart TD
    Start["Connection Attempt"] --> Check1{"Serial Port\nAccessible?"}
    Check1 -->|No| Permission["Permission Denied\n(Error 13)"]
    Check1 -->|Yes| Check2{"Correct\nDevice Path?"}
    Check2 -->|No| NoDevice["Device Not Found\n(Error 2)"]
    Check2 -->|Yes| Check3{"Correct\nBaudrate?"}
    Check3 -->|No| Timeout["Command Timeout\n(VERNO_F reply timeout)"]
    Check3 -->|Yes| Success["Successful Connection\n[+] Device model: xxx\n[+] Revision: xxx"]
    
    Permission --> Fix1["Run with sudo or\nadd user to dialout group"]
    NoDevice --> Fix2["Check device path with\nls /dev/tty*"]
    Timeout --> Fix3["Try different baudrate\n(-b option)"]
```

Sources: [qc_debug_monitor.py:140-162](), [qc_debug_monitor.py:297-318]()

#### Permission Issues
- **Symptom**: "Permission denied" error when opening the serial port
- **Solution**: Run the tool with sudo privileges or add your user to the dialout group:
  ```bash
  sudo usermod -a -G dialout $USER
  ```
  (Requires logout/login to take effect)

#### Device Path Issues
- **Symptom**: "No such file or directory" error
- **Solution**: Verify the correct device path using:
  ```bash
  ls /dev/tty*
  ```
  Common paths include `/dev/ttyUSB0`, `/dev/ttyACM0`, or `/dev/ttyHS0` depending on your hardware

#### Baudrate Issues
- **Symptom**: "VERNO_F reply timeout" error
- **Solution**: Try different baudrates with the `-b` option. The default is 115200, but some modems use different rates:
  ```bash
  sudo qc_debug_monitor.py -d /dev/ttyUSB0 -b 9600
  ```

Sources: [qc_debug_monitor.py:297-318](), [README.MD:24-26]()

## Message Decoding Issues

### Terse Message Problems

```mermaid
flowchart TD
    Start["Terse Message Received"] --> Check1{"Hash DB\nSpecified?"}
    Check1 -->|No| NoHashDB["Terse Messages\nNot Decoded"]
    Check1 -->|Yes| Check2{"Hash Found\nin Database?"}
    Check2 -->|No| NotFound["Hash Not Found\nMessage Not Decoded"]
    Check2 -->|Yes| Check3{"Format String\nError?"}
    Check3 -->|Yes| FormatError["EXT_MSG_TERSE_F format\nstring error"]
    Check3 -->|No| Success["Successfully Decoded\nTerse Message"]
    
    NoHashDB --> Fix1["Use -a option with\nhash database file"]
    NotFound --> Fix2["Update hash database\nor use -t to show raw hashes"]
    FormatError --> Fix3["Check hash database\nfor correct format strings"]
```

Sources: [qc_debug_monitor.py:605-631](), [qc_debug_monitor.py:633-645]()

#### Missing Hash Database
- **Symptom**: Terse messages not appearing in output
- **Solution**: Download the hash database file and specify it with the `-a` option:
  ```bash
  sudo qc_debug_monitor.py -d /dev/ttyUSB0 -a hash_db.txt
  ```
  The hash database can be downloaded from the link in the README.

#### Hash Not Found
- **Symptom**: Some terse messages still not decoded
- **Solution**: Use the `-t` option to show undecoded terse messages:
  ```bash
  sudo qc_debug_monitor.py -d /dev/ttyUSB0 -a hash_db.txt -t
  ```
  This will display raw hash values and arguments for messages not found in the database.

#### Format String Errors
- **Symptom**: Error messages like "EXT_MSG_TERSE_F format string error"
- **Solution**: This indicates an issue with the format string in the hash database. Check if the hash database entry has the correct number of format specifiers for the arguments provided.

Sources: [qc_debug_monitor.py:605-631](), [README.MD:36-46]()

## Subsystem Filtering Issues

### Missing Subsystem Messages

```mermaid
flowchart TD
    Start["Debug Messages"] --> Check1{"Subsystem Filter\nSpecified?"}
    Check1 -->|Yes| Check2{"Correct SSID\nFormat?"}
    Check1 -->|No| AllMessages["All Known Subsystems\nMessages Displayed"]
    Check2 -->|No| FormatError["Bad subsystems list\nerror"]
    Check2 -->|Yes| Check3{"SSID Range\nValid?"}
    Check3 -->|No| NoMessages["No Messages\nDisplayed"]
    Check3 -->|Yes| FilteredMessages["Filtered Subsystem\nMessages Displayed"]
    
    FormatError --> Fix1["Use correct format:\n0xXXXX or 0xXXXX:0xYYYY"]
    NoMessages --> Fix2["Use --find-subsystems\nto discover valid SSIDs"]
```

Sources: [qc_debug_monitor.py:819-848](), [qc_debug_monitor.py:480-528]()

#### Incorrect Subsystem Format
- **Symptom**: "Bad subsystems list" error
- **Solution**: Use the correct format for specifying subsystems:
  ```bash
  # Single subsystem
  sudo qc_debug_monitor.py -d /dev/ttyUSB0 -s 0x251d
  
  # Range of subsystems
  sudo qc_debug_monitor.py -d /dev/ttyUSB0 -s "0x251c:0x25e4"
  
  # Multiple ranges
  sudo qc_debug_monitor.py -d /dev/ttyUSB0 -s "0x1388:0x1450 0x251c:0x25e4"
  ```

#### No Messages for Specified Subsystem
- **Symptom**: No messages displayed despite specifying subsystems
- **Solution**: The specified subsystem ID might not be valid for your modem. Use the `--find-subsystems` option to discover valid subsystem IDs:
  ```bash
  sudo qc_debug_monitor.py -d /dev/ttyUSB0 --find-subsystems
  ```
  Then use the discovered ranges with the `-s` option.

Sources: [qc_debug_monitor.py:480-528](), [README.MD:57-85]()

## Output and Logging Issues

### File Output Problems

```mermaid
sequenceDiagram
    participant User as "User"
    participant QCM as "QC Debug Monitor"
    participant OS as "Operating System"
    participant Files as "Log Files"
    
    User->>QCM: Start with -o option
    QCM->>OS: Check if file exists
    OS-->>QCM: File exists status
    alt File exists
        QCM->>OS: Delete old file
        QCM->>OS: Create new file
    else File doesn't exist
        QCM->>OS: Create new file
    end
    QCM->>Files: Write log messages
    
    User->>QCM: Start with -u option
    QCM->>OS: Check if directory exists
    alt Directory doesn't exist
        QCM->>User: Error: Directory not found
    else Directory exists
        QCM->>Files: Create separate files per subsystem
        QCM->>Files: Write subsystem-specific logs
    end
```

Sources: [qc_debug_monitor.py:240-254](), [qc_debug_monitor.py:546-566]()

#### Output File Permission Issues
- **Symptom**: Unable to write to output file
- **Solution**: Ensure you have write permissions for the specified output file path:
  ```bash
  # Check if directory is writable
  touch /path/to/directory/test && rm /path/to/directory/test
  
  # If not, change permissions or use a different location
  sudo chmod 755 /path/to/directory
  ```

#### Output Directory Issues
- **Symptom**: No subsystem-specific log files created
- **Solution**: Ensure the specified output directory exists and is writable:
  ```bash
  # Create directory if it doesn't exist
  mkdir -p /path/to/output/dir
  
  # Set appropriate permissions
  chmod 755 /path/to/output/dir
  ```

Sources: [qc_debug_monitor.py:546-566](), [README.MD:28-30]()

## Background Process Issues

```mermaid
stateDiagram-v2
    [*] --> Running: Start with --daemon
    Running --> Stopped: Use --stop
    Running --> Orphaned: Abnormal termination
    Stopped --> [*]
    Orphaned --> CleanupNeeded
    CleanupNeeded --> [*]: Delete PID file
    
    note right of Running
        PID stored in temp file
    end note
    
    note right of Orphaned
        PID file exists but
        process not running
    end note
```

Sources: [qc_debug_monitor.py:705-764](), [qc_debug_monitor.py:55-100]()

### Daemon Mode Problems
- **Symptom**: Unable to start in daemon mode
- **Solution**: Ensure you have permissions to write to the temporary directory:
  ```bash
  # Check if temp directory is writable
  touch /tmp/test && rm /tmp/test
  ```

### Stopping Background Process
- **Symptom**: "Background process is not running" message when using `--stop`
- **Solution**: The PID file might be missing or the process might have terminated abnormally. Check if the process is still running:
  ```bash
  # Find QC Debug Monitor processes
  ps aux | grep qc_debug_monitor
  
  # If process exists but --stop doesn't work, kill manually
  kill -INT <pid>
  
  # Clean up orphaned PID file
  rm /tmp/diag_msg.pid
  ```

Sources: [qc_debug_monitor.py:705-764](), [README.MD:40-42]()

## Performance and Resource Issues

### High CPU Usage

- **Symptom**: The tool consumes excessive CPU resources
- **Solution**: This is often due to a high volume of debug messages. Try filtering to specific subsystems of interest:
  ```bash
  # Example: Monitor only LTE RRC messages
  sudo qc_debug_monitor.py -d /dev/ttyUSB0 -s 0x251d
  ```

### Memory Usage Growth

- **Symptom**: The tool's memory usage grows over time
- **Solution**: This can happen when capturing a large volume of messages. Consider:
  1. Using output files instead of keeping everything in memory
  2. Running for shorter periods
  3. Filtering to specific subsystems

Sources: [qc_debug_monitor.py:819-848](), [README.MD:34-35]()

## Troubleshooting Diagram

```mermaid
flowchart TD
    Start["Start QC Debug Monitor"] --> Connection{"Connection\nIssues?"}
    Connection -->|Yes| ConnectionFix["Check Serial Port\nPermissions & Settings"]
    Connection -->|No| Decoding{"Message Decoding\nIssues?"}
    
    Decoding -->|Yes| DecodingCheck{"Terse Messages?"}
    Decoding -->|No| Subsystems{"Subsystem\nFiltering Issues?"}
    
    DecodingCheck -->|Yes| TerseHashDB["Check Hash DB\n(-a option)"]
    DecodingCheck -->|No| RegularMsg["Check Message\nFormat Handling"]
    
    Subsystems -->|Yes| SubsystemCheck{"No Messages\nfor Subsystem?"}
    Subsystems -->|No| Output{"Output\nIssues?"}
    
    SubsystemCheck --> FindSubsystems["Run --find-subsystems\nto discover valid SSIDs"]
    
    Output -->|Yes| OutputCheck{"File or Directory\nIssues?"}
    Output -->|No| Background{"Background\nProcess Issues?"}
    
    OutputCheck --> OutputPermissions["Check File/Directory\nPermissions"]
    
    Background -->|Yes| BackgroundCheck{"Can't Stop\nDaemon?"}
    Background -->|No| Performance{"Performance\nIssues?"}
    
    BackgroundCheck --> ManualKill["Check Process List\nand Kill Manually"]
    
    Performance --> FilterSubsystems["Filter Specific\nSubsystems"]
```

Sources: [qc_debug_monitor.py:140-162](), [qc_debug_monitor.py:605-631](), [qc_debug_monitor.py:480-528](), [qc_debug_monitor.py:546-566](), [qc_debug_monitor.py:705-764]()

## Error Messages Reference Table

| Error Message | Possible Cause | Solution |
|---------------|----------------|----------|
| `Permission denied` | Insufficient permissions to access serial port | Run with sudo or add user to dialout group |
| `No such file or directory` | Incorrect device path | Check available devices with `ls /dev/tty*` |
| `VERNO_F reply timeout` | Wrong baudrate or device not responding | Try different baudrate with `-b` option |
| `EXT_MSG_F format string error` | Issue with regular message format | Internal firmware issue, can't be fixed by user |
| `EXT_MSG_TERSE_F format string error` | Issue with terse message format in hash DB | Check hash database for correct format strings |
| `Bad subsystems list` | Incorrect syntax for subsystem specification | Use correct format: `0xXXXX` or `0xXXXX:0xYYYY` |
| `Bad diag packet control sum` | Corrupted data received from modem | Check physical connection, try reconnecting |
| `Unknown command` | Unexpected command code from modem | Modem firmware might be incompatible |
| `Background process is not running` | No PID file found or process terminated | Check if process is running with `ps` |

Sources: [qc_debug_monitor.py:297-318](), [qc_debug_monitor.py:369-376](), [qc_debug_monitor.py:617-621](), [qc_debug_monitor.py:819-848](), [qc_debug_monitor.py:442-446](), [qc_debug_monitor.py:463-465](), [qc_debug_monitor.py:705-764]()

## Debugging the Debugger

When the QC Debug Monitor itself is not working as expected, you can add additional debugging:

1. **Check Serial Communication**: Use a tool like `minicom` or `screen` to verify the serial port is working:
   ```bash
   minicom -D /dev/ttyUSB0 -b 115200
   ```

2. **Inspect Raw Data**: Modify the code to print raw data received from the serial port by adding debug prints in the `do_receive` method.

3. **Check System Logs**: Look for USB or serial port errors:
   ```bash
   dmesg | grep tty
   ```

4. **Verify USB Connection**: If using a USB modem, check if it's properly recognized:
   ```bash
   lsusb
   ```

Sources: [qc_debug_monitor.py:400-420]()