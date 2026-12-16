<!-- source: DeepWiki mcp.deepwiki.com · repo libimobiledevice/libimobiledevice · page 4 Command-Line Tools · fetched 2026-11-16 -->

# Command-Line Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3rd_party/ed25519/Makefile.am](3rd_party/ed25519/Makefile.am)
- [Makefile.am](Makefile.am)
- [autogen.sh](autogen.sh)
- [docs/Makefile.am](docs/Makefile.am)
- [include/Makefile.am](include/Makefile.am)
- [tools/idevice_id.c](tools/idevice_id.c)
- [tools/idevicedate.c](tools/idevicedate.c)
- [tools/idevicedebugserverproxy.c](tools/idevicedebugserverproxy.c)
- [tools/idevicediagnostics.c](tools/idevicediagnostics.c)
- [tools/ideviceenterrecovery.c](tools/ideviceenterrecovery.c)
- [tools/idevicescreenshot.c](tools/idevicescreenshot.c)

</details>



The libimobiledevice project includes 26+ command-line utilities defined in `[tools/Makefile.am]()` that provide direct, standalone access to iOS device services. Each tool follows a consistent architectural pattern: discovering the device via `idevice_t`, establishing a session and service broker connection via `lockdownd_client_t`, and initializing a specialized service client to perform operations. 

For comprehensive details on specific tool suites, refer to the child pages linked below.

## Architecture Overview

The command-line tools sit at the highest layer of the libimobiledevice architecture, wrapping service client functionality in user-accessible interfaces. 

```mermaid
graph TB
    subgraph tools["Command-Line Tools (tools/*.c)"]
        direction TB
        info["Device Info Tools<br/>(ideviceinfo, idevicepair, etc.)"]
        backup["Backup Tools<br/>(idevicebackup2)"]
        debug["Debugging Tools<br/>(idevicedebug, idevicedebugserverproxy)"]
        monitor["System Monitoring Tools<br/>(idevicesyslog, idevicebtlogger)"]
        mgmt["File & Device Mgmt Tools<br/>(afcclient, ideviceimagemounter, etc.)"]
    end
    
    subgraph clients["Core & Service Clients (src/*.c)"]
        lockdownd["lockdownd_client_t"]
        service_clients["Service-Specific Clients<br/>(afc, mobilebackup2, debugserver, etc.)"]
    end
    
    subgraph core["Core Layer"]
        idevice["idevice_t"]
    end
    
    info --> lockdownd
    backup --> lockdownd
    backup --> service_clients
    debug --> lockdownd
    debug --> service_clients
    monitor --> lockdownd
    monitor --> service_clients
    mgmt --> lockdownd
    mgmt --> service_clients
    
    lockdownd --> idevice
    service_clients --> idevice
    
    style lockdownd fill:#ffcccc
    style service_clients fill:#ffddcc
```

**Critical Pattern**: Every tool calls `lockdownd_client_new_with_handshake()` [tools/idevicediagnostics.c:225-225]() before starting any specific service. The lockdown client acts as the universal service broker that starts other specialized services via `lockdownd_start_service()`.

Sources: `[tools/Makefile.am]()`, `[tools/idevicediagnostics.c:220-230]()`, `[tools/idevice_id.c:120-140]()`

---

## 4.1. Device Information Tools

Device information tools query foundational attributes, manage pairings, and control basic power or operational modes directly through lockdown services or minimal relay interactions without requiring mounted developer disk images. This group includes `idevice_id`, `ideviceinfo`, `idevicediagnostics`, `idevicedate`, `ideviceenterrecovery`, `idevicename`, and `idevicepair`.

For details, see [Device Information Tools](#4.1).

Sources: `[tools/idevice_id.c:1-174]()`, `[tools/idevicedate.c:1-256]()`, `[tools/ideviceenterrecovery.c:1-139]()`, `[tools/idevicediagnostics.c:1-344]()`

---

## 4.2. Backup and Restore Tools

The backup and restore utilities (`idevicebackup` and `idevicebackup2`) manage full and incremental device backups, restores, encryption settings, and metadata synchronization. They coordinate multiple underlying services including `mobilebackup(2)`, AFC for file locking, and notification proxies for sync events.

For details, see [Backup and Restore Tools](#4.2).

Sources: `[include/libimobiledevice/mobilebackup.h]()`, `[include/libimobiledevice/mobilebackup2.h]()`, `[docs/Makefile.am:6-7]()`

---

## 4.3. Debugging Tools

Debugging utilities (`idevicedebug` and `idevicedebugserverproxy`) enable launching, terminating, and remotely debugging applications on iOS devices using the GDB Remote Serial Protocol wrapped around the device `debugserver` service.

For details, see [Debugging Tools](#4.3).

Sources: `[tools/idevicedebugserverproxy.c:1-375]()`, `[include/libimobiledevice/debugserver.h]()`, `[docs/Makefile.am:14]()`

---

## 4.4. System Monitoring Tools

System monitoring tools (`idevicesyslog` and `idevicebtlogger`) stream live diagnostic feeds from iOS devices. `idevicesyslog` automatically selects between legacy `syslog_relay` and modern `os_trace` services depending on the target iOS version, providing real-time filtering, triggers, and archiving capabilities.

For details, see [System Monitoring Tools](#4.4).

Sources: `[include/libimobiledevice/syslog_relay.h]()`, `[include/libimobiledevice/ostrace.h]()`, `[docs/Makefile.am:4-5]()`

---

## 4.5. File and Device Management Tools

File and device management utilities handle tasks such as mounting developer disk images (`ideviceimagemounter`), extracting crash reports (`idevicecrashreport`), managing provisioning profiles (`ideviceprovision`), capturing screenshots (`idevicescreenshot`), interactive file system manipulation (`afcclient`), controlling Developer Mode (`idevicedevmodectl`), setting simulated locations (`idevicesetlocation`), and observing device notifications (`idevicenotificationproxy`).

For details, see [File and Device Management Tools](#4.5).

Sources: `[tools/idevicescreenshot.c:1-242]()`, `[tools/ideviceimagemounter.c:1-742](), [docs/Makefile.am:8-22]()`

---

