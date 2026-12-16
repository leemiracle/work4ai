<!-- source: DeepWiki mcp.deepwiki.com · repo desowin/usbpcap · page 3 USBPcapCMD Command Line Tool · fetched 2026-11-16 -->

# USBPcapCMD Command Line Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [USBPcapCMD/cmd.c](USBPcapCMD/cmd.c)

</details>



## Purpose and Scope

USBPcapCMD is the user-mode command line application that provides the primary interface for controlling USB packet capture operations. It communicates with the USBPcap filter driver to capture USB traffic and save it in PCAP format for analysis. The tool supports multiple operation modes including interactive capture, Wireshark extcap integration, and direct command-line operation.

This document covers the command line tool's architecture, interfaces, and functionality. For information about the kernel-mode driver that performs the actual USB traffic interception, see [USBPcap Driver](#2). For build system details, see [Build System](#4).

## Architecture Overview

USBPcapCMD operates as a bridge between user applications (particularly Wireshark) and the USBPcap kernel driver. The tool handles privilege escalation, device enumeration, data processing, and output formatting.

### System Architecture

```mermaid
graph TB
    subgraph "User Applications"
        Wireshark["Wireshark"]
        CLI["Command Line User"]
    end
    
    subgraph "USBPcapCMD Process"
        MainEntry["usbpcapcmd_main()"]
        ExtcapInterface["cmd_extcap()"]
        InteractiveMode["cmd_interactive()"]
        CaptureEngine["start_capture()"]
    end
    
    subgraph "Worker Process Management"
        WorkerGen["generate_worker_command_line()"]
        ElevatedWorker["create_elevated_worker()"]
        JobControl["Job Objects & Process Control"]
    end
    
    subgraph "Data Processing"
        ReadThread["read_thread()"]
        FilterManager["Filter Management"]
        DescriptorInjection["Descriptor Injection"]
        PCAPOutput["PCAP Output"]
    end
    
    subgraph "Kernel Interface"
        DriverComm["USBPcap Driver Communication"]
        DeviceEnum["Device Enumeration"]
        BufferRead["Buffer Reading"]
    end
    
    Wireshark --> ExtcapInterface
    CLI --> InteractiveMode
    CLI --> MainEntry
    
    MainEntry --> ExtcapInterface
    MainEntry --> InteractiveMode
    MainEntry --> CaptureEngine
    
    CaptureEngine --> WorkerGen
    WorkerGen --> ElevatedWorker
    ElevatedWorker --> JobControl
    
    CaptureEngine --> ReadThread
    ReadThread --> FilterManager
    ReadThread --> DescriptorInjection
    ReadThread --> PCAPOutput
    
    FilterManager --> DriverComm
    DeviceEnum --> DriverComm
    ReadThread --> BufferRead
    BufferRead --> DriverComm
```

Sources: [USBPcapCMD/cmd.c:1365-1566]()

### Process and Thread Management

```mermaid
graph TB
    subgraph "Main Process"
        MainThread["Main Thread<br/>usbpcapcmd_main()"]
        ParentConsole["Parent Console<br/>attach_parent_console()"]
    end
    
    subgraph "Privilege Handling"
        ElevationCheck["IsElevated()"]
        WorkerCreation["Worker Process Creation"]
        JobManagement["Job Object Management"]
    end
    
    subgraph "Worker Process"
        ElevatedWorker["Elevated Worker Process"]
        WorkerThread["Worker Thread"]
        ReadThread["read_thread()"]
    end
    
    subgraph "IPC Mechanisms"
        NamedPipe["Named Pipe<br/>\\.\pipe\device_name"]
        FileOutput["File Output"]
        StdOutput["Standard Output"]
    end
    
    MainThread --> ParentConsole
    MainThread --> ElevationCheck
    
    ElevationCheck --> WorkerCreation
    WorkerCreation --> JobManagement
    JobManagement --> ElevatedWorker
    
    ElevatedWorker --> WorkerThread
    WorkerThread --> ReadThread
    
    ReadThread --> NamedPipe
    ReadThread --> FileOutput
    ReadThread --> StdOutput
```

Sources: [USBPcapCMD/cmd.c:30-84](), [USBPcapCMD/cmd.c:455-483](), [USBPcapCMD/cmd.c:497-569]()

## Command Line Interface and Main Application

