<!-- source: DeepWiki mcp.deepwiki.com · repo doronz88/pymobiledevice3 · page 7 File System, Apps and Data Access · fetched 2026-11-16 -->

# File System, Apps and Data Access

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pymobiledevice3/cli/afc.py](pymobiledevice3/cli/afc.py)
- [pymobiledevice3/cli/apps.py](pymobiledevice3/cli/apps.py)
- [pymobiledevice3/cli/crash.py](pymobiledevice3/cli/crash.py)
- [pymobiledevice3/services/afc.py](pymobiledevice3/services/afc.py)
- [pymobiledevice3/services/crash_reports.py](pymobiledevice3/services/crash_reports.py)
- [pymobiledevice3/services/file_relay.py](pymobiledevice3/services/file_relay.py)
- [pymobiledevice3/services/house_arrest.py](pymobiledevice3/services/house_arrest.py)
- [pymobiledevice3/services/installation_proxy.py](pymobiledevice3/services/installation_proxy.py)
- [tests/services/test_apps.py](tests/services/test_apps.py)

</details>



This document covers file system access via Apple File Connection (AFC), application management, container sandboxing via house arrest, crash report handling, sysdiagnose collection, and device backups.

**Scope**: This is a parent page providing a high-level overview of file systems, apps, and data access mechanisms. For deep technical details, packet formats, and code implementations, refer to the child pages linked below.

## Child Pages

