<!-- source: DeepWiki mcp.deepwiki.com · repo zephyrproject-rtos/zephyr · page 9 Firmware Updates and Storage · fetched 2026-11-19 -->

# Firmware Updates and Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/devicetree_checks.yml](.github/workflows/devicetree_checks.yml)
- [.github/workflows/hello_world_multiplatform.yaml](.github/workflows/hello_world_multiplatform.yaml)
- [.github/workflows/pylib_tests.yml](.github/workflows/pylib_tests.yml)
- [.github/workflows/scripts_tests.yml](.github/workflows/scripts_tests.yml)
- [.github/workflows/twister_tests.yml](.github/workflows/twister_tests.yml)
- [.github/workflows/west_cmds.yml](.github/workflows/west_cmds.yml)
- [.ruff.toml](.ruff.toml)
- [boards/nxp/frdm_mcxe247/frdm_mcxe247.dts](boards/nxp/frdm_mcxe247/frdm_mcxe247.dts)
- [boards/nxp/frdm_mcxw23/frdm_mcxw23_common.dtsi](boards/nxp/frdm_mcxw23/frdm_mcxw23_common.dtsi)
- [boards/nxp/frdm_mcxw70/frdm_mcxw70.dts](boards/nxp/frdm_mcxw70/frdm_mcxw70.dts)
- [boards/nxp/frdm_mcxw71/frdm_mcxw71.dts](boards/nxp/frdm_mcxw71/frdm_mcxw71.dts)
- [boards/nxp/frdm_mcxw72/frdm_mcxw72.dts](boards/nxp/frdm_mcxw72/frdm_mcxw72.dts)
- [boards/nxp/lpcxpresso55s16/lpcxpresso55s16_common.dtsi](boards/nxp/lpcxpresso55s16/lpcxpresso55s16_common.dtsi)
- [boards/nxp/lpcxpresso55s28/lpcxpresso55s28_common.dtsi](boards/nxp/lpcxpresso55s28/lpcxpresso55s28_common.dtsi)
- [boards/nxp/lpcxpresso55s69/lpcxpresso55s69.dtsi](boards/nxp/lpcxpresso55s69/lpcxpresso55s69.dtsi)
- [boards/nxp/mcxw23_evk/mcxw23_evk_common.dtsi](boards/nxp/mcxw23_evk/mcxw23_evk_common.dtsi)
- [boards/nxp/mcxw72_evk/mcxw72_evk.dts](boards/nxp/mcxw72_evk/mcxw72_evk.dts)
- [boards/nxp/mimxrt1040_evk/mimxrt1040_evk.dts](boards/nxp/mimxrt1040_evk/mimxrt1040_evk.dts)
- [boards/nxp/mimxrt1050_evk/mimxrt1050_evk.dtsi](boards/nxp/mimxrt1050_evk/mimxrt1050_evk.dtsi)
- [boards/nxp/mimxrt1050_evk/mimxrt1050_evk_mimxrt1052_hyperflash.dts](boards/nxp/mimxrt1050_evk/mimxrt1050_evk_mimxrt1052_hyperflash.dts)
- [boards/nxp/mimxrt1060_evk/mimxrt1060_evk_mimxrt1062_hyperflash.dts](boards/nxp/mimxrt1060_evk/mimxrt1060_evk_mimxrt1062_hyperflash.dts)
- [boards/nxp/mimxrt1062_fmurt6/mimxrt1062_fmurt6.dts](boards/nxp/mimxrt1062_fmurt6/mimxrt1062_fmurt6.dts)
- [boards/nxp/mimxrt1160_evk/mimxrt1160_evk.dtsi](boards/nxp/mimxrt1160_evk/mimxrt1160_evk.dtsi)
- [boards/nxp/mimxrt1170_evk/mimxrt1170_evk.dtsi](boards/nxp/mimxrt1170_evk/mimxrt1170_evk.dtsi)
- [boards/nxp/mimxrt1170_evk/mimxrt1170_evk_mimxrt1176_cm7.dts](boards/nxp/mimxrt1170_evk/mimxrt1170_evk_mimxrt1176_cm7.dts)
- [boards/nxp/mimxrt1170_evk/mimxrt1170_evk_mimxrt1176_cm7_B.overlay](boards/nxp/mimxrt1170_evk/mimxrt1170_evk_mimxrt1176_cm7_B.overlay)
- [boards/nxp/mimxrt595_evk/mimxrt595_evk_mimxrt595s_cm33.dts](boards/nxp/mimxrt595_evk/mimxrt595_evk_mimxrt595s_cm33.dts)
- [boards/nxp/mimxrt685_evk/mimxrt685_evk_mimxrt685s_cm33.dts](boards/nxp/mimxrt685_evk/mimxrt685_evk_mimxrt685s_cm33.dts)
- [boards/nxp/rd_rw612_bga/rd_rw612_bga.dtsi](boards/nxp/rd_rw612_bga/rd_rw612_bga.dtsi)
- [boards/nxp/vmu_rt1170/vmu_rt1170-pinctrl.dtsi](boards/nxp/vmu_rt1170/vmu_rt1170-pinctrl.dtsi)
- [boards/nxp/vmu_rt1170/vmu_rt1170.dtsi](boards/nxp/vmu_rt1170/vmu_rt1170.dtsi)
- [boards/nxp/vmu_rt1170/vmu_rt1170_mimxrt1176_cm4.dts](boards/nxp/vmu_rt1170/vmu_rt1170_mimxrt1176_cm4.dts)
- [boards/nxp/vmu_rt1170/vmu_rt1170_mimxrt1176_cm7.dts](boards/nxp/vmu_rt1170/vmu_rt1170_mimxrt1176_cm7.dts)
- [boards/nxp/vmu_rt1170/vmu_rt1170_mimxrt1176_cm7_defconfig](boards/nxp/vmu_rt1170/vmu_rt1170_mimxrt1176_cm7_defconfig)
- [cmake/modules/python.cmake](cmake/modules/python.cmake)
- [cmake/modules/west.cmake](cmake/modules/west.cmake)
- [doc/develop/application/index.rst](doc/develop/application/index.rst)
- [doc/develop/getting_started/index.rst](doc/develop/getting_started/index.rst)
- [doc/develop/west/manifest.rst](doc/develop/west/manifest.rst)
- [doc/services/storage/nvs/nvs.rst](doc/services/storage/nvs/nvs.rst)
- [doc/services/storage/zms/zms.rst](doc/services/storage/zms/zms.rst)
- [drivers/flash/flash_mcux_flexspi_hyperflash.c](drivers/flash/flash_mcux_flexspi_hyperflash.c)
- [drivers/flash/flash_mcux_flexspi_nor.c](drivers/flash/flash_mcux_flexspi_nor.c)
- [drivers/ieee802154/Kconfig.mcxw](drivers/ieee802154/Kconfig.mcxw)
- [drivers/ieee802154/ieee802154_mcxw.c](drivers/ieee802154/ieee802154_mcxw.c)
- [drivers/ieee802154/ieee802154_mcxw_utils.c](drivers/ieee802154/ieee802154_mcxw_utils.c)
- [dts/bindings/misc/nxp,mcxw-hw-params.yaml](dts/bindings/misc/nxp,mcxw-hw-params.yaml)
- [dts/bindings/mtd/nxp,imx-flexspi-hyperflash.yaml](dts/bindings/mtd/nxp,imx-flexspi-hyperflash.yaml)
- [dts/bindings/mtd/nxp,imx-flexspi-nor.yaml](dts/bindings/mtd/nxp,imx-flexspi-nor.yaml)
- [dts/bindings/mtd/nxp,mcxw-ifr.yaml](dts/bindings/mtd/nxp,mcxw-ifr.yaml)
- [include/zephyr/kvss/nvs.h](include/zephyr/kvss/nvs.h)
- [include/zephyr/kvss/zms.h](include/zephyr/kvss/zms.h)
- [samples/net/openthread/shell/README.rst](samples/net/openthread/shell/README.rst)
- [samples/net/openthread/shell/boards/frdm_mcxw70.conf](samples/net/openthread/shell/boards/frdm_mcxw70.conf)
- [samples/net/openthread/shell/boards/frdm_mcxw70.overlay](samples/net/openthread/shell/boards/frdm_mcxw70.overlay)
- [samples/net/openthread/shell/boards/frdm_mcxw71.conf](samples/net/openthread/shell/boards/frdm_mcxw71.conf)
- [samples/net/openthread/shell/boards/frdm_mcxw71.overlay](samples/net/openthread/shell/boards/frdm_mcxw71.overlay)
- [samples/net/openthread/shell/boards/frdm_mcxw72.conf](samples/net/openthread/shell/boards/frdm_mcxw72.conf)
- [samples/net/openthread/shell/boards/mcxw72_evk.conf](samples/net/openthread/shell/boards/mcxw72_evk.conf)
- [samples/net/openthread/shell/sample.yaml](samples/net/openthread/shell/sample.yaml)
- [samples/subsys/kvss/kvss.rst](samples/subsys/kvss/kvss.rst)
- [samples/subsys/kvss/nvs/CMakeLists.txt](samples/subsys/kvss/nvs/CMakeLists.txt)
- [samples/subsys/kvss/nvs/Kconfig](samples/subsys/kvss/nvs/Kconfig)
- [samples/subsys/kvss/nvs/README.rst](samples/subsys/kvss/nvs/README.rst)
- [samples/subsys/kvss/nvs/boards/b_u585i_iot02a.overlay](samples/subsys/kvss/nvs/boards/b_u585i_iot02a.overlay)
- [samples/subsys/kvss/nvs/boards/disco_l475_iot1.overlay](samples/subsys/kvss/nvs/boards/disco_l475_iot1.overlay)
- [samples/subsys/kvss/nvs/boards/esp32_devkitc_procpu.conf](samples/subsys/kvss/nvs/boards/esp32_devkitc_procpu.conf)
- [samples/subsys/kvss/nvs/src/main.c](samples/subsys/kvss/nvs/src/main.c)
- [samples/subsys/kvss/zms/src/main.c](samples/subsys/kvss/zms/src/main.c)
- [samples/subsys/kvss/zms/zms_cycle_count/CMakeLists.txt](samples/subsys/kvss/zms/zms_cycle_count/CMakeLists.txt)
- [samples/subsys/kvss/zms/zms_cycle_count/README.rst](samples/subsys/kvss/zms/zms_cycle_count/README.rst)
- [samples/subsys/kvss/zms/zms_cycle_count/prj.conf](samples/subsys/kvss/zms/zms_cycle_count/prj.conf)
- [samples/subsys/kvss/zms/zms_cycle_count/sample.yaml](samples/subsys/kvss/zms/zms_cycle_count/sample.yaml)
- [samples/subsys/kvss/zms/zms_cycle_count/src/main.c](samples/subsys/kvss/zms/zms_cycle_count/src/main.c)
- [scripts/west_commands/build.py](scripts/west_commands/build.py)
- [scripts/west_commands/build_helpers.py](scripts/west_commands/build_helpers.py)
- [scripts/west_commands/export.py](scripts/west_commands/export.py)
- [scripts/west_commands/flash.py](scripts/west_commands/flash.py)
- [scripts/west_commands/run_common.py](scripts/west_commands/run_common.py)
- [scripts/west_commands/sdk.py](scripts/west_commands/sdk.py)
- [scripts/west_commands/sign.py](scripts/west_commands/sign.py)
- [scripts/west_commands/tests/conftest.py](scripts/west_commands/tests/conftest.py)
- [scripts/west_commands/tests/test_build.py](scripts/west_commands/tests/test_build.py)
- [scripts/west_commands/tests/west_build/test_dir_fmt.py](scripts/west_commands/tests/west_build/test_dir_fmt.py)
- [scripts/west_commands/zcmake.py](scripts/west_commands/zcmake.py)
- [soc/raspberrypi/rpi_pico/rp2350/Kconfig](soc/raspberrypi/rpi_pico/rp2350/Kconfig)
- [subsys/kvss/nvs/nvs.c](subsys/kvss/nvs/nvs.c)
- [subsys/kvss/nvs/nvs_priv.h](subsys/kvss/nvs/nvs_priv.h)
- [subsys/kvss/zms/Kconfig](subsys/kvss/zms/Kconfig)
- [subsys/kvss/zms/zms.c](subsys/kvss/zms/zms.c)
- [subsys/kvss/zms/zms_priv.h](subsys/kvss/zms/zms_priv.h)
- [subsys/secure_storage/src/its/store/zms.c](subsys/secure_storage/src/its/store/zms.c)
- [subsys/settings/Kconfig](subsys/settings/Kconfig)
- [subsys/settings/include/settings/settings_nvs.h](subsys/settings/include/settings/settings_nvs.h)
- [subsys/settings/include/settings/settings_zms.h](subsys/settings/include/settings/settings_zms.h)
- [subsys/settings/src/settings_nvs.c](subsys/settings/src/settings_nvs.c)
- [subsys/settings/src/settings_zms.c](subsys/settings/src/settings_zms.c)
- [tests/subsys/fs/littlefs/boards/mimxrt1050_evk_mimxrt1052_hyperflash.overlay](tests/subsys/fs/littlefs/boards/mimxrt1050_evk_mimxrt1052_hyperflash.overlay)
- [tests/subsys/kvss/nvs/boards/native_sim_gc_pack.overlay](tests/subsys/kvss/nvs/boards/native_sim_gc_pack.overlay)
- [tests/subsys/kvss/nvs/src/main.c](tests/subsys/kvss/nvs/src/main.c)
- [tests/subsys/kvss/nvs/testcase.yaml](tests/subsys/kvss/nvs/testcase.yaml)
- [tests/subsys/kvss/zms/boards/qemu_x86_mcxw71.overlay](tests/subsys/kvss/zms/boards/qemu_x86_mcxw71.overlay)
- [tests/subsys/kvss/zms/prj.conf](tests/subsys/kvss/zms/prj.conf)
- [tests/subsys/kvss/zms/src/main.c](tests/subsys/kvss/zms/src/main.c)
- [tests/subsys/kvss/zms/testcase.yaml](tests/subsys/kvss/zms/testcase.yaml)

