# Page: USBPcap Overview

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

# Page: USBPcap Driver

# USBPcap Driver

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [USBPcapDriver/SOURCES](USBPcapDriver/SOURCES)
- [USBPcapDriver/USBPcapMain.c](USBPcapDriver/USBPcapMain.c)
- [USBPcapDriver/USBPcapMain.h](USBPcapDriver/USBPcapMain.h)
- [USBPcapDriver/USBPcapPnP.c](USBPcapDriver/USBPcapPnP.c)
- [USBPcapDriver/USBPcapPower.c](USBPcapDriver/USBPcapPower.c)
- [USBPcapDriver/USBPcapQueue.c](USBPcapDriver/USBPcapQueue.c)

</details>



The USBPcap Driver is the kernel-mode filter driver that forms the core of the USBPcap system. This document covers the driver's architecture, initialization, device management, and IRP processing mechanisms. For information about the command-line interface that controls this driver, see [USBPcapCMD Command Line Tool](#3). For details about the build system that compiles the driver, see [Build System](#4).

## Driver Architecture Overview

The USBPcap Driver operates as a Windows Driver Model (WDM) filter driver that intercepts USB traffic by inserting itself into the Windows USB device stack. The driver manages three distinct device types, each with specific responsibilities in the USB packet capture process.

```mermaid
graph TB
    subgraph "Driver Entry Point"
        DriverEntry["DriverEntry()"]
        DispatchSetup["Dispatch Routine Setup"]
        GlobalInit["Global Initialization"]
    end
    
    subgraph "Device Types"
        ControlDevice["Control Device<br/>USBPCAP_MAGIC_CONTROL"]
        RootHubDevice["Root Hub Device<br/>USBPCAP_MAGIC_ROOTHUB"]
        FilterDevice["Filter Device<br/>USBPCAP_MAGIC_DEVICE"]
    end
    
    subgraph "IRP Dispatch Routines"
        DkCreateClose["DkCreateClose<br/>IRP_MJ_CREATE/CLOSE"]
        DkReadWrite["DkReadWrite<br/>IRP_MJ_READ/WRITE"]
        DkDevCtl["DkDevCtl<br/>IRP_MJ_DEVICE_CONTROL"]
        DkInDevCtl["DkInDevCtl<br/>IRP_MJ_INTERNAL_DEVICE_CONTROL"]
        DkPnP["DkPnP<br/>IRP_MJ_PNP"]
        DkPower["DkPower<br/>IRP_MJ_POWER"]
        DkDefault["DkDefault<br/>All Other IRPs"]
    end
    
    subgraph "Device-Specific Processing"
        ControlLogic["Control Device Logic<br/>DkCsqXXX functions"]
        RootHubLogic["Root Hub Logic<br/>DkHubFltPnP"]
        FilterLogic["Filter Logic<br/>DkTgtPnP, DkTgtInDevCtl"]
    end
    
    DriverEntry --> DispatchSetup
    DispatchSetup --> GlobalInit
    
    DriverEntry --> DkCreateClose
    DriverEntry --> DkReadWrite
    DriverEntry --> DkDevCtl
    DriverEntry --> DkInDevCtl
    DriverEntry --> DkPnP
    DriverEntry --> DkPower
    DriverEntry --> DkDefault
    
    DkPnP --> ControlLogic
    DkPnP --> RootHubLogic
    DkPnP --> FilterLogic
    
    DkInDevCtl --> FilterLogic
    
    ControlLogic --> ControlDevice
    RootHubLogic --> RootHubDevice
    FilterLogic --> FilterDevice
```

**Sources:** [USBPcapDriver/USBPcapMain.c:17-54](), [USBPcapDriver/USBPcapMain.h:88-133]()

## Device Types and Magic Numbers

The driver uses three distinct device types, each identified by a unique magic number stored in the device extension. These magic numbers determine how IRPs are processed and which device-specific logic is executed.

| Device Type | Magic Number | Purpose | Key Structures |
|-------------|--------------|---------|----------------|
| Control Device | `USBPCAP_MAGIC_CONTROL` (0xBAD51571) | Provides user-mode interface for capture control | `control.id`, `control.pCaptureObject`, `control.ioCsq` |
| Root Hub Device | `USBPCAP_MAGIC_ROOTHUB` (0xBAD51572) | Filters root hub traffic and manages child devices | `usb.pDeviceData`, circular buffer management |
| Filter Device | `USBPCAP_MAGIC_DEVICE` (0xBAD51573) | Filters individual USB device traffic | `usb.pDeviceData`, endpoint tables, URB processing |

**Sources:** [USBPcapDriver/USBPcapMain.h:88-90](), [USBPcapDriver/USBPcapMain.h:95-133]()

## Driver Entry and Initialization

The `DriverEntry` function serves as the main entry point for the USBPcap Driver. It initializes the driver by setting up dispatch routines, configuring driver runtime options, and preparing global state.

```mermaid
graph TB
    DriverEntry["DriverEntry()"]
    
    subgraph "Driver Runtime Setup"
        Runtime["ExInitializeDriverRuntime<br/>DrvRtPoolNxOptIn"]
        UnloadHandler["pDrvObj->DriverUnload = DkUnload"]
        AddDeviceHandler["pDrvObj->DriverExtension->AddDevice = AddDevice"]
    end
    
    subgraph "Dispatch Routine Assignment"
        DefaultDispatch["All IRPs -> DkDefault"]
        CreateCloseDispatch["CREATE/CLEANUP/CLOSE -> DkCreateClose"]
        ReadWriteDispatch["READ/WRITE -> DkReadWrite"]
        DevCtlDispatch["DEVICE_CONTROL -> DkDevCtl"]
        InternalDevCtlDispatch["INTERNAL_DEVICE_CONTROL -> DkInDevCtl"]
        PnPDispatch["PNP -> DkPnP"]
        PowerDispatch["POWER -> DkPower"]
    end
    
    subgraph "Global State"
        ControlIdInit["g_controlId = 0"]
        SuccessReturn["return STATUS_SUCCESS"]
    end
    
    DriverEntry --> Runtime
    DriverEntry --> UnloadHandler
    DriverEntry --> AddDeviceHandler
    DriverEntry --> DefaultDispatch
    DriverEntry --> CreateCloseDispatch
    DriverEntry --> ReadWriteDispatch
    DriverEntry --> DevCtlDispatch
    DriverEntry --> InternalDevCtlDispatch
    DriverEntry --> PnPDispatch
    DriverEntry --> PowerDispatch
    DriverEntry --> ControlIdInit
    DriverEntry --> SuccessReturn
```

**Sources:** [USBPcapDriver/USBPcapMain.c:17-54]()

## Device Extension Structure

The `DEVICE_EXTENSION` structure serves as the primary data container for each device object created by the driver. It contains common fields used by all device types and a union that provides device-type-specific data.

```mermaid
graph TB
    subgraph "DEVICE_EXTENSION Structure"
        DeviceExtension["DEVICE_EXTENSION"]
        
        subgraph "Common Fields"
            DeviceMagic["deviceMagic<br/>UINT32"]
            ThisDevObj["pThisDevObj<br/>PDEVICE_OBJECT"]
            NextDevObj["pNextDevObj<br/>PDEVICE_OBJECT"]
            DrvObj["pDrvObj<br/>PDRIVER_OBJECT"]
            RemoveLock["removeLock<br/>IO_REMOVE_LOCK"]
            ParentRemoveLock["parentRemoveLock<br/>PIO_REMOVE_LOCK"]
        end
        
        subgraph "Context Union"
            ControlContext["control struct"]
            USBContext["usb struct"]
        end
        
        subgraph "Control Device Context"
            ControlId["id<br/>USHORT"]
            RootHubObject["pRootHubObject<br/>PDEVICE_OBJECT"]
            CaptureObject["pCaptureObject<br/>PFILE_OBJECT"]
            PendIrpList["lePendIrp<br/>LIST_ENTRY"]
            CsqObject["ioCsq<br/>IO_CSQ"]
            CsqSpinLock["csqSpinLock<br/>KSPIN_LOCK"]
        end
        
        subgraph "USB Device Context"
            DeviceData["pDeviceData<br/>PUSBPCAP_DEVICE_DATA"]
        end
    end
    
    DeviceExtension --> DeviceMagic
    DeviceExtension --> ThisDevObj
    DeviceExtension --> NextDevObj
    DeviceExtension --> DrvObj
    DeviceExtension --> RemoveLock
    DeviceExtension --> ParentRemoveLock
    
    DeviceExtension --> ControlContext
    DeviceExtension --> USBContext
    
    ControlContext --> ControlId
    ControlContext --> RootHubObject
    ControlContext --> CaptureObject
    ControlContext --> PendIrpList
    ControlContext --> CsqObject
    ControlContext --> CsqSpinLock
    
    USBContext --> DeviceData
```

**Sources:** [USBPcapDriver/USBPcapMain.h:95-133]()

## IRP Processing Flow

The driver processes I/O Request Packets (IRPs) through a series of dispatch routines that handle different types of requests. The processing flow varies based on the device type and the specific IRP being processed.

```mermaid
graph TB
    IncomingIRP["Incoming IRP"]
    
    subgraph "Common Processing"
        GetDeviceExtension["Get Device Extension"]
        CheckMagicNumber["Check deviceMagic"]
        AcquireRemoveLock["IoAcquireRemoveLock"]
    end
    
    subgraph "Device Type Routing"
        ControlMagic["USBPCAP_MAGIC_CONTROL"]
        RootHubMagic["USBPCAP_MAGIC_ROOTHUB"]
        DeviceMagic["USBPCAP_MAGIC_DEVICE"]
    end
    
    subgraph "Control Device Processing"
        ControlCSQ["Cancel-Safe Queue<br/>DkCsqXXX functions"]
        ControlIOCTL["Control IOCTLs"]
    end
    
    subgraph "Root Hub Processing"
        RootHubPnP["DkHubFltPnP"]
        DeviceRelations["Query Device Relations"]
        CreateChildFilters["DkCreateAndAttachTgt"]
    end
    
    subgraph "Filter Device Processing"
        FilterPnP["DkTgtPnP"]
        FilterInternalDevCtl["DkTgtInDevCtl"]
        USBTrafficAnalysis["URB Analysis"]
    end
    
    subgraph "Common Completion"
        ForwardIRP["Forward to Lower Driver"]
        CompleteIRP["Complete IRP"]
        ReleaseRemoveLock["IoReleaseRemoveLock"]
    end
    
    IncomingIRP --> GetDeviceExtension
    GetDeviceExtension --> CheckMagicNumber
    CheckMagicNumber --> AcquireRemoveLock
    
    AcquireRemoveLock --> ControlMagic
    AcquireRemoveLock --> RootHubMagic
    AcquireRemoveLock --> DeviceMagic
    
    ControlMagic --> ControlCSQ
    ControlMagic --> ControlIOCTL
    
    RootHubMagic --> RootHubPnP
    RootHubPnP --> DeviceRelations
    DeviceRelations --> CreateChildFilters
    
    DeviceMagic --> FilterPnP
    DeviceMagic --> FilterInternalDevCtl
    FilterInternalDevCtl --> USBTrafficAnalysis
    
    ControlCSQ --> ForwardIRP
    ControlIOCTL --> CompleteIRP
    CreateChildFilters --> ForwardIRP
    USBTrafficAnalysis --> ForwardIRP
    
    ForwardIRP --> ReleaseRemoveLock
    CompleteIRP --> ReleaseRemoveLock
```

**Sources:** [USBPcapDriver/USBPcapMain.c:68-108](), [USBPcapDriver/USBPcapPnP.c:11-56]()

## Plug and Play (PnP) Processing

The driver's PnP processing handles device enumeration, attachment, and removal through the `DkPnP` dispatch routine. Different device types require different PnP handling logic.

```mermaid
graph TB
    DkPnP["DkPnP Dispatch"]
    
    subgraph "Device Type Determination"
        CheckRootHub["deviceMagic == USBPCAP_MAGIC_ROOTHUB"]
        CheckDevice["deviceMagic == USBPCAP_MAGIC_DEVICE"]
        CheckControl["deviceMagic == USBPCAP_MAGIC_CONTROL"]
    end
    
    subgraph "Root Hub PnP Handling"
        DkHubFltPnP["DkHubFltPnP"]
        StartDevice["IRP_MN_START_DEVICE"]
        RemoveDevice["IRP_MN_REMOVE_DEVICE"]
        QueryDeviceRelations["IRP_MN_QUERY_DEVICE_RELATIONS"]
        DkHubFltPnpHandleQryDevRels["DkHubFltPnpHandleQryDevRels"]
    end
    
    subgraph "Filter Device PnP Handling"
        DkTgtPnP["DkTgtPnP"]
        TgtStartDevice["IRP_MN_START_DEVICE"]
        TgtRemoveDevice["IRP_MN_REMOVE_DEVICE"]
        TgtQueryDeviceRelations["IRP_MN_QUERY_DEVICE_RELATIONS"]
        GetUSBInfo["USBPcapGetDeviceUSBInfo"]
    end
    
    subgraph "Control Device PnP Handling"
        DefaultForwarding["Default IRP Forwarding"]
        IoSkipCurrentIrpStackLocation["IoSkipCurrentIrpStackLocation"]
        IoCallDriver["IoCallDriver"]
    end
    
    DkPnP --> CheckRootHub
    DkPnP --> CheckDevice
    DkPnP --> CheckControl
    
    CheckRootHub --> DkHubFltPnP
    DkHubFltPnP --> StartDevice
    DkHubFltPnP --> RemoveDevice
    DkHubFltPnP --> QueryDeviceRelations
    QueryDeviceRelations --> DkHubFltPnpHandleQryDevRels
    
    CheckDevice --> DkTgtPnP
    DkTgtPnP --> TgtStartDevice
    DkTgtPnP --> TgtRemoveDevice
    DkTgtPnP --> TgtQueryDeviceRelations
    TgtStartDevice --> GetUSBInfo
    
    CheckControl --> DefaultForwarding
    DefaultForwarding --> IoSkipCurrentIrpStackLocation
    IoSkipCurrentIrpStackLocation --> IoCallDriver
```

**Sources:** [USBPcapDriver/USBPcapPnP.c:11-56](), [USBPcapDriver/USBPcapPnP.c:59-131](), [USBPcapDriver/USBPcapPnP.c:133-216]()

## Cancel-Safe Queue Implementation

The driver implements a cancel-safe queue mechanism for managing pending IRPs in control devices. This ensures that IRPs can be safely cancelled without causing system instability.

```mermaid
graph TB
    subgraph "Cancel-Safe Queue Functions"
        DkCsqInsertIrp["DkCsqInsertIrp"]
        DkCsqRemoveIrp["DkCsqRemoveIrp"]
        DkCsqPeekNextIrp["DkCsqPeekNextIrp"]
        DkCsqAcquireLock["DkCsqAcquireLock"]
        DkCsqReleaseLock["DkCsqReleaseLock"]
        DkCsqCompleteCanceledIrp["DkCsqCompleteCanceledIrp"]
    end
    
    subgraph "Queue Management"
        InsertTailList["InsertTailList"]
        RemoveEntryList["RemoveEntryList"]
        PendIrpList["lePendIrp<br/>LIST_ENTRY"]
        CsqSpinLock["csqSpinLock<br/>KSPIN_LOCK"]
    end
    
    subgraph "IRP Processing"
        IoCsqInsertIrp["IoCsqInsertIrp"]
        IoCsqRemoveNextIrp["IoCsqRemoveNextIrp"]
        FileObjectMatching["FileObject Matching"]
        IRPCompletion["IoCompleteRequest"]
    end
    
    DkCsqInsertIrp --> InsertTailList
    InsertTailList --> PendIrpList
    
    DkCsqRemoveIrp --> RemoveEntryList
    
    DkCsqPeekNextIrp --> FileObjectMatching
    FileObjectMatching --> PendIrpList
    
    DkCsqAcquireLock --> CsqSpinLock
    DkCsqReleaseLock --> CsqSpinLock
    
    DkCsqCompleteCanceledIrp --> IRPCompletion
    
    IoCsqInsertIrp --> DkCsqInsertIrp
    IoCsqRemoveNextIrp --> DkCsqRemoveIrp
```

**Sources:** [USBPcapDriver/USBPcapQueue.c:10-141]()

## Build Configuration

The driver is built using the Windows Driver Kit (WDK) with configuration specified in the `SOURCES` file. This file defines the target type, required libraries, source files, and compilation options.

| Configuration | Value | Purpose |
|---------------|-------|---------|
| `TARGETNAME` | USBPcap | Output driver name |
| `TARGETTYPE` | DRIVER | Build as kernel driver |
| `DRIVERTYPE` | WDM | Windows Driver Model |
| `USBPCAP_VERSION` | 1.5.4.0 | Driver version |
| `C_DEFINES` | -DPOOL_NX_OPTIN=1 | Enable non-executable pool |

**Required Libraries:**
- `Wdm.lib` - Windows Driver Model
- `Wdmsec.lib` - WDM Security
- `Ntstrsafe.lib` - Safe string functions
- `Ntoskrnl.lib` - NT Kernel
- `USBd.lib` - USB driver support

**Source Files:**
- `USBPcapMain.c` - Driver entry and dispatch
- `USBPcapPnP.c` - Plug and Play handling
- `USBPcapPower.c` - Power management
- `USBPcapQueue.c` - Cancel-safe queue
- Additional modules for USB processing, buffering, and device control

**Sources:** [USBPcapDriver/SOURCES:1-36]()

---

# Page: Driver Architecture and Initialization

# Driver Architecture and Initialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [USBPcapDriver/USBPcapMain.c](USBPcapDriver/USBPcapMain.c)
- [USBPcapDriver/USBPcapMain.h](USBPcapDriver/USBPcapMain.h)
- [USBPcapDriver/USBPcapPnP.c](USBPcapDriver/USBPcapPnP.c)
- [USBPcapDriver/USBPcapPower.c](USBPcapDriver/USBPcapPower.c)
- [USBPcapDriver/USBPcapQueue.c](USBPcapDriver/USBPcapQueue.c)

</details>



This document covers the USBPcap kernel-mode filter driver's architecture, initialization process, and core dispatch mechanisms. It focuses on the driver entry point, device extension structures, magic number identification system, and the overall filter driver architecture that enables USB traffic interception.

