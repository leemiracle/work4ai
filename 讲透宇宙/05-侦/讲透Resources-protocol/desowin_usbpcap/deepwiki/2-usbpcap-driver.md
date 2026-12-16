<!-- source: DeepWiki mcp.deepwiki.com · repo desowin/usbpcap · page 2 USBPcap Driver · fetched 2026-11-16 -->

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