</details>



This document describes Zephyr's firmware update mechanisms and flash storage management. It covers the integration of the MCUboot bootloader for secure boot and image swapping, the hawkBit library for firmware-over-the-air (FOTA) updates via HTTP, and the flash_map abstraction layer for managing flash partitions. For build system integration details, see [Build System and Configuration](#2). For bootloader-specific implementation details, see [MCUboot Bootloader Integration](#9.1).

## Overview

Zephyr provides a comprehensive firmware update infrastructure that supports:
- **Secure Boot and Image Management**: MCUboot bootloader validates and swaps application images.
- **Over-the-Air Updates**: hawkBit DDI (Direct Device Integration) client polls update servers.
- **Flash Abstraction**: `flash_map` provides partition management independent of underlying flash drivers [subsys/storage/flash_map/Kconfig:1-10]().
- **Progressive Updates**: Images can be written incrementally using `stream_flash` to accommodate constrained memory [subsys/mgmt/hawkbit/hawkbit.c:146-158]().
- **Non-Volatile Storage**: Subsystems like NVS (Non-Volatile Storage) and ZMS (Zephyr Memory Storage) provide wear-leveled key-value storage [subsys/kvss/nvs/nvs.c:1-6](), [subsys/kvss/zms/zms.c:1-7]().

