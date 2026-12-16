<!-- source: DeepWiki mcp.deepwiki.com · repo desowin/usbpcap · page 1 USBPcap Overview · fetched 2026-11-16 -->

# USBPcap Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [USBPcapCMD/cmd.c](USBPcapCMD/cmd.c)
- [USBPcapDriver/SOURCES](USBPcapDriver/SOURCES)
- [config.bat](config.bat)

</details>



## Purpose and Scope

USBPcap is a Windows-based USB packet capture system that enables monitoring and analysis of USB traffic. This document provides an architectural overview of the entire USBPcap system, including its kernel-mode filter driver, user-mode command-line interface, and integration with packet analysis tools like Wireshark.

For detailed information about the kernel-mode driver implementation, see [USBPcap Driver](#2). For the user-mode command-line tool, see [USBPcapCMD Command Line Tool](#3). For build and deployment details, see [Build System](#4) and [Installation and Deployment](#5).

## System Architecture

USBPcap operates as a multi-component system spanning both kernel and user modes, with integration points for external analysis tools.

### High-Level System Components

```mermaid
graph TB
    subgraph "User Mode"
        USBPcapCMD["USBPcapCMD.exe"]
        Wireshark["Wireshark"]
        ExtcapInterface["Extcap Interface"]
    end
    
    subgraph "Kernel Mode"
        USBPcapSys["USBPcap.sys Filter Driver"]
        CircularBuffer["Circular Buffer (PCAP Format)"]
        USBStack["Windows USB Stack"]
    end
    
    subgraph "USB Hardware"
        USBDevices["USB Devices"]
        RootHubs["USB Root Hubs"]
    end
    
    subgraph "System Integration"
        Registry["Windows Registry"]
        DeviceManager["Device Manager"]
        ServiceManager["Service Manager"]
    end
    
    Wireshark --> ExtcapInterface
    ExtcapInterface --> USBPcapCMD
    USBPcapCMD --> USBPcapSys
    
    USBPcapSys --> CircularBuffer
    USBPcapSys --> USBStack
    USBStack --> RootHubs
    RootHubs --> USBDevices
    
    CircularBuffer --> USBPcapCMD
    
    USBPcapSys --> Registry
    USBPcapSys --> DeviceManager
    USBPcapSys --> ServiceManager
```

Sources: [USBPcapCMD/cmd.c:1-1567](), [USBPcapDriver/SOURCES:1-36](), [config.bat:1-24]()

### Core System Components

| Component | Type | Purpose | Key Files |
|-----------|------|---------|-----------|
| `USBPcap.sys` | Kernel Filter Driver | Intercepts USB traffic, manages capture buffers | USBPcapDriver/*.c |
| `USBPcapCMD.exe` | User-Mode Application | Controls driver, processes captured data | USBPcapCMD/*.c |
| Circular Buffer | Kernel Memory | Stores captured packets in PCAP format | USBPcapBuffer.c |
| Extcap Interface | Protocol Integration | Enables Wireshark integration | cmd.c extcap functions |
| Registry Configuration | System Settings | Stores driver configuration and device mappings | USBPcap.inf |

Sources: [USBPcapDriver/SOURCES:22-34](), [USBPcapCMD/cmd.c:1187-1253]()

## Driver Architecture

The USBPcap filter driver implements a layered architecture that integrates with the Windows USB stack.

### Driver Component Architecture

```mermaid
graph TB
    subgraph "Driver Core"
        USBPcapMain["USBPcapMain.c<br/>DriverEntry, IRP Dispatch"]
        USBPcapPnP["USBPcapPnP.c<br/>Plug and Play"]
        USBPcapPower["USBPcapPower.c<br/>Power Management"]
        USBPcapGenReq["USBPcapGenReq.c<br/>General Requests"]
        USBPcapDeviceControl["USBPcapDeviceControl.c<br/>Device Control"]
    end
    
    subgraph "USB Traffic Processing"
        USBPcapURB["USBPcapURB.c<br/>URB Analysis"]
        USBPcapFilterManager["USBPcapFilterManager.c<br/>Filter Attachment"]
        USBPcapRootHubControl["USBPcapRootHubControl.c<br/>Root Hub Control"]
    end
    
    subgraph "Data Management"
        USBPcapBuffer["USBPcapBuffer.c<br/>Circular Buffer"]
        USBPcapTables["USBPcapTables.c<br/>Endpoint Tables"]
        USBPcapQueue["USBPcapQueue.c<br/>Cancel-Safe Queue"]
        USBPcapHelperFunctions["USBPcapHelperFunctions.c<br/>Utility Functions"]
    end
    
    USBPcapMain --> USBPcapPnP
    USBPcapMain --> USBPcapPower
    USBPcapMain --> USBPcapGenReq
    USBPcapMain --> USBPcapDeviceControl
    
    USBPcapDeviceControl --> USBPcapURB
    USBPcapPnP --> USBPcapFilterManager
    USBPcapFilterManager --> USBPcapRootHubControl
    
    USBPcapURB --> USBPcapBuffer
    USBPcapURB --> USBPcapTables
    USBPcapBuffer --> USBPcapQueue
    
    USBPcapFilterManager --> USBPcapHelperFunctions
    USBPcapTables --> USBPcapHelperFunctions
```

Sources: [USBPcapDriver/SOURCES:22-34]()

## User-Mode Application Architecture

The `USBPcapCMD.exe` application provides both interactive and programmatic interfaces for controlling USB packet capture.

### USBPcapCMD Component Structure

```mermaid
graph TB
    subgraph "Command Line Interface"
        MainFunc["main() / usbpcapcmd_main()"]
        GetoptLong["getopt_long() argument parsing"]
        ExtcapInterface["Extcap Interface Functions"]
    end
    
    subgraph "Capture Management"
        StartCapture["start_capture()"]
        ThreadData["struct thread_data"]
        WorkerProcess["Elevated Worker Process"]
        ReadThread["read_thread()"]
    end
    
    subgraph "Device Management"
        FiltersInit["filters_initialize()"]
        EnumerateDevices["enumerate_print_*()"]
        DeviceFiltering["USBPcapInitAddressFilter()"]
    end
    
    subgraph "Data Processing"
        NamedPipes["Named Pipes Communication"]
        PCAPOutput["PCAP Format Output"]
        DescriptorInjection["Descriptor Injection"]
    end
    
    MainFunc --> GetoptLong
    GetoptLong --> ExtcapInterface
    GetoptLong --> StartCapture
    
    StartCapture --> ThreadData
    StartCapture --> WorkerProcess
    StartCapture --> ReadThread
    
    StartCapture --> FiltersInit
    FiltersInit --> EnumerateDevices
    StartCapture --> DeviceFiltering
    
    ReadThread --> NamedPipes
    ReadThread --> PCAPOutput
    StartCapture --> DescriptorInjection
```

Sources: [USBPcapCMD/cmd.c:1365-1567](), [USBPcapCMD/cmd.c:827-1116]()

## Data Flow and Capture Process

### USB Traffic Capture Flow

```mermaid
sequenceDiagram
    participant User as "User Application"
    participant CMD as "USBPcapCMD.exe"
    participant Driver as "USBPcap.sys"
    participant Buffer as "Circular Buffer"
    participant USB as "USB Stack"
    participant Device as "USB Device"
    
    User->>CMD: "Start capture with device filter"
    CMD->>Driver: "Open control device handle"
    CMD->>Driver: "Configure capture parameters"
    CMD->>Driver: "Initialize address filter"
    
    Note over Driver,USB: "Filter driver intercepts URBs"
    
    Device->>USB: "USB Request (URB)"
    USB->>Driver: "Forward URB to filter"
    Driver->>Driver: "USBPcapAnalyzeURB()"
    Driver->>Buffer: "Write packet to circular buffer"
    Driver->>USB: "Forward URB to lower driver"
    
    USB->>Device: "Process USB transaction"
    Device->>USB: "USB Response"
    USB->>Driver: "Complete URB"
    Driver->>Buffer: "Write completion data"
    Driver->>USB: "Complete IRP"
    
    CMD->>Driver: "Read captured data"
    Driver->>Buffer: "Retrieve buffered packets"
    Buffer->>CMD: "Return PCAP formatted data"
    CMD->>User: "Output to file or stdout"
```

Sources: [USBPcapCMD/cmd.c:827-1116]()

### Default Configuration Parameters

The system uses several default configuration values defined in the command-line interface:

| Parameter | Default Value | Purpose |
|-----------|---------------|---------|
| `DEFAULT_INTERNAL_KERNEL_BUFFER_SIZE` | 1,048,576 bytes (1MB) | Kernel circular buffer size |
| `DEFAULT_SNAPSHOT_LENGTH` | 65,535 bytes | Maximum packet capture length |
| `INPUT_BUFFER_SIZE` | 1,024 bytes | Interactive input buffer size |

Sources: [USBPcapCMD/cmd.c:25-28]()

## Integration with External Tools

### Wireshark Extcap Integration

USBPcap integrates with Wireshark through the extcap interface, allowing seamless USB traffic analysis within Wireshark's GUI.

```mermaid
graph LR
    subgraph "Wireshark Integration"
        WiresharkGUI["Wireshark GUI"]
        ExtcapProtocol["Extcap Protocol"]
        ExtcapFunctions["Extcap Functions"]
    end
    
    subgraph "USBPcapCMD Extcap Implementation"
        PrintExtcapVersion["print_extcap_version()"]
        PrintExtcapInterfaces["print_extcap_interfaces()"]
        PrintExtcapDlts["print_extcap_dlts()"]
        PrintExtcapOptions["print_extcap_options()"]
        CmdExtcap["cmd_extcap()"]
    end
    
    subgraph "Data Output"
        NamedPipeOutput["Named Pipe Output"]
        PCAPFormat["PCAP Format"]
        DLT249["DLT 249 (USBPCAP)"]
    end
    
    WiresharkGUI --> ExtcapProtocol
    ExtcapProtocol --> ExtcapFunctions
    
    ExtcapFunctions --> PrintExtcapVersion
    ExtcapFunctions --> PrintExtcapInterfaces
    ExtcapFunctions --> PrintExtcapDlts
    ExtcapFunctions --> PrintExtcapOptions
    ExtcapFunctions --> CmdExtcap
    
    CmdExtcap --> NamedPipeOutput
    NamedPipeOutput --> PCAPFormat
    PCAPFormat --> DLT249
```

Sources: [USBPcapCMD/cmd.c:1118-1252](), [USBPcapCMD/cmd.c:1148-1151]()

### Extcap Command Line Arguments

The system supports specific extcap command-line arguments for Wireshark integration:

| Argument | Purpose | Implementation |
|----------|---------|----------------|
| `--extcap-version` | Report version information | `print_extcap_version()` |
| `--extcap-interfaces` | List available capture interfaces | `print_extcap_interfaces()` |
| `--extcap-dlts` | Report data link types | `print_extcap_dlts()` |
| `--extcap-config` | Show configuration options | `print_extcap_options()` |
| `--capture` | Start packet capture | `cmd_extcap()` |
| `--fifo` | Specify output FIFO | Command line processing |

Sources: [USBPcapCMD/cmd.c:1356-1363](), [USBPcapCMD/cmd.c:1388-1395]()

## Build System and Versioning

### Version Management

The system maintains version information across multiple components:

```mermaid
graph TB
    subgraph "Version Configuration"
        ConfigBat["config.bat<br/>_USBPCAP_VERSION"]
        DriverSources["USBPcapDriver/SOURCES<br/>USBPCAP_VERSION"]
        ResourceFiles["*.rc files<br/>Version Resources"]
    end
    
    subgraph "Build Artifacts"
        DriverBinary["USBPcap.sys"]
        CMDBinary["USBPcapCMD.exe"]
        InstallerPackage["USBPcapSetup-VERSION.exe"]
    end
    
    subgraph "Runtime Version Info"
        VersionHeader["version.h<br/>USBPCAPCMD_VERSION_STR"]
        ExtcapVersion["Extcap Version Report"]
    end
    
    ConfigBat --> DriverSources
    ConfigBat --> ResourceFiles
    
    DriverSources --> DriverBinary
    ResourceFiles --> CMDBinary
    ResourceFiles --> InstallerPackage
    
    VersionHeader --> ExtcapVersion
```

The current system version is defined as `"1.5.4.0"` in both [config.bat:23]() and [USBPcapDriver/SOURCES:8]().

Sources: [config.bat:20-23](), [USBPcapDriver/SOURCES:7-8](), [USBPcapCMD/cmd.c:1120]()

## System Requirements and Privileges

### Privilege Elevation

USBPcap requires elevated privileges for kernel-mode driver communication. The system implements automatic privilege elevation using Windows UAC:

```mermaid
graph TB
    subgraph "Privilege Detection"
        IsElevated["IsElevated() function"]
        TokenElevation["TOKEN_ELEVATION check"]
        XPCompatibility["Windows XP compatibility"]
    end
    
    subgraph "Worker Process Management"
        ElevatedWorker["create_elevated_worker()"]
        ShellExecuteEx["ShellExecuteEx with runas"]
        JobObjectManagement["Job Object Management"]
    end
    
    subgraph "Process Communication"
        NamedPipes["Named Pipe Communication"]
        ProcessTermination["Graceful Process Termination"]
    end
    
    IsElevated --> TokenElevation
    IsElevated --> XPCompatibility
    
    ElevatedWorker --> ShellExecuteEx
    ElevatedWorker --> JobObjectManagement
    
    ShellExecuteEx --> NamedPipes
    JobObjectManagement --> ProcessTermination
```

Sources: [USBPcapCMD/cmd.c:30-84](), [USBPcapCMD/cmd.c:455-483]()

The `IsElevated()` function at [USBPcapCMD/cmd.c:30-84]() determines if the current process has administrator privileges, with special handling for Windows XP compatibility.

---

