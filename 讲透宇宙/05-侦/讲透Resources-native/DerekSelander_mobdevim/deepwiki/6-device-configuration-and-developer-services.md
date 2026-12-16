<!-- source: DeepWiki mcp.deepwiki.com · repo DerekSelander/mobdevim · page 6 Device Configuration and Developer Services · fetched 2026-11-16 -->

# Device Configuration and Device Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mobdevim/install_ddi/install_ddi.m](mobdevim/install_ddi/install_ddi.m)
- [mobdevim/wifi connect/wifi_connect.m](mobdevim/wifi connect/wifi_connect.m)

</details>



This parent page provides an overview of commands in `mobdevim` that modify device state, configuration, and developer environment settings. These capabilities include enabling wireless debugging over Wi-Fi, mounting Developer Disk Images (DDIs) required by debugging and profiling services, managing SpringBoard application layouts, simulating GPS locations, and dispatching push notifications.

For deep technical details, implementation specifics, and edge cases, please refer to the respective child pages:
- [Wireless Debugging Setup (-w)](#6.1)
- [Developer Disk Image Mounting (-I/-M)](#6.2)
- [SpringBoard, Location Simulation and Notifications](#6.3)

---

## 6.1 Wireless Debugging Setup (`-w`)

The `-w` command enables or disables wireless debugging connectivity on connected iOS devices. The core logic handles host UUID resolution, querying and updating wireless buddy flags via lockdown values, and authorizing the local host in the device's `WirelessHosts` domain configuration [mobdevim/wifi connect/wifi_connect.m:20-72]().

When enabling wireless debugging, `wifi_connect()` queries `AMDeviceGetWirelessBuddyFlags()` [mobdevim/wifi connect/wifi_connect.m:37-37]() and merges flags to enable Wi-Fi discovery and broadcasting [mobdevim/wifi connect/wifi_connect.m:47-47](). It then retrieves existing entries under `com.apple.xcode.developerdomain` for `WirelessHosts` [mobdevim/wifi connect/wifi_connect.m:50-50](), appends the local host UUID if missing [mobdevim/wifi connect/wifi_connect.m:61-65](), and updates lockdown keys `EnableWifiDebugging` and `EnableWifiConnections` to `@YES` [mobdevim/wifi connect/wifi_connect.m:67-68](). When the disable option is specified, these values are reset or cleared [mobdevim/wifi connect/wifi_connect.m:39-45]().

```mermaid
graph TD
    A["CLIArgv"] --> B["wifi_connect(AMDeviceRef d, NSDictionary *options)"]
    B --> C["AMDeviceGetWirelessBuddyFlags(d, &flags)"]
    C --> D{"should_disable"}
    D -- Yes --> E["AMDeviceSetWirelessBuddyFlags(d, 0)"]
    E --> F["AMDeviceSetValue(d, wireless_lockdown, EnableWifiDebugging, @NO)"]
    D -- No --> G["AMDeviceSetWirelessBuddyFlags(d, flags | 3)"]
    G --> H["AMDeviceCopyValue(d, developerdomain, WirelessHosts, 0)"]
    H --> I["AMDeviceSetValue(d, developerdomain, WirelessHosts, mutableHosts)"]
    I --> J["AMDeviceSetValue(d, wireless_lockdown, EnableWifiDebugging, @YES)"]
```
Sources: [mobdevim/wifi connect/wifi_connect.m:20-72]()

For details, see [Wireless Debugging Setup (-w)](#6.1).

---

## 6.2 Developer Disk Image Mounting (`-I` / `-M`)

Developer Disk Images (DDIs) provide the core developer runtime libraries, developer disk mounts (`/Developer`), and debugging support services on iOS devices. Mounting a DDI is a prerequisite for executing instruments-based commands, process launching (`-o`), process listing/killing (`-p`/`-k`), and location simulation (`-L`).

The installation and uninstallation are handled by `install_ddi()` and `uninstall_ddi()` [mobdevim/install_ddi/install_ddi.m:27-78](). The `install_ddi()` function reads a cryptographic signature file and a DMG path from global options, tracks upload progress via `image_callback()` using a CLI progress bar [mobdevim/install_ddi/install_ddi.m:17-25](), and invokes `AMDeviceMountImage()` [mobdevim/install_ddi/install_ddi.m:62-62](). Conversely, `uninstall_ddi()` unmounts the `/Developer` volume via `AMDeviceUnmountImage()` [mobdevim/install_ddi/install_ddi.m:30-30]().

```mermaid
graph TD
    A["install_ddi(AMDeviceRef d, NSDictionary *options)"] --> B["NSData dataWithContentsOfFile:global_options.ddiSignatureInstallPath"]
    B --> C["progressbar_new"]
    C --> D["AMDeviceMountImage(d, ddiPath, op, image_callback, nil)"]
    D --> E{"Error Check"}
    E -- Success --> F["progressbar_update(progress, 100)"]
    E -- Failure --> G["derror(AMDErrorString)"]
    
    subgraph "Progress Handler"
    H["image_callback(NSDictionary *dict, id something)"] --> I["progressbar_update(progress, value)"]
    end
```
Sources: [mobdevim/install_ddi/install_ddi.m:17-78]()

For details, see [Developer Disk Image Mounting (-I/-M)](#6.2).

---

## 6.3 SpringBoard, Location Simulation and Notifications

Advanced device state management commands allow operators to interact with SpringBoard, simulate device coordinates, and broadcast notifications:
- **SpringBoard Layout (`-S`)**: Backs up, restores, or alters icon layouts and grid structures.
- **Location Simulation (`-L`)**: Connects to DDI-backed mobile services to inject latitude and longitude coordinates for testing location-aware applications.
- **Notification Proxy (`-n`)**: Communicates with the notification proxy service to broadcast system or application-level notifications.

For details, see [SpringBoard, Location Simulation and Notifications](#6.3).

---