- [AFC Service and Protocol](#7.1) — Explain the AFC protocol, `AFCMAGIC` header, `AfcOpcode`, packet framing, `AfcError` codes, WebDAV mounting, and the async file API.
- [AFC Interactive Shell](#7.2) — Document `AfcShell`, xonsh-based command registration, the sync/async bridge pattern, and the afc CLI commands.
- [Crash Reports Management](#7.3) — Detail `CrashReportsManager` (clear, flush, watch), the crash mover service, IPS parsing, and the crash CLI commands.
- [Sysdiagnose Collection](#7.4) — Explain sysdiagnose archive monitoring, NotificationProxy waits, retrieval, and the crash sysdiagnose CLI command.
- [Application Management and House Arrest](#7.5) — Document `installation_proxy` (install/uninstall/list), `house_arrest` sandbox access, `install_coordination_proxy`, `misagent` provisioning profiles, and the apps CLI.
- [Device Backup (mobilebackup2)](#7.6) — Explain `Mobilebackup2Service`, the DeviceLink protocol, backup/restore/encryption commands, and the backup CLI.

---

## 7.1. AFC Service and Protocol

The Apple File Connection (AFC) service enables direct file system access to `/var/mobile/Media` on iOS devices [pymobiledevice3/services/afc.py:3-7](). The communication relies on a custom binary framing protocol defined by `AfcHeader` and `AfcOpcode` [pymobiledevice3/services/afc.py:96-126](), [pymobiledevice3/services/afc.py:198-202]().

Title: AFC Protocol and Service Stack
```mermaid
graph TB
    subgraph "Natural Language Space"
        ["AFC Binary Protocol"]
        ["File Operations"]
    end

    subgraph "Code Entity Space"
        [AfcService]
        [AfcHeader]
        [AfcOpcode]
        ["AFCMAGIC"]
    end

    [AfcService] --> [AfcHeader]
    [AfcHeader] --> ["magic: AFCMAGIC"]
    [AfcHeader] --> [AfcOpcode]
```
Sources: [pymobiledevice3/services/afc.py:96-126](), [pymobiledevice3/services/afc.py:194-202]()

For details on packet framing, error codes (`AfcError`), WebDAV mounting, and the asynchronous file API, see [AFC Service and Protocol](#7.1).

---

## 7.2. AFC Interactive Shell

PyMobileDevice3 includes an interactive xonsh-based shell environment (`AfcShell`) that bridges synchronous user commands with asynchronous AFC methods [pymobiledevice3/services/afc.py:33-35]().

Title: AFC Shell Architecture
```mermaid
graph TB
    subgraph "Natural Language Space"
        ["Interactive Shell"]
        ["Sync/Async Bridge"]
    end

    subgraph "Code Entity Space"
        [AfcShell]
        ["_SyncAfcProxy"]
        ["_AsyncRunner"]
    end

    [AfcShell] --> ["_SyncAfcProxy"]
    ["_SyncAfcProxy"] --> ["_AsyncRunner"]
```
Sources: [pymobiledevice3/services/afc.py:33-35](), [pymobiledevice3/cli/afc.py:26-30]()

For details on command registration, shell tools, and CLI integration, see [AFC Interactive Shell](#7.2).

---

## 7.3. Crash Reports Management

The `CrashReportsManager` class manages crash logs and diagnostic files using services like `com.apple.crashreportcopymobile` and `com.apple.crashreportmover` [pymobiledevice3/services/crash_reports.py:46-77]().

Title: Crash Reports Architecture
```mermaid
graph TB
    subgraph "Natural Language Space"
        ["Crash Management"]
        ["Log Watcher"]
    end

    subgraph "Code Entity Space"
        [CrashReportsManager]
        [OsTraceService]
        [AfcService]
    end

    [CrashReportsManager] --> [AfcService]
    [CrashReportsManager] --> [OsTraceService]
```
Sources: [pymobiledevice3/services/crash_reports.py:46-77](), [pymobiledevice3/cli/crash.py:22-26]()

For details on flushing pending reports, parsing `.ips` files, and watching live crashes, see [Crash Reports Management](#7.3).

---

## 7.4. Sysdiagnose Collection

Sysdiagnose archives contain comprehensive system diagnostics. The collection utility monitors progress directories and coordinates with the notification proxy [pymobiledevice3/services/crash_reports.py:38-44]().

Title: Sysdiagnose Workflow
```mermaid
graph TB
    subgraph "Natural Language Space"
        ["Archive Monitoring"]
        ["Notification Wait"]
    end

    subgraph "Code Entity Space"
        ["get_new_sysdiagnose"]
        [NotificationProxyService]
        [CrashReportsManager]
    end

    [CrashReportsManager] --> ["get_new_sysdiagnose"]
    ["get_new_sysdiagnose"] --> [NotificationProxyService]
```
Sources: [pymobiledevice3/services/crash_reports.py:38-44](), [pymobiledevice3/services/crash_reports.py:27-28]()

For details on polling temporary archives, handling iOS 17 delays, and CLI commands, see [Sysdiagnose Collection](#7.4).

---

## 7.5. Application Management and House Arrest

Application lifecycle and container sandboxing are managed via installation proxy and house arrest services [pymobiledevice3/services/house_arrest.py:12-26](), [pymobiledevice3/services/installation_proxy.py:73-81]().

Title: App Management and House Arrest Stack
```mermaid
graph TB
    subgraph "Natural Language Space"
        ["App Installation"]
        ["Sandbox Access"]
    end

    subgraph "Code Entity Space"
        [InstallationProxyService]
        [HouseArrestService]
        [InstallCoordinationProxyService]
    end

    [InstallationProxyService] --> ["com.apple.mobile.installation_proxy"]
    [HouseArrestService] --> ["com.apple.mobile.house_arrest"]
```
Sources: [pymobiledevice3/services/house_arrest.py:12-26](), [pymobiledevice3/services/installation_proxy.py:73-81]()

For details on app installation, uninstallation, container vended data, provisioning profiles (`misagent`), and the apps CLI, see [Application Management and House Arrest](#7.5).

---

## 7.6. Device Backup (mobilebackup2)

Device backups, restores, and encrypted backup management are handled through backup services using the DeviceLink protocol.

Title: Backup Architecture
```mermaid
graph TB
    subgraph "Natural Language Space"
        ["Backup Management"]
        ["DeviceLink Protocol"]
    end

    subgraph "Code Entity Space"
        [Mobilebackup2Service]
        [LockdownService]
    end

    [Mobilebackup2Service] --> [LockdownService]
```
Sources: [pymobiledevice3/services/lockdown_service.py:1-50]()

For details on backup flags, encryption options, password management, and the backup CLI, see [Device Backup (mobilebackup2)](#7.6).

---

## CLI Reference Summary

| Command Group | Description | Source |
|---------------|-------------|--------|
| `afc` | Browse, push, and pull files via AFC (`/var/mobile/Media`). | [pymobiledevice3/cli/afc.py:19-23]() |
| `crash` | Manage crash reports, watch live crashes, and trigger sysdiagnose. | [pymobiledevice3/cli/crash.py:22-26]() |
| `apps` | List, query, install, uninstall, and inspect apps and sandboxes. | [pymobiledevice3/cli/apps.py:25-29]() |

Sources: [pymobiledevice3/cli/afc.py:1-99](), [pymobiledevice3/cli/crash.py:1-211](), [pymobiledevice3/cli/apps.py:1-193]()

---