The main entry point `usbpcapcmd_main()` handles command line parsing and determines the operation mode. The tool supports both traditional command-line arguments and extcap interface parameters.

### Command Line Arguments

| Argument | Purpose | Default |
|----------|---------|---------|
| `-d, --device` | USBPcap control device | Interactive selection |
| `-o, --output` | Output PCAP file | Interactive input |
| `-s, --snaplen` | Snapshot length | 65535 |
| `-b, --bufferlen` | Internal buffer length | 1048576 |
| `-A, --capture-from-all-devices` | Capture from all devices | FALSE |
| `--devices` | Comma-separated device list | NULL |
| `--inject-descriptors` | Inject device descriptors | FALSE |
| `-I, --init-non-standard-hwids` | Initialize registry for USB 3.0 | - |

### Operation Modes

```mermaid
graph TB
    CommandLine["Command Line Arguments"]
    
    subgraph "Mode Detection"
        ExtcapCheck["Extcap Arguments Present?"]
        DeviceFileCheck["Device & File Specified?"]
    end
    
    subgraph "Execution Modes"
        ExtcapMode["Extcap Mode<br/>cmd_extcap()"]
        InteractiveMode["Interactive Mode<br/>cmd_interactive()"]
        DirectMode["Direct Capture Mode<br/>start_capture()"]
    end
    
    subgraph "Extcap Operations"
        Version["--extcap-version"]
        Interfaces["--extcap-interfaces"]
        Config["--extcap-config"]
        Capture["--capture"]
    end
    
    CommandLine --> ExtcapCheck
    CommandLine --> DeviceFileCheck
    
    ExtcapCheck --> ExtcapMode
    DeviceFileCheck --> DirectMode
    DeviceFileCheck --> InteractiveMode
    
    ExtcapMode --> Version
    ExtcapMode --> Interfaces
    ExtcapMode --> Config
    ExtcapMode --> Capture
```

Sources: [USBPcapCMD/cmd.c:1365-1566](), [USBPcapCMD/cmd.c:1197-1253](), [USBPcapCMD/cmd.c:571-735]()

### Interactive Mode

When no device or output file is specified, the tool enters interactive mode with a console interface:

```mermaid
graph TB
    InteractiveStart["cmd_interactive()"]
    
    subgraph "Console Setup"
        DetachConsole["FreeConsole()"]
        AllocConsole["AllocConsole()"]
        ReopenStreams["Reopen stdin/stdout/stderr"]
    end
    
    subgraph "Filter Discovery"
        InitFilters["filters_initialize()"]
        CheckAvailable["Check Available Filters"]
        RestartUSB["restart_all_usb_devices()"]
    end
    
    subgraph "User Interaction"
        ListDevices["List Available Devices"]
        SelectDevice["Select Filter Device"]
        InputFilename["Input Output Filename"]
    end
    
    InteractiveStart --> DetachConsole
    DetachConsole --> AllocConsole
    AllocConsole --> ReopenStreams
    
    ReopenStreams --> InitFilters
    InitFilters --> CheckAvailable
    CheckAvailable --> RestartUSB
    
    RestartUSB --> ListDevices
    ListDevices --> SelectDevice
    SelectDevice --> InputFilename
```

Sources: [USBPcapCMD/cmd.c:571-735]()

## Data Processing and Threading

The capture process involves complex thread management and data processing pipelines, especially when handling privilege escalation and inter-process communication.

### Thread Architecture

```mermaid
graph TB
    subgraph "Main Process Thread"
        MainThread["Main Thread"]
        WaitForExit["wait_for_exit_signal()"]
        ExitHandling["Exit Signal Handling"]
    end
    
    subgraph "Worker Process"
        ElevatedWorker["Elevated Worker Process"]
        WorkerMain["Worker Main Thread"]
        ReadThread["read_thread()"]
    end
    
    subgraph "Data Flow"
        DriverBuffer["Driver Circular Buffer"]
        NamedPipe["Named Pipe IPC"]
        FileOutput["File Output"]
        StdOutput["Standard Output"]
    end
    
    subgraph "Synchronization"
        ExitEvent["Exit Event"]
        ProcessHandle["Process Handle"]
        StdinHandle["Stdin Handle"]
    end
    
    MainThread --> WaitForExit
    WaitForExit --> ExitHandling
    
    ElevatedWorker --> WorkerMain
    WorkerMain --> ReadThread
    
    ReadThread --> DriverBuffer
    ReadThread --> NamedPipe
    ReadThread --> FileOutput
    ReadThread --> StdOutput
    
    WaitForExit --> ExitEvent
    WaitForExit --> ProcessHandle
    WaitForExit --> StdinHandle
```

