<!-- source: DeepWiki mcp.deepwiki.com · repo blacktop/ipsw · page 12 iOS Device Interaction (idev) · fetched 2026-11-16 -->

# iOS Device Interaction (idev)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/ipsw/cmd/idev/idev_fsyms.go](cmd/ipsw/cmd/idev/idev_fsyms.go)
- [cmd/ipsw/cmd/idev/idev_screen.go](cmd/ipsw/cmd/idev/idev_screen.go)
- [cmd/ipsw/cmd/idev/idev_springb_icon.go](cmd/ipsw/cmd/idev/idev_springb_icon.go)
- [cmd/ipsw/cmd/idev/idev_springb_wallpaper.go](cmd/ipsw/cmd/idev/idev_springb_wallpaper.go)
- [internal/utils/usb.go](internal/utils/usb.go)
- [pkg/usb/afc/afc.go](pkg/usb/afc/afc.go)
- [pkg/usb/afc/file.go](pkg/usb/afc/file.go)
- [pkg/usb/afc/helper.go](pkg/usb/afc/helper.go)
- [pkg/usb/apps/utils.go](pkg/usb/apps/utils.go)
- [pkg/usb/client.go](pkg/usb/client.go)
- [pkg/usb/debugserver/debugserver.go](pkg/usb/debugserver/debugserver.go)
- [pkg/usb/fetchsymbols/fetchsymbols.go](pkg/usb/fetchsymbols/fetchsymbols.go)
- [pkg/usb/lockdownd/lockdownd.go](pkg/usb/lockdownd/lockdownd.go)
- [pkg/usb/ostrace/ostrace.go](pkg/usb/ostrace/ostrace.go)
- [pkg/usb/screenshot/screenshot.go](pkg/usb/screenshot/screenshot.go)
- [pkg/usb/usbmuxd.go](pkg/usb/usbmuxd.go)

</details>



The `idev` subsystem provides a comprehensive suite of tools and libraries for interacting with physical iOS devices over USB. It serves as a Go-based implementation of many features traditionally found in `libimobiledevice`, allowing `ipsw` to perform device discovery, service management, and specialized operations like mounting developer disk images, capturing system logs, or fetching symbols.

### Core Architecture

The interaction layer is built on a stack of protocols starting from `usbmuxd` (the host-side daemon for USB multiplexing) up to specific service protocols like `lockdownd` and `com.apple.afc`. The system uses a `usb.Client` [pkg/usb/client.go:13-19]() to wrap the underlying connection and handle SSL/TLS encryption when required by the device's pair record [pkg/usb/client.go:61-77]().

**idev System Architecture**

```mermaid
graph TD
    subgraph "Host_Space"
        CLI["ipsw_idev_CLI"]
        IPSWD["ipswd_Daemon"]
    end

    subgraph "Protocol_Stack"
        USBMUX["usb.Conn"]
        LOCK["lockdownd.Client"]
        USB_CLI["usb.Client"]
        AFC_CLI["afc.Client"]
    end

    subgraph "Physical_Device"
        USB_BUS["USB/Lightning/USB-C"]
        DEV_LOCK["lockdownd_(Port_62078)"]
        DEV_AFC["com.apple.afc"]
    end

    CLI --> LOCK
    IPSWD --> LOCK
    LOCK --> USB_CLI
    USB_CLI --> USBMUX
    USBMUX --> USB_BUS
    USB_BUS --> DEV_LOCK
    LOCK -- "StartService" --> DEV_AFC
    DEV_AFC --- AFC_CLI
```

Sources:
- [pkg/usb/usbmuxd.go:34-46]()
- [pkg/usb/lockdownd/lockdownd.go:15-32]()
- [pkg/usb/lockdownd/lockdownd.go:60-84]()
- [pkg/usb/client.go:13-19]()

---

### Device Connection and Lockdown
The foundation of any device interaction is the `usbmuxd` connection and the `lockdownd` handshake. `ipsw` handles device discovery via `ListDevices` [pkg/usb/usbmuxd.go:145-162](), pairing record retrieval to enable SSL, and service orchestration. The `lockdownd.Client` manages the `StartSession` [pkg/usb/lockdownd/lockdownd.go:34-58]() and `StartService` [pkg/usb/lockdownd/lockdownd.go:101-117]() requests necessary to spawn sub-services on the device. Metadata about the device, such as `ProductType`, `BuildVersion`, and `UniqueDeviceID`, is retrieved via `DeviceValues` [pkg/usb/lockdownd/lockdownd.go:119-153]().