```mermaid
graph TB
    subgraph "Update Sources"
        HAWKBIT["hawkBit Server<br/>HTTP DDI API"]
        MCUMGR["MCUmgr<br/>Serial/UDP/BLE"]
        CUSTOM["Custom Update<br/>Application"]
    end
    
    subgraph "Update Management Layer"
        HAWKBIT_CLIENT["hawkBit Client<br/>subsys/mgmt/hawkbit"]
        IMG_MGMT["Image Management<br/>IMG_MANAGER"]
        SETTINGS["Settings Subsystem<br/>Action ID Storage"]
    end
    
    subgraph "Flash Abstraction"
        FLASH_MAP["flash_map<br/>subsys/storage/flash_map"]
        STREAM_FLASH["stream_flash<br/>Progressive Write"]
        FLASH_IMG["flash_img_context<br/>Image Context"]
    end
    
    subgraph "Flash Partitions"
        BOOT["MCUboot<br/>bootloader/mcuboot"]
        PRIMARY["Primary Slot<br/>slot0_partition"]
        SECONDARY["Secondary Slot<br/>slot1_partition"]
        STORAGE["Storage Area<br/>settings storage"]
    end
    
    subgraph "Flash Drivers"
        FLASH_DRV["Flash Device Driver<br/>drivers/flash"]
        QSPI["QSPI/OSPI<br/>External Flash"]
        INTERNAL["Internal Flash<br/>SOC Flash"]
    end
    
    HAWKBIT -->|"Download Artifact"| HAWKBIT_CLIENT
    MCUMGR -->|"Upload Image"| IMG_MGMT
    CUSTOM --> FLASH_MAP
    
    HAWKBIT_CLIENT -->|"Write Chunks"| STREAM_FLASH
    IMG_MGMT --> FLASH_IMG
    HAWKBIT_CLIENT -->|"Store action_id"| SETTINGS
    
    STREAM_FLASH --> FLASH_MAP
    FLASH_IMG --> FLASH_MAP
    SETTINGS --> FLASH_MAP
    
    FLASH_MAP -->|"Map Partition"| PRIMARY
    FLASH_MAP -->|"Map Partition"| SECONDARY
    FLASH_MAP -->|"Map Partition"| STORAGE
    
    PRIMARY --> FLASH_DRV
    SECONDARY --> FLASH_DRV
    STORAGE --> FLASH_DRV
    BOOT -.->|"Validate & Swap"| PRIMARY
    BOOT -.->|"Validate & Swap"| SECONDARY
    
    FLASH_DRV --> QSPI
    FLASH_DRV --> INTERNAL
```