Sources: [USBPcapCMD/cmd.c:827-1116](), [USBPcapCMD/cmd.c:746-825]()

### Privilege Escalation Workflow

```mermaid
graph TB
    PrivilegeCheck["IsElevated()"]
    
    subgraph "Elevated Path"
        DirectCapture["Direct Capture"]
        CreateReadHandle["create_filter_read_handle()"]
        CreateThread["CreateThread(read_thread)"]
    end
    
    subgraph "Non-Elevated Path"
        GenerateCmd["generate_worker_command_line()"]
        JobCheck["Job Object Analysis"]
        WorkerCreation["Worker Process Creation"]
        PipeComm["Named Pipe Communication"]
    end
    
    subgraph "Job Management"
        InJobCheck["IsProcessInJob()"]
        JobLimits["Query Job Limits"]
        BreakawayWorker["create_breakaway_worker_in_job()"]
        StandardWorker["create_elevated_worker()"]
    end
    
    PrivilegeCheck --> DirectCapture
    PrivilegeCheck --> GenerateCmd
    
    GenerateCmd --> JobCheck
    JobCheck --> InJobCheck
    InJobCheck --> JobLimits
    JobLimits --> BreakawayWorker
    JobLimits --> StandardWorker
    
    BreakawayWorker --> WorkerCreation
    StandardWorker --> WorkerCreation
    WorkerCreation --> PipeComm
    
    DirectCapture --> CreateReadHandle
    CreateReadHandle --> CreateThread
```

Sources: [USBPcapCMD/cmd.c:30-84](), [USBPcapCMD/cmd.c:272-445](), [USBPcapCMD/cmd.c:497-569]()

## USB Device Enumeration

The tool integrates with device enumeration functionality to discover and present available USB devices for capture configuration.

### Device Discovery Process

```mermaid
graph TB
    FiltersInit["filters_initialize()"]
    
    subgraph "Filter Discovery"
        EnumerateFilters["Enumerate USBPcap Filters"]
        FilterValidation["Validate Filter Devices"]
        FilterList["usbpcapFilters[] Array"]
    end
    
    subgraph "Device Enumeration"
        EnumerateDevices["enumerate_print_usbpcap_interactive()"]
        DeviceInfo["Device Information Retrieval"]
        DeviceList["Device List Generation"]
    end
    
    subgraph "Extcap Integration"
        ExtcapInterfaces["print_extcap_interfaces()"]
        ExtcapConfig["print_extcap_options()"]
        ExtcapDevices["enumerate_print_extcap_config()"]
    end
    
    FiltersInit --> EnumerateFilters
    EnumerateFilters --> FilterValidation
    FilterValidation --> FilterList
    
    FilterList --> EnumerateDevices
    EnumerateDevices --> DeviceInfo
    DeviceInfo --> DeviceList
    
    FilterList --> ExtcapInterfaces
    ExtcapInterfaces --> ExtcapConfig
    ExtcapConfig --> ExtcapDevices
```

Sources: [USBPcapCMD/cmd.c:613-647](), [USBPcapCMD/cmd.c:1123-1146](), [USBPcapCMD/cmd.c:1153-1184]()

## Descriptor Capture and Processing

The tool can inject USB device descriptors into the capture stream to provide context for analysis tools like Wireshark.

### Descriptor Injection Workflow

```mermaid
graph TB
    DescriptorCheck["inject_descriptors Flag"]
    
    subgraph "Descriptor Generation"
        GenerateDescriptors["descriptors_generate_pcap()"]
        DescriptorBuffer["Descriptor Buffer Allocation"]
        DescriptorPCAP["PCAP Format Conversion"]
    end
    
    subgraph "Injection Process"
        ThreadStart["read_thread Start"]
        DescriptorWrite["Write Descriptors First"]
        BufferTracking["Track Written Bytes"]
        NormalCapture["Continue Normal Capture"]
    end
    
    subgraph "Memory Management"
        BufferAlloc["Buffer Allocation"]
        BufferWrite["Incremental Writing"]
        BufferFree["descriptors_free_pcap()"]
    end
    
    DescriptorCheck --> GenerateDescriptors
    GenerateDescriptors --> DescriptorBuffer
    DescriptorBuffer --> DescriptorPCAP
    
    DescriptorPCAP --> ThreadStart
    ThreadStart --> DescriptorWrite
    DescriptorWrite --> BufferTracking
    BufferTracking --> NormalCapture
    
    GenerateDescriptors --> BufferAlloc
    DescriptorWrite --> BufferWrite
    NormalCapture --> BufferFree
```

