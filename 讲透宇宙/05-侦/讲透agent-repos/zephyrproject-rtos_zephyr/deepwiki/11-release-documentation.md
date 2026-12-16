<!-- source: DeepWiki mcp.deepwiki.com · repo zephyrproject-rtos/zephyr · page 11 Release Documentation · fetched 2026-11-19 -->

# Release Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [arch/xtensa/Kconfig](arch/xtensa/Kconfig)
- [arch/xtensa/core/CMakeLists.txt](arch/xtensa/core/CMakeLists.txt)
- [arch/xtensa/core/fatal.c](arch/xtensa/core/fatal.c)
- [arch/xtensa/core/gen_zsr.py](arch/xtensa/core/gen_zsr.py)
- [arch/xtensa/core/mpu/mpu_core.c](arch/xtensa/core/mpu/mpu_core.c)
- [arch/xtensa/core/mpu/mpu_regions.c](arch/xtensa/core/mpu/mpu_regions.c)
- [arch/xtensa/core/vector_handlers.c](arch/xtensa/core/vector_handlers.c)
- [arch/xtensa/core/xtensa_asm2_util.S](arch/xtensa/core/xtensa_asm2_util.S)
- [arch/xtensa/core/xtensa_backtrace.c](arch/xtensa/core/xtensa_backtrace.c)
- [arch/xtensa/include/xtensa_exc.h](arch/xtensa/include/xtensa_exc.h)
- [doc/build/dts/bindings-upstream.rst](doc/build/dts/bindings-upstream.rst)
- [doc/kernel/services/smp/smp.rst](doc/kernel/services/smp/smp.rst)
- [doc/releases/migration-guide-4.4.rst](doc/releases/migration-guide-4.4.rst)
- [doc/releases/migration-guide-4.5.rst](doc/releases/migration-guide-4.5.rst)
- [doc/releases/release-notes-4.4.rst](doc/releases/release-notes-4.4.rst)
- [doc/releases/release-notes-4.5.rst](doc/releases/release-notes-4.5.rst)
- [doc/security/vulnerabilities.rst](doc/security/vulnerabilities.rst)
- [doc/security/vulnerabilities/2017.rst](doc/security/vulnerabilities/2017.rst)
- [doc/security/vulnerabilities/2019.rst](doc/security/vulnerabilities/2019.rst)
- [doc/security/vulnerabilities/2020.rst](doc/security/vulnerabilities/2020.rst)
- [doc/security/vulnerabilities/2021.rst](doc/security/vulnerabilities/2021.rst)
- [doc/security/vulnerabilities/2022.rst](doc/security/vulnerabilities/2022.rst)
- [doc/security/vulnerabilities/2023.rst](doc/security/vulnerabilities/2023.rst)
- [doc/security/vulnerabilities/2024.rst](doc/security/vulnerabilities/2024.rst)
- [doc/security/vulnerabilities/2025.rst](doc/security/vulnerabilities/2025.rst)
- [doc/services/connectivity/networking/net_config_guide.rst](doc/services/connectivity/networking/net_config_guide.rst)
- [drivers/audio/Kconfig.dmic_infineon](drivers/audio/Kconfig.dmic_infineon)
- [drivers/audio/dmic_ambiq_pdm.c](drivers/audio/dmic_ambiq_pdm.c)
- [drivers/audio/dmic_infineon.c](drivers/audio/dmic_infineon.c)
- [drivers/audio/dmic_mcux.c](drivers/audio/dmic_mcux.c)
- [drivers/audio/dmic_nrfx_pdm.c](drivers/audio/dmic_nrfx_pdm.c)
- [drivers/audio/dmic_nxp_micfil.c](drivers/audio/dmic_nxp_micfil.c)
- [drivers/video/CMakeLists.txt](drivers/video/CMakeLists.txt)
- [drivers/video/Kconfig](drivers/video/Kconfig)
- [drivers/video/Kconfig.arducam_mega](drivers/video/Kconfig.arducam_mega)
- [drivers/video/Kconfig.hm01b0](drivers/video/Kconfig.hm01b0)
- [drivers/video/Kconfig.imx219](drivers/video/Kconfig.imx219)
- [drivers/video/Kconfig.sw_generator](drivers/video/Kconfig.sw_generator)
- [drivers/video/hm01b0.c](drivers/video/hm01b0.c)
- [drivers/video/hm0360.c](drivers/video/hm0360.c)
- [drivers/video/imx219.c](drivers/video/imx219.c)
- [drivers/video/imx335.c](drivers/video/imx335.c)
- [drivers/video/ov5640.c](drivers/video/ov5640.c)
- [drivers/video/ov767x.c](drivers/video/ov767x.c)
- [drivers/video/video_arducam_mega.c](drivers/video/video_arducam_mega.c)
- [drivers/video/video_common.c](drivers/video/video_common.c)
- [drivers/video/video_ctrls.c](drivers/video/video_ctrls.c)
- [drivers/video/video_ctrls.h](drivers/video/video_ctrls.h)
- [drivers/video/video_emul_imager.c](drivers/video/video_emul_imager.c)
- [drivers/video/video_mcux_csi.c](drivers/video/video_mcux_csi.c)
- [drivers/video/video_stm32_dcmi.c](drivers/video/video_stm32_dcmi.c)
- [drivers/video/video_stm32_dcmipp.c](drivers/video/video_stm32_dcmipp.c)
- [drivers/video/video_sw_generator.c](drivers/video/video_sw_generator.c)
- [drivers/video/video_sw_generator_input/color_bar.jpg](drivers/video/video_sw_generator_input/color_bar.jpg)
- [drivers/video/video_sw_generator_input/color_bar.png](drivers/video/video_sw_generator_input/color_bar.png)
- [drivers/video/video_sw_generator_input/color_bar_hflip.jpg](drivers/video/video_sw_generator_input/color_bar_hflip.jpg)
- [drivers/video/video_sw_generator_input/color_bar_hflip.png](drivers/video/video_sw_generator_input/color_bar_hflip.png)
- [dts/bindings/video/arducam,mega.yaml](dts/bindings/video/arducam,mega.yaml)
- [dts/bindings/video/ovti,ov7670.yaml](dts/bindings/video/ovti,ov7670.yaml)
- [dts/bindings/video/ovti,ov7675.yaml](dts/bindings/video/ovti,ov7675.yaml)
- [dts/bindings/video/sony,imx219.yaml](dts/bindings/video/sony,imx219.yaml)
- [include/zephyr/arch/xtensa/atomic_xtensa.h](include/zephyr/arch/xtensa/atomic_xtensa.h)
- [include/zephyr/arch/xtensa/mpu.h](include/zephyr/arch/xtensa/mpu.h)
- [include/zephyr/audio/dmic.h](include/zephyr/audio/dmic.h)
- [include/zephyr/drivers/video-controls.h](include/zephyr/drivers/video-controls.h)
- [include/zephyr/drivers/video.h](include/zephyr/drivers/video.h)
- [include/zephyr/drivers/video/arducam_mega.h](include/zephyr/drivers/video/arducam_mega.h)
- [include/zephyr/sys/set.h](include/zephyr/sys/set.h)
- [include/zephyr/video/video.h](include/zephyr/video/video.h)
- [kernel/usage.c](kernel/usage.c)
- [lib/utils/CMakeLists.txt](lib/utils/CMakeLists.txt)
- [lib/utils/set.c](lib/utils/set.c)
- [samples/drivers/video/capture/CMakeLists.txt](samples/drivers/video/capture/CMakeLists.txt)
- [samples/drivers/video/capture/Kconfig](samples/drivers/video/capture/Kconfig)
- [samples/drivers/video/capture/src/main.c](samples/drivers/video/capture/src/main.c)
- [samples/drivers/video/capture/src/transform.h](samples/drivers/video/capture/src/transform.h)
- [soc/cdns/sample_controller32/include/xtensa-sample-controller32.ld](soc/cdns/sample_controller32/include/xtensa-sample-controller32.ld)
- [soc/cdns/sample_controller32/mpu.c](soc/cdns/sample_controller32/mpu.c)
- [tests/drivers/video/api/CMakeLists.txt](tests/drivers/video/api/CMakeLists.txt)
- [tests/drivers/video/api/src/video_common.c](tests/drivers/video/api/src/video_common.c)
- [tests/drivers/video/api/src/video_formats.c](tests/drivers/video/api/src/video_formats.c)
- [tests/drivers/video/test_pattern/src/main.c](tests/drivers/video/test_pattern/src/main.c)

