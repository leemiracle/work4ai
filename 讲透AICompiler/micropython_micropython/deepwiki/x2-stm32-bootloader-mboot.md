<!-- source: DeepWiki mcp.deepwiki.com · repo micropython/micropython · extra page STM32 Bootloader (mboot) · fetched 2026-11-17 -->

# STM32 Bootloader (mboot)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ports/stm32/i2cslave.c](ports/stm32/i2cslave.c)
- [ports/stm32/i2cslave.h](ports/stm32/i2cslave.h)
- [ports/stm32/mboot/Makefile](ports/stm32/mboot/Makefile)
- [ports/stm32/mboot/README.md](ports/stm32/mboot/README.md)
- [ports/stm32/mboot/adc.c](ports/stm32/mboot/adc.c)
- [ports/stm32/mboot/dfu.h](ports/stm32/mboot/dfu.h)
- [ports/stm32/mboot/fsload.c](ports/stm32/mboot/fsload.c)
- [ports/stm32/mboot/fwupdate.py](ports/stm32/mboot/fwupdate.py)
- [ports/stm32/mboot/gzstream.h](ports/stm32/mboot/gzstream.h)
- [ports/stm32/mboot/main.c](ports/stm32/mboot/main.c)
- [ports/stm32/mboot/mboot.h](ports/stm32/mboot/mboot.h)
- [ports/stm32/mboot/mphalport.h](ports/stm32/mboot/mphalport.h)
- [ports/stm32/mboot/pack.c](ports/stm32/mboot/pack.c)
- [ports/stm32/mboot/pack.h](ports/stm32/mboot/pack.h)
- [ports/stm32/mboot/stm32_memory_n6.ld](ports/stm32/mboot/stm32_memory_n6.ld)
- [ports/stm32/mboot/stm32_sections.ld](ports/stm32/mboot/stm32_sections.ld)
- [ports/stm32/mboot/ui.c](ports/stm32/mboot/ui.c)
- [ports/stm32/mboot/version.c](ports/stm32/mboot/version.c)
- [ports/stm32/mboot/vfs.h](ports/stm32/mboot/vfs.h)
- [ports/stm32/mboot/vfs_fat.c](ports/stm32/mboot/vfs_fat.c)
- [ports/stm32/mboot/vfs_lfs.c](ports/stm32/mboot/vfs_lfs.c)
- [ports/stm32/mboot/vfs_raw.c](ports/stm32/mboot/vfs_raw.c)

</details>



## Purpose and Scope

`mboot` is a lightweight, custom bootloader designed specifically for MicroPython's STM32 port (supporting families such as STM32F4xx, STM32F7xx, STM32H7xx, and STM32WBxx) [ports/stm32/mboot/README.md:1-10](). It provides a dual-interface firmware update mechanism via USB DFU (Device Firmware Upgrade) and a custom I2C slave protocol, alongside filesystem-based firmware loading (`.dfu.gz`) supporting FAT, LittleFS v1/v2, and raw storage configurations [ports/stm32/mboot/README.md:4-8](). Furthermore, `mboot` supports cryptographic packing, signing, and encryption (`lib/libhydrogen`) for secure firmware delivery [ports/stm32/mboot/Makefile:19-23]().

Sources: `ports/stm32/mboot/README.md`, `ports/stm32/mboot/Makefile`, `ports/stm32/mboot/main.c`

---

## Architecture and Boot Sequence

`mboot` occupies the lowest region of flash memory (typically starting at `0x08000000`), protecting itself via linker settings while the main application firmware resides at `APPLICATION_ADDR` (e.g., `0x08008000` or higher) [ports/stm32/mboot/README.md:14-19](). 

The bootloader can be invoked via several paths:
1. **Hardware Reset / Button:** Holding the user button (`MICROPY_HW_USRSW_PIN`) during boot cycles through reset modes and forces entry into `mboot` [ports/stm32/mboot/ui.c:141-196]().
2. **Programmatic Entry:** Running `machine.bootloader()` from MicroPython application code [ports/stm32/mboot/README.md:155-157]() triggers a direct jump by loading `r0` with specific control keys [ports/stm32/mboot/README.md:123-143]().

