<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/nvidia-retimer · page 6 Glossary · fetched 2026-11-24 -->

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