Sources: [subsys/mgmt/hawkbit/hawkbit.c:1-40](), [subsys/storage/flash_map/Kconfig:1-48](), [include/zephyr/storage/flash_map.h:1-20]()

## Firmware Update Workflow

The typical firmware update process in Zephyr follows this sequence:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant HB as "hawkBit Client<br/>hawkbit_context"
    participant Stream as "stream_flash"
    participant FMap as "flash_map"
    participant Flash as "Flash Driver"
    participant Boot as "MCUboot"
    
    App->>HB: hawkbit_autohandler()
    HB->>HB: Probe Server<br/>hawkbit_probe()
    HB->>HB: Check Deployment
    
    alt Update Available
        HB->>Stream: stream_flash_init()
        loop Download Chunks
            HB->>HB: HTTP GET chunk
            HB->>Stream: stream_flash_buffered_write()
            Stream->>FMap: flash_area_write()
            FMap->>Flash: flash_write()
        end
        HB->>HB: Verify SHA256
        HB->>Boot: boot_request_upgrade()
        HB->>App: sys_reboot()
    end
    
    Note over Boot: On Reboot
    Boot->>FMap: flash_area_open(SLOT0)
    Boot->>FMap: flash_area_open(SLOT1)
    Boot->>Boot: Validate Images
    Boot->>Flash: Swap Images
    Boot->>App: Jump to Primary
