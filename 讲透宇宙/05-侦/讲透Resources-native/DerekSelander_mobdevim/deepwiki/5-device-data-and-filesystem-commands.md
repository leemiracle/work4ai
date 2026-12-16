<!-- source: DeepWiki mcp.deepwiki.com · repo DerekSelander/mobdevim · page 5 Device Data and Filesystem Commands · fetched 2026-11-16 -->

# Device Data and Filesystem Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mobdevim/Device Info/get_device_info.m](mobdevim/Device Info/get_device_info.m)
- [mobdevim/logs/get_logs.m](mobdevim/logs/get_logs.m)

</details>



The device data and filesystem subsystem of `mobdevim` encompasses capabilities for querying system properties, streaming console logs, retrieving crash reports via Apple File Connection (AFC), performing sandbox file operations through House Arrest, managing provisioning profiles, and executing full device backups. 

As a parent page, this document provides a high-level overview of these facilities. For detailed technical implementations, refer to the child pages linked below.

- [Device Info, Console and Provisioning Profiles](#5.1)
- [Crash Logs Retrieval (-g)](#5.2)
- [Sandbox File Transfer: yoink, send, remove](#5.3)
- [Device Backup (-b)](#5.4)

---

## 5.1 Device Info, Console and Provisioning Profiles

The tool allows operators to inspect deep device telemetry, stream real-time system logs, and manage developer certificates and provisioning profiles. Property queries extract values across lockdownd domains such as disk capacity, battery status, device class, and network addresses. 

Basic device property extraction is handled by formatting queries through private MobileDevice APIs, as seen in `mobdevim/Device Info/get_device_info.m` where properties like `DeviceName`, `BatteryCurrentCapacity`, and `AmountDataAvailable` are retrieved and rendered to stdout. Console streaming and provisioning profile management utilize distinct lockdown and notification proxy channels.

For details, see [Device Info, Console and Provisioning Profiles](#5.1).

```mermaid
graph TD
    subcode["Natural Language Space"]
    CLI["CLI Option Parsing"] --> DeviceQuery["Device Property Query"]
    DeviceQuery --> Lockdownd["Lockdownd Domain Inspection"]
    
    subcode2["Code Entity Space"]
    CLI2["main.m"] --> Func["get_device_info.m:get_device_info()"]
    Func --> AMDevice["AMDeviceCopyValue()"]
    AMDevice --> Domain["com.apple.disk_usage / battery"]
```
*Figure 1: Natural Language to Code Entity mapping for device info queries.*

Sources: `mobdevim/Device Info/get_device_info.m:11-82`

---

## 5.2 Crash Logs Retrieval (-g)

Crash log collection utilizes the `com.apple.crashreportcopymobile` service to mount an AFC interface against the device filesystem [mobdevim/logs/get_logs.m:81-91]. `mobdevim` iterates recursively through remote directories, inspects file attributes using AFC key-value pairs, and pulls diagnostic reports back to a local staging directory.

The process manages socket sessions via `AMDServiceConnectionRef`, wraps them in an `AFCConnectionRef`, and handles directory traversal iteratively using an unexplored directories set [mobdevim/logs/get_logs.m:80-108].

For details, see [Crash Logs Retrieval (-g)](#5.2).

```mermaid
graph TD
    subcode["Natural Language Space"]
    Start["Start Crash Log Sync"] --> Connect["Connect to crashreportcopymobile"]
    Connect --> Traverse["Traverse AFC Directories"]
    Traverse --> Download["Download Files Locally"]

    subcode2["Code Entity Space"]
    StartCode["get_logs.m:get_logs()"] --> Service["AMDStartService_NOUNLOCK()"]
    Service --> AFC["AFCConnectionCreate()"]
    AFC --> Read["AFCDirectoryRead() & AFCFileInfoOpen()"]
```
*Figure 2: Natural Language to Code Entity mapping for crash log retrieval.*

Sources: `mobdevim/logs/get_logs.m:37-172`

---

## 5.3 Sandbox File Transfer: yoink, send, remove (-y/-s/-r)

Application sandboxes are accessed dynamically by leveraging House Arrest services coupled with AFC connections. This allows users to pull files out of an app's container (`yoink`), push files into it (`send`), or purge remote paths (`remove`) without requiring a jailbroken device. 

The command resolves the target application's bundle identifier, negotiates a House Arrest proxy session, and performs recursive file transfers over the resulting AFC channel.

For details, see [Sandbox File Transfer: yoink, send, remove](#5.3).

Sources: `mobdevim/logs/get_logs.m:37-108`

---

## 5.4 Device Backup (-b)

Device backups are orchestrated using Apple Mobile Backup infrastructure (`AMSInitialize` and `AMSBackupWithOptions`). These APIs provide progress reporting callbacks and handle the secure transfer of encrypted or unencrypted device archives over the host-device connection.

The implementation manages backup options dictionaries, error states, and asynchronous progress notifications streamed from the device daemon.

For details, see [Device Backup (-b)](#5.4).

Sources: `mobdevim/logs/get_logs.m:37-90`

---