```mermaid
graph TD
    Reset["Hardware Reset or USR Button"] --> CheckButton["ui.c: usrbtn_state()"]
    App["Application machine.bootloader()"] --> LoadR0["Load r0 with MBOOT_INITIAL_R0_KEY"]
    CheckButton -->|Button Active| MbootEntry["mboot Initialization"]
    LoadR0 --> MbootEntry
    MbootEntry --> InitSys["main.c: systick_init()"]
    InitSys --> InitUSB["usbd_core.h: USB DFU Init"]
    InitSys --> InitI2C["i2cslave.h: I2C Slave Init"]
    InitUSB --> DFUState["dfu_context_t Active"]
    InitI2C --> DFUState
```

Sources: `ports/stm32/mboot/README.md`, `ports/stm32/mboot/ui.c`, `ports/stm32/mboot/main.c`, `ports/stm32/mboot/mboot.h`

To enter `mboot` programmatically from application code, the application disables interrupts, configures register `r0` with `0x70ad0000` (optionally bitwise-OR'd with an I2C address or `0x80` to pass data payload elements), loads the Main Stack Pointer (MSP) from `0x08000000`, and branches to the reset vector at `0x08000004` [ports/stm32/mboot/README.md:123-143]().

Sources: `ports/stm32/mboot/README.md`, `ports/stm32/mboot/mboot.h`

---

## USB DFU and I2C Protocols

`mboot` implements a standard-compliant USB DFU protocol stack alongside a custom master-slave I2C interface [ports/stm32/mboot/README.md:4-7](). 

* **USB DFU:** Managed via `dfu_context_t` defined in `ports/stm32/mboot/dfu.h`. It processes control requests such as `DFU_DNLOAD`, `DFU_UPLOAD`, `DFU_GETSTATUS`, and vendor-specific commands like `DFU_CMD_DNLOAD_SET_ADDRESS` and `DFU_CMD_DNLOAD_ERASE` [ports/stm32/mboot/dfu.h:51-83]().
* **I2C Slave:** Handled by `i2c_slave_irq_handler` in `ports/stm32/i2cslave.c`, which decodes incoming master write/read transactions, manages address matching (`I2C_ISR_ADDR`), and drives low-level data transfers (`TXDR`/`RXDR`) [ports/stm32/i2cslave.c:89-120]().

```mermaid
graph TD
    Incoming["Incoming Interface Request"] -->|USB Endpoint Control| DFUReq["dfu.h: DFU Class Requests"]
    Incoming -->|I2C Bus Interrupt| I2CReq["i2cslave.c: i2c_slave_irq_handler"]
    
    DFUReq --> DFUState["dfu_context (dfu_context_t)"]
    I2CReq --> DFUState
    
    DFUState -->|DFU_DNLOAD| FlashWrite["flash.c / hw_write()"]
    DFUState -->|DFU_DNLOAD_ERASE| FlashErase["flash.c / hw_page_erase()"]
    DFUState -->|DFU_UPLOAD| FlashRead["hw_read()"]
```

Sources: `ports/stm32/mboot/dfu.h`, `ports/stm32/i2cslave.c`, `ports/stm32/mboot/main.c`

---

## Filesystem Firmware Loading (`fsload`)

When `MBOOT_FSLOAD` is enabled, `mboot` can scan attached filesystems (FAT, LittleFS v1, LittleFS v2, or raw sectors) for update firmware files (typically `.dfu.gz`) [ports/stm32/mboot/README.md:69-80]().

The firmware loading pipeline executes a two-pass validation and programming sequence implemented in `fsload.c` [ports/stm32/mboot/fsload.c:198-207]().

```mermaid
graph TD
    StartFS["fsload_validate_and_program_file()"] --> OpenPass["Open Firmware Stream (Pass 0 & 1)"]
    OpenPass --> InitStream["input_stream_init()"]
    InitStream --> DecompGZ["gz_stream_init_from_stream()"]
    DecompGZ --> ParseDFU["fsload_program_file()"]
    
    ParseDFU --> CheckHeader["Validate DfuSe Header & CRC32"]
    CheckHeader --> ElementLoop["Parse DFU Target & Elements"]
    
    ElementLoop -->|Pass 0: write_to_flash = false| VerifyOnly["Verify CRC and Structure"]
    ElementLoop -->|Pass 1: write_to_flash = true| EraseAndProgram["do_page_erase() & do_write()"]
    
    VerifyOnly --> Complete["Pass Finished Successfully"]
    EraseAndProgram --> Complete
```

Sources: `ports/stm32/mboot/fsload.c`, `ports/stm32/mboot/mboot.h`, `ports/stm32/mboot/README.md`

### Element Data Structures in RAM
Additional configuration or payload data can be passed to `mboot` from application code or filesystem scripts via a RAM data region located right after the bootloader stack (`ELEM_DATA_START`) [ports/stm32/mboot/mboot.h:35-37](). Data in this region consists of sequential type-length-value elements [ports/stm32/mboot/README.md:144-154]():

* `ELEM_TYPE_END` (`1`): Terminates the element sequence [ports/stm32/mboot/mboot.h:176]().
* `ELEM_TYPE_MOUNT` (`2`): Specifies filesystem mount configurations (`ELEM_MOUNT_FAT`, `ELEM_MOUNT_LFS1`, `ELEM_MOUNT_LFS2`, `ELEM_MOUNT_RAW`) [ports/stm32/mboot/mboot.h:177-187]().
* `ELEM_TYPE_FSLOAD` (`3`): Triggers filesystem load operations [ports/stm32/mboot/mboot.h:178]().
* `ELEM_TYPE_STATUS` (`4`): Conveys status updates [ports/stm32/mboot/mboot.h:179]().

Sources: `ports/stm32/mboot/mboot.h`, `ports/stm32/mboot/README.md`

---

## Packed Firmware Updates and Security

When `MBOOT_ENABLE_PACKING` is set to `1`, `mboot` incorporates cryptographic verification using `libhydrogen` (`lib/libhydrogen/hydrogen.c`) [ports/stm32/mboot/Makefile:163-167](). 

* **Signature Verification:** The function `mboot_pack_handle_full_sig()` computes a cryptographic signature state over incoming memory blocks using `hydro_sign_init()` and `hydro_sign_update()` [ports/stm32/mboot/pack.c:141-160]().
* **Final Verification:** `hydro_sign_final_verify()` validates the full firmware block against the embedded public key (`mboot_pack_sign_public_key`) [ports/stm32/mboot/pack.c:164](). If verification fails, `dfu_context.status` is set to `DFU_STATUS_ERROR_VERIFY` and error code `MBOOT_ERROR_STR_INVALID_SIG_IDX` is raised [ports/stm32/mboot/pack.c:166-168]().
* **Delayed Flash Commit:** To prevent half-flashed corrupted states, the starting bytes of firmware (`firmware_head`) are cached in RAM and only committed to `APPLICATION_ADDR` via `hw_write()` after the entire signature check passes successfully [ports/stm32/mboot/pack.c:70-75, 173-177]().

Sources: `ports/stm32/mboot/pack.c`, `ports/stm32/mboot/Makefile`, `ports/stm32/mboot/dfu.h`

---

## User Interface and State Management

`mboot` features a built-in UI layer (`ui.c`) that controls board LEDs and interprets user button presses during system startup [ports/stm32/mboot/ui.c:30-196](). 

State transitions during DFU operations or filesystem loading invoke `mboot_state_change()` (defaulting to `mboot_state_change_default()`), which updates LED flash patterns (such as `LED0_STATE_SLOW_FLASH` during `MBOOT_STATE_DFU_START`) [ports/stm32/mboot/ui.c:203-208]() to provide visual feedback to the user [ports/stm32/mboot/mboot.h:120-140]().

Sources: `ports/stm32/mboot/ui.c`, `ports/stm32/mboot/mboot.h`

---