```

Sources: [subsys/mgmt/hawkbit/hawkbit.c:128-177](), [subsys/mgmt/hawkbit/hawkbit.c:464-530]()

## State Machine Architecture

The hawkBit client manages the update lifecycle via a state machine [subsys/mgmt/hawkbit/hawkbit.c:1300-1500]():

| State | Purpose | Key Functions |
|-------|---------|---------------|
| `S_HAWKBIT_START` | Initialize context, device ID | `hawkbit_device_id_get()` |
| `S_HAWKBIT_HTTP` | Establish HTTP connection | `start_http_client()` |
| `S_HAWKBIT_PROBE` | Poll base resource for actions | `hawkbit_probe()` |
| `S_HAWKBIT_DOWNLOAD` | Download firmware artifacts | `hawkbit_download()` |
| `S_HAWKBIT_TERMINATE` | Clean up, trigger reboot | `hawkbit_terminate()` |

Sources: [subsys/mgmt/hawkbit/hawkbit.c:165-177](), [subsys/mgmt/hawkbit/hawkbit.c:1300-1500]()

## Flash Storage Subsystems

Zephyr provides multiple high-level storage abstractions for managing data on flash devices:

### Non-Volatile Storage (NVS)
NVS is a wear-leveled key-value storage system designed for small chunks of data like configuration settings. It uses a circular buffer of sectors to distribute erase cycles [subsys/kvss/nvs/nvs.c:1-20]().

### Zephyr Memory Storage (ZMS)
ZMS is a modern key-value storage system supporting 64-bit IDs and enhanced lookup caching [include/zephyr/kvss/zms.h:105-109](). It uses Allocation Table Entries (ATEs) to track data stored in sectors [subsys/kvss/zms/zms.c:46-54]().

```mermaid
graph LR
    subgraph "ZMS Code Entity Space"
        ZMS_FS["struct zms_fs"]
        ZMS_MOUNT["zms_mount()"]
        ZMS_WRITE["zms_write()"]
        ZMS_CACHE["zms_lookup_cache_rebuild()"]
    end
    
    subgraph "NVS Code Entity Space"
        NVS_FS["struct nvs_fs"]
        NVS_MOUNT["nvs_mount()"]
        NVS_WRITE["nvs_write()"]
    end

    ZMS_FS --> ZMS_MOUNT
    ZMS_MOUNT --> ZMS_CACHE
    ZMS_WRITE --> ZMS_FS
    
    NVS_FS --> NVS_MOUNT
    NVS_MOUNT --> NVS_WRITE