For information about USB traffic analysis and URB processing, see [2.2](#2.2). For details on data buffering and management, see [2.3](#2.3). For device control and IRP processing specifics, see [2.4](#2.4).

## Driver Entry Point and Initialization

The USBPcap driver follows the standard Windows Driver Model (WDM) initialization pattern. The `DriverEntry` function serves as the main entry point and establishes the driver's dispatch table and core functionality.

```mermaid
graph TB
    DriverEntry["DriverEntry()"]
    DispatchTable["Dispatch Table Setup"]
    MajorFunctions["Major Function Handlers"]
    DriverUnload["Driver Unload Handler"]
    AddDevice["AddDevice Handler"]
    
    DriverEntry --> DispatchTable
    DriverEntry --> DriverUnload
    DriverEntry --> AddDevice
    
    DispatchTable --> MajorFunctions
    
    MajorFunctions --> DkCreateClose["DkCreateClose<br/>(CREATE/CLEANUP/CLOSE)"]
    MajorFunctions --> DkReadWrite["DkReadWrite<br/>(READ/WRITE)"]
    MajorFunctions --> DkDevCtl["DkDevCtl<br/>(DEVICE_CONTROL)"]
    MajorFunctions --> DkInDevCtl["DkInDevCtl<br/>(INTERNAL_DEVICE_CONTROL)"]
    MajorFunctions --> DkPnP["DkPnP<br/>(PNP)"]
    MajorFunctions --> DkPower["DkPower<br/>(POWER)"]
    MajorFunctions --> DkDefault["DkDefault<br/>(Other IRPs)"]
```

The driver initialization process includes:

1. **Runtime Configuration**: For Windows 8+ builds, the driver calls `ExInitializeDriverRuntime(DrvRtPoolNxOptIn)` to opt into non-executable pool memory
2. **Dispatch Table Setup**: All major function handlers are configured to route IRPs to appropriate processing functions
3. **Global Control ID**: A volatile global control ID counter `g_controlId` is initialized to track control device instances
4. **Default Handler**: All unhandled IRP types are routed to `DkDefault` for generic forwarding

**Sources**: [USBPcapDriver/USBPcapMain.c:17-54]()

## Device Extension Architecture

The driver uses a unified device extension structure that adapts based on device type, identified through magic numbers. This architecture supports three distinct device types within a single driver framework.

### Device Extension Structure

```mermaid
graph TB
    subgraph "DEVICE_EXTENSION Structure"
        Magic["deviceMagic<br/>(UINT32)"]
        DeviceObj["pThisDevObj<br/>(PDEVICE_OBJECT)"]
        NextDevObj["pNextDevObj<br/>(PDEVICE_OBJECT)"]
        DriverObj["pDrvObj<br/>(PDRIVER_OBJECT)"]
        RemoveLock["removeLock<br/>(IO_REMOVE_LOCK)"]
        ParentLock["parentRemoveLock<br/>(PIO_REMOVE_LOCK)"]
        Context["context<br/>(Union)"]
    end
    
    Magic --> ControlMagic["USBPCAP_MAGIC_CONTROL<br/>(0xBAD51571)"]
    Magic --> RootHubMagic["USBPCAP_MAGIC_ROOTHUB<br/>(0xBAD51572)"]
    Magic --> DeviceMagic["USBPCAP_MAGIC_DEVICE<br/>(0xBAD51573)"]
    
    Context --> ControlContext["control<br/>(Control Device Context)"]
    Context --> USBContext["usb<br/>(USB Device Context)"]
    
    ControlContext --> ControlID["id (USHORT)"]
    ControlContext --> RootHubObj["pRootHubObject"]
    ControlContext --> CaptureObj["pCaptureObject"]
    ControlContext --> PendingIRP["lePendIrp (LIST_ENTRY)"]
    ControlContext --> CSQ["ioCsq (IO_CSQ)"]
    ControlContext --> SpinLock["csqSpinLock (KSPIN_LOCK)"]
    
    USBContext --> DeviceData["pDeviceData<br/>(PUSBPCAP_DEVICE_DATA)"]
```

The device extension uses a union-based context structure that provides different data layouts based on the device type:

- **Control Devices**: Include cancel-safe queue management, capture object tracking, and root hub references
- **USB Devices**: Contain device-specific data including endpoint tables, URB tracking, and configuration descriptors

**Sources**: [USBPcapDriver/USBPcapMain.h:95-133]()

## Magic Number System

The driver employs a magic number system to identify device types at runtime, enabling polymorphic behavior through a single device extension structure.

| Magic Number | Value | Device Type | Purpose |
|--------------|-------|-------------|---------|
| `USBPCAP_MAGIC_CONTROL` | 0xBAD51571 | Control Device | User-mode interface for capture control |
| `USBPCAP_MAGIC_ROOTHUB` | 0xBAD51572 | Root Hub Filter | Filters attached to USB root hubs |
| `USBPCAP_MAGIC_DEVICE` | 0xBAD51573 | Device Filter | Filters attached to individual USB devices |

This magic number system enables:
- **Runtime Type Identification**: Dispatch routines can determine device type and route to appropriate handlers
- **Polymorphic Dispatch**: Single dispatch functions handle multiple device types with different behaviors
- **Memory Layout Validation**: Debug builds can verify correct device extension usage

**Sources**: [USBPcapDriver/USBPcapMain.h:88-90]()

## Dispatch Routine Architecture

The driver implements a hierarchical dispatch system that routes IRPs based on both major function code and device type.

### Primary Dispatch Flow

```mermaid
graph TB
    IRP["Incoming IRP"]
    
    IRP --> MajorFunction{"Major Function Code"}
    
    MajorFunction --> CreateClose["IRP_MJ_CREATE<br/>IRP_MJ_CLEANUP<br/>IRP_MJ_CLOSE"]
    MajorFunction --> ReadWrite["IRP_MJ_READ<br/>IRP_MJ_WRITE"]
    MajorFunction --> DeviceControl["IRP_MJ_DEVICE_CONTROL"]
    MajorFunction --> InternalControl["IRP_MJ_INTERNAL_DEVICE_CONTROL"]
    MajorFunction --> PnP["IRP_MJ_PNP"]
    MajorFunction --> Power["IRP_MJ_POWER"]
    MajorFunction --> Default["Other Major Functions"]
    
    CreateClose --> DkCreateClose
    ReadWrite --> DkReadWrite
    DeviceControl --> DkDevCtl
    InternalControl --> DkInDevCtl
    PnP --> DkPnP
    Power --> DkPower
    Default --> DkDefault
    
    DkPnP --> DeviceTypeCheck{"Device Magic Number"}
    DeviceTypeCheck --> RootHubPnP["DkHubFltPnP<br/>(Root Hub)"]
    DeviceTypeCheck --> DevicePnP["DkTgtPnP<br/>(Device)"]
    DeviceTypeCheck --> DefaultPnP["Default Processing"]
```

### Device Type-Specific Dispatch

The PnP dispatch routine demonstrates the magic number-based routing system:

```mermaid
graph TB
    DkPnP["DkPnP()"]
    
    DkPnP --> MagicCheck{"deviceMagic Value"}
    
    MagicCheck --> RootHub["USBPCAP_MAGIC_ROOTHUB<br/>(0xBAD51572)"]
    MagicCheck --> Device["USBPCAP_MAGIC_DEVICE<br/>(0xBAD51573)"]
    MagicCheck --> Other["Other Magic Numbers"]
    
    RootHub --> DkHubFltPnP["DkHubFltPnP()"]
    Device --> DkTgtPnP["DkTgtPnP()"]
    Other --> DefaultProcessing["Default IRP Processing"]
    
    DkHubFltPnP --> HubPnPTypes["IRP_MN_START_DEVICE<br/>IRP_MN_REMOVE_DEVICE<br/>IRP_MN_QUERY_DEVICE_RELATIONS"]
    DkTgtPnP --> DevicePnPTypes["IRP_MN_START_DEVICE<br/>IRP_MN_REMOVE_DEVICE<br/>IRP_MN_QUERY_DEVICE_RELATIONS"]
```

**Sources**: [USBPcapDriver/USBPcapPnP.c:11-56](), [USBPcapDriver/USBPcapMain.c:31-49]()

## Filter Driver Architecture

The USBPcap driver implements a layered filter architecture that integrates with the Windows USB stack at multiple levels.

### USB Stack Integration

```mermaid
graph TB
    subgraph "User Mode"
        USBPcapCMD["USBPcapCMD.exe"]
        Applications["USB Applications"]
    end
    
    subgraph "Kernel Mode - USBPcap Driver"
        ControlDevice["Control Device<br/>(USBPCAP_MAGIC_CONTROL)"]
        RootHubFilter["Root Hub Filter<br/>(USBPCAP_MAGIC_ROOTHUB)"]
        DeviceFilter["Device Filter<br/>(USBPCAP_MAGIC_DEVICE)"]
    end
    
    subgraph "Windows USB Stack"
        USBHub["USB Hub Driver"]
        USBPort["USB Port Driver"]
        USBCore["USB Core Stack"]
        USBHostController["USB Host Controller"]
    end
    
    USBPcapCMD --> ControlDevice
    Applications --> USBCore
    
    ControlDevice --> RootHubFilter
    RootHubFilter --> USBHub
    DeviceFilter --> USBPort
    
    USBHub --> USBPort
    USBPort --> USBCore
    USBCore --> USBHostController
    
    RootHubFilter -.-> DeviceFilter
    DeviceFilter -.-> ControlDevice
```

### Device Data Structure

The `USBPCAP_DEVICE_DATA` structure maintains device-specific information and relationships within the filter hierarchy:

```mermaid
graph TB
    subgraph "USBPCAP_DEVICE_DATA Structure"
        ParentFilter["pParentFlt<br/>(PDEVICE_OBJECT)"]
        NextParentFilter["pNextParentFlt<br/>(PDEVICE_OBJECT)"]
        PreviousChildren["previousChildren<br/>(PDEVICE_OBJECT*)"]
        
        PropertyData["properData<br/>(BOOLEAN)"]
        ParentPort["parentPort<br/>(ULONG)"]
        IsHub["isHub<br/>(BOOLEAN)"]
        DeviceAddress["deviceAddress<br/>(USHORT)"]
        
        TablesLock["tablesSpinLock<br/>(KSPIN_LOCK)"]
        EndpointTable["endpointTable<br/>(PRTL_GENERIC_TABLE)"]
        URBTable["URBIrpTable<br/>(PRTL_GENERIC_TABLE)"]
        
        RootData["pRootData<br/>(PUSBPCAP_ROOTHUB_DATA)"]
        ConfigDescriptor["descriptor<br/>(PUSB_CONFIGURATION_DESCRIPTOR)"]
    end
    
    ParentFilter --> FilterHierarchy["Filter Chain Management"]
    PreviousChildren --> ChildTracking["Child Device Tracking"]
    PropertyData --> DeviceInfo["Device Information"]
    TablesLock --> DataTables["Endpoint & URB Tables"]
    RootData --> RootHubData["Root Hub Data Reference"]
```

**Sources**: [USBPcapDriver/USBPcapMain.h:60-86]()

## Remove Lock Management

The driver implements comprehensive remove lock management to handle device removal scenarios safely across all device types.

### Remove Lock Usage Pattern

```mermaid
graph TB
    IRPArrival["IRP Arrival"]
    
    IRPArrival --> AcquireLock["IoAcquireRemoveLock()"]
    AcquireLock --> LockSuccess{"Lock Acquired?"}
    
    LockSuccess --> Yes["Success"]
    LockSuccess --> No["Failed"]
    
    No --> CompleteError["Complete IRP with Error"]
    Yes --> ProcessIRP["Process IRP"]
    
    ProcessIRP --> IRPComplete["IRP Processing Complete"]
    IRPComplete --> ReleaseLock["IoReleaseRemoveLock()"]
    
    subgraph "Remove Device Handling"
        RemoveIRP["IRP_MN_REMOVE_DEVICE"]
        RemoveIRP --> ReleaseAndWait["IoReleaseRemoveLockAndWait()"]
        ReleaseAndWait --> DetachAndDelete["Detach and Delete Device"]
    end
```

The remove lock pattern ensures:
- **Thread Safety**: Prevents device deletion during active IRP processing
- **Graceful Shutdown**: Waits for all active IRPs to complete before device removal
- **Hierarchy Management**: Properly handles parent-child relationships during removal

**Sources**: [USBPcapDriver/USBPcapMain.c:76-82](), [USBPcapDriver/USBPcapPnP.c:63-69]()

## Cancel-Safe Queue Implementation

Control devices implement a cancel-safe queue system for managing pending read operations from user-mode applications.

### Queue Management Structure

```mermaid
graph TB
    subgraph "Cancel-Safe Queue Components"
        CSQ["ioCsq<br/>(IO_CSQ)"]
        PendingList["lePendIrp<br/>(LIST_ENTRY)"]
        SpinLock["csqSpinLock<br/>(KSPIN_LOCK)"]
    end
    
    CSQ --> InsertIRP["DkCsqInsertIrp()"]
    CSQ --> RemoveIRP["DkCsqRemoveIrp()"]
    CSQ --> PeekIRP["DkCsqPeekNextIrp()"]
    CSQ --> AcquireLock["DkCsqAcquireLock()"]
    CSQ --> ReleaseLock["DkCsqReleaseLock()"]
    CSQ --> CompleteCanceled["DkCsqCompleteCanceledIrp()"]
    
    PendingList --> IRPQueue["Queued Read IRPs"]
    SpinLock --> Synchronization["Thread Synchronization"]
    
    subgraph "Queue Operations"
        Insert["Insert IRP to Tail"]
        Remove["Remove Specific IRP"]
        Peek["Find Next IRP by Context"]
        Cleanup["Cancel All IRPs for File Object"]
    end
```

**Sources**: [USBPcapDriver/USBPcapQueue.c:10-139]()

---

# Page: USB Traffic Analysis

# USB Traffic Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [USBPcapDriver/USBPcapURB.c](USBPcapDriver/USBPcapURB.c)

</details>



This document describes how the USBPcap driver analyzes USB Request Blocks (URBs) to extract and process USB traffic for packet capture. The analysis system intercepts URBs at different stages of processing and converts them into standardized packet formats for logging.

For information about the buffer management and storage of captured packets, see [Data Buffering and Management](#2.3). For details about the overall driver architecture, see [Driver Architecture and Initialization](#2.1).

## URB Analysis Overview

The USB traffic analysis system is centered around the `USBPcapAnalyzeURB()` function, which processes URBs both on their way to the USB bus driver (pre-processing) and when they return from the bus driver (post-processing). This dual-stage analysis allows the system to capture both outbound requests and inbound responses.

```mermaid
graph TB
    subgraph "URB Analysis Flow"
        IRP["IRP with URB"]
        AnalyzeURB["USBPcapAnalyzeURB()"]
        PreProcess["Pre-processing<br/>(post=FALSE)"]
        PostProcess["Post-processing<br/>(post=TRUE)"]
        
        IRP --> AnalyzeURB
        AnalyzeURB --> PreProcess
        AnalyzeURB --> PostProcess
    end
    
    subgraph "URB Function Processing"
        FunctionSwitch["Switch on URB Function"]
        ControlTransfer["Control Transfer<br/>Analysis"]
        BulkInterrupt["Bulk/Interrupt<br/>Transfer Analysis"]
        Isochronous["Isochronous<br/>Transfer Analysis"]
        Configuration["Configuration<br/>Management"]
        UnknownURB["Unknown URB<br/>Handling"]
        
        PreProcess --> FunctionSwitch
        PostProcess --> FunctionSwitch
        FunctionSwitch --> ControlTransfer
        FunctionSwitch --> BulkInterrupt
        FunctionSwitch --> Isochronous
        FunctionSwitch --> Configuration
        FunctionSwitch --> UnknownURB
    end
    
    subgraph "Output Generation"
        PacketHeader["Packet Header<br/>Creation"]
        BufferWrite["Buffer Write<br/>Operation"]
        
        ControlTransfer --> PacketHeader
        BulkInterrupt --> PacketHeader
        Isochronous --> PacketHeader
        Configuration --> PacketHeader
        UnknownURB --> PacketHeader
        PacketHeader --> BufferWrite
    end
```

Sources: [USBPcapDriver/USBPcapURB.c:306-1288]()

## Transfer Type Analysis

The driver supports analysis of all major USB transfer types, each with specialized processing logic to handle their unique characteristics.

### Control Transfer Analysis

Control transfers are the most complex to analyze because they involve multiple stages and can be wrapped from other URB function types. The `USBPcapAnalyzeControlTransfer()` function handles both setup and complete stages.

```mermaid
graph TB
    subgraph "Control Transfer Processing"
        ControlURB["Control Transfer URB"]
        DirectionCheck["Check Transfer Direction<br/>USBD_TRANSFER_DIRECTION_IN"]
        SetupStage["Setup Stage<br/>(post=FALSE)"]
        CompleteStage["Complete Stage<br/>(post=TRUE)"]
        
        ControlURB --> DirectionCheck
        DirectionCheck --> SetupStage
        DirectionCheck --> CompleteStage
    end
    
    subgraph "Setup Stage Components"
        SetupPacket["Setup Packet<br/>(8 bytes)"]
        OutData["OUT Data<br/>(if direction OUT)"]
        
        SetupStage --> SetupPacket
        SetupStage --> OutData
    end
    
    subgraph "Complete Stage Components"
        InData["IN Data<br/>(if direction IN)"]
        Status["Status Information"]
        
        CompleteStage --> InData
        CompleteStage --> Status
    end
    
    subgraph "Wrapped URB Functions"
        SelectConfig["SELECT_CONFIGURATION"]
        SelectInterface["SELECT_INTERFACE"]
        GetDescriptor["GET_DESCRIPTOR"]
        VendorClass["VENDOR/CLASS Requests"]
        
        SelectConfig --> ControlURB
        SelectInterface --> ControlURB
        GetDescriptor --> ControlURB
        VendorClass --> ControlURB
    end
```

Sources: [USBPcapDriver/USBPcapURB.c:170-298](), [USBPcapDriver/USBPcapURB.c:467-887]()

### Bulk and Interrupt Transfer Analysis

Bulk and interrupt transfers share the same URB structure and are processed by the same code path. The system determines the transfer type from the endpoint information stored in the endpoint table.

| URB Function | Transfer Type | Direction Handling | Data Capture Timing |
|--------------|---------------|-------------------|---------------------|
| `URB_FUNCTION_BULK_OR_INTERRUPT_TRANSFER` | Bulk or Interrupt | Determined from endpoint address bit 7 | OUT: pre-process, IN: post-process |

Sources: [USBPcapDriver/USBPcapURB.c:889-976]()

### Isochronous Transfer Analysis

Isochronous transfers are the most complex due to their packet-based nature and variable data layout. The system supports up to 1024 packets per transfer and implements data compaction for inbound transfers.

```mermaid
graph TB
    subgraph "Isochronous Transfer Processing"
        IsochURB["URB_FUNCTION_ISOCH_TRANSFER"]
        PacketLimit["Check Packet Limit<br/>(max 1024)"]
        HeaderAlloc["Allocate Packet Header<br/>+ ISO_PACKET array"]
        
        IsochURB --> PacketLimit
        PacketLimit --> HeaderAlloc
    end
    
    subgraph "Data Compaction (Inbound)"
        CompactCheck["Check if Inbound<br/>+ post-process"]
        CompactCalc["Calculate Compacted Length<br/>Sum of packet lengths"]
        PayloadArray["Create Payload Entry Array"]
        CompactData["Compact Data<br/>Remove gaps"]
        
        HeaderAlloc --> CompactCheck
        CompactCheck --> CompactCalc
        CompactCalc --> PayloadArray
        PayloadArray --> CompactData
    end
    
    subgraph "Header Population"
        CopyPackets["Copy ISO_PACKET structures"]
        SetFrameInfo["Set StartFrame, NumberOfPackets,<br/>ErrorCount"]
        
        HeaderAlloc --> CopyPackets
        CopyPackets --> SetFrameInfo
    end
```

Sources: [USBPcapDriver/USBPcapURB.c:978-1156]()

## URB Function Processing

The driver handles numerous URB function types, each requiring specific processing logic. The main processing occurs in a large switch statement that maps URB functions to their respective handlers.

### Configuration Management URBs

Configuration-related URBs require special handling because they modify the device's endpoint configuration, which affects subsequent traffic analysis.

| URB Function | Processing Stage | Special Handling |
|--------------|------------------|------------------|
| `URB_FUNCTION_SELECT_CONFIGURATION` | Post-process only | Parses interface information, stores configuration descriptor |
| `URB_FUNCTION_SELECT_INTERFACE` | Post-process only | Parses interface information, requires stored configuration |

The `USBPcapParseInterfaceInformation()` function extracts endpoint information from these URBs and updates the endpoint table for future traffic analysis.

Sources: [USBPcapDriver/USBPcapURB.c:333-426](), [USBPcapDriver/USBPcapURB.c:77-168]()

### Descriptor and Status URBs

These URBs are internally converted to control transfers with appropriate setup packets:

```mermaid
graph LR
    subgraph "Descriptor URBs"
        GetDescDevice["GET_DESCRIPTOR_FROM_DEVICE"]
        GetDescInterface["GET_DESCRIPTOR_FROM_INTERFACE"]
        GetDescEndpoint["GET_DESCRIPTOR_FROM_ENDPOINT"]
        SetDescDevice["SET_DESCRIPTOR_TO_DEVICE"]
        SetDescInterface["SET_DESCRIPTOR_TO_INTERFACE"]
        SetDescEndpoint["SET_DESCRIPTOR_TO_ENDPOINT"]
    end
    
    subgraph "Status URBs"
        GetStatusDevice["GET_STATUS_FROM_DEVICE"]
        GetStatusInterface["GET_STATUS_FROM_INTERFACE"]
        GetStatusEndpoint["GET_STATUS_FROM_ENDPOINT"]
        GetStatusOther["GET_STATUS_FROM_OTHER"]
    end
    
    subgraph "Control Transfer Wrapper"
        WrapTransfer["_URB_CONTROL_TRANSFER<br/>wrapper structure"]
        SetupPacketGen["Setup Packet<br/>Generation"]
        ControlAnalysis["USBPcapAnalyzeControlTransfer()"]
    end
    
    GetDescDevice --> WrapTransfer
    GetDescInterface --> WrapTransfer
    GetDescEndpoint --> WrapTransfer
    SetDescDevice --> WrapTransfer
    SetDescInterface --> WrapTransfer
    SetDescEndpoint --> WrapTransfer
    
    GetStatusDevice --> WrapTransfer
    GetStatusInterface --> WrapTransfer
    GetStatusEndpoint --> WrapTransfer
    GetStatusOther --> WrapTransfer
    
    WrapTransfer --> SetupPacketGen
    SetupPacketGen --> ControlAnalysis
```

Sources: [USBPcapDriver/USBPcapURB.c:611-787]()

## Data Extraction and Buffering

The system uses `USBPcapURBGetBufferPointer()` to safely extract data from URBs, handling both direct buffer pointers and Memory Descriptor Lists (MDLs).

### Buffer Pointer Resolution

The function handles three scenarios for buffer access:
1. **Zero length**: Returns `NULL`
2. **Direct buffer**: Returns the buffer pointer directly
3. **MDL buffer**: Uses `MmGetSystemAddressForMdlSafe()` to get a system address

Sources: [USBPcapDriver/USBPcapURB.c:49-75]()

### Unknown URB Handling

The system maintains a table of unknown URB functions encountered during pre-processing. This allows it to log URBs that change function type between submission and completion.

```mermaid
graph TB
    subgraph "Unknown URB Processing"
        UnknownPre["Unknown URB<br/>(pre-process)"]
        RecordTable["Record in URB IRP Table<br/>USBPcapAddURBIRPInfo()"]
        UnknownPost["Unknown URB<br/>(post-process)"]
        CheckTable["Check URB IRP Table<br/>USBPcapObtainURBIRPInfo()"]
        LogUnknown["Log Unknown URB<br/>with original info"]
        
        UnknownPre --> RecordTable
        UnknownPost --> CheckTable
        CheckTable --> LogUnknown
    end
```

Sources: [USBPcapDriver/USBPcapURB.c:1241-1287](), [USBPcapDriver/USBPcapURB.c:319-328](), [USBPcapDriver/USBPcapURB.c:435-463]()

## Packet Header Generation

Each analyzed URB generates one or more packet headers depending on the transfer type and stage. The headers contain standardized information that allows the captured traffic to be properly interpreted.

### Common Header Fields

All packet headers include these standard fields:
- `headerLen`: Size of the header structure
- `irpId`: Unique identifier from the IRP pointer
- `status`: URB completion status
- `function`: Original URB function code
- `info`: Processing stage flags (e.g., `USBPCAP_INFO_PDO_TO_FDO`)
- `bus`: Bus identifier from root hub data
- `device`: Device address
- `endpoint`: Endpoint address with direction bit
- `transfer`: Transfer type classification
- `dataLength`: Amount of data attached to the packet

### Transfer Type Classification

The system maps URB functions to standardized transfer types:

| Transfer Type | URB Functions | Header Structure |
|---------------|---------------|------------------|
| `USBPCAP_TRANSFER_CONTROL` | Control transfers and wrapped functions | `USBPCAP_BUFFER_CONTROL_HEADER` |
| `USBPCAP_TRANSFER_BULK` | Bulk transfers | `USBPCAP_BUFFER_PACKET_HEADER` |
| `USBPCAP_TRANSFER_INTERRUPT` | Interrupt transfers | `USBPCAP_BUFFER_PACKET_HEADER` |
| `USBPCAP_TRANSFER_ISOCHRONOUS` | Isochronous transfers | `USBPCAP_BUFFER_ISOCH_HEADER` |
| `USBPCAP_TRANSFER_IRP_INFO` | Pipe operations, frame requests | `USBPCAP_BUFFER_PACKET_HEADER` |
| `USBPCAP_TRANSFER_UNKNOWN` | Unrecognized URB functions | `USBPCAP_BUFFER_PACKET_HEADER` |

Sources: [USBPcapDriver/USBPcapURB.c:193-231](), [USBPcapDriver/USBPcapURB.c:897-940](), [USBPcapDriver/USBPcapURB.c:1020-1045]()

---

# Page: Data Buffering and Management

# Data Buffering and Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [USBPcapDriver/USBPcapBuffer.c](USBPcapDriver/USBPcapBuffer.c)
- [USBPcapDriver/USBPcapBuffer.h](USBPcapDriver/USBPcapBuffer.h)

</details>



This document covers the circular buffer implementation used by the USBPcap driver to store captured USB packets in PCAP format. The buffering system handles memory allocation, data storage, and retrieval operations for USB traffic analysis.

For information about USB traffic analysis and packet processing, see [USB Traffic Analysis](#2.2). For details about device control and IRP processing, see [Device Control and IRP Processing](#2.4).

## Buffer Architecture Overview

The USBPcap driver uses a circular buffer implementation to store captured USB packets. The buffer is managed at the root hub level and accessed through control devices for data retrieval.

```mermaid
graph TB
    subgraph "Root Hub Level"
        RootHubData["USBPCAP_ROOTHUB_DATA"]
        CircularBuffer["Circular Buffer<br/>(NonPagedPool)"]
        BufferLock["bufferLock<br/>(KSPIN_LOCK)"]
    end
    
    subgraph "Buffer State"
        ReadOffset["readOffset<br/>(UINT32)"]
        WriteOffset["writeOffset<br/>(UINT32)"]
        BufferSize["bufferSize<br/>(UINT32)"]
        SnapLen["snaplen<br/>(UINT32)"]
    end
    
    subgraph "Control Operations"
        SetUpBuffer["USBPcapSetUpBuffer()"]
        RemoveBuffer["USBPcapBufferRemoveBuffer()"]
        InitializeBuffer["USBPcapBufferInitializeBuffer()"]
    end
    
    subgraph "Data Operations"
        WritePacket["USBPcapBufferWritePacket()"]
        ReadData["USBPcapBufferRead()"]
        HandleReadIrp["USBPcapBufferHandleReadIrp()"]
    end
    
    RootHubData --> CircularBuffer
    RootHubData --> BufferLock
    RootHubData --> ReadOffset
    RootHubData --> WriteOffset
    RootHubData --> BufferSize
    RootHubData --> SnapLen
    
    SetUpBuffer --> CircularBuffer
    RemoveBuffer --> CircularBuffer
    InitializeBuffer --> CircularBuffer
    
    WritePacket --> CircularBuffer
    ReadData --> CircularBuffer
    HandleReadIrp --> ReadData
```

Sources: [USBPcapDriver/USBPcapBuffer.c:1-673](), [USBPcapDriver/USBPcapBuffer.h:1-52]()

## Circular Buffer Implementation

The circular buffer uses read and write offsets to manage data storage. The buffer can handle wrap-around conditions and maintains proper synchronization through spinlocks.

### Buffer State Management

The buffer maintains several key state variables:

| Variable | Type | Purpose |
|----------|------|---------|
| `buffer` | `PVOID` | Pointer to allocated memory |
| `bufferSize` | `UINT32` | Total buffer size in bytes |
| `readOffset` | `UINT32` | Position for next read operation |
| `writeOffset` | `UINT32` | Position for next write operation |
| `snaplen` | `UINT32` | Maximum packet size to capture |

### Free Space Calculation

```mermaid
graph TB
    subgraph "Buffer States"
        Empty["Empty Buffer<br/>readOffset == writeOffset<br/>Free: bufferSize - 1"]
        ReadGreater["Read > Write<br/>XXXXXXXW.....RXXXXXXX<br/>Free: readOffset - writeOffset - 1"]
        WriteGreater["Write > Read<br/>....RXXXXXXXXXXW.....<br/>Free: bufferSize - writeOffset + readOffset - 1"]
    end
    
    subgraph "Functions"
        GetBufferFree["USBPcapGetBufferFree()"]
        GetBufferAllocated["USBPcapGetBufferAllocated()"]
    end
    
    GetBufferFree --> Empty
    GetBufferFree --> ReadGreater
    GetBufferFree --> WriteGreater
    
    GetBufferAllocated --> Empty
    GetBufferAllocated --> ReadGreater
    GetBufferAllocated --> WriteGreater
```

Sources: [USBPcapDriver/USBPcapBuffer.c:13-80]()

## Buffer Lifecycle Management

The buffer lifecycle includes allocation, initialization, and deallocation operations managed through specific functions.

### Buffer Setup and Configuration

```mermaid
graph LR
    subgraph "Setup Process"
        SetUpBuffer["USBPcapSetUpBuffer()"]
        AllocatePool["ExAllocatePoolWithTag()<br/>NonPagedPool<br/>USBPCAP_BUFFER_TAG"]
        AcquireLock["KeAcquireSpinLock()<br/>bufferLock"]
        WriteGlobalHeader["USBPcapWriteGlobalHeader()"]
    end
    
    subgraph "Configuration"
        SetSnaplen["USBPcapSetSnaplenSize()"]
        MinSize["Minimum: 4096 bytes"]
        MaxSize["Maximum: 134217728 bytes"]
    end
    
    subgraph "Cleanup"
        RemoveBuffer["USBPcapBufferRemoveBuffer()"]
        FreePool["ExFreePool()"]
        ReleaseLock["KeReleaseSpinLock()"]
    end
    
    SetUpBuffer --> AllocatePool
    AllocatePool --> AcquireLock
    AcquireLock --> WriteGlobalHeader
    
    SetSnaplen --> MinSize
    SetSnaplen --> MaxSize
    
    RemoveBuffer --> FreePool
    FreePool --> ReleaseLock
```

Sources: [USBPcapDriver/USBPcapBuffer.c:247-363]()

## Data Read and Write Operations

The buffer supports both atomic read and write operations with proper synchronization and error handling.

### Write Operations

The buffer write system handles packet data with PCAP headers and manages payload entries:

```mermaid
graph TB
    subgraph "Write Entry Points"
        WritePacket["USBPcapBufferWritePacket()"]
        WriteTimestampedPacket["USBPcapBufferWriteTimestampedPacket()"]
        WritePayload["USBPcapBufferWritePayload()"]
        WriteTimestampedPayload["USBPcapBufferWriteTimestampedPayload()"]
    end
    
    subgraph "Internal Write Functions"
        StorePacket["USBPcapBufferStorePacket()"]
        WriteUnsafe["USBPcapBufferWriteUnsafe()"]
        BufferWrite["USBPcapBufferWrite()"]
    end
    
    subgraph "Data Components"
        PcapHeader["pcaprec_hdr_t"]
        PacketHeader["USBPCAP_BUFFER_PACKET_HEADER"]
        PayloadEntries["USBPCAP_PAYLOAD_ENTRY[]"]
    end
    
    WritePacket --> WriteTimestampedPacket
    WritePayload --> WriteTimestampedPayload
    WriteTimestampedPacket --> StorePacket
    WriteTimestampedPayload --> StorePacket
    
    StorePacket --> PcapHeader
    StorePacket --> PacketHeader
    StorePacket --> PayloadEntries
    StorePacket --> WriteUnsafe
    
    WriteUnsafe --> BufferWrite
```

Sources: [USBPcapDriver/USBPcapBuffer.c:621-672](), [USBPcapDriver/USBPcapBuffer.c:544-619]()

### Read Operations

Read operations handle both immediate data retrieval and queued IRP processing:

```mermaid
graph TB
    subgraph "Read Entry Points"
        HandleReadIrp["USBPcapBufferHandleReadIrp()"]
        BufferRead["USBPcapBufferRead()"]
    end
    
    subgraph "IRP Processing"
        GetMdlAddress["MmGetSystemAddressForMdlSafe()"]
        GetMdlByteCount["MmGetMdlByteCount()"]
        CsqInsertIrp["IoCsqInsertIrp()"]
        CompletePendedIrp["USBPcapBufferCompletePendedReadIrp()"]
    end
    
    subgraph "Data Flow"
        CheckAvailable["Check Available Data"]
        CopyData["RtlCopyMemory()"]
        UpdateOffsets["Update readOffset"]
        CompleteIrp["IoCompleteRequest()"]
    end
    
    HandleReadIrp --> GetMdlAddress
    GetMdlAddress --> GetMdlByteCount
    GetMdlByteCount --> BufferRead
    
    BufferRead --> CheckAvailable
    CheckAvailable --> CopyData
    CopyData --> UpdateOffsets
    
    HandleReadIrp --> CsqInsertIrp
    CsqInsertIrp --> CompletePendedIrp
    CompletePendedIrp --> CompleteIrp
```

Sources: [USBPcapDriver/USBPcapBuffer.c:393-517](), [USBPcapDriver/USBPcapBuffer.c:149-222]()

## PCAP Format Handling

The buffer stores data in standard PCAP format with proper headers and timestamp conversion.

### PCAP Header Structure

The system writes both global PCAP headers and per-packet headers:

| Header Type | Structure | Purpose |
|-------------|-----------|---------|
| Global Header | `pcap_hdr_t` | File format identification |
| Packet Header | `pcaprec_hdr_t` | Per-packet metadata |
| USB Header | `USBPCAP_BUFFER_PACKET_HEADER` | USB-specific data |

### Timestamp Conversion

The system converts Windows timestamps to PCAP format:

```mermaid
graph LR
    subgraph "Timestamp Processing"
        WindowsTime["Windows FILETIME<br/>(100ns units since 1601)"]
        UnixEpoch["Unix Epoch Conversion<br/>-11644473600 seconds"]
        PcapSeconds["ts_sec<br/>(seconds since 1970)"]
        PcapMicroseconds["ts_usec<br/>(microseconds)"]
    end
    
    subgraph "Conversion Functions"
        GetCurrentTimestamp["USBPcapGetCurrentTimestamp()"]
        InitializePcapHeader["USBPcapInitializePcapHeader()"]
    end
    
    WindowsTime --> UnixEpoch
    UnixEpoch --> PcapSeconds
    WindowsTime --> PcapMicroseconds
    
    GetCurrentTimestamp --> InitializePcapHeader
    InitializePcapHeader --> PcapSeconds
    InitializePcapHeader --> PcapMicroseconds
```

Sources: [USBPcapDriver/USBPcapBuffer.c:520-538](), [USBPcapDriver/USBPcapBuffer.c:229-245]()

## Synchronization and Thread Safety

The buffer implementation uses spinlocks to ensure thread-safe access across multiple contexts.

### Lock Management

```mermaid
graph TB
    subgraph "Synchronization Points"
        BufferLock["bufferLock<br/>(KSPIN_LOCK)"]
        AcquireLock["KeAcquireSpinLock()"]
        ReleaseLock["KeReleaseSpinLock()"]
    end
    
    subgraph "Critical Sections"
        WriteOperation["Write Operations"]
        ReadOperation["Read Operations"]
        BufferSetup["Buffer Setup/Teardown"]
        IrpCompletion["IRP Completion"]
    end
    
    subgraph "Lock Ordering"
        BufferFirst["Buffer Lock First"]
        NoNestedLocks["No Nested Locks"]
        ReleaseBeforeIrp["Release Before IRP Completion"]
    end
    
    BufferLock --> AcquireLock
    AcquireLock --> WriteOperation
    AcquireLock --> ReadOperation
    AcquireLock --> BufferSetup
    AcquireLock --> IrpCompletion
    
    WriteOperation --> ReleaseLock
    ReadOperation --> ReleaseLock
    BufferSetup --> ReleaseLock
    IrpCompletion --> ReleaseLock
    
    AcquireLock --> BufferFirst
    BufferFirst --> NoNestedLocks
    NoNestedLocks --> ReleaseBeforeIrp
```

Sources: [USBPcapDriver/USBPcapBuffer.c:270-306](), [USBPcapDriver/USBPcapBuffer.c:462-517]()

## Memory Management and Resource Handling

The buffer system manages memory allocation and handles resource constraints properly.

### Memory Allocation Strategy

| Component | Pool Type | Tag | Size Limits |
|-----------|-----------|-----|-------------|
| Buffer Memory | `NonPagedPool` | `USBPCAP_BUFFER_TAG` | 4KB - 128MB |
| Packet Headers | Stack | N/A | Fixed size |
| Payload Entries | Referenced | N/A | Variable |

### Error Handling

The system handles various error conditions:

```mermaid
graph TB
    subgraph "Error Conditions"
        InsufficientMemory["STATUS_INSUFFICIENT_RESOURCES"]
        InvalidParameter["STATUS_INVALID_PARAMETER"]
        BufferTooSmall["STATUS_BUFFER_TOO_SMALL"]
        Unsuccessful["STATUS_UNSUCCESSFUL"]
    end
    
    subgraph "Error Sources"
        AllocationFailed["Memory Allocation Failed"]
        InvalidSize["Invalid Buffer Size"]
        NoFreeSpace["No Free Space"]
        BufferNotReady["Buffer Not Ready"]
    end
    
    subgraph "Recovery Actions"
        ReturnError["Return Error Status"]
        QueueIrp["Queue IRP for Later"]
        DropPacket["Drop Packet Data"]
        RetryOperation["Retry Operation"]
    end
    
    AllocationFailed --> InsufficientMemory
    InvalidSize --> InvalidParameter
    NoFreeSpace --> InsufficientMemory
    BufferNotReady --> Unsuccessful
    
    InsufficientMemory --> ReturnError
    InvalidParameter --> ReturnError
    BufferTooSmall --> ReturnError
    Unsuccessful --> QueueIrp
```

Sources: [USBPcapDriver/USBPcapBuffer.c:254-267](), [USBPcapDriver/USBPcapBuffer.c:582-588]()

---

# Page: Device Control and IRP Processing

# Device Control and IRP Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [USBPcapDriver/USBPcapDeviceControl.c](USBPcapDriver/USBPcapDeviceControl.c)
- [USBPcapDriver/USBPcapGenReq.c](USBPcapDriver/USBPcapGenReq.c)
- [USBPcapDriver/USBPcapRootHubControl.c](USBPcapDriver/USBPcapRootHubControl.c)

</details>



This document covers how the USBPcap driver handles I/O Request Packets (IRPs) and device control operations. It explains the driver's IRP dispatch mechanism, IOCTL handling, and the different types of device objects the driver creates and manages.

For information about USB traffic analysis and URB processing, see [USB Traffic Analysis](#2.2). For details about the circular buffer used to store captured data, see [Data Buffering and Management](#2.3).

## IRP Processing Architecture

The USBPcap driver implements a layered approach to IRP processing, with different handlers for different device types and IRP major functions.

### IRP Dispatch Flow

```mermaid
graph TD
    IRP["IRP Received"] --> DriverEntry["Driver Entry Point"]
    DriverEntry --> MajorFunction{"Major Function"}
    
    MajorFunction --> CREATE["IRP_MJ_CREATE"]
    MajorFunction --> CLOSE["IRP_MJ_CLOSE"]
    MajorFunction --> CLEANUP["IRP_MJ_CLEANUP"]
    MajorFunction --> READ["IRP_MJ_READ"]
    MajorFunction --> WRITE["IRP_MJ_WRITE"]
    MajorFunction --> DEVCTL["IRP_MJ_DEVICE_CONTROL"]
    MajorFunction --> INTERNAL["IRP_MJ_INTERNAL_DEVICE_CONTROL"]
    
    CREATE --> DkCreateClose["DkCreateClose()"]
    CLOSE --> DkCreateClose
    CLEANUP --> DkCreateClose
    READ --> DkReadWrite["DkReadWrite()"]
    WRITE --> DkReadWrite
    DEVCTL --> DkDevCtl["DkDevCtl()"]
    INTERNAL --> DkInDevCtl["DkInDevCtl()"]
    
    DkCreateClose --> DeviceType1{"Device Type"}
    DkReadWrite --> DeviceType2{"Device Type"}
    DkDevCtl --> DeviceType3{"Device Type"}
    DkInDevCtl --> DeviceType4{"Device Type"}
    
    DeviceType1 --> ROOTHUB1["USBPCAP_MAGIC_ROOTHUB"]
    DeviceType1 --> DEVICE1["USBPCAP_MAGIC_DEVICE"]
    DeviceType1 --> CONTROL1["USBPCAP_MAGIC_CONTROL"]
    
    DeviceType3 --> ROOTHUB3["USBPCAP_MAGIC_ROOTHUB"]
    DeviceType3 --> DEVICE3["USBPCAP_MAGIC_DEVICE"]
    DeviceType3 --> CONTROL3["USBPCAP_MAGIC_CONTROL"]
    
    DeviceType4 --> ROOTHUB4["USBPCAP_MAGIC_ROOTHUB"]
    DeviceType4 --> DEVICE4["USBPCAP_MAGIC_DEVICE"]
    
    ROOTHUB1 --> Forward1["Forward to Next Device"]
    DEVICE1 --> Forward2["Forward to Next Device"]
    CONTROL1 --> HandleControl1["Handle Control Operations"]
    
    ROOTHUB3 --> Forward3["Forward to Next Device"]
    DEVICE3 --> Forward4["Forward to Next Device"]
    CONTROL3 --> HandleUSBPcapControlIOCTL["HandleUSBPcapControlIOCTL()"]
    
    ROOTHUB4 --> Forward5["Forward to Next Device"]
    DEVICE4 --> DkTgtInDevCtl["DkTgtInDevCtl()"]
    
    DkTgtInDevCtl --> URBCheck{"IOCTL_INTERNAL_USB_SUBMIT_URB?"}
    URBCheck --> YES["Yes"] --> USBPcapAnalyzeURB["USBPcapAnalyzeURB()"]
    URBCheck --> NO["No"] --> Forward6["Forward to Next Device"]
    
    USBPcapAnalyzeURB --> ForwardWithCompletion["Forward with Completion Routine"]
    ForwardWithCompletion --> DkTgtInDevCtlCompletion["DkTgtInDevCtlCompletion()"]
```

Sources: [USBPcapDriver/USBPcapDeviceControl.c:142-192](), [USBPcapDriver/USBPcapGenReq.c:13-105](), [USBPcapDriver/USBPcapDeviceControl.c:202-257]()

## Device Types and Magic Numbers

The driver creates three distinct types of device objects, each identified by a magic number and handled differently:

| Device Type | Magic Number | Purpose | IRP Handling |
|-------------|--------------|---------|--------------|
| Root Hub Filter | `USBPCAP_MAGIC_ROOTHUB` | Filters root hub traffic | Forward to next device |
| Device Filter | `USBPCAP_MAGIC_DEVICE` | Intercepts USB device traffic | URB analysis and forwarding |
| Control Device | `USBPCAP_MAGIC_CONTROL` | User-mode interface | Handle USBPcap-specific operations |

### Device Type Processing Flow

```mermaid
graph LR
    subgraph "USBPCAP_MAGIC_ROOTHUB"
        RH_IRP["IRP"] --> RH_Skip["IoSkipCurrentIrpStackLocation()"]
        RH_Skip --> RH_Forward["IoCallDriver(pNextDevObj)"]
    end
    
    subgraph "USBPCAP_MAGIC_DEVICE"
        DEV_IRP["IRP"] --> DEV_Check{"Internal Device Control?"}
        DEV_Check --> DEV_YES["Yes"] --> DEV_URB["DkTgtInDevCtl()"]
        DEV_Check --> DEV_NO["No"] --> DEV_Forward["Forward to Next Device"]
        DEV_URB --> DEV_Analyze["USBPcapAnalyzeURB()"]
        DEV_Analyze --> DEV_Complete["Completion Routine"]
    end
    
    subgraph "USBPCAP_MAGIC_CONTROL"
        CTRL_IRP["IRP"] --> CTRL_Type{"IRP Type"}
        CTRL_Type --> CTRL_CREATE["CREATE"] --> CTRL_Access["Check Access Rights"]
        CTRL_Type --> CTRL_READ["READ"] --> CTRL_Buffer["USBPcapBufferHandleReadIrp()"]
        CTRL_Type --> CTRL_DEVCTL["DEVICE_CONTROL"] --> CTRL_IOCTL["HandleUSBPcapControlIOCTL()"]
        CTRL_Type --> CTRL_CLEANUP["CLEANUP"] --> CTRL_Stop["Stop Filtering & Cleanup"]
    end
```

Sources: [USBPcapDriver/USBPcapDeviceControl.c:161-167](), [USBPcapDriver/USBPcapDeviceControl.c:224-241](), [USBPcapDriver/USBPcapGenReq.c:40-100]()

## IOCTL Handling

The control device handles several USBPcap-specific IOCTLs for configuration and operation:

### IOCTL Operations

```mermaid
graph TD
    IOCTL["IOCTL Request"] --> AccessCheck{"Access Check"}
    AccessCheck --> HubSymlink["IOCTL_USBPCAP_GET_HUB_SYMLINK"]
    AccessCheck --> CaptureOnly["Capture-Only IOCTLs"]
    
    HubSymlink --> GetInterfaces["USBPcapGetHubInterfaces()"]
    GetInterfaces --> CopyBuffer["Copy to Output Buffer"]
    
    CaptureOnly --> SetupBuffer["IOCTL_USBPCAP_SETUP_BUFFER"]
    CaptureOnly --> StartFilter["IOCTL_USBPCAP_START_FILTERING"]
    CaptureOnly --> StopFilter["IOCTL_USBPCAP_STOP_FILTERING"]
    CaptureOnly --> SetSnaplen["IOCTL_USBPCAP_SET_SNAPLEN_SIZE"]
    
    SetupBuffer --> USBPcapSetUpBuffer["USBPcapSetUpBuffer()"]
    StartFilter --> SetFilter["Set Address Filter"]
    StopFilter --> ClearFilter["Clear Address Filter"]
    SetSnaplen --> USBPcapSetSnaplenSize["USBPcapSetSnaplenSize()"]
```

Sources: [USBPcapDriver/USBPcapDeviceControl.c:14-137]()

### IOCTL Implementation Details

The `HandleUSBPcapControlIOCTL()` function processes different IOCTL codes:

- **`IOCTL_USBPCAP_GET_HUB_SYMLINK`**: Available to all handles, returns hub interface information
- **`IOCTL_USBPCAP_SETUP_BUFFER`**: Sets up circular buffer for packet capture
- **`IOCTL_USBPCAP_START_FILTERING`**: Configures address filtering for specific USB devices
- **`IOCTL_USBPCAP_STOP_FILTERING`**: Stops packet filtering
- **`IOCTL_USBPCAP_SET_SNAPLEN_SIZE`**: Sets maximum packet capture length

Access control is enforced through the `allowCapture` parameter, which is determined by comparing the file object with the capture handle stored in `pCaptureObject`.

Sources: [USBPcapDriver/USBPcapDeviceControl.c:54-136]()

## URB Interception and Analysis

The driver intercepts USB Request Blocks (URBs) at the device filter level to capture USB traffic.

### URB Processing Flow

```mermaid
sequenceDiagram
    participant "USB Driver" as USB
    participant "USBPcap Filter" as Filter
    participant "USB Stack" as Stack
    participant "Analysis" as URB_Analysis
    participant "Buffer" as Buffer
    
    USB->>Filter: "IOCTL_INTERNAL_USB_SUBMIT_URB"
    Filter->>Filter: "DkTgtInDevCtl()"
    Filter->>URB_Analysis: "USBPcapAnalyzeURB(pUrb, FALSE)"
    URB_Analysis->>Buffer: "Write URB data (pre-processing)"
    Filter->>Stack: "IoCallDriver() with completion routine"
    Stack->>Stack: "Process URB"
    Stack->>Filter: "Complete IRP"
    Filter->>Filter: "DkTgtInDevCtlCompletion()"
    Filter->>URB_Analysis: "USBPcapAnalyzeURB(pUrb, TRUE)"
    URB_Analysis->>Buffer: "Write URB data (post-processing)"
    Filter->>USB: "Complete IRP"
```

Sources: [USBPcapDriver/USBPcapDeviceControl.c:276-310](), [USBPcapDriver/USBPcapDeviceControl.c:312-338]()

The URB interception happens in two phases:
1. **Pre-processing**: URB is analyzed before being sent to the lower driver
2. **Post-processing**: URB is analyzed after completion to capture response data

Sources: [USBPcapDriver/USBPcapDeviceControl.c:286-288](), [USBPcapDriver/USBPcapDeviceControl.c:331-333]()

## Control Device Management

Control devices provide the user-mode interface for USBPcap operations. Each root hub gets an associated control device.

### Control Device Creation

```mermaid
graph TD
    CreateRequest["USBPcapCreateRootHubControlDevice()"] --> GetID["InterlockedIncrement(&g_controlId)"]
    GetID --> BuildNames["Build Device Names"]
    BuildNames --> CreateDevice["IoCreateDeviceSecure()"]
    CreateDevice --> SetSecurity["Apply Security Descriptor"]
    SetSecurity --> CreateSymlink["IoCreateSymbolicLink()"]
    CreateSymlink --> InitExtension["Initialize Device Extension"]
    InitExtension --> InitCSQ["Initialize Cancel-Safe Queue"]
    InitCSQ --> Success["Return Control Device"]
    
    BuildNames --> NTName["\\Device\\USBPcap{id}"]
    BuildNames --> SymLink["\\DosDevices\\USBPcap{id}"]
```

Sources: [USBPcapDriver/USBPcapRootHubControl.c:26-144]()

### Access Control

The control device implements a sophisticated access control mechanism:

- **Privileged Access**: Handles with `READ_CONTROL` or `FILE_READ_DATA` flags get exclusive capture rights
- **Unprivileged Access**: Handles with only `FILE_READ_ATTRIBUTES` can only call `IOCTL_USBPCAP_GET_HUB_SYMLINK`
- **Exclusive Capture**: Only one privileged handle can exist at a time

The `pCaptureObject` field in the device extension stores the file object of the privileged handle.

Sources: [USBPcapDriver/USBPcapGenReq.c:55-64](), [USBPcapDriver/USBPcapDeviceControl.c:177-180]()

## Remove Lock Management

All IRP processing functions use remove locks to ensure safe device removal:

```mermaid
graph LR
    IRPReceived["IRP Received"] --> AcquireLock["IoAcquireRemoveLock()"]
    AcquireLock --> Success{"Success?"}
    Success --> No["No"] --> CompleteError["Complete IRP with Error"]
    Success --> Yes["Yes"] --> ProcessIRP["Process IRP"]
    ProcessIRP --> ReleaseLock["IoReleaseRemoveLock()"]
    ReleaseLock --> Return["Return Status"]
```

Sources: [USBPcapDriver/USBPcapDeviceControl.c:151-157](), [USBPcapDriver/USBPcapGenReq.c:22-28]()

---

# Page: Filter Management and Device Attachment

# Filter Management and Device Attachment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [USBPcapDriver/USBPcapFilterManager.c](USBPcapDriver/USBPcapFilterManager.c)

</details>



This document covers the USBPcap driver's filter management system and device attachment mechanisms. The filter manager is responsible for attaching the USBPcap driver to USB devices in the Windows device stack, managing device-specific data structures, and handling device lifecycle events.

For information about the overall driver architecture and initialization, see [Driver Architecture and Initialization](#2.1). For details about USB traffic analysis after device attachment, see [USB Traffic Analysis](#2.2).

## Overview

The USBPcap driver operates as a filter driver that attaches to USB devices at different levels of the device stack. It distinguishes between root hub devices and regular USB devices, applying different attachment strategies for each type. The filter manager handles device attachment, data structure allocation, and cleanup operations throughout the device lifecycle.

## Device Types and Magic Numbers

The filter manager uses magic numbers to identify different types of filter objects:

| Magic Number | Device Type | Description |
|--------------|-------------|-------------|
| `USBPCAP_MAGIC_ROOTHUB` | Root Hub Filter | Attached to USB root hub devices |
| `USBPCAP_MAGIC_DEVICE` | Device Filter | Attached to regular USB devices |
| `USBPCAP_MAGIC_CONTROL` | Control Device | User-mode interface devices |

Sources: [USBPcapDriver/USBPcapFilterManager.c:24-25](), [USBPcapDriver/USBPcapFilterManager.c:237](), [USBPcapDriver/USBPcapFilterManager.c:344]()

## Device Attachment Architecture

```mermaid
graph TB
    subgraph "Windows Device Stack"
        PDO["PDO (Physical Device Object)"]
        LowerFilter["Lower Filter Drivers"]
        FDO["FDO (Functional Device Object)"]
        UpperFilter["Upper Filter Drivers"]
    end
    
    subgraph "USBPcap Filter Objects"
        RootHubFilter["Root Hub Filter\n(USBPCAP_MAGIC_ROOTHUB)"]
        DeviceFilter["Device Filter\n(USBPCAP_MAGIC_DEVICE)"]
        ControlDevice["Control Device\n(USBPCAP_MAGIC_CONTROL)"]
    end
    
    subgraph "Device Extensions"
        RootHubDevExt["DEVICE_EXTENSION\n(Root Hub)"]
        DeviceDevExt["DEVICE_EXTENSION\n(Device)"]
        ControlDevExt["DEVICE_EXTENSION\n(Control)"]
    end
    
    subgraph "Device Data"
        RootHubData["USBPCAP_ROOTHUB_DATA\n- Buffer management\n- Filtering state\n- Reference counting"]
        DeviceData["USBPCAP_DEVICE_DATA\n- Device address\n- Parent relationships\n- Endpoint tables"]
    end
    
    RootHubFilter --> RootHubDevExt
    DeviceFilter --> DeviceDevExt
    ControlDevice --> ControlDevExt
    
    RootHubDevExt --> RootHubData
    DeviceDevExt --> DeviceData
    DeviceData --> RootHubData
    
    RootHubFilter -.->|"IoAttachDeviceToDeviceStack"| PDO
    DeviceFilter -.->|"IoAttachDeviceToDeviceStack"| FDO
```

Sources: [USBPcapDriver/USBPcapFilterManager.c:208-294](), [USBPcapDriver/USBPcapFilterManager.c:320-388]()

## Root Hub Device Attachment

The `AddDevice()` function handles attachment to USB root hub devices. This function is called by the Windows Plug and Play manager when a root hub device is detected.

### Root Hub Attachment Process

```mermaid
sequenceDiagram
    participant PnP as "PnP Manager"
    participant AddDevice as "AddDevice()"
    participant IoSystem as "I/O System"
    participant DeviceStack as "Device Stack"
    
    PnP->>AddDevice: "Call with root hub PDO"
    AddDevice->>AddDevice: "USBPcapIsDeviceRootHub()"
    
    alt Is Root Hub
        AddDevice->>IoSystem: "IoCreateDevice()"
        IoSystem->>AddDevice: "Return filter device object"
        AddDevice->>AddDevice: "Initialize DEVICE_EXTENSION"
        AddDevice->>AddDevice: "USBPcapAllocateDeviceData()"
        AddDevice->>DeviceStack: "IoAttachDeviceToDeviceStack()"
        DeviceStack->>AddDevice: "Return next device object"
        AddDevice->>AddDevice: "USBPcapCreateRootHubControlDevice()"
        AddDevice->>PnP: "STATUS_SUCCESS"
    else Not Root Hub
        AddDevice->>PnP: "STATUS_SUCCESS (no attachment)"
    end
```

### Root Hub Device Extension Initialization

The root hub device extension is initialized with specific characteristics:

- **Device Magic**: Set to `USBPCAP_MAGIC_ROOTHUB`
- **Remove Lock**: Initialized for safe device removal
- **Device Data**: Allocated with root hub-specific data structures
- **Control Device**: Created for user-mode communication

Sources: [USBPcapDriver/USBPcapFilterManager.c:208-294]()

## Regular Device Attachment

Regular USB devices are attached using the `DkCreateAndAttachTgt()` function, which is called when a USB device is detected on a root hub.

### Device Attachment Process

```mermaid
flowchart TD
    Start["DkCreateAndAttachTgt()"] --> CreateDevice["IoCreateDevice()"]
    CreateDevice --> InitDevExt["Initialize DEVICE_EXTENSION"]
    InitDevExt --> AllocData["USBPcapAllocateDeviceData()"]
    AllocData --> InitLock["IoInitializeRemoveLock()"]
    InitLock --> AttachStack["IoAttachDeviceToDeviceStack()"]
    AttachStack --> SetFlags["Set device object flags"]
    SetFlags --> AcquireLock["IoAcquireRemoveLock()"]
    AcquireLock --> Success["Return STATUS_SUCCESS"]
    
    CreateDevice -->|"Failure"| Cleanup["Cleanup and return error"]
    AllocData -->|"Failure"| Cleanup
    AttachStack -->|"Failure"| Cleanup
```

### Device Extension Properties

Regular device extensions have the following properties:

| Property | Value | Description |
|----------|-------|-------------|
| `deviceMagic` | `USBPCAP_MAGIC_DEVICE` | Identifies as device filter |
| `parentRemoveLock` | Parent's remove lock | Reference to parent's remove lock |
| `pNextDevObj` | Next device object | Lower device in stack |
| `pThisDevObj` | This device object | Current filter device |

Sources: [USBPcapDriver/USBPcapFilterManager.c:320-388]()

## Device Data Allocation

The `USBPcapAllocateDeviceData()` function allocates and initializes device-specific data structures. The allocation process differs for root hubs and regular devices.

### Device Data Structure Hierarchy

```mermaid
graph TB
    subgraph "Root Hub Device"
        RootDevExt["DEVICE_EXTENSION\n(Root Hub)"]
        RootDevData["USBPCAP_DEVICE_DATA"]
        RootHubDataStruct["USBPCAP_ROOTHUB_DATA"]
    end
    
    subgraph "Regular Device"
        DevExt["DEVICE_EXTENSION\n(Device)"]
        DevData["USBPCAP_DEVICE_DATA"]
    end
    
    subgraph "Shared Root Hub Data"
        Buffer["Circular Buffer"]
        FilterState["USBPCAP_ADDRESS_FILTER"]
        RefCount["Reference Count"]
    end
    
    RootDevExt --> RootDevData
    RootDevData --> RootHubDataStruct
    RootHubDataStruct --> Buffer
    RootHubDataStruct --> FilterState
    RootHubDataStruct --> RefCount
    
    DevExt --> DevData
    DevData -.->|"Shared Reference"| RootHubDataStruct
    
    subgraph "Per-Device Tables"
        EndpointTable["Endpoint Table"]
        URBIrpTable["URB/IRP Table"]
        DescriptorData["Descriptor Data"]
    end
    
    RootDevData --> EndpointTable
    RootDevData --> URBIrpTable
    RootDevData --> DescriptorData
    
    DevData --> EndpointTable
    DevData --> URBIrpTable
    DevData --> DescriptorData
```

### Device Data Allocation Logic

For root hub devices:
- Allocates `USBPCAP_ROOTHUB_DATA` structure
- Initializes circular buffer for packet storage
- Sets up address filtering state
- Initializes reference count to 1

For regular devices:
- References parent's `USBPCAP_ROOTHUB_DATA`
- Increments reference count on shared data
- Sets up parent-child relationships

Sources: [USBPcapDriver/USBPcapFilterManager.c:83-189]()

## Device Data Components

### USBPCAP_DEVICE_DATA Structure

| Field | Type | Description |
|-------|------|-------------|
| `deviceAddress` | `UCHAR` | USB device address (255 = unknown) |
| `parentPort` | `UCHAR` | Parent hub port number |
| `isHub` | `BOOLEAN` | Whether device is a hub |
| `properData` | `BOOLEAN` | Whether device data is valid |
| `pRootData` | `PUSBPCAP_ROOTHUB_DATA` | Pointer to root hub data |
| `endpointTable` | `PVOID` | Endpoint information table |
| `URBIrpTable` | `PVOID` | URB/IRP tracking table |
| `descriptor` | `PVOID` | Device descriptor data |

### USBPCAP_ROOTHUB_DATA Structure

| Field | Type | Description |
|-------|------|-------------|
| `buffer` | `PVOID` | Circular buffer for packets |
| `bufferLock` | `KSPIN_LOCK` | Buffer access synchronization |
| `readOffset` | `ULONG` | Current read position |
| `writeOffset` | `ULONG` | Current write position |
| `bufferSize` | `ULONG` | Total buffer size |
| `snaplen` | `ULONG` | Packet snapshot length |
| `filter` | `USBPCAP_ADDRESS_FILTER` | Address filtering state |
| `refCount` | `LONG` | Reference count |

Sources: [USBPcapDriver/USBPcapFilterManager.c:103-114](), [USBPcapDriver/USBPcapFilterManager.c:136-156]()

## Device Detachment and Cleanup

Device detachment involves properly cleaning up device objects, releasing locks, and freeing allocated memory.

### Detachment Process Flow

```mermaid
sequenceDiagram
    participant PnP as "PnP Manager"
    participant DetachFunc as "Detach Function"
    participant DevExt as "Device Extension"
    participant IoSystem as "I/O System"
    
    PnP->>DetachFunc: "Device removal request"
    DetachFunc->>DevExt: "Release parent remove lock"
    DetachFunc->>IoSystem: "IoDetachDevice()"
    IoSystem->>DetachFunc: "Detach complete"
    DetachFunc->>IoSystem: "IoDeleteDevice()"
    IoSystem->>DetachFunc: "Delete complete"
    DetachFunc->>DetachFunc: "USBPcapFreeDeviceData()"
    DetachFunc->>PnP: "Cleanup complete"
```

### Root Hub Detachment

The `DkDetachAndDeleteHubFilt()` function handles root hub filter detachment:

1. Releases parent remove lock (if applicable)
2. Detaches from the device stack using `IoDetachDevice()`
3. Deletes the filter device object with `IoDeleteDevice()`
4. Frees device data structures

### Regular Device Detachment

The `DkDetachAndDeleteTgt()` function handles regular device detachment:

1. Releases parent remove lock
2. Detaches from device stack
3. Deletes filter device object
4. Frees device data with reference counting

Sources: [USBPcapDriver/USBPcapFilterManager.c:296-315](), [USBPcapDriver/USBPcapFilterManager.c:390-409]()

## Memory Management and Reference Counting

The filter manager uses reference counting to manage shared `USBPCAP_ROOTHUB_DATA` structures between root hubs and their child devices.

### Reference Counting Logic

```mermaid
stateDiagram-v2
    [*] --> RootHubCreated: "Root hub filter created\n(refCount = 1)"
    RootHubCreated --> DeviceAttached: "Child device attached\n(refCount++)"
    DeviceAttached --> DeviceAttached: "More devices attached\n(refCount++)"
    DeviceAttached --> DeviceDetached: "Device detached\n(refCount--)"
    DeviceDetached --> DeviceDetached: "More devices detached\n(refCount--)"
    DeviceDetached --> RootHubOnly: "refCount = 1"
    RootHubOnly --> Cleanup: "Root hub detached\n(refCount = 0)"
    Cleanup --> [*]: "Memory freed"
```

### Memory Cleanup Process

The `USBPcapFreeDeviceData()` function handles proper cleanup:

1. **Reference Count Check**: Decrements reference count on shared root hub data
2. **Conditional Cleanup**: Frees root hub data only when reference count reaches zero
3. **Table Cleanup**: Frees endpoint and URB/IRP tables using dedicated functions
4. **Buffer Cleanup**: Frees circular buffer and other allocated memory
5. **Descriptor Cleanup**: Frees cached device descriptor data

Sources: [USBPcapDriver/USBPcapFilterManager.c:15-78]()

## Device Name Resolution

The filter manager provides functionality to resolve symbolic links to actual device names through the `DkGetHubDevName()` function.

### Symbolic Link Resolution Process

```mermaid
flowchart LR
    Input["Symbolic Link Path\n(e.g., \\??\\USB#ROOT_HUB30#...)"] 
    --> OpenLink["ZwOpenSymbolicLinkObject()"]
    --> QueryLink["ZwQuerySymbolicLinkObject()"]
    --> Output["Device Name\n(e.g., \\Device\\USBPDO-4)"]
    
    OpenLink -->|"Failure"| Error["Return error status"]
    QueryLink -->|"Failure"| Error
    QueryLink --> Close["ZwClose()"]
    Close --> Output
```

This functionality supports user-mode applications in identifying and accessing specific USB devices through the filter interface.

Sources: [USBPcapDriver/USBPcapFilterManager.c:415-468]()

---

# Page: Data Structures and Helper Functions

# Data Structures and Helper Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [USBPcapDriver/USBPcapHelperFunctions.c](USBPcapDriver/USBPcapHelperFunctions.c)
- [USBPcapDriver/USBPcapHelperFunctions.h](USBPcapDriver/USBPcapHelperFunctions.h)
- [USBPcapDriver/USBPcapTables.c](USBPcapDriver/USBPcapTables.c)
- [USBPcapDriver/USBPcapTables.h](USBPcapDriver/USBPcapTables.h)
- [USBPcapDriver/USBPcapURB.h](USBPcapDriver/USBPcapURB.h)

</details>



This document covers the internal data structures, generic table implementations, and utility functions used throughout the USBPcap driver. These components provide the foundation for managing USB device information, endpoint tracking, IRP correlation, and device filtering operations.

For information about how these structures are used in USB traffic analysis, see [USB Traffic Analysis](#2.2). For details about the data buffering system that uses these structures, see [Data Buffering and Management](#2.3).

## Core Data Structures

The driver uses several key data structures to track USB endpoints and correlate IRP requests with their completions.

### USB Endpoint Information Structure

The `USBPCAP_ENDPOINT_INFO` structure stores essential information about USB endpoints:

```mermaid
classDiagram
    class USBPCAP_ENDPOINT_INFO {
        +USBD_PIPE_HANDLE handle
        +USBD_PIPE_TYPE type
        +UCHAR endpointAddress
        +USHORT deviceAddress
    }
    
    class USBPCAP_INTERNAL_ENDPOINT_INFO {
        +RTL_SPLAY_LINKS links
        +LIST_ENTRY entry
        +USBPCAP_ENDPOINT_INFO info
    }
    
    USBPCAP_INTERNAL_ENDPOINT_INFO --> USBPCAP_ENDPOINT_INFO : "contains"
```

Sources: [USBPcapDriver/USBPcapTables.h:12-19](), [USBPcapDriver/USBPcapTables.c:12-17]()

### URB IRP Tracking Structure

The `USBPCAP_URB_IRP_INFO` structure correlates IRP requests with their timing and status information:

```mermaid
classDiagram
    class USBPCAP_URB_IRP_INFO {
        +PIRP irp
        +LARGE_INTEGER timestamp
        +USBD_STATUS status
        +USHORT function
        +UCHAR info
        +USHORT bus
        +USHORT device
    }
    
    class USBPCAP_INTERNAL_URB_IRP_INFO {
        +RTL_SPLAY_LINKS links
        +LIST_ENTRY entry
        +USBPCAP_URB_IRP_INFO info
    }
    
    USBPCAP_INTERNAL_URB_IRP_INFO --> USBPCAP_URB_IRP_INFO : "contains"
```

Sources: [USBPcapDriver/USBPcapTables.h:38-49](), [USBPcapDriver/USBPcapTables.c:211-216]()

## Helper Functions for Device Management

The driver provides several utility functions for interacting with Windows USB device stack and retrieving device information.

### Device Information Retrieval

```mermaid
flowchart TD
    A["USBPcapGetTargetDevicePdo()"] --> B["IRP_MN_QUERY_DEVICE_RELATIONS"]
    B --> C["TargetDeviceRelation"]
    C --> D["Returns PDO reference"]
    
    E["USBPcapGetDeviceUSBInfo()"] --> A
    E --> F["USBPcapGetTargetDevicePort()"]
    F --> G["USBPcapGetNumberOfPorts()"]
    G --> H["IOCTL_USB_GET_NODE_INFORMATION"]
    
    E --> I["USBPcapGetNodeInformation()"]
    I --> J["IOCTL_USB_GET_NODE_CONNECTION_INFORMATION"]
    
    K["USBPcapIsDeviceRootHub()"] --> A
    K --> L["DevicePropertyHardwareID"]
    L --> M["Compare against known Root Hub IDs"]
```

Sources: [USBPcapDriver/USBPcapHelperFunctions.c:41-97](), [USBPcapDriver/USBPcapHelperFunctions.c:651-719](), [USBPcapDriver/USBPcapHelperFunctions.c:813-924]()

### Port and Hub Management

The driver implements functions to enumerate USB ports and identify hub devices:

| Function | Purpose | Key IOCTLs Used |
|----------|---------|----------------|
| `USBPcapGetNumberOfPorts()` | Get port count from hub | `IOCTL_USB_GET_NODE_INFORMATION` |
| `USBPcapGetDriverKeyName()` | Get driver key for specific port | `IOCTL_USB_GET_NODE_CONNECTION_DRIVERKEY_NAME` |
| `USBPcapGetHubInterfaces()` | Get hub symbolic links | `IoGetDeviceInterfaces()` |
| `USBPcapGetNodeInformation()` | Get connection info for port | `IOCTL_USB_GET_NODE_CONNECTION_INFORMATION` |

Sources: [USBPcapDriver/USBPcapHelperFunctions.c:486-549](), [USBPcapDriver/USBPcapHelperFunctions.c:273-402](), [USBPcapDriver/USBPcapHelperFunctions.c:933-964](), [USBPcapDriver/USBPcapHelperFunctions.c:553-615]()

## Generic Table Implementation

The driver uses Windows RTL generic tables to manage endpoint and IRP information with efficient lookup and storage.

### Table Architecture

```mermaid
flowchart TD
    A["RTL_GENERIC_TABLE"] --> B["USBPcapAllocateRoutine()"]
    A --> C["USBPcapFreeRoutine()"]
    A --> D["USBPcapCompareEndpointInfo()"]
    A --> E["USBPcapCompareURBIRPInfo()"]
    
    F["Endpoint Table"] --> A
    G["URB IRP Table"] --> A
    
    F --> H["USBPcapAddEndpointInfo()"]
    F --> I["USBPcapRemoveEndpointInfo()"]
    F --> J["USBPcapGetEndpointInfo()"]
    
    G --> K["USBPcapAddURBIRPInfo()"]
    G --> L["USBPcapRemoveURBIRPInfo()"]
    G --> M["USBPcapObtainURBIRPInfo()"]
```

Sources: [USBPcapDriver/USBPcapTables.c:97-105](), [USBPcapDriver/USBPcapTables.c:89-95](), [USBPcapDriver/USBPcapTables.c:107-128](), [USBPcapDriver/USBPcapTables.c:288-309]()

### Table Operations

The endpoint table supports standard operations with proper synchronization:

| Operation | Function | Purpose |
|-----------|----------|---------|
| Initialize | `USBPcapInitializeEndpointTable()` | Create new table with callbacks |
| Add | `USBPcapAddEndpointInfo()` | Insert or update endpoint info |
| Remove | `USBPcapRemoveEndpointInfo()` | Delete endpoint by handle |
| Lookup | `USBPcapGetEndpointInfo()` | Find endpoint by handle |
| Retrieve | `USBPcapRetrieveEndpointInfo()` | Thread-safe lookup with spinlock |
| Cleanup | `USBPcapFreeEndpointTable()` | Free all elements and table |

Sources: [USBPcapDriver/USBPcapTables.c:152-176](), [USBPcapDriver/USBPcapTables.c:39-64](), [USBPcapDriver/USBPcapTables.c:19-37](), [USBPcapDriver/USBPcapTables.c:71-87](), [USBPcapDriver/USBPcapTables.c:178-208](), [USBPcapDriver/USBPcapTables.c:130-144]()

## Device Filtering System

The driver implements a bitmap-based filtering system to selectively capture traffic from specific USB devices.

### Address Filter Structure

```mermaid
flowchart LR
    A["USBPCAP_ADDRESS_FILTER"] --> B["filterAll: BOOLEAN"]
    A --> C["addresses[4]: UINT32"]
    
    D["Device Address (0-127)"] --> E["Range = address / 32"]
    D --> F["Index = address % 32"]
    
    E --> G["addresses[range]"]
    F --> H["Bit position"]
    
    G --> I["Check/Set bit at position"]
    H --> I
```

The filtering functions operate on this bitmap structure:

| Function | Purpose | Range |
|----------|---------|-------|
| `USBPcapIsDeviceFiltered()` | Check if device address is filtered | 0-127 |
| `USBPcapSetDeviceFiltered()` | Mark device address as filtered | 0-127 |
| `USBPcapGetAddressRangeAndIndex()` | Calculate bitmap position | Internal helper |

Sources: [USBPcapDriver/USBPcapHelperFunctions.c:984-1010](), [USBPcapDriver/USBPcapHelperFunctions.c:1012-1026](), [USBPcapDriver/USBPcapHelperFunctions.c:971-982]()

## Time Management

The driver provides timestamp functionality with different precision levels based on Windows version:

### Timestamp Implementation

```mermaid
flowchart TD
    A["USBPcapGetCurrentTimestamp()"] --> B{"Windows Version"}
    B -->|"<= Windows 7"| C["KeQuerySystemTime()"]
    B -->|"> Windows 7"| D["KeQuerySystemTimePrecise()"]
    
    C --> E["~10ms precision"]
    D --> F["High precision"]
    
    E --> G["LARGE_INTEGER timestamp"]
    F --> G
```

Sources: [USBPcapDriver/USBPcapHelperFunctions.c:1028-1044]()

## Registry Integration

The driver integrates with Windows registry to handle non-standard root hub hardware IDs:

### Registry Query Implementation

```mermaid
flowchart TD
    A["IsHwidNonStandardRootHub()"] --> B["RtlQueryRegistryValues()"]
    B --> C["RTL_REGISTRY_SERVICES"]
    C --> D["USBPcap service key"]
    D --> E["NonStandardHWIDs value"]
    
    E --> F["QueryCompareHwid()"]
    F --> G["Compare with input HWID"]
    G --> H["Return match result"]
```

Sources: [USBPcapDriver/USBPcapHelperFunctions.c:772-801](), [USBPcapDriver/USBPcapHelperFunctions.c:723-764]()

---

# Page: Driver Installation and Configuration

# Driver Installation and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README](README)
- [USBPcapDriver/USBPcap.inx](USBPcapDriver/USBPcap.inx)
- [USBPcapDriver/makefile.inc](USBPcapDriver/makefile.inc)

</details>



This document covers the installation and configuration mechanisms for the USBPcap filter driver, including the INF file structure, registry configuration, and service installation process. The driver installation system enables the USBPcap filter to attach to the USB device stack as an upper filter driver.

For information about the build process that generates the installation files, see [Build System](#4). For details about the actual driver functionality, see [Driver Architecture and Initialization](#2.1).

## INF File Structure and Processing

The USBPcap driver uses an INF template file that gets processed during the build to create the final installation file. The template file `USBPcap.inx` contains placeholders that are replaced with actual values during compilation.

### INF Template Processing Flow

```mermaid
graph TD
    INX["USBPcap.inx<br/>INF Template"]
    MAKEFILE["makefile.inc<br/>Build Rules"]
    STAMPINF["stampinf.exe<br/>Windows Tool"]
    INF["USBPcap.inf<br/>Final INF File"]
    CATALOG["USBPcap*.cat<br/>Catalog Files"]
    
    INX --> MAKEFILE
    MAKEFILE --> STAMPINF
    STAMPINF --> INF
    INF --> CATALOG
    
    MAKEFILE --> |"STAMP=stampinf -f $@ -a $(_BUILDARCH)<br/>-v $(USBPCAP_VERSION)"| STAMPINF
```

The build process uses `stampinf.exe` to process the template file [USBPcapDriver/makefile.inc:3](), replacing version information and architecture-specific details.

Sources: [USBPcapDriver/makefile.inc:1-8](), [USBPcapDriver/USBPcap.inx:1-69]()

### INF File Sections

The INF file contains several key sections that define the installation process:

| Section | Purpose | Key Elements |
|---------|---------|-------------|
| `[Version]` | Driver package metadata | Class=USB, ClassGuid, DriverPackageType=ClassFilter |
| `[DestinationDirs]` | File installation locations | DefaultDestDir=12 (drivers directory) |
| `[SourceDisksFiles]` | Source files to copy | USBPcap.sys=1 |
| `[DefaultInstall.*]` | Installation actions | CopyFiles, AddReg directives |
| `[USBPcap.AddReg]` | Registry modifications | UpperFilters configuration |
| `[Service.AddService]` | Service configuration | ServiceType, StartType, ErrorControl |

Sources: [USBPcapDriver/USBPcap.inx:1-69]()

## Registry Configuration

The driver installation modifies the Windows registry to register USBPcap as an upper filter driver for the USB device class.

### Registry Modification Process

```mermaid
graph TD
    INF["USBPcap.inf<br/>Installation File"]
    USBCLASS["HKLM\System\CurrentControlSet\Control\Class\<br/>{36FC9E60-C465-11CF-8056-444553540000}"]
    UPPERFILTERS["UpperFilters<br/>Registry Value"]
    USBPCAP["USBPcap<br/>Filter Driver Name"]
    
    INF --> |"USBPcap.AddReg section"| USBCLASS
    USBCLASS --> UPPERFILTERS
    UPPERFILTERS --> USBPCAP
    
    USBCLASS --> |"USB Class GUID<br/>36FC9E60-C465-11CF-8056-444553540000"| UPPERFILTERS
```

The registry configuration adds the USBPcap driver to the `UpperFilters` multi-string value for the USB device class [USBPcapDriver/USBPcap.inx:37]().

**Registry Key Details:**
- **Location**: `HKLM\System\CurrentControlSet\Control\Class\{36FC9E60-C465-11CF-8056-444553540000}`
- **Value Name**: `UpperFilters`
- **Value Type**: `REG_MULTI_SZ` (0x00010008)
- **Value Data**: `USBPcap`

Sources: [USBPcapDriver/USBPcap.inx:35-41]()

## Service Installation and Configuration

The driver is registered as a Windows kernel service with specific configuration parameters.

### Service Configuration Parameters

```mermaid
graph TD
    SERVICE["USBPcap Service"]
    DISPLAYNAME["DisplayName<br/>USBPcap Capture Service"]
    SERVICETYPE["ServiceType<br/>1 (SERVICE_KERNEL_DRIVER)"]
    STARTTYPE["StartType<br/>3 (SERVICE_DEMAND_START)"]
    ERRORCONTROL["ErrorControl<br/>2 (SERVICE_ERROR_SEVERE)"]
    SERVICEBINARY["ServiceBinary<br/>%12%\USBPcap.sys"]
    
    SERVICE --> DISPLAYNAME
    SERVICE --> SERVICETYPE
    SERVICE --> STARTTYPE
    SERVICE --> ERRORCONTROL
    SERVICE --> SERVICEBINARY
```

The service configuration is defined in the `[Service.AddService]` section [USBPcapDriver/USBPcap.inx:55-61]():

| Parameter | Value | Meaning |
|-----------|-------|---------|
| `ServiceType` | 1 | `SERVICE_KERNEL_DRIVER` |
| `StartType` | 3 | `SERVICE_DEMAND_START` |
| `ErrorControl` | 2 | `SERVICE_ERROR_SEVERE` |
| `ServiceBinary` | `%12%\USBPcap.sys` | Driver file location |

Sources: [USBPcapDriver/USBPcap.inx:55-61]()

## Installation Process and Requirements

The driver installation process requires specific system configuration and follows a defined sequence of steps.

### Installation Requirements

**Test Signing Configuration:**
- 64-bit Windows systems require test signing to be enabled
- Command: `Bcdedit.exe -set TESTSIGNING ON` (administrator privileges required)
- System reboot required after enabling test signing

**Catalog Files:**
- x86 systems: `USBPcapx86.cat` [USBPcapDriver/USBPcap.inx:7]()
- x64 systems: `USBPcapamd64.cat` [USBPcapDriver/USBPcap.inx:8]()

### Installation Process Flow

```mermaid
graph TD
    TESTSIGNING["Enable TESTSIGNING<br/>Bcdedit.exe -set TESTSIGNING ON"]
    REBOOT1["System Reboot"]
    INFINSTALL["Right-click USBPcap.inf<br/>Select Install"]
    COPYFILES["Copy USBPcap.sys<br/>to %SystemRoot%\System32\drivers"]
    ADDREG["Add Registry Entries<br/>UpperFilters configuration"]
    ADDSERVICE["Install USBPcap Service<br/>SERVICE_DEMAND_START"]
    REBOOT2["System Reboot<br/>(Recommended)"]
    
    TESTSIGNING --> REBOOT1
    REBOOT1 --> INFINSTALL
    INFINSTALL --> COPYFILES
    COPYFILES --> ADDREG
    ADDREG --> ADDSERVICE
    ADDSERVICE --> REBOOT2
```

Sources: [README:30-38](), [USBPcapDriver/USBPcap.inx:19-44]()

## Architecture-Specific Installation

The INF file supports both x86 and x64 architectures with separate installation sections.

### Installation Section Mapping

| Architecture | Install Section | Uninstall Section | Service Section |
|-------------|----------------|-------------------|----------------|
| x86 | `[DefaultInstall.NTx86]` | `[DefaultUninstall.NTx86]` | `[DefaultInstall.NTx86.Services]` |
| x64 | `[DefaultInstall.NTamd64]` | `[DefaultUninstall.NTamd64]` | `[DefaultInstall.NTamd64.Services]` |

Both architectures use the same registry configuration (`USBPcap.AddReg`) and service configuration (`Service.AddService`) sections.

Sources: [USBPcapDriver/USBPcap.inx:19-54]()

## Uninstallation Process

The driver supports clean uninstallation through the INF file's uninstall sections.

### Uninstallation Actions

```mermaid
graph TD
    UNINSTALL["Uninstall Process"]
    DELSERVICE["Delete USBPcap Service<br/>DelService = USBPcap,0x00000200"]
    DELREG["Remove Registry Entries<br/>UpperFilters modification"]
    DELFILES["Delete USBPcap.sys<br/>From drivers directory"]
    
    UNINSTALL --> DELSERVICE
    UNINSTALL --> DELREG
    UNINSTALL --> DELFILES
    
    DELREG --> |"0x00018002<br/>REG_MULTI_SZ remove operation"| DELFILES
```

The uninstallation process removes the USBPcap entry from the `UpperFilters` registry value using the `0x00018002` flag, which performs a string removal operation from a multi-string value [USBPcapDriver/USBPcap.inx:41]().

Sources: [USBPcapDriver/USBPcap.inx:23-53]()

## String Resources and Localization

The INF file uses string resources for localization and maintainability:

| String Identifier | Value | Usage |
|------------------|-------|-------|
| `%PROVIDER%` | "USBPcap" | Driver provider name |
| `%StdMfg%` | "USBPcap Developers" | Manufacturer name |
| `%DiskId1%` | "USBPcap Installation Disk #1" | Source disk description |
| `%USBPcap.DeviceDesc%` | "USBPcap Filter Driver" | Device description |
| `%USBPcap.SvcDesc%` | "USBPcap Capture Service" | Service description |

Sources: [USBPcapDriver/USBPcap.inx:62-68]()

---

# Page: Version Information and Resources

# Version Information and Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [USBPcapDriver/USBPcap.rc](USBPcapDriver/USBPcap.rc)

</details>



## Purpose and Scope

This document covers the version information and resource files embedded in the USBPcap driver binary. The version information provides metadata about the driver executable including version numbers, company information, and build characteristics that are accessible through Windows APIs and visible in file properties.

For build configuration and versioning across the entire project, see [Build Configuration](#4.1). For driver installation and packaging, see [Driver Installation and Configuration](#2.7).

## Resource File Structure

The USBPcap driver includes a Windows resource file that defines version information embedded in the final driver binary. The resource file uses the standard Windows `VERSIONINFO` resource format.

### Version Information Block

The primary version information is defined in the `VERSIONINFO` resource block:

| Field | Value | Description |
|-------|-------|-------------|
| `FILEVERSION` | 1,5,4,0 | Binary file version |
| `PRODUCTVERSION` | 1,5,4,0 | Product version |
| `FILEFLAGSMASK` | VS_FFI_FILEFLAGSMASK | Standard file flags mask |
| `FILEFLAGS` | VS_FF_PRIVATEBUILD \| VS_FF_PRERELEASE \| VS_FF_DEBUG | Build characteristics |
| `FILEOS` | VOS__WINDOWS32 | Target operating system |
| `FILETYPE` | VFT_APP | File type identifier |

```mermaid
graph TB
    subgraph "VERSIONINFO Resource"
        VersionBlock["VERSIONINFO Block"]
        FileVer["FILEVERSION: 1,5,4,0"]
        ProductVer["PRODUCTVERSION: 1,5,4,0"]
        FileFlags["FILEFLAGS: PRIVATEBUILD|PRERELEASE|DEBUG"]
        FileOS["FILEOS: VOS__WINDOWS32"]
        FileType["FILETYPE: VFT_APP"]
    end
    
    subgraph "String File Info"
        StringBlock["StringFileInfo Block"]
        CompanyName["CompanyName: USBPcap"]
        FileDesc["FileDescription: USBPcap Driver"]
        FileVersion["FileVersion: 1.5.4.0"]
        InternalName["InternalName: USBPcap"]
        Copyright["LegalCopyright: (c) 2013-2020 Tomasz Mon"]
        OriginalName["OriginalFilename: USBPcap"]
        ProductName["ProductName: USBPcap Sniffer Driver"]
        ProductVersion["ProductVersion: 1.5.4.0"]
    end
    
    subgraph "Variable File Info"
        VarBlock["VarFileInfo Block"]
        Translation["Translation: 0x409, 1252"]
    end
    
    VersionBlock --> FileVer
    VersionBlock --> ProductVer
    VersionBlock --> FileFlags
    VersionBlock --> FileOS
    VersionBlock --> FileType
    
    StringBlock --> CompanyName
    StringBlock --> FileDesc
    StringBlock --> FileVersion
    StringBlock --> InternalName
    StringBlock --> Copyright
    StringBlock --> OriginalName
    StringBlock --> ProductName
    StringBlock --> ProductVersion
    
    VarBlock --> Translation
```

**Sources:** [USBPcapDriver/USBPcap.rc:3-31]()

### String File Information

The `StringFileInfo` block contains human-readable metadata about the driver:

| String Field | Value | Purpose |
|-------------|-------|---------|
| `CompanyName` | "USBPcap" | Publisher identification |
| `FileDescription` | "USBPcap Driver" | Brief description |
| `FileVersion` | "1.5.4.0" | String representation of file version |
| `InternalName` | "USBPcap" | Internal product name |
| `LegalCopyright` | "(c) 2013-2020 Tomasz Mon" | Copyright notice |
| `OriginalFilename` | "USBPcap" | Original filename |
| `ProductName` | "USBPcap Sniffer Driver" | Marketing product name |
| `ProductVersion` | "1.5.4.0" | String representation of product version |

The string information uses code page 1252 (Windows-1252) with language identifier 0x409 (English - United States).

**Sources:** [USBPcapDriver/USBPcap.rc:12-31]()

## Build Characteristics

The driver's `FILEFLAGS` field indicates several build characteristics:

```mermaid
graph LR
    subgraph "File Flags"
        PrivateBuild["VS_FF_PRIVATEBUILD"]
        PreRelease["VS_FF_PRERELEASE"]
        Debug["VS_FF_DEBUG"]
    end
    
    subgraph "Implications"
        PrivateMsg["Built by individual/organization<br/>not original publisher"]
        PreReleaseMsg["Pre-release version<br/>not production ready"]
        DebugMsg["Debug information included<br/>not optimized"]
    end
    
    PrivateBuild --> PrivateMsg
    PreRelease --> PreReleaseMsg
    Debug --> DebugMsg
```

### Flag Meanings

- **`VS_FF_PRIVATEBUILD`**: Indicates the driver was built by an individual or organization other than the original publisher
- **`VS_FF_PRERELEASE`**: Marks this as a pre-release version not intended for production use
- **`VS_FF_DEBUG`**: Indicates debug information is included and the binary is not optimized

**Sources:** [USBPcapDriver/USBPcap.rc:7]()

## Resource Integration

The resource file integrates with the Windows build system and driver signing process:

```mermaid
graph TB
    subgraph "Build Process"
        SourceFiles["Driver Source Files"]
        ResourceFile["USBPcap.rc"]
        ResourceCompiler["Resource Compiler (RC.EXE)"]
        CompiledResource["USBPcap.res"]
        Linker["Linker (LINK.EXE)"]
        DriverBinary["USBPcap.sys"]
    end
    
    subgraph "Runtime Access"
        WindowsAPI["Windows Version Info APIs"]
        FileProperties["File Properties Dialog"]
        DriverInfo["Driver Information"]
    end
    
    SourceFiles --> Linker
    ResourceFile --> ResourceCompiler
    ResourceCompiler --> CompiledResource
    CompiledResource --> Linker
    Linker --> DriverBinary
    
    DriverBinary --> WindowsAPI
    DriverBinary --> FileProperties
    WindowsAPI --> DriverInfo
    FileProperties --> DriverInfo
```

The resource information becomes accessible through:
- Windows version information APIs (`GetFileVersionInfo`, `VerQueryValue`)
- File properties dialogs in Windows Explorer
- Driver management utilities
- Digital signature verification tools

**Sources:** [USBPcapDriver/USBPcap.rc:1-31]()

## Version Consistency

The version information maintains consistency across multiple fields:

| Version Field | Format | Value |
|---------------|--------|-------|
| `FILEVERSION` | Binary (comma-separated) | 1,5,4,0 |
| `PRODUCTVERSION` | Binary (comma-separated) | 1,5,4,0 |
| `FileVersion` | String | "1.5.4.0" |
| `ProductVersion` | String | "1.5.4.0" |

This consistency ensures that both programmatic access and user interface display show the same version information.

**Sources:** [USBPcapDriver/USBPcap.rc:4-5,18,23]()

---

# Page: USBPcapCMD Command Line Tool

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

# Page: Command Line Interface and Main Application

# Command Line Interface and Main Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [USBPcapCMD/cmd.c](USBPcapCMD/cmd.c)

</details>



This document covers the main command line interface and application logic for USBPcapCMD, the user-mode tool that controls USB traffic capture. This includes command line parsing, operating modes, process management, and Wireshark extcap integration.

For information about the data processing and threading functionality, see [Data Processing and Threading](#3.2). For details about device enumeration, see [USB Device Enumeration](#3.3).

## Application Architecture Overview

USBPcapCMD serves as the primary interface between users and the USBPcap driver. It can operate in three distinct modes: interactive mode for manual operation, direct capture mode for command-line usage, and extcap mode for Wireshark integration.

### Main Application Flow

```mermaid
flowchart TD
    Start["main() entry point"] --> ParseArgs["Parse command line arguments"]
    ParseArgs --> CheckMode{"Determine operating mode"}
    
    CheckMode -->|"extcap arguments present"| ExtcapMode["cmd_extcap()"]
    CheckMode -->|"device and filename missing"| InteractiveMode["cmd_interactive()"]
    CheckMode -->|"device and filename present"| DirectMode["Direct capture mode"]
    
    ExtcapMode --> ExtcapActions["Handle extcap operations"]
    InteractiveMode --> UserInput["Prompt for device/filename"]
    DirectMode --> StartCapture["start_capture()"]
    UserInput --> StartCapture
    
    StartCapture --> ElevationCheck{"IsElevated()?"}
    ElevationCheck -->|"Yes"| DirectCapture["Direct driver communication"]
    ElevationCheck -->|"No"| WorkerProcess["Create elevated worker process"]
    
    DirectCapture --> WaitExit["wait_for_exit_signal()"]
    WorkerProcess --> WaitExit
    WaitExit --> Cleanup["Resource cleanup"]
    Cleanup --> End["Application exit"]
```

Sources: [USBPcapCMD/cmd.c:1367-1556]()

## Command Line Interface Structure

The application uses `getopt_long()` to parse command line arguments, supporting both short and long option formats. Command line options are categorized into basic options, capture options, and extcap options.

### Command Line Options

| Option | Long Form | Purpose | Default |
|--------|-----------|---------|---------|
| `-h` | `--help` | Display help message | - |
| `-d` | `--device` | USBPcap control device | None |
| `-o` | `--output` | Output .pcap file | None |
| `-s` | `--snaplen` | Snapshot length | 65535 |
| `-b` | `--bufferlen` | Internal buffer length | 1048576 |
| `-A` | `--capture-from-all-devices` | Capture from all devices | FALSE |
| `-I` | `--init-non-standard-hwids` | Initialize registry entries | - |

### Extcap Options

| Option | Purpose |
|--------|---------|
| `--extcap-version` | Print extcap version |
| `--extcap-interfaces` | List available interfaces |
| `--extcap-dlts` | List data link types |
| `--extcap-config` | Print configuration options |
| `--capture` | Start capture in extcap mode |
| `--fifo` | Specify output FIFO |

Sources: [USBPcapCMD/cmd.c:1372-1396](), [USBPcapCMD/cmd.c:1353-1362]()

## Operating Modes

### Interactive Mode

When no device or filename is specified, the application enters interactive mode. This mode provides a console interface for device selection and configuration.

```mermaid
flowchart TD
    Interactive["cmd_interactive()"] --> Console["Allocate console window"]
    Console --> InitFilters["filters_initialize()"]
    InitFilters --> CheckFilters{"usbpcapFilters[0] != NULL?"}
    
    CheckFilters -->|"No"| CheckDriver["Check if driver installed"]
    CheckDriver --> RestartPrompt["Prompt to restart USB devices"]
    RestartPrompt --> RetryFilters["Retry filter initialization"]
    
    CheckFilters -->|"Yes"| ListDevices["Display available devices"]
    ListDevices --> SelectDevice["Prompt for device selection"]
    SelectDevice --> SelectFile["Prompt for output filename"]
    SelectFile --> Return["Return to main for capture"]
    
    RetryFilters --> CheckFilters
```

The interactive mode performs several key operations:
- **Console Management**: Detaches from parent console and allocates a new one for user interaction
- **Filter Discovery**: Initializes and validates available USBPcap filter devices
- **Device Selection**: Presents numbered list of available capture devices
- **File Selection**: Prompts for output filename with validation

Sources: [USBPcapCMD/cmd.c:571-735]()

### Direct Capture Mode

When both device and filename are provided, the application proceeds directly to capture mode without user interaction.

### Extcap Mode

The extcap interface enables Wireshark integration by implementing the extcap protocol. This mode handles four main extcap operations:

```mermaid
flowchart TD
    ExtcapMode["cmd_extcap()"] --> CheckVersion{"do_extcap_version?"}
    CheckVersion -->|"Yes"| PrintVersion["print_extcap_version()"]
    
    CheckVersion -->|"No"| CheckInterfaces{"do_extcap_interfaces?"}
    CheckInterfaces -->|"Yes"| PrintInterfaces["print_extcap_interfaces()"]
    
    CheckInterfaces -->|"No"| CheckDLTs{"do_extcap_dlts?"}
    CheckDLTs -->|"Yes"| PrintDLTs["print_extcap_dlts()"]
    
    CheckDLTs -->|"No"| CheckConfig{"do_extcap_config?"}
    CheckConfig -->|"Yes"| PrintConfig["print_extcap_options()"]
    
    CheckConfig -->|"No"| CheckCapture{"do_extcap_capture?"}
    CheckCapture -->|"Yes"| StartCapture["Configure and start capture"]
    
    PrintVersion --> Return["Return result"]
    PrintInterfaces --> Return
    PrintDLTs --> Return
    PrintConfig --> Return
    StartCapture --> Return
```

Sources: [USBPcapCMD/cmd.c:1197-1253]()

## Key Data Structures

### Thread Data Structure

The `thread_data` structure contains all capture configuration and runtime state:

```c
struct thread_data {
    char *filename;           // Output filename
    char *device;            // USBPcap device path
    char *address_list;      // Device address filter list
    BOOL capture_all;        // Capture from all devices
    BOOL capture_new;        // Capture from new devices
    BOOL inject_descriptors; // Inject device descriptors
    DWORD snaplen;           // Snapshot length
    DWORD bufferlen;         // Buffer length
    HANDLE job_handle;       // Job object handle
    HANDLE worker_process_thread; // Worker thread handle
    HANDLE read_handle;      // Read handle
    HANDLE write_handle;     // Write handle  
    HANDLE exit_event;       // Exit event
    BOOL process;            // Process active flag
    // Additional fields for descriptors and filtering
};
```

### Default Configuration Values

| Parameter | Constant | Value |
|-----------|----------|-------|
| Buffer Size | `DEFAULT_INTERNAL_KERNEL_BUFFER_SIZE` | 1048576 (1MB) |
| Snapshot Length | `DEFAULT_SNAPSHOT_LENGTH` | 65535 |
| Input Buffer | `INPUT_BUFFER_SIZE` | 1024 |

Sources: [USBPcapCMD/cmd.c:25-28](), [USBPcapCMD/cmd.c:1402-1414]()

## Process Management and Elevation

### Elevation Detection

The application uses `IsElevated()` to determine if it has administrative privileges required for driver communication:

```mermaid
flowchart TD
    IsElevated["IsElevated()"] --> OpenToken["OpenProcessToken()"]
    OpenToken --> TokenInfo["GetTokenInformation()"]
    TokenInfo --> CheckOS{"Windows XP?"}
    
    CheckOS -->|"Yes"| RegCheck["Check S-1-5-19 registry key"]
    CheckOS -->|"No"| CheckElevation["Check TokenElevation"]
    
    RegCheck --> ReturnResult["Return elevation status"]
    CheckElevation --> ReturnResult
```

### Worker Process Creation

When not elevated, the application creates an elevated worker process using one of two methods:

1. **Direct Elevated Worker**: Uses `ShellExecuteExW()` with "runas" verb
2. **Breakaway Worker in Job**: Uses `CreateProcessW()` with job object management

```mermaid
flowchart TD
    CreateWorker["Need elevated worker"] --> GenCmdLine["generate_worker_command_line()"]
    GenCmdLine --> CheckJob{"Running in job?"}
    
    CheckJob -->|"No"| DirectWorker["create_elevated_worker()"]
    CheckJob -->|"Yes"| CheckBreakaway{"Job allows breakaway?"}
    
    CheckBreakaway -->|"Yes"| BreakawayWorker["create_breakaway_worker_in_job()"]
    CheckBreakaway -->|"No"| DirectWorker
    
    DirectWorker --> ShellExecute["ShellExecuteExW() with runas"]
    BreakawayWorker --> CreateProcess["CreateProcessW() with breakaway"]
    
    ShellExecute --> WorkerReady["Worker process ready"]
    CreateProcess --> AssignJob["AssignProcessToJobObject()"]
    AssignJob --> WorkerReady
```

Sources: [USBPcapCMD/cmd.c:30-84](), [USBPcapCMD/cmd.c:455-483](), [USBPcapCMD/cmd.c:497-569]()

## Console Handling

### Parent Console Attachment

The application handles console attachment differently based on redirection status:

```mermaid
flowchart TD
    AttachConsole["attach_parent_console()"] --> CheckRedirection["Check handle redirection"]
    CheckRedirection --> BothRedirected{"Both stdout and stderr redirected?"}
    
    BothRedirected -->|"Yes"| SkipAttach["Skip console attachment"]
    BothRedirected -->|"No"| AttachParent["AttachConsole(ATTACH_PARENT_PROCESS)"]
    
    AttachParent --> AttachSuccess{"Attach successful?"}
    AttachSuccess -->|"No"| Return["Return"]
    AttachSuccess -->|"Yes"| RestoreHandles["Restore and configure handles"]
    
    RestoreHandles --> ReopenStreams["Reopen stdout/stderr if needed"]
    ReopenStreams --> Return
```

### Console Window Management

In interactive mode, the application:
- Detaches from parent console using `FreeConsole()`
- Allocates new console with `AllocConsole()`
- Reopens standard streams for proper I/O handling

Sources: [USBPcapCMD/cmd.c:1269-1325](), [USBPcapCMD/cmd.c:583-608]()

## Extcap Integration

### Extcap Protocol Implementation

The extcap interface implements the standard Wireshark extcap protocol:

```mermaid
flowchart TD
    ExtcapProtocol["Extcap Protocol"] --> Version["--extcap-version"]
    ExtcapProtocol --> Interfaces["--extcap-interfaces"]
    ExtcapProtocol --> DLTs["--extcap-dlts"]
    ExtcapProtocol --> Config["--extcap-config"]
    ExtcapProtocol --> Capture["--capture"]
    
    Version --> VersionOutput["Print version string"]
    Interfaces --> InterfaceList["List USBPcap devices"]
    DLTs --> DLTOutput["Print DLT 249 (USBPCAP)"]
    Config --> ConfigOptions["Print capture options"]
    Capture --> StartCapture["Start capture to FIFO"]
```

### Extcap Configuration Options

The extcap interface exposes several configuration parameters:

| Argument | Type | Purpose | Default |
|----------|------|---------|---------|
| `--snaplen` | unsigned | Snapshot length | 65535 |
| `--bufferlen` | integer | Buffer length | 1048576 |
| `--capture-from-all-devices` | boolflag | Capture all devices | true |
| `--capture-from-new-devices` | boolflag | Capture new devices | true |
| `--inject-descriptors` | boolflag | Inject descriptors | true |
| `--devices` | multicheck | Device selection | - |

Sources: [USBPcapCMD/cmd.c:1118-1185](), [USBPcapCMD/cmd.c:1154-1185]()

## Error Handling and Validation

### Input Validation

The application performs comprehensive validation of command line arguments:

- **Buffer Length**: Must be between 4096 and 134217728 bytes
- **Snapshot Length**: Must be non-zero and fit within buffer
- **Device Path**: Must be valid USBPcap control device
- **Filename**: Must be writable location or "-" for stdout

### Capture Configuration Validation

Before starting capture, the application validates the configuration:

```c
if ((data->capture_all == FALSE) &&
    (data->capture_new == FALSE) &&
    (data->address_list == NULL))
{
    fprintf(stderr, "Selected capture options result in empty capture.\n");
    fprintf(stderr, "Add command-line option -A to capture from all devices.\n");
    return;
}
```

Sources: [USBPcapCMD/cmd.c:1446-1455](), [USBPcapCMD/cmd.c:1494-1498](), [USBPcapCMD/cmd.c:834-842]()

---

# Page: Data Processing and Threading

# Data Processing and Threading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [USBPcapCMD/thread.c](USBPcapCMD/thread.c)

</details>



## Purpose and Scope

This document covers the threading architecture and data processing pipeline used by the USBPcapCMD application to handle captured USB traffic data. The system implements asynchronous I/O operations to efficiently read data from the USBPcap filter driver and write it to output destinations in PCAP format.

For information about the command line interface and main application logic, see [Command Line Interface and Main Application](#3.1). For details about USB device enumeration, see [USB Device Enumeration](#3.3).

## Thread Architecture Overview

The USBPcapCMD application uses a dedicated background thread to handle data processing operations. The threading system is built around the Windows asynchronous I/O model using overlapped operations and event-driven processing.

### Thread Data Structure

The `struct thread_data` contains the configuration and state information shared between the main thread and the background data processing thread:

| Field | Purpose |
|-------|---------|
| `read_handle` | Handle for reading from the USBPcap filter driver |
| `write_handle` | Handle for writing captured data to output |
| `exit_event` | Event used to signal thread termination |
| `process` | Boolean flag controlling thread execution |
| `bufferlen` | Size of the data buffer |
| `snaplen` | Maximum packet capture length |
| `filter` | Address filter configuration |
| `descriptors` | USB descriptor data and buffering state |

### Data Flow Architecture

```mermaid
graph TB
    subgraph "Main Thread"
        MainApp["Main Application"]
        ThreadCreate["CreateThread()"]
        ExitEvent["exit_event"]
    end
    
    subgraph "Background Thread (read_thread)"
        ReadThread["read_thread()"]
        FilterHandle["create_filter_read_handle()"]
        EventLoop["Event Loop"]
        ProcessData["process_data()"]
        WriteData["write_data()"]
    end
    
    subgraph "I/O Operations"
        ReadOp["ReadFile() - Filter Driver"]
        WriteOp["WriteFile() - Output"]
        ConnectOp["ConnectNamedPipe() - Pipe"]
        PipeDetect["Broken Pipe Detection"]
    end
    
    subgraph "Driver Interface"
        FilterDriver["USBPcap Filter Driver"]
        IOCTLs["IOCTL Operations"]
    end
    
    MainApp --> ThreadCreate
    ThreadCreate --> ReadThread
    ReadThread --> FilterHandle
    FilterHandle --> IOCTLs
    IOCTLs --> FilterDriver
    
    ReadThread --> EventLoop
    EventLoop --> ReadOp
    EventLoop --> WriteOp
    EventLoop --> ConnectOp
    EventLoop --> PipeDetect
    
    ReadOp --> ProcessData
    ProcessData --> WriteData
    WriteData --> WriteOp
    
    ExitEvent --> EventLoop
```

**Sources:** [USBPcapCMD/thread.c:177-355]()

## Filter Handle Creation and Configuration

The `create_filter_read_handle` function establishes communication with the USBPcap filter driver and configures capture parameters through a series of IOCTL operations.

### Configuration Sequence

```mermaid
sequenceDiagram
    participant App as "Application Thread"
    participant Filter as "Filter Driver"
    
    App->>Filter: "CreateFileA() - Open device"
    App->>Filter: "IOCTL_USBPCAP_SET_SNAPLEN_SIZE"
    App->>Filter: "IOCTL_USBPCAP_SETUP_BUFFER"
    App->>Filter: "IOCTL_USBPCAP_START_FILTERING"
    Filter-->>App: "Handle for reading data"
```

### IOCTL Operations

The configuration process involves three key IOCTL operations:

| IOCTL | Purpose | Parameter |
|-------|---------|-----------|
| `IOCTL_USBPCAP_SET_SNAPLEN_SIZE` | Set maximum packet capture length | `data->snaplen` |
| `IOCTL_USBPCAP_SETUP_BUFFER` | Configure driver buffer size | `data->bufferlen` |
| `IOCTL_USBPCAP_START_FILTERING` | Start filtering with address filter | `data->filter` |

**Sources:** [USBPcapCMD/thread.c:16-108]()

## Data Processing Pipeline

The data processing pipeline handles the conversion and formatting of captured USB data into PCAP format, with special handling for USB descriptors and packet headers.

### Processing Flow

```mermaid
graph TB
    subgraph "Data Processing (process_data)"
        InputBuffer["Input Buffer"]
        HeaderCheck["PCAP Header Check"]
        DescriptorBuf["Descriptor Buffer"]
        HeaderWrite["Header Write"]
        DescriptorWrite["Descriptor Write"]
        DataWrite["Data Write"]
    end
    
    subgraph "Write Operations (write_data)"
        WriteFile["WriteFile()"]
        OverlappedIO["Overlapped I/O"]
        ErrorCheck["Error Handling"]
        FlushBuffer["FlushFileBuffers()"]
    end
    
    InputBuffer --> HeaderCheck
    HeaderCheck --> DescriptorBuf
    DescriptorBuf --> HeaderWrite
    HeaderWrite --> DescriptorWrite
    DescriptorWrite --> DataWrite
    
    HeaderWrite --> WriteFile
    DescriptorWrite --> WriteFile
    DataWrite --> WriteFile
    
    WriteFile --> OverlappedIO
    OverlappedIO --> ErrorCheck
    ErrorCheck --> FlushBuffer
```

### PCAP Header Processing

The system buffers incoming data until a complete PCAP header is received, then validates the header format:

- **Magic Number Check**: Verifies `0xA1B2C3D4` magic number
- **Network Type**: Confirms `DLT_USBPCAP` network type
- **Descriptor Integration**: Writes USB descriptors after header validation

**Sources:** [USBPcapCMD/thread.c:143-175](), [USBPcapCMD/thread.c:110-141]()

## Asynchronous I/O Event Handling

The main thread loop uses `WaitForMultipleObjects` to handle multiple overlapped I/O operations simultaneously, providing efficient event-driven processing.

### Event Types and Handling

```mermaid
graph TB
    subgraph "Event Loop"
        WaitMultiple["WaitForMultipleObjects()"]
        EventDispatch["Event Dispatch"]
    end
    
    subgraph "Event Handlers"
        ReadEvent["read_overlapped.hEvent"]
        WriteEvent["write_overlapped.hEvent"]
        ConnectEvent["connect_overlapped.hEvent"]
        PipeEvent["write_handle_read_overlapped.hEvent"]
        ExitEvent["exit_event"]
    end
    
    subgraph "Event Actions"
        ReadAction["Process Read Data"]
        WriteAction["Reset Write Event"]
        ConnectAction["Start Reading"]
        PipeAction["Handle Broken Pipe"]
        ExitAction["Stop Processing"]
    end
    
    WaitMultiple --> EventDispatch
    EventDispatch --> ReadEvent
    EventDispatch --> WriteEvent
    EventDispatch --> ConnectEvent
    EventDispatch --> PipeEvent
    EventDispatch --> ExitEvent
    
    ReadEvent --> ReadAction
    WriteEvent --> WriteAction
    ConnectEvent --> ConnectAction
    PipeEvent --> PipeAction
    ExitEvent --> ExitAction
```

### Event Table Configuration

The event table is dynamically configured based on the output handle type:

| Handle Type | Events Added |
|-------------|--------------|
| `FILE_TYPE_PIPE` (read) | `connect_overlapped.hEvent` |
| `FILE_TYPE_PIPE` (write) | `write_handle_read_overlapped.hEvent` |
| Always | `read_overlapped.hEvent`, `write_overlapped.hEvent` |
| Optional | `exit_event` |

**Sources:** [USBPcapCMD/thread.c:272-330](), [USBPcapCMD/thread.c:234-251]()

## Error Handling and Resource Management

The threading system implements comprehensive error handling and resource cleanup to ensure stable operation under various failure conditions.

### Error Detection Mechanisms

```mermaid
graph TB
    subgraph "Error Detection"
        WriteError["Write Operation Errors"]
        PipeError["Broken Pipe Detection"]
        IOError["I/O Operation Failures"]
        EventError["Event Wait Failures"]
    end
    
    subgraph "Error Responses"
        StopProcess["Set process = FALSE"]
        ErrorMsg["fprintf(stderr, ...)"]
        CancelIO["CancelIo()"]
        Cleanup["Resource Cleanup"]
    end
    
    WriteError --> StopProcess
    PipeError --> StopProcess
    IOError --> ErrorMsg
    EventError --> StopProcess
    
    StopProcess --> CancelIO
    ErrorMsg --> CancelIO
    CancelIO --> Cleanup
```

### Resource Cleanup

The thread performs comprehensive cleanup on exit:

- **Cancel I/O Operations**: `CancelIo()` on read and write handles
- **Close Event Handles**: All overlapped event handles are closed
- **Free Memory**: User-mode buffer is freed
- **Signal Completion**: Sets `exit_event` to notify main thread

**Sources:** [USBPcapCMD/thread.c:332-354]()

## Thread Synchronization and Termination

The threading system uses event-based synchronization to coordinate between the main thread and background data processing thread.

### Termination Sequence

| Step | Action | Purpose |
|------|--------|---------|
| 1 | Main thread sets `exit_event` | Signal thread to stop |
| 2 | Background thread detects event | Exit main loop |
| 3 | Background thread calls `CancelIo()` | Cancel pending I/O operations |
| 4 | Background thread sets `exit_event` | Confirm termination |
| 5 | Main thread waits for thread completion | Ensure clean shutdown |

**Sources:** [USBPcapCMD/thread.c:313-316](), [USBPcapCMD/thread.c:349-352]()

---

# Page: USB Device Enumeration

# USB Device Enumeration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [USBPcapCMD/enum.c](USBPcapCMD/enum.c)
- [USBPcapCMD/enum.h](USBPcapCMD/enum.h)

</details>



## Purpose and Scope

This document covers the USB device enumeration functionality in USBPcap, which is responsible for discovering and cataloging connected USB devices on the system. The enumeration system provides different output formats for various use cases including interactive display, Wireshark extcap configuration, and programmatic device discovery.

For information about capturing USB descriptors from enumerated devices, see [3.4](#3.4). For root hub management and filtering, see [3.5](#3.5).

## Overview

The USB device enumeration system in USBPcap implements a recursive traversal of the USB device tree, starting from root hubs and walking through all connected devices and hubs. The system leverages Windows USB APIs to gather device information and provides multiple output formats through a callback-based architecture.

## Core Architecture

### Enumeration Flow

```mermaid
graph TB
    subgraph "Entry Points"
        Interactive["enumerate_print_usbpcap_interactive()"]
        ExtCap["enumerate_print_extcap_config()"]
        AllDevices["enumerate_all_connected_devices()"]
    end
    
    subgraph "Core Enumeration"
        GetSymlink["get_usbpcap_filter_hub_symlink()"]
        EnumHub["EnumerateHub()"]
        EnumPorts["EnumerateHubPorts()"]
    end
    
    subgraph "Device Information"
        GetDriver["GetDriverKeyName()"]
        GetExtHub["GetExternalHubName()"]
        PrintDesc["PrintDeviceDesc()"]
        PrintChildren["PrintDevinstChildren()"]
    end
    
    subgraph "Callbacks"
        PrintUSBPcap["print_usbpcapcmd()"]
        PrintExtCapConfig["print_extcap_config()"]
        PortCallback["EnumConnectedPortCallback"]
    end
    
    Interactive --> GetSymlink
    ExtCap --> GetSymlink
    AllDevices --> GetSymlink
    
    GetSymlink --> EnumHub
    EnumHub --> EnumPorts
    EnumPorts --> GetDriver
    EnumPorts --> GetExtHub
    EnumPorts --> PrintDesc
    
    PrintDesc --> PrintChildren
    PrintDesc --> PrintUSBPcap
    PrintDesc --> PrintExtCapConfig
    EnumPorts --> PortCallback
    
    GetExtHub --> EnumHub
```

**Sources:** [USBPcapCMD/enum.c:1026-1076](), [USBPcapCMD/enum.h:15-21]()

### Callback Architecture

The enumeration system uses two primary callback types to handle different output formats:

```mermaid
graph LR
    subgraph "Callback Types"
        DeviceInfo["EnumDeviceInfoCallback"]
        ConnectedPort["EnumConnectedPortCallback"]
    end
    
    subgraph "Device Info Implementations"
        Interactive["print_usbpcapcmd()"]
        ExtCap["print_extcap_config()"]
    end
    
    subgraph "Port Callback Usage"
        CustomCallback["User-defined callbacks"]
    end
    
    DeviceInfo --> Interactive
    DeviceInfo --> ExtCap
    ConnectedPort --> CustomCallback
```

**Sources:** [USBPcapCMD/enum.c:35-37](), [USBPcapCMD/enum.h:15]()

## Key Data Structures

### Stack Implementation

The enumeration system uses a custom stack implementation to track device hierarchy during traversal:

| Structure | Purpose | Key Fields |
|-----------|---------|------------|
| `Stack` | Node tracking | `value` (USHORT), `next` (pointer) |

**Stack Operations:**
- `stack_push()` - Add value to stack
- `stack_pop()` - Remove and return value
- `stack_peek()` - Return value without removing

**Sources:** [USBPcapCMD/enum.c:460-523]()

### Device Information Parameters

The `EnumDeviceInfoCallback` receives comprehensive device information:

| Parameter | Type | Description |
|-----------|------|-------------|
| `level` | ULONG | Tree depth level |
| `port` | ULONG | Port number on hub |
| `display` | TCHAR[] | Human-readable device name |
| `deviceAddress` | USHORT | USB device address |
| `parentAddress` | USHORT | Parent hub address |
| `node` | ULONG | Child device instance index |
| `parentNode` | ULONG | Parent node index |

**Sources:** [USBPcapCMD/enum.c:35-37]()

## Core Enumeration Functions

### Hub Enumeration Process

```mermaid
sequenceDiagram
    participant App as "Application"
    participant GetSymlink as "get_usbpcap_filter_hub_symlink()"
    participant EnumHub as "EnumerateHub()"
    participant EnumPorts as "EnumerateHubPorts()"
    participant WinAPI as "Windows USB API"
    
    App->>GetSymlink: "Get hub symlink from filter"
    GetSymlink->>WinAPI: "IOCTL_USBPCAP_GET_HUB_SYMLINK"
    WinAPI-->>GetSymlink: "Hub symbolic link"
    GetSymlink-->>App: "Hub name"
    
    App->>EnumHub: "Start enumeration"
    EnumHub->>WinAPI: "IOCTL_USB_GET_NODE_INFORMATION"
    WinAPI-->>EnumHub: "Hub information"
    
    EnumHub->>EnumPorts: "Enumerate ports"
    loop "For each port"
        EnumPorts->>WinAPI: "IOCTL_USB_GET_NODE_CONNECTION_INFORMATION"
        WinAPI-->>EnumPorts: "Connection info"
        
        alt "Device connected"
            EnumPorts->>EnumPorts: "Get device details"
            alt "Device is hub"
                EnumPorts->>EnumHub: "Recursive enumeration"
            end
        end
    end
```

**Sources:** [USBPcapCMD/enum.c:868-977](), [USBPcapCMD/enum.c:783-865]()

### Device Instance Enumeration

The system enumerates device instances using Configuration Manager APIs:

```mermaid
graph TB
    subgraph "CM API Functions"
        CMGetChild["CM_Get_Child()"]
        CMGetSibling["CM_Get_Sibling()"]
        CMGetParent["CM_Get_Parent()"]
        CMGetProperty["CM_Get_DevNode_Registry_Property()"]
    end
    
    subgraph "Device Properties"
        FriendlyName["CM_DRP_FRIENDLYNAME"]
        DeviceDesc["CM_DRP_DEVICEDESC"]
        Driver["CM_DRP_DRIVER"]
    end
    
    subgraph "Traversal Logic"
        DepthFirst["Depth-first traversal"]
        StackMgmt["Stack management"]
        SanityCheck["Loop sanity limits"]
    end
    
    CMGetChild --> DepthFirst
    CMGetSibling --> DepthFirst
    CMGetParent --> DepthFirst
    CMGetProperty --> FriendlyName
    CMGetProperty --> DeviceDesc
    CMGetProperty --> Driver
    
    DepthFirst --> StackMgmt
    DepthFirst --> SanityCheck
```

**Sources:** [USBPcapCMD/enum.c:527-647](), [USBPcapCMD/enum.c:649-780]()

## Output Formats

### Interactive Mode

The `print_usbpcapcmd()` callback provides human-readable output with proper indentation:

```mermaid
graph LR
    subgraph "Interactive Output"
        Indent["print_indent()"]
        Port["Port information"]
        Name["Device name"]
        Tree["Tree structure"]
    end
    
    subgraph "Formatting"
        WideChar["wide_print()"]
        Console["Console detection"]
        Redirect["Output redirection"]
    end
    
    Indent --> Tree
    Port --> Tree
    Name --> Tree
    Tree --> WideChar
    WideChar --> Console
    WideChar --> Redirect
```

**Sources:** [USBPcapCMD/enum.c:240-255](), [USBPcapCMD/enum.c:52-129]()

### Extcap Configuration

The `print_extcap_config()` callback generates Wireshark extcap configuration format:

| Field | Purpose | Example |
|-------|---------|---------|
| `arg` | Argument number | `EXTCAP_ARGNUM_MULTICHECK` |
| `value` | Device identifier | Device address or `address_node` |
| `display` | User-visible name | `[1] Device Name` |
| `enabled` | Default state | `true` for devices, `false` for children |
| `parent` | Hierarchy relationship | Parent device address |

**Sources:** [USBPcapCMD/enum.c:257-287]()

## API Integration

### Windows USB I/O Control

The enumeration system uses several Windows USB IOCTLs:

| IOCTL | Purpose | Structure |
|-------|---------|-----------|
| `IOCTL_USBPCAP_GET_HUB_SYMLINK` | Get hub symbolic link | Custom buffer |
| `IOCTL_USB_GET_NODE_INFORMATION` | Get hub information | `USB_NODE_INFORMATION` |
| `IOCTL_USB_GET_NODE_CONNECTION_INFORMATION` | Get port connection info | `USB_NODE_CONNECTION_INFORMATION` |
| `IOCTL_USB_GET_NODE_CONNECTION_DRIVERKEY_NAME` | Get driver key name | `USB_NODE_CONNECTION_DRIVERKEY_NAME` |
| `IOCTL_USB_GET_NODE_CONNECTION_NAME` | Get external hub name | `USB_NODE_CONNECTION_NAME` |

**Sources:** [USBPcapCMD/enum.c:1010-1017](), [USBPcapCMD/enum.c:942-949](), [USBPcapCMD/enum.c:802-809]()

### String Conversion Utilities

The system provides utilities for handling different string encodings:

```mermaid
graph TB
    subgraph "String Conversion"
        WideToUTF8["WideStrToUTF8()"]
        WideToMulti["WideStrToMultiStr()"]
        UnicodeBuild["UNICODE build handling"]
    end
    
    subgraph "Output Handling"
        ConsoleOut["Console output"]
        RedirectOut["Redirected output"]
        ModeSwitch["Text mode switching"]
    end
    
    WideToUTF8 --> ConsoleOut
    WideToMulti --> ConsoleOut
    UnicodeBuild --> ConsoleOut
    ConsoleOut --> RedirectOut
    RedirectOut --> ModeSwitch
```

**Sources:** [USBPcapCMD/enum.c:154-187](), [USBPcapCMD/enum.c:189-238]()

## Error Handling and Safety

### Loop Protection

The enumeration system implements sanity limits to prevent infinite loops:

- `LOOP_SANITY_LIMIT` set to 10,000 iterations
- Counters in `PrintDeviceDesc()` and `PrintDevinstChildren()`
- Error messages and early termination on limit exceeded

**Sources:** [USBPcapCMD/enum.c:47-50](), [USBPcapCMD/enum.c:558-562](), [USBPcapCMD/enum.c:677-681]()

### Resource Management

The system carefully manages allocated resources:

```mermaid
graph TB
    subgraph "Resource Types"
        Handles["Device handles"]
        Memory["Dynamic memory"]
        Buffers["I/O buffers"]
    end
    
    subgraph "Management"
        Allocation["GlobalAlloc()"]
        Cleanup["GlobalFree()"]
        HandleClose["CloseHandle()"]
        ErrorPath["Error cleanup paths"]
    end
    
    Handles --> HandleClose
    Memory --> Allocation
    Memory --> Cleanup
    Buffers --> Allocation
    Buffers --> Cleanup
    
    Allocation --> ErrorPath
    HandleClose --> ErrorPath
```

**Sources:** [USBPcapCMD/enum.c:964-977](), [USBPcapCMD/enum.c:364-372]()

## Public Interface

### Main Entry Points

The enum module exposes three primary functions:

1. `enumerate_print_usbpcap_interactive()` - Interactive device listing
2. `enumerate_print_extcap_config()` - Wireshark extcap configuration
3. `enumerate_all_connected_devices()` - Custom callback enumeration

Each function follows the same pattern:
1. Get hub symlink from USBPcap filter
2. Convert to appropriate string format
3. Start recursive enumeration with appropriate callback

**Sources:** [USBPcapCMD/enum.c:1026-1076](), [USBPcapCMD/enum.h:17-19]()

---

# Page: Descriptor Capture and Processing

# Descriptor Capture and Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [USBPcapCMD/descriptors.c](USBPcapCMD/descriptors.c)
- [USBPcapCMD/descriptors.h](USBPcapCMD/descriptors.h)

</details>



## Purpose and Scope

This document covers the descriptor capture and processing functionality of the USBPcapCMD command line tool. The descriptor capture system generates synthetic USB traffic packets representing device enumeration and configuration processes by retrieving USB device descriptors from connected devices and converting them into PCAP format.

For information about the main command line interface, see [Command Line Interface and Main Application](#3.1). For details about device enumeration, see [USB Device Enumeration](#3.3).

## Overview

The descriptor capture system simulates the USB device enumeration process by generating packets that represent the typical sequence of USB control transfers that occur when a device is connected to the system. This includes device descriptor requests, configuration descriptor requests, and SET_CONFIGURATION commands.

## Core Data Structures

The descriptor capture system uses several key data structures to manage the packet generation process:

```mermaid
graph TB
    subgraph "Core Data Structures"
        ListEntry["list_entry<br/>- data: void*<br/>- length: int<br/>- next: list_entry*"]
        Context["descriptor_callback_context<br/>- roothub: USHORT<br/>- addresses: PUSBPCAP_ADDRESS_FILTER<br/>- head: list_entry*<br/>- tail: list_entry*"]
        ControlHeader["USBPCAP_BUFFER_CONTROL_HEADER<br/>- header: USBPCAP_BUFFER_PACKET_HEADER<br/>- stage: UCHAR"]
    end
    
    subgraph "USB Descriptor Structures"
        DeviceDesc["USB_DEVICE_DESCRIPTOR<br/>- bLength<br/>- bDescriptorType<br/>- bcdUSB<br/>- ..."]
        ConfigDesc["USB_CONFIGURATION_DESCRIPTOR<br/>- bLength<br/>- bDescriptorType<br/>- wTotalLength<br/>- ..."]
        DescRequest["USB_DESCRIPTOR_REQUEST<br/>- ConnectionIndex<br/>- SetupPacket<br/>- Data"]
    end
    
    Context --> ListEntry
    ListEntry --> ControlHeader
    DescRequest --> ConfigDesc
    DescRequest --> DeviceDesc
    
    Context --> DeviceDesc
    Context --> ConfigDesc
```

**Sources:** [USBPcapCMD/descriptors.c:21-34]()

## Descriptor Capture Process

The descriptor capture process follows a structured approach to generate synthetic USB traffic:

```mermaid
sequenceDiagram
    participant Main as "descriptors_generate_pcap"
    participant Enum as "enumerate_all_connected_devices"
    participant Callback as "descriptor_callback"
    participant GetDesc as "get_config_descriptor"
    participant ListMgr as "Packet List Manager"
    participant Generator as "generate_pcap_packets"
    
    Main->>Main: "Parse root hub number from filter"
    Main->>Main: "Initialize descriptor_callback_context"
    Main->>Enum: "enumerate_all_connected_devices(filter, callback, ctx)"
    
    loop "For each connected device"
        Enum->>Callback: "descriptor_callback(hub, port, deviceAddress, desc, ctx)"
        Callback->>Callback: "Check if device is filtered"
        
        alt "Device is filtered"
            Callback->>ListMgr: "write_setup_packet(GET_DESCRIPTOR_DEVICE)"
            Callback->>ListMgr: "write_device_descriptor_complete()"
            Callback->>GetDesc: "get_config_descriptor(hub, port, 0)"
            GetDesc->>GetDesc: "DeviceIoControl(IOCTL_USB_GET_DESCRIPTOR_FROM_NODE_CONNECTION)"
            GetDesc-->>Callback: "USB_DESCRIPTOR_REQUEST"
            Callback->>ListMgr: "write_setup_packet(GET_DESCRIPTOR_CONFIG)"
            Callback->>ListMgr: "write_complete_packet(config data)"
            Callback->>ListMgr: "write_setup_packet(SET_CONFIGURATION)"
            Callback->>ListMgr: "write_complete_packet(SET_CONFIGURATION)"
        end
    end
    
    Main->>Generator: "generate_pcap_packets(ctx.head, &length)"
    Generator->>Generator: "Add pcaprec_hdr_t to each packet"
    Generator->>Generator: "Generate timestamps"
    Generator-->>Main: "Complete PCAP data"
    Main->>Main: "free_list(ctx.head)"
```

**Sources:** [USBPcapCMD/descriptors.c:361-391](), [USBPcapCMD/descriptors.c:277-318]()

## Configuration Descriptor Retrieval

The `get_config_descriptor` function performs a two-stage descriptor retrieval process:

```mermaid
graph TB
    subgraph "Stage 1: Get Base Descriptor"
        S1Start["Allocate buffer[sizeof(USB_DESCRIPTOR_REQUEST) + sizeof(USB_CONFIGURATION_DESCRIPTOR)]"]
        S1Setup["Setup USB_DESCRIPTOR_REQUEST<br/>- ConnectionIndex = port<br/>- bmRequest = 0x80<br/>- bRequest = 0x06<br/>- wValue = (CONFIG_DESC_TYPE << 8) | index"]
        S1IoCtl["DeviceIoControl(IOCTL_USB_GET_DESCRIPTOR_FROM_NODE_CONNECTION)"]
        S1Parse["Parse wTotalLength from returned descriptor"]
    end
    
    subgraph "Stage 2: Get Complete Descriptor"
        S2Alloc["Allocate buffer[sizeof(USB_DESCRIPTOR_REQUEST) + wTotalLength]"]
        S2Setup["Setup USB_DESCRIPTOR_REQUEST with wTotalLength"]
        S2IoCtl["DeviceIoControl(IOCTL_USB_GET_DESCRIPTOR_FROM_NODE_CONNECTION)"]
        S2Validate["Validate wTotalLength consistency"]
        S2Return["Return complete USB_DESCRIPTOR_REQUEST"]
    end
    
    S1Start --> S1Setup
    S1Setup --> S1IoCtl
    S1IoCtl --> S1Parse
    S1Parse --> S2Alloc
    S2Alloc --> S2Setup
    S2Setup --> S2IoCtl
    S2IoCtl --> S2Validate
    S2Validate --> S2Return
```

**Sources:** [USBPcapCMD/descriptors.c:45-130]()

## Packet Generation Functions

The system uses several specialized functions to generate different types of USB packets:

| Function | Purpose | URB Function | Control Stage |
|----------|---------|--------------|---------------|
| `write_setup_packet` | Generate SETUP stage packets | Variable | `USBPCAP_CONTROL_STAGE_SETUP` |
| `write_complete_packet` | Generate DATA/STATUS stage packets | Variable | `USBPCAP_CONTROL_STAGE_COMPLETE` |
| `write_device_descriptor_complete` | Generate device descriptor response | `URB_CONTROL_TRANSFER` | `USBPCAP_CONTROL_STAGE_COMPLETE` |

**Sources:** [USBPcapCMD/descriptors.c:189-238](), [USBPcapCMD/descriptors.c:241-274]()

## USB Control Transfer Simulation

The descriptor capture system simulates the complete USB control transfer sequence:

```mermaid
graph TB
    subgraph "Device Descriptor Request"
        DD1["SETUP: GET_DESCRIPTOR_DEVICE<br/>bmRequestType=0x80, bRequest=0x06<br/>wValue=0x0100, wLength=18"]
        DD2["DATA: Device Descriptor<br/>18 bytes of device descriptor data"]
    end
    
    subgraph "Configuration Descriptor Request"
        CD1["SETUP: GET_DESCRIPTOR_CONFIG<br/>bmRequestType=0x80, bRequest=0x06<br/>wValue=0x0200, wLength=wTotalLength"]
        CD2["DATA: Configuration Descriptor<br/>Complete configuration + interfaces + endpoints"]
    end
    
    subgraph "Set Configuration"
        SC1["SETUP: SET_CONFIGURATION<br/>bmRequestType=0x00, bRequest=0x09<br/>wValue=bConfigurationValue"]
        SC2["STATUS: Configuration Set<br/>Zero-length status stage"]
    end
    
    DD1 --> DD2
    DD2 --> CD1
    CD1 --> CD2
    CD2 --> SC1
    SC1 --> SC2
```

**Sources:** [USBPcapCMD/descriptors.c:288-316]()

## PCAP Packet Format

The generated PCAP packets follow the USBPcap format with proper timing and headers:

```mermaid
graph TB
    subgraph "PCAP Structure"
        PCAPHdr["pcaprec_hdr_t<br/>- ts_sec: UINT32<br/>- ts_usec: UINT32<br/>- incl_len: UINT32<br/>- orig_len: UINT32"]
        USBHdr["USBPCAP_BUFFER_CONTROL_HEADER<br/>- header: USBPCAP_BUFFER_PACKET_HEADER<br/>- stage: UCHAR"]
        Payload["USB Data<br/>- Setup packet (8 bytes)<br/>- Descriptor data (variable)"]
    end
    
    PCAPHdr --> USBHdr
    USBHdr --> Payload
    
    subgraph "Header Initialization"
        HdrInit["initialize_control_header()<br/>- bus: USHORT<br/>- deviceAddress: USHORT<br/>- dataLength: UINT32<br/>- stage: UCHAR<br/>- function: USHORT"]
    end
    
    HdrInit --> USBHdr
```

**Sources:** [USBPcapCMD/descriptors.c:132-151](), [USBPcapCMD/descriptors.c:320-359]()

## Constants and URB Functions

The system uses specific URB function codes to identify different types of USB requests:

| Constant | Value | Purpose |
|----------|-------|---------|
| `URB_SELECT_CONFIGURATION` | 0x0000 | SET_CONFIGURATION requests |
| `URB_CONTROL_TRANSFER` | 0x0008 | Generic control transfers |
| `URB_GET_DESCRIPTOR_FROM_DEVICE` | 0x000b | Device descriptor requests |

**Sources:** [USBPcapCMD/descriptors.c:17-20]()

## Memory Management

The descriptor capture system uses a linked list approach for memory management:

```mermaid
graph LR
    subgraph "List Management"
        Add["add_to_list()<br/>- Allocate list_entry<br/>- Link to tail<br/>- Update tail pointer"]
        Free["free_list()<br/>- Traverse list<br/>- Free data and entry<br/>- Handle NULL safely"]
    end
    
    subgraph "Memory Allocation"
        PacketAlloc["Packet Data<br/>malloc(sizeof(header) + payload_size)"]
        ListAlloc["List Entry<br/>malloc(sizeof(list_entry))"]
        PCAPAlloc["PCAP Buffer<br/>malloc(total_pcap_size)"]
    end
    
    Add --> ListAlloc
    Add --> PacketAlloc
    Free --> PacketAlloc
    Free --> ListAlloc
    PCAPAlloc --> Free
```

**Sources:** [USBPcapCMD/descriptors.c:153-187](), [USBPcapCMD/descriptors.c:393-396]()

## Public Interface

The descriptor capture functionality is exposed through two main functions:

| Function | Purpose | Parameters | Return Value |
|----------|---------|------------|--------------|
| `descriptors_generate_pcap` | Generate PCAP data from device descriptors | `filter`, `pcap_length`, `addresses` | `void*` (PCAP data) |
| `descriptors_free_pcap` | Free allocated PCAP data | `pcap` | `void` |

**Sources:** [USBPcapCMD/descriptors.h:12-13]()

---

# Page: Root Hub Management and Device Filtering

# Root Hub Management and Device Filtering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [USBPcapCMD/iocontrol.c](USBPcapCMD/iocontrol.c)
- [USBPcapCMD/iocontrol.h](USBPcapCMD/iocontrol.h)
- [USBPcapCMD/roothubs.c](USBPcapCMD/roothubs.c)

</details>



## Purpose and Scope

This document covers the root hub management and device address filtering functionality in the USBPcapCMD command-line tool. The system is responsible for detecting and managing USB root hubs with non-standard hardware IDs, implementing device address filtering for selective USB traffic capture, and providing device restart capabilities. For information about the overall command-line interface and main application logic, see [Command Line Interface and Main Application](#3.1).

## Root Hub Detection and Management

The root hub management system automatically detects USB root hubs and identifies those with non-standard hardware IDs. The system recognizes three standard root hub hardware IDs and maintains a registry of non-standard ones to ensure proper driver operation.

### Standard Hardware ID Recognition

The system identifies standard USB root hub hardware IDs through the `is_standard_hwid()` function, which recognizes:

- `USB\ROOT_HUB` - USB 1.x root hubs
- `USB\ROOT_HUB20` - USB 2.0 root hubs  
- `USB\ROOT_HUB30` - USB 3.0 root hubs

Any root hub that doesn't match these standard patterns is classified as non-standard and requires special handling.

```mermaid
graph TD
    A[Host Controller Detection] --> B["foreach_host_controller()"]
    B --> C["Find Root Hub Children"]
    C --> D["Get Hardware IDs"]
    D --> E{"Standard HWID?"}
    E -->|Yes| F["Mark as Standard"]
    E -->|No| G["Check if Known Non-Standard"]
    G -->|New| H["Add to Non-Standard List"]
    G -->|Known| I["Already Tracked"]
    H --> J["Update Registry"]
    F --> K["Continue to Next"]
    I --> K
    J --> K
```

**Root Hub Detection Flow**

Sources: [USBPcapCMD/roothubs.c:65-85](), [USBPcapCMD/roothubs.c:283-344]()

### Non-Standard Hardware ID Management

The system maintains a dynamic list of non-standard hardware IDs using the `StringArray` structure. When a non-standard root hub is detected, its hardware ID is added to this list and stored in the Windows registry for persistence.

| Function | Purpose |
|----------|---------|
| `init_string_array()` | Initialize dynamic string array for HWIDs |
| `insert_string_array()` | Add new HWID to the array |
| `add_non_standard_hwid()` | Add HWID to non-standard list |
| `is_non_standard_hwid_known()` | Check if HWID is already tracked |
| `build_non_standard_reg_multi_sz()` | Build registry multi-string value |
| `set_non_standard_hwids_reg_key()` | Store HWIDs in registry |

```mermaid
graph LR
    A["Root Hub Detection"] --> B["Hardware ID Analysis"]
    B --> C{"Standard HWID?"}
    C -->|No| D["StringArray Management"]
    D --> E["non_standard_hwids.array"]
    E --> F["Registry Update"]
    F --> G["HKLM\SYSTEM\CurrentControlSet\services\USBPcap"]
    G --> H["NonStandardHWIDs REG_MULTI_SZ"]
```

**Non-Standard HWID Storage Pipeline**

Sources: [USBPcapCMD/roothubs.c:18-24](), [USBPcapCMD/roothubs.c:106-166]()

## Device Address Filtering

The device address filtering system provides selective capture capabilities by filtering USB devices based on their addresses (0-127). The system uses an efficient bitmask approach to manage which devices should be captured.

### Address Filter Structure

The filtering system uses the `USBPCAP_ADDRESS_FILTER` structure to manage device filtering:

- `filterAll` - Boolean flag to filter all devices
- `addresses[4]` - Bitmask array covering addresses 0-127 (4 × 32-bit integers)

```mermaid
graph TB
    A["USB Address (0-127)"] --> B["USBPcapGetAddressRangeAndIndex()"]
    B --> C["range = address / 32"]
    B --> D["index = address % 32"]
    C --> E["addresses[range]"]
    D --> F["Bit Position"]
    E --> G["Bitmask Check/Set"]
    F --> G
    G --> H["Filtered Status"]
```

**Address Filtering Algorithm**

Sources: [USBPcapCMD/iocontrol.c:17-28]()

### Filter Operations

The system provides three core operations for managing device filters:

| Function | Purpose | Parameters |
|----------|---------|------------|
| `USBPcapInitAddressFilter()` | Initialize filter from comma-separated list | `filter`, `list`, `filterAll` |
| `USBPcapSetDeviceFiltered()` | Mark specific address as filtered | `filter`, `address` |
| `USBPcapIsDeviceFiltered()` | Check if address is filtered | `filter`, `address` |

The `USBPcapInitAddressFilter()` function parses comma-separated address lists and builds the appropriate bitmask structure. It handles malformed input and validates addresses are within the valid range (0-127).

```mermaid
graph TD
    A["Address List Input"] --> B["Parse Comma-Separated Values"]
    B --> C{"Valid Digit?"}
    C -->|Yes| D["Convert to Integer"]
    C -->|No| E{"Comma Separator?"}
    E -->|Yes| F["Move to Next"]
    E -->|No| G["Error: Invalid Character"]
    D --> H["USBPcapSetDeviceFiltered()"]
    H --> I["Update Bitmask"]
    F --> C
    I --> F
    G --> J["Return FALSE"]
    
    K["Filter Complete"] --> L["Return TRUE"]
    I --> K
```

**Address Filter Initialization Process**

Sources: [USBPcapCMD/iocontrol.c:75-125]()

## Registry Integration

The system integrates with the Windows registry to store non-standard hardware IDs for the USBPcap driver. This ensures that non-standard root hubs are properly recognized across system restarts.

### Registry Operations

The system stores non-standard hardware IDs in the USBPcap service registry key:

- **Key Path**: `HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\services\USBPcap`
- **Value Name**: `NonStandardHWIDs`
- **Value Type**: `REG_MULTI_SZ`
- **Content**: Multi-string list of non-standard hardware IDs

The `set_non_standard_hwids_reg_key()` function handles the registry write operations, including error handling for cases where the service key cannot be accessed.

Sources: [USBPcapCMD/roothubs.c:135-166]()

## Device Restart Functionality

The system provides functionality to restart USB devices through the `restart_device()` function. This capability is essential for ensuring that driver changes take effect and that devices are properly reinitialized.

### Device Restart Process

The restart operation uses the Windows Setup API to invoke device property changes:

1. **Device Identification**: Retrieve device instance ID using `CM_Get_Device_ID_Ex()`
2. **Property Change Setup**: Configure `SP_PROPCHANGE_PARAMS` structure
3. **Class Installer Invocation**: Call `SetupDiCallClassInstaller()` with `DIF_PROPERTYCHANGE`
4. **Restart Verification**: Check if reboot is required via `DI_NEEDRESTART` or `DI_NEEDREBOOT` flags

```mermaid
sequenceDiagram
    participant App as "USBPcapCMD"
    participant SetupAPI as "Windows Setup API"
    participant Device as "USB Device"
    
    App->>SetupAPI: CM_Get_Device_ID_Ex()
    SetupAPI-->>App: Device Instance ID
    
    App->>SetupAPI: SetupDiSetClassInstallParams()
    App->>SetupAPI: SetupDiCallClassInstaller(DIF_PROPERTYCHANGE)
    SetupAPI->>Device: Restart Device
    
    App->>SetupAPI: SetupDiGetDeviceInstallParams()
    SetupAPI-->>App: Device Parameters
    
    alt Reboot Required
        App->>App: Report "Reboot required"
    else Success
        App->>App: Report "Restarted"
    end
```

**Device Restart Sequence**

Sources: [USBPcapCMD/roothubs.c:346-389]()

## System Integration Points

The root hub management and device filtering systems integrate with the broader USBPcap architecture through several key entry points:

### Main Integration Functions

- `init_non_standard_roothub_hwid()` - Called during system initialization to detect and register non-standard root hubs
- `restart_all_usb_devices()` - Utility function to restart all USB host controllers and their devices

These functions serve as the primary interface between the root hub management system and the overall USBPcapCMD application, ensuring that non-standard hardware is properly detected and that device filtering capabilities are available for selective USB traffic capture.

Sources: [USBPcapCMD/roothubs.c:431-453]()

---

# Page: Version Information and Resources

# Version Information and Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [USBPcapCMD/USBPcapCMD.rc](USBPcapCMD/USBPcapCMD.rc)
- [USBPcapCMD/version.h](USBPcapCMD/version.h)
- [nsis/bsd-2clause.txt](nsis/bsd-2clause.txt)

</details>



This document covers the version information management system for the USBPcapCMD command line application. It explains how version numbers are defined, propagated through the build system, and embedded into the executable's Windows resource information.

For information about the driver's version information, see [Driver Version Information and Resources](#2.8). For details about the overall build configuration, see [Build Configuration](#4.1).

## Purpose and Scope

The USBPcapCMD version information system provides a centralized mechanism for defining and managing version numbers that are used throughout the application's metadata, Windows resources, and build artifacts. This system ensures consistency across all components that display or reference the application's version.

## Version Definition Architecture

The version information system uses a hierarchical approach where version components are defined in a header file and then consumed by Windows resource files and other build components.

```mermaid
graph TB
    subgraph "Version Definition"
        VersionHeader["USBPcapCMD/version.h"]
        VersionMacros["USBPCAPCMD_VERSION_MAJOR<br/>USBPCAPCMD_VERSION_MINOR<br/>USBPCAPCMD_VERSION_REVISION<br/>USBPCAPCMD_VERSION_BUILD"]
        StringMacros["makeStr()<br/>makeString()<br/>USBPCAPCMD_VERSION_STR"]
    end
    
    subgraph "Resource Compilation"
        ResourceFile["USBPcapCMD/USBPcapCMD.rc"]
        VersionInfo["VERSIONINFO Resource"]
        StringFileInfo["StringFileInfo Block"]
        VarFileInfo["VarFileInfo Block"]
    end
    
    subgraph "Build Artifacts"
        Executable["USBPcapCMD.exe"]
        VersionResource["Embedded Version Resource"]
        FileProperties["File Properties Dialog"]
    end
    
    VersionHeader --> VersionMacros
    VersionMacros --> StringMacros
    StringMacros --> ResourceFile
    VersionMacros --> VersionInfo
    ResourceFile --> VersionInfo
    VersionInfo --> StringFileInfo
    VersionInfo --> VarFileInfo
    
    ResourceFile --> Executable
    VersionInfo --> VersionResource
    VersionResource --> FileProperties
```

Sources: [USBPcapCMD/version.h:1-25](), [USBPcapCMD/USBPcapCMD.rc:1-32]()

## Version Number Components

The version system uses a four-component version number structure following the Windows standard format:

| Component | Macro | Current Value | Purpose |
|-----------|-------|---------------|---------|
| Major | `USBPCAPCMD_VERSION_MAJOR` | 1 | Significant feature releases |
| Minor | `USBPCAPCMD_VERSION_MINOR` | 5 | Minor feature updates |
| Revision | `USBPCAPCMD_VERSION_REVISION` | 4 | Bug fixes and patches |
| Build | `USBPCAPCMD_VERSION_BUILD` | 0 | Build number (currently unused) |

The complete version string is constructed using preprocessor macros that convert numeric values to strings:

```mermaid
graph LR
    subgraph "Macro Chain"
        NumericMacros["USBPCAPCMD_VERSION_MAJOR (1)<br/>USBPCAPCMD_VERSION_MINOR (5)<br/>USBPCAPCMD_VERSION_REVISION (4)<br/>USBPCAPCMD_VERSION_BUILD (0)"]
        makeStr["makeStr(x) -> #x"]
        makeString["makeString(x) -> makeStr(x)"]
        VersionStr["USBPCAPCMD_VERSION_STR<br/>\"1.5.4.0\""]
    end
    
    NumericMacros --> makeString
    makeString --> makeStr
    makeStr --> VersionStr
```

Sources: [USBPcapCMD/version.h:11-23]()

## Windows Resource Information

The Windows resource file (`USBPcapCMD.rc`) embeds comprehensive version and metadata information into the executable using the `VERSIONINFO` resource structure.

### Version Resource Structure

```mermaid
graph TB
    subgraph "VERSIONINFO Resource"
        FileVersion["FILEVERSION<br/>1,5,4,0"]
        ProductVersion["PRODUCTVERSION<br/>1,5,4,0"]
        FileFlags["FILEFLAGS<br/>VS_FF_PRIVATEBUILD|VS_FF_PRERELEASE|VS_FF_DEBUG"]
        FileOS["FILEOS<br/>VOS__WINDOWS32"]
        FileType["FILETYPE<br/>VFT_APP"]
    end
    
    subgraph "StringFileInfo Block"
        CompanyName["CompanyName: USBPcap"]
        FileDescription["FileDescription: USBPcap commandline interface"]
        FileVersionStr["FileVersion: 1.5.4.0"]
        InternalName["InternalName: USBPcap"]
        LegalCopyright["LegalCopyright: (c) 2013-2020 Tomasz Mon"]
        OriginalFilename["OriginalFilename: USBPcapCMD.exe"]
        ProductName["ProductName: USBPcap"]
        ProductVersionStr["ProductVersion: 1.5.4.0"]
    end
    
    subgraph "VarFileInfo Block"
        Translation["Translation: 0x409, 1252<br/>(English US, Windows-1252)"]
    end
    
    FileVersion --> StringFileInfo
    ProductVersion --> StringFileInfo
    FileFlags --> StringFileInfo
    FileOS --> StringFileInfo
    FileType --> StringFileInfo
    
    StringFileInfo --> CompanyName
    StringFileInfo --> FileDescription
    StringFileInfo --> FileVersionStr
    StringFileInfo --> InternalName
    StringFileInfo --> LegalCopyright
    StringFileInfo --> OriginalFilename
    StringFileInfo --> ProductName
    StringFileInfo --> ProductVersionStr
    
    VarFileInfo --> Translation
```

Sources: [USBPcapCMD/USBPcapCMD.rc:4-32]()

### Resource File Properties

The resource file defines several key properties that appear in the Windows file properties dialog:

| Property | Value | Purpose |
|----------|-------|---------|
| `CompanyName` | "USBPcap" | Software vendor identification |
| `FileDescription` | "USBPcap commandline interface" | Brief description of the executable |
| `LegalCopyright` | "(c) 2013-2020 Tomasz Mon" | Copyright notice |
| `OriginalFilename` | "USBPcapCMD.exe" | Original filename for integrity checking |
| `ProductName` | "USBPcap" | Product suite name |

Sources: [USBPcapCMD/USBPcapCMD.rc:17-24]()

## File Flags and Metadata

The resource file specifies several Windows-specific file flags that provide information about the build type:

```mermaid
graph LR
    subgraph "File Flags"
        PrivateBuild["VS_FF_PRIVATEBUILD"]
        PreRelease["VS_FF_PRERELEASE"]
        Debug["VS_FF_DEBUG"]
        Combined["Combined: VS_FF_PRIVATEBUILD|VS_FF_PRERELEASE|VS_FF_DEBUG"]
    end
    
    subgraph "File Type Information"
        FileOS["FILEOS: VOS__WINDOWS32"]
        FileType["FILETYPE: VFT_APP"]
        FileSubtype["FILESUBTYPE: 0"]
    end
    
    PrivateBuild --> Combined
    PreRelease --> Combined
    Debug --> Combined
    
    Combined --> FileOS
    FileOS --> FileType
    FileType --> FileSubtype
```

Sources: [USBPcapCMD/USBPcapCMD.rc:8-11]()

## Integration with Build System

The version information system integrates with the broader build system through several mechanisms:

1. **Header Inclusion**: The `version.h` file is included by the resource file and can be included by other source files that need version information
2. **Resource Compilation**: The Windows Resource Compiler (rc.exe) processes the `.rc` file during the build process
3. **Executable Embedding**: The compiled resources are embedded into the final executable

The version macros can be used throughout the codebase for runtime version checks or display purposes, ensuring consistency across all components.

Sources: [USBPcapCMD/version.h:1-25](), [USBPcapCMD/USBPcapCMD.rc:1-32]()

## License Information

The project uses the BSD 2-Clause License, which is referenced in the copyright notices throughout the codebase. The license text is maintained in the NSIS installer directory and defines the terms under which the software is distributed.

Sources: [nsis/bsd-2clause.txt:1-9]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [appveyor_build.bat](appveyor_build.bat)
- [build_release.bat](build_release.bat)
- [config.bat](config.bat)
- [driver_attestation_signing.bat](driver_attestation_signing.bat)

</details>



The USBPcap build system manages the compilation, signing, and packaging of both the kernel-mode driver and user-mode command line tool. The system supports multiple Windows versions (Windows 7, 8, and 10) and architectures (x86 and x64), with specialized signing processes for each target platform.

For information about the NSIS installer and deployment process, see [Installation and Deployment](#5). For details about the driver compilation process, see [Build Configuration](#4.1) and [Build Scripts and Compilation](#4.2).

## Build System Architecture

The build system consists of several batch scripts that orchestrate the compilation, signing, and packaging process:

```mermaid
graph TB
    subgraph "Configuration"
        config["config.bat"]
        version["_USBPCAP_VERSION"]
        signtool["_USBPCAP_SIGNTOOL"]
        signing_opts["_USBPCAP_SIGN_OPTS_SHA256"]
    end
    
    subgraph "Build Scripts"
        build_release["build_release.bat"]
        driver_build["driver_build.bat"]
        driver_build_win8["driver_build_win8.bat"]
        attestation["driver_attestation_signing.bat"]
        appveyor["appveyor_build.bat"]
    end
    
    subgraph "Build Targets"
        win7_x86["Windows 7 x86"]
        win7_x64["Windows 7 x64"]
        win8_x86["Windows 8 x86"]
        win8_x64["Windows 8 x64"]
        win10_cab["Windows 10 CAB files"]
    end
    
    subgraph "Build Artifacts"
        driver_sys["USBPcap.sys"]
        driver_inf["USBPcap.inf"]
        driver_pdb["USBPcap.pdb"]
        cmd_exe["USBPcapCMD.exe"]
        catalog["USBPcap*.cat"]
    end
    
    config --> build_release
    config --> driver_build
    config --> driver_build_win8
    config --> attestation
    config --> appveyor
    
    build_release --> driver_build
    build_release --> driver_build_win8
    build_release --> attestation
    
    driver_build --> win7_x86
    driver_build --> win7_x64
    driver_build_win8 --> win8_x86
    driver_build_win8 --> win8_x64
    attestation --> win10_cab
    
    win7_x86 --> driver_sys
    win7_x64 --> driver_sys
    win8_x86 --> driver_sys
    win8_x64 --> driver_sys
    win10_cab --> driver_sys
    
    win7_x86 --> cmd_exe
    win7_x64 --> cmd_exe
    
    driver_sys --> catalog
    driver_inf --> catalog
```

*Sources: [config.bat:1-24](), [build_release.bat:1-42](), [driver_attestation_signing.bat:1-39](), [appveyor_build.bat:1-34]()*

## Build Configuration System

The build system is centrally configured through `config.bat`, which defines critical build parameters:

| Configuration Variable | Purpose | Default Value |
|------------------------|---------|---------------|
| `_USBPCAP_SIGNTOOL` | Path to SignTool executable | `"C:\Program Files (x86)\Windows Kits\8.1\bin\x64\signtool.exe"` |
| `_USBPCAP_SIGN_OPTS_SHA256` | Code signing options | Test certificate with SHA256 timestamping |
| `_USBPCAP_VERSION` | Installer version | `"1.5.4.0"` |

The configuration supports both development and release builds through different signing certificates and options. Development builds use test certificates that require `TESTSIGNING` mode, while release builds use production certificates from certificate authorities.

*Sources: [config.bat:6-23]()*

## Build Process Flow

The main build process follows a structured workflow managed by `build_release.bat`:

```mermaid
flowchart TD
    start["build_release.bat"]
    clean["Remove Release directory"]
    
    subgraph "Windows 7 Build"
        win7_dirs["Create Release/Windows7 directories"]
        win7_x86_build["driver_build.bat x86 WIN7"]
        win7_x64_build["driver_build.bat x64 WIN7"]
        copy_cmd["Copy USBPcapCMD.exe files"]
    end
    
    subgraph "Windows 8 Build"
        win8_dirs["Create Release/Windows8 directories"]
        win8_x86_build["driver_build_win8.bat x86"]
        win8_x64_build["driver_build_win8.bat x86_amd64"]
    end
    
    subgraph "Windows 10 Attestation"
        attestation_call["driver_attestation_signing.bat"]
        create_cab_x86["CreateCab x86"]
        create_cab_x64["CreateCab x64"]
        makecab["MakeCab /f Windows10-*.ddf"]
    end
    
    manual_sign["Manual signing prompt"]
    complete["Build complete"]
    
    start --> clean
    clean --> win7_dirs
    win7_dirs --> win7_x86_build
    win7_x86_build --> win7_x64_build
    win7_x64_build --> copy_cmd
    copy_cmd --> win8_dirs
    win8_dirs --> win8_x86_build
    win8_x86_build --> win8_x64_build
    win8_x64_build --> attestation_call
    attestation_call --> create_cab_x86
    create_cab_x86 --> create_cab_x64
    create_cab_x64 --> makecab
    makecab --> manual_sign
    manual_sign --> complete
```

The process creates separate builds for different Windows versions because of varying driver signing requirements. Windows 10 requires attestation signing, which involves creating CAB files for submission to Microsoft's Hardware Dev Center Dashboard.

*Sources: [build_release.bat:3-42](), [driver_attestation_signing.bat:6-38]()*

## Code Signing and Attestation

The build system implements a multi-tiered signing approach:

### Development Signing
Development builds use test certificates defined in `_USBPCAP_SIGN_OPTS_SHA256`:
- Uses `USBPcapTestCert.pfx` certificate
- Includes SHA256 timestamping via Symantec
- Requires `TESTSIGNING` boot configuration

### Release Signing
Release builds support production certificates:
- Configurable certificate authority cross-certificates
- SHA256 signature algorithm
- Timestamping for long-term validity

### Windows 10 Attestation
Windows 10 builds require special attestation signing:
- Creates CAB files using `MakeCab` with DDF configuration
- Packages `USBPcap.inf`, `USBPcap.sys`, and `USBPcap.pdb`
- Requires EV Code Signing certificate for submission

*Sources: [config.bat:9-18](), [driver_attestation_signing.bat:19-38]()*

## CI/CD Integration

The AppVeyor build system (`appveyor_build.bat`) provides automated builds with:

### Build Environment Setup
- Visual Studio 2013 (`vcvarsall.bat x86_amd64`)
- MSBuild integration with solution files
- Automated catalog generation via `Inf2cat.exe`

### Build Variables
| Variable | Purpose | Value |
|----------|---------|-------|
| `USBPcap_catalog` | Catalog file name | `USBPcapamd64.cat` |
| `USBPcap_OS` | Target OS version | `8_X64` |
| `USBPcap_builddir` | Build output directory | `x64\Win8Release\dirs-Package` |

### Build Process
1. Convert nmake to MSBuild using `Nmake2MsBuild dirs`
2. Build solution with `MSBuild dirs.sln`
3. Sign driver using test certificate
4. Generate catalog files
5. Copy artifacts to output directory

*Sources: [appveyor_build.bat:1-34]()*

## Directory Structure

The build system creates the following output structure:

```
Release/
├── Windows7/
│   ├── x86/
│   │   ├── USBPcap.sys
│   │   ├── USBPcap.inf
│   │   └── USBPcap.pdb
│   └── x64/
│       ├── USBPcap.sys
│       ├── USBPcap.inf
│       └── USBPcap.pdb
├── Windows8/
│   ├── x86/
│   │   ├── USBPcap.sys
│   │   ├── USBPcap.inf
│   │   └── USBPcap.pdb
│   └── x64/
│       ├── USBPcap.sys
│       ├── USBPcap.inf
│       └── USBPcap.pdb
├── USBPcapCMD_x86.exe
├── USBPcapCMD_x64.exe
└── Windows10*/
    └── *.cab (attestation packages)
```

*Sources: [build_release.bat:7-22](), [driver_attestation_signing.bat:31-36]()*

---

# Page: Build Configuration

# Build Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.bat](config.bat)

</details>



## Purpose and Scope

This document covers the central build configuration system for the USBPcap project, focusing on the `config.bat` file that defines version information, code signing parameters, and build-time environment settings. This configuration file serves as the primary control point for customizing the build process across different deployment scenarios.

For information about the actual build scripts and compilation process, see [Build Scripts and Compilation](#4.2). For deployment and packaging details, see [NSIS Installer](#5.1).

## Overview

The USBPcap build configuration is centralized in a single batch file that defines key parameters used throughout the build process. This configuration approach allows for easy customization of signing certificates, version numbers, and build tools without modifying multiple files across the codebase.

```mermaid
graph TD
    ConfigBat["config.bat<br/>Central Configuration"] --> BuildScripts["Build Scripts<br/>driver_build_*.bat"]
    ConfigBat --> NSISInstaller["NSIS Installer<br/>USBPcap.nsi"]
    ConfigBat --> SigningProcess["Code Signing<br/>signtool.exe"]
    
    BuildScripts --> DriverBuild["Driver Compilation<br/>USBPcap.sys"]
    BuildScripts --> CMDBuild["Command Tool Build<br/>USBPcapCMD.exe"]
    
    SigningProcess --> DriverSigning["Driver Signing<br/>Kernel-mode requirements"]
    SigningProcess --> AppSigning["Application Signing<br/>User-mode binaries"]
    
    NSISInstaller --> FinalPackage["Installation Package<br/>USBPcapSetup-VERSION.exe"]
```

Sources: [config.bat:1-24]()

## Configuration Variables

The build configuration defines several critical environment variables that control the build and signing process:

### Code Page Configuration

The configuration includes optional UTF-8 code page settings for builds with non-ASCII characters in certificate names:

| Setting | Purpose | Default State |
|---------|---------|---------------|
| `chcp 65001` | Enable UTF-8 code page | Commented out |

The UTF-8 setting is disabled by default due to compatibility issues with AppVeyor CI builds, but can be enabled for official releases when certificates contain non-ASCII characters.

Sources: [config.bat:1-4]()

### Signing Tool Configuration

The configuration specifies the path to the Windows Driver Kit SignTool:

```mermaid
graph LR
    ConfigVar["_USBPCAP_SIGNTOOL"] --> SignToolPath["C:\Program Files (x86)\Windows Kits\8.1\bin\x64\signtool.exe"]
    SignToolPath --> DriverSigning["Driver Signing Process"]
    SignToolPath --> AppSigning["Application Signing Process"]
```

Sources: [config.bat:6-7]()

### Signing Options

The configuration defines two distinct signing scenarios through the `_USBPCAP_SIGN_OPTS_SHA256` variable:

#### Development Build Configuration

The development configuration uses a test certificate for development and testing scenarios:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `/as` | Additional signature | Preserve existing signatures |
| `/v` | Verbose output | Detailed signing information |
| `/fd sha256` | File digest algorithm | SHA-256 hashing |
| `/f` | Certificate file | USBPcapTestCert.pfx |
| `/tr` | Timestamp server | Symantec SHA-256 timestamp |
| `/td sha256` | Timestamp digest | SHA-256 for timestamp |

#### Release Build Configuration

The release configuration (commented out) demonstrates production signing with a commercial certificate:

```mermaid
graph TD
    ReleaseConfig["Release Build Configuration"] --> CommercialCert["Commercial Certificate"]
    ReleaseConfig --> CrossCert["Cross-Certificate"]
    ReleaseConfig --> TimestampServer["Timestamp Server"]
    
    CommercialCert --> CertAuthority["Certificate Authority<br/>Certum Trusted Network CA"]
    CommercialCert --> CertSubject["Certificate Subject<br/>Company/Individual Name"]
    
    CrossCert --> KernelMode["Kernel-Mode Code Signing<br/>Chain of Trust"]
    TimestampServer --> LongTermValidity["Long-term Signature Validity"]
```

Sources: [config.bat:9-18]()

### Version Management

The configuration defines the installer version through the `_USBPCAP_VERSION` variable:

| Variable | Current Value | Purpose |
|----------|---------------|---------|
| `_USBPCAP_VERSION` | "1.5.4.0" | Installer package version |

The configuration file notes that driver version information is managed separately in driver-specific files:

```mermaid
graph LR
    ConfigVersion["_USBPCAP_VERSION<br/>config.bat"] --> InstallerVersion["Installer Version<br/>USBPcap.nsi"]
    
    DriverVersion["Driver Version<br/>USBPcap.rc"] --> DriverBinary["USBPcap.sys"]
    DriverSources["Driver Sources<br/>SOURCES file"] --> DriverBinary
    
    ConfigVersion -.-> DriverVersion
    ConfigVersion -.-> DriverSources
```

Sources: [config.bat:20-24]()

## Build Environment Integration

The configuration variables are consumed by various components of the build system:

### Build Script Integration

Build scripts reference the configuration variables to customize the compilation and signing process:

```mermaid
graph TD
    ConfigBat["config.bat<br/>Configuration Source"] --> Win7Build["driver_build_win7_64bit.bat"]
    ConfigBat --> Win8Build["driver_build_win8.bat"]
    ConfigBat --> ReleaseBuilder["build_release.bat"]
    ConfigBat --> AttestationSigner["driver_attestation_signing.bat"]
    
    Win7Build --> DriverArtifacts["Driver Binaries<br/>Windows 7 Compatible"]
    Win8Build --> DriverArtifacts8["Driver Binaries<br/>Windows 8+ Compatible"]
    ReleaseBuilder --> CMDArtifacts["Command Tool Binaries"]
    AttestationSigner --> AttestationPackages["Attestation Packages<br/>*.cab files"]
```

### Signing Process Flow

The signing configuration drives the code signing workflow:

```mermaid
sequenceDiagram
    participant Config as config.bat
    participant Build as Build Script
    participant SignTool as signtool.exe
    participant Binary as Binary File
    participant Timestamp as Timestamp Server
    
    Config->>Build: Provide _USBPCAP_SIGNTOOL path
    Config->>Build: Provide _USBPCAP_SIGN_OPTS_SHA256
    Build->>SignTool: Execute with configured options
    SignTool->>Binary: Apply digital signature
    SignTool->>Timestamp: Request timestamp
    Timestamp->>SignTool: Return timestamp
    SignTool->>Binary: Embed timestamp in signature
    SignTool->>Build: Return signing result
```

Sources: [config.bat:1-24]()

## Configuration Customization

### Development vs. Release Builds

The configuration supports two primary build scenarios:

| Scenario | Certificate Source | Signing Authority | Use Case |
|----------|-------------------|-------------------|----------|
| Development | Test certificate (PFX) | Self-signed | Local development, testing |
| Release | Commercial certificate | Trusted CA | Production deployment |

### Test Signing Requirements

For development builds using test certificates, Windows systems must be configured with test signing enabled:

```mermaid
graph LR
    TestCert["Test Certificate<br/>USBPcapTestCert.pfx"] --> TestSigning["Test Signing Mode<br/>bcdedit /set testsigning on"]
    TestSigning --> KernelLoad["Kernel Driver Loading<br/>Development Systems"]
    
    CommercialCert["Commercial Certificate<br/>Trusted CA"] --> ProductionSigning["Production Signing"]
    ProductionSigning --> KernelLoadProd["Kernel Driver Loading<br/>Production Systems"]
```

Sources: [config.bat:9-10]()

---

# Page: Build Scripts and Compilation

# Build Scripts and Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [appveyor_build.bat](appveyor_build.bat)
- [build_release.bat](build_release.bat)
- [driver_attestation_signing.bat](driver_attestation_signing.bat)
- [driver_build_win7_64bit.bat](driver_build_win7_64bit.bat)

</details>



This page documents the build scripts and compilation process for the USBPcap project. The build system supports multiple Windows versions and architectures, with different compilation approaches for Windows 7/8 driver development and modern CI/CD integration.

For build configuration settings including version information and signing parameters, see [Build Configuration](#4.1). For the final packaging and deployment process, see [NSIS Installer](#5.1).

## Build Script Overview

The USBPcap project uses a collection of batch files to handle compilation across different Windows versions and architectures. The build process varies depending on the target platform and whether it's being built locally or in a CI environment.

### Primary Build Scripts

| Script | Purpose | Target Platform |
|--------|---------|-----------------|
| `build_release.bat` | Master build orchestrator | All platforms |
| `driver_build_win7_64bit.bat` | Windows 7 DDK build | Windows 7 x64 |
| `driver_build_win8.bat` | Windows 8+ build | Windows 8+ |
| `driver_attestation_signing.bat` | Creates attestation packages | Windows 10+ |
| `appveyor_build.bat` | CI/CD build script | AppVeyor CI |

```mermaid
graph TD
    BuildRelease["build_release.bat"]
    Win7Build["driver_build_win7_64bit.bat"]
    Win8Build["driver_build_win8.bat"]
    AttestationSign["driver_attestation_signing.bat"]
    AppVeyorBuild["appveyor_build.bat"]
    ConfigBat["config.bat"]
    
    BuildRelease --> Win7Build
    BuildRelease --> Win8Build
    BuildRelease --> AttestationSign
    
    Win7Build --> ConfigBat
    Win8Build --> ConfigBat
    AttestationSign --> ConfigBat
    AppVeyorBuild --> ConfigBat
    
    Win7Build --> Win7x86["Windows 7 x86 Build"]
    Win7Build --> Win7x64["Windows 7 x64 Build"]
    Win8Build --> Win8x86["Windows 8+ x86 Build"]
    Win8Build --> Win8x64["Windows 8+ x64 Build"]
    
    AttestationSign --> Win10x86["Windows 10 x86 CAB"]
    AttestationSign --> Win10x64["Windows 10 x64 CAB"]
```

Sources: [build_release.bat:1-42](), [driver_build_win7_64bit.bat:1-46](), [driver_attestation_signing.bat:1-39](), [appveyor_build.bat:1-34]()

## Windows 7 Build Process

The Windows 7 build process uses the traditional Windows Driver Kit (WinDDK) build environment. The `driver_build_win7_64bit.bat` script handles the complete build and signing workflow for Windows 7 targets.

### Environment Setup and Architecture Detection

The script begins by initializing the WinDDK environment and determining the target architecture:

```mermaid
graph TD
    SetEnv["setenv.bat C:\WinDDK\7600.16385.1\ fre x64 WIN7"]
    CheckArch["Check _BUILDARCH variable"]
    SetX86["Set USBPcap_arch=i386<br/>Set USBPcap_OS based on DDK_TARGET_OS"]
    SetX64["Set USBPcap_arch=amd64<br/>Set USBPcap_OS based on DDK_TARGET_OS"]
    LoadConfig["CALL config.bat"]
    
    SetEnv --> CheckArch
    CheckArch --> SetX86
    CheckArch --> SetX64
    SetX86 --> LoadConfig
    SetX64 --> LoadConfig
```

The architecture detection logic maps DDK variables to USBPcap-specific settings:

- **x86 Architecture**: `USBPcap_arch=i386` with OS variants `Vista_X86`, `XP_X86`, or `7_X86`
- **x64 Architecture**: `USBPcap_arch=amd64` with OS variants `Vista_X64`, `XP_X64`, or `7_X64`

Sources: [driver_build_win7_64bit.bat:1-24]()

### Build and Signing Workflow

The compilation and signing process follows a specific sequence:

```mermaid
graph TD
    BuildCmd["build -ceZg"]
    CheckError["Check build%BUILD_ALT_DIR%.err"]
    SignDriver["signtool sign USBPcap.sys"]
    CreateCatalog["Inf2cat.exe /driver /os"]
    Success["Build Success"]
    Error["Build Failed"]
    
    BuildCmd --> CheckError
    CheckError --> SignDriver
    CheckError --> Error
    SignDriver --> CreateCatalog
    CreateCatalog --> Success
    SignDriver --> Error
```

The signing process uses variables from `config.bat`:
- `%_USBPCAP_SIGNTOOL%` - Path to signtool.exe
- `%_USBPCAP_SIGN_OPTS_SHA256%` - SHA256 signing options
- `%USBPcap_OS%` - Target OS for catalog creation

Sources: [driver_build_win7_64bit.bat:25-33]()

## Modern Build Process (Windows 8+)

For Windows 8 and later versions, the build process transitions from the traditional DDK to newer build tools. The `appveyor_build.bat` demonstrates the modern approach using Visual Studio and MSBuild.

### MSBuild Integration

The modern build process uses MSBuild instead of the legacy `build` command:

```mermaid
graph TD
    VCVars["vcvarsall.bat x86_amd64"]
    SetVars["Set USBPcap_catalog, USBPcap_OS, USBPcap_builddir"]
    ConfigBat["CALL config.bat"]
    Nmake2MS["Nmake2MsBuild dirs"]
    MSBuild["MSBuild dirs.sln /p:Configuration='Win8 Release'"]
    SignSys["signtool sign USBPcap.sys"]
    Inf2Cat["Inf2cat.exe"]
    CopyFiles["Copy build artifacts"]
    
    VCVars --> SetVars
    SetVars --> ConfigBat
    ConfigBat --> Nmake2MS
    Nmake2MS --> MSBuild
    MSBuild --> SignSys
    SignSys --> Inf2Cat
    Inf2Cat --> CopyFiles
```

Key differences from the Windows 7 build:
- Uses Visual Studio 2012 environment via `vcvarsall.bat`
- Converts traditional build files to MSBuild format
- Uses solution-based compilation
- Handles signing failures gracefully for test builds

Sources: [appveyor_build.bat:1-28]()

## Release Build Orchestration

The `build_release.bat` script coordinates the entire release build process across multiple platforms and architectures.

### Directory Structure Creation

The script creates a structured release directory layout:

```mermaid
graph TD
    CleanRelease["RMDIR /S /Q Release"]
    CreateDirs["Create Release directory structure"]
    Win7Dirs["Release\Windows7\x86<br/>Release\Windows7\x64"]
    Win8Dirs["Release\Windows8\x86<br/>Release\Windows8\x64"]
    
    CleanRelease --> CreateDirs
    CreateDirs --> Win7Dirs
    CreateDirs --> Win8Dirs
```

### Multi-Platform Build Sequence

The build process executes in a specific order to ensure all platforms are covered:

```mermaid
graph TD
    BuildWin7x86["driver_build.bat x86 WIN7"]
    BuildWin7x64["driver_build.bat x64 WIN7"]
    CopyUSBPcapCMD["Copy USBPcapCMD.exe files"]
    BuildWin8x86["driver_build_win8.bat x86"]
    BuildWin8x64["driver_build_win8.bat x86_amd64"]
    AttestationSign["driver_attestation_signing.bat"]
    Instructions["Display signing instructions"]
    
    BuildWin7x86 --> BuildWin7x64
    BuildWin7x64 --> CopyUSBPcapCMD
    CopyUSBPcapCMD --> BuildWin8x86
    BuildWin8x86 --> BuildWin8x64
    BuildWin8x64 --> AttestationSign
    AttestationSign --> Instructions
```

The script copies USBPcapCMD executables from their build directories:
- `USBPcapCMD\objfre_win7_x86\i386\USBPcapCMD.exe` → `Release\USBPcapCMD_x86.exe`
- `USBPcapCMD\objfre_win7_amd64\amd64\USBPcapCMD.exe` → `Release\USBPcapCMD_x64.exe`

Sources: [build_release.bat:3-41]()

## Attestation Signing Process

Windows 10 requires attestation signing for kernel-mode drivers. The `driver_attestation_signing.bat` script creates the necessary CAB files for submission to the Windows Hardware Dev Center.

### CAB File Creation

The script generates CAB files using a dynamically created Diamond Directive File (DDF):

```mermaid
graph TD
    GetVersion["Extract _USBPCAP_VERSION"]
    CreateDDF["Generate .ddf file with cabinet settings"]
    X86Cab["Create USBPcap-VERSION-x86.cab"]
    X64Cab["Create USBPcap-VERSION-x64.cab"]
    
    GetVersion --> CreateDDF
    CreateDDF --> X86Cab
    CreateDDF --> X64Cab
```

Each CAB file contains:
- `USBPcap.inf` - Driver installation information
- `USBPcap.sys` - Driver binary
- `USBPcap.pdb` - Debug symbols

The DDF template includes compression settings and file lists:
- `CompressionType=MSZIP`
- `CabinetNameTemplate=USBPcap-%_USBPCAP_VERSION%-%1.cab`
- `DestinationDir=Windows10%1`

Sources: [driver_attestation_signing.bat:15-38]()

## Build Configuration Integration

All build scripts depend on the `config.bat` file for consistent configuration across the build process. This includes:

- Version information (`_USBPCAP_VERSION`)
- Signing tool paths (`_USBPCAP_SIGNTOOL`)
- Signing options (`_USBPCAP_SIGN_OPTS_SHA256`)
- Certificate configuration

The build scripts call `config.bat` early in their execution to ensure all environment variables are properly set before compilation begins.

Sources: [driver_build_win7_64bit.bat:24](), [driver_attestation_signing.bat:2](), [appveyor_build.bat:8]()

## Error Handling and Build Validation

The build scripts include comprehensive error handling to ensure build failures are properly detected and reported:

### Error Detection Mechanisms

```mermaid
graph TD
    BuildCommand["Execute build command"]
    CheckErrorFile["Check build*.err file exists"]
    CheckErrorLevel["Check errorlevel return code"]
    CheckSigning["Verify signing success"]
    Success["Build Success"]
    Failure["Build Failed - Display error and exit"]
    
    BuildCommand --> CheckErrorFile
    BuildCommand --> CheckErrorLevel
    CheckErrorFile --> CheckSigning
    CheckErrorLevel --> CheckSigning
    CheckSigning --> Success
    CheckErrorFile --> Failure
    CheckErrorLevel --> Failure
    CheckSigning --> Failure
```

Error handling strategies:
- **Build Errors**: Check for `build%BUILD_ALT_DIR%.err` file existence
- **Return Codes**: Validate `errorlevel` after each critical operation
- **Signing Failures**: Graceful handling in CI environments vs. strict validation in release builds
- **User Feedback**: Pause execution and display error messages for interactive builds

Sources: [driver_build_win7_64bit.bat:27-40](), [appveyor_build.bat:16-33]()

---

# Page: Installation and Deployment

# Installation and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nsis/USBPcap.nsi](nsis/USBPcap.nsi)

</details>



This document covers the installation and deployment process for the USBPcap system, including the NSIS installer script, system requirements, component deployment, and uninstallation procedures. The installation system handles deploying both the kernel-mode driver and user-mode command line tool across different Windows versions and architectures.

For information about the build process that creates the installation artifacts, see [Build System](#4).

## Installation Architecture Overview

The USBPcap installation system uses a sophisticated two-phase NSIS installer approach that enables code signing of the uninstaller executable. The installation process deploys architecture-specific and Windows version-specific components.

```mermaid
graph TD
    subgraph "Installation Process"
        OuterNSIS["Outer NSIS Invocation"]
        InnerNSIS["Inner NSIS Invocation"]
        TempInstaller["tempinstaller.exe"]
        UnsignedUninstaller["Unsigned Uninstall.exe"]
        SignedUninstaller["Signed Uninstall.exe"]
        FinalInstaller["USBPcapSetup-VERSION.exe"]
    end
    
    subgraph "Pre-Installation Checks"
        WinVersionCheck["Windows Version Check"]
        SHA2Check["SHA-2 Support Check"]
        ExistingInstallCheck["Existing Installation Check"]
        ServicePendingCheck["Service Pending Removal Check"]
        WindowsToGoCheck["Windows To Go Check"]
    end
    
    subgraph "Installation Components"
        DriverSection["SEC_USBPCAPDRIVER"]
        CMDSection["SEC_USBPCAPCMD"]
        USB3Section["SEC_USB3"]
    end
    
    subgraph "System Integration"
        RestorePoint["System Restore Point"]
        RegistryEntries["Registry Entries"]
        INFInstall["INF Installation"]
        USB3Detection["USB 3.0 Detection"]
    end
    
    OuterNSIS --> InnerNSIS
    InnerNSIS --> TempInstaller
    TempInstaller --> UnsignedUninstaller
    UnsignedUninstaller --> SignedUninstaller
    SignedUninstaller --> FinalInstaller
    
    FinalInstaller --> WinVersionCheck
    WinVersionCheck --> SHA2Check
    SHA2Check --> ExistingInstallCheck
    ExistingInstallCheck --> ServicePendingCheck
    ServicePendingCheck --> WindowsToGoCheck
    
    WindowsToGoCheck --> DriverSection
    DriverSection --> CMDSection
    CMDSection --> USB3Section
    
    DriverSection --> RestorePoint
    DriverSection --> RegistryEntries
    DriverSection --> INFInstall
    USB3Section --> USB3Detection
```

Sources: [nsis/USBPcap.nsi:26-60](), [nsis/USBPcap.nsi:103-170]()

## System Requirements and Pre-Installation Checks

The installer performs comprehensive system compatibility checks before proceeding with installation. These checks ensure the target system can support the USBPcap driver and its SHA-2 code signing requirements.

### Windows Version Compatibility

The installer supports Windows 7, 8, 8.1, and 10, with specific handling for each version:

| Windows Version | Minimum Build | Special Requirements |
|----------------|---------------|---------------------|
| Windows 7 | 6.1 | KB3033929 or KB4474419 for SHA-2 support |
| Windows 8/8.1 | 6.2 | Built-in SHA-2 support |
| Windows 10 | 10.0 | Built-in SHA-2 support |

The version check logic uses the `AtLeastWin7`, `AtLeastWin8`, and `AtLeastWin10` macros to determine the appropriate driver files to install.

### SHA-2 Support Verification

For Windows 7 systems, the installer verifies SHA-2 support by checking for the `CryptCATAdminAcquireContext2` function in `wintrust.dll`:

```mermaid
graph TD
    LoadWintrust["LoadLibrary('wintrust.dll')"]
    GetProcAddress["GetProcAddress(CryptCATAdminAcquireContext2)"]
    CheckResult["Check if function exists"]
    SHA2Supported["SHA-2 Supported"]
    ShowError["Show KB3033929/KB4474419 Error"]
    QuitInstall["Quit Installation"]
    
    LoadWintrust --> GetProcAddress
    GetProcAddress --> CheckResult
    CheckResult -->|"Function Found"| SHA2Supported
    CheckResult -->|"Function Not Found"| ShowError
    ShowError --> QuitInstall
```

Sources: [nsis/USBPcap.nsi:80-101](), [nsis/USBPcap.nsi:114-125]()

### Installation Conflict Detection

The installer performs several checks to prevent conflicts:

- **Existing Installation Check**: Searches for existing USBPcap uninstall registry entries
- **Service Pending Removal**: Checks for `DeleteFlag` in `SYSTEM\CurrentControlSet\services\USBPcap`
- **Windows To Go**: Prevents installation on portable Windows systems by checking `PortableOperatingSystem` registry value

Sources: [nsis/USBPcap.nsi:131-168]()

## Installation Components and File Deployment

The installation system deploys three main components through separate NSIS sections, with architecture and Windows version-specific file selection.

### Component Architecture

```mermaid
graph TD
    subgraph "Installation Sections"
        SEC_USBPCAPDRIVER["SEC_USBPCAPDRIVER<br/>(Required)"]
        SEC_USBPCAPCMD["SEC_USBPCAPCMD<br/>(Required in Full Install)"]
        SEC_USB3["SEC_USB3<br/>(Optional)"]
    end
    
    subgraph "Driver Files by Windows Version"
        Win7Files["Windows 7<br/>USBPcap.inf<br/>USBPcap.sys<br/>USBPcapamd64.cat / USBPcapx86.cat"]
        Win8Files["Windows 8/8.1<br/>USBPcap.inf<br/>USBPcap.sys<br/>USBPcapamd64.cat / USBPcapx86.cat"]
        Win10Files["Windows 10<br/>USBPcap.inf<br/>USBPcap.sys<br/>USBPcapamd64.cat / USBPcapx86.cat"]
    end
    
    subgraph "Architecture-Specific Binaries"
        x64Binary["USBPcapCMD_x64.exe"]
        x86Binary["USBPcapCMD_x86.exe"]
        FinalBinary["USBPcapCMD.exe"]
    end
    
    subgraph "System Integration"
        RUNDLL32["RUNDLL32.EXE SETUPAPI.DLL"]
        InstallHinfSection["InstallHinfSection DefaultInstall"]
        USB3Detect["USBPcapCMD.exe -I"]
    end
    
    SEC_USBPCAPDRIVER --> Win7Files
    SEC_USBPCAPDRIVER --> Win8Files
    SEC_USBPCAPDRIVER --> Win10Files
    
    SEC_USBPCAPCMD --> x64Binary
    SEC_USBPCAPCMD --> x86Binary
    x64Binary --> FinalBinary
    x86Binary --> FinalBinary
    
    Win7Files --> RUNDLL32
    Win8Files --> RUNDLL32
    Win10Files --> RUNDLL32
    RUNDLL32 --> InstallHinfSection
    
    SEC_USB3 --> USB3Detect
```

Sources: [nsis/USBPcap.nsi:175-254](), [nsis/USBPcap.nsi:256-274](), [nsis/USBPcap.nsi:276-280]()

### File Deployment Logic

The installer uses conditional logic to deploy the correct files based on system architecture and Windows version:

**Driver Files**: Located in version-specific directories under `Release\`
- Windows 7: `Release\Windows7\{x64|x86}\`
- Windows 8/8.1: `Release\Windows8\{x64|x86}\`
- Windows 10: `Release\Windows10\{x64|x86}\`

**Command Line Tool**: Architecture-specific executables renamed to generic name
- 64-bit: `USBPcapCMD_x64.exe` → `USBPcapCMD.exe`
- 32-bit: `USBPcapCMD_x86.exe` → `USBPcapCMD.exe`

Sources: [nsis/USBPcap.nsi:212-242](), [nsis/USBPcap.nsi:260-264]()

## Registry Configuration

The installer creates comprehensive registry entries for proper system integration and uninstallation support.

### Uninstall Registry Entries

All registry operations are performed with appropriate architecture handling using `SetRegView 64` for 64-bit systems:

| Registry Key | Value | Purpose |
|-------------|-------|---------|
| `Software\Microsoft\Windows\CurrentVersion\Uninstall\USBPcap` | `DisplayName` | "USBPcap ${VERSION}" |
| | `DisplayVersion` | Version string |
| | `UninstallString` | Path to uninstaller |
| | `QuietUninstallString` | Silent uninstall command |
| | `URLInfoAbout` | "http://desowin.org/usbpcap" |
| | `Publisher` | "Tomasz Mon" |
| | `NoModify` | 1 (disable modify) |
| | `NoRepair` | 1 (disable repair) |

Sources: [nsis/USBPcap.nsi:191-210]()

### System Restore Point

The installer creates a system restore point before making system changes:

```mermaid
sequenceDiagram
    participant Installer as "NSIS Installer"
    participant SysRestore as "SysRestore Plugin"
    participant System as "Windows System"
    
    Installer->>SysRestore: "StartRestorePoint('USBPcap VERSION installation')"
    SysRestore->>System: "Create restore point"
    System->>SysRestore: "Return status"
    SysRestore->>Installer: "Pop status to $0"
    
    Note over Installer: Continue with installation
    
    Installer->>SysRestore: "FinishRestorePoint()"
    SysRestore->>System: "Finalize restore point"
    System->>SysRestore: "Return status"
    SysRestore->>Installer: "Pop status to $0"
```

Sources: [nsis/USBPcap.nsi:179-189](), [nsis/USBPcap.nsi:266-273]()

## INF Installation and Driver Registration

The driver installation uses the Windows SetupAPI to process the INF file:

```
RUNDLL32.EXE SETUPAPI.DLL,InstallHinfSection DefaultInstall 132 .\USBPcap.inf
```

This command executes the `DefaultInstall` section of the INF file with flags `132` (indicating a device driver installation). The INF file contains the driver registration information, hardware IDs, and service configuration.

Sources: [nsis/USBPcap.nsi:244]()

## USB 3.0 Detection

The optional USB 3.0 detection component executes the command line tool with the `-I` flag to detect and configure USB 3.0 hardware:

```
USBPcapCMD.exe -I
```

This section has a dependency relationship with the USBPcapCMD section - when USB 3.0 detection is selected, the USBPcapCMD section becomes read-only and is automatically selected.

Sources: [nsis/USBPcap.nsi:279](), [nsis/USBPcap.nsi:282-289]()

## Uninstallation Process

The uninstaller performs a systematic removal of all installed components and registry entries.

### Uninstallation Flow

```mermaid
graph TD
    UninstallStart["Uninstall.exe"]
    SetRegView["SetRegView 64 (if x64)"]
    RunINFUninstall["RUNDLL32.EXE SETUPAPI.DLL<br/>InstallHinfSection DefaultUninstall"]
    DeleteFiles["Delete Installation Files"]
    RemoveRegistry["Delete Registry Keys"]
    RemoveDirectory["RMDir /REBOOTOK"]
    
    UninstallStart --> SetRegView
    SetRegView --> RunINFUninstall
    RunINFUninstall --> DeleteFiles
    DeleteFiles --> RemoveRegistry
    RemoveRegistry --> RemoveDirectory
    
    subgraph "Files Removed"
        UninstallExe["Uninstall.exe"]
        INFFile["USBPcap.inf"]
        SYSFile["USBPcap.sys"]
        CATFile["USBPcapamd64.cat / USBPcapx86.cat"]
        CMDFile["USBPcapCMD.exe (if exists)"]
    end
    
    DeleteFiles --> UninstallExe
    DeleteFiles --> INFFile
    DeleteFiles --> SYSFile
    DeleteFiles --> CATFile
    DeleteFiles --> CMDFile
```

Sources: [nsis/USBPcap.nsi:291-320]()

### Driver Service Removal

The uninstaller uses the INF file's `DefaultUninstall` section to properly remove the driver service:

```
RUNDLL32.EXE SETUPAPI.DLL,InstallHinfSection DefaultUninstall 132 .\USBPcap.inf
```

This ensures that the USBPcap service is properly stopped and removed from the system, and that any pending removal flags are cleared.

Sources: [nsis/USBPcap.nsi:298]()

## Installation Flow Summary

The complete installation process follows this sequence:

1. **Dual-Phase Installer Creation**: Inner NSIS creates unsigned uninstaller, outer NSIS signs it
2. **System Compatibility Checks**: Windows version, SHA-2 support, existing installations
3. **Component Selection**: User selects driver (required), USBPcapCMD, and USB 3.0 detection
4. **System Restore Point**: Created before making system changes
5. **File Deployment**: Architecture and Windows version-specific files copied
6. **Registry Configuration**: Uninstall entries and system integration
7. **INF Processing**: Driver installed via SetupAPI
8. **USB 3.0 Detection**: Optional hardware detection and configuration

The installer's robust pre-flight checks and systematic deployment ensure reliable installation across supported Windows versions while maintaining proper code signing and system integration.

Sources: [nsis/USBPcap.nsi:1-322]()

---

# Page: NSIS Installer

# NSIS Installer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nsis/USBPcap.nsi](nsis/USBPcap.nsi)

</details>



## Purpose and Scope

The NSIS installer is responsible for packaging and deploying the USBPcap system components to end-user machines. This document covers the installer script implementation, its dual-compilation architecture, platform-specific deployment logic, and integration with the Windows driver installation process.

For information about the build system that generates the installer inputs, see [Build System](#4). For details about the driver installation files themselves, see [Driver Installation and Configuration](#2.7).

## Installer Architecture

The USBPcap installer uses a sophisticated dual-compilation approach to handle code signing requirements for the uninstaller. This architecture ensures that the uninstaller binary is properly signed before being embedded in the main installer.

```mermaid
graph TB
    subgraph "Outer Compilation"
        OuterNSIS["makensis USBPcap.nsi"]
        TempInstaller["tempinstaller.exe"]
        UninstallerBinary["Uninstall.exe"]
        SigningProcess["signtool.exe"]
        FinalInstaller["USBPcapSetup-VERSION.exe"]
    end
    
    subgraph "Inner Compilation"
        InnerNSIS["makensis /DINNER USBPcap.nsi"]
        WriteUninstaller["WriteUninstaller"]
        TempUninstaller["$TEMP\Uninstall.exe"]
    end
    
    OuterNSIS --> InnerNSIS
    InnerNSIS --> WriteUninstaller
    WriteUninstaller --> TempUninstaller
    TempUninstaller --> TempInstaller
    TempInstaller --> UninstallerBinary
    UninstallerBinary --> SigningProcess
    SigningProcess --> FinalInstaller
    
    OuterNSIS --> FinalInstaller
```

**Dual-Compilation Process**

The installer uses the `INNER` compilation define to control the build process:

- **Inner compilation**: Creates a temporary installer that only writes the uninstaller binary to `$TEMP\Uninstall.exe` and exits
- **Outer compilation**: Runs the inner installer, signs the resulting uninstaller, then packages it into the final installer

This approach ensures the uninstaller is properly code-signed before distribution, which is required for Windows compatibility.

**Sources**: [nsis/USBPcap.nsi:26-60]()

## Version and Platform Detection

The installer performs comprehensive platform and version detection to ensure compatibility and select appropriate binaries.

```mermaid
graph TD
    OnInit[".onInit Function"]
    VersionCheck["Windows Version Check"]
    ArchDetect["Architecture Detection"]
    SHA2Check["SHA-2 Support Check"]
    ExistingCheck["Existing Installation Check"]
    WindowsToGo["Windows To Go Check"]
    PlatformConfig["Platform Configuration"]
    
    OnInit --> VersionCheck
    VersionCheck --> ArchDetect
    ArchDetect --> SHA2Check
    SHA2Check --> ExistingCheck
    ExistingCheck --> WindowsToGo
    WindowsToGo --> PlatformConfig
    
    subgraph "Version Support"
        Win7["Windows 7 + KB3033929/KB4474419"]
        Win8["Windows 8+"]
        Unsupported["XP/Vista (last: 1.5.3.0)"]
    end
    
    subgraph "Architecture"
        X64["64-bit: $PROGRAMFILES64"]
        X86["32-bit: $PROGRAMFILES"]
    end
    
    VersionCheck --> Win7
    VersionCheck --> Win8
    VersionCheck --> Unsupported
    
    ArchDetect --> X64
    ArchDetect --> X86
```

**Windows Compatibility Matrix**

| Windows Version | Support Status | Requirements |
|----------------|---------------|-------------|
| Windows 10+ | Full Support | Built-in SHA-2 support |
| Windows 8/8.1 | Full Support | Built-in SHA-2 support |
| Windows 7 | Conditional Support | Requires KB3033929 or KB4474419 |
| Windows XP/Vista | Not Supported | Last supported version: 1.5.3.0 |

**Sources**: [nsis/USBPcap.nsi:103-170]()

## Windows Compatibility Checks

The installer implements several critical compatibility checks to ensure proper installation.

### SHA-2 Support Verification

The `EnsureSHA2IsSupported` function verifies that the system can handle SHA-2 signed drivers:

```mermaid
graph LR
    LoadWintrust["LoadLibrary('wintrust.dll')"]
    GetProcAddr["GetProcAddress('CryptCATAdminAcquireContext2')"]
    CheckResult["Check Function Availability"]
    ShowError["Show KB Update Message"]
    ContinueInstall["Continue Installation"]
    
    LoadWintrust --> GetProcAddr
    GetProcAddr --> CheckResult
    CheckResult --> ShowError
    CheckResult --> ContinueInstall
```

### Installation State Validation

The installer performs multiple checks before proceeding:

1. **Existing Installation Check**: Prevents installation over existing USBPcap installations
2. **Service Removal Check**: Detects pending driver service removal requiring reboot
3. **Windows To Go Check**: Blocks installation on Windows To Go systems

**Sources**: [nsis/USBPcap.nsi:80-101](), [nsis/USBPcap.nsi:131-169]()

## Installation Sections

The installer defines three main installation sections with specific dependencies and behaviors.

```mermaid
graph TB
    subgraph "Installation Sections"
        DriverSection["SEC_USBPCAPDRIVER"]
        CMDSection["SEC_USBPCAPCMD"]
        USB3Section["SEC_USB3"]
    end
    
    subgraph "Section Properties"
        DriverRO["Driver: Read-Only"]
        CMDConditional["CMD: Conditional RO"]
        USB3Optional["USB3: Optional"]
    end
    
    subgraph "Dependencies"
        USB3Depends["USB3 requires CMD"]
        CMDRequired["CMD required if USB3 selected"]
    end
    
    DriverSection --> DriverRO
    CMDSection --> CMDConditional
    USB3Section --> USB3Optional
    
    USB3Section --> USB3Depends
    USB3Depends --> CMDRequired
    CMDRequired --> CMDSection
```

### Section Definitions

| Section | Install Types | Properties | Purpose |
|---------|--------------|------------|---------|
| `SEC_USBPCAPDRIVER` | All | Read-Only | Core driver installation |
| `SEC_USBPCAPCMD` | Full | Conditional RO | Command line interface |
| `SEC_USB3` | Full | Optional | USB 3.0 detection |

**Sources**: [nsis/USBPcap.nsi:175-289]()

## Driver Installation Process

The driver installation section handles platform-specific binary deployment and Windows driver registration.

```mermaid
flowchart TD
    StartInstall["Start Driver Installation"]
    RestorePoint["Create System Restore Point"]
    DetectPlatform["Detect Platform & Windows Version"]
    
    subgraph "Platform Selection"
        X64Path["64-bit Path"]
        X86Path["32-bit Path"]
    end
    
    subgraph "Version Selection"
        Win10Files["Windows 10 Files"]
        Win8Files["Windows 8 Files"]
        Win7Files["Windows 7 Files"]
    end
    
    subgraph "File Deployment"
        INFFile["USBPcap.inf"]
        SYSFile["USBPcap.sys"]
        CATFile["USBPcap*.cat"]
    end
    
    RegisterDriver["RUNDLL32 InstallHinfSection"]
    WriteRegistry["Write Uninstall Registry Keys"]
    EmbedUninstaller["Embed Signed Uninstaller"]
    
    StartInstall --> RestorePoint
    RestorePoint --> DetectPlatform
    DetectPlatform --> X64Path
    DetectPlatform --> X86Path
    
    X64Path --> Win10Files
    X64Path --> Win8Files
    X64Path --> Win7Files
    
    X86Path --> Win10Files
    X86Path --> Win8Files
    X86Path --> Win7Files
    
    Win10Files --> INFFile
    Win8Files --> INFFile
    Win7Files --> INFFile
    
    INFFile --> SYSFile
    SYSFile --> CATFile
    CATFile --> RegisterDriver
    RegisterDriver --> WriteRegistry
    WriteRegistry --> EmbedUninstaller
```

### Driver Registration

The installer uses the Windows `SETUPAPI.DLL` to register the driver through the `InstallHinfSection` function with the `DefaultInstall` section of the INF file.

**Command**: `RUNDLL32.EXE SETUPAPI.DLL,InstallHinfSection DefaultInstall 132 .\USBPcap.inf`

**Sources**: [nsis/USBPcap.nsi:175-254]()

## Binary Selection Logic

The installer selects appropriate binaries based on the target platform and Windows version:

| Platform | Windows 10 | Windows 8 | Windows 7 |
|----------|------------|-----------|-----------|
| x64 | `Release\Windows10\x64\*` | `Release\Windows8\x64\*` | `Release\Windows7\x64\*` |
| x86 | `Release\Windows10\x86\*` | `Release\Windows8\x86\*` | `Release\Windows7\x86\*` |

### File Components

Each platform/version combination includes:
- `USBPcap.inf` - Driver installation information
- `USBPcap.sys` - Kernel driver binary
- `USBPcap*.cat` - Driver catalog file (architecture-specific)

**Sources**: [nsis/USBPcap.nsi:212-242]()

## Uninstallation Process

The uninstaller reverses the installation process and removes all USBPcap components from the system.

```mermaid
graph TD
    StartUninstall["Start Uninstallation"]
    DisableRedirection["Disable FS Redirection (x64)"]
    SetRegView["Set Registry View"]
    UninstallDriver["Uninstall Driver via INF"]
    
    subgraph "File Removal"
        RemoveUninstaller["Remove Uninstaller"]
        RemoveINF["Remove USBPcap.inf"]
        RemoveSYS["Remove USBPcap.sys"]
        RemoveCAT["Remove Catalog Files"]
        RemoveCMD["Remove USBPcapCMD.exe"]
    end
    
    RemoveDirectory["Remove Installation Directory"]
    CleanRegistry["Delete Registry Keys"]
    RestoreRedirection["Restore FS Redirection"]
    
    StartUninstall --> DisableRedirection
    DisableRedirection --> SetRegView
    SetRegView --> UninstallDriver
    UninstallDriver --> RemoveUninstaller
    
    RemoveUninstaller --> RemoveINF
    RemoveINF --> RemoveSYS
    RemoveSYS --> RemoveCAT
    RemoveCAT --> RemoveCMD
    RemoveCMD --> RemoveDirectory
    
    RemoveDirectory --> CleanRegistry
    CleanRegistry --> RestoreRedirection
```

### Driver Uninstallation

The uninstaller uses the same `SETUPAPI.DLL` approach but calls the `DefaultUninstall` section of the INF file:

**Command**: `RUNDLL32.EXE SETUPAPI.DLL,InstallHinfSection DefaultUninstall 132 .\USBPcap.inf`

**Sources**: [nsis/USBPcap.nsi:291-320]()

## Code Signing Integration

The installer integrates with the build system's code signing infrastructure to ensure all components are properly signed.

### Signing Variables

| Variable | Purpose |
|----------|---------|
| `_USBPCAP_SIGNTOOL` | Path to signing tool executable |
| `_USBPCAP_SIGN_OPTS_SHA256` | SHA-256 signing options |
| `_USBPCAP_VERSION` | Version string for installer |

### Signing Process

The installer signs the uninstaller binary during the outer compilation phase using the configured signing tool and options from the build environment.

**Sources**: [nsis/USBPcap.nsi:20](), [nsis/USBPcap.nsi:47]()