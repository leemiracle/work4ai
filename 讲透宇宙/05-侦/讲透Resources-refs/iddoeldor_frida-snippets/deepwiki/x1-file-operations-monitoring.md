<!-- source: DeepWiki mcp.deepwiki.com · repo iddoeldor/frida-snippets · extra page File Operations Monitoring · fetched 2026-11-16 -->

# File Operations Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/dump_dynamically_created_files.py](scripts/dump_dynamically_created_files.py)

</details>



## Purpose and Scope

This page describes how to monitor and intercept file operations in Android applications using Frida. The system enables security researchers and developers to capture files dynamically created at runtime, which can be useful for analyzing how apps store sensitive data, examining configuration files generated during execution, or retrieving otherwise inaccessible files from an application's sandbox.

For monitoring native library activities, see [Native Library Monitoring](#4.1.1). For viewing system-wide file access, see [Intercept Open](#2).

Sources: [scripts/dump_dynamically_created_files.py:1-120]()

## Technical Overview

File Operations Monitoring works by hooking into Android's Java file I/O operations. The system intercepts file creation and write operations, captures the data being written, and saves it to the researcher's local machine for analysis.

### Architecture Diagram

```mermaid
flowchart TD
    subgraph "Host Machine"
        A["Python Script"]
        B["File Storage"]
    end
    
    subgraph "Android Device"
        C["Target Application"]
        D["Frida Server"]
        E["Java FileOutputStream"]
    end
    
    A -- "1. Injects JS code" --> D
    D -- "2. Hooks" --> E
    C -- "3. Uses" --> E
    E -- "4. Intercepts data" --> D
    D -- "5. Sends file data" --> A
    A -- "6. Saves files" --> B

    classDef default stroke-width:1px;
```

Sources: [scripts/dump_dynamically_created_files.py:23-109](), [README.md:375-397]()

## Core Components

The file operations monitoring system consists of two main components:

1. **Python Controller** - Orchestrates the monitoring process by:
   - Spawning or attaching to the target application
   - Injecting JavaScript code into the process
   - Receiving intercepted file data
   - Saving captured files to the local filesystem

2. **JavaScript Hooks** - Injected into the target application to:
   - Intercept `FileOutputStream` constructor calls
   - Capture data written to files
   - Collect file content and send it back to the Python controller

Sources: [scripts/dump_dynamically_created_files.py:8-21](), [scripts/dump_dynamically_created_files.py:111-119]()

### Data Flow Diagram

```mermaid
sequenceDiagram
    participant App as "Android App"
    participant FOS as "FileOutputStream"
    participant Hooks as "Frida JS Hooks"
    participant Script as "Python Script"
    participant Storage as "Local Storage"
    
    App->>FOS: "new FileOutputStream(file)"
    FOS-->>Hooks: Constructor intercepted
    Hooks->>Script: Send filename info
    App->>FOS: "write(byte[], offset, length)"
    FOS-->>Hooks: Write intercepted
    Hooks->>Hooks: Store bytes in buffer
    App->>FOS: "close()"
    FOS-->>Hooks: Close intercepted
    Hooks->>Script: Send collected file data
    Script->>Storage: Save file with original name
    
    Note over Script,Storage: Files saved in ./dump/{APP_NAME}/
```

Sources: [scripts/dump_dynamically_created_files.py:23-109]()

## Implementation Details

### Hooking FileOutputStream

The system intercepts four different constructor overloads of `java.io.FileOutputStream`:

1. `FileOutputStream(String filename)`
2. `FileOutputStream(File file)`
3. `FileOutputStream(String filename, boolean append)`
4. `FileOutputStream(File file, boolean append)`

It also hooks the `write(byte[], int offset, int length)` method to capture data being written and the `close()` method to signal when all data has been collected.

Sources: [scripts/dump_dynamically_created_files.py:33-42](), [scripts/dump_dynamically_created_files.py:54-92]()

### File Content Collection

When a file is written to, the system:

1. Stores each written byte in a buffer
2. Tracks the file path for later reference
3. Upon file close, sends the complete file data to the Python script

```mermaid
flowchart LR
    A["File Write\nOperation"] --> B["Intercept byte array"]
    B --> C["Store in buffer"]
    D["File Close\nOperation"] --> E["Send buffer to\nPython script"]
    E --> F["Reset buffer"]
    
    classDef default stroke-width:1px;
```

Sources: [scripts/dump_dynamically_created_files.py:94-106]()

### Output Format

The captured files are stored in a local directory structure:

```
./dump/
└── com.package.name/
    ├── file1.txt
    ├── file2.xml
    └── ...
```

The original filenames are preserved, but only the base filename is used (path information is stripped).

Sources: [scripts/dump_dynamically_created_files.py:8-17]()

## Usage Guide

### Prerequisites

- Frida installed on host machine
- Frida server running on target Android device
- USB debugging enabled on target device

### Setup Steps

1. Connect Android device to host machine
2. Update the `APP_NAME` variable with your target package name
3. Run the script with `python dump_dynamically_created_files.py`

### Example Usage

To monitor files created by an application with package name `com.example.app`:

```python
# Modify APP_NAME in the script
APP_NAME = 'com.example.app'
```

Then run the script:

```bash
$ python dump_dynamically_created_files.py
[*] Intercepting [12345]
[*] File opened for write /data/data/com.example.app/files/config.json
[*] Got 1024 bytes!
[*] Successfully dumped to config.json
```

Sources: [scripts/dump_dynamically_created_files.py:5-6](), [scripts/dump_dynamically_created_files.py:111-119]()

## Technical Details

### Communication Mechanism

The script uses Frida's messaging system to communicate between the Python controller and the JavaScript hooks:

| Message Type | Direction | Purpose |
|--------------|-----------|---------|
| "File opened for write" | JS → Python | Notifies when a file is opened for writing |
| "Got X bytes!" | JS → Python | Reports the size of captured data |
| Data payload | JS → Python | Sends the actual file content and name |

When a file is closed, the JavaScript hook sends a message containing:
- The filename (just the base name)
- The complete file content as an array of bytes

Sources: [scripts/dump_dynamically_created_files.py:8-20](), [scripts/dump_dynamically_created_files.py:44-52]()

### Implementation Considerations

1. **Memory Usage**: The system stores the entire file content in memory before sending, which could cause issues with very large files.

2. **Binary Files**: The system supports both text and binary files by working with raw bytes.

3. **File Names**: Only the base filename is used for storage, potentially overwriting files with the same name from different directories.

4. **Real-time Monitoring**: The system intercepts files as they are created, allowing for real-time analysis of application behavior.

## Related Techniques

File Operations Monitoring is part of a larger toolkit for analyzing application behavior. Similar techniques include:

| Technique | Purpose | Related Wiki Section |
|-----------|---------|---------------------|
| Intercept Open | Monitor file open operations at the native level | [Intercept Open](#3) |
| Log SQLite Query | Monitor database operations | [Log SQLite Query](#3.1) |
| File Access (iOS) | Monitor file operations on iOS | [File Access](#4.2) |

Sources: [README.md:375-397](), [README.md:686-698](), [README.md:2037-2046]()

## Technical Comparison with Native Interception

| Feature | Java FileOutputStream Hooking | Native `open()` Hooking |
|---------|--------------------------------|-------------------------|
| Target | Java applications | All applications (including native) |
| Implementation | Hooks Java methods | Hooks libc functions |
| Captured Data | Complete file content | File paths only (by default) |
| Platform | Android only | Android/iOS/Linux |
| Memory Usage | Higher (stores complete files) | Lower (logs only) |

Sources: [README.md:375-397](), [scripts/dump_dynamically_created_files.py:23-109]()

By using File Operations Monitoring, researchers can gain valuable insights into how applications create and manipulate files at runtime, which is essential for security analysis, debugging, and reverse engineering efforts.

---

