<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/nvidia-retimer · page 3 D-Bus Services · fetched 2026-11-24 -->

# D-Bus Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [concurrent-update/dbus-service-retimer.c](concurrent-update/dbus-service-retimer.c)
- [nvidia-retimer-app/retimer_app.cpp](nvidia-retimer-app/retimer_app.cpp)
- [nvidia-retimer-app/retimer_app.hpp](nvidia-retimer-app/retimer_app.hpp)

</details>



## Purpose and Scope
This page provides an overview of the D-Bus-facing services within the `nvidia-retimer` codebase, specifically focusing on the firmware hash compute service and the retimer inventory and software mapping application. These services expose standard OpenBMC D-Bus interfaces to interact with retimer hardware, compute cryptographic digests of firmware images read from physical devices, map hardware topology to inventory objects, and assign software identifiers.

This is a parent page. For full technical details, refer to the child pages:
- [Firmware Hash Compute Service](#3.1)
- [nvidia-retimer-app](#3.2)

Sources: `concurrent-update/dbus-service-retimer.c:37-239`, `nvidia-retimer-app/retimer_app.hpp:19-139`

## Overview of D-Bus Architecture
The OpenBMC integration for NVIDIA HGX PCIe retimers relies on specialized D-Bus daemons that run on the BMC. These daemons facilitate firmware integrity verification and inventory property synchronization by communicating over system bus connections via `libsystemd` and `sdbusplus`.

```mermaid
graph TD
    subgraph "D-Bus Services"
        HashService["Firmware Hash Compute Service\ndbus-service-retimer.c"]
        RetimerApp["Retimer Application\nRetimerApp / retimer_app.cpp"]
    end

    subgraph "OpenBMC Infrastructure"
        ObjectMapper["Object Mapper\nxyz.openbmc_project.ObjectMapper"]
        LoggingService["Phosphor Logging / PropertiesChanged"]
    end

    HashService -->|Exposes| ComputeHash["method_computeHash()\nSHA384 Calculation"]
    RetimerApp -->|Uses| ObjectMapper
    RetimerApp -->|Listens| LoggingService
    RetimerApp -->|Updates| SKUProp["Asset.SKU Properties"]
    RetimerApp -->|Updates| SWProp["Software.Version.SoftwareId"]
```
Sources: `concurrent-update/dbus-service-retimer.c:211-239`, `nvidia-retimer-app/retimer_app.cpp:20-59`

## 3.1 Firmware Hash Compute Service
The Firmware Hash Compute Service (`concurrent-update/dbus-service-retimer.c`) provides an interface to compute cryptographic digests of firmware images read directly from the physical retimer hardware via an FPGA interface. It listens on D-Bus object paths prefixed with `/com/Nvidia/ComputeHash/HGX_FW_PCIeRetimer_` up to `MAX_RETIMERS` (8) `[concurrent-update/dbus-service-retimer.c:37-51]`.

Clients can invoke the `GetHash` method (`method_computeHash`), passing a `retimerId` parameter (`[concurrent-update/dbus-service-retimer.c:216-219]`). The service reads back the firmware image from the hardware via `readFWImagenComputeHash()`, copies it through a temporary file buffer, and computes an OpenSSL-backed SHA384 hash digest (`[concurrent-update/dbus-service-retimer.c:53-208]`).

For complete details on object paths, the hash compute algorithm, and the systemd unit configuration, see [Firmware Hash Compute Service](#3.1).

Sources: `concurrent-update/dbus-service-retimer.c:37-239`

## 3.2 nvidia-retimer-app
The `nvidia-retimer-app` daemon manages the dynamic mapping between low-level hardware identifiers and OpenBMC inventory or software objects. Implemented via the `RetimerApp` class (`nvidia-retimer-app/retimer_app.hpp`), it uses `sdbusplus` to interact with the OpenBMC `ObjectMapper`, query switch properties (`DeviceId` and `VendorId`), and derive composite `SKU` strings (`[nvidia-retimer-app/retimer_app.cpp:61-119]`).

Additionally, `RetimerApp::listenForGPUManagerEvents()` sets up D-Bus signal matches to listen for `PropertiesChanged` signals on retimer switch inventory items and `InterfacesAdded` signals under software inventory paths (`[nvidia-retimer-app/retimer_app.cpp:184-201]`). When events arrive, `switchObjectCallback()` updates asset SKU properties, and `softwareObjectCallback()` assigns the standard retimer software identifier (`retimerSoftwareId = "0x8000"`) (`[nvidia-retimer-app/retimer_app.hpp:36]`, `[nvidia-retimer-app/retimer_app.cpp:121-182]`).

```mermaid
graph TD
    subgraph "Code Entity Space - Event Handling"
        EventMatch["listenForGPUManagerEvents()\nretimer_app.cpp:184"] -->|Match PropertiesChanged| SwitchCB["switchObjectCallback()\nretimer_app.cpp:153"]
        EventMatch -->|Match InterfacesAdded| SWCB["softwareObjectCallback()\nretimer_app.cpp:121"]
        
        SwitchCB -->|Calls| GetSKU["getSKUId()\nretimer_app.cpp:81"]
        GetSKU -->|Queries DeviceId/VendorId| DBusProp["getDBusProperty()\nretimer_app.cpp:35"]
        
        SwitchCB -->|Sets SKU| SetProp1["setDBusProperty()\nretimer_app.cpp:48"]
        SWCB -->|Sets SoftwareId| SetProp2["setDBusProperty()\nretimer_app.cpp:48"]
    end
```
Sources: `nvidia-retimer-app/retimer_app.hpp:62-139`, `nvidia-retimer-app/retimer_app.cpp:20-201`

For complete details on startup synchronization, SKU derivation logic, and service unit integration, see [nvidia-retimer-app](#3.2).

Sources: `nvidia-retimer-app/retimer_app.hpp:62-139`, `nvidia-retimer-app/retimer_app.cpp:20-201`

---