```

Sources: [subsys/kvss/zms/zms.c:136-150](), [subsys/kvss/nvs/nvs.c:41-49](), [include/zephyr/kvss/zms.h:46-88]()

## Flash Partition Management

Flash partitions are defined in devicetree and accessed through the `flash_map` API. Partitions such as `slot0_partition` (Primary) and `slot1_partition` (Secondary) are standard for dual-slot update schemes [subsys/mgmt/hawkbit/hawkbit.c:54-55]().

| Function | Purpose |
|----------|---------|
| `flash_area_open()` | Retrieve a handle to a flash partition by ID [include/zephyr/storage/flash_map.h:138-143](). |
| `flash_area_read()` | Read data from a partition [include/zephyr/storage/flash_map.h:154-160](). |
| `flash_area_write()` | Write data to a partition [include/zephyr/storage/flash_map.h:172-178](). |
| `flash_area_erase()` | Erase sectors within a partition [include/zephyr/storage/flash_map.h:188-193](). |

Sources: [include/zephyr/storage/flash_map.h:138-193](), [subsys/mgmt/hawkbit/hawkbit.c:54-55]()

## Build System Integration for Signing

Firmware images must be signed before deployment to be accepted by MCUboot. The `west sign` command automates this by invoking tools like `imgtool` or vendor-specific signers [scripts/west_commands/sign.py:27-41]().

| Tool | Description |
|------|-------------|
| `rimage` | Used for signing audio DSP and Intel-specific images [scripts/west_commands/sign.py:44-59](). |
| `silabs_commander` | Used for signing Silabs SiWx91x binaries [scripts/west_commands/sign.py:60-79](). |
| `picotool` | Used for Raspberry Pi RP2-series signing [scripts/west_commands/sign.py:104-106](). |

Sources: [scripts/west_commands/sign.py:81-115](), [scripts/west_commands/build.py:1-20]()

## Configuration and Runtime Settings

The hawkBit client persists its state (such as the last processed `action_id`) using the Settings subsystem [subsys/mgmt/hawkbit/hawkbit.c:85-100]().

| Key | Value Type | Purpose |
|-----|------------|---------|
| `hawkbit/action_id` | `int32_t` | Last processed deployment action ID [subsys/mgmt/hawkbit/hawkbit.c:282-285](). |
| `hawkbit/server_addr` | `char[]` | Server IP or hostname [subsys/mgmt/hawkbit/hawkbit.c:292-295](). |
| `hawkbit/ddi_token` | `char[]` | Security token for authentication [subsys/mgmt/hawkbit/hawkbit.c:302-305](). |

Sources: [subsys/mgmt/hawkbit/hawkbit.c:282-312](), [subsys/mgmt/hawkbit/Kconfig:29-80]()

---
For details on specific implementations, see:
- [MCUboot Bootloader Integration](#9.1)
- [Hawkbit FOTA System](#9.2)
- [Flash Partitioning and Storage](#9.3)

---