Sources: [USBPcapCMD/cmd.c:875-880](), [USBPcapCMD/cmd.c:1112-1115]()

## Root Hub Management and Device Filtering

The tool provides sophisticated filtering capabilities to capture traffic from specific devices or device groups.

### Address Filtering System

```mermaid
graph TB
    FilterInit["USBPcapInitAddressFilter()"]
    
    subgraph "Filter Configuration"
        AddressList["address_list Parameter"]
        CaptureAll["capture_all Flag"]
        CaptureNew["capture_new Flag"]
    end
    
    subgraph "Filter Validation"
        ConfigCheck["Capture Configuration Check"]
        EmptyCheck["Empty Capture Detection"]
        FilterSetup["Filter Structure Setup"]
    end
    
    subgraph "Filtering Modes"
        AllDevices["All Connected Devices"]
        SpecificDevices["Specific Device Addresses"]
        NewDevices["Newly Connected Devices"]
    end
    
    FilterInit --> AddressList
    FilterInit --> CaptureAll
    FilterInit --> CaptureNew
    
    AddressList --> ConfigCheck
    CaptureAll --> ConfigCheck
    CaptureNew --> ConfigCheck
    
    ConfigCheck --> EmptyCheck
    EmptyCheck --> FilterSetup
    
    FilterSetup --> AllDevices
    FilterSetup --> SpecificDevices
    FilterSetup --> NewDevices
```

Sources: [USBPcapCMD/cmd.c:834-848](), [USBPcapCMD/cmd.c:1456-1470]()

### Root Hub Hardware ID Management

```mermaid
graph TB
    HWIDInit["init_non_standard_roothub_hwid()"]
    
    subgraph "Registry Management"
        RegistryKey["NonStandardHWIDs Registry Key"]
        USB3Support["USB 3.0 Support Configuration"]
        HWIDList["Hardware ID List Management"]
    end
    
    subgraph "Driver Integration"
        DriverConfig["USBPcap Driver Configuration"]
        FilterAttachment["Filter Attachment Control"]
        DeviceMatching["Device Matching Logic"]
    end
    
    HWIDInit --> RegistryKey
    RegistryKey --> USB3Support
    USB3Support --> HWIDList
    
    HWIDList --> DriverConfig
    DriverConfig --> FilterAttachment
    FilterAttachment --> DeviceMatching
```

Sources: [USBPcapCMD/cmd.c:1456-1458]()

## Version Information and Resources

The tool includes comprehensive version management and resource handling for proper integration with the Windows ecosystem and external tools.

### Version Management

```mermaid
graph TB
    VersionInfo["Version Information"]
    
    subgraph "Version Components"
        CMDVersion["USBPCAPCMD_VERSION_STR"]
        ExtcapVersion["Extcap Version String"]
        HelpURL["Help URL Reference"]
    end
    
    subgraph "Version Usage"
        ExtcapInterface["Extcap Interface"]
        AboutDialog["About Information"]
        VersionDisplay["Version Display"]
    end
    
    subgraph "Resource Integration"
        ResourceFile["Resource File (.rc)"]
        VersionResource["Version Resource"]
        StringResources["String Resources"]
    end
    
    VersionInfo --> CMDVersion
    VersionInfo --> ExtcapVersion
    VersionInfo --> HelpURL
    
    CMDVersion --> ExtcapInterface
    ExtcapVersion --> AboutDialog
    HelpURL --> VersionDisplay
    
    VersionInfo --> ResourceFile
    ResourceFile --> VersionResource
    ResourceFile --> StringResources
```

Sources: [USBPcapCMD/cmd.c:1118-1121](), [USBPcapCMD/cmd.c:1471-1474]()

---

