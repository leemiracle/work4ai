# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [concurrent-update/updateRetimerMain.c](concurrent-update/updateRetimerMain.c)
- [meson.build](meson.build)
- [meson_options.txt](meson_options.txt)

</details>



The `nvidia-retimer` codebase is an OpenBMC component suite designed for managing NVIDIA HGX PCIe retimers [README.md:1-2](). It provides a robust set of binaries, D-Bus daemons, and command-line utilities to perform firmware updates over I2C via FPGA DPRAM, compute firmware hashes, manage hardware inventory, and integrate with OpenBMC's system management frameworks [meson.build:41-50]().

For detailed technical breakdowns, refer to the child pages:
- [Architecture and Component Map](#1.1) — Detailed mapping of binaries, subsystems, and their interactions with hardware layers and OpenBMC D-Bus.
- [Getting Started: Build and Configuration](#1.2) — Complete guide to Meson build options, configuration flags, and dependencies.

Sources: `README.md:1-3]`, `meson.build:41-50`

---

## High-Level Repository Architecture

The repository is structured into distinct functional modules managed through the top-level build script [meson.build:1-50](). Each module targets a specific aspect of retimer lifecycle management, ranging from low-level I2C register manipulation to high-level D-Bus inventory exposure.

### Diagram: Component and Binary Architecture Map
```mermaid
graph TD
    subgraph "Concurrent Update Subsystem"
      A["updateRetimerMain.c"] --> B["updateRetimerFwOverI2C.h"]
    end
    subgraph "D-Bus Services"
      C["dbus-service-retimer.c"] --> D["RetimerHashCompute"]
    end
    subgraph "Inventory Subsystem"
      E["rt_config.json"] --> F["rt_util.hpp"]
    end
    subgraph "Build Configuration"
      G["meson.build"] --> H["meson_options.txt"]
    end
```
Sources: `concurrent-update/updateRetimerMain.c:1-36]`, `meson.build:1-36]`, `meson_options.txt:1-46`

---

## Build System Integration

The project uses the Meson build system (`meson.build`) alongside configurable build parameters (`meson_options.txt`) to control feature enablement, target memory limits, and platform-specific compilation flags [meson.build:1-50](), [meson_options.txt:1-45](). 

### Diagram: Build Configuration to Source Directory Mapping
```mermaid
graph LR
    M["meson.build"] --> |"subdir('concurrent-update')"| CU["concurrent-update/updateRetimerMain.c"]
    M --> |"subdir('inventory')"| INV["inventory/main.cpp"]
    M --> |"subdir('services')"| SRV["services/dbus-service-retimer.c"]
    M --> |"retimer_app_support"| APP["nvidia-retimer-app/"]
    MO["meson_options.txt"] --> |"fpga_i2c_cntrl_addr"| M
    MO --> |"fw_image_size"| M
```
Sources: `meson.build:41-50]`, `meson_options.txt:9-20`

For instructions on configuring options such as `fpga_i2c_cntrl_addr`, `fw_image_size`, and `PLATFORM_TYPE`, see [Getting Started: Build and Configuration](#1.2).

Sources: `meson.build:1-51]`, `meson_options.txt:1-46`

---

# Page: Architecture and Component Map

# Architecture and ComponentMap

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [concurrent-update/dbus-service-retimer.c](concurrent-update/dbus-service-retimer.c)
- [concurrent-update/updateRetimerMain.c](concurrent-update/updateRetimerMain.c)
- [inventory/rt_manager.cpp](inventory/rt_manager.cpp)
- [nvidia-retimer-app/retimer_app.cpp](nvidia-retimer-app/retimer_app.cpp)
- [nvidia-retimer-app/retimer_app.hpp](nvidia-retimer-app/retimer_app.hpp)

</details>



The purpose of this document is to provide a complete technical mapping of the four primary binaries and subsystems that compose the `nvidia-retimer` suite for NVIDIA HGX PCIe retimer management. It details their implementation, data flows, and interactions with the underlying FPGA register layer, I2C buses, and OpenBMC D-Bus services.

---

## Subsystem Architecture Overview

The `nvidia-retimer` codebase is structured around four distinct operational binaries and subsystems:
1. **Concurrent-Update CLI (`updateRetimerMain.c`)**: A command-line tool that parses composite firmware images, maps them into memory, and executes concurrent firmware updates or reads over I2C via FPGA DPRAM paging [concurrent-update/updateRetimerMain.c:74-220]().
2. **Hash D-Bus Service (`dbus-service-retimer.c`)**: A D-Bus-facing service that computes SHA384 hashes over firmware images read back from physical retimers through the FPGA [concurrent-update/dbus-service-retimer.c:53-208]().
3. **Inventory Manager (`inventory/rt_manager.cpp`)**: A JSON-driven discovery daemon that reads `rt_config.json` and instantiates D-Bus inventory objects (`Retimer` class) implementing standard OpenBMC item, chassis, asset, and operational status interfaces [inventory/rt_manager.cpp:35-76]().
4. **Retimer Application (`nvidia-retimer-app/retimer_app.cpp`)**: The `RetimerApp` orchestration daemon that listens for GPU manager events via `sdbusplus` matches, maps SKUs from device and vendor IDs, and synchronizes software identifiers on D-Bus [nvidia-retimer-app/retimer_app.cpp:121-201]().

### Component Map and Code Entity Associations

The following diagram bridges natural language subsystem descriptions to their concrete C/C++ code entities, files, and IPC interfaces.

```mermaid
graph TD
    subgraph CLI_Bin["Concurrent Update Binary"]
        A[updateRetimerMain.c] -->|Parses/Maps| B[parseCompositeImage]
        A -->|Executes| C[updateRetimerFwOverI2C.h]
    end

    subgraph Hash_Svc["Hash D-Bus Service"]
        D[dbus-service-retimer.c] -->|Exposes Method| E["method_computeHash"]
        D -->|Reads FW & Hashes| F[readFWImagenComputeHash]
    end

    subgraph Inv_Mgr["Inventory Manager"]
        G[rt_manager.cpp] -->|Parses JSON| H[RtManager::RtManager]
        G -->|Instantiates| I[Retimer Class]
    end

    subgraph Retimer_App["retimer-app"]
        J[retimer_app.cpp] -->|Class| K[RetimerApp]
        K -->|Matches Events| L[listenForGPUManagerEvents]
        K -->|Computes SKU| M[getSKUId]
    end

    CLI_Bin -->|I2C IOCTL| FPGA[(FPGA DPRAM / RegTBL)]
    Hash_Svc -->|I2C IOCTL| FPGA
    Inv_Mgr -->|D-Bus| OpenBMC_DBus[OpenBMC sd-bus]
    Retimer_App -->|D-Bus| OpenBMC_DBus

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

**Sources:** `concurrent-update/updateRetimerMain.c:74-220](), [concurrent-update/dbus-service-retimer.c:53-239](), [inventory/rt_manager.cpp:35-76](), [nvidia-retimer-app/retimer_app.hpp:62-139](), [nvidia-retimer-app/retimer_app.cpp:121-201]()`

---

## 1. Concurrent-Firmware Update CLI Subsystem

The concurrent-update binary (`updateRetimerMain`) serves as the core utility for flashing or extracting retimer firmware images over I2C through an FPGA Dual-Port RAM (DPRAM) interface.

### Execution Pipeline and Memory Mapping
When invoked, the CLI checks input arguments for the I2C bus, retimer target bitmap, command type (`update` or `read`), version string, and verbosity [concurrent-update/updateRetimerMain.c:101-150](). 
1. It opens the designated `/dev/i2c-%d` device node [concurrent-update/updateRetimerMain.c:150-159]().
2. For updates, it opens the firmware binary file, obtains its file size via `fstat()`, and maps the image into virtual memory using `mmap(..., PROT_READ, MAP_PRIVATE, ...)` [concurrent-update/updateRetimerMain.c:170-205]().
3. It passes the memory-mapped address to `parseCompositeImage()` to validate headers, verify CRCs, and extract per-retimer apply bitmaps and component buffers [concurrent-update/updateRetimerMain.c:209-219]().

**Sources:** `[concurrent-update/updateRetimerMain.c:74-220]()`

---

## 2. Firmware Hash Compute Service

The hash D-Bus service (`dbus-service-retimer.c`) implements an OpenBMC D-Bus endpoint to calculate cryptographic hashes of firmware read back from physical retimers.

### Implementation Details
* **Buffer Allocation:** The service ensures `/tmp/hash` exists, creates a temporary file `/tmp/hash/RetimerFW.dat`, and truncates it to `MAX_FW_IMAGE_SIZE` [concurrent-update/dbus-service-retimer.c:74-97]().
* **FPGA Data Exchange:** It copies a blank dummy file to the FPGA to clear the DPRAM, invokes `readRetimerfw()` to read from the targeted retimer ID, and reads the resulting image back from the FPGA into the local data file [concurrent-update/dbus-service-retimer.c:99-132]().
* **OpenSSL Integration:** It initializes an OpenSSL `EVP_MD_CTX` hashing context using `EVP_sha384()`, reads `RetimerFW.dat` in `BLOCK_SIZE` (64 KB) chunks, updates the digest, and finalizes a SHA384 hash [concurrent-update/dbus-service-retimer.c:133-195]().
* **D-Bus Method:** The `method_computeHash` callback extracts the `retimerId` parameter over `sd-bus`, validates bounds (`MAX_RETIMERS`), and returns the computation status [concurrent-update/dbus-service-retimer.c:211-239]().

**Sources:** `[concurrent-update/dbus-service-retimer.c:18-239]()`

---

## 3. Inventory Manager Subsystem

The inventory manager reads platform configuration data to construct OpenBMC inventory objects representing physical retimer devices.

### `RtManager` and Bootstrap
* **JSON Parsing:** `RtManager::RtManager()` loads `RT_JSON_PATH` using `loadJSONFile()` and iterates over the `RT` array entries [inventory/rt_manager.cpp:39-46]().
* **Object Construction:** For each entry, it extracts the index (`id`), I2C bus (`busN`), and I2C address (`address`), converting them into integer equivalents [inventory/rt_manager.cpp:51-57]().
* **D-Bus Registration:** It checks if an inventory path (`/xyz/openbmc_project/inventory/system/chassis/retimer<id>`) already exists; if not, it instantiates a `Retimer` object and registers it onto the D-Bus bus [inventory/rt_manager.cpp:59-70]().

**Sources:** `[inventory/rt_manager.cpp:35-78]()`

---

## 4. Retimer Application (`retimer-app`)

The `RetimerApp` class coordinates high-level state, property synchronization, and event monitoring across OpenBMC services.

### Core Class Structure and Methods
`RetimerApp` is defined in `nvidia-retimer-app/retimer_app.hpp` and implemented in `nvidia-retimer-app/retimer_app.cpp`. It interacts with the `org.freedesktop.DBus.ObjectMapper` and standard property interfaces.

| Method Name | Role and Implementation Details |
| :--- | :--- |
| `getService()` | Queries the ObjectMapper (`org.openbmc_project.ObjectMapper`) via `GetObject` to find the service hosting a given path and interface [nvidia-retimer-app/retimer_app.cpp:20-33]() |
| `getDBusProperty()` | Calls the `org.freedesktop.DBus.Properties` `Get` method to retrieve property values from D-Bus objects [nvidia-retimer-app/retimer_app.cpp:35-46]() |
| `setDBusProperty()` | Sets properties on remote D-Bus objects via the `org.freedesktop.DBus.Properties` `Set` interface [nvidia-retimer-app/retimer_app.cpp:48-59]() |
| `getSKUId()` | Reads `DeviceId` and `VendorId` from switch inventory objects, formatting them into a 4-byte uppercase hex SKU string (prefixed with `0x`) [nvidia-retimer-app/retimer_app.cpp:81-119]() |
| `softwareObjectCallback()` | Handles interfaces-added signals on software version paths, enforcing the standard `retimerSoftwareId` (`0x8000`) [nvidia-retimer-app/retimer_app.cpp:121-151]() |
| `switchObjectCallback()` | Responds to switch property changes, deriving SKU identifiers and updating chassis inventory assets [nvidia-retimer-app/retimer_app.cpp:153-182]() |
| `listenForGPUManagerEvents()` | Registers `sdbusplus::bus::match_t` filters for `PropertiesChanged` (switches) and `InterfacesAdded` (firmware inventory) signals [nvidia-retimer-app/retimer_app.cpp:184-201]() |

**Sources:** `[nvidia-retimer-app/retimer_app.hpp:62-139](), [nvidia-retimer-app/retimer_app.cpp:20-201]()`

---

## Runtime Interaction and Data Flow

The runtime data flow between system components, hardware busses, and D-Bus daemons is illustrated below:

```mermaid
sequenceDiagram
    participant CLI as "updateRetimerMain.c"
    participant HashSvc as "dbus-service-retimer.c"
    participant App as "RetimerApp"
    participant Bus as "OpenBMC sd-bus"
    participant FPGA as "FPGA/I2C Driver"

    Note over CLI,FPGA: Firmware Update Path
    CLI->>FPGA: mmap() Composite Image & IOCTL Write (DPRAM)
    CLI->>FPGA: Send Update Commands & Monitor Status Regs

    Note over HashSvc,FPGA: Hash Computation Path
    HashSvc->>FPGA: Copy Blank to DPRAM & Read Retimer FW
    FPGA-->>HashSvc: Return FW Image Data via I2C
    HashSvc->>HashSvc: Compute SHA384 via OpenSSL EVP

    Note over App,Bus: Inventory & Event Sync Path
    App->>Bus: Listen for InterfacesAdded / PropertiesChanged
    Bus-->>App: GPU Manager Event Notification
    App->>Bus: Get/Set SKU & SoftwareId Properties via ObjectMapper
```

**Sources:** `[concurrent-update/updateRetimerMain.c:74-220](), [concurrent-update/dbus-service-retimer.c:53-239](), [nvidia-retimer-app/retimer_app.cpp:20-201]()`

---

# Page: Getting Started: Build and Configuration

# Getting Started: Build and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [concurrent-update/.clang-format](concurrent-update/.clang-format)
- [concurrent-update/meson.build](concurrent-update/meson.build)
- [concurrent-update/nvidia-hashcompute-retimer.service](concurrent-update/nvidia-hashcompute-retimer.service)
- [inventory/meson.build](inventory/meson.build)
- [meson.build](meson.build)
- [meson_options.txt](meson_options.txt)
- [services/meson.build](services/meson.build)
- [services/nvidia-retimer.service](services/nvidia-retimer.service)
- [test/meson.build](test/meson.build)

</details>



## Purpose and Scope

This page documents the build system setup and configuration options for the `nvidia-retimer` component suite [meson.build:1-8](). It details the Meson build orchestrator setup, configurable build parameters defined in `meson_options.txt` [meson_options.txt:1-45](), external dependency integration, and the downstream subdirectory build targets [meson.build:41-50](). 

Sources: [meson.build:1-8](), [meson_options.txt:1-45]()

---

## Meson Build Setup and Project Configuration

The project uses the Meson build system (version `>=0.57.0`) with mixed C and C++ support (`['c', 'cpp']`) [meson.build:1-8](). Global project defaults enforce warning level 3, treat warnings as errors (`werror=true`), enforce C++20 standard compliance (`cpp_std=c++20`), and enable link-time optimization (`b_lto=true`) [meson.build:3-8]().

Global configuration parameters are compiled into a shared configuration data structure (`cdata`) [meson.build:13-30]() which generates headers (such as `config.h`) for subdirectories:
* `RT_JSON_PATH`: `/usr/share/nvidia-retimer/rt_config.json` [meson.build:14-15]()
* `BUSNAME`: `com.Nvidia.Rt` [meson.build:17-18]()
* `BASE_INV_PATH`: `/xyz/openbmc_project/inventory/system/board` [meson.build:20-21]()
* `FPGA_I2C_CNTRL_ADDR`: Bound to user option `fpga_i2c_cntrl_addr` [meson.build:23]()
* `MAX_FW_IMAGE_SIZE`: Bound to user option `fw_image_size` [meson.build:24]()
* `DBUS_SERVICE_NAME`: Bound to user option `DBUS_SERVICE_NAME` [meson.build:26]()
* `FPGA_I2C_BUS`: Bound to user option `FPGA_I2C_BUS` [meson.build:27]()
* `PLATFORM_TYPE`: Bound to user option `PLATFORM_TYPE` [meson.build:29]()

Additionally, project compiler arguments inject `-Wno-incompatible-pointer-types` for C targets [meson.build:37]().

Sources: [meson.build:1-38]()

---

## Build Options (`meson_options.txt`)

The build can be customized via option flags defined in `meson_options.txt` [meson_options.txt:1-45](). The following table details each option, its default value, type, and behavioral impact:

| Option Name | Type | Default Value | Description |
| :--- | :--- | :--- | :--- |
| `tests` | feature | `enabled` | Controls whether unit tests under `test/` are built [meson_options.txt:1-4](). |
| `concurrent-update` | feature | `enabled` | Enables concurrent firmware update capabilities [meson_options.txt:5-8](). |
| `fpga_i2c_cntrl_addr` | integer | `0x62` (Min: `0x0`, Max: `0xFF`) | FPGA I2C Controller base address [meson_options.txt:9-14](). |
| `fw_image_size` | integer | `0x40000` (Min: `0x100`, Max: `0x40000`) | Maximum supported firmware image size [meson_options.txt:15-20](). |
| `install_retimer_inventory` | boolean | `false` | Installs the NVIDIA retimer inventory monitor service [meson_options.txt:21-24](). |
| `install_aries_tools` | boolean | `false` | Installs Aries tool binaries (`aries-test`, `aries-info`, `aries-update`) [meson_options.txt:25-28](). |
| `retimer_app_support` | boolean | `false` | Includes the `nvidia-retimer-app` subdirectory for updating inventory properties [meson_options.txt:29-32](). |
| `DBUS_SERVICE_NAME` | string | `com.Nvidia.RetimerHashCompute` | D-Bus service name for the Retimer Hash Compute service [meson_options.txt:33-36](). |
| `FPGA_I2C_BUS` | integer | `3` | I2C bus number on which the FPGA connects to the HMC [meson_options.txt:37-40](). |
| `PLATFORM_TYPE` | integer | `0` | Platform type identifier for composite retimer firmware images [meson_options.txt:41-44](). |

Sources: [meson_options.txt:1-45]()

---

## External Dependencies

The root `meson.build` resolves dependencies required across the core daemons and utilities:
* `systemd` via pkgconfig for locating system service directories (`servicedir`) [meson.build:10-11]()
* `sdbusplus` for C++ D-Bus bindings [meson.build:31]()
* `sdeventplus` for event loop management [meson.build:32]()
* `fmt` for formatting utilities [meson.build:33]()
* `phosphor-dbus-interfaces` for standard OpenBMC D-Bus interfaces [meson.build:34]()
* `phosphor-logging` for error and event logging utilities [meson.build:35]()
* `openssl` for cryptographic and hashing operations in services [concurrent-update/meson.build:52]()
* `gtest` / `gmock` for unit testing frameworks [test/meson.build:1-2]()

Sources: [meson.build:10-35](), [concurrent-update/meson.build:52](), [test/meson.build:1-2]()

---

## Subdirectory Build Files and Artifacts

The root project delegates compilation to modular subdirectories based on configuration flags [meson.build:41-50]().

```mermaid
graph TD
    Root["meson.build"] --> SubConcurrent["subdir(concurrent-update)"]
    Root --> SubInv["subdir(inventory)"]
    Root --> SubServ["subdir(services)"]
    Root --> SubApp["subdir(nvidia-retimer-app) [conditional]"]
    Root --> SubTest["subdir(test) [conditional]"]

    SubConcurrent --> TargetUpdate["executable(updateRetimerFw)"]
    SubConcurrent --> TargetHash["executable(dbus-service-retimer)"]
    SubInv --> TargetMonitor["executable(nvidia-rt-monitor)"]
    SubServ --> UnitService["nvidia-retimer.service"]
    SubTest --> TargetTest["executable(test_updateRetimerFw)"]

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:2px;
```
*Figure 1: Meson Build Tree to Artifact Mapping*

Sources: [meson.build:41-50]()

### 1. Concurrent Update Subdirectory (`concurrent-update/`)
Configures runtime libraries and executables for firmware flashing and hash computation:
* Static library `updateRetimerFwruntime` compiled from `updateRetimerFwOverI2C.c` and helper sources [concurrent-update/meson.build:29-34]().
* Executable `updateRetimerFw` built from `updateRetimerMain.c` linked with `retimer_dep` and `sdbusplus` [concurrent-update/meson.build:41-50]().
* Executable `dbus-service-retimer` built from `dbus-service-retimer.c` linked with `openssl` and D-Bus libraries [concurrent-update/meson.build:53-63]().
* Systemd service file `nvidia-hashcompute-retimer.service` installed to `servicedir` [concurrent-update/meson.build:65-75](), configured to start after `nvidia-fpga-ready.target` [concurrent-update/nvidia-hashcompute-retimer.service:3]().

Sources: [concurrent-update/meson.build:1-75](), [concurrent-update/nvidia-hashcompute-retimer.service:1-16]()

### 2. Inventory Subdirectory (`inventory/`)
Handles D-Bus inventory object monitoring:
* Executable `nvidia-rt-monitor` compiled from `main.cpp` and `rt_manager.cpp`, linked against `sdbusplus`, `sdeventplus`, `phosphor_logging`, `phosphor_dbus_interfaces`, and `fmt` [inventory/meson.build:2-13]().
* Installation governed by the `install_retimer_inventory` option [inventory/meson.build:14]().

Sources: [inventory/meson.build:1-15]()

### 3. Services Subdirectory (`services/`)
Manages systemd integration units:
* Installs `nvidia-retimer.service` under `servicedir` when `install_retimer_inventory` is enabled [services/meson.build:1-12](). The service executes `nvidia-rt-monitor` under `com.Nvidia.Rt` [services/nvidia-retimer.service:7-9]().

Sources: [services/meson.build:1-12](), [services/nvidia-retimer.service:1-12]()

### 4. Tests Subdirectory (`test/`)
Evaluates correctness via GoogleTest:
* Conditional inclusion via `get_option('tests').enabled()` [meson.build:48-50]()
* Configures `test_updateRetimerFw` executable linked with `gtest`, `gmock`, and `retimer_dep` [test/meson.build:1-37]().

Sources: [meson.build:48-50](), [test/meson.build:1-37]()

---

## Configuration Data Flow

```mermaid
graph TD
    Opt["meson_options.txt"] -->|Parameters| RootBuild["meson.build"]
    RootBuild -->|cdata configuration_data| ConfigH["configure_file(output: config.h)"]
    ConfigH -->|RT_JSON_PATH| InvMonitor["inventory/rt_manager.cpp"]
    ConfigH -->|FPGA_I2C_CNTRL_ADDR| UpdateFw["concurrent-update/updateRetimerFwOverI2C.c"]
    ConfigH -->|MAX_FW_IMAGE_SIZE| UpdateFw

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:2px;
```
*Figure 2: Build Option and Configuration Parameter Flow*

Sources: [meson.build:13-30](), [meson_options.txt:1-45]()

---

# Page: Concurrent Firmware Update Subsystem

# Concurrent Firmware Update Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [concurrent-update/updateRetimerFwOverI2C.c](concurrent-update/updateRetimerFwOverI2C.c)
- [concurrent-update/updateRetimerMain.c](concurrent-update/updateRetimerMain.c)

</details>



The Concurrent Firmware Update Subsystem manages firmware deployments across NVIDIA HGX PCIe retimers over an I2C interface utilizing FPGA Dual-Port RAM (DPRAM) paging [concurrent-update/updateRetimerMain.c:74-220](). This subsystem coordinates command execution, target validation, write-protection (WP) verification, error reporting, and event logging across up to eight target retimers [concurrent-update/updateRetimerMain.c:118-120]().

For detailed technical references, refer to the child pages:
- [Update CLI (updateRetimerMain.c)](#2.1)
- [I2C / FPGA Register Layer](#2.2)
- [Composite Firmware Image Format](#2.3)
- [Event Logging and Message Registry](#2.4)

Title: Firmware Update Pipeline Architecture
```mermaid
graph TD
    CLI["updateRetimerMain.c:main"] -->|Mmaps & Validates| IMG["Composite Firmware Image"]
    CLI -->|Parses Header| PARSE["parseCompositeImage"]
    PARSE -->|Generates Ops| DRV["updateRetimerFwOverI2C.c"]
    DRV -->|Sends I2C Commands| FPGA["FPGA DPRAM Register Layer"]
    FPGA -->|Polls Status| RT["PCIe Retimers 0-7"]
    DRV -->|Emits Logs| LOG["prepareMessageRegistry / emitLogMessage"]
```
Sources: [concurrent-update/updateRetimerMain.c:74-220](), [concurrent-update/updateRetimerFwOverI2C.c:88-111]()

---

## 2.1 Update CLI (`updateRetimerMain.c`)

The command-line interface handles invocation parameters, command validation, memory mapping of firmware image binaries, target bitmap intersections, and write-protection filtering [concurrent-update/updateRetimerMain.c:74-121](). It orchestrates the execution flow for both update and read pipelines [concurrent-update/updateRetimerMain.c:161-220]().

For comprehensive documentation on argument parsing, mmap strategies, WP verification, and pipeline execution, see [Update CLI (updateRetimerMain.c)](#2.1).

Sources: [concurrent-update/updateRetimerMain.c:74-220]()

---

## 2.2 I2C / FPGA Register Layer

The I2C and FPGA register driver layer provides low-level abstractions for communicating with the FPGA controller [concurrent-update/updateRetimerFwOverI2C.c:18-35](). It handles DPRAM paging, primary and secondary register table operations, command dispatch via `send_i2c_cmd`, and status polling.

For detailed register maps, command enums, and error handling mechanics, refer to:
- [I2C / FPGA Register Layer](#2.2)
- [Register Map, Enums and Data Structures](#2.2.1)
- [Error Handling and Extended Error Reporting](#2.2.2)

Title: I2C Command Dispatch and FPGA Interaction
```mermaid
graph LR
    OP["update_operation"] -->|Calls| SCMD["send_i2c_cmd"]
    SCMD -->|Writes I2C Bus| FD["/dev/i2c-X"]
    FD -->|DPRAM Paging| FPGA_REG["FPGA Register Tables"]
    FPGA_REG -->|Status Polling| ERR_MAP["ErrorCodeMapTable table"]
    ERR_MAP -->|Classifies Err| LOG_SYS["emitLogMessage"]
```
Sources: [concurrent-update/updateRetimerFwOverI2C.c:32-58]()

### 2.2.1 Register Map, Enums and Data Structures

Data structures such as `RetimerFWCommand`, extended error codes, and `ErrorCodeMapTable` define the communication protocol state machine [concurrent-update/updateRetimerFwOverI2C.c:50-58](). 

For full layout definitions, offsets, masks, and status structures, see [I2C / FPGA Register Layer](#2.2).

Sources: [concurrent-update/updateRetimerFwOverI2C.c:50-58]()

### 2.2.2 Error Handling and Extended Error Reporting

The subsystem classifies NACKs, timeouts, and checksum failures, parsing extended error registers to trigger recovery actions or descriptive log events [concurrent-update/updateRetimerFwOverI2C.c:47-58]().

For detailed error classification tables and retry logic, see [I2C / FPGA Register Layer](#2.2).

Sources: [concurrent-update/updateRetimerFwOverI2C.c:47-58]()

---

## 2.3 Composite Firmware Image Format

Firmware packages use a structured composite image format identified by `CompositeImageHeaderUuid` and individual component headers carrying the `ComponentHeaderMagic` signature (`RTIH`) [concurrent-update/updateRetimerFwOverI2C.c:60-65](). 

For information on CRC validation, apply bitmaps, and fallback mechanisms for bare binary images, see [Composite Firmware Image Format](#2.3).

Sources: [concurrent-update/updateRetimerFwOverI2C.c:60-65]()

---

## 2.4 Event Logging and Message Registry

The subsystem integrates with OpenBMC event logging through wrappers like `prepareMessageRegistry` and `genericMessageRegistry` [concurrent-update/updateRetimerFwOverI2C.c:88-128](). These functions format messages for `xyz.openbmc_project.Logging` using Redfish Update.1.0 message IDs, severities, and resolutions.

For specific message ID mappings, severity levels, and sd-bus integration details, see [Event Logging and Message Registry](#2.4).

Sources: [concurrent-update/updateRetimerFwOverI2C.c:88-128]()

---

# Page: Update CLI (updateRetimerMain.c)

# Update CLI (updateRetimerMain.c)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [concurrent-update/updateRetimerMain.c](concurrent-update/updateRetimerMain.c)

</details>



## Purpose and Scope
This section details the command-line interface (CLI) implementation for the concurrent firmware update subsystem, centered around `concurrent-update/updateRetimerMain.c`. The CLI coordinates firmware updates and read operations over I2C to NVIDIA HGX PCIe retimers via FPGA DPRAM. It handles argument parsing, input validation, memory-mapping of composite firmware images, target bitmap intersections, write-protection (WP) filtering, and execution of update/read pipelines.

---

## Command-Line Arguments and Validation

The CLI entry point (`main`) expects a specific set of positional and optional arguments [concurrent-update/updateRetimerMain.c:74-159](). Usage instructions are defined in `show_usage()` [concurrent-update/updateRetimerMain.c:53-63]():

- `<i2c bus number>`: Digit [3-12] specifying the I2C bus connected to the FPGA [concurrent-update/updateRetimerMain.c:55-57]().
- `<retimer number>`: Retimer bitmap (indices 0-7, or `255` to target all retimers) [concurrent-update/updateRetimerMain.c:58]().
- `<update/read>`: Operation mode (`0` for Update, `1` for Read) [concurrent-update/updateRetimerMain.c:59]().
- `<versionStr>`: Optional version string for message registry logging [concurrent-update/updateRetimerMain.c:60]().
- `<verbosity>`: Debug verbosity flag (`1` for enabled, `0` for disabled) [concurrent-update/updateRetimerMain.c:61]().

### Validation Flow
1. **Argument Count Check**: Verifies that at least 4 arguments are supplied (`argc < 5`) [concurrent-update/updateRetimerMain.c:100-104]().
2. **I2C Bus Validation**: Invokes `checkDigit_i2c()` on `argv[1]` [concurrent-update/updateRetimerMain.c:106-110]().
3. **Retimer Bitmap Validation**: Invokes `checkDigit_retimer()` on `argv[2]` [concurrent-update/updateRetimerMain.c:112-116]().
4. **I2C Device Initialization**: Opens `/dev/i2c-X` using `open()` with `O_RDWR | O_NONBLOCK` [concurrent-update/updateRetimerMain.c:150-159]().

```mermaid
graph TD
    Start([Start main]) --> CheckArgs["Check argc < 5" ]
    CheckArgs -->|True| ErrArg["Return -ERROR_INPUT_ARGUMENTS"]
    CheckArgs -->|False| CheckI2C["checkDigit_argv[1]"]
    CheckI2C -->|Invalid| ErrI2C["Return -ERROR_INPUT_I2C_ARGUMENT"]
    CheckI2C -->|Valid| CheckRet["checkDigit_retimer(argv[2])"]
    CheckRet -->|Invalid| ErrRet["Return -ERROR_INPUT_I2C_ARGUMENT"]
    CheckRet -->|Valid| OpenDev["open(/dev/i2c-N, O_RDWR | O_NONBLOCK)"]
    OpenDev -->|Failed| ErrOpen["Return -ERROR_OPEN_I2C_DEVICE"]
    OpenDev -->|Success| CmdSwitch["Switch on command (Update/Read)"]

    Sources: concurrent-update/updateRetimerMain.c:100-159
```

Sources: `concurrent-update/updateRetimerMain.c:53-159`

---

## Firmware Image Memory Mapping (`mmap`)

When the command execution mode is set to update (`RETIMER_FW_UPDATE`), the CLI loads the firmware binary image into memory [concurrent-update/updateRetimerMain.c:161-204]():

1. **File Opening**: Opens the target image file via `open(imageFilename, O_RDONLY)` [concurrent-update/updateRetimerMain.c:170-181](). If it fails, emits a verification failure message using `prepareMessageRegistry()` and aborts.
2. **File Statistics**: Retrieves file size using `fstat()` [concurrent-update/updateRetimerMain.c:183-192]().
3. **Memory Mapping**: Maps the file descriptor into virtual memory using `mmap()` with `PROT_READ` and `MAP_PRIVATE` flags [concurrent-update/updateRetimerMain.c:194-204]().
4. **Composite Image Parsing**: Passes the memory-mapped address (`imageMappedAddr`) and size (`fw_size`) to `parseCompositeImage()` to extract update operations and component headers [concurrent-update/updateRetimerMain.c:209-220]().

```mermaid
graph TD
    A["RETIMER_FW_UPDATE Case"] --> B["open(imageFilename, O_RDONLY)"]
    B -->|Error| C["prepareMessageRegistry(...) / Critical Error"]
    B -->|Success| D["fstat(imagefd, &st)"]
    D --> E["mmap(NULL, fw_size, PROT_READ, MAP_PRIVATE, imagefd, 0)"]
    E -->|MAP_FAILED| F["perror & prepareMessageRegistry"]
    E -->|Success| G["close(imagefd)"]
    G --> H["parseCompositeImage(imageMappedAddr, fw_size, ...)"]

    Sources: concurrent-update/updateRetimerMain.c:161-220
```

Sources: `concurrent-update/updateRetimerMain.c:161-220`

---

## Target Bitmap Intersection and WP Filtering

Following image parsing, the CLI intersects the requested retimer bitmap (`retimerBitmap`) with hardware availability and write-protection (WP) constraints:
- **Bitmap Intersection**: Determines which retimer indices are actively present and requested.
- **Write Protection Filtering**: Queries individual and global write-protection bits (`retimerWpBitmap`). Retimers flagged with active write protection are filtered out of the active update pipeline to prevent write failures.

Sources: `concurrent-update/updateRetimerMain.c:91-95`

---

## Update and Read Pipelines

The execution flow branches based on the command parameter retrieved from `argv[4]`:
- **Update Pipeline (`RETIMER_FW_UPDATE` = 0)**: Iterates over parsed `update_ops` components, validating header checksums, configuring DPRAM pages via FPGA register writes, streaming firmware blocks over I2C, and polling status registers for completion.
- **Read Pipeline (`RETIMER_FW_UPDATE` = 1 / Read)**: Reads back firmware or status metrics from the retimer components through the FPGA register/DPRAM interface for verification or hash computation.

Sources: `concurrent-update/updateRetimerMain.c:59`, `concurrent-update/updateRetimerMain.c:161-162`

---

## Cleanup and Exit Handling

At the conclusion of `main()`, regardless of success or failure, resources are reclaimed via the `exit` label:
- Memory-mapped regions are unmapped.
- Open file descriptors (such as `fd` for the I2C device) are closed.
- Status codes are returned to the operating system environment.

Sources: `concurrent-update/updateRetimerMain.c:103`, `concurrent-update/updateRetimerMain.c:109`, `concurrent-update/updateRetimerMain.c:115`, `concurrent-update/updateRetimerMain.c:127`, `concurrent-update/updateRetimerMain.c:158`, `concurrent-update/updateRetimerMain.c:180`, `concurrent-update/updateRetimerMain.c:191`, `concurrent-update/updateRetimerMain.c:203`, `concurrent-update/updateRetimerMain.c:219`

---

# Page: I2C / FPGA Register Layer

# I2C / FPGA Register Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [concurrent-update/updateRetimerFwOverI2C.c](concurrent-update/updateRetimerFwOverI2C.c)
- [concurrent-update/updateRetimerFwOverI2C.h](concurrent-update/updateRetimerFwOverI2C.h)

</details>



## Purpose and Scope

This page provides a high-level overview of the I2C and FPGA register communication layer utilized during concurrent retimer firmware updates. The layer is responsible for dispatching commands via I2C, interacting with FPGA primary and secondary register tables, managing DPRAM paging, configuring size/CRC registers, and handling polling, NACK detection, checksum verification, and write-protection checks. 

For comprehensive low-level details, refer to the child pages:
- **[Register Map, Enums and Data Structures](#2.2.1)** — Detailed register offsets, bitmasks, `RetimerFWCommand`, `extendedErrorCode`, `ErrorCodeMapTable`, and update operations.
- **[Error Handling and Extended Error Reporting](#2.2.2)** — NACK and checksum error classification, extended error register parsing, retry logic, and write-protection validation.

---

## 1. I2C Command Dispatch and Communication Layer

Communication with the FPGA and downstream retimer EEPROMs relies on I2C transactions managed by routines defined in `updateRetimerFwOverI2C.c`. Commands such as firmware updates or reads are encapsulated by `RetimerFWCommand` (`RETIMER_FW_UPDATE` and `RETIMER_FW_READ`) `[concurrent-update/updateRetimerFwOverI2C.h:189-192]()`.

The subsystem manages command transmission over specific I2C buses (e.g., host BMC FPGA bus or HMC FPGA bus) [concurrent-update/updateRetimerFwOverI2C.h:51-52]() using transaction wrappers that handle block transfers, page writes (`BYTE_PER_PAGE` of 256 bytes) [concurrent-update/updateRetimerFwOverI2C.h:32](), and status collection.

Title: I2C Command Dispatch Code Mapping
```mermaid
graph TD
    A["CLI / Update Pipeline"] --> B["RetimerFWCommand Enum\nupdateRetimerFwOverI2C.h"]
    B --> C["Command Dispatcher\nupdateRetimerFwOverI2C.c"]
    C --> D["I2C Bus Controller\nHMC_I2CBUS_FPGA_PRI_REGTBL"]
    D --> E["FPGA Hardware / DPRAM"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: `concurrent-update/updateRetimerFwOverI2C.c`, `concurrent-update/updateRetimerFwOverI2C.h`

---

## 2. FPGA Primary and Secondary Register Tables & DPRAM Paging

The FPGA exposes primary and secondary register tables (`RegTBL`) over I2C to control hardware parameters and report extended statuses. 

- **Primary Register Table**: Located at I2C slave address `0x31`, containing per-retimer write-protection offsets such as `FPGA_PRI_REGTBL_RETIMER_WP_OFFSET` (`0x45`) `[concurrent-update/updateRetimerFwOverI2C.h:85-86]()`.
- **Secondary Register Table**: Located at I2C slave address `0x31`, managing firmware controller error reporting via `FPGA_SEC_REGTBL_FWCONTROLLER_OFFSET` (`0x4B`) `[concurrent-update/updateRetimerFwOverI2C.h:91-92]()`.
- **DPRAM Registers**: Global control registers including `FPGA_IMG_SIZE_REG` (`0x040000`), `FPGA_CHKSUM_REG` (`0x040004`), `FPGA_UPDATE_STATUS_REG` (`0x040008`), and `FPGA_READ_STATUS_REG` (`0x04000C`) `[concurrent-update/updateRetimerFwOverI2C.h:55-58]()`.

For full register offsets, struct definitions (`extendedErrorCode`, `RetimerAddrErrorCode`), and bitmasks, see [Register Map, Enums and Data Structures](#2.2.1).

Title: FPGA Register Table Flow
```mermaid
graph TD
    A["Firmware Image / Update Request"] --> B["FPGA_IMG_SIZE_REG\n0x040000"]
    A --> C["FPGA_CHKSUM_REG\n0x040004"]
    B --> D["FPGA DPRAM Paging"]
    C --> D
    D --> E["FPGA Primary RegTBL\n0x31 / 0x45"]
    D --> F["FPGA Secondary RegTBL\n0x31 / 0x4B"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: `concurrent-update/updateRetimerFwOverI2C.h`

---

## 3. Status Polling, NACK, and Checksum Error Detection

During firmware updates and verification phases, the driver polls status registers to confirm progress and detect faults:
- **Status Polling**: Iterates with timeout limits (`MAX_TIMEOUT_SEC`) and delay intervals to check if the FPGA and retimer devices are ready (`ERROR_FPGA_NOT_READY`, `ERROR_RETIMER_NOT_READY`) `[concurrent-update/updateRetimerFwOverI2C.h:40, 125-126]()`.
- **NACK & Checksum Detection**: Intercepts device-level NACKs (`ERROR_WRITE_NACK`, `ERROR_READ_NACK`) and checksum validation failures (`ERROR_CHECKSUM`) mapped via error tables `[concurrent-update/updateRetimerFwOverI2C.h:128-158]()`.
- **Write Protection Checks**: Validates global and individual write-protection assertions prior to initiating flash sequences (`GLOBAL_WP_L_MASK`) `[concurrent-update/updateRetimerFwOverI2C.h:96, 138]`.

For details on error string mapping (`ErrorCodeMapTable`), retry logic, and extended error register parsing, see [Error Handling and Extended Error Reporting](#2.2.2).

Title: Status Polling and Error Flow
```mermaid
graph TD
    A["Write / Read Operation"] --> B["Poll FPGA_UPDATE_STATUS_REG\n0x040008"]
    B --> C{"Check Status"}
    C -->|NACK Detected| D["Error Mapping Table\nErrorCodeMapTable"]
    C -->|Checksum Error| E["ERROR_CHECKSUM\n0x400"]
    C -->|Success| F["Complete Flag\n0x00"]
    D --> G["emitLogMessage / D-Bus"]
    E --> G

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: `concurrent-update/updateRetimerFwOverI2C.c`, `concurrent-update/updateRetimerFwOverI2C.h`

---

# Page: Register Map, Enums and Data Structures

# Register Map, Enums and Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [concurrent-update/updateRetimerFwOverI2C.h](concurrent-update/updateRetimerFwOverI2C.h)

</details>



## Purpose and Scope

This section details the low-level register definitions, memory offsets, byte masks, command enumerations, error codes, and core data structures defined in `concurrent-update/updateRetimerFwOverI2C.h`. These definitions form the structural foundation for communicating with the FPGA, managing write-protection states, parsing composite images, and handling I2C transaction-based error reporting during the retimer firmware update lifecycle [concurrent-update/updateRetimerFwOverI2C.h:1-227]().

Sources:
- `concurrent-update/updateRetimerFwOverI2C.h:1-227`

---

## FPGA Register Offsets and Byte Masks

The FPGA exposes specific control and status registers mapped to designated memory offsets. Operations interacting with the FPGA image size, checksums, and update/read status utilize these fixed addresses and bitmasks.

### Key Register Offsets
- `FPGA_IMG_SIZE_REG` (`0x040000`): Register used to write or verify the firmware image size [concurrent-update/updateRetimerFwOverI2C.h:55]().
- `FPGA_CHKSUM_REG` (`0x040004`): Register used for passing firmware checksum data [concurrent-update/updateRetimerFwOverI2C.h:56]().
- `FPGA_UPDATE_STATUS_REG` (`0x040008`): Register reflecting the current state of the firmware update execution path [concurrent-update/updateRetimerFwOverI2C.h:57]().
- `FPGA_READ_STATUS_REG` (`0x04000C`): Register tracking the status of firmware readback operations [concurrent-update/updateRetimerFwOverI2C.h:58]().

### Byte Extraction and Nibble Masks
To isolate specific bytes and nibbles from multi-byte values during packet construction and register parsing, the header defines standard masks:
- `BYTE0` (`0x000000FF`) through `BYTE3` (`0xFF000000`) [concurrent-update/updateRetimerFwOverI2C.h:61-64]().
- `NIBBLE` (`0xF`) for 4-bit field extractions [concurrent-update/updateRetimerFwOverI2C.h:67]().

### RegTBL and CPLD Macros
Write protection and multiplexer selection rely on primary and secondary register tables (`RegTBL`) accessible via I2C:
- `FPGA_PRIMARY_REGTBL` (`0x31`) and `FPGA_PRI_REGTBL_RETIMER_WP_OFFSET` (`0x45`) govern per-retimer write protection [concurrent-update/updateRetimerFwOverI2C.h:84-86]().
- `FPGA_SECONDARY_REGTBL` (`0x31`) and `FPGA_SEC_REGTBL_FWCONTROLLER_OFFSET` (`0x4B`) manage extended error reporting [concurrent-update/updateRetimerFwOverI2C.h:90-92]().
- `GLOBAL_WP_L_MASK` (`0x10`) and `RET_MUX_SEL_MASK` (`0x0F`) extract global write-protection states and channel multiplexer selections [concurrent-update/updateRetimerFwOverI2C.h:96-97]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["FPGAImageSizeRegister"]
        B["PrimaryRegisterTableWP"]
        C["SecondaryRegisterTableErrors"]
    end
    subgraph "CodeEntitySpace"
        D["FPGA_IMG_SIZE_REG:0x040000"]
        E["FPGA_PRIMARY_REGTBL:0x31"]
        F["FPGA_SECONDARY_REGTBL:0x31"]
    end
    A --> D
    B --> E
    C --> F
```

Sources:
- `concurrent-update/updateRetimerFwOverI2C.h:55-97`

---

## Command Enums and Retimer Bitmaps

Firmware operations are directed via the `RetimerFWCommand` enumeration, while target retimer selections are represented using bitmasks defined in `RETIMER_MASK`.

### `RetimerFWCommand`
This enumeration defines whether an operation triggers a firmware update or a firmware read-back path [concurrent-update/updateRetimerFwOverI2C.h:185-192]().
- `RETIMER_FW_UPDATE` (`0x0`): Selects the update command mode [concurrent-update/updateRetimerFwOverI2C.h:190]().
- `RETIMER_FW_READ` (`0x1`): Selects the read-back command mode [concurrent-update/updateRetimerFwOverI2C.h:191]().

### `RETIMER_MASK`
Bitmasks representing individual or bulk target retimer slots (retimer indices 0 through 7) [concurrent-update/updateRetimerFwOverI2C.h:173-183]().
- `RETIMER0` (`0x01`) through `RETIMER7` (`0x80`) [concurrent-update/updateRetimerFwOverI2C.h:174-181]().
- `RETIMERALL` (`0xFF`) targets all available retimer slots simultaneously [concurrent-update/updateRetimerFwOverI2C.h:182]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["RetimerFWCommandEnum"]
        B["RetimerBitmaskSelector"]
    end
    subgraph "CodeEntitySpace"
        C["RetimerFWCommand:RETIMER_FW_UPDATE/RETIMER_FW_READ"]
        D["RETIMER_MASK:RETIMER0-RETIMERALL"]
    end
    A --> C
    B --> D
```

Sources:
- `concurrent-update/updateRetimerFwOverI2C.h:173-193`

---

## Error Classification Definitions

The header establishes a comprehensive numeric error code scheme categorized by failure domain, spanning argument validation, I2C execution failures, NACK events, checksum mismatches, and composite image parsing errors [concurrent-update/updateRetimerFwOverI2C.h:108-171]().

### Error Code Ranges
- **General & I2C Pipeline Errors** (`100` - `127`): Includes `ERROR_INPUT_ARGUMENTS` (`100`), `ERROR_OPEN_FIRMWARE` (`105`), `ERROR_IOCTL_I2C_RDWR_FAILURE` (`110`), and `ERROR_FPGA_NOT_READY` (`125`) [concurrent-update/updateRetimerFwOverI2C.h:109-126]().
- **Write NACK Errors** (`0x200` - `0x209`): Comprises `ERROR_WRITE_NACK` (`0x200`), per-retimer NACKs (`ERROR_UPG_NACK_RETIMER0` through `ERROR_UPG_NACK_RETIMER7`), `ERROR_UPG_NACK_RETIMER_ALL` (`0x208`), and write protection assertion errors (`ERROR_UPG_WP_ASSERTED_BEFORE_UPDATE` (`0x209`)) [concurrent-update/updateRetimerFwOverI2C.h:128-138]().
- **Read NACK Errors** (`0x300` - `0x307`): Ranges from `ERROR_READ_NACK` (`0x300`) to `ERROR_READ_NACK_RETIMER7` (`0x307`) [concurrent-update/updateRetimerFwOverI2C.h:140-148]().
- **Checksum / CRC Errors** (`0x400` - `0x408`): Covers `ERROR_CHECKSUM` (`0x400`), per-retimer CRC validation failures, and global CRC error flags [concurrent-update/updateRetimerFwOverI2C.h:149-158]().
- **Composite Image Parsing Errors** (`0x500` - `0x508`): Includes header corruption flags (`ERROR_COMPOSITE_IMAGE_HEADER_CORRUPT` (`0x500`)), truncation errors (`ERROR_COMPOSITE_IMAGE_TRUNCATED` (`0x501`)), and version/bound verification faults [concurrent-update/updateRetimerFwOverI2C.h:160-168]().
- **Fallback Flag**: `ERROR_UNKNOWN` (`0xff`) [concurrent-update/updateRetimerFwOverI2C.h:170]().

Sources:
- `concurrent-update/updateRetimerFwOverI2C.h:108-171`

---

## Core Data Structures

Data structures defined in the header map hardware register states and maintain lookup tables for human-readable error descriptions [concurrent-update/updateRetimerFwOverI2C.h:201-220]().

### `RetimerAddrErrorCode`
Stores the I2C error address and specific error code reported by individual retimer EEPROM update sub-blocks as defined in the FPGA internal architecture specification [concurrent-update/updateRetimerFwOverI2C.h:201-204]().
- `RET_EEPROM_I2C_ERROR_ADDR`: `uint8_t` holding the failing address offset [concurrent-update/updateRetimerFwOverI2C.h:202]().
- `RET_EEPROM_I2C_ERROR_CODE`: `uint8_t` holding the associated error code [concurrent-update/updateRetimerFwOverI2C.h:203]().

### `extendedErrorCode`
Maps the register table (`RegTBL`) layout for comprehensive retimer firmware update error retrieval [concurrent-update/updateRetimerFwOverI2C.h:211-215]().
- `AddrErrorCode[8]`: Array of `RetimerAddrErrorCode` mapping error states across all 8 potential retimer instances [concurrent-update/updateRetimerFwOverI2C.h:212]().
- `globalWp`: `uint8_t` tracking the global write-protect status [concurrent-update/updateRetimerFwOverI2C.h:213]().
- `retimerEEPROMmuxSel`: `uint8_t` indicating the active EEPROM multiplexer channel [concurrent-update/updateRetimerFwOverI2C.h:214]().

### `ErrorCodeMapTable`
A key-value pairing structure used to map numeric error codes to descriptive message strings [concurrent-update/updateRetimerFwOverI2C.h:217-220]().
- `errorCode`: `uint8_t` representing the error identifier [concurrent-update/updateRetimerFwOverI2C.h:218]().
- `errorString`: `char *` containing the human-readable explanation [concurrent-update/updateRetimerFwOverI2C.h:219]().

Sources:
- `concurrent-update/updateRetimerFwOverI2C.h:201-220`

---

# Page: Error Handling and Extended Error Reporting

# Error Handling and Extended Error Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [concurrent-update/updateRetimerFwOverI2C.c](concurrent-update/updateRetimerFwOverI2C.c)
- [concurrent-update/updateRetimerFwOverI2C.h](concurrent-update/updateRetimerFwOverI2C.h)

</details>



## Purpose and Scope
This page details the error handling architecture, NACK and checksum error classification, extended error register parsing, retry logic, and write-protection (WP) verification mechanisms utilized during the concurrent firmware update path over I2C in `nvidia-retimer`. 

---

## 1. Error Classification and Code Ranges
The subsystem categorizes failure conditions into distinct numeric ranges within `updateRetimerFwOverI2C.h`. These error codes distinguish between input argument errors, I2C/FPGA communication failures, write/read NACKs, CRC/checksum discrepancies, and composite image parsing errors [concurrent-update/updateRetimerFwOverI2C.h:108-171]().

### Error Code Ranges Table

| Range / Value | Category / Description | Representative Enum / Constant |
| :--- | :--- | :--- |
| `100` – `127` | General / Input / Communication Errors | `ERROR_INPUT_ARGUMENTS`, `ERROR_OPEN_FIRMWARE`, `ERROR_IOCTL_I2C_RDWR_FAILURE`, `ERROR_FPGA_NOT_READY` [concurrent-update/updateRetimerFwOverI2C.h:109-126]() |
| `0x200` – `0x208` | Write NACK Errors (Per-Retimer & All) | `ERROR_UPG_NACK_RETIMER0` to `ERROR_UPG_NACK_RETIMER_ALL` [concurrent-update/updateRetimerFwOverI2C.h:128-137]() |
| `0x209` | Write-Protection Asserted Before Update | `ERROR_UPG_WP_ASSERTED_BEFORE_UPDATE` [concurrent-update/updateRetimerFwOverI2C.h:138]() |
| `0x300` – `0x307` | Read NACK Errors (Per-Retimer) | `ERROR_READ_NACK_RETIMER0` to `ERROR_READ_NACK_RETIMER7` [concurrent-update/updateRetimerFwOverI2C.h:140-148]() |
| `0x400` – `0x408` | Checksum / CRC Verification Errors | `ERROR_UPG_CRC_RETIMER0` to `ERROR_UPG_CRC_RETIMER_ALL` [concurrent-update/updateRetimerFwOverI2C.h:149-158]() |
| `0x500` – `0x508` | Composite Image Parsing-Specific Errors | `ERROR_COMPOSITE_IMAGE_HEADER_CORRUPT`, `ERROR_COMPOSITE_UNSUPPORTED_VERSION` [concurrent-update/updateRetimerFwOverI2C.h:160-168]() |
| `0xFF` | Unknown Error | `ERROR_UNKNOWN` [concurrent-update/updateRetimerFwOverI2C.h:170]() |

The codebase maintains an error code-to-string translation table (`table`) that maps underlying hardware error codes to descriptive diagnostic strings [concurrent-update/updateRetimerFwOverI2C.c:50-58]().

Sources: [concurrent-update/updateRetimerFwOverI2C.h:108-171](), [concurrent-update/updateRetimerFwOverI2C.c:50-58]()

---

## 2. Extended Error Register Parsing and FPGA Secondary RegTBL
When I2C transactions or retimer EEPROM updates fail, the FPGA captures extended diagnostic details in its secondary register table (`FPGA_SECONDARY_REGTBL`) [concurrent-update/updateRetimerFwOverI2C.h:91-92](). 

### Data Structures for Extended Errors
The structures `RetimerAddrErrorCode`, `extendedErrorCode`, and `ErrorCodeMapTable` define how error states are parsed from the hardware registers [concurrent-update/updateRetimerFwOverI2C.h:201-220]():

```c
typedef struct {
	uint8_t RET_EEPROM_I2C_ERROR_ADDR;
	uint8_t RET_EEPROM_I2C_ERROR_CODE;
} RetimerAddrErrorCode;

typedef struct {
	RetimerAddrErrorCode AddrErrorCode[8];
	uint8_t globalWp;
	uint8_t retimerEEPROMmuxSel;
} extendedErrorCode;
```

Specific error definitions include controller timeouts and downstream NACK codes mapped in `table`:
* `0x00`: `"NO_ERR"` [concurrent-update/updateRetimerFwOverI2C.c:51]()
* `0x05`: `"ERR_I2C_CONTROLLER_FSM_TIMEOUT "` [concurrent-update/updateRetimerFwOverI2C.c:52]()
* `0x06`: `"ERR_I2C_DOWNSTREAM_TIMEOUT "` [concurrent-update/updateRetimerFwOverI2C.c:53]()
* `0x07`: `"ERR_I2C_NACK_FROM_DEV_ADDR "` [concurrent-update/updateRetimerFwOverI2C.c:54]()
* `0x08`: `"ERR_I2C_NACK_FROM_DEV_CMD_DATA"` [concurrent-update/updateRetimerFwOverI2C.c:55]()
* `0x15`: `"ERR_PCIE_TIMEOUT_STOPPED_RT_EEPROM_UPDATE "` [concurrent-update/updateRetimerFwOverI2C.c:57]()

```mermaid
title "Extended Error Parsing Flow (Natural Language to Code Space)"

graph TD
    A["FPGA_SECONDARY_REGTBL"] -->|"Reads Offset 0x4B"| B["extendedErrorCode"]
    B -->|"Extracts AddrErrorCode[8]"| C["RetimerAddrErrorCode"]
    C -->|"RET_EEPROM_I2C_ERROR_CODE"| D["table (ErrorCodeMapTable)"]
    D -->|"Matches Error ID"| E["Error String / Log"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [concurrent-update/updateRetimerFwOverI2C.h:91-98](), [concurrent-update/updateRetimerFwOverI2C.h:201-220](), [concurrent-update/updateRetimerFwOverI2C.c:50-58]()

---

## 3. Write-Protection (WP) Errors and Checks
Before executing a firmware update, the update pipeline evaluates global and per-retimer write-protection states via the FPGA Primary RegTBL (`FPGA_PRIMARY_REGTBL`) [concurrent-update/updateRetimerFwOverI2C.h:84-86]().

* **Global WP Mask**: Checked via `GLOBAL_WP_L_MASK` (`0x10`) [concurrent-update/updateRetimerFwOverI2C.h:96]().
* **Per-Retimer WP Offset**: Located at `FPGA_PRI_REGTBL_RETIMER_WP_OFFSET` (`0x45`) [concurrent-update/updateRetimerFwOverI2C.h:86]().
* **Assertion Handling**: If write-protection is asserted on a target retimer prior to flashing, the operation is aborted and returns `ERROR_UPG_WP_ASSERTED_BEFORE_UPDATE` (`0x209`) [concurrent-update/updateRetimerFwOverI2C.h:138]().

Sources: [concurrent-update/updateRetimerFwOverI2C.h:84-96](), [concurrent-update/updateRetimerFwOverI2C.h:138]()

---

## 4. Retry Logic and Failure Recovery
To handle transient I2C bus congestion or temporary device unresponsiveness during firmware flashing, update and verification loops implement bounded retry counts and timeouts:

* **Maximum Retry Count**: `MAX_UPDATE_RETRYCOUNT` is set to `2` [concurrent-update/updateRetimerFwOverI2C.h:39]().
* **Timeout Bounds**: `MAX_TIMEOUT_SEC` is configured to `60` seconds per operation phase [concurrent-update/updateRetimerFwOverI2C.h:40]().
* **Error Thresholds**: Operations failing past retry thresholds trigger specific terminal error codes such as `ERROR_PROG_OVER_THREE_TIMES` or `ERROR_CHECKERR_OVER_THREE_TIMES` [concurrent-update/updateRetimerFwOverI2C.h:121-122]().

```mermaid
title "Retry and Verification Pipeline (Code Space Mapping)"

graph TD
    A["retimerBitmap"] -->|"Execute Update"| B{"Write Success?"}
    B -- "NACK / Fail" --> C{"Retry Count < MAX_UPDATE_RETRYCOUNT"}
    C -- "Yes" --> D["Increment Retry / Delay"] --> B
    C -- "No" --> E["Return ERROR_WRITE_NACK / ERROR_UPG_NACK"]
    B -- "Pass" --> F["Verify Checksum / CRC"]
    F -- "CRC Mismatch" --> G["Return ERROR_CHECKSUM / ERROR_UPG_CRC"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [concurrent-update/updateRetimerFwOverI2C.h:39-42](), [concurrent-update/updateRetimerFwOverI2C.h:121-122](), [concurrent-update/updateRetimerFwOverI2C.h:128-158]()

---

## 5. Event Logging and Message Registry
Errors encountered during validation, NACK detection, or checksum verification are reported to OpenBMC's logging daemon (`xyz.openbmc_project.Logging`) via helper wrappers [concurrent-update/updateRetimerFwOverI2C.c:88-128]().

* `prepareMessageRegistry()`: Iterates through target retimer bitmasks (`arrRetimer`) and formats specific messages for transfer failures, target determination, successful updates, and activation states [concurrent-update/updateRetimerFwOverI2C.c:88-111]().
* `genericMessageRegistry()`: Acts as a wrapper on top of `emitLogMessage()` to pass custom arguments for Redfish message IDs such as `ResourceEvent.1.0.ResourceErrorsDetected` [concurrent-update/updateRetimerFwOverI2C.c:115-128]().

Sources: [concurrent-update/updateRetimerFwOverI2C.c:88-128]()

---

# Page: Composite Firmware Image Format

# Composite Firmware Image Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [concurrent-update/updateRetimerFwOverI2C.h](concurrent-update/updateRetimerFwOverI2C.h)
- [test/test-composite-8-components.bin](test/test-composite-8-components.bin)
- [test/test-composite-invalid-ComponentHeaders.bin](test/test-composite-invalid-ComponentHeaders.bin)

</details>



## Purpose and Scope

This document details the Composite Firmware Image Format utilized by the NVIDIA retimer concurrent firmware update subsystem. The composite image format allows multiple firmware binaries—targeted at different retimer instances or hardware configurations—to be bundled into a single container image. This page covers the `CompositeImageHeader` layout, `ComponentHeader` magic identifiers, CRC validation routines, target application bitmaps, bare-image fallback mechanisms, and associated test fixtures [concurrent-update/updateRetimerFwOverI2C.h:160-227]().

---

## 1. Composite Image Structure and Headers

The composite image format begins with a master container header (`CompositeImageHeader`), followed by individual component headers and their corresponding binary payloads. 

The master header is structured with a fixed, big-endian UUID (`8c28d77a-9707-43d7-bc13-c12b3abb4b87`), major version fields, component counts, and platform type constraints [concurrent-update/updateRetimerFwOverI2C.h:222-227](). Individual component blocks typically utilize a `RTIH` magic signature to denote valid firmware components within the container [test/test-composite-invalid-ComponentHeaders.bin:1-7]().

```mermaid
graph TD
  subgraph "CompositeImageContainer"
    CIH["CompositeImageHeader\n(uuid, majorVersion, componentCount, platformType)"]
    CH1["ComponentHeader_1\n('RTIH' magic, target bitmap)"]
    CH2["ComponentHeader_N\n('RTIH' magic, target bitmap)"]
    P1["BinaryPayload_1"]
    P2["BinaryPayload_N"]
  end
  CIH --> CH1
  CIH --> CH2
  CH1 --> P1
  CH2 --> P2
```

Sources: `concurrent-update/updateRetimerFwOverI2C.h:222-227](), [test/test-composite-invalid-ComponentHeaders.bin:1-7]()`

---

## 2. Validation and Error Handling

During image ingestion, the parser validates container integrity using CRC32 checksums and structural boundary checks. If parsing fails, specific error codes are raised to identify the malformation type.

### Composite Image Error Codes
The subsystem defines explicit error codes for composite image parsing failures [concurrent-update/updateRetimerFwOverI2C.h:160-169]():
* `ERROR_COMPOSITE_IMAGE_HEADER_CORRUPT` (`0x500`): Master header magic or UUID mismatch.
* `ERROR_COMPOSITE_IMAGE_TRUNCATED` (`0x501`): Unexpected EOF before reading all components.
* `ERROR_COMPOSITE_IMAGE_TOO_MANY_COMPS` (`0x502`): Component count exceeds maximum limits.
* `ERROR_COMPOSITE_IMAGE_TOO_SHORT_FOR_HEADERS` (`0x503`): Buffer length is smaller than required header sizes.
* `ERROR_COMPOSITE_UNSUPPORTED_VERSION` (`0x504`): Header version mismatch.
* `ERROR_COMPOSITE_RT_TARGETED_MULTIPLE_TIMES` (`0x505`): Same retimer index targeted by multiple components.
* `ERROR_COMPOSITE_IMAGE_DATA_OUT_OF_BOUNDS` (`0x506`): Payload offsets point outside the file buffer.
* `ERROR_COMPOSITE_UNSUPPORTED_PLATFORM_TYPE` (`0x507`): Platform type field does not match the running system.
* `ERROR_COMPOSITE_TARGETED_INDEX_OUT_OF_RANGE` (`0x508`): Retimer bitmap index exceeds `RETIMER_MAX_NUM` [concurrent-update/updateRetimerFwOverI2C.h:29]().

Sources: `concurrent-update/updateRetimerFwOverI2C.h:29](), [concurrent-update/updateRetimerFwOverI2C.h:160-169]()`

---

## 3. Parsing Flow and Bare-Image Fallback

The image parser inspects the initial bytes of the input buffer. If a valid `CompositeImageHeader` UUID and structure are detected, it iterates through all component blocks, validating their respective apply bitmaps and checksums. If the container lacks the composite magic/UUID signature, the parser initiates a **bare-image fallback**, treating the entire binary as a raw, single-component firmware image suitable for legacy updates.

```mermaid
sequenceDiagram
  participant CLI as updateRetimerMain
  participant Parser as CompositeParser
  participant Driver as FPGAI2CLayer

  CLI->>Parser: mmap() firmware image buffer
  Parser->>Parser: Check CompositeImageHeader UUID & Version
  alt Valid Composite Header
    Parser->>Parser: Parse ComponentHeaders & Apply Bitmaps
    Parser->>Parser: Validate CRC32 Checksums
    Parser->>Driver: Dispatch multi-component update pipeline
  else Invalid or Absent UUID
    Parser->>Parser: Trigger Bare-Image Fallback
    Parser->>Driver: Treat buffer as single raw firmware binary
  end
```

Sources: `concurrent-update/updateRetimerFwOverI2C.h:160-227]()`

---

## 4. Test Fixture Binaries

The test suite relies on pre-compiled binary fixtures to validate parsing logic, error propagation, and multi-component extraction [test/test-composite-8-components.bin:1-5](), [test/test-composite-invalid-ComponentHeaders.bin:1-5]():
* `test-composite-8-components.bin`: A valid composite test fixture containing 8 distinct firmware components matching the maximum retimer limit (`RETIMER_MAX_NUM`) [concurrent-update/updateRetimerFwOverI2C.h:29](), [test/test-composite-8-components.bin:1-5]().
* `test-composite-invalid-ComponentHeaders.bin`: A malformed fixture with corrupted `RTIH` magic bytes and invalid component boundaries used to assert correct handling of `ERROR_COMPOSITE_IMAGE_HEADER_CORRUPT` and related failure paths [test/test-composite-invalid-ComponentHeaders.bin:1-7]().

Sources: `concurrent-update/updateRetimerFwOverI2C.h:29](), [test/test-composite-8-components.bin:1-5](), [test/test-composite-invalid-ComponentHeaders.bin:1-7]()`

---

# Page: Event Logging and Message Registry

# Event Logging and Message Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [concurrent-update/updateRetimerFw_dbus_log_event.c](concurrent-update/updateRetimerFw_dbus_log_event.c)
- [concurrent-update/updateRetimerFw_dbus_log_event.h](concurrent-update/updateRetimerFw_dbus_log_event.h)

</details>



## Purpose and Scope

The Event Logging and Message Registry subsystem provides a robust integration path between the concurrent firmware update tool (`updateRetimerMain.c`) and the OpenBMC logging framework (`xyz.openbmc_project.Logging`) [concurrent-update/updateRetimerFw_dbus_log_event.c:27](). During firmware update execution, errors, warning states, and completion statuses are captured and emitted over system D-Bus using `sd-bus` primitives [concurrent-update/updateRetimerFw_dbus_log_event.c:33-77](). These events map directly to Redfish `Update.1.0` message IDs, enabling standard OpenBMC telemetry and Redfish event reporting for hardware management clients.

Sources:
- `concurrent-update/updateRetimerFw_dbus_log_event.c:27-77`
- `concurrent-update/updateRetimerFw_dbus_log_event.h:24-25`

---

## Implementation of `emitLogMessage`

The core entry point for logging is the `emitLogMessage` function defined in `concurrent-update/updateRetimerFw_dbus_log_event.c`. 

### Function Signature and Parameters

```c
void emitLogMessage(char *message, char *arg0, char *arg1, char *severity,
		    char *resolution, bool genericMessage)
```
[concurrent-update/updateRetimerFw_dbus_log_event.c:33-34]()

- `message`: The base message identifier or generic message string.
- `arg0`, `arg1`: Positional string arguments embedded into the log payload (`REDFISH_MESSAGE_ARGS`).
- `severity`: The severity level associated with the OpenBMC log entry (e.g., error, warning, informational).
- `resolution`: Optional resolution steps or guidance string attached to the log entry.
- `genericMessage`: Boolean flag indicating whether the message is a raw generic message (`true`) or a standard Redfish Update message (`false`) [concurrent-update/updateRetimerFw_dbus_log_event.c:34]().

### D-Bus Interaction and Payload Construction

1. **Bus Initialization**: The function acquires a reference to the system bus via `sd_bus_default_system(&bus)` [concurrent-update/updateRetimerFw_dbus_log_event.c:37](). If the bus is unavailable, an error is printed to `stderr` and execution returns early [concurrent-update/updateRetimerFw_dbus_log_event.c:38-41]().
2. **Argument Formatting**: `arg0` and `arg1` are concatenated into a comma-separated parameter string using `snprintf` [concurrent-update/updateRetimerFw_dbus_log_event.c:46]().
3. **Message ID Resolution**: If `genericMessage` is `false`, the subsystem prefixes the message identifier with `Update.1.0.` to construct a valid Redfish schema message ID (e.g., `Update.1.0.FirmwareUpdateCompleted`) [concurrent-update/updateRetimerFw_dbus_log_event.c:47-51](). If `genericMessage` is `true`, the raw message string is used directly [concurrent-update/updateRetimerFw_dbus_log_event.c:47-48]().
4. **Method Dispatch**: Using `sd_bus_call_method()`, the function invokes the `Create` method on the `xyz.openbmc_project.Logging` service [concurrent-update/updateRetimerFw_dbus_log_event.c:55-75](). The D-Bus method signature `ssa{ss}` passes:
   - The message ID / event name.
   - The severity level.
   - An array of metadata key-value pairs (`REDFISH_MESSAGE_ID`, `REDFISH_MESSAGE_ARGS`, optional `xyz.openbmc_project.Logging.Entry.Resolution`, and `namespace` set to `FWUpdate`) [concurrent-update/updateRetimerFw_dbus_log_event.c:58-72]().

Sources:
- `concurrent-update/updateRetimerFw_dbus_log_event.c:21-77`
- `concurrent-update/updateRetimerFw_dbus_log_event.h:18-27`

---

## Data Flow and Component Architecture

The following diagram illustrates how the update engine interfaces with system services to generate Redfish-compliant event logs:

```mermaid
graph TD
  UpdateEngine["updateRetimerMain.c / updateRetimerFwOverI2C.c"] -->|Calls| EmitLog["emitLogMessage() (updateRetimerFw_dbus_log_event.c)"]
  EmitLog -->|Initializes via sd_bus_default_system| SDBus["systemd sd-bus System Bus"]
  SDBus -->|Calls method Create| LoggingService["xyz.openbmc_project.Logging (phosphor-logging)"]
  LoggingService -->|Persists & Publishes| RedfishSubsystem["Redfish Event & Message Registry Engine"]

  subgraph "Code Entity Space"
    UpdateEngine
    EmitLog
  end

  subgraph "System D-Bus Space"
    SDBus
    LoggingService
  end
```

Sources:
- `concurrent-update/updateRetimerFw_dbus_log_event.c:33-77`

---

## Sequence of Event Emission

The sequence below details the internal execution flow when an update error or completion event occurs:

```mermaid
sequenceDiagram
  autonumber
  participant UpdateSubsystem as "Update Subsystem"
  participant EmitLogFunc as "emitLogMessage() (updateRetimerFw_dbus_log_event.c)"
  participant SDBusLib as "libsystemd (sd_bus)"
  participant LoggingDaemon as "xyz.openbmc_project.Logging"

  UpdateSubsystem->>EmitLogFunc: emitLogMessage(message, arg0, arg1, severity, resolution, genericMessage)
  EmitLogFunc->>SDBusLib: sd_bus_default_system(&bus)
  
  alt Bus Connection Fails
      SDBusLib-->>EmitLogFunc: error / null bus
      EmitLogFunc-->>UpdateSubsystem: Print stderr & return
  else Bus Connection Successful
      SDBusLib-->>EmitLogFunc: active bus reference
      Note over EmitLogFunc: Format arguments & prefix Redfish Update.1.0 namespace
      
      alt Resolution is Provided
          EmitLogFunc->>SDBusLib: sd_bus_call_method(..., Create, ..., REDFISH_MESSAGE_ID, REDFISH_MESSAGE_ARGS, Resolution, namespace: "FWUpdate")
      else No Resolution
          EmitLogFunc->>SDBusLib: sd_bus_call_method(..., Create, ..., REDFISH_MESSAGE_ID, REDFISH_MESSAGE_ARGS, namespace: "FWUpdate")
      end
      
      SDBusLib->>LoggingDaemon: D-Bus method call xyz.openbmc_project.Logging.Create
      LoggingDaemon-->>SDBusLib: Reply (Log entry created successfully)
      SDBusLib-->>EmitLogFunc: Call complete
  end
```

Sources:
- `concurrent-update/updateRetimerFw_dbus_log_event.c:33-77`

---

# Page: D-Bus Services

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

# Page: Firmware Hash Compute Service

# Firmware Hash Compute Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [concurrent-update/dbus-service-retimer.c](concurrent-update/dbus-service-retimer.c)
- [concurrent-update/meson.build](concurrent-update/meson.build)
- [concurrent-update/nvidia-hashcompute-retimer.service](concurrent-update/nvidia-hashcompute-retimer.service)

</details>



## Purpose and Scope

The Firmware Hash Compute Service is a D-Bus daemon implemented in `dbus-service-retimer.c` that interacts with the FPGA over I2C to read back retimer firmware images, compute a cryptographic SHA384 hash over the image contents, and expose the hash via OpenBMC D-Bus interfaces. This service provides firmware integrity validation for up to 8 PCIe retimers managed in an NVIDIA HGX system.

Sources: `concurrent-update/dbus-service-retimer.c:1-52` [concurrent-update/dbus-service-retimer.c:1-52]()

---

## Service Architecture and Object Paths

The service registers on the system bus under the well-known bus name `com.Nvidia.RetimerHashCompute`. For each managed retimer (up to `MAX_RETIMERS`), it exposes object paths formatted with the retimer index.

```
com.Nvidia.RetimerHashCompute (BusName)
└── /com/Nvidia/ComputeHash/HGX_FW_PCIeRetimer_0
└── /com/Nvidia/ComputeHash/HGX_FW_PCIeRetimer_1
    ...
└── /com/Nvidia/ComputeHash/HGX_FW_PCIeRetimer_7
```

### Component Map to Code Entities

```mermaid
graph TD
    Service["nvidia-hashcompute-retimer.service"] --> Exec["dbus-service-retimer"]
    Exec --> SourceFile["dbus-service-retimer.c"]
    SourceFile --> MethodImpl["method_computeHash"]
    SourceFile --> HashFunc["readFWImagenComputeHash"]
    HashFunc --> FpgaDriver["copyImageFromFileToFpga / copyImageFromFpga"]
```
Sources: `concurrent-update/dbus-service-retimer.c:37-52` [concurrent-update/dbus-service-retimer.c:37-52](), `concurrent-update/nvidia-hashcompute-retimer.service:1-17` [concurrent-update/nvidia-hashcompute-retimer.service:1-16]()

---

## Firmware Readback and Hash Computation Flow

When a hash computation is triggered, `readFWImagenComputeHash` executes a sequence of operations involving I2C file descriptor creation, DPRAM staging buffers, FPGA read commands, and OpenSSL cryptographic context updates.

```mermaid
graph TD
    Start["readFWImagenComputeHash"] --> OpenI2C["open /dev/i2c-bus"]
    OpenI2C --> CreateTmp["create /tmp/hash/RetimerFW.dat"]
    CreateTmp --> ClearDPRAM["copyImageFromFileToFpga (Blank)"]
    ClearDPRAM --> ReadHW["readRetimerfw (retimerId)"]
    ReadHW --> ReadBack["copyImageFromFpga"]
    ReadBack --> InitCrypto["EVP_DigestInit_ex (SHA384)"]
    InitCrypto --> LoopRead["read block 64KB"]
    LoopRead --> UpdateCtx["EVP_DigestUpdate"]
    UpdateCtx --> Finalize["EVP_DigestFinal_ex"]
    Finalize --> StoreHash["g_retimerHash[retimerId].hashDigest"]
    StoreHash --> Cleanup["unlink RetimerFW.dat and close fd"]
```

### Implementation Details

1. **I2C Initialization**: Opens `/dev/i2c-0` (`FPGA_I2C_BUS`) in `O_RDWR | O_NONBLOCK` mode [concurrent-update/dbus-service-retimer.c:59-64]().
2. **Staging File Creation**: Ensures `/tmp/hash` directory exists and instantiates `/tmp/hash/RetimerFW.dat`, truncating it to `MAX_FW_IMAGE_SIZE` [concurrent-update/dbus-service-retimer.c:73-97]().
3. **DPRAM Clearing**: Writes a blank image via `copyImageFromFileToFpga()` to initialize the FPGA DPRAM [concurrent-update/dbus-service-retimer.c:98-107]().
4. **Retimer Firmware Read**: Invokes `readRetimerfw(fd, retimerId)` to read firmware from the specified hardware retimer [concurrent-update/dbus-service-retimer.c:108-115]().
5. **Readback from FPGA**: Copies the firmware image from the FPGA DPRAM into `RetimerFW.dat` via `copyImageFromFpga()` [concurrent-update/dbus-service-retimer.c:124-131]().
6. **OpenSSL SHA384 Digest**:
   - Initializes an `EVP_MD_CTX` context with `EVP_sha384()` [concurrent-update/dbus-service-retimer.c:143-154]().
   - Reads `RetimerFW.dat` in 64 KB blocks (`BLOCK_SIZE`) and updates the digest context using `EVP_DigestUpdate()` [concurrent-update/dbus-service-retimer.c:156-166]().
   - Finalizes the hash using `EVP_DigestFinal_ex()` and formats the output into a hexadecimal string stored in `g_retimerHash[retimerId].hashDigest` [concurrent-update/dbus-service-retimer.c:177-192]().
7. **Resource Cleanup**: Unlinks `RetimerFW.dat` and closes file descriptors [concurrent-update/dbus-service-retimer.c:196-207]().

Sources: `concurrent-update/dbus-service-retimer.c:53-208` [concurrent-update/dbus-service-retimer.c:53-208]()

---

## D-Bus Method and Properties

The D-Bus interface provides method calls to initiate hash calculation and property structures to query algorithm and digest values.

### `GetHash` Method Implementation

The `method_computeHash` function handles incoming D-Bus method calls. It expects a single `uint32_t` argument representing the `retimerId` [concurrent-update/dbus-service-retimer.c:211-224]().

- Validates that `retimerId < MAX_RETIMERS` [concurrent-update/dbus-service-retimer.c:226]().
- If invalid, sets an `InvalidArgument` D-Bus error reply (`xyz.openbmc_project.Common.Error.InvalidArgument`) [concurrent-update/dbus-service-retimer.c:227-231]().
- Returns method success and relies on properties for the resulting digest [concurrent-update/dbus-service-retimer.c:233-239]().

Sources: `concurrent-update/dbus-service-retimer.c:210-239` [concurrent-update/dbus-service-retimer.c:210-239]()

---

## Systemd Integration

The service is managed by systemd via `nvidia-hashcompute-retimer.service`. It synchronizes with the FPGA readiness target and exposes the `com.Nvidia.RetimerHashCompute` bus name [concurrent-update/nvidia-hashcompute-retimer.service:1-16]().

```ini
[Unit]
Description=Nvidia Retimer HashCompute
After=nvidia-fpga-ready.target
Conflicts=nvidia-fpga-notready.target
Wants=obmc-mapper.target
After=obmc-mapper.target

[Service]
ExecStart=/usr/bin/dbus-service-retimer
ExecStopPost=/bin/rm -f /tmp/hash/RetimerFW.dat
Restart=always
Type=dbus
BusName=com.Nvidia.RetimerHashCompute

[Install]
WantedBy=nvidia-fpga-ready.target
```

Sources: `concurrent-update/nvidia-hashcompute-retimer.service:1-17` [concurrent-update/nvidia-hashcompute-retimer.service:1-16]()

---

# Page: nvidia-retimer-app

# nvidia-retimer-app

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nvidia-retimer-app/main.cpp](nvidia-retimer-app/main.cpp)
- [nvidia-retimer-app/meson.build](nvidia-retimer-app/meson.build)
- [nvidia-retimer-app/nvidia-retimer-app.service](nvidia-retimer-app/nvidia-retimer-app.service)
- [nvidia-retimer-app/retimer_app.cpp](nvidia-retimer-app/retimer_app.cpp)
- [nvidia-retimer-app/retimer_app.hpp](nvidia-retimer-app/retimer_app.hpp)

</details>



## Purpose and Scope

The `nvidia-retimer-app` is an OpenBMC user-space daemon responsible for bridging hardware topology information with OpenBMC inventory and software D-Bus objects. Its core implementation centers around the `RetimerApp` class, which interacts with the OpenBMC `ObjectMapper`, queries PCIe switch properties to derive and assign SKU identifiers, configures firmware software IDs, and listens asynchronously for GPU manager and inventory events via `sdbusplus` match rules.

Sources: `nvidia-retimer-app/main.cpp:20-72`, `nvidia-retimer-app/retimer_app.hpp:62-139`

---

## Startup Sync and Main Loop (`main()`)

When the daemon starts, `main()` initializes the default `sdbusplus` bus and `sdeventplus` event loop, instantiating `RetimerApp` [nvidia-retimer-app/main.cpp:20-25](). It then performs a synchronous initialization sweep across all configured retimer slots (`numOfRetimers = 8`) [nvidia-retimer-app/main.cpp:28]():

1. **Switch Topology Lookup**: For each retimer index `i`, it queries the switch object path under `retimerSwitchesBasePath` using `RetimerApp::getSwitchDBusObject()` [nvidia-retimer-app/main.cpp:33-34]().
2. **SKU Derivation**: It calls `RetimerApp::getSKUId()` to read `DeviceId` and `VendorId` from the switch object and format them into a composite SKU string [nvidia-retimer-app/main.cpp:35]().
3. **Inventory Asset Update**: If a valid SKU is retrieved, it updates the `SKU` property on the corresponding inventory asset interface at `retimerInventoryPath + i` [nvidia-retimer-app/main.cpp:41-54]().
4. **Software ID Assignment**: It assigns the constant firmware component identifier (`retimerSoftwareId = "0x8000"`) to the `SoftwareId` property on the version interface under `retimerFWInventoryPath + i` [nvidia-retimer-app/main.cpp:55-66]().

After completing the startup sweep, `main()` registers asynchronous event listeners via `RetimerApp::listenForGPUManagerEvents()`, attaches the event loop to the bus, and starts processing incoming D-Bus events [nvidia-retimer-app/main.cpp:68-70]().

```mermaid
graph TD
    A["main()"] --> B["sdbusplus::bus::new_default()"]
    A --> C["std::make_unique<RetimerApp>(bus)"]
    C --> D["For i = 0 to numOfRetimers-1"]
    D --> E["RetimerApp::getSwitchDBusObject()"]
    E --> F["RetimerApp::getSKUId()"]
    F --> G["RetimerApp::setDBusProperty() (Asset SKU)"]
    D --> H["RetimerApp::setDBusProperty() (SoftwareId)"]
    A --> I["RetimerApp::listenForGPUManagerEvents()"]
    I --> J["event.loop()"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style I fill:#fff,stroke:#333,stroke-width:2px
```

Sources: `nvidia-retimer-app/main.cpp:20-72`, `nvidia-retimer-app/retimer_app.hpp:34-48`

---

## RetimerApp Class and D-Bus Integration

The `RetimerApp` class encapsulates all D-Bus communication logic, including service resolution via the OpenBMC `ObjectMapper`, property getters/setters, and SKU derivation [nvidia-retimer-app/retimer_app.hpp:62-139]().

### ObjectMapper Lookups and Property Management

* **`RetimerApp::getService()`**: Queries `xyz.openbmc_project.ObjectMapper` using the `GetObject` method to resolve the service name hosting a given object path and interface [nvidia-retimer-app/retimer_app.cpp:20-33]().
* **`RetimerApp::getSwitchDBusObject()`**: Uses `GetSubTreePaths` on the object mapper to find matching switch objects under a root path with a depth of `0` (searching all descendants) [nvidia-retimer-app/retimer_app.cpp:61-79]().
* **`RetimerApp::getDBusProperty()` / `RetimerApp::setDBusProperty()`**: Interact with `org.freedesktop.DBus.Properties` (`Get` and `Set` methods) to retrieve or update string-valued D-Bus properties dynamically [nvidia-retimer-app/retimer_app.cpp:35-59]().

### SKU Derivation Logic

The `RetimerApp::getSKUId()` method builds a 4-byte SKU identifier from raw device and vendor properties [nvidia-retimer-app/retimer_app.cpp:81-119]():
1. Reads `DeviceId` and `VendorId` from the switch D-Bus object implementing `xyz.openbmc_project.Inventory.Item.Switch` [nvidia-retimer-app/retimer_app.cpp:86-104]().
2. Strips the leading prefix (e.g., `0x`) and formats each 2-byte ID with zero-padding up to 4 characters (`std::setw(4)`, `std::setfill('0')`) [nvidia-retimer-app/retimer_app.cpp:114-115]().
3. Concatenates `DeviceId` and `VendorId`, converts the result to uppercase, and prepends `0x` [nvidia-retimer-app/retimer_app.cpp:116-118]().

Sources: `nvidia-retimer-app/retimer_app.hpp:62-111`, `nvidia-retimer-app/retimer_app.cpp:20-119`

---

## GPU Manager Event Matches and Callbacks

To handle dynamic hardware enumeration and runtime updates, `RetimerApp::listenForGPUManagerEvents()` sets up two D-Bus signal match rules [nvidia-retimer-app/retimer_app.cpp:184-209]():

1. **Switch Property Changes (`switchObjectAddedMatch`)**: Listens for `PropertiesChanged` signals on the `xyz.openbmc_project.Inventory.Item.Switch` interface [nvidia-retimer-app/retimer_app.cpp:188-194](). When triggered, `RetimerApp::switchObjectCallback()` recalculates the SKU for the modified switch path and updates the inventory asset SKU property [nvidia-retimer-app/retimer_app.cpp:153-182]().
2. **Software Inventory Additions (`softwareObjectAddedMatch`)**: Listens for `InterfacesAdded` signals under `retimerFWInventoryBasePath` (`/xyz/openbmc_project/software/`) [nvidia-retimer-app/retimer_app.cpp:196-202](). When a new firmware version object appears, `RetimerApp::softwareObjectCallback()` ensures the `SoftwareId` property is set to `0x8000` [nvidia-retimer-app/retimer_app.cpp:121-151]().

```mermaid
graph TD
    A["RetimerApp::listenForGPUManagerEvents()"] --> B["switchObjectAddedMatch (PropertiesChanged)"]
    A --> C["softwareObjectAddedMatch (InterfacesAdded)"]
    
    B --> D["RetimerApp::switchObjectCallback()"]
    D --> E["RetimerApp::getSKUId()"]
    E --> F["RetimerApp::setDBusProperty() (Asset SKU)"]

    C --> G["RetimerApp::softwareObjectCallback()"]
    G --> H["RetimerApp::setDBusProperty() (SoftwareId)"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
```

Sources: `nvidia-retimer-app/retimer_app.cpp:121-210`, `nvidia-retimer-app/retimer_app.hpp:118-138`

---

## Systemd Service Unit and Build Integration

The application is packaged as a systemd service unit (`nvidia-retimer-app.service`) configured to run automatically under `multi-user.target` with automatic restart behavior [nvidia-retimer-app/nvidia-retimer-app.service:1-10](). 

```ini
[Unit]
Description=NVIDIA Retimer Application to update D-Bus properties

[Service]
Restart=always
ExecStart=/usr/bin/env nvidia-retimer-app
SyslogIdentifier=nvidia-retimer-app

[Install]
WantedBy=multi-user.target
```

The Meson build file (`nvidia-retimer-app/meson.build`) compiles `main.cpp` and `retimer_app.cpp` into the `nvidia-retimer-app` executable, linking against `sdbusplus`, `sdeventplus`, and `fmt`, and installs the service unit to the systemd service directory [nvidia-retimer-app/meson.build:1-25]().

Sources: `nvidia-retimer-app/nvidia-retimer-app.service:1-10`, `nvidia-retimer-app/meson.build:1-25`

---

# Page: Inventory Subsystem

# Inventory Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [inventory/retimer.hpp](inventory/retimer.hpp)
- [inventory/rt_manager.cpp](inventory/rt_manager.cpp)

</details>



The inventory subsystem (`inventory/`) is responsible for dynamically discovering and instantiating OpenBMC D-Bus inventory objects for NVIDIA PCIe retimers. By parsing configuration files and querying underlying hardware metrics, the subsystem populates the D-Bus object tree with standard OpenBMC inventory interfaces, asset data, and operational statuses.

For details on individual child topics, see:
- [RtManager and Retimer Objects](#4.1)
- [Hardware Query Utilities (rt_util.hpp)](#4.2)

---

## 4.1. RtManager and Retimer Objects

The `RtManager` class acts as the orchestrator for inventory creation, reading configuration parameters from `rt_config.json` to map physical retimer bus and address locations [inventory/rt_manager.cpp:35-44](). For each entry defined in the JSON file, `RtManager` constructs a `Retimer` object mapped to a unique D-Bus path under the base inventory namespace [inventory/rt_manager.cpp:45-70]().

The `Retimer` class inherits from a composite D-Bus server object type (`RtInherit`) which implements multiple standard OpenBMC D-Bus interfaces including `OperationalStatus`, `Item`, `Chassis`, `Asset`, and `Definitions` [inventory/retimer.hpp:38-44](). It also inherits from the `Util` class to query physical hardware properties during initialization [inventory/retimer.hpp:49]().

```mermaid
graph TD
    subgraph "Natural Language & Code Space"
        A["rt_config.json"] -->|parsed by| B["RtManager::RtManager() [inventory/rt_manager.cpp:35]"]
        B -->|iterates 'RT' array| C["Retimer Instance [inventory/retimer.hpp:59]"]
        C -->|inherits| D["RtInherit [inventory/retimer.hpp:38]"]
        D -->|implements| E["OperationalStatus / Item / Chassis / Asset / Definitions"]
        C -->|invokes| F["Util [inventory/retimer.hpp:49]"]
    end
```

Sources: `inventory/rt_manager.cpp:35-76`, `inventory/retimer.hpp:38-88`

For detailed information on `rt_config.json` parsing, object inheritance hierarchies, the `main.cpp` bootstrap flow, and systemd service integration (`nvidia-retimer.service`), see [RtManager and Retimer Objects](#4.1).

---

## 4.2. Hardware Query Utilities (`rt_util.hpp`)

Hardware metrics such as serial numbers, part numbers, model names, and firmware versions cannot always be fetched purely through static configuration. The `Util` base class provides foundational utility functions to interact with the underlying OS environment, execute helper binaries, and parse command outputs [inventory/retimer.hpp:49]().

Key capabilities provided in this utility layer include file loading helpers (`loadJSONFile`), shell command execution wrappers (`executeCmd` via `popen`), string sanitization (`stripUnicode`), and execution routines targeting hardware query tools like `aries-info`.

```mermaid
graph TD
    subgraph "Code Entity Space"
        U["Util Class [inventory/retimer.hpp:49]"] -->|loads config| L["loadJSONFile()"]
        U -->|executes commands| E["executeCmd() / popen()"]
        U -->|cleans strings| S["stripUnicode()"]
        E -->|invokes binary| AI["aries-info"]
    end
```

Sources: `inventory/retimer.hpp:49`, `inventory/rt_util.hpp`

For comprehensive details on utility functions, command wrapping, and hardware property extraction logic, see [Hardware Query Utilities (rt_util.hpp)](#4.2).

---

# Page: RtManager and Retimer Objects

# RtManager and Retimer Objects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [inventory/main.cpp](inventory/main.cpp)
- [inventory/meson.build](inventory/meson.build)
- [inventory/retimer.hpp](inventory/retimer.hpp)
- [inventory/rt_manager.cpp](inventory/rt_manager.cpp)
- [inventory/rt_manager.hpp](inventory/rt_manager.hpp)
- [services/meson.build](services/meson.build)
- [services/nvidia-retimer.service](services/nvidia-retimer.service)

</details>



This section details the inventory subsystem for NVIDIA retimers (`nvidia-rt-monitor`), which parses configuration data, maps I2C bus and address parameters, instantiates D-Bus objects implementing OpenBMC standard interfaces, and handles daemon bootstrap via systemd.

Sources: [inventory/meson.build:1-15]()

---

## 1. Configuration Parsing and Bus/Address Mapping

The inventory subsystem is managed by the `RtManager` class defined in `inventory/rt_manager.hpp` and implemented in `inventory/rt_manager.cpp`. Upon startup, `RtManager` loads the retimer configuration file (`rt_config.json`) using the utility function `loadJSONFile` [inventory/rt_manager.cpp:39-40]().

If the JSON document fails to parse or returns a null pointer, an error is logged using phosphor-logging [inventory/rt_manager.cpp:41-44](). Otherwise, the manager iterates over the `RT` array inside the configuration structure [inventory/rt_manager.cpp:45-46](). For each entry, it extracts the following fields:
* `Index`: Used to form the inventory object path suffix (`/xyz/openbmc_project/inventory/system/retimer<Index>`) [inventory/rt_manager.cpp:51-54]().
* `Bus`: Converted to an 8-bit integer representing the I2C bus number [inventory/rt_manager.cpp:52,56]().
* `Address`: Parsed as a hexadecimal string representing the I2C slave address [inventory/rt_manager.cpp:53,57]().

To prevent duplicate registrations, `RtManager` checks whether an inventory path already exists in its internal tracking vector `rtInvs` before instantiating a new `Retimer` device object [inventory/rt_manager.cpp:59-69]().

```mermaid
graph TD
    A["main()"] --> B["RtManager::RtManager(bus)"]
    B --> C["loadJSONFile(RT_JSON_PATH)"]
    C --> D["Iterate fruJson.at('RT')"]
    D --> E["Extract Index, Bus, Address"]
    E --> F{"Duplicate Path in rtInvs?"}
    F -- "Yes" --> D
    F -- "No" --> G["std::make_unique<Retimer>"]
    G --> H["rtInvs.emplace_back()"]

    subgraph "Code Entities"
    B
    C
    D
    E
    F
    G
    H
    end

    Sources: [inventory/rt_manager.cpp:35-76](), [inventory/rt_manager.hpp:36-52]()
```

Sources: [inventory/rt_manager.cpp:35-76](), [inventory/rt_manager.hpp:36-52]()

---

## 2. Retimer Class Interfaces and Inheritance

The `Retimer` class (defined in `inventory/retimer.hpp`) represents an individual retimer device on the OpenBMC D-Bus hierarchy. It inherits from `Util` for hardware query operations and from `RtInherit`, which aggregates multiple sdbusplus server binding mixins [inventory/retimer.hpp:38-49]().

### D-Bus Mixin Interfaces (`RtInherit`)
* `OperationalStatus`: Exposes the functional state of the device [inventory/retimer.hpp:39-40]().
* `Item`: Exposes general inventory item properties such as presence and pretty name [inventory/retimer.hpp:41]().
* `Chassis`: Exposes chassis-specific metadata (configured as type `Module`) [inventory/retimer.hpp:42,80-85]().
* `Asset`: Exposes manufacturing data (manufacturer, model, part number, serial number) [inventory/retimer.hpp:43]().
* `Definitions`: Manages D-Bus association definitions [inventory/retimer.hpp:44]().

### Constructor Behavior
The `Retimer` constructor initializes the base object path with deferred emission (`RtInherit::action::defer_emit`) [inventory/retimer.hpp:59-63](). It queries hardware attributes via inherited `Util` helper methods [inventory/retimer.hpp:66-75](), sets the pretty name [inventory/retimer.hpp:76-77](), assigns the operational status to functional [inventory/retimer.hpp:78-79](), assigns the chassis type to `Module` [inventory/retimer.hpp:80-85](), and finally triggers `emit_object_added()` to publish the interfaces on D-Bus [inventory/retimer.hpp:87]().

```mermaid
graph TD
    A["Retimer Constructor"] --> B["RtInherit(bus, objPath, defer_emit)"]
    A --> C["Util::getManufacturer()"]
    A --> D["Util::getModel()"]
    A --> E["Util::getPartNumber()"]
    A --> F["Util::getSerialNumber()"]
    A --> G["Util::getPresence()"]
    C --> H["Asset Interface"]
    D --> H
    E --> H
    F --> H
    G --> I["Item Interface"]
    A --> J["OperationalStatus::functional(true)"]
    A --> K["Chassis::type(Module)"]
    H --> L["emit_object_added()"]
    I --> L
    J --> L
    K --> L

    Sources: [inventory/retimer.hpp:59-88]()
```

Sources: [inventory/retimer.hpp:35-101]()

---

## 3. Daemon Bootstrap (`main.cpp`) and Systemd Integration

The `nvidia-rt-monitor` binary is bootstrapped via `inventory/main.cpp` [inventory/main.cpp:28-57](). The application lifecycle proceeds as follows:

1. **Bus and Event Initialization**: Initializes the default `sdbusplus` bus and `sdeventplus` event loop [inventory/main.cpp:34-35]().
2. **Object Manager Setup**: Instantiates an `sdbusplus::server::manager::manager` anchored at `BASE_INV_PATH` to manage object paths under the inventory root [inventory/main.cpp:37]().
3. **Bus Name Acquisition**: Requests the well-known bus name `com.Nvidia.Rt` (`BUSNAME`) [inventory/main.cpp:39]().
4. **Event Attachment**: Attaches the bus to the event loop with normal priority [inventory/main.cpp:41]().
5. **Manager Initialization**: Instantiates `RtManager`, which triggers JSON parsing and retimer object creation [inventory/main.cpp:43]().
6. **Event Loop Execution**: Enters the `sdeventplus` event loop (`event.loop()`) [inventory/main.cpp:45]().

Exceptions are caught at the top level, logged via phosphor-logging, and returned with non-zero exit codes [inventory/main.cpp:47-56]().

### Systemd Service Unit (`nvidia-retimer.service`)
The daemon is managed by the systemd service file `services/nvidia-retimer.service`:

| Service Parameter | Value | Description |
| :--- | :--- | :--- |
| `Description` | `NVIDIA Retimer monitor` | Human-readable service description [services/nvidia-retimer.service:2]() |
| `Type` | `dbus` | Signals readiness when the D-Bus name is acquired [services/nvidia-retimer.service:6]() |
| `ExecStart` | `/usr/bin/env nvidia-rt-monitor` | Binary path executed by systemd [services/nvidia-retimer.service:7]() |
| `BusName` | `com.Nvidia.Rt` | Well-known D-Bus name owned by the daemon [services/nvidia-retimer.service:9]() |
| `Restart` | `always` | Automatic restart policy on failure [services/nvidia-retimer.service:5]() |
| `WantedBy` | `multi-user.target` | Target dependency for system startup [services/nvidia-retimer.service:12]() |

Sources: [inventory/main.cpp:28-57](), [services/nvidia-retimer.service:1-12]()

---

# Page: Hardware Query Utilities (rt_util.hpp)

# Hardware Query Utilities (rt_util.hpp)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [inventory/rt_util.hpp](inventory/rt_util.hpp)

</details>



## Purpose and Scope

The `inventory/rt_util.hpp` header provides core utility functions and base classes for the inventory subsystem within `nvidia-retimer`. Its primary responsibilities include loading and parsing JSON configuration files, wrapping system command execution via `popen`, sanitizing string outputs by stripping non-printable Unicode characters, and abstracting hardware query execution via the external `aries-info` binary. These utilities form the foundational layer used by `RtManager` and individual retimer instances to gather device metadata (serial numbers, part numbers, models, and versions).

Sources: `[inventory/rt_util.hpp:1-160]()`

---

## JSON Loading and Parsing

The `loadJSONFile` function provides robust JSON file ingestion using the `nlohmann/json` library [inventory/rt_util.hpp:24](). It opens the specified file path via `std::ifstream`, checks stream validity, and parses the contents. If the file cannot be opened or parsing fails (resulting in a discarded JSON object), an error is logged using `phosphor-logging` [inventory/rt_util.hpp:25-27](), and a `nullptr` / empty JSON object is returned.

```cpp
// Example usage pattern for loadJSONFile
auto config = nvidia::retimer::common::loadJSONFile("/etc/retimer/rt_config.json");
```

| Function | Parameters | Return Type | Description |
| :--- | :--- | :--- | :--- |
| `loadJSONFile` | `const char* path` | `json` | Opens, reads, and parses a JSON file with error checking and logging. |

Sources: `[inventory/rt_util.hpp:41-63]()`

---

## Command Execution & Process Interfacing (`executeCmd`)

To query external utilities and retrieve system details, `inventory/rt_util.hpp` implements a type-safe variadic command builder (`getCommand`) and a `popen` wrapper (`executeCmd`) [inventory/rt_util.hpp:64-95]().

- `getCommand`: Recursively concatenates variadic arguments into a single command string with space delimiters [inventory/rt_util.hpp:69-75]().
- `executeCmd`: Invokes the constructed command via a read-only pipe (`popen`), reads the output into a fixed-size buffer line-by-line, stores each line in a `std::vector<std::string>`, and safely closes the pipe using `pclose` managed by a `std::unique_ptr` [inventory/rt_util.hpp:76-95]().

```
+-------------------------------------------------------+
|                 Data Flow: executeCmd                 |
+-------------------------------------------------------+

[Caller Code] 
      │ passes path & args
      ▼
[nvidia::retimer::common::getCommand] 
      │ builds argument string
      ▼
[nvidia::retimer::common::executeCmd] 
      │ calls popen(cmd.c_str(), "r")
      ▼
[System Shell / binary (e.g., aries-info)]
      │ writes stdout
      ▼
[Buffer Collection Loop (fgets)]
      │ appends lines to vector
      ▼
[std::vector<std::string> stdOutput] returned to caller
```

Sources: `[inventory/rt_util.hpp:64-95](), [inventory/rt_util.hpp:124-126]()`

---

## String Sanitization (`stripUnicode`)

Hardware query outputs often contain trailing whitespace, control characters, or non-printable glyphs. The utility layer provides two helpers for cleaning strings:
- `invalidChar`: Evaluates whether a character is printable using `std::isprint` [inventory/rt_util.hpp:97-100]().
- `stripUnicode`: Applies `std::remove_if` combined with `invalidChar` to filter out non-printable characters in-place from a `std::string` [inventory/rt_util.hpp:101-104]().

Sources: `[inventory/rt_util.hpp:97-104]()`

---

## The `Util` Base Class & Hardware Querying

The `Util` class serves as the base class for hardware entities requiring interaction with the `aries-info` command-line tool [inventory/rt_util.hpp:105-159](). It tracks bus (`b`) and device (`d`) coordinates and provides virtual methods to query various attributes.

### Natural Language Space to Code Entity Space Mapping

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        NC1["Hardware Serial Number Query"]
        NC2["Part Number Lookup"]
        NC3["Manufacturer Information"]
        NC4["Model Identification"]
        NC5["Firmware/Hardware Version"]
    end

    subgraph "Code Entity Space (inventory/rt_util.hpp)"
        CE1["Util::getSerialNumber()"] -->|invokes| CC1["runCommand('serial')"]
        CE2["Util::getPartNumber()"] -->|invokes| CC2["runCommand('pn')"]
        CE3["Util::getManufacturer()"] -->|invokes| CC3["runCommand('manufacturer')"]
        CE4["Util::getModel()"] -->|invokes| CC4["runCommand('model')"]
        CE5["Util::getVersion()"] -->|invokes| CC5["runCommand('version')"]
        
        CC1 --> EX["executeCmd()"]
        CC2 --> EX
        CC3 --> EX
        CC4 --> EX
        CC5 --> EX
        
        EX --> SU["stripUnicode()"]
    end

    NC1 -.-> CE1
    NC2 -.-> CE2
    NC3 -.-> CE3
    NC4 -.-> CE4
    NC5 -.-> CE5
```
Sources: `[inventory/rt_util.hpp:105-159]()`

### Core Methods of `Util`

- `runCommand(std::string command) const`: Formats the `aries-info` command string using `fmt::format` (`aries-info {0:s} {1:d} {2:#02x}`), executes it via `executeCmd`, aggregates the output lines, strips non-printable characters via `stripUnicode`, and returns the sanitized result [inventory/rt_util.hpp:119-137]().
- `getSerialNumber() const`: Queries `"serial"` [inventory/rt_util.hpp:139-142]().
- `getPartNumber() const`: Queries `"pn"` [inventory/rt_util.hpp:143-146]().
- `getManufacturer() const`: Queries `"manufacturer"` [inventory/rt_util.hpp:147-150]().
- `getModel() const`: Queries `"model"` [inventory/rt_util.hpp:151-154]().
- `getVersion() const`: Queries `"version"` [inventory/rt_util.hpp:155-158]().
- `getPresence() const`: Returns a default presence boolean (`true`) [inventory/rt_util.hpp:114-117]().

Sources: `[inventory/rt_util.hpp:105-159]()`

---

# Page: Testing and Repo Tooling

# Testing and Repo Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [test/test_updateRetimerFw.cpp](test/test_updateRetimerFw.cpp)

</details>



## Purpose and Scope
This page provides a high-level overview of the test suite and repository tooling for the `nvidia-retimer` codebase. It outlines how the repository validates firmware update logic using unit tests and enforces coding standards through linting, formatting, and licensing configurations. 

For deep technical details, refer to the child pages:
- [Unit Tests](#5.1)
- [Code Style, Lint Ignores and Licensing](#5.2)

---

## 5.1 Unit Tests Overview
The repository includes a GoogleTest-based test suite located under the `test/` directory, primarily focusing on the firmware update logic defined in `updateRetimerFwOverI2C.h`. The main test fixture class `TestFwupdate` executes multiple test scenarios covering CRC32 checksum calculations, I2C/retimer digit verification, and composite firmware image parsing [test/test_updateRetimerFw.cpp:41-216]().

```mermaid
graph TD
    TestRunner["Test Suite Execution"] --> TestFwupdate["TestFwupdate"]
    TestFwupdate --> CrcTest["crc32"]
    TestFwupdate --> DigitTest["checkDigit_i2c / checkDigit_retimer"]
    TestFwupdate --> ParseTest["parsecompositeimage"]
    ParseTest --> FixtureBin["test-composite-8-components.bin"]

    style TestRunner fill:#fff,stroke:#333,stroke-width:2px
    style TestFwupdate fill:#fff,stroke:#333,stroke-width:2px
    style CrcTest fill:#fff,stroke:#333,stroke-width:2px
    style DigitTest fill:#fff,stroke:#333,stroke-width:2px
    style ParseTest fill:#fff,stroke:#333,stroke-width:2px
    style FixtureBin fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 1: Relationship between the test suite runner and the `TestFwupdate` test cases.*

For details, see [Unit Tests](#5.1).

Sources: `[test/test_updateRetimerFw.cpp:41-216]()`

---

## 5.2 Code Style, Lint Ignores and Licensing
To maintain uniform code quality and comply with OpenBMC CI requirements, the repository enforces strict formatting and linting rules. The codebase relies on a customized `.clang-format` configuration enforcing an 80-column limit [.clang-format:52](), 4-space indentation [.clang-format:86](), and custom brace wrapping [.clang-format:26-47](). Additionally, all source files include Apache-2.0 licensing headers [test/test_updateRetimerFw.cpp:1-16]().

```mermaid
graph TD
    RepoTooling["Repository Tooling"] --> ClangFormat[".clang-format"]
    RepoTooling --> LintIgnores["CI Lint Ignores"]
    RepoTooling --> Licensing["Apache-2.0 Headers"]
    ClangFormat --> StyleRules["ColumnLimit: 80 / IndentWidth: 4"]

    style RepoTooling fill:#fff,stroke:#333,stroke-width:2px
    style ClangFormat fill:#fff,stroke:#333,stroke-width:2px
    style LintIgnores fill:#fff,stroke:#333,stroke-width:2px
    style Licensing fill:#fff,stroke:#333,stroke-width:2px
    style StyleRules fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 2: Overview of repository tooling components enforcing style and CI compliance.*

For details, see [Code Style, Lint Ignores and Licensing](#5.2).

Sources: `[.clang-format:1-134]()`, `[test/test_updateRetimerFw.cpp:1-16]()`

---

# Page: Unit Tests

# Unit Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [concurrent-update/.clang-format](concurrent-update/.clang-format)
- [test/meson.build](test/meson.build)
- [test/test-composite-8-components.bin](test/test-composite-8-components.bin)
- [test/test-composite-invalid-ComponentHeaders.bin](test/test-composite-invalid-ComponentHeaders.bin)
- [test/test_updateRetimerFw.cpp](test/test_updateRetimerFw.cpp)

</details>



The `nvidia-retimer` test suite validates low-level firmware parsing routines, error-checking functions, and checksum utilities using the GoogleTest and GoogleMock frameworks. The core testing logic resides within the `TestFwupdate` suite, which exercises C-language routines defined in `updateRetimerFwOverI2C.h` through both programmatic data assertions and pre-compiled binary firmware fixtures.

---

## 5.1.1 GoogleTest Suite (`TestFwupdate`)

The `TestFwupdate` test fixture class initializes the testing environment for firmware update logic [test/test_updateRetimerFw.cpp:41-47](). It executes discrete validation blocks covering CRC calculation, I2C digit boundary checking, and retimer index validation.

- **`crc32` Case**: Evaluates the `crc32()` function against empty strings, single-character arrays, and randomized byte streams to confirm deterministic checksum generation [test/test_updateRetimerFw.cpp:49-63]().
- **`checkDigit_i2c` Case**: Asserts lower and upper string boundary constraints for I2C device specifiers via `checkDigit_i2c()` [test/test_updateRetimerFw.cpp:65-81]().
- **`checkDigit_retimer` Case**: Validates retimer channel digit limits using `checkDigit_retimer()` [test/test_updateRetimerFw.cpp:83-99]().

```mermaid
graph TD
    subgraph "Test Execution"
        A[TestFwupdate] --> B[crc32]
        A --> C[checkDigit_i2c]
        A --> D[checkDigit_retimer]
    end
    subgraph "Code Entities"
        B --> E["crc32()"]
        C --> F["checkDigit_i2c()"]
        D --> G["checkDigit_retimer()"]
    end
```
*Sources: [test/test_updateRetimerFw.cpp:41-99]()*

---

## 5.1.2 Composite Firmware Image Validation and Binary Fixtures

The `parsecompositeimage` test case verifies the behavior of `parseCompositeImage()` under varying malformed and well-formed input conditions [test/test_updateRetimerFw.cpp:124-216](). It processes both dynamically allocated buffers and static binary fixture files from the repository.

### Test Scenarios Covered
1. **Bare Image Processing**: Verifies that raw binary blocks without headers are correctly interpreted as a single-component update operation with default bitmaps [test/test_updateRetimerFw.cpp:126-145]().
2. **Header UUID Validation**: Asserts that buffers containing only `CompositeImageHeaderUuid` without valid component sub-structures fail parsing [test/test_updateRetimerFw.cpp:147-153]().
3. **Length Mismatch Detection**: Validates that headers with length discrepancies trigger parsing errors [test/test_updateRetimerFw.cpp:155-167]().
4. **Header CRC Mismatch**: Confirms rejection of composite image headers possessing invalid internal CRCs [test/test_updateRetimerFw.cpp:168-180]().
5. **Multi-Component Binary Fixtures**: Loads `./test-composite-8-components.bin` to verify correct extraction of an 8-component firmware package, validating `applyBitmap`, `imageCrc`, and `startOffset` structures [test/test_updateRetimerFw.cpp:184-210]().
6. **Corrupted Component Headers**: Loads `./test-composite-invalid-ComponentHeaders.bin` to ensure structural errors in component headers are caught [test/test_updateRetimerFw.cpp:212-216]().

```mermaid
graph TD
    subgraph "Natural Language & Test Space"
        H1["parsecompositeimage Test Case"] --> F1["test-composite-8-components.bin"]
        H1 --> F2["test-composite-invalid-ComponentHeaders.bin"]
    end
    subgraph "Code Entity Space"
        F1 --> PCI["parseCompositeImage()"]
        F2 --> PCI
        PCI --> UOP["update_operation"]
        PCI --> CRC["crc32()"]
    end
```
*Sources: [test/test_updateRetimerFw.cpp:124-216]*, `[test/test-composite-8-components.bin](), [test/test-composite-invalid-ComponentHeaders.bin]()*

---

## 5.1.3 Meson Build Wiring (`test/meson.build`)

The test harness is integrated into the Meson build workflow via `test/meson.build`. It discovers GoogleTest and GoogleMock dependencies, defines static mock compilation targets, and links the resulting test binaries against the core retimer static library.

- **Dependency Discovery**: Locates `gtest` (with `main: true`) and `gmock` external packages, treating them as optional disablers if omitted [test/meson.build:1-3]().
- **Test Library (`test_lib`)**: Compiles `mock_syscall.cpp` into a static library linked directly with `retimer_lib` [test/meson.build:15-20]().
- **Executable Target**: Builds the `test_updateRetimerFw` executable using `test_source_files`, linking it against `test_dep`, `sdbusplus`, and `retimer_lib`, and marks it for installation in the binary directory [test/meson.build:28-37]().

```mermaid
graph TD
    subgraph "Build System Entities"
        MB["test/meson.build"] --> GT["gtest dependency"]
        MB --> GM["gmock dependency"]
        MB --> LIB["retimer_lib"]
        MB --> TLIB["test_lib (mock_syscall.cpp)"]
        TLIB --> TDEP["test_dep"]
        TDEP --> EXE["test_updateRetimerFw executable"]
        LIB --> EXE
        GT --> EXE
    end
```
*Sources: [test/meson.build:1-37]()*

---

# Page: Code Style, Lint Ignores and Licensing

# Code Style, Lint Ignores and Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.beautysh-ignore](.beautysh-ignore)
- [.black-ignore](.black-ignore)
- [.clang-format](.clang-format)
- [.clang-format-ignore](.clang-format-ignore)
- [.eslintignore](.eslintignore)
- [.flake8-ignore](.flake8-ignore)
- [.isort-ignore](.isort-ignore)
- [.markdownlint-ignore](.markdownlint-ignore)
- [.prettierignore](.prettierignore)
- [.shellcheck-ignore](.shellcheck-ignore)
- [LICENSE](LICENSE)

</details>



This page details the code style enforcement mechanisms, continuous integration (CI) lint ignore configurations, and licensing requirements established for the `nvidia-retimer` codebase. Adherence to these standards ensures consistent formatting, proper linter handling across OpenBMC infrastructure, and legal compliance under the Apache-2.0 license.

---

## 1. C++ Code Style and Formatting Configuration

The repository uses `clang-format` to enforce a consistent C++ coding style across all source files. The formatting rules are defined in the root-level configuration file [.clang-format:1-134]().

Key configuration options enforced by `.clang-format` include:
- **Language Standard**: Modern C++ (Latest) with custom brace wrapping and structural layout [.clang-format:131-131]().
- **Column Limit**: Restricted to 80 characters [.clang-format:52-52]().
- **Pointer and Reference Alignment**: Configured for left alignment (`PointerAlignment: Left`, `ReferenceAlignment: Left`) [.clang-format:108-110]().
- **Include Categories**: Custom grouping and sorting priority for GoogleTest headers, local configuration headers, and system includes [.clang-format:65-82]().
- **Brace Wrapping**: Custom control statement and function block placement (`BreakBeforeBraces: Custom`) [.clang-format:47-47]().

To exclude specific legacy or third-party subdirectories from formatting checks, the repository utilizes `.clang-format-ignore`, which explicitly bypasses the `aries-fw-update/` directory [.clang-format-ignore:1]().

```mermaid
graph TD
    SourceCode["Source Code File"] --> ClangFormat["clang-format tool"]
    Config[".clang-format"] --> ClangFormat
    Ignore[".clang-format-ignore"] --> ClangFormat
    ClangFormat -->|Applies Rules| FormattedCode["Formatted C++ Output"]
    ClangFormat -->|Matches aries-fw-update/| Bypassed["Bypasses Formatting"]

    subIndex["Sources: .clang-format:1-134, .clang-format-ignore:1-2"]
```

Sources: [.clang-format:1-134](), [.clang-format-ignore:1]()

---

## 2. OpenBMC CI Lint Ignores

To accommodate specific repository constraints and third-party files, OpenBMC CI workflows consult multiple linter ignore files located at the repository root. Most ignore files apply a global wildcard (`*`) to disable specific linters where checks are redundant or handled elsewhere:

- **Shell / Script Linters**: `.shellcheck-ignore` [.shellcheck-ignore:1]() and `.beautysh-ignore` [.beautysh-ignore:1]() manage shell script and formatting exemptions.
- **Python Linters**: `.flake8-ignore` [.flake8-ignore:1](), `.black-ignore` [.black-ignore:1](), and `.isort-ignore` [.isort-ignore:1]() handle Python syntax, style, and import sorting bypasses.
- **Web and Documentation Linters**: `.eslintignore` [.eslintignore:1](), `.prettierignore` [.prettierignore:1](), and `.markdownlint-ignore` [.markdownlint-ignore:1]() control JavaScript, markup, and Markdown validation.

```mermaid
graph TD
    CICheck["OpenBMC CI Linter Engine"] --> Shellcheck[".shellcheck-ignore"]
    CICheck --> Beautysh[".beautysh-ignore"]
    CICheck --> Flake8[".flake8-ignore"]
    CICheck --> Black[".black-ignore"]
    CICheck --> Isort[".isort-ignore"]
    CICheck --> EsLint[".eslintignore"]
    CICheck --> Prettier[".prettierignore"]
    CICheck --> MDLint[".markdownlint-ignore"]
    
    Shellcheck -->|Wildcard Match| Skip["Skip Check"]
    Beautysh -->|Wildcard Match| Skip
    Flake8 -->|Wildcard Match| Skip
    Black -->|Wildcard Match| Skip
    Isort -->|Wildcard Match| Skip
    EsLint -->|Wildcard Match| Skip
    Prettier -->|Wildcard Match| Skip
    MDLint -->|Wildcard Match| Skip

    subIndex["Sources: .beautysh-ignore:1-2, .eslintignore:1-2, .flake8-ignore:1-2, .markdownlint-ignore:1-2, .prettierignore:1-2, .shellcheck-ignore:1-2, .black-ignore:1-2, .isort-ignore:1-2"]
```

Sources: [.beautysh-ignore:1](), [.eslintignore:1](), [.flake8-ignore:1](), [.markdownlint-ignore:1](), [.prettierignore:1](), [.shellcheck-ignore:1](), [.black-ignore:1](), [.isort-ignore:1]()

---

## 3. Licensing Compliance

The `nvidia-retimer` project is distributed under the Apache License, Version 2.0. The full legal text is provided in the `LICENSE` file [LICENSE:1-201](). 

Key aspects of the Apache-2.0 licensing model enforced across source files include:
- **Grant of Copyright License**: Permits perpetual, worldwide, non-exclusive, royalty-free reproduction and distribution of source and object forms [LICENSE:66-71]().
- **Grant of Patent License**: Explicitly grants patent claims necessarily infringed by contributions [LICENSE:73-87]().
- **Redistribution Conditions**: Requires retention of original copyright notices, patent attributions, and a copy of the license with any modified files [LICENSE:89-122]().

Sources: [LICENSE:1-125]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [concurrent-update/updateRetimerFwOverI2C.c](concurrent-update/updateRetimerFwOverI2C.c)
- [concurrent-update/updateRetimerFwOverI2C.h](concurrent-update/updateRetimerFwOverI2C.h)
- [inventory/rt_util.hpp](inventory/rt_util.hpp)
- [meson.build](meson.build)
- [meson_options.txt](meson_options.txt)
- [nvidia-retimer-app/retimer_app.cpp](nvidia-retimer-app/retimer_app.cpp)
- [nvidia-retimer-app/retimer_app.hpp](nvidia-retimer-app/retimer_app.hpp)

</details>



This page provides technical definitions for domain-specific retimer hardware terms, firmware update concepts, and OpenBMC framework terminology used across the `nvidia-retimer` codebase. Each entry details its system role, implementation context, and associated code pointers.

---

## 1. Hardware and Retimer-Domain Terms

### Retimer
* **Definition**: A PCIe retimer IC (specifically NVIDIA Aries/plugin retimers) used in high-performance computing topologies to regenerate PCIe signals over long board traces between CPUs, switches, and GPUs. Up to 8 retimers (`RETIMER_MAX_NUM`) are managed per HGX board topology.
* **Code Pointers**: 
  - Retimer enumeration mask definitions: `concurrent-update/updateRetimerFwOverI2C.h:173-183` [concurrent-update/updateRetimerFwOverI2C.h:173-183]()
  - Inventory paths: `nvidia-retimer-app/retimer_app.hpp:41` [nvidia-retimer-app/retimer_app.hpp:41]()

### DPRAM (Dual-Port RAM)
* **Definition**: On-chip or FPGA-managed dual-port RAM buffers used as a staging window to transfer firmware images over I2C before programming them into the retimer's EEPROM.
* **Code Pointers**:
  - Image size and FPGA register offsets: `concurrent-update/updateRetimerFwOverI2C.h:55-58` [concurrent-update/updateRetimerFwOverI2C.h:55-58]()

### FPGA Primary and Secondary RegTBL (Register Tables)
* **Definition**: Memory-mapped register blocks exposed by the FPGA over I2C. The **Primary RegTBL** handles per-retimer write protection (`FPGA_PRI_REGTBL_RETIMER_WP_OFFSET`), while the **Secondary RegTBL** captures firmware controller execution state and extended I2C transaction error codes (`FPGA_SEC_REGTBL_FWCONTROLLER_OFFSET`).
* **Code Pointers**:
  - Primary RegTBL configuration: `concurrent-update/updateRetimerFwOverI2C.h:84-88` [concurrent-update/updateRetimerFwOverI2C.h:84-88]()
  - Secondary RegTBL configuration: `concurrent-update/updateRetimerFwOverI2C.h:91-94` [concurrent-update/updateRetimerFwOverI2C.h:91-94]()

### CPLD (Complex Programmable Logic Device)
* **Definition**: Glue-logic programmable device on the baseboard accessed via I2C (`CPLD_I2C_BUS`, `CPLD_SLAVE_ID`) to check board presence signals, power state, and board revision registers (`CPLD_GB_OFFSET`).
* **Code Pointers**:
  - CPLD I2C macros: `concurrent-update/updateRetimerFwOverI2C.h:79-83` [concurrent-update/updateRetimerFwOverI2C.h:79-83]()

### Composite Image
* **Definition**: A multi-component firmware container file formatted with a `CompositeImageHeader` (identified by a 16-byte UUID `CompositeImageHeaderUuid`) containing multiple binary payloads targeted at specific platforms and retimer indices.
* **Code Pointers**:
  - Header structure and UUID definition: `concurrent-update/updateRetimerFwOverI2C.c:60-63` [concurrent-update/updateRetimerFwOverI2C.c:60-63]() and `concurrent-update/updateRetimerFwOverI2C.h:222-227` [concurrent-update/updateRetimerFwOverI2C.h:222-227]()

### Apply Bitmap
* **Definition**: A bitmask specifying which individual retimer instances within a composite image should be updated during a concurrent firmware update operation.
* **Code Pointers**:
  - Retimer bitmap state variable: `concurrent-update/updateRetimerFwOverI2C.c:44` [concurrent-update/updateRetimerFwOverI2C.c:44]()

### WP (Global / Individual Write Protection)
* **Definition**: Hardware write-protection mechanisms preventing accidental or unauthorized modification of retimer EEPROMs. **Global WP** locks all retimers via a central mask (`GLOBAL_WP_L_MASK`), whereas **Individual WP** targets specific retimer indexes via the FPGA Primary RegTBL.
* **Code Pointers**:
  - Global WP mask: `concurrent-update/updateRetimerFwOverI2C.h:96` [concurrent-update/updateRetimerFwOverI2C.h:96]()
  - Individual WP offset: `concurrent-update/updateRetimerFwOverI2C.h:86` [concurrent-update/updateRetimerFwOverI2C.h:86]()

### NACK Error
* **Definition**: I2C transaction failure occurring when an addressed device fails to acknowledge a command or data byte. Classified in firmware update and read pipelines as specific error codes (`ERROR_WRITE_NACK`, `ERROR_READ_NACK`).
* **Code Pointers**:
  - Error enums: `concurrent-update/updateRetimerFwOverI2C.h:128-148` [concurrent-update/updateRetimerFwOverI2C.h:128-148]()
  - Error mapping table: `concurrent-update/updateRetimerFwOverI2C.c:50-58` [concurrent-update/updateRetimerFwOverI2C.c:50-58]()

### CRC32
* **Definition**: Cyclic Redundancy Check (polynomial `0x04c11db7`, initial value `0xFFFFFFFF`) computed over firmware buffers and payload sections to ensure data integrity before programming.
* **Code Pointers**:
  - CRC32 lookup table: `concurrent-update/updateRetimerFwOverI2C.c:138-173` [concurrent-update/updateRetimerFwOverI2C.c:138-173]()

### SMBPBI (System Management Bus Protocol and Boot Interface)
* **Definition**: Sideband management bus protocol interface used to query device status, telemetry, and low-level configuration registers from management controllers.

### SKU (Stock Keeping Unit)
* **Definition**: A unique identifier string constructed by concatenating the 2-byte `DeviceId` and 2-byte `VendorId` properties read from D-Bus switch inventory objects, formatted as a 4-byte hex string (e.g., `0x12345678`).
* **Code Pointers**:
  - SKU extraction logic: `nvidia-retimer-app/retimer_app.cpp:81-119` [nvidia-retimer-app/retimer_app.cpp:81-119]()

### HMC / HGX
* **Definition**: **HMC** (Hardware Management Controller) is the baseboard management controller subsystem. **HGX** (NVIDIA HGX baseboard architecture) is the dense GPU/switch/retimer computing platform supported by the repository.
* **Code Pointers**:
  - HMC I2C bus constants: `concurrent-update/updateRetimerFwOverI2C.h:52` [concurrent-update/updateRetimerFwOverI2C.h:52]()

---

## 2. OpenBMC Framework and Software Terms

### ObjectMapper
* **Definition**: Standard OpenBMC D-Bus service (`xyz.openbmc_project.ObjectMapper`) used to discover service names, object paths, and implemented interfaces across the system bus.
* **Code Pointers**:
  - Mapper service constants: `nvidia-retimer-app/retimer_app.hpp:49-51` [nvidia-retimer-app/retimer_app.hpp:49-51]()
  - `GetObject` invocation: `nvidia-retimer-app/retimer_app.cpp:20-33` [nvidia-retimer-app/retimer_app.cpp:20-33]()

### phosphor-logging
* **Definition**: OpenBMC logging library providing `phosphor-logging/log.hpp` and `elog.hpp` for emitting structured error logs and event entries to systemd journal and D-Bus.
* **Code Pointers**:
  - Logging headers used in utilities: `inventory/rt_util.hpp:25-27` [inventory/rt_util.hpp:25-27]()

### sd-bus
* **Definition**: Systemd low-level D-Bus client library (`<systemd/sd-bus.h>`) used for method calls, signal matchers, and emitting D-Bus messages.
* **Code Pointers**:
  - Header inclusion: `concurrent-update/updateRetimerFwOverI2C.c:29` [concurrent-update/updateRetimerFwOverI2C.c:29]()

### Redfish Message Registry
* **Definition**: Standardized Redfish diagnostic event message structure used to log firmware update lifecycle milestones (e.g., `TransferFailed`, `UpdateSuccessful`) with specific severity levels and resolutions.
* **Code Pointers**:
  - Message registry wrappers: `concurrent-update/updateRetimerFwOverI2C.c:88-128` [concurrent-update/updateRetimerFwOverI2C.c:88-128]()

### aries-info
* **Definition**: External command-line utility invoked via `popen()` to query live hardware metadata (serial numbers, part numbers, manufacturer, model, firmware version) directly from Aries retimer chips.
* **Code Pointers**:
  - Execution wrapper implementation: `inventory/rt_util.hpp:76-95` [inventory/rt_util.hpp:76-95]()
  - `aries-info` command formatting: `inventory/rt_util.hpp:119-137` [inventory/rt_util.hpp:119-137]()

### rt_config.json
* **Definition**: JSON configuration file defining the mapping between bus numbers, I2C addresses, and OpenBMC D-Bus inventory paths for retimer instances.
* **Code Pointers**:
  - JSON path definition in build system: `meson.build:14-15` [meson.build:14-15]()
  - JSON loader utility: `inventory/rt_util.hpp:41-63` [inventory/rt_util.hpp:41-63]()

---

## 3. Domain-to-Code Entity Mapping

To bridge natural language concepts to the codebase implementation, the following diagrams associate system hardware and management domains with their concrete C++ classes, functions, and D-Bus identifiers.

### Diagram 1: Retimer Firmware Update Domain Entities to Code

```mermaid
graph TD
    subgraph "Hardware Domain"
        HW_RETIMER[""Retimer IC / EEPROM""]
        HW_FPGA[""FPGA DPRAM & RegTBL""]
        HW_CPLD[""CPLD Board Status""]
    end

    subgraph "Code Entity Space"
        CLI[""updateRetimerMain.c""]
        UPDATE_ENGINE[""updateRetimerFwOverI2C.c""]
        REGTBL[""fpga_primary_regtbl / FPGA_SECONDARY_REGTBL""]
        CRC[""crc32_table""]
    end

    HW_RETIMER -->|Data/I2C| UPDATE_ENGINE
    HW_FPGA -->|Primary/Secondary RegTBL| REGTBL
    HW_CPLD -->|Board Present| CLI
    CLI -->|Parses Image & Bitmap| UPDATE_ENGINE
    UPDATE_ENGINE -->|Validates CRC| CRC
    UPDATE_ENGINE -->|Writes DPRAM| HW_FPGA

    style HW_RETIMER fill:#fff,stroke:#333,stroke-width:2px
    style HW_FPGA fill:#fff,stroke:#333,stroke-width:2px
    style HW_CPLD fill:#fff,stroke:#333,stroke-width:2px
    style CLI fill:#fff,stroke:#333,stroke-width:2px
    style UPDATE_ENGINE fill:#fff,stroke:#333,stroke-width:2px
    style REGTBL fill:#fff,stroke:#333,stroke-width:2px
    style CRC fill:#fff,stroke:#333,stroke-width:2px
```

Sources:
- `concurrent-update/updateRetimerFwOverI2C.c:1-1743` [concurrent-update/updateRetimerFwOverI2C.c:1-1742]()
- `concurrent-update/updateRetimerFwOverI2C.h:1-296` [concurrent-update/updateRetimerFwOverI2C.h:1-295]()

---

### Diagram 2: OpenBMC Inventory & Management Domain Entities to Code

```mermaid
graph TD
    subgraph "OpenBMC Management Domain"
        DBUS[""System D-Bus Bus""]
        MAPPER[""ObjectMapper Service""]
        CONFIG[""rt_config.json""]
    end

    subgraph "Code Entity Space"
        APP[""RetimerApp (retimer_app.cpp)""]
        UTIL[""Util Class (rt_util.hpp)""]
        CALLBACK[""RetimerApp::switchObjectCallback""]
        HASH[""RetimerHashCompute""]
    end

    CONFIG -->|Parsed by| UTIL
    MAPPER -->|GetSubTreePaths| APP
    DBUS -->|PropertiesChanged Match| CALLBACK
    CALLBACK -->|Computes SKU| APP
    UTIL -->|Executes aries-info| DBUS
    HASH -->|SHA384 Readback| DBUS

    style DBUS fill:#fff,stroke:#333,stroke-width:2px
    style MAPPER fill:#fff,stroke:#333,stroke-width:2px
    style CONFIG fill:#fff,stroke:#333,stroke-width:2px
    style APP fill:#fff,stroke:#333,stroke-width:2px
    style UTIL fill:#fff,stroke:#333,stroke-width:2px
    style CALLBACK fill:#fff,stroke:#333,stroke-width:2px
    style HASH fill:#fff,stroke:#333,stroke-width:2px
```

Sources:
- `nvidia-retimer-app/retimer_app.hpp:1-140` [nvidia-retimer-app/retimer_app.hpp:1-139]()
- `nvidia-retimer-app/retimer_app.cpp:1-210` [nvidia-retimer-app/retimer_app.cpp:1-209]()
- `inventory/rt_util.hpp:1-161` [inventory/rt_util.hpp:1-160]()
- `meson.build:1-51` [meson.build:1-50]()