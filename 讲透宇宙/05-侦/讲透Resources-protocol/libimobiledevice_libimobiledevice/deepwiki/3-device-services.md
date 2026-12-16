<!-- source: DeepWiki mcp.deepwiki.com · repo libimobiledevice/libimobiledevice · page 3 Device Services · fetched 2026-11-16 -->

# Device Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3rd_party/ed25519/Makefile.am](3rd_party/ed25519/Makefile.am)
- [Makefile.am](Makefile.am)
- [autogen.sh](autogen.sh)
- [docs/Makefile.am](docs/Makefile.am)
- [include/Makefile.am](include/Makefile.am)
- [src/afc.h](src/afc.h)
- [src/installation_proxy.h](src/installation_proxy.h)
- [src/mobile_image_mounter.h](src/mobile_image_mounter.h)
- [src/notification_proxy.h](src/notification_proxy.h)
- [src/sbservices.h](src/sbservices.h)

</details>



## Purpose and Scope

This page provides an overview of the various iOS device services that `libimobiledevice` can communicate with. Device services are specialized interfaces provided by iOS daemons that enable operations like file access, application management, backups, debugging, logging, and system control. Each service communicates over a dedicated port or channel established via `lockdownd`, using either binary packet protocols (such as AFC) or property list (`plist`) messaging.

As a parent page, this section offers a high-level summary. For deep technical details, protocol specifications, and complete function references, refer to the child pages:
- [File System Access (AFC)](#3.1)
- [Application Management](#3.2)
- [Backup, Sync and Restore](#3.3)
- [Debugging Services](#3.4)
- [System Logging](#3.5)
- [Device Information Services](#3.6)
- [Proxy and Notification Services](#3.7)

Sources: [include/Makefile.am:5-33](), [src/afc.h:36-59]()

---

## Device Services Architecture

Device services follow a consistent client-server architecture. The iOS device runs specific service daemons, while `libimobiledevice` provides client implementations via header files defined in `include/libimobiledevice/`.

```mermaid
flowchart TD
    subgraph "Client Application"
        app["Application"]
    end
    
    subgraph "libimobiledevice Service Layer"
        lockdown["Lockdown Client"]
        afc["AFC Client"]
        instproxy["Installation Proxy"]
        other["Other Service Clients"]
    end
    
    subgraph "iOS Device Daemons"
        lockdownd["lockdownd"]
        afcd["AFC Daemon"]
        instproxyd["installation_proxy"]
        otherd["Service Daemons"]
    end
    
    app --> lockdown
    lockdown --> afc & instproxy & other
    afc --> afcd
    instproxy --> instproxyd
    other --> otherd
    lockdown --> lockdownd
    lockdownd --> afcd & instproxyd & otherd
```

Sources: [include/Makefile.am:5-33](), [src/afc.h:53-59]()

---

## 3.1 File System Access (AFC)

The Apple File Conduit (AFC) protocol provides file system access to specific directories on the iOS device, enabling file reading, writing, directory listing, and file locking.

For full details on the AFC packet format, operations, and file handle management, see [File System Access (AFC)](#3.1).

Sources: [src/afc.h:33-106]()

---

## 3.2 Application Management

Application management services allow querying installed apps, installing or uninstalling packages, managing sandboxed containers, handling developer provisioning profiles, and interacting with SpringBoard icon layouts.

For details, see [Application Management](#3.2).

Sources: [src/installation_proxy.h:31-35](), [src/sbservices.h:30-33]()

---

## 3.3 Backup, Sync and Restore

The backup, synchronization, and restore services handle device backups (both full and incremental), encryption, file metadata transfer, and PIM synchronization.

For details, see [Backup, Sync and Restore](#3.3).

Sources: [include/Makefile.am:15-18]()

---

## 3.4 Debugging Services

Debugging services facilitate remote application debugging on iOS devices via the GDB remote protocol encapsulation over the `debugserver` service.

For details, see [Debugging Services](#3.4).

Sources: [include/Makefile.am:24]()

---

## 3.5 System Logging

System logging services stream diagnostic logs, crash reports, and Bluetooth packet logs from iOS devices in real-time.

For details, see [System Logging](#3.5).

Sources: [include/Makefile.am:25-26](), [include/Makefile.am:31]()

---

## 3.6 Device Information Services

Device information and control services allow querying hardware specifications, managing diagnostics, handling device activation, preboarding, and screenshot capture.

For details, see [Device Information Services](#3.6).

Sources: [include/Makefile.am:13-14](), [include/Makefile.am:22-23](), [include/Makefile.am:27-28]()

---

## 3.7 Proxy and Notification Services

Proxy and notification services manage event notifications, companion proxy bridges, web inspector debugging tunnels, and developer disk image mounting.

For details, see [Proxy and Notification Services](#3.7).

Sources: [include/Makefile.am:9-10](), [include/Makefile.am:13](), [include/Makefile.am:21](), [include/Makefile.am:29-30]()

---