For details, see [Device Connection and Lockdown](#12.1).

**Entity Mapping: Connection Logic**

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        Discovery["Device_Discovery"]
        Pairing["Pairing/SSL_Handshake"]
        Service["Start_Remote_Service"]
        Device_Info["Fetch_Device_Metadata"]
        Selection["Interactive_Selection"]
    end

    subgraph "Code_Entity_Space"
        Conn_List["Conn.ListDevices()"]
        Client_SSL["Client.EnableSSL()"]
        LD_Start["lockdownd.Client.StartService()"]
        LD_New["lockdownd.NewClientForService()"]
        LD_Vals["lockdownd.DeviceValues"]
        Pick_Dev["utils.PickDevice()"]
    end

    Discovery --> Conn_List
    Pairing --> Client_SSL
    Service --> LD_Start
    Service --> LD_New
    Device_Info --> LD_Vals
    Selection --> Pick_Dev
```

Sources:
- [pkg/usb/usbmuxd.go:145-162]()
- [pkg/usb/client.go:61-77]()
- [pkg/usb/lockdownd/lockdownd.go:101-117]()
- [pkg/usb/lockdownd/lockdownd.go:34-58]()
- [pkg/usb/lockdownd/lockdownd.go:119-153]()
- [internal/utils/usb.go:15-78]()

---

### File System and App Management
This component manages interactions with the device's file system through the Apple File Conduit (AFC). The `afc.Client` implements standard file operations like `ReadDir` [pkg/usb/afc/file.go:90-92](), `GetFileInfo` [pkg/usb/afc/file.go:146-152](), and `RemovePath` [pkg/usb/afc/file.go:138-140](). It supports direct file handle manipulation via `FileRef` [pkg/usb/afc/file.go:44-47]() for reading [pkg/usb/afc/file.go:49-60]() and writing [pkg/usb/afc/file.go:62-67]().

For details, see [File System and App Management](#12.2).

| Feature | Description | Code Pointer |
| :--- | :--- | :--- |
| **File Operations** | Read/Write/Seek via `FileRef` | [pkg/usb/afc/file.go:44-88]() |
| **Directory Listing** | List contents of a directory | [pkg/usb/afc/file.go:90-92]() |
| **Metadata** | Get file or device information | [pkg/usb/afc/file.go:146-160]() |
| **Path Operations** | Rename, remove, or link paths | [pkg/usb/afc/file.go:190-212]() |

Sources:
- [pkg/usb/afc/file.go:44-212]()

---

### Disk Image Mounting and TSS
One of the most complex tasks handled by `idev` is mounting Developer Disk Images (DDI). This involves interacting with the `com.apple.mobile.mobile_image_mounter` service. `ipsw` can verify if a developer image is already mounted using the `mount` package [internal/utils/usb.go:149-166](). For newer iOS versions, this requires ensuring Developer Mode is enabled [internal/utils/usb.go:140-147]().

For details, see [Disk Image Mounting and TSS](#12.3).

Sources:
- [internal/utils/usb.go:140-166]()

---

### Diagnostics, Logging, and Debugging
`ipsw` provides real-time access to device diagnostics and debugging services. This includes capturing screenshots via `com.apple.mobile.screenshotr` [pkg/usb/screenshot/screenshot.go:11-13](), fetching process lists via `com.apple.os_trace_relay` [pkg/usb/ostrace/ostrace.go:7-9](), and managing debugserver connections. Additionally, the `fetchsymbols` service allows retrieving symbols and dyld shared caches directly from the device for analysis [pkg/usb/fetchsymbols/fetchsymbols.go:12-14]().

For details, see [Diagnostics, Logging, and Debugging](#12.4).

**Entity Mapping: Debugging Services**

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        Screen_Capture["Capture_Screenshot"]
        Process_Listing["List_Remote_PIDs"]
        Symbol_Fetch["Fetch_Device_Symbols"]
    end

    subgraph "Code_Entity_Space"
        SS_Client["screenshot.Client.Screenshot()"]
        OST_Client["ostrace.Client.PidList()"]
        FS_Client["fetchsymbols.Client.ListFiles()"]
    end

    Screen_Capture --> SS_Client
    Process_Listing --> OST_Client
    Symbol_Fetch --> FS_Client
```

Sources:
- [pkg/usb/ostrace/ostrace.go:44-72]()
- [pkg/usb/fetchsymbols/fetchsymbols.go:40-60]()
- [pkg/usb/screenshot/screenshot.go:11-13]()
- [cmd/ipsw/cmd/idev/idev_fsyms.go:84-121]()
- [cmd/ipsw/cmd/idev/idev_screen.go:46-65]()

---

### Restore and Recovery Operations
This section covers low-level device states, including entering and exiting Recovery Mode. The system uses `DeviceLink` protocols for high-level messaging during these phases, providing methods for version exchange and message processing [pkg/usb/client.go:163-189]().

For details, see [Restore and Recovery Operations](#12.5).

Sources:
- [pkg/usb/client.go:163-189]()

---

