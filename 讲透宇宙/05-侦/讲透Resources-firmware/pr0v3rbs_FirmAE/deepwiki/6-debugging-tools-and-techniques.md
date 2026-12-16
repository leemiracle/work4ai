<!-- source: DeepWiki mcp.deepwiki.com · repo pr0v3rbs/FirmAE · page 6 Debugging Tools and Techniques · fetched 2026-11-16 -->

# Debugging Tools and Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [debug.py](debug.py)

</details>



This page documents the debugging capabilities provided by FirmAE for troubleshooting emulated firmware images. The tools and techniques described here help with diagnosing emulation issues, analyzing runtime behavior, and inspecting network traffic to better understand firmware operation. For information about vulnerability analysis, see [Vulnerability Analysis](#7).

## Overview of Debugging Support

FirmAE provides several debugging mechanisms that operate at different levels of the emulation stack, from kernel-level debugging to user-space tools and network traffic inspection. These capabilities are essential when working with firmware that fails to boot properly or exhibits unexpected behavior during emulation.

```mermaid
flowchart TD
    subgraph "FirmAE Debugging Architecture"
        A["Debugging Entry Points"] --> B["User-Level Debugging"]
        A --> C["Kernel-Level Debugging"]
        A --> D["Docker-Based Debugging"]
        
        B --> B1["debug.py Interface"]
        B1 --> B11["Shell Access"]
        B1 --> B12["Network Analysis"]
        B1 --> B13["GDB Remote Debugging"]
        B1 --> B14["File Transfer"]
        
        C --> C1["QEMU Debugging"]
        C --> C2["Boot Issue Diagnosis"]
        
        D --> D1["Containerized Debug"]
    end
```

Sources: [README.md:55-69](), [debug.py:1-171]()

## Debugging Entry Points

FirmAE provides three primary methods to initiate debugging on firmware images:

| Entry Command | Description | When to Use |
|---------------|-------------|------------|
| `./run.sh -d <brand> <firmware>` | User-level basic debugging | After successful emulation, when firmware is network reachable |
| `./run.sh -b <brand> <firmware>` | Kernel-level boot debugging | When firmware fails to boot properly |
| `./docker-helper.py -ed <firmware>` | Docker-based debugging | For containerized debug environment |

These commands must be executed after the firmware has been processed with `run.sh -c` which extracts and prepares the firmware for emulation.

Sources: [README.md:55-69](), [README.md:95-108]()

## The debug.py Interactive Tool

The primary debugging interface in FirmAE is provided by `debug.py`, which offers a menu-driven approach to various debugging features. This tool establishes connections to the emulated firmware and provides mechanisms to interact with it.

```mermaid
classDiagram
    class firmae_helper {
        +int iid
        +string targetName
        +string targetIP
        +bool telnetInit
        +bool netcatOn
        +show_info()
        +connect()
        +sendrecv(cmd)
        +send(cmd)
        +initalize_telnet()
        +connect_socat()
        +connect_shell()
        +show_processlist()
        +tcpdump()
        +file_transfer(target_filepath)
        +run_gdbserver(PID, PORT)
    }
    
    class "Main Menu" {
        +connect_to_socat()
        +connect_to_shell()
        +tcpdump()
        +run_gdbserver()
        +file_transfer()
        +exit()
    }
    
    "Main Menu" --> firmae_helper : uses
```

Sources: [debug.py:16-102](), [debug.py:130-170]()

### Connecting to the Debug Shell

The debug shell provides direct access to the emulated firmware's command line interface. Two methods are available:

1. **Shell Connection** (`connect_shell()`): Establishes a telnet connection to the firmware on port 31338, providing a full shell environment.

2. **SOCAT Connection** (`connect_socat()`): Connects to the QEMU serial console through a Unix socket, useful for accessing console output when standard networking is unavailable.

The shell connection initializes telnet by creating necessary directories and mountpoints in the emulated environment before establishing the connection.

Sources: [debug.py:56-78]()

### Network Traffic Analysis

FirmAE provides tcpdump functionality to capture and analyze network traffic to and from the emulated firmware.

```mermaid
sequenceDiagram
    participant User
    participant "debug.py" as Debug
    participant "Host tcpdump" as Tcpdump
    participant "Tap Interface" as Tap
    participant "Emulated Firmware" as Firmware
    
    User->>Debug: Select tcpdump option
    Debug->>User: Request filter parameters
    User->>Debug: Provide filter parameters
    Debug->>Tcpdump: Execute tcpdump with parameters
    Tcpdump->>Tap: Attach to tap interface
    Tap->>Firmware: Capture traffic
    Tcpdump->>User: Display captured packets
```

The tcpdump feature uses the host system's tcpdump utility to capture traffic on the tap interface associated with the emulated firmware. This allows for detailed packet inspection without requiring tcpdump to be installed in the emulated environment.

Sources: [debug.py:82-84]()

### Remote Debugging with GDB

For advanced debugging scenarios, FirmAE provides integration with gdbserver, enabling remote debugging of processes running in the emulated firmware.

```mermaid
flowchart LR
    subgraph "Host System"
        A["gdb-multiarch"]
    end
    
    subgraph "Emulated Firmware"
        B["gdbserver"]
        C["Target Process"]
    end
    
    A -->|"target remote IP:PORT"| B
    B -->|"attaches to"| C
```

The workflow for GDB remote debugging:

1. Obtain process list with `show_processlist()`
2. Identify the target process ID (PID)
3. Start gdbserver in the emulated firmware with `run_gdbserver(PID)`
4. Connect from the host system using `gdb-multiarch` with the command `target remote firmware_IP:PORT`

Sources: [debug.py:98-101](), [debug.py:157-164]()

### File Transfer Capability

The debug tool provides a mechanism to transfer files from the host to the emulated firmware, which is particularly useful for transferring additional tools or test files.

```mermaid
sequenceDiagram
    participant User
    participant "debug.py" as Debug
    participant "Host System" as Host
    participant "Emulated Firmware" as Firmware
    
    User->>Debug: Select file transfer option
    Debug->>User: Request file path
    User->>Debug: Provide file path
    Debug->>Firmware: Start netcat listener on port 31339
    Debug->>Host: Send file using netcat to firmware
    Host->>Firmware: File data
    Debug->>User: Confirm transfer completion
```

The file transfer feature starts a netcat listener on the firmware side and then sends the file from the host using netcat. After transfer, the file is available in the `/firmadyne/` directory on the emulated firmware.

Sources: [debug.py:86-96](), [debug.py:165-167]()

## Kernel-Level Debugging

For firmware that fails to boot properly, FirmAE provides kernel-level debugging capabilities by invoking `./run.sh -b <brand> <firmware>`. This method is particularly useful for diagnosing issues early in the boot process.

Kernel-level debugging allows inspection of:
- Kernel initialization
- Device detection and initialization
- Boot process errors
- Kernel panics

This mode typically provides direct access to the QEMU monitor and console outputs to observe the early boot sequence in detail.

Sources: [README.md:65-69]()

## Docker-Based Debugging

For users working with the Docker-containerized version of FirmAE, debugging can be initiated using the `./docker-helper.py -ed <firmware>` command. This provides a containerized debugging environment that isolates the debugging process from the host system.

Docker-based debugging maintains all the features available in the standard debugging mode but executes them within the container environment.

Sources: [README.md:104-108]()

## Debugging Workflow Example

Below is a typical workflow for debugging a firmware image in FirmAE:

1. **Extract and emulate the firmware**:
   ```
   sudo ./run.sh -c <brand> <firmware>
   ```

2. **Initiate debugging**:
   ```
   sudo ./run.sh -d <brand> <firmware>
   ```

3. **Use the debug menu to perform required tasks**:
   - Connect to shell to explore the filesystem
   - Use tcpdump to inspect network traffic
   - Run gdbserver to debug specific processes
   - Transfer additional tools if needed

4. **Analyze findings and apply fixes or workarounds**

This workflow can be adapted based on specific debugging needs and the nature of the emulated firmware.

Sources: [README.md:55-69](), [debug.py:130-170]()

## Interaction Between Debug Components

FirmAE's debugging architecture connects multiple components to provide comprehensive debugging capabilities:

```mermaid
graph TD
    subgraph "Host System"
        A["debug.py"]
        B["GDB Client"]
        C["tcpdump"]
    end
    
    subgraph "Emulated Environment"
        D["Shell (Telnet/Netcat)"]
        E["gdbserver"]
        F["QEMU"]
        G["Target Process"]
        H["Network Services"]
    end
    
    A -->|"connects to"| D
    A -->|"launches"| C
    A -->|"initiates"| E
    B -->|"connects to"| E
    C -->|"monitors"| H
    E -->|"attaches to"| G
    F -->|"emulates"| G
    F -->|"provides"| H
```

The debug.py tool serves as the central coordination point, establishing connections between host-side debugging tools and the components running in the emulated environment.

Sources: [debug.py:1-171]()

## System Requirements for Debugging

Effective debugging in FirmAE requires:

1. Sufficient system resources for emulation (as per [System Requirements](#1.2))
2. GDB with multi-architecture support (`gdb-multiarch`)
3. Network utilities (`tcpdump`, `netcat`, `socat`)
4. Python 3 environment

These tools are typically installed as part of the FirmAE setup process, but may need to be installed separately if debugging functionality is not working as expected.

Sources: [debug.py:3-14](), [README.md:10-25]()

## Debugging Limitations

While FirmAE provides robust debugging capabilities, some limitations should be noted:

- Debugging requires successful initial emulation preparation (via `run.sh -c`)
- Some advanced hardware-specific debugging may not be possible in the emulated environment
- Debug performance may be slower than on real hardware due to emulation overhead
- Not all firmware components may be fully functional in the emulated environment

Understanding these limitations helps set appropriate expectations when debugging complex firmware issues.

Sources: [README.md:55-69]()

---