</details>



## Purpose and Scope

This page documents the Zephyr RTOS release documentation system, which provides version-specific information about features, changes, and migration requirements for each Zephyr release. Release documentation consists of two complementary components:

1.  **Release Notes**: Highlight new features, enhancements, security fixes, and additions.
2.  **Migration Guides**: Detail breaking changes and required code modifications when upgrading.

For information about the build system and CI/CD infrastructure that supports releases, see [Build System and Configuration](#2). For documentation about West meta-tool version management, see [West Manifest and Module Dependencies](#1.1).

---

## Release Documentation Structure

### Documentation Types and Their Purposes

```mermaid
graph TB
    subgraph "Release Documentation Ecosystem"
        RELEASE["Release X.Y.Z"]
        
        subgraph "Release Notes"
            RN_MAJOR["Major Enhancements<br/>New Features"]
            RN_SECURITY["Security Vulnerabilities<br/>CVE Listings"]
            RN_API["New APIs<br/>Deprecated APIs"]
            RN_BOARDS["New Boards<br/>New Shields"]
            RN_DRIVERS["New Drivers<br/>New Samples"]
        end
        
        subgraph "Migration Guide"
            MG_BREAKING["Breaking Changes<br/>by Subsystem"]
            MG_BUILD["Build System Changes"]
            MG_API["API Removals<br/>Replacements"]
            MG_CONFIG["Kconfig Changes"]
            MG_DTS["DeviceTree Changes"]
        end
        
        subgraph "Documentation Files"
            RN_FILE["doc/releases/release-notes-X.Y.rst"]
            MG_FILE["doc/releases/migration-guide-X.Y.rst"]
        end
    end
    
    RELEASE --> RN_MAJOR
    RELEASE --> MG_BREAKING
    
    RN_MAJOR --> RN_FILE
    RN_SECURITY --> RN_FILE
    RN_API --> RN_FILE
    RN_BOARDS --> RN_FILE
    RN_DRIVERS --> RN_FILE
    
    MG_BREAKING --> MG_FILE
    MG_BUILD --> MG_FILE
    MG_API --> MG_FILE
    MG_CONFIG --> MG_FILE
    MG_DTS --> MG_FILE
    
    RN_FILE -.references.-> MG_FILE
    MG_FILE -.references.-> RN_FILE
```

**Sources**: [doc/releases/release-notes-4.4.rst:4-25](), [doc/releases/migration-guide-4.4.rst:4-18]()

---

## Release Notes Structure

### Content Organization

Release notes files follow a standardized structure defined at the top of each file. The file begins with metadata directives and a reference anchor.

| Section | Purpose | Content Type |
| :--- | :--- | :--- |
| Security Vulnerability Related | CVE listings with links to advisories | Security fixes |
| API Changes | Removed, deprecated, and new APIs | Code interface changes |
| New Boards | Hardware platforms added | Board support |
| New Shields | Add-on hardware support | Shield definitions |
| New Drivers | Device driver additions | Driver implementations |
| New Samples | Example applications | Sample code |
| DeviceTree | DT macro additions | Hardware description |
| Libraries/Subsystems | Per-subsystem enhancements | Feature additions |

**Sources**: [doc/releases/release-notes-4.4.rst:124-290](), [doc/releases/release-notes-4.5.rst:41-216]()

### Security Vulnerability Tracking

```mermaid
graph LR
    CVE["CVE Identifier"]
    ADVISORY["Security Advisory"]
    GHSA["GitHub Security Advisory"]
    EMBARGO["Embargo Period"]
    RELEASE["Release Notes"]
    
    CVE --> ADVISORY
    ADVISORY --> GHSA
    CVE --> EMBARGO
    EMBARGO --> RELEASE
    GHSA --> RELEASE
    
    style RELEASE fill:#f9f9f9
```

Security vulnerabilities are documented with CVE identifiers and links to detailed advisories. Vulnerabilities are tracked in `doc/security/vulnerabilities.rst` and cross-referenced in releases.

**Example CVE Documentation Pattern**:
*   `:cve:`2026-0849``: crypto: ATAES132A response length allows stack buffer overflow [doc/security/vulnerabilities.rst:31-34]()
*   `:cve:`2026-1681``: net: Stack Overflow with Ping (to own IP Address) [doc/security/vulnerabilities.rst:112-115]()

**Sources**: [doc/releases/release-notes-4.4.rst:127-162](), [doc/security/vulnerabilities.rst:28-179]()

---

## Migration Guide Structure

### Subsystem-Organized Breaking Changes

Migration guides organize breaking changes by subsystem to help developers identify what needs updating in their applications.

```mermaid
graph TB
    subgraph "Migration Guide Sections"
        BUILD["Build System<br/>CMake, Kconfig changes"]
        KERNEL["Kernel<br/>Core API changes"]
        BOARDS["Boards<br/>Board renames, config changes"]
        DRIVERS["Device Drivers and Devicetree<br/>Driver API changes, DT updates"]
        BT["Bluetooth<br/>Host, Controller, Mesh changes"]
        NET["Networking<br/>Stack changes, protocol updates"]
        OTHER["Other Subsystems<br/>Cellular, Crypto, Flash Map, etc."]
    end
    
    APP["Application Code"]
    
    APP --> BUILD
    APP --> KERNEL
    APP --> BOARDS
    APP --> DRIVERS
    APP --> BT
    APP --> NET
    APP --> OTHER
```

**Sources**: [doc/releases/migration-guide-4.4.rst:29-150](), [doc/releases/migration-guide-4.5.rst:26-117]()

### Change Classification

Each migration guide entry includes the specific API or behavior change and the required developer action. For example, in v4.5.0, `_k_neg_eagain` is renamed to `_errno_neg_egain` as `errno` migrated to `lib/libc/common` [doc/releases/migration-guide-4.5.rst:32-33]().

**Sources**: [doc/releases/migration-guide-4.5.rst:32-45]()

---

## API Change Documentation

### API Lifecycle

```mermaid
graph TB
    subgraph "API Lifecycle"
        NEW["New APIs<br/>Just added"]
        DEPRECATED["Deprecated APIs<br/>Still work, warnings issued"]
        REMOVED["Removed APIs<br/>No longer available"]
    end
    
    subgraph "Documentation Location"
        RN["Release Notes<br/>New and Deprecated"]
        MG["Migration Guide<br/>Removed and Replacements"]
    end
    
    NEW --> RN
    DEPRECATED --> RN
    REMOVED --> MG
    
    DEPRECATED -.future removal.-> REMOVED
```

**Sources**: [doc/releases/release-notes-4.5.rst:56-189](), [doc/releases/migration-guide-4.5.rst:120-130]()

### Deprecated and Removed APIs

In v4.5.0, the `DEVICE_API` macro became mandatory for declaring device driver API instances [doc/releases/migration-guide-4.5.rst:123-125](). Audio codec drivers now use `DEVICE_API(audio_codec, ...)` instead of `struct audio_codec_api` [doc/releases/migration-guide-4.5.rst:150-154]().

**Removed APIs in v4.5.0**:
*   `net_if_ipv4_get_netmask()` [doc/releases/release-notes-4.5.rst:64]()
*   `openthread_start()` [doc/releases/release-notes-4.5.rst:69]()
*   West sign support for `imgtool` [doc/releases/release-notes-4.5.rst:81]()

**Sources**: [doc/releases/release-notes-4.5.rst:56-81](), [doc/releases/migration-guide-4.5.rst:120-157]()

---

## Architecture and Subsystem Updates

### Xtensa MMU and MPU Refactor
Release 4.5.0 introduces major updates to Xtensa memory management. The MPU core implementation in `arch/xtensa/core/mpu/mpu_core.c` manages foreground and background maps [arch/xtensa/core/mpu/mpu_core.c:38-60]().

### Video Subsystem Enhancements
The video driver API in `include/zephyr/drivers/video.h` defines structures for frame formats (`video_format`) and buffer management (`video_buffer`) [include/zephyr/drivers/video.h:71-173](). Common buffer allocation logic is centralized in `drivers/video/video_common.c` [drivers/video/video_common.c:66-94]().

**Sources**: [arch/xtensa/core/mpu/mpu_core.c:31-74](), [include/zephyr/drivers/video.h:146-173](), [drivers/video/video_common.c:156-173]()

---

## Board and Shield Documentation

### Board Rename and Removal Tracking
*   **v4.4.0**: Ai-Thinker `ai_m62_12f` renamed to `ai_m62_12f_kit` [doc/releases/migration-guide-4.4.rst:88-89]().
*   **v4.5.0**: Ezurio `bl54l15u_dvk` removed; users should migrate to `bl54l15_dvk` variants [doc/releases/migration-guide-4.5.rst:103-106]().

### New Board Support
Release 4.4.0 added support for 121 new boards and 31 new shields [doc/releases/release-notes-4.4.rst:115-117]().

---

## Child Pages

For detailed release-specific information, refer to the following pages:

*   [Zephyr 4.3.0 Release](#11.1) — Release features, API changes, and migration requirements.
*   [Zephyr 4.4.0 Release](#11.2) — Migration guide for C17 transition, board renames, and ARM Cortex-M performance updates [doc/releases/release-notes-4.4.rst:39-84]().
*   [Zephyr 4.5.0 Release](#11.3) — Migration guide for `DEVICE_API` requirements, Xtensa MPU refactor, and scheduler CPU mask semantics [doc/releases/migration-guide-4.5.rst:35-130]().

---

## Key Implementation Files

| File | Purpose |
| :--- | :--- |
| [doc/releases/release-notes-4.4.rst]() | 4.4.0 Release Notes |
| [doc/releases/migration-guide-4.4.rst]() | 4.4.0 Migration Guide |
| [doc/releases/release-notes-4.5.rst]() | 4.5.0 Release Notes (Working Draft) |
| [doc/releases/migration-guide-4.5.rst]() | 4.5.0 Migration Guide (Working Draft) |
| [doc/security/vulnerabilities.rst]() | Central Vulnerability Tracking |

**Sources**: [doc/releases/release-notes-4.4.rst:1](), [doc/releases/migration-guide-4.4.rst:1](), [doc/releases/release-notes-4.5.rst:1](), [doc/releases/migration-guide-4.5.rst:1](), [doc/security/vulnerabilities.rst:1]()

---

