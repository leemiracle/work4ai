<!-- source: DeepWiki mcp.deepwiki.com · repo DerekSelander/mobdevim · page 4 Instruments / DTX Subsystem · fetched 2026-11-16 -->

# Instruments / DTX Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mobdevim/Instruments/instruments.m](mobdevim/Instruments/instruments.m)
- [mobdevim/process/ios_instruments_client.mm](mobdevim/process/ios_instruments_client.mm)
- [mobdevim/process/process.mm](mobdevim/process/process.mm)

</details>



## Purpose and Scope

The Instruments / DTX Subsystem in `mobdevim` provides the client-side infrastructure required to communicate with Apple's `com.apple.instruments.remoteserver` service running on target iOS devices. This subsystem enables high-level device management features such as querying running processes, terminating applications, launching remote tasks, and leveraging Instruments private framework classes. 

Because this is a parent page, this document provides a high-level overview of the subsystem's architecture. Deep technical specifications, implementation details, and serialization protocols are delegated to the child pages.

Sources: `mobdevim/process/process.mm:20-35`(), `mobdevim/process/ios_instruments_client.mm:113-137`()

---

## 4.1. DTX Protocol and Message Encoding

Communication with the remote instruments server relies on the Developer Tools Exchange (DTX) protocol. The client establishes a secure or raw service connection, sets up channels, and transmits serialized auxiliary parameters (`message_aux_t`) wrapped in DTX message headers. Depending on the target iOS version, `mobdevim` negotiates either a raw socket connection (`com.apple.instruments.remoteserver`) or an SSL-wrapped proxy connection (`com.apple.instruments.remoteserver.DVTSecureSocketProxy`).

```mermaid
title "DTX Client Connection and Message Serialization"
graph TD
    A["connect_to_instruments_server"] --> B["AMDeviceSecureStartService"]
    B -->|"Raw Service Fails"| C["AMDeviceSecureStartService DVTSecureSocketProxy"]
    C -->|"SSL Enabled"| D["ssl_enabled = true"]
    E["message_aux_t"] --> F["append_obj / append_int / append_long"]
    F --> G["get_bytes"]
    G --> H["Serialized bytevec_t Header & Payload"]
```
Sources: `mobdevim/process/process.mm:20-49`(), `mobdevim/process/ios_instruments_client.mm:26-78`()

For details, see [DTX Protocol and Message Encoding](#4.1).

---

## 4.2. Process Listing and Control (-p, -k)

Process management commands—specifically listing running processes (`-p`) and terminating targets (`-k`)—utilize the connection established with the instruments server to query device state or issue process control signals. When a user requests a kill operation by name rather than PID, `mobdevim` retrieves the process list, performs name-to-PID matching, and issues termination requests to the matched processes.

```mermaid
title "Process Listing and Termination Flow"
graph TD
    A["kill_process"] --> B["connect_to_instruments_server"]
    B --> C["Check kProcessKillPID Option"]
    C -->|"Is Name"| D["get_proclist_matching_name"]
    C -->|"Is PID"| E["kill serviceConnection"]
    D --> F["Iterate pids"]
    F --> E
    G["running_processes"] --> H["connect_to_instruments_server"]
    H --> I["print_proclist"]
```
Sources: `mobdevim/process/process.mm:51-80`(), `mobdevim/process/process.mm:82-138`()

For details, see [Process Listing and Control (-p, -k)](#4.2).

---

## 4.3. Instruments Plugin Interfaces

The `mobdevim` codebase incorporates definitions and declarations intended to interface with private DVT (Developer Tools) and Instruments frameworks. These interfaces support auxiliary tooling and plugin structures used when interacting with deeper debugging and profiling services on the device.

Sources: `mobdevim/Instruments/instruments.m:1-17`()

For details, see [Instruments Plugin Interfaces](#4.3).

---

