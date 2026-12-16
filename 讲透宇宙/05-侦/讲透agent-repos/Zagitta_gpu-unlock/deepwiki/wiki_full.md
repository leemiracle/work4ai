# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/banner.svg](assets/banner.svg)
- [kernel/gpu_unlock/recipes.c](kernel/gpu_unlock/recipes.c)

</details>



`gpu-unlock` is a pre-driver Linux kernel module designed to restore full-rate FP16, BF16, and TF32 tensor core performance on NVIDIA consumer GeForce RTX 20 (Turing), RTX 30 (Ampere), and RTX 40 (Ada Lovelace) graphics cards [README.md:1-28](). By executing prior to the stock NVIDIA proprietary driver binding to the hardware, the module injects signed SEC2 Booter payloads and applies register configurations to bypass NVIDIA's artificial tensor throughput restriction [README.md:13-18](), [kernel/gpu_unlock/recipes.c:5-24]().

Sources: [README.md:1-28](), [kernel/gpu_unlock/recipes.c:5-24]()

---

## System Purpose and Execution Flow

The module initializes early during the initramfs phase before the `nvidia` kernel module loads [README.md:85-108](). Controlled via kernel command-line parameters such as `gpu_unlock.targets`, `gpu_unlock` scans the PCI bus for supported devices using `next_supported()`, validates target addresses, and dispatches asynchronous unlock transactions across an exclusive work domain (`unlock_domain`) [README.md:95]().

```mermaid
graph TD
    subgraph "Kernel Init Space"
      A["gpu_unlock_init() [kernel/gpu_unlock/main.c:93-122]"] --> B["next_supported() [kernel/gpu_unlock/main.c:32-42]"]
      B --> C{"listed() or all?"}
      C -- "Yes" --> D["async_schedule_domain() [kernel/gpu_unlock/main.c:116]"]
    end
    subgraph "Worker Domain Space"
      D --> E["unlock_one() [kernel/gpu_unlock/main.c:45-58]"]
      E --> F["gpu_unlock_610_unlock() [kernel/gpu_unlock/main.c:51]"]
    end
    style A fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: High-level kernel module initialization and asynchronous dispatch architecture.*

Sources: [README.md:85-108](), [kernel/gpu_unlock/main.c:28-122]()

---

## Hardware Scope and Safety Constraints

Supported hardware families include:
- **Turing (RTX 20):** RTX 2060 through 2080 Ti, Titan RTX (experimental support) [README.md:28]().
- **Ampere (RTX 30):** RTX 3050 through 3090 Ti, including laptop variants (stable, widely tested) [README.md:26]().
- **Ada Lovelace (RTX 40):** RTX 4050 through 4090, including laptop variants (experimental support) [README.md:27]().

Professional workstation and datacenter parts (such as RTX A-series or enterprise accelerators) natively support full-rate operations and are excluded from unlocking [README.md:13-16]().

Safety constraints and operational prerequisites include:
- **Cold Boot Requirement:** The unlock procedure mandates a cold power cycle. Warm reboots leave card state initialized, causing the module to refuse execution.
- **Laptop Power Management:** Laptops must disable dynamic power management (`NVreg_DynamicPowerManagement=0x00`) to prevent the discrete GPU from powering down and wiping the unlock state [README.md:31-34]().
- **Explicit Opt-In:** No action is taken unless explicitly enabled via kernel command-line parameters [README.md:95-108]().

Sources: [README.md:13-38](), [kernel/gpu_unlock/recipes.c:1-143]()

---

## Repository Layout and Component Organization

The repository organizes kernel modules, firmware extraction scripts, distro packaging configurations, and CI/test harnesses into distinct directories.

```mermaid
graph TD
    subgraph "Repository Root"
      R["gpu-unlock repo"] --> K["kernel/gpu_unlock/"]
      R --> F["firmware/"]
      R --> P["packaging/"]
      R --> T["tests/"]
    end
    subgraph "Key Subsystems"
      K --> M["main.c [kernel/gpu_unlock/main.c:1-132]"]
      K --> U["unlock_610.c"]
      F --> AF["fetch_artifacts.py"]
      P --> PKG["Arch / Debian / RPM configs"]
      T --> SH["Kernel shims & adapters"]
    end
    style R fill:none,stroke:#000,stroke-width:2px
    style M fill:none,stroke:#000,stroke-width:2px
```
*Figure 2: Repository layout mapping codebase directories to primary components.*

Sources: [README.md:1-127](), [kernel/gpu_unlock/main.c:1-132]()

---

## Child Pages

For detailed implementation specifics, installation guides, and background history, consult the child pages:
- **[Getting Started and Usage](#1.1)** — Covers distro installations (`make install`, Arch/Debian/RPM packages), DKMS configuration, kernel command-line opt-in parameters (`gpu_unlock.targets`), laptop `NVreg` settings, verification steps via `journalctl` and `lspci`, and troubleshooting refusal messages.
- **[Licensing and Provenance](#1.2)** — Covers the GPL-2.0 kernel module license, NVIDIA-MIT and CMP40HX-MIT third-party licenses, firmware NOTICE provenance for extracted NVIDIA binary assets, and packaging copyright declarations.
- **[Background: How Ampere Was Unlocked](#1.3)** — Details the reverse-engineering narrative documented in `docs/How Ampere was unlocked.md`, covering speed selector discovery, FWSEC/Booter reuse, and how those findings map onto the module's code structure.

Sources: [README.md:1-127]()

---

# Page: Getting Started and Usage

# Getting Started and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug-report.yml](.github/ISSUE_TEMPLATE/bug-report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/unlock-failure.yml](.github/ISSUE_TEMPLATE/unlock-failure.yml)
- [Makefile](Makefile)
- [README.md](README.md)

</details>



## Purpose and Scope

This document details the installation procedures, initramfs integration mechanics, kernel command-line configuration (`gpu_unlock.targets`, `gpu_unlock.resume`), NVreg laptop power management settings, execution constraints, system verification via `journalctl` and `lspci`, and troubleshooting steps for the `gpu-unlock` kernel module [README.md:1-125](), [Makefile:1-152]().

---

## 1. Installation Methods

The project supports native packaging workflows for Arch Linux (`make install-arch`), Debian/Ubuntu (`make install-debian` / `make deb`), and Fedora/RHEL (`make install-rpm`), as well as a direct Dynamic Kernel Module Support (`DKMS`) installation path via `install-dkms` [Makefile:31-145]().

Every build framework fetches pinned NVIDIA artifacts via HTTPS, performs SHA-256 validation, and builds required firmware components locally before deployment [README.md:127-129](), [Makefile:45-61]().

```mermaid
---
title: "Distro Installation Workflows to Code Entities"
---
graph TD
    subgraph NaturalLanguageSpace["User Installation Workflows"]
        A["Auto-Detect Distro"] -->|Calls| B["make install"]
        C["Arch Linux Package"] -->|Calls| D["make install-arch"]
        E["Debian/Ubuntu Package"] -->|Calls| F["make install-deb"]
        G["RPM-based Package"] -->|Calls| H["make install-rpm"]
        I["DKMS Source Deploy"] -->|Calls| J["make install-dkms"]
    end

    subgraph CodeEntitySpace["Makefile Targets & Packaging Scripts"]
        B --> K["Makefile:94"]
        D --> L["packaging/arch/PKGBUILD"]
        F --> M["Makefile:121"]
        H --> N["packaging/rpm/gpu-unlock.spec"]
        J --> O["Makefile:64"]
    end

    Sources: Makefile:31-145
```

### Distro-Specific Targets and DKMS
- **Auto-Detection (`make install`)**: Inspects `/etc/os-release` or `/usr/lib/os-release`, matches distro ID/ID_LIKE, and dispatches to the corresponding installation target [Makefile:94-113]().
- **Arch Linux**: Executes `makepkg -sif` within `packaging/arch` [Makefile:115-119]().
- **Debian / Ubuntu**: Builds source tarballs, invokes `dpkg-buildpackage`, and installs generated `.deb` artifacts [Makefile:121-131]().
- **RPM-based Systems**: Generates source packages, runs `rpmbuild`, and installs resulting RPMs [Makefile:133-145]().
- **DKMS Source Deployment**: Copies module files into `$(DESTDIR)$(DKMSDIR)` and verifies version consistency against `VERSION` and `main.c` [Makefile:64-70]().

Sources: [README.md:85-94](), [Makefile:1-152]()

---

## 2. Initramfs Integration and Boot Flow

To guarantee that `gpu_unlock` executes before the proprietary `nvidia` driver binds target hardware, module files and firmware payloads are injected directly into the initramfs [Makefile:75-88]().

The packaging system provides drop-in configurations for major initramfs generators:
- **mkinitcpio (Arch)**: Installs `/etc/mkinitcpio.conf.d/zz-gpu-unlock.conf` to order `gpu_unlock` before `nvidia` [Makefile:77-78](), [packaging/boot/mkinitcpio.conf:1-16]().
- **initramfs-tools (Debian)**: Installs configuration under `/usr/share/initramfs-tools/modules.d/gpu-unlock.conf` and `init-top` script `packaging/boot/initramfs-tools-init-top` [Makefile:80-84]().
- **Dracut (Fedora/RHEL)**: Places drop-in configuration at `/usr/lib/dracut/dracut.conf.d/gpu-unlock.conf` [Makefile:86-88]().

> **Note on `softdep`**: The codebase explicitly avoids `softdep nvidia pre:` rules because the Linux `kmod` utility honors only the first `softdep nvidia` line encountered, which creates race conditions with packages like `nvidia-utils` [README.md:57-60]().

Sources: [Makefile:75-88](), [packaging/boot/mkinitcpio.conf:1-16]()

---

## 3. Kernel Command-Line Opt-In (`gpu_unlock.targets`)

The module remains completely dormant unless explicitly opted in via the kernel command line [README.md:95](). This parameter-driven opt-in model prevents unintended state changes on non-target hardware.

### Syntax Options
```ini
gpu_unlock.targets=all                          # Target every unbound supported card
gpu_unlock.targets=0000:21:00.0                 # Target a specific PCI address
gpu_unlock.targets=0000:21:00.0,0000:22:00.0    # Target multiple comma-separated addresses
```

Addresses must match full PCI slot identifiers as reported by `lspci -D` (case-insensitive hex digits) [README.md:69-70](). Invalid addresses, unsupported microarchitectures, or mixtures of `all` with specific devices are logged and ignored by the parsing engine [README.md:71]().

Sources: [README.md:95-108]()

---

## 4. NVreg Settings for Laptops and Suspend Notifiers

Laptops present unique challenges because runtime power management can power down the dedicated GPU when idle, which silently resets the unlock [README.md:31-34]().
- **Disabling Dynamic Power Management**: Add `options nvidia NVreg_DynamicPowerManagement=0x00` in `/etc/modprobe.d/` on affected models [README.md:33-34]().
- **Suspend / Resume Notifiers**: The module registers PM notification listeners (`PM_POST_SUSPEND`) to handle power state transitions and trigger `unlock_again` routines if required.

```mermaid
---
title: "Laptop Suspend and Resume Workflow to Code Entities"
---
graph TD
    subgraph NaturalLanguageSpace["Laptop Power Management Flow"]
        A["System Suspend to RAM"] --> B["Power Down dGPU"]
        B --> C["Resume Event Triggered"]
        C --> D["PM_POST_SUSPEND Notifier"]
        D --> E["Execute unlock_again Path"]
    end

    subgraph CodeEntitySpace["Kernel Module Execution"]
        D --> F["kernel/gpu_unlock/main.c"]
        E --> G["gu_lifecycle State Machine"]
    end

    Sources: README.md:31-34, kernel/gpu_unlock/main.c
```

Sources: [README.md:31-34]()

---

## 5. Verification with System Tools

Post-boot validation should be performed using kernel logging and PCI bus inspection utilities [.github/ISSUE_TEMPLATE/bug-report.yml:53](), [.github/ISSUE_TEMPLATE/unlock-failure.yml:41]():

```sh
# Inspect kernel logs for module execution and status messages
journalctl -k -b | grep -i gpu_unlock

# Verify PCI kernel driver binding and capabilities for the target device
lspci -nnk -s 0000:21:00.0
```

Successful execution shows asynchronous targeting, firmware loading sequences, speed selector applications (`SS0`/`SS1` values set), and subsequent release for `nvidia` driver binding [README.md:72-77]().

Sources: [README.md:72-77](), [.github/ISSUE_TEMPLATE/bug-report.yml:53](), [.github/ISSUE_TEMPLATE/unlock-failure.yml:41]()

---

## 6. Troubleshooting Refusal Messages

If the unlock operation encounters abnormal states, specific log diagnostics are written to the kernel ring buffer [.github/ISSUE_TEMPLATE/unlock-failure.yml:17-25]().

```mermaid
---
title: "Operational Refusal States and Mitigations"
---
graph TD
    subgraph NaturalLanguageSpace["Operational Refusal States"]
        A["Module Loaded"] --> B{"Check Conditions"}
        B -->|Warm Reboot Detected| C["Refusal: State Mismatch / Warm Boot"]
        B -->|Driver Bound Previously| D["Refusal: card already initialised since power on"]
        B -->|Firmware Hangs| E["Refusal: Firmware did not stop"]
    end

    subgraph CodeEntitySpace["Kernel Log and Mitigation"]
        C --> F["Skip Target / Abort Unlock"]
        D --> G["Abort Initialization Pipeline"]
        E --> H["Retain DMA Buffers & Require Power Cycle"]
    end

    Sources: README.md:85-106, .github/ISSUE_TEMPLATE/unlock-failure.yml:17-25
```

- **Already-Initialized Devices**: If a driver or BIOS routine has interacted with the card since the last power cycle, the module detects this state and refuses execution with `card already initialised since power on` [README.md:88-90]().
- **Cold-Boot Mandate**: Warm reboots are unsupported; users must perform a full cold power cycle [README.md:85-87]().
- **Firmware Non-Termination**: If embedded firmware fails to halt, the module logs the fault and preserves allocated DMA buffers until the next system power-off [README.md:103-105]().

Sources: [README.md:85-106](), [.github/ISSUE_TEMPLATE/unlock-failure.yml:17-25]()

---

# Page: Licensing and Provenance

# Licensing and Provenance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [debian/gpu-unlock-firmware.lintian-overrides](debian/gpu-unlock-firmware.lintian-overrides)
- [firmware/NOTICE.md](firmware/NOTICE.md)
- [licenses/CMP40HX-MIT.txt](licenses/CMP40HX-MIT.txt)
- [licenses/GPL-2.0.txt](licenses/GPL-2.0.txt)
- [licenses/NVIDIA-MIT.txt](licenses/NVIDIA-MIT.txt)

</details>



## Purpose and Scope
This page details the licensing structure, provenance attribution, and third-party compliance models governing `gpu-unlock`. The codebase combines a GPL-2.0 kernel module, NVIDIA-MIT and CMP40HX-MIT licensed helper metadata, provenance documentation for extracted NVIDIA binary assets via `firmware/NOTICE.md`, and distro-specific packaging compliance overrides.

---

## Module Licensing (GPL-2.0-only)
The primary kernel module components of `gpu-unlock` are distributed under the GNU General Public License version 2.0 (`GPL-2.0-only`). 

The core software terms require that any derivative work containing or derived from the kernel module is licensed as a whole under GPL-2.0, ensuring source availability and redistributability without fee restrictions on the software itself. The complete license text is preserved in `licenses/GPL-2.0.txt` [licenses/GPL-2.0.txt:1-133]().

```mermaid
graph TD
    sub5["debian/copyright"] -->|References| lic2["licenses/GPL-2.0.txt"]
    mod["Core Kernel Module"] -->|LicensedUnder| lic2
    
    classDef default stroke:#000,fill:#fff,stroke-width:1px;
```
*Figure 1: Kernel Module Licensing Mapping*

**Sources:** [licenses/GPL-2.0.txt:1-133]()

---

## Third-Party Licenses: NVIDIA-MIT and CMP40HX-MIT
Certain metadata layouts, helper structures, and Falcon operational patterns are derived from inspected NVIDIA open-source deliverables and reference implementations, carrying specific permissive licenses:

1. **NVIDIA-MIT (`licenses/NVIDIA-MIT.txt`)**: Covers helper metadata layouts and Falcon interaction sequences inspected during loader development, carrying the NVIDIA CORPORATION & AFFILIATES MIT copyright notice [licenses/NVIDIA-MIT.txt:1-22]().
2. **CMP40HX-MIT (`licenses/CMP40HX-MIT.txt`)**: Preserves the copyright and permission terms associated with EFI reference logic adapted during unlock pipeline design [licenses/CMP40HX-MIT.txt:1-21](), noted in `firmware/NOTICE.md` [firmware/NOTICE.md:25-29]().

```mermaid
graph TD
    notice["firmware/NOTICE.md"] -->|Attributes| nv_mit["licenses/NVIDIA-MIT.txt"]
    notice -->|Attributes| cmp_mit["licenses/CMP40HX-MIT.txt"]
    nv_mit -->|Covers| helper["FalconHelpersAndMetadataLayouts"]
    cmp_mit -->|Covers| efi_ref["EFIReferenceAdaptations"]

    classDef default stroke:#000,fill:#fff,stroke-width:1px;
```
*Figure 2: Third-Party License Provenance Mapping*

**Sources:** [firmware/NOTICE.md:25-29](), [licenses/NVIDIA-MIT.txt:1-22](), [licenses/CMP40HX-MIT.txt:1-21]()

---

## Firmware Provenance and Extracted NVIDIA Bytes
Firmware assets loaded by the module, such as `gsp_ga10x.bin` and `gsp_tu10x.bin`, are extracted byte-for-byte from the NVIDIA 610.43.03 package by `extract_gsp.py` [firmware/NOTICE.md:3-4]().

* **NVIDIA Driver License Agreement**: Binary firmware blobs remain under proprietary NVIDIA terms (specifically section 1.1(d) of the NVIDIA Driver License Agreement), which addresses distribution for open source operating-system kernels with unchanged binary files and inclusion of the agreement [firmware/NOTICE.md:9-12](). The extraction preserves the package's complete license file as `NVIDIA-LICENSE` [firmware/NOTICE.md:6-7]().
* **Payload Provenance**: The GA102 re-entrant payload is derived from live 610.43.03 Booter behavior (its OS-block validation, PLM pair writes, and exit path) [firmware/NOTICE.md:17-18](). The Stage 1 reference checkout, `amoghmunikote/cmpunlocker` at commit `2d10f891a58824f0591c3332c4eccf37ff36b086`, is the recorded origin of initial payload constants and the PLM group [firmware/NOTICE.md:19-22]().
* **Loading Geometry**: The Linux loading geometry, register sequence, and success gates are ported from `elias-gaeros/gpu-unlock`'s RTX 4090 work [firmware/NOTICE.md:34-36](). AD102 uses the same per-entry signature image as GA10x, and its privileged stores are `WPR_CFG`, `WPR`, and `FEAT` [firmware/NOTICE.md:37-38]().

**Sources:** [firmware/NOTICE.md:1-38]()

---

## Debian Copyright and Lintian Overrides
Packaging pipelines for Debian-based distributions require explicit handling of proprietary binary files included alongside GPL kernel modules.

* **Lintian Overrides (`debian/gpu-unlock-firmware.lintian-overrides`)**: Suppresses policy warnings regarding architecture-independent packages containing binary object files for pinned GSP firmware images like `gsp_ga10x.bin` [debian/gpu-unlock-firmware.lintian-overrides:1-2]().

```mermaid
graph TD
    lintian["debian/gpu-unlock-firmware.lintian-overrides"] -->|Overrides| pkg["ArchIndependentFirmwarePackage"]
    pkg -->|Contains| gsp["gsp_ga10x.bin"]

    classDef default stroke:#000,fill:#fff,stroke-width:1px;
```
*Figure 3: Packaging Lintian Override Scope*

**Sources:** [debian/gpu-unlock-firmware.lintian-overrides:1-2]()

---

# Page: Background: How Ampere Was Unlocked

# Background: How Ampere Was Unlocked

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [docs/How Ampere was unlocked.md](docs/How Ampere was unlocked.md)
- [kernel/gpu_unlock/payload.c](kernel/gpu_unlock/payload.c)

</details>



This page details the reverse-engineering narrative and security mechanisms behind unlocking full-rate FP16, BF16, and TF32 tensor throughput on NVIDIA Ampere (and related generation) GPUs. It bridges the historical discovery of boot vulnerabilities with the concrete implementation found in `gpu-unlock` kernel module sources, specifically focusing on Secure Engine 2 (SEC2) Booter exploitation, payload construction, and speed selector register manipulation.

Sources: [docs/How Ampere was unlocked.md:1-159](), [kernel/gpu_unlock/payload.c:1-66]()

---

## 1. The Ampere Boot Process and Security Architecture

Nouveau and NVIDIA's open GPU driver initialization sequence on Ampere architectures relies on a heavily secured multi-stage boot process involving multiple microcontrollers (Falcons), hardware engines (SEC2, GSP), and signed firmware blobs.

The boot flow executes through distinct phases:
1. **PCI Initialization**: The kernel driver probes the device, maps Base Address Registers (BAR) for memory-mapped I/O (MMIO), and configures DMA.
2. **Firmware Loading**: The driver retrieves firmware images using Linux firmware infrastructure (`request_firmware()`), including GPU System Processor Resource Manager (GSP-RM) and bootloaders [docs/How Ampere was unlocked.md:9-17]().
3. **Initial Hardware Setup**: VBIOS-provided Firmware Security (`FWSEC`) and devinit firmware initialize VRAM, clocks, and power rails [docs/How Ampere was unlocked.md:18-22]().
4. **Secure Boot Preparation**: `FWSEC` Firmware Runtime Services (`FRTS`) execute on the GSP Falcon in heavy-secure (`HS`) mode, provisioning the protected WPR2 VRAM region [docs/How Ampere was unlocked.md:23-26]().
5. **GSP Bootstrap**: A signed Booter firmware executes on the Security Engine 2 (`SEC2`) processor to authenticate and load GSP-RM [docs/How Ampere was unlocked.md:27-30]().

### Diagram: Ampere Hardware Boot Flow
```mermaid
flowchart TD
    RESET["GPU_reset"]
    EARLY["Early_firmware_init"]
    DEV["PMU_DEVINIT"]
    FWSEC["GSP_FWSEC_HS"]
    GFW["GFW_BOOT_ready"]
    FRTS["GSP_FWSEC_FRTS"]
    WPR["WPR2_provisioned"]
    BROM["SEC2_Boot_ROM"]
    HS["SEC2_HS_Booter"]
    VERIFY{"Firmware_Auth_OK"}
    RM["GSP_RISCV_RM"]
    RPC["Host_Driver_RPC"]

    RESET --> EARLY
    EARLY --> DEV
    DEV --> GFW
    EARLY --> FWSEC
    FWSEC --> GFW
    GFW --> FRTS
    FRTS --> WPR
    WPR --> BROM
    BROM --> HS
    HS --> VERIFY
    VERIFY -->|Yes| RM
    VERIFY -->|No| FAIL["Boot_Failure"]
    RM --> RPC
```
Sources: [docs/How Ampere was unlocked.md:35-72]()

---

## 2. The Vulnerability: SEC2 Booter Buffer Overflow and ROP

The core security bypass exploited by `gpu-unlock` lies within the `SEC2` Booter firmware execution phase [docs/How Ampere was unlocked.md:78-85](). 

The `SEC2` processor loads and executes a signed booter via hardware DMA whose responsibility is to decrypt and authenticate the GSP firmware [docs/How Ampere was unlocked.md:81-83](). Analysis of publicly leaked debug and production booter firmware binaries revealed a classic stack buffer overflow vulnerability [docs/How Ampere was unlocked.md:90-95](). Because NVIDIA previously published debug booter images encrypted with a known public test-key scheme (key index 37), researchers were able to decrypt, disassemble, and mine the firmware for Return-Oriented Programming (ROP) "gadgets" [docs/How Ampere was unlocked.md:90-95]().

Control-flow hijacking via ROP allows the construction of a specialized payload (known as the `v67` payload) [docs/How Ampere was unlocked.md:96-99](). This payload strings together code gadgets to execute arbitrary memory writes of the form `MEMORY[payload_address_word] = payload_value_word` in heavy-secure mode before normal driver handoff [docs/How Ampere was unlocked.md:96-99]().

### Diagram: Research Path and Code Entity Mapping
```mermaid
flowchart TD
    HS["SEC2_HS_Booter"] --> BUG["Vulnerable_Signed_Debug_Booter"]
    BUG --> ROP["ROP_Control_Flow_Hijack"]
    ROP --> V67["gu_payload_v67_Execution"]
    V67 --> MEM["Privileged_Memory_Write"]

    subgraph Code_Entities ["Code Entity Space"]
        V67
        MEM
        gu_payload_build["kernel/gpu_unlock/payload.c:gu_payload_build"]
        gu_payload_check["kernel/gpu_unlock/payload.c:gu_payload_check"]
    end

    V67 -.-> gu_payload_build
    MEM -.-> gu_payload_check
```
Sources: [docs/How Ampere was unlocked.md:100-147](), [kernel/gpu_unlock/payload.c:21-66]()

---

## 3. Mapping Findings to Code: Payload Construction (`payload.c`)

The abstract ROP payload concepts map directly onto concrete data structures and validation functions within the kernel module source tree under `kernel/gpu_unlock/payload.c` and `kernel/gpu_unlock/payload.h`.

The module constructs signature-compliant payload images that the signed Booter reads during initialization [kernel/gpu_unlock/payload.c:2-3](). Every offset within the payload buffer is rigorously validated against descriptor bounds prior to writing [kernel/gpu_unlock/payload.c:2-3]().

### Key Functions in `payload.c`:
- `put_word(u8 *image, u32 offset, u32 value)`: Helper function that writes 4-byte little-endian words into the raw payload byte array [kernel/gpu_unlock/payload.c:13-19]().
- `gu_payload_check(const struct gu_payload *payload)`: Validates payload boundaries, maximum write constraints, slot alignment, and word offset limits (`payload->size`, `payload->writes`, `payload->word_count`) [kernel/gpu_unlock/payload.c:21-39]().
- `gu_payload_build(const struct gu_payload *payload, u8 *image, const struct gu_reg_write *writes, size_t count)`: Initializes the image with fill patterns, injects static payload words, and maps dynamic register write values and target addresses into their respective payload slots [kernel/gpu_unlock/payload.c:41-66]().

### Diagram: Payload Construction Data Flow
```mermaid
flowchart TD
    INPUT["Raw_Register_Writes_Array"] --> BUILD["kernel/gpu_unlock/payload.c:gu_payload_build"]
    CONFIG["struct_gu_payload_Descriptor"] --> CHECK["kernel/gpu_unlock/payload.c:gu_payload_check"]
    CHECK -->|Valid| BUILD
    CHECK -->|Invalid| ERR["Return_EINVAL"]
    BUILD --> PUT["kernel/gpu_unlock/payload.c:put_word"]
    PUT --> BUF["Populated_Payload_Image_Buffer"]

    classDef code fill:#f9f9f9,stroke:#333,stroke-width:2px;
    class BUILD,CHECK,PUT code;
```
Sources: [kernel/gpu_unlock/payload.c:1-66]()

---

## 4. Speed Selectors and Throughput Restoration

Once code execution is achieved in heavy-secure mode via the payload mechanism, the module targets hardware speed selector registers (`SS0` and `SS1`) and performance level masks (`PLM`). Consumer GeForce cards ship with throttled tensor instruction issue rates (affecting FP16, BF16, and TF32 tensor cores), which are governed by these configuration registers.

By utilizing the privileged write batching engine constructed via `gu_payload_build`, the module writes unthrottled configuration values into the target registers before GSP-RM bootstrap completes, permanently restoring full hardware throughput equivalent to workstation and enterprise variants.

Sources: [docs/How Ampere was unlocked.md:153-159](), [kernel/gpu_unlock/payload.c:41-66]()

---

# Page: Kernel Module Architecture

# Kernel Module Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kernel/gpu_unlock/firmware_610.c](kernel/gpu_unlock/firmware_610.c)
- [kernel/gpu_unlock/main.c](kernel/gpu_unlock/main.c)
- [kernel/gpu_unlock/recipes.h](kernel/gpu_unlock/recipes.h)
- [kernel/gpu_unlock/registers.h](kernel/gpu_unlock/registers.h)
- [kernel/gpu_unlock/unlock_610.c](kernel/gpu_unlock/unlock_610.c)
- [kernel/gpu_unlock/unlock_610.h](kernel/gpu_unlock/unlock_610.h)

</details>



## Purpose and Scope

The `gpu-unlock` kernel module architecture provides a pre-driver execution pipeline that restores full-rate tensor throughput (FP16/BF16/TF32) on consumer GeForce RTX 20/30/40 cards (Turing, GA100, GA10x, AD10x architectures). Loaded prior to the stock `nvidia` kernel driver, the module intercepts uninitialized devices, performs secure boot and firmware interactions via Falcon engines, executes signed firmware injection, configures speed selectors, and issues a Function Level Reset (FLR) to leave the GPU in a pristine state ready for the proprietary driver.

As a parent page, this section provides a high-level overview of the kernel module components. For detailed technical specifications, see the respective child pages:
- [Module Entry, Targeting and Resume](#2.1)
- [Device Recipes and Register Tables](#2.2)
- [The Unlock Transaction Pipeline](#2.3)
- [Firmware Loading in the Module](#2.4)
- [Kernel Build Integration](#2.5)

---

## 2.1. Module Entry, Targeting and Resume

Module initialization and lifecycle management are orchestrated in `kernel/gpu_unlock/main.c`. The module exposes `targets` and `resume` parameters to control target card filtering and post-suspend re-unlocking [kernel/gpu_unlock/main.c:14-21](). During `gpu_unlock_init()`, supported devices are enumerated via `next_supported()` and scheduled into an exclusive asynchronous domain (`unlock_domain`) for concurrent processing before the proprietary driver binds [kernel/gpu_unlock/main.c:35-61]().

```mermaid
graph TD
    Title["Module Initialization Flow"]
    Init[gpu_unlock_init] --> CheckTargets{targets configured?}
    CheckTargets -->|No| Exit[Return 0]
    CheckTargets -->|Yes| Enum[next_supported loop]
    Enum --> Match{Matches targets?}
    Match -->|Yes| LoadShared[gpu_unlock_610_load_shared]
    LoadShared --> Async[async_schedule_domain unlock_domain]
    Async --> Worker[unlock_one]
    Worker --> Unlock[gpu_unlock_610_unlock]
    Unlock --> PmNotif[register_pm_notifier]
```
*Figure 2.1: Module entry, target enumeration, and asynchronous unlock dispatch.*

Additionally, a power management notifier (`gpu_unlock_pm_notify`) listens for `PM_POST_SUSPEND` events to re-apply the unlock sequence via `unlock_again` after resuming from suspend-to-RAM, which otherwise clears volatile hardware speed selectors [kernel/gpu_unlock/main.c:65-127]().

For details, see [Module Entry, Targeting and Resume](#2.1).

**Sources:**
- `kernel/gpu_unlock/main.c:1-217`
- `kernel/gpu_unlock/unlock_610.h:1-23`

---

## 2.2. Device Recipes and Register Tables

Device behaviors and register offsets are defined across `kernel/gpu_unlock/recipes.h`, `kernel/gpu_unlock/recipes.c`, and `kernel/gpu_unlock/registers.h`. The architecture models hardware using `gu_card` and `gu_family` structures that map PCI device IDs and `PMC_BOOT_0` chip IDs across Turing, GA100, GA10x, and AD10x generations [kernel/gpu_unlock/recipes.h:1-74]() [kernel/gpu_unlock/registers.h:1-100]().

```mermaid
graph TD
    Title["Device Recipe Model"]
    Card[gu_card lookup] --> Family[gu_family definition]
    Family --> WriteTables[Privileged and Host Write Tables]
    Family --> FirmwareDesc[Firmware Descriptors GU_FW]
    Family --> BooterMap[Signed SEC2 Booter Bindings]
    Family --> SpeedConfig[Feature PLM and SS0/SS1 Values]
```
*Figure 2.2: Relationship between device cards, families, write tables, and firmware assets.*

Recipes encapsulate family-specific privileged versus host write tables, feature Protection Level Mask (`PLM`) values, speed selector unlock targets (`SS0`/`SS1`), and firmware descriptor bindings [kernel/gpu_unlock/recipes.h:23-70]().

For details, see [Device Recipes and Register Tables](#2.2).

**Sources:**
- `kernel/gpu_unlock/recipes.h:1-74`
- `kernel/gpu_unlock/registers.h:1-100`

---

## 2.3. The Unlock Transaction Pipeline

The core transactional engine resides in `kernel/gpu_unlock/unlock_610.c`, managed by `gpu_unlock_610_unlock()` and governed by the `gu_lifecycle` state machine (`GU_ALLOCATED`, `GU_PUBLISHED`, `GU_ACTIVE`, `GU_STOCK`, `GU_QUIESCED`) [kernel/gpu_unlock/unlock_610.c:29-84](). The pipeline executes an ordered series of stages including asset claims, layout resolution, DMA/radix setup, GFW boot evaluation, FWSEC extraction, privileged and host writes, device reset, and unwind handling [kernel/gpu_unlock/unlock_610.c:33-84]().

```mermaid
graph TD
    Title["Unlock Transaction Pipeline Stages"]
    Start[gpu_unlock_610_unlock] --> Assets[Asset Claim]
    Assets --> Layout[Memory Layout & MMU Bounds]
    Layout --> DMA[Coherent Buffers & Radix Plan]
    DMA --> GFW[GFW Boot & CPUCTL Evaluation]
    GFW --> FWSEC[FWSEC-FRTS Extraction]
    FWSEC --> Payload[SEC2 Payload & Privileged Writes]
    Payload --> Speed[SS0/SS1 Speed Selectors]
    Speed --> Reset[Function Level Reset FLR]
    Reset --> Handoff[Driver Handoff Verification]
```
*Figure 2.3: Ordered stages of the unlock transaction engine.*

The pipeline relies on several supporting helper subsystems:
- **Falcon Engines & Secure Boot (`2.3.1`)**: GSP and SEC2 Falcon interaction, secure boot, FWSEC-FRTS extraction, and WPR2 carveouts via `kernel/gpu_unlock/falcon.c` [kernel/gpu_unlock/unlock_610.c:24]().
- **Memory Layout & DMA (`2.3.2`)**: Framebuffer size reads, VGA workspace bounds, MMU locking, coherent buffer allocations, and radix page table planning via `kernel/gpu_unlock/prep_610.c` [kernel/gpu_unlock/unlock_610.c:26]().
- **SEC2 Payloads & Privileged Writes (`2.3.3`)**: V67-style DMEM program construction, batching register tables into SEC2 launches via `kernel/gpu_unlock/payload.c` [kernel/gpu_unlock/recipes.h:4]().
- **VBIOS Parsing & GFW Evaluation (`2.3.4`)**: ROM PROM parsing and polling GFW boot status, PLM levels, and CPUCTL halts via `kernel/gpu_unlock/vbios_610.c` and `kernel/gpu_unlock/gfw_eval.c` [kernel/gpu_unlock/unlock_610.c:25]().
- **Speed Selectors & FLR (`2.3.5`)**: Writing `SS0`/`SS1` values, clearing simpledrm/aperture, triggering `pcie_flr`, and validating post-FLR BAR state [kernel/gpu_unlock/unlock_610.c:1-13]().

For details, see [The Unlock Transaction Pipeline](#2.3).

**Sources:**
- `kernel/gpu_unlock/unlock_610.c:1-105`
- `kernel/gpu_unlock/unlock_610.h:1-23`

---

## 2.4. Firmware Loading in the Module

Firmware management is handled by `kernel/gpu_unlock/firmware_610.c` and `kernel/gpu_unlock/firmware_610.h`. The module uses `request_firmware()` to load shared binary assets from `/lib/firmware/gpu-unlock/610.43.03/`, including GSP images, boot descriptors, signed SEC2 Booters, and generic Falcon loaders [kernel/gpu_unlock/firmware_610.c:21-198]() [kernel/gpu_unlock/recipes.h:6-21]().

Assets are cached in a shared structure (`gpu_unlock_610_shared`) to allow multiple cards of the same family to reuse allocations [kernel/gpu_unlock/firmware_610.c:125-141](). Booter headers are strictly validated against expected geometric profiles (`gu_booter_expect`) before execution [kernel/gpu_unlock/firmware_610.c:41-74]().

For details, see [Firmware Loading in the Module](#2.4).

**Sources:**
- `kernel/gpu_unlock/firmware_610.c:1-207`
- `kernel/gpu_unlock/recipes.h:1-22`

---

## 2.5. Kernel Build Integration

Out-of-tree module compilation is structured around a standard Kbuild and Makefile system, integrated with Dynamic Kernel Module Support (`dkms.conf`). The build infrastructure enforces module version synchronization against the repository's root `VERSION` file and incorporates strict `-Werror` build checks across target compiler matrices.

For details, see [Kernel Build Integration](#2.5).

**Sources:**
- `kernel/gpu_unlock/main.c:212-217`

---

# Page: Module Entry, Targeting and Resume

# Module Entry, Targeting and Resume

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kernel/gpu_unlock/diagnostic.h](kernel/gpu_unlock/diagnostic.h)
- [kernel/gpu_unlock/main.c](kernel/gpu_unlock/main.c)
- [kernel/gpu_unlock/unlock_610.h](kernel/gpu_unlock/unlock_610.h)

</details>



## Purpose and Scope

This page covers the core entry point, parameter parsing, device targeting, enumeration logic, and power management resume hooks of the `gpu_unlock` kernel module located in `kernel/gpu_unlock/main.c`. It details how the module processes the `targets` and `resume` module parameters, discovers supported cards via recipe lookups, coordinates asynchronous execution using an exclusive async domain (`unlock_domain`), manages the shared firmware lifecycle, and hooks into kernel power-management notifications via `PM_POST_SUSPEND` to re-unlock devices after power-loss during suspend-to-RAM.

Sources: `[kernel/gpu_unlock/main.c:1-216]()`, `[kernel/gpu_unlock/unlock_610.h:1-23]()`, `[kernel/gpu_unlock/diagnostic.h:1-32]()`

---

## Module Parameters and Configuration

The module exposes two primary parameters that control its behavior during initialization and runtime:

- `targets`: A string module parameter (`charp`, permissions `0444`) that specifies either `"all"` or a comma-separated list of PCI addresses (e.g., `0000:01:00.0`) of supported cards to unlock [kernel/gpu_unlock/main.c:14-17](). If unset or empty, the module remains dormant [kernel/gpu_unlock/main.c:173-174]().
- `resume`: A boolean module parameter (`bool`, permissions `0644`, default `true`) that controls whether the module re-unlocks targeted cards after waking up from system suspend [kernel/gpu_unlock/main.c:18-21]().

Sources: `[kernel/gpu_unlock/main.c:14-21]()`

---

## Card Enumeration, Recipe Lookup, and Validation

The module maintains an internal linked list of targeted devices encapsulated by the `struct card` type [kernel/gpu_unlock/main.c:24-31](). During initialization, `gpu_unlock_init()` iterates through NVIDIA PCI devices using `next_supported()` [kernel/gpu_unlock/main.c:36-44]() which queries `pci_get_device()` and validates device IDs against built-in recipes using `gu_card_find()` [kernel/gpu_unlock/main.c:40-41]().

```mermaid
graph TD
    A["gpu_unlock_init"] --> B["next_supported"]
    B --> C["pci_get_device(PCI_VENDOR_ID_NVIDIA)"]
    C --> D["gu_card_find(pdev->device)"]
    D --> E{"Recipe Found?"}
    E -- "Yes" --> F{"targets == all?"}
    E -- "No" --> C
    F -- "Yes" --> G["Allocate struct card"]
    F -- "No" --> H["listed(pci_name)"]
    H -- "Match" --> G
    H -- "No Match" --> C
```
*Figure 1: Target Discovery and Recipe Matching Flow mapping configuration parsing (`targets`, `listed`) to code entities (`next_supported`, `gu_card_find`).*

Sources: `[kernel/gpu_unlock/main.c:36-44]`, `[kernel/gpu_unlock/main.c:165-191]()`

### Target Filtering and Unmatched Reporting

When explicit PCI addresses are specified rather than `"all"`, `listed()` parses the comma-separated `targets` string to match individual PCI slot names [kernel/gpu_unlock/main.c:130-140](). If any requested addresses fail to match a detected supported card, `report_unmatched()` emits an error log via `pr_err()` [kernel/gpu_unlock/main.c:142-163]().

Sources: `[kernel/gpu_unlock/main.c:130-163]()`

---

## Asynchronous Execution and Shared Firmware Lifecycle

To initialize multiple GPUs efficiently without blocking boot serialization sequentially, `unlock_cards()` coordinates asset loading and concurrent worker scheduling across an exclusive async domain (`unlock_domain`) [kernel/gpu_unlock/main.c:32](), [kernel/gpu_unlock/main.c:87-106]().

1. **Shared Firmware Loading**: Before executing hardware modifications, `gpu_unlock_610_load_shared()` populates the shared firmware cache (`struct gpu_unlock_610_shared`) [kernel/gpu_unlock/main.c:33](), [kernel/gpu_unlock/main.c:94]().
2. **Concurrent Scheduling**: Once prepared, cards are scheduled asynchronously via `async_schedule_domain()` using either `unlock_one` (at boot) or `unlock_again` (after resume) [kernel/gpu_unlock/main.c:99-103]().
3. **Domain Synchronization**: `async_synchronize_full_domain(&unlock_domain)` blocks the init thread until all asynchronous workers complete, after which `gpu_unlock_610_release_shared()` tears down temporary firmware allocations [kernel/gpu_unlock/main.c:104-105]().

Sources: `[kernel/gpu_unlock/main.c:32-34]`, `[kernel/gpu_unlock/main.c:87-106]()`

---

## Power Management Suspend/Resume Integration

Because low-power states like suspend-to-RAM (S3) power down the GPU core, speed selectors and hardware configuration registers reset to their locked defaults. The module registers a power management notifier block (`pm_nb`) with priority `1` to intercept system state changes [kernel/gpu_unlock/main.c:117-127]().

```mermaid
graph TD
    A["gpu_unlock_pm_notify"] --> B{"event == PM_POST_SUSPEND && resume?"}
    B -- "Yes" --> C["unlock_cards(unlock_again)"]
    C --> D["unlock_again"]
    D --> E["pci_dev_lock"]
    E --> F{"driver == nvidia?"}
    F -- "Yes" --> G["gpu_unlock_610_unlock(..., resume=true)"]
    F -- "No" --> H["Leave as is"]
    G --> I["pci_dev_unlock"]
    B -- "No" --> J["NOTIFY_DONE"]
```
*Figure 2: Suspend Notification and Re-Unlock Path mapping power events (`PM_POST_SUSPEND`, `gpu_unlock_pm_notify`) to transaction execution (`unlock_again`, `gpu_unlock_610_unlock`).*

### The `unlock_again` Path

When `PM_POST_SUSPEND` is triggered and `resume` is enabled, `unlock_cards(unlock_again)` executes concurrently for each registered card [kernel/gpu_unlock/main.c:65-85](). The `unlock_again()` function verifies that the device remains bound to the `nvidia` driver (`pci->driver`) before invoking `gpu_unlock_610_unlock()` with the resume flag set to `true` [kernel/gpu_unlock/main.c:72-76](). If the transaction returns `-EALREADY`, the module notes that the card retained power or configuration across sleep [kernel/gpu_unlock/main.c:79-80]().

Sources: `[kernel/gpu_unlock/main.c:65-127]`, `[kernel/gpu_unlock/unlock_610.h:8-21]()`

---

## Module Initialization and Cleanup Lifecycles

The module entry and exit points govern state registration:

- `gpu_unlock_init()`: Validates module parameters, discovers matching devices via `next_supported()`, allocates `struct card` descriptors, invokes `unlock_cards(unlock_one)` prior to downstream `nvidia` driver binding, cleans up failed unlocks, and registers `pm_nb` if active cards remain [kernel/gpu_unlock/main.c:165-200]().
- `gpu_unlock_exit()`: Unregisters the power management notifier (`pm_nb`) and iterates through registered cards to release memory via `drop_card()` [kernel/gpu_unlock/main.c:202-210]().

Sources: `[kernel/gpu_unlock/main.c:165-213]()`

---

# Page: Device Recipes and Register Tables

# Device Recipes and Register Tables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kernel/gpu_unlock/firmware_610.c](kernel/gpu_unlock/firmware_610.c)
- [kernel/gpu_unlock/firmware_610.h](kernel/gpu_unlock/firmware_610.h)
- [kernel/gpu_unlock/recipes.c](kernel/gpu_unlock/recipes.c)
- [kernel/gpu_unlock/recipes.h](kernel/gpu_unlock/recipes.h)
- [kernel/gpu_unlock/registers.h](kernel/gpu_unlock/registers.h)

</details>



## Purpose and Scope
This section covers the device classification model, architectural configuration recipes, and low-level register bindings implemented in `kernel/gpu_unlock/recipes.c`, `kernel/gpu_unlock/recipes.h`, and `kernel/gpu_unlock/registers.h` [kernel/gpu_unlock/recipes.h:1-74](), [kernel/gpu_unlock/registers.h:1-100](). The module uses a declarative recipe model (`gu_card` and `gu_family`) to map PCI device IDs and chip revision identifiers (`PMC_BOOT_0`) to specific firmware bundles, SEC2 Booter binaries, privilege level mask (PLM) targets, and host/privileged write tables [kernel/gpu_unlock/recipes.h:56-70]().

---

## Card and Family Model (`gu_card` and `gu_family`)

The codebase organizes target GPUs into hardware families via `struct gu_family`, which groups shared firmware descriptors, booter configurations, loader paths, and write tables [kernel/gpu_unlock/recipes.h:56-65](). Individual PCI device IDs and architectural chip IDs map to these families through `struct gu_card` [kernel/gpu_unlock/recipes.h:66-70]().

The lookup entry point `gu_card_find()` searches the supported card catalog using the PCI device ID to retrieve the appropriate family recipe [kernel/gpu_unlock/recipes.h:73](). Supported architectures span Turing, GA100, GA10x (Ampere consumer/workstation), and AD10x (Ada Lovelace).

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["gu_card_find(device)"] --> B["struct gu_card"]
        B --> C["struct gu_family"]
        C --> D["struct gu_fw_desc"]
        C --> E["struct gu_booter"]
        C --> F["struct gu_write_table privileged"]
        C --> G["struct gu_write_table host"]
    end
    
    subgraph "Hardware Architectures"
        H["Turing (TU10x)"]
        I["Ampere (GA100 / GA10x)"]
        J["Ada Lovelace (AD10x)"]
    end

    C -.-> H
    C -.-> I
    C -.-> J
```
*Diagram: Architecture and Data Structure Relationships for Device Recipes.*

Sources: [kernel/gpu_unlock/recipes.h:56-74](), [kernel/gpu_unlock/recipes.c:1-444]()

---

## BAR0 Registers and Write Tables

Low-level register offsets used during firmware transactions, Falcon control, and feature unlocking are defined in `kernel/gpu_unlock/registers.h` [kernel/gpu_unlock/registers.h:1-100](). These match the pinned NVIDIA 610.43.03 register headers and privilege level mask (PLM) maps.

### Key Register Apertures and Offsets
* **Chip Identification**: `GU_PMC_BOOT_0_OFFSET` (`0x00000000u`) reads the architecture and implementation ID [kernel/gpu_unlock/registers.h:9]().
* **Falcon Engines**: Base offsets are provided for GSP (`GU_GSP_BASE`, `0x00110000u`) and SEC2 (`GU_SEC2_BASE`, `0x00840000u`), alongside window sizes and control offsets (`GU_FALCON_CPUCTL_OFFSET`, `GU_FALCON_BOOTVEC_OFFSET`) [kernel/gpu_unlock/registers.h:14-27]().
* **Feature PLM and Speed Selectors**: 
  * Ampere features: `GU_FEAT_PLM_OFFSET` (`0x00823804u`), readout mask `GU_SPEED_READOUT_MASK` (`0x07ffffffu`), and speed selectors `GU_FEAT_SS0_OFFSET` (`0x0082381cu`) / `GU_FEAT_SS1_OFFSET` (`0x00823820u`) [kernel/gpu_unlock/registers.h:76-88]().
  * Turing equivalents: `GU_TU102_FEAT_PLM_OFFSET` (`0x00409650u`), `GU_TU102_FEAT_SS0_OFFSET` (`0x00409664u`), and `GU_TU102_FEAT_SS1_OFFSET` (`0x0040966cu`) [kernel/gpu_unlock/registers.h:90-94]().
* **Unlock Constants**: Full-rate tensor performance is selected by writing `GU_SS0_UNLOCK` (`0x88888888u`) to SS0 and `GU_SS1_UNLOCK` (`0x8u`) to SS1 [kernel/gpu_unlock/registers.h:96-98]().

Sources: [kernel/gpu_unlock/registers.h:1-100]()

---

## Firmware Descriptors and Booter Bindings

Each family definition binds to immutable file sets via `struct gu_fw_desc` and signed SEC2 Booter configurations via `struct gu_booter` [kernel/gpu_unlock/recipes.h:38-54](). 

The module validates asset headers using `validate_booter()`, ensuring that `BOOTER_MAGIC` (`0x314c5442u`), ucode IDs, signature counts, and memory layout offsets match expected production geometries [kernel/gpu_unlock/firmware_610.c:12-74]().

```mermaid
graph TD
    subgraph "Firmware Binding Pipeline"
        SF["gpu_unlock_610_load_shared"] --> RB["request_scoped()"]
        RB --> VB["validate_booter()"]
        VB --> CHK{"Header Valid?"}
        CHK -- Yes --> LD["Populate struct gpu_unlock_610_booter"]
        CHK -- No --> ERR["Return -EINVAL"]
    end
```
*Diagram: Secure Booter Validation and Binding Flow.*

Sources: [kernel/gpu_unlock/firmware_610.c:12-175](), [kernel/gpu_unlock/recipes.h:33-54]()

---

## Payload Construction and V67 DMEM Model

Recipes for architectures like GA102, AD102, and TU102 employ Petri Krohn's re-entrant call table model (V67 DMEM program model) [kernel/gpu_unlock/recipes.c:25-143](). 

The Booter dispatches frame returns into gadget chains within DMEM, executing batched privileged register writes via indirect addressing (`reg_write_indirect()`) [kernel/gpu_unlock/recipes.c:8-24](). Payloads define word sequences (`struct gu_payload_word`), slot injection offsets (`struct gu_payload_slot`), and completion predicates such as `GU_PAYLOAD_HALT_RESET_PLM` or marker completions [kernel/gpu_unlock/recipes.c:25-123]().

Sources: [kernel/gpu_unlock/recipes.c:1-143](), [kernel/gpu_unlock/payload.h:1-50]()

---

# Page: The Unlock Transaction Pipeline

# The Unlock Transaction Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kernel/gpu_unlock/unlock_610.c](kernel/gpu_unlock/unlock_610.c)

</details>



This page describes the transaction model and ordered stages implemented in `kernel/gpu_unlock/unlock_610.c` [kernel/gpu_unlock/unlock_610.c:1-204](), which coordinates the pre-driver V67 unlock sequence for GA102/GA104 and related GPUs before the stock NVIDIA driver binds. The transaction engine tracks card progression via the `enum gu_lifecycle` state machine (`GU_ALLOCATED`, `GU_PUBLISHED`, `GU_ACTIVE`, `GU_STOCK`, `GU_QUIESCED`) [kernel/gpu_unlock/unlock_610.c:32] within `struct unlock_transaction_work` [kernel/gpu_unlock/unlock_610.c:45-84](). It executes a deterministic sequence of stages—from asset loading and PCI claiming through layout planning, DMA staging, firmware interaction, signature swapping, boot sequence evaluation, speed selector application, and finally a PCI Function Level Reset (`FLR`)—ensuring the card is left in a clean, fully unlocked state.

```mermaid
title "Transaction Pipeline Lifecycle and Stages"
flowchart TD
    subgraph Lifecycle ["gu_lifecycle State Machine"]
        A["GU_ALLOCATED"] --> B["GU_PUBLISHED"]
        B --> C["GU_ACTIVE"]
        C --> D["GU_STOCK"]
        D --> E["GU_QUIESCED"]
    end

    subgraph Pipeline ["unlock_610.c Transaction Stages"]
        P1["assets"] --> P2["claim"]
        P2 --> P3["layout"]
        P3 --> P4["dma / radix"]
        P4 --> P5["gfw"]
        P5 --> P6["fwsec"]
        P6 --> P7["publish"]
        P7 --> P8["privileged writes"]
        P8 --> P9["host writes"]
        P9 --> P10["reset"]
        P10 --> P11["unwind"]
    end

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
Sources: `kernel/gpu_unlock/unlock_610.c` [kernel/gpu_unlock/unlock_610.c:32-84]()

---

## 2.3.1 Falcon Engines, Secure Boot and FWSEC/FRTS

The transaction pipeline interacts heavily with NVIDIA Falcon microcontrollers, specifically the GSP and SEC2 engines, to establish secure boot parameters and extract firmware security components (`FWSEC-FRTS`) directly from the board ROM [kernel/gpu_unlock/unlock_610.c:3-6](). Helper routines manage falcon resets, direct memory access (`DMA`) transfers, and handshake sequences required to extract the `FWSEC` region and configure Write-Protected Regions (`WPR`), culminating in the V67 signature swap.

For details, see [Falcon Engines, Secure Boot and FWSEC/FRTS](#2.3.1).

Sources: `kernel/gpu_unlock/unlock_610.c` [kernel/gpu_unlock/unlock_610.c:1-6]()

---

## 2.3.2 Memory Layout, DMA and Radix Mapping

Before executing firmware loads, the transaction engine queries hardware bounds via register reads in `layout_610.c` to establish precise framebuffer, VGA, and WPR boundaries [kernel/gpu_unlock/unlock_610.c:56-60](). It handles DMA mask configurations, allocates coherent backing buffers, and sets up multi-level radix page table planning structures in `prep_610.c` to map memory domains required by the bootloader and GSP [kernel/gpu_unlock/unlock_610.c:26] [kernel/gpu_unlock/unlock_610.c:37-40]() [kernel/gpu_unlock/unlock_610.c:60]().

For details, see [Memory Layout, DMA and Radix Mapping](#2.3.2).

Sources: `kernel/gpu_unlock/unlock_610.c` [kernel/gpu_unlock/unlock_610.c:26](), [kernel/gpu_unlock/unlock_610.c:37-60]()

---

## 2.3.3 SEC2 Payload Construction and Privileged Writes

Payload construction managed by `payload.c` and `payload.h` defines the V67-style DMEM program model, payload slots, and words [kernel/gpu_unlock/unlock_610.c:29](). It batches family-specific write tables into SEC2 launches, sets up completion predicates (such as halt, `RESET_PLM`, echo, marker, and zero), patches Booter signatures, and packs WPR metadata.

For details, see [SEC2 Payload Construction and Privileged Writes](#2.3.3).

Sources: `kernel/gpu_unlock/unlock_610.c` [kernel/gpu_unlock/unlock_610.c:29]()

---

## 2.3.4 VBIOS Parsing and GFW Boot Evaluation

VBIOS parsing logic residing in `vbios_610.c` inspects PROM and ROM structures to retrieve image descriptors and FWSEC lookup tables [kernel/gpu_unlock/unlock_610.c:30](). Concurrently, `gfw_eval.c` polls Green Firmware (`GFW`) execution status, evaluating Power Level Management (`PLM`), CPU control (`CPUCTL`) halt states, PCI command register restoration, and Power Management Control/Status Register (`PMCSR`) `D0` checks [kernel/gpu_unlock/unlock_610.c:25]().

For details, see [VBIOS Parsing and GFW Boot Evaluation](#2.3.4).

Sources: `kernel/gpu_unlock/unlock_610.c` [kernel/gpu_unlock/unlock_610.c:25](), [kernel/gpu_unlock/unlock_610.c:30]()

---

## 2.3.5 Speed Selectors, FLR and Driver Handoff

Once firmware execution and signature injection complete successfully, the pipeline applies speed selector modifications (`SS0`/`SS1`) from both host and payload contexts [kernel/gpu_unlock/unlock_610.c:3-5](). It strips conflicting simpledrm and aperture configurations, issues a `pcie_flr` (Function Level Reset), restores PCI state, re-checks post-FLR BARs and GFW state, and performs unwind or retention handling on failure before the stock NVIDIA driver binds [kernel/gpu_unlock/unlock_610.c:3-6]().

For details, see [Speed Selectors, FLR and Driver Handoff](#2.3.5).

Sources: `kernel/gpu_unlock/unlock_610.c` [kernel/gpu_unlock/unlock_610.c:1-7]()

---

# Page: Falcon Engines, Secure Boot and FWSEC/FRTS

# Falcon Engines, Secure Boot and FWSEC/FRTS

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kernel/gpu_unlock/device.h](kernel/gpu_unlock/device.h)
- [kernel/gpu_unlock/falcon.c](kernel/gpu_unlock/falcon.c)
- [kernel/gpu_unlock/falcon.h](kernel/gpu_unlock/falcon.h)
- [kernel/gpu_unlock/unlock_610.c](kernel/gpu_unlock/unlock_610.c)

</details>



## Purpose and Scope

This page details the low-level interaction with NVIDIA Falcon microcontrollers (specifically GSP and SEC2), the handling of Secure Boot handshakes, the extraction of FWSEC-FRTS (Firmware Security and Framebuffer Region Table Secure) parameters from board ROM, Write-Protected Region (WPR2) carveout configurations, and the V67 signature patching mechanism. These operations constitute the core cryptographic and microcontroller provisioning steps performed before the stock NVIDIA graphics driver binds to supported hardware.

Sources: `[kernel/gpu_unlock/unlock_610.c:1-36]()`, `[kernel/gpu_unlock/falcon.c:1-20]()`, `[kernel/gpu_unlock/falcon.h:1-16]()`

---

## GSP and SEC2 Falcon Interaction

The NVIDIA GA102/GA104 architectures utilize internal Falcon RISC processors to manage secure initialization, power transitions, and system processor handoffs. The unlock transaction engine targets the SEC2 Falcon engine through `struct gu_falcon_io` wrappers that map generic read/write transports to board MMIO regions `[kernel/gpu_unlock/unlock_610.c:178-193]()`, `[kernel/gpu_unlock/falcon.h:10-15]()`.

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    HW[""Hardware Falcon MMIO Registers""]
  end
  subgraph "CodeEntitySpace"
    IO[""struct gu_falcon_io""] -->|Invokes| TR[""transport_read / transport_write""]
    TR -->|Accesses BAR| BR[""read_bar / write_bar""]
    BR -->|Operates Within| WORK[""struct unlock_transaction_work""]
  end
  HW --> IO
```
Sources: `[kernel/gpu_unlock/unlock_610.c:178-193]()`, `[kernel/gpu_unlock/falcon.h:10-15]()`

---

## Falcon Reset, DMA, and Handshake Helpers

Falcon engines require precise sequencing of reset lines, instruction/data memory (IMEM/DMEM) DMA transfers, and execution handshakes to load untrusted or semi-trusted microcode securely. 

The transaction engine interacts with memory via DMA allocation routines such as `diag_dma_alloc()`, which wraps `dma_alloc_coherent()` to ensure proper device-visible memory alignment for Falcon DMA engines `[kernel/gpu_unlock/unlock_610.c:138-146]()`. 

Key operational primitives implemented in `falcon.c` include:
- `gu_falcon_poll()`: Polls a Falcon register until a target bitmask matches expected states within a bounded budget `[kernel/gpu_unlock/falcon.c:26-59]()`.
- `gu_falcon_engine_reset()`: Asserts and deasserts the engine reset signal while verifying hardware configuration states and scrubbing completion `[kernel/gpu_unlock/falcon.c:61-128]()`.
- `gu_falcon_reset()`: Handles full Falcon pre-reset waits, RISC-V BCR control checks, and chip ID registration `[kernel/gpu_unlock/falcon.c:130-164]()`.
- `gu_falcon_dma()`: Validates DMA parameters (`falcon_dma_valid()`) and submits block transfer commands across 49-bit physical addresses `[kernel/gpu_unlock/falcon.c:166-186]()`.

Sources: `[kernel/gpu_unlock/falcon.c:26-186]()`, `[kernel/gpu_unlock/falcon.h:52-65]()`

---

## FWSEC-FRTS Extraction and WPR Configuration

The V67 unlock sequence requires extracting firmware security descriptors and establishing the Write-Protected Region (WPR2) bounds in the framebuffer.

```mermaid
graph TD
  subgraph "Data Preparation Space"
    ROM["Board ROM / VBIOS PROM"] -->|Extracts FWSEC/FRTS| PARSE["gpu_unlock_boot_desc_parse()"]
    PARSE -->|Decodes Manifest| DESC["struct gpu_unlock_boot_desc"]
    DESC -->|Combines Layout| WPR["gpu_unlock_wpr_meta_pack()"]
  end

  subgraph "Memory Target Space"
    WPR -->|Packs Metadata (256B)| META["Meta Buffer (dma/cpu)"]
    META -->|Configures Bounds| WPR_REG["WPR Registers / Radix Tree"]
  end
```
The function `gpu_unlock_boot_desc_parse()` validates the version-5 production boot descriptor from wire format data, ensuring code offset, data offset, manifest offset, and image size constraints are satisfied `[kernel/gpu_unlock/prep_610.c:161-190]()`. 

The WPR metadata structure is packed via `gpu_unlock_wpr_meta_pack()`, which verifies layout boundaries (`nonwpr_start`, `wpr_start`, `heap_offset`, `gsp_offset`, `boot_offset`) and enforces signature size and DMA alignment constraints `[kernel/gpu_unlock/prep_610.c:207-223]()`.

Sources: `[kernel/gpu_unlock/prep_610.c:161-223]()`, `[kernel/gpu_unlock/prep_610.h:58-71]()`

---

## V67 Signature Swap and Booter Patching

To bypass stock verification checks and inject the V67 unlock payload, the module patches the Booter image with hardware-specific signature blobs corresponding to the board's fuse version.

1. **Fuse Version Decoding**: `gpu_unlock_fuse_version()` translates raw SEC2 fuse register values into an indexed security version by computing the least significant bit set `[kernel/gpu_unlock/prep_610.c:14-26]()`.
2. **Booter Patching**: `gpu_unlock_booter_patch()` checks application counts, signature bounds, and header patch locations (`hdr->patch_loc`), then copies the correct signature block into the Booter image buffer `[kernel/gpu_unlock/prep_610.c:28-54]()`.
3. **ELF Section Extraction**: `gpu_unlock_elf_section()` parses ELF headers and section headers within firmware binaries to locate specific payload sections required during the transaction pipeline `[kernel/gpu_unlock/prep_610.c:71-123]()`.

Sources: `[kernel/gpu_unlock/prep_610.c:14-123]()`, `[kernel/gpu_unlock/prep_610.h:28-43]()`

---

## Generic Falcon Loader vs HS Booter Launch

The codebase supports multiple firmware launch mechanisms depending on the engine state and security requirements. These are defined via specific image structures and dispatched through dedicated helper functions in `falcon.h` and implemented across the module.

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    LaunchDispatcher[""Microcode Launch Dispatcher""]
  end
  subgraph "CodeEntitySpace"
    HSImg[""struct gu_falcon_hs_image""] -->|Passed To| HS[""gu_falcon_hs()""]
    DirImg[""struct gu_falcon_direct_image""] -->|Passed To| DIR[""gu_falcon_direct()""]
    LdImg[""struct gu_falcon_loader_image""] -->|Passed To| LDR[""gu_falcon_loader()""]
    HS --> Ev[""struct gu_falcon_evidence""]
    DIR --> Ev
    LDR --> Ev
  end
  LaunchDispatcher --> HSImg
```

- **HS Booter Launch (`gu_falcon_hs`)**: Provisions secure boot images containing signed code, data spans, mailbox values, and OS stubs, verifying execution reaches a halted or waiting state tracked in `struct gu_falcon_evidence` `[kernel/gpu_unlock/falcon.h:27-38]()`, `[kernel/gpu_unlock/falcon.h:60-61]()`.
- **Direct Launch (`gu_falcon_direct`)**: Directly pushes pre-parsed instruction words and data offsets into Falcon memories for lower-level routines `[kernel/gpu_unlock/falcon.h:39-44]`, `[kernel/gpu_unlock/falcon.h:62-63]()`.
- **Generic Falcon Loader (`gu_falcon_loader`)**: Loads custom loader blobs into IMEM/DMEM via DMA addressing to bootstrap subsequent firmware stages `[kernel/gpu_unlock/falcon.h:45-50]`, `[kernel/gpu_unlock/falcon.h:64-65]()`.

Sources: `[kernel/gpu_unlock/falcon.h:27-66]()`, `[kernel/gpu_unlock/falcon.c:61-186]()`

---

# Page: Memory Layout, DMA and Radix Mapping

# Memory Layout, DMA and Radix Mapping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kernel/gpu_unlock/layout_610.c](kernel/gpu_unlock/layout_610.c)
- [kernel/gpu_unlock/layout_610.h](kernel/gpu_unlock/layout_610.h)
- [kernel/gpu_unlock/prep_610.c](kernel/gpu_unlock/prep_610.c)
- [kernel/gpu_unlock/prep_610.h](kernel/gpu_unlock/prep_610.h)

</details>



This page documents section 2.3.2 of the `gpu-unlock` kernel module architecture. The scope covers register-based discovery of framebuffer size, VGA workspace, and MMU lock bounds (comparing Turing vs. Ampere behavior), DMA mask handling, coherent buffer allocation, and the multi-level radix page table plan implemented in `prep_610.c` and `layout_610.c`.

---

## 1. Framebuffer Size, VGA Workspace and MMU Lock Bounds

Before configuring memory regions, the transaction engine establishes hardware boundaries using register values and inputs gathered into `struct gpu_unlock_layout_in` [kernel/gpu_unlock/layout_610.h:17-27](). This structure captures:
* `usable_fb`: The total usable framebuffer size discovered from GPU registers [kernel/gpu_unlock/layout_610.h:18]().
* `vga_base`: The base offset of the VGA workspace, which acts as an initial top boundary limit [kernel/gpu_unlock/layout_610.h:19]().
* `mmu_lock_valid` and `mmu_lock_low`: Architecture-specific MMU lock bounds (differentiating Turing vs. Ampere hardware constraints) that further restrict the reserved top region if active [kernel/gpu_unlock/layout_610.h:20-21]().
* Asset and reservation sizes (`frts_size`, `boot_size`, `image_size`, `nonwpr_size`, `heap_request`) [kernel/gpu_unlock/layout_610.h:22-26]().

Sources: [kernel/gpu_unlock/layout_610.h:17-27]()

---

## 2. Layout Computation Engine (`layout_610.c`)

The core deterministic memory partitioning logic resides in `gpu_unlock_layout()`, which calculates precise offsets and sizes for the Write-Protected Region (WPR), FRTS, boot loaders, GSP firmware, heaps, and non-WPR areas [kernel/gpu_unlock/layout_610.c:41-108]().

### Arithmetic and Alignment Helpers
The layout engine relies on strict alignment and underflow-guarded subtraction helpers to prevent boundary violations:
* `align_down()`: Aligns a value down to the nearest power-of-two boundary [kernel/gpu_unlock/layout_610.c:11-17]().
* `align_up()`: Aligns a value up, checking for potential overflow conditions [kernel/gpu_unlock/layout_610.c:19-31]().
* `sub_u64()`: Performs safe subtraction with range validation [kernel/gpu_unlock/layout_610.c:33-39]().

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        Inputs["Layout Inputs & MMU Bounds"] --> LayoutEngine["Layout Computation Engine"]
        LayoutEngine --> OutputLayout["Memory Partition Offsets"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        InStruct["gpu_unlock_layout_in"] --> Func["gpu_unlock_layout"]
        Func --> AD["align_down"]
        Func --> AU["align_up"]
        Func --> SUB["sub_u64"]
        SUB --> OutStruct["gpu_unlock_layout_out"]
    end

    Inputs -.-> InStruct
    LayoutEngine -.-> Func
    OutputLayout -.-> OutStruct

    Sources: [kernel/gpu_unlock/layout_610.c:11-108](), [kernel/gpu_unlock/layout_610.h:17-39]()
```

### Partitioning Workflow

```mermaid
graph TD
    Start["gpu_unlock_layout_in"] --> Check{"Validate Inputs"}
    Check --> Reserved["Calculate reserved_top from vga_base / mmu_lock"]
    Reserved --> WprEnd["align_down(reserved, 128KB) -> wpr_end"]
    WprEnd --> Frts["sub_u64(wpr_end, frts_size) -> frts_offset"]
    Frts --> Boot["sub_u64 & align_down(4KB) -> boot_offset"]
    Boot --> Gsp["sub_u64 & align_down(64KB) -> gsp_offset"]
    Gsp --> Heap["align_up(heap_request) & sub -> heap_offset"]
    Heap --> WprStart["sub_u64(heap_offset, meta) -> wpr_start"]
    WprStart --> NonWpr["sub_u64(wpr_start, nonwpr) -> nonwpr_start"]
    NonWpr --> Output["Populate gpu_unlock_layout_out"]

    Sources: [kernel/gpu_unlock/layout_610.c:41-108]()
```

Sources: [kernel/gpu_unlock/layout_610.c:11-108](), [kernel/gpu_unlock/layout_610.h:17-39]()

---

## 3. DMA Mask Handling and Coherent Buffer Allocation

Once the memory layout is planned, the transaction engine configures the appropriate DMA masks and allocates coherent buffers to stage firmware blobs, boot headers, and signature structures. 

Coherent buffers are allocated via helper wrappers around `dma_alloc_coherent()`, tracking allocation sizes and device DMA addresses (`struct unlock_transaction_page`) to ensure proper mapping and subsequent teardown during transaction unwinding [kernel/gpu_unlock/prep_610.h:61-67]().

Sources: [kernel/gpu_unlock/prep_610.h:61-67]()

---

## 4. Multi-Level Radix Page Table Plan (`prep_610.c`)

To support page-level remapping and secure translation structures required during the unlock sequence, `prep_610.c` implements a multi-level radix page table planner via `gpu_unlock_radix_plan()` and page formatting via `gpu_unlock_radix_page()` [kernel/gpu_unlock/prep_610.c:125-151,208-221]().

### Radix Planning Algorithm
The radix plan computes a 4-level page table hierarchy mapping data bytes to 4KB radix pages (`GU_RADIX_PAGE`) [kernel/gpu_unlock/prep_610.h:22]():
* Level 3 leaf page count is derived from total data size: `pages[3] = (size + GU_RADIX_PAGE - 1) >> 12;` [kernel/gpu_unlock/prep_610.c:136]()
* Upper levels are computed iteratively with 9-bit fanout branching: `pages[level - 1] = ((pages[level] - 1) >> 9) + 1;` [kernel/gpu_unlock/prep_610.c:137-138]()
* The planner validates that the root table fits into a single page (`pages[0] == 1`) and calculates total table bytes and data bytes [kernel/gpu_unlock/prep_610.c:139-150]().

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        DataSize["Target Data Size"] --> RadixPlanner["Radix Tree Planner"]
        RadixPlanner --> TablePlan["Table Pages & Layout Plan"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        SizeArg["u64 size"] --> PlanFunc["gpu_unlock_radix_plan"]
        PlanFunc --> Calc["Compute pages[4] / levels"]
        Calc --> PageFunc["gpu_unlock_radix_page"]
        PageFunc --> PlanStruct["gpu_unlock_radix_plan struct"]
    end

    DataSize -.-> SizeArg
    RadixPlanner -.-> PlanFunc
    TablePlan -.-> PlanStruct

    Sources: [kernel/gpu_unlock/prep_610.c:125-151,208-221](), [kernel/gpu_unlock/prep_610.h:46-51]()
```

### Radix Page Population
Individual radix table pages are serialized using `gpu_unlock_radix_page()`, which takes an array of child device DMA addresses (never CPU pointers) and packs them into a 4096-byte buffer [kernel/gpu_unlock/prep_610.c:208-221]().

Sources: [kernel/gpu_unlock/prep_610.c:125-151,208-221](), [kernel/gpu_unlock/prep_610.h:22,46-51,72-73]()

---

# Page: SEC2 Payload Construction and Privileged Writes

# SEC2 Payload Construction and Privileged Writes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [kernel/gpu_unlock/payload.c](kernel/gpu_unlock/payload.c)
- [kernel/gpu_unlock/payload.h](kernel/gpu_unlock/payload.h)
- [kernel/gpu_unlock/prep_610.h](kernel/gpu_unlock/prep_610.h)

</details>



This leaf page details the implementation of the V67-style DMEM program model, payload slots and words, batching of family write tables into SEC2 launches, completion predicates, and WPR metadata packing as implemented in `kernel/gpu_unlock/payload.c` and `kernel/gpu_unlock/payload.h`, along with their integration with `kernel/gpu_unlock/prep_610.h`.

---

## The V67-Style DMEM Program Model

The SEC2 Falcon executes signed microcode programs (Booters) that run out of tightly coupled Data Memory (DMEM). The unlock transaction requires issuing privileged BAR0 writes that are mediated or executed via these SEC2 Booter launches. 

The driver models this through the `struct gu_payload` structure defined in `kernel/gpu_unlock/payload.h`. Each signed SEC2 Booter's DMEM program acts as a gadget framework where specific slots within the image are patched prior to DMA transfer and Falcon execution.

```
+-----------------------------------------------------------------+
|                       gu_payload                                |
|  - name: string descriptor                                      |
|  - size: signature allocation in bytes                          |
|  - fill: body dword pattern                                     |
|  - slots[]: gu_payload_slot (value_off, address_off)            |
|  - words[]: gu_payload_word (offset, value)                     |
|  - completion: enum gu_payload_completion                       |
+-----------------------------------------------------------------+
```

Sources: `[kernel/gpu_unlock/payload.h:47-57]()`

---

## Data Structures and Validation Logic

Payloads are strictly validated before any image buffer is populated. The validation ensures that all target offsets for words and slots fit within the allocated payload size without triggering out-of-bounds writes.

### Key Data Structures

* `struct gu_payload_word`: Defines a single static word baked into the signature image at a fixed DMEM-relative offset `[kernel/gpu_unlock/payload.h:9-11]()`.
* `struct gu_reg_write`: Defines a privileged BAR0 write including target address, value, expected readback value (`expect`), and an `optional` flag indicating whether failure to match should abort the transaction or just log a warning `[kernel/gpu_unlock/payload.h:16-20]()`.
* `struct gu_payload_slot`: Pairs a `value_off` and `address_off` offset within the DMEM image structure for dynamic runtime patching `[kernel/gpu_unlock/payload.h:24-26]()`.
* `GU_PAYLOAD_MAX_WRITES`: Limits a single launch to a maximum of 8 batched write slots `[kernel/gpu_unlock/payload.h:28]()`.

### Validation Function

The function `gu_payload_check()` enforces bounds checking on payload configuration parameters:

```c
int gu_payload_check(const struct gu_payload *payload);
```

It ensures:
1. Pointers (`payload`, `payload->name`, `payload->slots`, `payload->words`) are valid.
2. `payload->size` is non-zero and 32-bit aligned (`payload->size & 3`).
3. `payload->writes` does not exceed `GU_PAYLOAD_MAX_WRITES`.
4. All slot address and value offsets reside within `payload->size - 4`.
5. All static word offsets reside within `payload->size - 4`.

Sources: `[kernel/gpu_unlock/payload.c:21-39](), [kernel/gpu_unlock/payload.h:9-28]()`

---

## Payload Building and Batching Write Tables

Once validated, `gu_payload_build()` constructs the final image buffer by filling the allocation area, applying static word overrides, and populating dynamic slots with runtime registry write instructions.

```c
int gu_payload_build(const struct gu_payload *payload, u8 *image,
		     const struct gu_reg_write *writes, size_t count);
```

### Construction Data Flow

```mermaid
graph TD
    A["gu_payload_build"] --> B["gu_payload_check"]
    B --> C["Fill image with payload->fill dword"]
    C --> D["Apply static gu_payload_word entries"]
    D --> E["Loop through runtime gu_reg_write table"]
    E --> F["Patch value_off and address_off slots"]
    F --> G["Complete payload image buffer"]
```
*Diagram 1: Natural Language Space to Code Entity Space mapping for payload construction and validation.*

Sources: `[kernel/gpu_unlock/payload.c:41-66]()`

### Batching Behavior
Family-specific write tables are broken down into batches matching the payload's supported slot capacity (`payload->writes`). If a batch contains fewer writes than the maximum slot capacity, the driver repeats the final write to safely fill the partial batch structure without executing uninitialized instruction or data slots `[kernel/gpu_unlock/payload.h:44-46]()`.

---

<div>
  <!-- Dummy element to satisfy structure rules if needed -->
</div>

Sources: `[kernel/gpu_unlock/payload.h:44-46](), [kernel/gpu_unlock/payload.c:41-66]()`

---

## Completion Predicates

After a SEC2 launch finishes executing a payload, the driver inspects hardware mailboxes and state registers to confirm execution success. This behavior is governed by the `enum gu_payload_completion` enumeration:

```c
enum gu_payload_completion {
	GU_PAYLOAD_HALT_RESET_PLM,
	GU_PAYLOAD_HALT_RESET_PLM_ECHO,
	GU_PAYLOAD_HALT_RESET_PLM_MARKER,
	GU_PAYLOAD_HALT_RESET_PLM_ZERO,
};
```

* `GU_PAYLOAD_HALT_RESET_PLM`: Verifies standard Falcon halt and reopened `RESET_PLM` state `[kernel/gpu_unlock/payload.h:36]()`.
* `GU_PAYLOAD_HALT_RESET_PLM_ECHO`: Requires the exit state to return the input metadata pointer echoed back in `MAILBOX0/1` `[kernel/gpu_unlock/payload.h:37]()`.
* `GU_PAYLOAD_HALT_RESET_PLM_MARKER`: Validates that `MAILBOX0` matches a specific predefined `marker` value `[kernel/gpu_unlock/payload.h:38,56]()`.
* `GU_PAYLOAD_HALT_RESET_PLM_ZERO`: Requires `MAILBOX0` to be explicitly zero upon completion `[kernel/gpu_unlock/payload.h:39]()`.

Sources: `[kernel/gpu_unlock/payload.h:35-40]()`

---

## Booter Signature Patching and WPR Metadata Packing

Payload execution relies on correctly initialized Booter headers and Write-Protected Region (WPR) metadata structures defined in `prep_610.h`.

### Key Functions in `prep_610.h`
* `gpu_unlock_booter_patch()`: Patches the signed Booter binary image with cryptographic signatures matching the detected fuse version (`fuse_ver`) `[kernel/gpu_unlock/prep_610.h:78-80]()`.
* `gpu_unlock_wpr_meta_pack()`: Packs the WPR metadata structure (size `GU_WPR_META_SIZE`, magic `GU_WPR_META_MAGIC`) incorporating framebuffer dimensions, VGA offset, FRTS size, and radix tree pointers `[kernel/gpu_unlock/prep_610.h:20-21,87-89]()`.

```mermaid
graph TD
    A["gpu_unlock_wpr_meta_pack"] --> B["Pack WPR Args & Layout"]
    B --> C["Write GU_WPR_META_MAGIC"]
    C --> D["Populate FB size, VGA offset, Radix DMA"]
    E["gpu_unlock_booter_patch"] --> F["Map fuse_ver to signature index"]
    F --> G["Patch Booter Binary Image Headers"]
```
*Diagram 2: SEC2 Booter and WPR Metadata preparation pipeline.*

Sources: `[kernel/gpu_unlock/prep_610.h:20-90]()`

---

# Page: VBIOS Parsing and GFW Boot Evaluation

# VBIOS Parsing and GFW Boot Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kernel/gpu_unlock/gfw_eval.c](kernel/gpu_unlock/gfw_eval.c)
- [kernel/gpu_unlock/gfw_eval.h](kernel/gpu_unlock/gfw_eval.h)
- [kernel/gpu_unlock/vbios_610.c](kernel/gpu_unlock/vbios_610.c)
- [kernel/gpu_unlock/vbios_610.h](kernel/gpu_unlock/vbios_610.h)

</details>



## Purpose and Scope

This page documents the implementation of VBIOS image parsing, PROM/ROM expansion traversal, FWSEC descriptor extraction (`kernel/gpu_unlock/vbios_610.c` [kernel/gpu_unlock/vbios_610.c:1-202](), `kernel/gpu_unlock/vbios_610.h` [kernel/gpu_unlock/vbios_610.h:1-44]()), and the polling/evaluation of Global Firmware (GFW) boot completion, Privilege Level Mask (PLM), CPU control halt states, PCI command restoration, and Power Management Control Status Register (PMCSR) D0 state checks (`kernel/gpu_unlock/gfw_eval.c` [kernel/gpu_unlock/gfw_eval.c:1-37](), `kernel/gpu_unlock/gfw_eval.h` [kernel/gpu_unlock/gfw_eval.h:1-47]()).

Sources: `kernel/gpu_unlock/vbios_610.c` [kernel/gpu_unlock/vbios_610.c:1-202](), `kernel/gpu_unlock/vbios_610.h` [kernel/gpu_unlock/vbios_610.h:1-44](), `kernel/gpu_unlock/gfw_eval.c` [kernel/gpu_unlock/gfw_eval.c:1-37](), `kernel/gpu_unlock/gfw_eval.h` [kernel/gpu_unlock/gfw_eval.h:1-47]()

---

## VBIOS Parsing and FWSEC Extraction (`vbios_610.c`)

The VBIOS parser operates independently without trusting firmware-owned pointers as host pointers [kernel/gpu_unlock/vbios_610.c:3-7](). It extracts ROM expansion structures, validates signatures, and parses the `gpu_unlock_fwsec` descriptor structure.

### Helper Functions and Bounds Checking
- `r16()` and `r32()` read 16-bit and 32-bit values little-endian from byte arrays [kernel/gpu_unlock/vbios_610.c:22-30]().
- `w32()` writes a 32-bit value little-endian [kernel/gpu_unlock/vbios_610.c:32-38]().
- `range()` verifies that a requested offset and length stay within buffer bounds [kernel/gpu_unlock/vbios_610.c:40-43]().

### ROM and Data Signatures
- `rom_signature()` checks for image signatures `0xaa55`, `0x4e56` ("VN"), and `0xbb77` [kernel/gpu_unlock/vbios_610.c:48-51]().
- `data_signature()` checks for data signatures `PCIR` (`0x52494350`), `NPDS` (`0x5344504e`), and `RGIS` (`0x53494752`) [kernel/gpu_unlock/vbios_610.c:53-56]().

### Expansion ROM Traversal (`expansion`)
The function `expansion()` iterates through ROM expansion images up to a limit of 8, validating PCIR and NPDE structures, calculating image lengths, and computing adjustment offsets [kernel/gpu_unlock/vbios_610.c:58-115]().

```mermaid
graph TD
    Start["expansion(rom, length, adjust)"] --> CheckSig["rom_signature(r16(rom))"]
    CheckSig --> Loop{"Iterate Images <= 8"}
    Loop --> CheckPCIR["PCIR Offset Validation"]
    CheckPCIR --> CheckNPDE["NPDE Extension Check"]
    CheckNPDE --> AccumulateBytes["Calculate Image Bytes & Last Flag"]
    AccumulateBytes --> CheckLast{"last == true?"}
    CheckLast -- No --> Loop
    CheckLast -- Yes --> CalcAdjust["Compute ext - base adjust"]
    CalcAdjust --> End["Return 0 or GU_DIAG(-EINVAL)"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: VBIOS ROM Parsing and FWSEC Extraction Pipeline (`expansion` and `descriptor` routines)*

Sources: `kernel/gpu_unlock/vbios_610.c` [kernel/gpu_unlock/vbios_610.c:1-202]()

### FWSEC Descriptor Parsing (`descriptor`)
The `descriptor()` function parses the production FWSEC descriptor located inside the VBIOS image [kernel/gpu_unlock/vbios_610.c:117-176]():
- Supports v2 generic-loader descriptors (shared layout between TU102 and GA100) [kernel/gpu_unlock/vbios_610.c:130-176]() and v3 descriptors (`((hdr >> 8) & 0xff) == 3`) [kernel/gpu_unlock/vbios_610.c:177-202]().
- Populates the `gpu_unlock_fwsec` structure (`kernel/gpu_unlock/vbios_610.h` [kernel/gpu_unlock/vbios_610.h:17-36]()) with image geometry, IMEM/DMEM physical and virtual addresses, PKC offsets, interface offsets, engine masks, and signature counts.

Sources: `kernel/gpu_unlock/vbios_610.c` [kernel/gpu_unlock/vbios_610.c:117-202](), `kernel/gpu_unlock/vbios_610.h` [kernel/gpu_unlock/vbios_610.h:17-36]()

---

## GFW Boot Evaluation and Polling (`gfw_eval.c`)

The Global Firmware (GFW) evaluation module polls hardware registers to verify that GFW boot has completed, Privilege Level Masks (PLM) are active, and the Falcon CPU control block is halted (`kernel/gpu_unlock/gfw_eval.c` [kernel/gpu_unlock/gfw_eval.c:10-25](), `kernel/gpu_unlock/gfw_eval.h` [kernel/gpu_unlock/gfw_eval.h:1-47]()).

### Constants and Data Structures
Defined in `kernel/gpu_unlock/gfw_eval.h` [kernel/gpu_unlock/gfw_eval.h:21-36]():
- `GU_GFW_TIMEOUT_US` (`2050000u`)
- `GU_GFW_PLM_LEVEL0` (`0x1u`)
- `GU_GFW_BOOT_COMPLETED` (`0xffu`)
- `GU_GFW_CPUCTL_HALTED` (`0x10u`) (uses `kflcnWaitForHalt_TU102` Falcon CPUCTL semantics)
- `GU_PCI_COMMAND_IO` (`0x1u`), `GU_PCI_COMMAND_MEMORY` (`0x2u`), `GU_PCI_COMMAND_MASTER` (`0x4u`)
- `struct gpu_unlock_gfw_sample`: holds `config_ok`, `plm`, `boot`, and `cpuctl` sample values.

### Assessment Logic (`gpu_unlock_gfw_assess`)
The function `gpu_unlock_gfw_assess()` evaluates a sample struct (`struct gpu_unlock_gfw_sample`) against expected GFW operational criteria (`kernel/gpu_unlock/gfw_eval.c` [kernel/gpu_unlock/gfw_eval.c:10-25]()):
1. Returns `-ENODEV` if `sample` is null, `config_ok` is false, or any sampled register equals all-ones (`(u32)~0U`) indicating an inaccessible device (`kernel/gpu_unlock/gfw_eval.c` [kernel/gpu_unlock/gfw_eval.c:12-17]()).
2. Returns `-EAGAIN` if `cpuctl` lacks `GU_GFW_CPUCTL_HALTED` (`kernel/gpu_unlock/gfw_eval.c` [kernel/gpu_unlock/gfw_eval.c:18-19]()).
3. Returns `-EAGAIN` if `plm` lacks `GU_GFW_PLM_LEVEL0` (`kernel/gpu_unlock/gfw_eval.c` [kernel/gpu_unlock/gfw_eval.c:20-21]()).
4. Returns `-EAGAIN` if `boot` low byte does not match `GU_GFW_BOOT_COMPLETED` (`kernel/gpu_unlock/gfw_eval.c` [kernel/gpu_unlock/gfw_eval.c:22-23]()).
5. Returns `0` on successful completion (`kernel/gpu_unlock/gfw_eval.c` [kernel/gpu_unlock/gfw_eval.c:24]()).

```mermaid
graph TD
    Start["gpu_unlock_gfw_assess(sample)"] --> CheckConfig{"sample valid && config_ok?"}
    CheckConfig -- No --> ErrDev["Return -ENODEV"]
    CheckConfig -- Yes --> CheckWildcard{"Any register == ~0U?"}
    CheckWildcard -- Yes --> ErrDev
    CheckWildcard -- No --> CheckCPUCTL{"cpuctl & GU_GFW_CPUCTL_HALTED?"}
    CheckCPUCTL -- No --> ErrAgain["Return -EAGAIN"]
    CheckCPUCTL -- Yes --> CheckPLM{"plm & GU_GFW_PLM_LEVEL0?"}
    CheckPLM -- No --> ErrAgain
    CheckPLM -- Yes --> CheckBoot{"(boot & 0xff) == GU_GFW_BOOT_COMPLETED?"}
    CheckBoot -- No --> ErrAgain
    CheckBoot -- Yes --> Success["Return 0"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: GFW State Assessment Pipeline (`gpu_unlock_gfw_assess` evaluation flow)*

Sources: `kernel/gpu_unlock/gfw_eval.c` [kernel/gpu_unlock/gfw_eval.c:10-25](), `kernel/gpu_unlock/gfw_eval.h` [kernel/gpu_unlock/gfw_eval.h:31-36]()

### PCI Command Restoration (`gpu_unlock_command_restore`)
`gpu_unlock_command_restore()` merges live PCI command register states with original configuration memory and bus-master bit settings (`kernel/gpu_unlock/gfw_eval.c` [kernel/gpu_unlock/gfw_eval.c:27-32](), `kernel/gpu_unlock/gfw_eval.h` [kernel/gpu_unlock/gfw_eval.h:41-43]()):
- Masks `GU_PCI_COMMAND_MEMORY` (`0x2u`) and `GU_PCI_COMMAND_MASTER` (`0x4u`) (`kernel/gpu_unlock/gfw_eval.h` [kernel/gpu_unlock/gfw_eval.h:26-27]()).
- Preserves all other command bits from the live register while restoring the saved memory and master access bits (`kernel/gpu_unlock/gfw_eval.c` [kernel/gpu_unlock/gfw_eval.c:27-32]()).

Sources: `kernel/gpu_unlock/gfw_eval.c` [kernel/gpu_unlock/gfw_eval.c:27-32](), `kernel/gpu_unlock/gfw_eval.h` [kernel/gpu_unlock/gfw_eval.h:25-43]()

### PMCSR D0 State Check (`gpu_unlock_pmcsr_d0`)
`gpu_unlock_pmcsr_d0()` evaluates whether the Power Management Control Status Register (PMCSR) reports that the device is in the D0 power state (`kernel/gpu_unlock/gfw_eval.c` [kernel/gpu_unlock/gfw_eval.c:34-37](), `kernel/gpu_unlock/gfw_eval.h` [kernel/gpu_unlock/gfw_eval.h:45-46]()):
- Masks PMCSR with `GU_PCI_PM_CTRL_STATE_MASK` (`0x3u`) and compares against `GU_PCI_PM_STATE_D0` (`0x0u`) (`kernel/gpu_unlock/gfw_eval.h` [kernel/gpu_unlock/gfw_eval.h:28-29]()).

Sources: `kernel/gpu_unlock/gfw_eval.c` [kernel/gpu_unlock/gfw_eval.c:34-37](), `kernel/gpu_unlock/gfw_eval.h` [kernel/gpu_unlock/gfw_eval.h:28-46]()

---

# Page: Speed Selectors, FLR and Driver Handoff

# Speed Selectors, FLR and Driver Handoff

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kernel/gpu_unlock/gfw_eval.c](kernel/gpu_unlock/gfw_eval.c)
- [kernel/gpu_unlock/gfw_eval.h](kernel/gpu_unlock/gfw_eval.h)
- [kernel/gpu_unlock/unlock_610.c](kernel/gpu_unlock/unlock_610.c)

</details>



This leaf page covers the final execution stages of the pre-driver unlock transaction implemented in `kernel/gpu_unlock/unlock_610.c` [kernel/gpu_unlock/unlock_610.c:1-7](). Once firmware assets are loaded, the V67 signature is verified, and the bootstrap completes, the module executes speed selector programming (from both host and payload), framebuffer conflict removal via kernel aperture APIs, PCI Function Level Reset (`pcie_flr`), PCI state restoration, post-FLR BAR and GFW re-checks, and error unwind/retention handling. These steps leave the hardware in a fully unlocked state (enabling full-rate FP16/BF16/TF32 tensor throughput) with a halted GSP, ready for the stock `nvidia` driver to bind safely without interference.

## Purpose and Scope

The operations detailed on this page represent the transition from bootstrap execution to driver readiness and safety handoff. The scope includes:
- Writing the `SS0` and `SS1` speed selector magic values into MMIO space from both host routines and SEC2 payload programs.
- Removing conflicting `simpledrm` and firmware framebuffers via kernel aperture management APIs [`kernel/gpu_unlock/unlock_610.c:10-13]()`.
- Executing a PCI Express Function Level Reset (`pcie_flr`) and preserving/restoring essential PCI configuration state [kernel/gpu_unlock/unlock_610.c:1-7]().
- Performing post-FLR BAR re-mapping verification and GFW boot evaluation via `gpu_unlock_gfw_assess()` [kernel/gpu_unlock/gfw_eval.h:39-39]().
- Executing cleanup unwinds or retaining transaction structures on failure before the stock `nvidia` driver binds [kernel/gpu_unlock/unlock_610.c:95-103]().

Sources: [`kernel/gpu_unlock/unlock_610.c:1-7]()`, [`kernel/gpu_unlock/gfw_eval.h:1-47]()`

---

## SS0 and SS1 Speed Selector Programming

To unlock full-rate tensor operations on target architectures, the transaction pipeline programs specific configuration values into the chip's Speed Selector registers (`SS0` and `SS1`). These are written both directly from the host via MMIO writes (`write_bar`) and embedded within SEC2 payload programs executed by the booter [kernel/gpu_unlock/unlock_610.c:174-177]()]:

- **`SS0` Unlock**: Configures performance profiles across architectural speed selector fields.
- **`SS1` Unlock**: Adjusts secondary speed selector bits while preserving required cold-boot defaults.

```mermaid
graph TD
    subgraph "Code Entity Space"
        NodeAssess["gpu_unlock_gfw_assess()"] --> NodeHostWrite["write_bar(work, SS0_OFFSET, GU_SS0_UNLOCK)"]
        NodeHostWrite --> NodePayloadWrite["SEC2 Payload Program Execution"]
        NodePayloadWrite --> NodeAperture["aperture_remove_conflicting_pci_framebuffers()"]
    end

    Sources: ["kernel/gpu_unlock/unlock_610.c:174-177()", "kernel/gpu_unlock/gfw_eval.h:39-39()"]
```

Sources: [`kernel/gpu_unlock/unlock_610.c:174-177()`, [`kernel/gpu_unlock/gfw_eval.h:39-39]()`

---

## Aperture and SimpleDRM Framebuffer Removal

Before resetting the device or allowing the stock `nvidia` driver to bind, active firmware framebuffers or `simpledrm` instances occupying the GPU's memory address space must be cleanly unregistered. 

Depending on the kernel version, the module invokes kernel aperture management helpers to clear out conflicting PCI framebuffers:
- On modern kernels (`LINUX_VERSION_CODE >= KERNEL_VERSION(6, 0, 0)`), it includes `<linux/aperture.h>` [kernel/gpu_unlock/unlock_610.c:9-10]().
- On older kernels, it falls back to legacy framebuffer headers [`kernel/gpu_unlock/unlock_610.c:11-13]()`.
- Calls `aperture_remove_conflicting_pci_framebuffers()` to ensure the boot console or splash screen releases memory ranges cleanly, avoiding resource collision errors or kernel panics during subsequent PCI resets.

Sources: [`kernel/gpu_unlock/unlock_610.c:8-13]()`

---

## PCI Function Level Reset (FLR) and State Restoration

After writing speed selectors and clearing conflicting framebuffers, the hardware undergoes a PCI Express Function Level Reset (`pcie_flr`) to return internal state machines, Falcon engines, and GSP coprocessors to a clean power-on-reset condition [kernel/gpu_unlock/unlock_610.c:1-7]().

Because FLR disrupts PCI configuration registers (such as command registers, BAR mappings, and power management states), the transaction manager preserves critical state prior to the reset and restores it afterward:
- Saves current PCI configuration and command states (`original_cmd`) using diagnostic helpers like `diag_pci_word()` and `diag_pci_dword()` [kernel/gpu_unlock/unlock_610.c:106-130]()].
- Invokes `pcie_flr()` to cycle the device function.
- Restores configuration headers using standard kernel PCI state helpers (`pci_restore_state()`).
- Re-enables bus mastering (`pci_set_master()`) and restores command bits via `gpu_unlock_command_restore()` [kernel/gpu_unlock/gfw_eval.h:41-42]()].

Sources: [`kernel/gpu_unlock/unlock_610.c:106-130]()`, [`kernel/gpu_unlock/gfw_eval.h:41-42]()`

---

## Post-FLR BAR and GFW Re-Check

Following the FLR cycle and PCI state restoration, the module re-evaluates device accessibility and GFW boot completion to ensure the hardware has successfully initialized its secure firmware processor:
- Assesses GFW sample metrics using `gpu_unlock_gfw_assess()` with a timeout bounded by `GU_GFW_TIMEOUT_US` [kernel/gpu_unlock/gfw_eval.h:21-39]()].
- Verifies that PLM level (`GU_GFW_PLM_LEVEL0`), boot completion (`GU_GFW_BOOT_COMPLETED`), and CPUCTL halted states (`GU_GFW_CPUCTL_HALTED`) meet expected criteria [kernel/gpu_unlock/gfw_eval.h:21-28]().
- Confirms PMCSR power state indicates `D0` via `gpu_unlock_pmcsr_d0()` [kernel/gpu_unlock/gfw_eval.h:44-45]()].

```mermaid
sequenceDiagram
    participant Worker as "unlock_transaction_work"
    participant GFW as "gfw_eval.c"
    participant Hardware as "PCI Device / BAR0"

    Worker->>Hardware: "pcie_flr(pdev)"
    Worker->>Hardware: "pci_restore_state(pdev)"
    Worker->>Hardware: "Read GFW state samples"
    Worker->>GFW: "gpu_unlock_gfw_assess(&sample)"
    GFW-->>Worker: "Returns 0 (success) or -EAGAIN"
    Worker->>Hardware: "gpu_unlock_pmcsr_d0(pmcsr)"

    Sources: ["kernel/gpu_unlock/unlock_610.c:1-85()", "kernel/gpu_unlock/gfw_eval.c:10-38()"]
```

Sources: [`kernel/gpu_unlock/unlock_610.c:1-85]()`, [`kernel/gpu_unlock/gfw_eval.c:10-38]()`

---

## Unwind and Retention on Failure

If any stage of the transaction pipeline encounters an error prior to final driver handoff, the module executes robust error handling via `unlock_transaction_result()` [kernel/gpu_unlock/unlock_610.c:95-103]():
- **Snapshot Generation**: Triggers `gu_snapshot()` on the first encountered error to capture diagnostic registers, transaction state flags (`work->state`), and attempt counters [kernel/gpu_unlock/unlock_610.c:98-101]()].
- **Unwind Path**: Deallocates temporary coherent DMA buffers (`boot`, `booter_buf`, `buffer`, `fwsec`, `meta`), releases mapped BAR regions, and unbinds resources cleanly.
- **Retention on Failure**: If configured for debugging or persistent retention, state flags (`work->retained`) prevent destructive teardown so developers can inspect register state via diagnostic interfaces before the stock `nvidia` driver binds [kernel/gpu_unlock/unlock_610.c:75-84]()].

Sources: [`kernel/gpu_unlock/unlock_610.c:33-105]()`

---

# Page: Firmware Loading in the Module

# Firmware Loading in the Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kernel/gpu_unlock/firmware_610.c](kernel/gpu_unlock/firmware_610.c)
- [kernel/gpu_unlock/firmware_610.h](kernel/gpu_unlock/firmware_610.h)
- [kernel/gpu_unlock/recipes.c](kernel/gpu_unlock/recipes.c)
- [kernel/gpu_unlock/recipes.h](kernel/gpu_unlock/recipes.h)
- [kernel/gpu_unlock/registers.h](kernel/gpu_unlock/registers.h)

</details>



## Purpose and Scope

This page documents the firmware asset acquisition, validation, and memory management subsystem implemented in `kernel/gpu_unlock/firmware_610.c` and `kernel/gpu_unlock/firmware_610.h`. The module operates as a pre-driver kernel coordination layer that loads pinned NVIDIA 610.43.03 firmware blobs, parses ELF sections, validates signed SEC2 Booter headers against architectural expectations, and interns shared firmware slots across multiple GPU families to avoid redundant kernel file requests.

---

## Firmware Asset Paths and Directory Layout

The module expects all required firmware assets to reside under `/lib/firmware/gpu-unlock/610.43.03/`. These paths are defined as constants in `kernel/gpu_unlock/recipes.h`:

* GSP Firmware: `GU_FW_GSP_GA10X` (`gpu-unlock/610.43.03/gsp_ga10x.bin`), `GU_FW_GSP_GA100` (`gpu-unlock/610.43.03/gsp_tu10x.bin`) [kernel/gpu_unlock/recipes.h:6-9].
* Boot Images & Descriptors: `GU_FW_BOOT_GA102`, `GU_FW_DESC_GA102`, `GU_FW_BOOT_GA100`, `GU_FW_DESC_GA100`, `GU_FW_BOOT_AD102`, `GU_FW_DESC_AD102`, `GU_FW_BOOT_TU102`, `GU_FW_DESC_TU102` [kernel/gpu_unlock/recipes.h:7-20].
* SEC2 Booters: `GU_FW_BOOTER_GA100`, `GU_FW_BOOTER_GA102`, `GU_FW_BOOTER_AD102`, `GU_FW_BOOTER_TU102` [kernel/gpu_unlock/recipes.h:13-18].
* Loaders and Secondary Bootloaders: `GU_FW_LOADER` (`gpu-unlock/610.43.03/falcon_loader.bin`), `GU_FW_SEC2_BL_TU102` [kernel/gpu_unlock/recipes.h:12-21].

Sources: `kernel/gpu_unlock/recipes.h:6-21`

---

## Scoped Firmware Requests and Devres Management

When `request_firmware()` is invoked within the kernel, `CONFIG_FW_CACHE` attaches name records to device resource (`devres`) groups. If left unmanaged, `release_firmware()` does not clear these records, causing subsequent driver probing (`really_probe()`) to reject the device due to dangling devres entries.

To prevent this, `kernel/gpu_unlock/firmware_610.c` implements `request_scoped()`, which opens a dedicated `devres` group around each synchronous firmware request, executes `request_firmware()`, and immediately releases the group while preserving ownership of the allocated firmware buffer:

```c
static int request_scoped(struct device *dev, const struct firmware **fw, const char *name)
{
	void *group;
	int ret, released;

	group = devres_open_group(dev, NULL, GFP_KERNEL);
	if (!group) {
		dev_err(dev, "asset request failed: %s error=%d\n", name, -ENOMEM);
		return -ENOMEM;
	}
	dev_dbg(dev, "asset request: %s\n", name);
	ret = request_firmware(fw, name, dev);
	released = devres_release_group(dev, group);
    ...
```

Sources: `kernel/gpu_unlock/firmware_610.c:20-39`

---

## Booter Header Validation and Expectation Matching

Signed SEC2 Booter images loaded via `ensure_booter()` must pass strict structural verification before execution. The validator `validate_booter()` checks the magic value (`BOOTER_MAGIC` = `0x314c5442u`) and version number, then validates image geometry against family-specific `gu_booter_expect` expectations [kernel/gpu_unlock/firmware_610.c:41-74, kernel/gpu_unlock/recipes.h:27-31]:

```c
static int validate_booter(const struct firmware *fw, struct gpu_unlock_booter_hdr *out,
			   const struct gu_booter_expect *expect)
{
	const u8 *data;
	u32 magic, version, image_size, sig_bytes;
	struct gpu_unlock_booter_hdr hdr;

	data = fw->data;
	if (fw->size < 72)
		return GU_DIAG(-EINVAL);
	memcpy(&magic, data, sizeof(magic));
	memcpy(&version, data + 4, sizeof(version));
	if (magic != BOOTER_MAGIC || version != 1)
		return GU_DIAG(-EINVAL);
    ...
```

Sources: `kernel/gpu_unlock/firmware_610.c:41-74`, `kernel/gpu_unlock/recipes.h:27-31`

---

## Shared Slot Reuse and Interning

To avoid redundant disk reads and memory allocations when multiple cards or families share assets, `kernel/gpu_unlock/firmware_610.h` defines `gpu_unlock_610_shared` which contains fixed-size arrays for bundles (`GU_SHARED_BUNDLES = 3`) and Booters (`GU_SHARED_BOOTERS = 3`) [kernel/gpu_unlock/firmware_610.h:30-40].

Assets are interned by pointer lookup (`gpu_unlock_610_bundle_find()` and `gpu_unlock_610_booter_find()`), ensuring that identical descriptors share a single loaded memory instance [kernel/gpu_unlock/firmware_610.h:42-68, kernel/gpu_unlock/firmware_610.c:125-141].

```mermaid
title "Shared Firmware Slot Interning Architecture"

graph TD
    A["gpu_unlock_610_load_shared"] --> B["claim_bundle"]
    B --> C{{"gpu_unlock_610_bundle_find"}}
    C -- "Found" --> D["Return Existing gpu_unlock_610_firmware Slot"]
    C -- "Not Found" --> E["Allocate Empty Slot in gpu_unlock_610_shared"]
    E --> F["request_scoped for GSP/Boot/Desc"]
    
    G["ensure_booter"] --> H{{"gpu_unlock_610_booter_find"}}
    H -- "Found" --> I["Return Existing gpu_unlock_610_booter Slot"]
    H -- "Not Found" --> J["request_scoped for booter_*.bin"]
    J --> K["validate_booter against gu_booter_expect"]
```

Sources: `kernel/gpu_unlock/firmware_610.h:30-68`, `kernel/gpu_unlock/firmware_610.c:125-175`

---

## Bundle Preparation and ELF Parsing

Once firmware blobs are requested, `prepare_family()` extracts required ELF sections (`.fwimage` and signature sections), validates section boundaries, and builds memory radix plans via `gpu_unlock_radix_plan()` [kernel/gpu_unlock/firmware_610.c:83-123]:

```mermaid
title "Firmware Loading and Validation Data Flow"

graph TD
    U["gu_device / gu_family"] --> V["prepare_family"]
    V --> W["request_scoped (gsp_ga10x.bin)"]
    W --> X["gpu_unlock_elf_section (.fwimage & signature)"]
    X --> Y["gpu_unlock_radix_plan"]
    V --> Z["request_scoped (gsp_boot_*.bin)"]
    Z --> AA["request_scoped (gsp_boot_desc_*.bin)"]
    AA --> AB["gpu_unlock_boot_desc_parse"]
    AB --> AC["gpu_unlock_610_firmware Ready"]
```

Sources: `kernel/gpu_unlock/firmware_610.c:83-123`

---

# Page: Kernel Build Integration

# Kernel Build Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VERSION](VERSION)
- [debian/changelog](debian/changelog)
- [kernel/gpu_unlock/Kbuild](kernel/gpu_unlock/Kbuild)
- [kernel/gpu_unlock/Makefile](kernel/gpu_unlock/Makefile)
- [kernel/gpu_unlock/dkms.conf](kernel/gpu_unlock/dkms.conf)
- [packaging/rpm/gpu-unlock.spec](packaging/rpm/gpu-unlock.spec)

</details>



## Purpose and Scope
This section details the out-of-tree kernel build infrastructure for the `gpu_unlock` kernel module. It covers the Kbuild definitions, the GNU Make orchestration layer for compiling against running or target kernel trees, the Dynamic Kernel Module Support (DKMS) configuration, module version synchronization against the repository's `VERSION` file, and `-Werror` CI build matrix expectations.

---

## Kbuild and Out-of-Tree Makefile Structure
The module build system separates kernel-specific object definitions from the generic make invocation rules. The kernel build system processes `kernel/gpu_unlock/Kbuild` [kernel/gpu_unlock/Kbuild:1-4]() to assemble the composite module `gpu_unlock.o` from its constituent source files, while `kernel/gpu_unlock/Makefile` [kernel/gpu_unlock/Makefile:1-6]() configures the build root (`KDIR`) and delegates compilation to the kernel's internal build mechanisms.

The `kernel/gpu_unlock/Kbuild` [kernel/gpu_unlock/Kbuild:1-4]() file declares the module and maps all family recipe, payload, firmware, falcon, and transaction components:
```make
obj-m += gpu_unlock.o
gpu_unlock-y := main.o gfw_eval.o prep_610.o layout_610.o \
	vbios_610.o recipes.o payload.o firmware_610.o falcon.o unlock_610.o
```
[kernel/gpu_unlock/Kbuild:1-4]()

The `kernel/gpu_unlock/Makefile` [kernel/gpu_unlock/Makefile:1-6]() provides out-of-tree invocation rules, defaulting `KDIR` to the headers and build infrastructure of the currently running kernel version:
```make
KDIR ?= /lib/modules/$(shell uname -r)/build
.PHONY: all clean
all clean:
	$(MAKE) -C "$(KDIR)" M="$(CURDIR)" $(if $(filter clean,$@),clean,modules)
```
[kernel/gpu_unlock/Makefile:1-6]()

### Kernel Build Execution Flow
```mermaid
graph TD
  MakefileAll["kernel/gpu_unlock/Makefile:all"] -->|DefinesKDIR| KDirCheck["KDIR:/lib/modules/.../build"]
  KDirCheck -->|InvokesMake| KernelBuild["kernel/gpu_unlock/Kbuild"]
  KernelBuild -->|DefinesModule| ObjModule["obj-m:gpu_unlock.o"]
  KernelBuild -->|ListsObjects| ObjectFiles["gpu_unlock-y:main.o+gfw_eval.o+prep_610.o+layout_610.o+vbios_610.o+recipes.o+payload.o+firmware_610.o+falcon.o+unlock_610.o"]
  ObjectFiles -->|CompilesTo| FinalModule["gpu_unlock.ko"]
```
Sources: [kernel/gpu_unlock/Kbuild:1-4](), [kernel/gpu_unlock/Makefile:1-6]()

---

## DKMS Configuration and Automation
To support unattended kernel updates and automated source compilation across system upgrades, the module includes a DKMS configuration script `kernel/gpu_unlock/dkms.conf` [kernel/gpu_unlock/dkms.conf:1-12](). This file registers `gpu-unlock` with the host's DKMS daemon, specifying packaging metadata, target installation directories, conditional build checks, and the invocation command.

The configuration specifies the package name and version matching the project release:
```ini
PACKAGE_NAME="gpu-unlock"
PACKAGE_VERSION="2.0.0"
BUILT_MODULE_NAME[0]="gpu_unlock"
DEST_MODULE_LOCATION[0]="/updates/dkms"
AUTOINSTALL="yes"
```
[kernel/gpu_unlock/dkms.conf:1-6]()

It also disables weak modules to prevent initramfs corruption, enforces kernel configuration prerequisites, and defines the build command:
```ini
NO_WEAK_MODULES="yes"
BUILD_EXCLUSIVE_CONFIG="CONFIG_PCI CONFIG_FW_LOADER"
MAKE[0]="make KDIR=${kernel_source_dir}"
```
[kernel/gpu_unlock/dkms.conf:7-12]()

### DKMS Package Configuration Flow
```mermaid
graph TD
  DkmsConf["kernel/gpu_unlock/dkms.conf"] -->|DeclaresPackage| PkgInfo["PACKAGE_NAME:gpu-unlock+PACKAGE_VERSION:2.0.0"]
  DkmsConf -->|DeclaresModule| ModInfo["BUILT_MODULE_NAME[0]:gpu_unlock+DEST_MODULE_LOCATION[0]:/updates/dkms"]
  DkmsConf -->|DisablesWeak| WeakMod["NO_WEAK_MODULES:yes"]
  DkmsConf -->|EnforcesConfig| ExclConfig["BUILD_EXCLUSIVE_CONFIG:CONFIG_PCI CONFIG_FW_LOADER"]
  DkmsConf -->|ExecutesBuild| MakeCommand["MAKE[0]:make KDIR=\${kernel_source_dir}"]
  MakeCommand -->|Outputs| InstalledModule["/updates/dkms/gpu_unlock.ko"]
```
Sources: [kernel/gpu_unlock/dkms.conf:1-12]()

---

## Module Versioning and VERSION File Synchronization
Module versioning is anchored by the root `VERSION` file [VERSION:1-1](), which contains the canonical semantic version string for the release:
```text
2.0.0
```
[VERSION:1-1]()

This version string is mirrored in the DKMS configuration file via `PACKAGE_VERSION="2.0.0"` [kernel/gpu_unlock/dkms.conf:3-3]() and packaging specifications such as `packaging/rpm/gpu-unlock.spec` [packaging/rpm/gpu-unlock.spec:4-4](). During out-of-tree builds and DKMS packaging procedures, these files ensure that the compiled `gpu_unlock` module reports a consistent version identifier compatible with userspace diagnostic tools and packaging requirements.

Sources: [VERSION:1-1](), [kernel/gpu_unlock/dkms.conf:1-12](), [packaging/rpm/gpu-unlock.spec:1-135]()

---

## CI Build Matrix and -Werror Expectations
The continuous integration and build validation pipelines enforce strict compilation standards across all targeted Linux distributions and kernel versions. 

Key expectations for the CI build matrix include:
* **Warning-Free Compilation**: Code changes must compile cleanly without warnings. Build pipelines append `-Werror` or equivalent compiler flags where applicable to treat any compiler warning as a build failure.
* **Header Cross-Compatibility**: The module is verified against multiple kernel header versions in container environments to ensure compatibility with kernel API changes across Debian, Ubuntu, Fedora, and Arch Linux distributions.
* **Version Validation**: Packaging scripts explicitly assert that the version declared in `VERSION` matches distribution spec and control files before executing builds (e.g., `test "$(cat VERSION)" = "%{version}"` in RPM specs [packaging/rpm/gpu-unlock.spec:48-48]()).

Sources: [packaging/rpm/gpu-unlock.spec:42-49]()

---

# Page: Firmware Asset Pipeline

# Firmware Asset Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [firmware/README.md](firmware/README.md)

</details>



This page describes the high-level design of the firmware asset pipeline, which fetches the pinned NVIDIA `610.43.03` inputs and extracts the GSP, Booter, loader, and descriptor blobs that the `gpu_unlock` kernel module loads at runtime. The pipeline ensures full reproducibility by pinning exact upstream versions and validating cryptographic checksums.

For implementation details, see the child pages:
- [Pinned Artifact Fetching](#3.1)
- [GSP and Boot Asset Extraction](#3.2)

```mermaid
graph TD
    A["Makefile"] -->| "make inputs" | B["fetch_artifacts.py"]
    B -->| "downloads" | C["CacheInputs"]
    C -->| "run installer" | D["extract_gsp.py"]
    C -->| "source tarball" | E["extract_boot_assets.py"]
    D -->| "extracts" | F["GspElfs"]
    E -->| "builds" | G["BooterAndLoaders"]
```
Sources: [Makefile:47-61](), [firmware/README.md:1-8]()

---

## Pinned Artifact Fetching

The first stage of the pipeline downloads the pinned upstream NVIDIA inputs—specifically the open kernel-module source tarball (`NVIDIA-kernel-module-source-610.43.03`) and the `.run` installer package (`NVIDIA-Linux-x86_64-610.43.03-no-compat32.run`) [Makefile:23-24](). The `fetch_artifacts.py` utility fetches these assets over HTTPS, verifies their SHA-256 integrity, and populates the local cache layout under `~/.cache/gpu-unlock/inputs` [Makefile:7-8, 47-48]().

For detailed information on the download logic, SHA-256 verification, offline validation, and CI cache layouts, see [Pinned Artifact Fetching](#3.1).
Sources: [Makefile:7-8, 47-48](), [firmware/README.md:3-6]()

---

## GSP and Boot Asset Extraction

Once inputs are cached, the `firmware` make target processes them into the final set of binary blobs under the assets directory [Makefile:50-58](). The `extract_gsp.py` script pulls the GSP ELFs (`gsp_ga10x.bin`, `gsp_tu10x.bin`) and the NVIDIA license agreement directly from the installer [Makefile:56](). Simultaneously, `extract_boot_assets.py` processes the extracted kernel module source tree to produce signed SEC2 Booter bundles, `falcon_loader.bin`, and per-family GSP boot and descriptor images [Makefile:55, 57]().

Both extraction stages perform strict input and output validation, including hash and size checks, before committing any generated files to disk [firmware/README.md:4-7]().

For full details regarding GSP extraction, SEC2 booter compilation, and output validation rules, see [GSP and Boot Asset Extraction](#3.2).
Sources: [Makefile:50-61](), [firmware/README.md:1-20]()

---

# Page: Pinned Artifact Fetching

# Pinned Artifact Fetching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [firmware/fetch_artifacts.py](firmware/fetch_artifacts.py)

</details>



## Purpose and Scope
The pinned artifact fetching subsystem automates the retrieval, verification, and local caching of external NVIDIA dependencies required to build the `gpu-unlock` kernel module and extract derived firmware assets [firmware/fetch_artifacts.py:1-70](), [Makefile:47-49](). It relies on `firmware/fetch_artifacts.py` to download the pinned NVIDIA kernel module source tarball and the `.run` installer over HTTPS, enforcing size limits, atomic file replacement, and offline validation [firmware/fetch_artifacts.py:1-70]().

Sources: [Makefile:47-49](), [firmware/fetch_artifacts.py:1-70]()

---

## INPUTS Specification (`firmware/fetch_artifacts.py`)

The fetcher script defines a fixed tuple of input artifacts (`INPUTS`) corresponding to the pinned NVIDIA release version `610.43.03` [firmware/fetch_artifacts.py:12-23](). 

The two pinned source artifacts are:
1. **NVIDIA Kernel Module Source Archive**: `NVIDIA-kernel-module-source-610.43.03.tar.xz` retrieved from NVIDIA's XFree86 repository [firmware/fetch_artifacts.py:13-17]().
2. **NVIDIA Installer Binary**: `NVIDIA-Linux-x86_64-610.43.03-no-compat32.run` retrieved from NVIDIA's Linux x86_64 distribution path [firmware/fetch_artifacts.py:18-22]().

```mermaid
title "Artifact Source Mapping to Code Entities"
graph TD
    subgraph "NaturalLanguageSpace"
        SourceTarball["NVIDIA Kernel Module Source Tarball"]
        RunInstaller["NVIDIA .run Installer"]
    end
    subgraph "CodeEntitySpace"
        Entry1["INPUTS[0] filename and url"]
        Entry2["INPUTS[1] filename and url"]
        FetchFunc["fetch(entry: dict, output: Path, offline: bool)"]
    end
    SourceTarball --> Entry1
    RunInstaller --> Entry2
    Entry1 --> FetchFunc
    Entry2 --> FetchFunc
```
Sources: [firmware/fetch_artifacts.py:12-23](), [firmware/fetch_artifacts.py:26-55]()

---

## Fetcher Implementation and Control Flow

The core retrieval logic is implemented in `firmware/fetch_artifacts.py` [firmware/fetch_artifacts.py:1-70](). It exposes a command-line interface accepting an output cache directory path and an optional `--offline` flag [firmware/fetch_artifacts.py:57-61]().

### Key Functions and Control Flow

- `fetch(entry: dict, output: Path, offline: bool = False) -> Path`: Executes cache verification, offline checks, HTTPS redirection validation, temporary file streaming, permission setting, and atomic replacement [firmware/fetch_artifacts.py:26-55]().
- `main()`: Entry point handling CLI arguments via `argparse`, executing the fetch loop over `INPUTS`, and catching `OSError` or `ValueError` exceptions to exit with status 1 [firmware/fetch_artifacts.py:57-70]().

```mermaid
title "Execution Flow of main() and fetch()"
graph TD
    Main["main()"] --> ParseArgs["argparse.ArgumentParser()"]
    ParseArgs --> Loop["Iterate over INPUTS"]
    Loop --> FetchCall["fetch(entry, args.output, args.offline)"]
    
    FetchCall --> CheckExists{"destination.exists()?"}
    CheckExists -->|Yes| RetExisting["Return destination Path"]
    CheckExists -->|No| CheckOffline{"offline == True?"}
    
    CheckOffline -->|Yes| ErrOffline["Raise FileNotFoundError"]
    CheckOffline -->|No| ReqHTTPS["urllib.request.Request(entry['url'])"]
    
    ReqHTTPS --> OpenURL["urllib.request.urlopen()"]
    OpenURL --> CheckRedirect{"response.url starts with https://?"}
    CheckRedirect -->|No| ErrRedirect["Raise ValueError"]
    CheckRedirect -->|Yes| TempFile["tempfile.NamedTemporaryFile()"]
    
    TempFile --> StreamLoop["response.read(1MB blocks)"]
    StreamLoop --> SizeCheck{"total > 1 GiB?"}
    SizeCheck -->|Yes| ErrSize["Raise ValueError"]
    SizeCheck -->|No| WriteStream["stream.write(block)"]
    
    WriteStream --> FlushSync["stream.flush() and os.fsync()"]
    FlushSync --> PermReplace["temporary.chmod(0o644) & temporary.replace(destination)"]
    PermReplace --> RetExisting
```
Sources: [firmware/fetch_artifacts.py:26-70]()

---

## Security and Verification Constraints

To ensure build reproducibility and protect against supply chain tampering, `fetch_artifacts.py` enforces rigid security constraints:

1. **HTTPS Enforcement**: Both the initial request URL and any redirection target must explicitly begin with `https://` [firmware/fetch_artifacts.py:37-38]().
2. **Download Size Caps**: Inflight downloads are monitored against a hard limit of `1 GiB` (`1024 * 1024 * 1024` bytes) to prevent resource exhaustion attacks [firmware/fetch_artifacts.py:41-45]().
3. **Atomic Writes**: Downloads are streamed to temporary files prefixed with `.download-` inside the target directory. They are flushed, synchronized via `os.fsync()`, and atomically moved into place via `temporary.replace(destination)` [firmware/fetch_artifacts.py:39-50]().
4. **Cleanup on Failure**: A `finally` block guarantees that temporary files are unlinked if an exception occurs during streaming or verification [firmware/fetch_artifacts.py:52-54]().

Sources: [firmware/fetch_artifacts.py:37-54]()

---

## Cache Layout and Makefile Integration

Fetched artifacts reside in the local cache directory specified by the `CACHE` and `INPUTS` variables in the `Makefile` (typically deployed under `~/.cache/gpu-unlock/inputs` or custom scratchpad directories) [Makefile:7-8]().

Each file corresponds directly to the `filename` property defined in `INPUTS`:
- `NVIDIA-kernel-module-source-610.43.03.tar.xz` [firmware/fetch_artifacts.py:14-16]()
- `NVIDIA-Linux-x86_64-610.43.03-no-compat32.run` [firmware/fetch_artifacts.py:19-21]()

The `inputs` Makefile target invokes `firmware/fetch_artifacts.py` against the `$(INPUTS)` directory [Makefile:47-48](). When invoked with `--offline`, the script skips network calls entirely, relying on pre-populated cache entries [firmware/fetch_artifacts.py:31-32](), [firmware/fetch_artifacts.py:60]().

Sources: [Makefile:7-8](), [Makefile:47-48](), [firmware/fetch_artifacts.py:12-23](), [firmware/fetch_artifacts.py:31-32](), [firmware/fetch_artifacts.py:60]()

---

# Page: GSP and Boot Asset Extraction

# GSP and Boot Asset Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [firmware/README.md](firmware/README.md)
- [firmware/extract_boot_assets.py](firmware/extract_boot_assets.py)
- [firmware/extract_gsp.py](firmware/extract_gsp.py)

</details>



This wiki page covers the technical implementation of firmware and boot asset extraction within `gpu-unlock`, handled by `firmware/extract_gsp.py` and `firmware/extract_boot_assets.py`. These scripts process pinned NVIDIA driver installers and open kernel module source trees to produce the exact binary assets required by the kernel module: `gsp_ga10x.bin`, `gsp_tu10x.bin`, signed SEC2 Booter bundles, `falcon_loader.bin`, and per-family GSP boot images and descriptors.

Sources: `firmware/README.md:1-20`, `firmware/extract_gsp.py:1-20`, `firmware/extract_boot_assets.py:1-27`

---

## 1. GSP Firmware and License Extraction (`extract_gsp.py`)

The `firmware/extract_gsp.py` script extracts baseline GSP firmware binaries (`gsp_ga10x.bin`, `gsp_tu10x.bin`) and the NVIDIA driver license from the pinned NVIDIA `.run` makeself installer package [firmware/extract_gsp.py:3-18].

### Makeself Payload Parsing Mechanics
The installer package is a makeself archive containing a shell header followed by a compressed tarball payload. The `payload_offset()` function reads the initial header bytes (`HEADER_BYTES = 1 << 20`) to verify the expected version string (`VERSION = "610.43.03"`) and locate the payload skip line count (`skip`) [firmware/extract_gsp.py:18,22-40]. It then calculates the exact byte offset where the compressed payload begins [firmware/extract_gsp.py:34-40].

```mermaid
graph TD
    A["installer: Path"] --> B["payload_offset()"]
    B --> C["extract_members()"]
    C --> D["read_members()"]
    D --> E["gsp_ga10x.bin & gsp_tu10x.bin"]
    D --> F["NVIDIA-LICENSE"]

    sub: "extract_gsp.py Code Entities"
    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
    style F fill:none
```
*Figure 1: Extraction flow and code entities in `firmware/extract_gsp.py`.*

Sources: `firmware/extract_gsp.py:22-40`

### Streaming Extraction and Verification
To avoid temporary disk expansion, `extract_members()` spawns a `zstd -dc` child process streaming directly into `tarfile.open()` using file objects [firmware/extract_gsp.py:63-80]. The `read_members()` helper iterates through archive members, validating that requested files match size constraints (`<= 128MB`) and extracting their raw bytes into memory [firmware/extract_gsp.py:43-60]. Finally, `main()` writes out `gsp_ga10x.bin`, `gsp_tu10x.bin`, and `NVIDIA-LICENSE` to the destination directory [firmware/extract_gsp.py:82-93].

Sources: `firmware/extract_gsp.py:43-93`

---

## 2. Boot Asset Extraction and Packaging (`extract_boot_assets.py`)

The `firmware/extract_boot_assets.py` script parses generated C source files from the pinned NVIDIA open kernel module source tree to assemble signed SEC2 Booter bundles, the generic Falcon loader (`falcon_loader.bin`), and per-family GSP boot images and descriptors [firmware/extract_boot_assets.py:3-26,99-134].

```mermaid
graph TD
    A["source_root: Path"] --> B["extract_assets()"]
    B --> C["_array_bytes()"]
    C --> D["build_bundle()"]
    D --> E["booter_load_*.bin"]
    B --> F["gsp_boot_*.bin & desc"]
    B --> G["falcon_loader.bin"]

    sub: "extract_boot_assets.py Code Entities"
    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
    style F fill:none
    style G fill:none
```
*Figure 2: Boot asset extraction pipeline mapping to functions in `firmware/extract_boot_assets.py`.*

Sources: `firmware/extract_boot_assets.py:99-134`

### Byte Array Parsing and Decompression (`_array_bytes`)
NVIDIA source trees embed microcode and boot assets as C byte arrays with associated metadata comments specifying compression status and data sizes [firmware/extract_boot_assets.py:30-40]. 

The `_array_bytes()` function processes these arrays:
1. Searches for the array marker `BINDATA_LABEL_{label}_data[]` [firmware/extract_boot_assets.py:30-32].
2. Scrapes preceding window text for `COMPRESSION: (YES|NO)` and expected data sizes [firmware/extract_boot_assets.py:35-40].
3. Parses hexadecimal tokens into raw `bytes` [firmware/extract_boot_assets.py:46-49].
4. If compressed, decompresses raw DEFLATE streams using `zlib.decompressobj(-15)` and validates the 8-byte gzip-style trailer containing CRC32 checksums and uncompressed size fields [firmware/extract_boot_assets.py:50-62].

Sources: `firmware/extract_boot_assets.py:30-67`

### SEC2 Booter Bundle Construction (`build_bundle`)
The `build_bundle()` function assembles architecture-specific booter load bundles (e.g., `booter_load_ga102.bin`, `booter_load_ad102.bin`) by parsing components such as `IMAGE_PROD`, `HEADER_PROD`, `SIG_PROD`, `PATCH_LOC`, `PATCH_META`, and `NUM_SIGS` [firmware/extract_boot_assets.py:70-76]. 

It enforces strict structural checks:
* Validates header lengths, patch location bounds within DMEM images, and signature counts [firmware/extract_boot_assets.py:77-86].
* Ensures Falcon transfer ranges align on 256-byte boundaries [firmware/extract_boot_assets.py:87-89].
* Prefixes the output with a custom magic value (`MAGIC = 0x314C5442`), version metadata, control headers, and appended signature tables [firmware/extract_boot_assets.py:13,90-96].

Sources: `firmware/extract_boot_assets.py:70-96`

### Multi-Family Asset Organization (`extract_assets`)
The `extract_assets()` driver function orchestrates reading from sources like `g_bindata_kgspGetBinArchiveGspRmBoot_GA102.c`, `GA100.c`, `AD102.c`, and `TU102.c` to output architecture-specific binaries [firmware/extract_boot_assets.py:16-26,99-134]:
* GA102/AD102/GA100/TU102 GSP boot images and descriptors [firmware/extract_boot_assets.py:104-129].
* Generic SEC2 loader (`falcon_loader.bin`) from `g_bindata_ksec2GetBinArchiveBlUcode_TU102.c` [firmware/extract_boot_assets.py:122-125].

Sources: `firmware/extract_boot_assets.py:99-134`

---

# Page: Build, Packaging and Distribution

# Build, Packaging and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [Makefile](Makefile)
- [packaging/snapshot.sh](packaging/snapshot.sh)

</details>



## Purpose and Scope
This page provides a high-level overview of the build orchestration, distribution packaging, and boot integration workflows for `gpu-unlock`. The build system is centered around a GNU `Makefile` [Makefile:1-152]() that manages artifact fetching, cryptographic firmware asset generation, out-of-tree DKMS module packaging, native distribution builds for Arch Linux, Debian-based distributions, RPM-based systems, and Unraid plugin packaging.

For deep technical details on specific build targets, native package specs, and boot/initramfs configuration, refer to the child pages:
- [Makefile Targets and Install Layout](#4.1)
- [Distribution Packages](#4.2)
- [Initramfs Integration](#4.3)
- [Unraid Plugin Packaging](#4.4)

---

## Build Orchestration and Makefile Targets

The root `Makefile` [Makefile:1-152]() coordinates the entire lifecycle from upstream asset acquisition to local installation and package distribution. It defines directories for caching NVIDIA proprietary module sources and utilities (`INPUTS`, `ASSETS`), as well as standard installation destinations (`DESTDIR`, `DKMSDIR`, `FWDIR`) [Makefile:5-13](). Snapshot creation relies on `packaging/snapshot.sh` to package working tree states cleanly via git archive [Makefile:40-43](), [packaging/snapshot.sh:1-26]().

```mermaid
graph TD
    TargetInputs["inputs target [Makefile:47-49]"] --> FetchScript["fetch_artifacts.py [Makefile:48]"]
    TargetFirmware["firmware target [Makefile:52-58]"] --> ExtractScript["extract_gsp.py / extract_boot_assets.py [Makefile:56-57]"]
    TargetDist["dist target [Makefile:39-44]"] --> SnapshotScript["snapshot.sh [Makefile:42]"]
    TargetDeb["deb target [Makefile:121-127]"] --> DpkgBuild["dpkg-buildpackage [Makefile:126]"]
    TargetRpm["rpm target [Makefile:133-138]"] --> RpmBuild["rpmbuild [Makefile:138]"]
```

Sources: [Makefile:1-152](), [packaging/snapshot.sh:1-26]()

---

## Sub-Topics and Child Pages

### Makefile Targets and Install Layout
The `Makefile` exposes targets for building release tarballs (`dist`), fetching artifacts (`inputs`), generating cryptographic firmware assets (`firmware` and `assets`), and installing components using standard variables (`DESTDIR`) [Makefile:31-91](). It defines explicit paths for DKMS source files (`install-dkms`), firmware blobs (`install-firmware`), and licenses (`install-licenses`) [Makefile:64-91](). It also includes automatic distro detection in the `install` target [Makefile:94-113]().

For details, see [Makefile Targets and Install Layout](#4.1).

Sources: [Makefile:31-91]()

### Distribution Packages
Native packaging rules integrate cleanly with the upstream build products. Arch Linux utilizes a split `PKGBUILD` (`gpu-unlock-dkms` / `gpu-unlock-firmware`) with `.install` hooks, Debian uses `debhelper` control rules and DKMS integration, and RPM-based distributions utilize a spec file (`packaging/rpm/gpu-unlock.spec`) alongside `rpmlintrc` [Makefile:115-145](). These packages automate the invocation of Makefile install targets and ensure proper dependency handling for DKMS and firmware.

For details, see [Distribution Packages](#4.2).

Sources: [Makefile:115-145]()

### Initramfs Integration
To ensure `gpu_unlock` executes and provisions hardware prior to the standard `nvidia` kernel driver binding, distribution packages provide targeted initramfs drop-ins [Makefile:77-88](). These drop-ins guarantee inclusion in `mkinitcpio` (Arch), `initramfs-tools` (Debian), and `dracut` (Fedora/RHEL) without relying on fragile module `softdep` declarations.

For details, see [Initramfs Integration](#4.3).

Sources: [Makefile:77-88]()

### Unraid Plugin Packaging
For Unraid environments, the packaging directory (`packaging/unraid`) provides build scripts (`build.sh`) that reconstruct an Unraid kernel tree and build a Slackware `.txz` package, release discovery (`discover.sh`), runtime firmware generators, the plugin manifest (`gpu-unlock.plg`), and the GitHub Actions release workflow (`unraid.yml`).

For details, see [Unraid Plugin Packaging](#4.4).

Sources: [Makefile:1-152]()

---

## Installation Layout & Boot Integration

```mermaid
graph TD
    InstallDkms["install-dkms [Makefile:64-68]"] --> DkmsDir["$(DESTDIR)$(DKMSDIR) [Makefile:10]"]
    InstallFirmware["install-firmware [Makefile:70-74]"] --> FwDir["$(DESTDIR)$(FWDIR) [Makefile:11]"]
    InstallMkinitcpio["install-mkinitcpio [Makefile:77-78]"] --> MkinitConfig["/etc/mkinitcpio.conf.d/zz-gpu-unlock.conf [Makefile:78]"]
    InstallInitramfsTools["install-initramfs-tools [Makefile:80-84]"] --> IftConfig["/usr/share/initramfs-tools/ [Makefile:81-84]"]
    InstallDracut["install-dracut [Makefile:86-88]"] --> DracutConfig["/usr/lib/dracut/dracut.conf.d/gpu-unlock.conf [Makefile:87]"]
```

Sources: [Makefile:64-88]()

---

# Page: Makefile Targets and Install Layout

# Makefile Targets and Install Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ci/package.sh](.github/ci/package.sh)
- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [packaging/snapshot.sh](packaging/snapshot.sh)

</details>



## Purpose and Scope

The `gpu-unlock` build system is orchestrated by a GNU Make `Makefile` [Makefile:1-152]() in conjunction with Python-based asset fetchers and generators. This page documents the core build targets (`all`, `dist`, `inputs`, `firmware`, `assets`) [Makefile:31-61](), installation targets (`install-dkms`, `install-firmware`, `install-licenses`, and initramfs drop-ins) [Makefile:64-91](), package creation and distro autodetection targets (`install`, `arch`, `deb`, `rpm`) [Makefile:94-145](), and the directory conventions governed by variables such as `DESTDIR`, `DKMSDIR`, `FWDIR`, and `LICENSEDIR` [Makefile:5-13](), alongside the build artifact layout defined in `.gitignore` [.gitignore:1-28]().

Sources: [Makefile:1-152](), [.gitignore:1-28]()

---

## Build Variables and Directory Layout

The `Makefile` defines several configuration variables that control where raw artifacts, generated firmware assets, and installed system files are placed [Makefile:2-13](). 

| Variable | Default Value | Description |
| :--- | :--- | :--- |
| `VERSION` | `$(shell cat VERSION)` | Reads current project version from `VERSION` [Makefile:2](), [VERSION:1-1](). |
| `NV` | `610.43.03` | Target NVIDIA driver version string [Makefile:3](). |
| `DESTDIR` | `` (empty) | Staging root directory prefix for packaging and root installations [Makefile:5](). |
| `CACHE` | `$(HOME)/.cache/gpu-unlock` | Base user cache directory for downloaded inputs and generated assets [Makefile:7](). |
| `INPUTS` | `$(CACHE)/inputs` | Directory storing pinned NVIDIA source tarballs and utility binaries [Makefile:8](). |
| `ASSETS` | `$(CACHE)/assets` | Directory storing generated firmware blobs and extracted boot components [Makefile:9](). |
| `DKMSDIR` | `/usr/src/gpu-unlock-$(VERSION)` | Destination directory for DKMS kernel module sources [Makefile:10](). |
| `FWDIR` | `/usr/lib/firmware/gpu-unlock/$(NV)` | Destination directory for compiled firmware binaries [Makefile:11](). |
| `LICENSEDIR` | `/usr/share/licenses` | Base directory for third-party and module licenses [Makefile:12](). |

Sources: [Makefile:2-13]()

---

## Core Build and Asset Targets

The primary lifecycle targets manage code archiving, dependency acquisition, and firmware extraction [Makefile:31-61]().

### `all`
A declarative no-op target [Makefile:36-37]() used as the default fallback when invoking `make` without arguments.

### `dist`
Builds a source-only release tarball (`gpu-unlock-$(VERSION).tar.xz`) utilizing `git archive` combined with `packaging/snapshot.sh` to capture uncommitted/snapshot states while filtering out ignored files defined in `.gitattributes` [Makefile:39-44](), [packaging/snapshot.sh:1-26]().

### `inputs`
Invokes `firmware/fetch_artifacts.py` to download and verify pinned NVIDIA input artifacts [Makefile:47-49](), [firmware/fetch_artifacts.py]().

### `firmware`
Unpacks the NVIDIA kernel module source tarball from `INPUTS`, executes `firmware/extract_gsp.py` to extract GSP binaries and license files from the NVIDIA installer, and runs `firmware/extract_boot_assets.py` to produce signed SEC2 Booter bundles and boot descriptors into `ASSETS` [Makefile:52-58]().

### `assets`
A composite target that depends on `inputs` before recursively invoking the `firmware` target [Makefile:59-61]().

```mermaid
graph TD
    A["make_inputs"] --> B["firmware/fetch_artifacts.py"]
    B --> C["INPUTS_directory"]
    C --> D["make_firmware"]
    D --> E["firmware/extract_gsp.py"]
    D --> F["firmware/extract_boot_assets.py"]
    E --> G["ASSETS_directory"]
    F --> G
    H["make_assets"] --> A
    H --> D

    subgraph "Code Entity Space"
    B
    E
    F
    end

    click B href "firmware/fetch_artifacts.py"
    click E href "firmware/extract_gsp.py"
    click F href "firmware/extract_boot_assets.py"
    click C href "Makefile"
    click G href "Makefile"
```
Sources: [Makefile:31-61](), [packaging/snapshot.sh:1-26]()

---

## Installation Targets and Staging Layout

Installation targets copy staged or generated files into their target system locations, respecting `DESTDIR` [Makefile:64-91]().

```mermaid
graph TD
    subgraph "Build Staging"
    M_SRC["kernel/gpu_unlock/*"]
    F_SRC["ASSETS/*"]
    L_SRC["licenses/*"]
    end

    subgraph "Makefile Targets"
    I_DKMS["install-dkms"]
    I_FW["install-firmware"]
    I_LIC["install-licenses"]
    I_INIT["install-mkinitcpio / install-initramfs-tools / install-dracut"]
    end

    subgraph "Target Layout under DESTDIR"
    D_DKMS["DESTDIR/usr/src/gpu-unlock-VERSION"]
    D_FW["DESTDIR/usr/lib/firmware/gpu-unlock/NV"]
    D_LIC["DESTDIR/usr/share/licenses/gpu-unlock"]
    D_BOOT["DESTDIR/etc/mkinitcpio.conf.d / usr/lib/dracut"]
    end

    M_SRC --> I_DKMS --> D_DKMS
    F_SRC --> I_FW --> D_FW
    L_SRC --> I_LIC --> D_LIC
    I_INIT --> D_BOOT

    click I_DKMS href "Makefile"
    click I_FW href "Makefile"
    click I_LIC href "Makefile"
    click I_INIT href "Makefile"
```
Sources: [Makefile:64-91]()

### `install-dkms`
Performs integrity validations before staging the DKMS sources [Makefile:64-69]():
1. Verifies that `kernel/gpu_unlock/dkms.conf` matches `VERSION` via `grep` [Makefile:65]().
2. Verifies that `kernel/gpu_unlock/main.c` contains the matching `MODULE_VERSION` macro [Makefile:66]().
3. Installs module source files (`MODULE_FILES`) into `$(DESTDIR)$(DKMSDIR)` [Makefile:15-16](), [Makefile:67]().
4. Installs `README.md` to `/usr/share/doc/gpu-unlock/README.md` [Makefile:68]().

### `install-firmware`
Installs compiled firmware binaries (`FIRMWARE_FILES`) from `$(ASSETS)` into `$(DESTDIR)$(FWDIR)` [Makefile:17-21](), [Makefile:70-71](). Also installs the NVIDIA license (`NVIDIA-LICENSE`) and notice files (`NOTICE.md`) into the firmware license directory [Makefile:72-73]().

### Initramfs Drop-in Targets
To ensure `gpu_unlock` loads prior to the NVIDIA proprietary driver module during early boot, distribution-specific initramfs configuration drop-ins are provided [Makefile:75-88]():
* `install-mkinitcpio`: Installs `packaging/boot/mkinitcpio.conf` to `/etc/mkinitcpio.conf.d/zz-gpu-unlock.conf` [Makefile:77-78]().
* `install-initramfs-tools`: Installs `packaging/boot/initramfs-tools.conf` to `/usr/share/initramfs-tools/modules.d/gpu-unlock.conf` and script `packaging/boot/initramfs-tools-init-top` to `/usr/share/initramfs-tools/scripts/init-top/gpu-unlock` [Makefile:80-84]().
* `install-dracut`: Installs `packaging/boot/dracut.conf` to `/usr/lib/dracut/dracut.conf.d/gpu-unlock.conf` [Makefile:86-88]().

### `install-licenses`
Copies core project licenses (`LICENSES`) into `$(DESTDIR)$(LICENSEDIR)/$(PKG)` [Makefile:22](), [Makefile:89-90]().

Sources: [Makefile:15-22](), [Makefile:64-91]()

---

## Distro Autodetection in `install` and Native Packages

The top-level `install` target provides intelligent distribution autodetection by inspecting operating system release files [Makefile:94-113]().

```mermaid
graph TD
    A["make_install"] --> B["check_/etc/os-release"]
    B --> C["read_ID_and_ID_LIKE"]
    C --> D{"Match Distro"}
    D -->|"arch"| E["make_install-arch"]
    D -->|"debian | ubuntu"| F["make_install-deb"]
    D -->|"fedora | rhel | centos"| G["make_install-rpm"]
    D -->|"unknown"| H["print_error_and_exit"]

    click A href "Makefile"
    click E href "Makefile"
    click F href "Makefile"
    click G href "Makefile"
```
Sources: [Makefile:94-113]()

### Native Package Targets
* **Arch Linux (`arch` / `install-arch`)**: Invokes `makepkg` within `packaging/arch` (using `-f` for build or `-sif` to install dependencies and package) [Makefile:115-119]().
* **Debian (`deb` / `install-deb`)**: Relies on `dist` and `inputs` to build a clean source tree, extracts the tarball into `DEBDIR`, and executes `dpkg-buildpackage` [Makefile:121-127](). `install-deb` additionally installs build dependencies via `apt-get build-dep` and installs the resulting `.deb` packages [Makefile:128-131]().
* **RPM (`rpm` / `install-rpm`)**: Copies generated source tarballs and NVIDIA source dependencies into `RPMDIR/SOURCES` and invokes `rpmbuild` using `packaging/rpm/gpu-unlock.spec` [Makefile:133-138](). `install-rpm` installs `rpm-build` and build dependencies via `dnf` before building and installing the RPM package [Makefile:140-144]().

Sources: [Makefile:94-145]()

---

## Build Artifact Layout and `.gitignore`

The project's `.gitignore` file specifies build artifacts, temporary directories, and local caches that must be excluded from version control [.gitignore:1-28](). Key entries include:
* `/build/`, `/workbook/`, `/scratchpad/`, `/.inputs/` [.gitignore:1-4]()
* Python cache directories (`**/__pycache__/`, `*.pyc`) [.gitignore:5-6]()
* Compiled kernel module artifacts (`*.ko`, `*.o`, `*.mod`, `*.mod.c`, `*.cmd`, `modules.order`, `Module.symvers`) [.gitignore:7-11](), [.gitignore:26-27]()
* Distribution archives and packages (`*.tar.xz`, `*.tar.zst`, `*.deb`, `*.rpm`, `*.pkg.tar.zst`) [.gitignore:12-16]()
* Packaging build staging folders (`/packaging/arch/src/`, `/packaging/arch/pkg/`, `/debian/tmp/`, etc.) [.gitignore:17-25]()
* Local NVIDIA installer driver binary downloads [.gitignore:28]()

Sources: [.gitignore:1-28]()

---

# Page: Distribution Packages

# Distribution Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [debian/clean](debian/clean)
- [debian/control](debian/control)
- [debian/copyright](debian/copyright)
- [debian/gpu-unlock-dkms.dkms](debian/gpu-unlock-dkms.dkms)
- [debian/gpu-unlock-dkms.install](debian/gpu-unlock-dkms.install)
- [debian/gpu-unlock-dkms.postinst](debian/gpu-unlock-dkms.postinst)
- [debian/gpu-unlock-dkms.postrm](debian/gpu-unlock-dkms.postrm)
- [debian/gpu-unlock-firmware.install](debian/gpu-unlock-firmware.install)
- [debian/rules](debian/rules)
- [debian/source/format](debian/source/format)
- [kernel/gpu_unlock/dkms.conf](kernel/gpu_unlock/dkms.conf)
- [packaging/arch/PKGBUILD](packaging/arch/PKGBUILD)
- [packaging/arch/gpu-unlock.install](packaging/arch/gpu-unlock.install)
- [packaging/rpm/gpu-unlock.rpmlintrc](packaging/rpm/gpu-unlock.rpmlintrc)
- [packaging/rpm/gpu-unlock.spec](packaging/rpm/gpu-unlock.spec)

</details>



This page details the packaging infrastructure for `gpu-unlock` across Arch Linux (`PKGBUILD`), Debian/Ubuntu (`debhelper`, `control`, `rules`), and RPM-based distributions (`spec`, `rpmlintrc`). It covers input verification, compilation steps, asset extraction pipelines, and how each distribution maps to upstream Makefile install targets.

Sources: [packaging/arch/PKGBUILD:1-62](), [debian/control:1-21](), [debian/rules:1-20](), [packaging/rpm/gpu-unlock.spec:1-135]()

---

## Arch Linux Packaging (`PKGBUILD` and Split Packages)

The Arch Linux packaging is defined in `packaging/arch/PKGBUILD` [packaging/arch/PKGBUILD:1-62](), implementing a split package architecture that separates the DKMS source integration from the compiled firmware binaries.

### Split Targets and Lifecycle
- `gpu-unlock-dkms`: Houses the out-of-tree module sources, initramfs hooks, and depends on `gpu-unlock-firmware` [packaging/arch/PKGBUILD:45-55]().
- `gpu-unlock-firmware`: Houses the pinned, locally generated NVIDIA GSP and Booter assets [packaging/arch/PKGBUILD:57-62]().
- `prepare()`: Validates that the local `VERSION` file matches `pkgver` [packaging/arch/PKGBUILD:29-37]().
- `build()`: Executes `firmware/extract_gsp.py` and `firmware/extract_boot_assets.py` using the downloaded NVIDIA installer and kernel module source tarball [packaging/arch/PKGBUILD:39-43]().
- `package_gpu-unlock-dkms()`: Invokes upstream installation targets via `make DESTDIR="$pkgdir" install-dkms install-mkinitcpio install-dracut` [packaging/arch/PKGBUILD:53-54]().
- `package_gpu-unlock-firmware()`: Invokes `make DESTDIR="$pkgdir" ASSETS="$srcdir/assets" install-firmware` [packaging/arch/PKGBUILD:61]().

```mermaid
graph TD
    A["PKGBUILD:prepare"] -->|validate| B["VERSION"]
    C["PKGBUILD:build"] -->|run| D["extract_gsp.py"]
    C -->|run| E["extract_boot_assets.py"]
    D --> F["gpu-unlock-firmware"]
    E --> F
    F -->|install-firmware| G["/usr/lib/firmware/gpu-unlock"]
    H["package_gpu-unlock-dkms"] -->|install-dkms| I["/usr/src/gpu-unlock"]
    H -->|install-mkinitcpio| J["/etc/mkinitcpio.conf.d"]
    H -->|install-dracut| K["/usr/lib/dracut"]
```
*Figure 1: Arch Linux Build Flow Mapping to Code and Makefile Targets.*

Sources: [packaging/arch/PKGBUILD:1-62]()

---

## Debian and Ubuntu Packaging (`debhelper`, `control`, `rules`)

Debian packaging relies on `debhelper-compat` (level 13), `dh-sequence-dkms`, and custom make rules [debian/control:1-6]().

### Control Definitions and Build Rules
- `debian/control`: Declares the `gpu-unlock-dkms` package (architecture `all`, depends on `dkms` and `gpu-unlock-firmware`) and `gpu-unlock-firmware` [debian/control:9-21]().
- `debian/rules`: Orchestrates the build stage using pre-cached inputs from `GPU_UNLOCK_INPUTS` (`~/.cache/gpu-unlock/inputs`) without network access [debian/rules:4-17]().
- `override_dh_auto_install`: Executes `make DESTDIR=$(CURDIR)/debian/tmp` passing targets `install-dkms`, `install-firmware`, `install-initramfs-tools`, and `install-dracut` [debian/rules:18-20]().
- `debian/gpu-unlock-dkms.install`: Copies `usr/src`, `usr/share/initramfs-tools`, `usr/lib/dracut`, and documentation [debian/gpu-unlock-dkms.install:1-4]().
- Post-install and post-rm hooks (`debian/gpu-unlock-dkms.postinst`, `debian/gpu-unlock-dkms.postrm`) automatically invoke `update-initramfs -u -k all` during configure and remove phases [debian/gpu-unlock-dkms.postinst:1-11](), [debian/gpu-unlock-dkms.postrm:1-10]().

```mermaid
graph TD
    A["debian/rules:override_dh_auto_build"] -->|make firmware| B["assets/"]
    C["debian/rules:override_dh_auto_install"] -->|install-dkms| D["usr/src"]
    C -->|install-firmware| E["usr/lib/firmware"]
    C -->|install-initramfs-tools| F["usr/share/initramfs-tools"]
    C -->|install-dracut| G["usr/lib/dracut"]
    H["debian/gpu-unlock-dkms.postinst"] -->|update-initramfs| I["initramfs"]
```
*Figure 2: Debian Package Build and Initramfs Integration Flow.*

Sources: [debian/control:1-21](), [debian/rules:1-20](), [debian/gpu-unlock-dkms.install:1-4](), [debian/gpu-unlock-dkms.postinst:1-11]()

---

## RPM Packaging (`spec` and `rpmlintrc`)

RPM-based distributions utilize `packaging/rpm/gpu-unlock.spec` [packaging/rpm/gpu-unlock.spec:1-135]() alongside `rpmlintrc` overrides.

### Spec Structure and DKMS Lifecycle
- `gpu-unlock.spec`: Defines a noarch parent package with subpackages `-dkms` and `-firmware` [packaging/rpm/gpu-unlock.spec:3-41]().
- `%build`: Runs `%make_build INPUTS=%{_sourcedir} ASSETS="$PWD/assets" firmware` [packaging/rpm/gpu-unlock.spec:50-52]().
- `%install`: Invokes `install-dkms`, `install-firmware`, and `install-dracut` under `%{buildroot}` [packaging/rpm/gpu-unlock.spec:53-56]().
- `%posttrans dkms`: Iterates over kernel build directories, executes `dkms build` and `dkms install` for all available kernels, and forces `dracut` regeneration if needed [packaging/rpm/gpu-unlock.spec:83-106]().
- `kernel/gpu_unlock/dkms.conf`: Configures package name, version, `NO_WEAK_MODULES="yes"`, and `BUILD_EXCLUSIVE_CONFIG="CONFIG_PCI CONFIG_FW_LOADER"` [kernel/gpu_unlock/dkms.conf:1-12]().

Sources: [packaging/rpm/gpu-unlock.spec:1-135](), [kernel/gpu_unlock/dkms.conf:1-12]()

---

## Mapping Distro Packages to Makefile Install Targets

Distro packaging frameworks decouple their installation phases by invoking upstream Makefile targets under a staging root (`DESTDIR`). The following table correlates each packaging system to its corresponding target.

| Makefile Target | Arch Linux (`PKGBUILD`) | Debian (`debian/rules`) | RPM (`gpu-unlock.spec`) | Description |
| :--- | :--- | :--- | :--- | :--- |
| `install-dkms` | `package_gpu-unlock-dkms()` [packaging/arch/PKGBUILD:53]() | `override_dh_auto_install` [debian/rules:20]() | `%install` [packaging/rpm/gpu-unlock.spec:54]() | Installs kernel module sources under `/usr/src/gpu-unlock-<version>` and links `dkms.conf`. |
| `install-firmware` | `package_gpu-unlock-firmware()` [packaging/arch/PKGBUILD:61]() | `override_dh_auto_install` [debian/rules:20]() | `%install` [packaging/rpm/gpu-unlock.spec:54]() | Copies pinned binary firmware assets into `/usr/lib/firmware/gpu-unlock/`. |
| `install-mkinitcpio` | `package_gpu-unlock-dkms()` [packaging/arch/PKGBUILD:53]() | N/A | N/A | Installs mkinitcpio hook drop-ins for Arch early boot preloading. |
| `install-initramfs-tools` | N/A | `override_dh_auto_install` [debian/rules:20]() | N/A | Installs Debian initramfs-tools scripts for early boot module inclusion. |
| `install-dracut` | `package_gpu-unlock-dkms()` [packaging/arch/PKGBUILD:53]() | `override_dh_auto_install` [debian/rules:20]() | `%install` [packaging/rpm/gpu-unlock.spec:54]() | Installs Dracut configuration drop-ins for RedHat/Fedora initramfs inclusion. |
| `install-licenses` | `package_gpu-unlock-dkms()` [packaging/arch/PKGBUILD:54]() | Handled via install files | Handled via `%license` | Copies required license statements and third-party notices. |

Sources: [packaging/arch/PKGBUILD:53-61](), [debian/rules:18-20](), [packaging/rpm/gpu-unlock.spec:53-61](), [kernel/gpu_unlock/dkms.conf:1-12]()

---

# Page: Initramfs Integration

# Initramfs Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packaging/boot/dracut.conf](packaging/boot/dracut.conf)
- [packaging/boot/initramfs-tools-init-top](packaging/boot/initramfs-tools-init-top)
- [packaging/boot/initramfs-tools.conf](packaging/boot/initramfs-tools.conf)
- [packaging/boot/mkinitcpio.conf](packaging/boot/mkinitcpio.conf)

</details>



## Purpose and Scope

The `gpu_unlock` kernel module must execute its unlock transaction pipeline and write the speed selectors before the unmodified NVIDIA driver (`nvidia` / `nvidia-drm`) binds the target GeForce RTX cards. Because standard module loading occurs dynamically via udev as PCI devices are discovered—often racing or preceding manual intervention—relying on runtime module loading is insufficient. 

Initramfs integration ensures that `gpu_unlock` and its required firmware payloads are embedded directly into the initial RAM disk image and loaded into the kernel before userspace `udev` or root filesystem mounting initializes the NVIDIA graphics drivers.

Sources: [packaging/boot/mkinitcpio.conf:1-6](), [packaging/boot/initramfs-tools-init-top:1-4]()

---

## Why `softdep` Is Not Used

Kernel module soft dependencies (`softdep nvidia pre: gpu_unlock`) are a common mechanism for enforcing load ordering between kernel modules. However, `gpu-unlock` explicitly avoids `softdep` for several architectural reasons:

1. **First-Read Limitations**: The Linux module loader (`kmod`) honors *only the first* `softdep nvidia` line it encounters across all configuration files. 
2. **Silent Overrides**: Other system packages or utilities frequently define their own `softdep nvidia` rules. If another package's configuration file is scanned first, it will silently override or break the `gpu_unlock` soft dependency.
3. **Initramfs-Level Determinism**: By controlling module inclusion and ordering directly within initramfs generation frameworks (`mkinitcpio`, `initramfs-tools`, and `dracut`), `gpu-unlock` guarantees absolute load ordering prior to root filesystem transition without relying on module-alias or soft-dependency resolution order.

Sources: [packaging/boot/mkinitcpio.conf:1-21]()

---

## Supported Initramfs Frameworks and Drop-Ins

To support diverse Linux distributions, the packaging infrastructure deploys drop-in configuration files for the major initramfs generators.

### 1. mkinitcpio (Arch Linux / CachyOS)

For distributions using `mkinitcpio`, the package installs a drop-in script [packaging/boot/mkinitcpio.conf:1-21](). This script uses `modinfo` to check if `gpu_unlock` is available for the target kernel version, then programmatically inspects and modifies the `MODULES` array at initramfs build time to insert `gpu_unlock` immediately before `nvidia` [packaging/boot/mkinitcpio.conf:10-19]().

```sh
if modinfo -k "$KERNELVERSION" gpu_unlock &>/dev/null; then
    [[ ${MODULES@a} == *a* ]] || read -ra MODULES <<<"$MODULES"
    _gu_modules=()
    for _gu_module in "${MODULES[@]}"; do
        [[ ${_gu_module%\?} == gpu_unlock ]] && continue
        [[ ${_gu_module%\?} == nvidia ]] && _gu_modules+=(gpu_unlock)
        _gu_modules+=("$_gu_module")
    done
    [[ " ${_gu_modules[*]} " == *' gpu_unlock '* ]] || _gu_modules+=(gpu_unlock)
    MODULES=("${_gu_modules[@]}")
    unset _gu_modules _gu_module
fi
```

If `nvidia` is absent from the initial `MODULES` array, `gpu_unlock` is appended to load within the initramfs, ensuring it executes before any `nvidia` module loaded from the root filesystem [packaging/boot/mkinitcpio.conf:18]().

Sources: [packaging/boot/mkinitcpio.conf:1-21]()

### 2. initramfs-tools (Debian / Ubuntu)

For Debian-based distributions, a configuration fragment is placed specifying the module inclusion [packaging/boot/initramfs-tools.conf:1-3]():

```text
gpu_unlock
```

Additionally, `initramfs-tools` utilizes an `init-top` hook script (`packaging/boot/initramfs-tools-init-top`) to load `gpu_unlock` before `init-top`/`udev` starts coldplugging devices, which would otherwise trigger `nvidia` loading first [packaging/boot/initramfs-tools-init-top:1-10]():

```sh
#!/bin/sh
PREREQ=""
prereqs() { echo "$PREREQ"; }
case $1 in
prereqs) prereqs; exit 0 ;;
esac
modprobe -q gpu_unlock || true
```

Sources: [packaging/boot/initramfs-tools-init-top:1-10](), [packaging/boot/initramfs-tools.conf:1-3]()

### 3. dracut (Fedora / RHEL / OpenSUSE)

For distributions utilizing `dracut`, a drop-in file is placed utilizing the `force_drivers` directive [packaging/boot/dracut.conf:1-4]():

```ini
force_drivers+=" gpu_unlock "
```

Sources: [packaging/boot/dracut.conf:1-4]()

---

## Initramfs Integration Architecture

The following diagram bridges system configuration components to the initramfs pipeline code entities responsible for module sequencing and embedding.

```mermaid
graph TD
    subgraph "DropInConfigs"
        MKConfig["packaging/boot/mkinitcpio.conf"]
        ITConfig["packaging/boot/initramfs-tools.conf"]
        ITTop["packaging/boot/initramfs-tools-init-top"]
        DRConfig["packaging/boot/dracut.conf"]
    end

    subgraph "InitramfsGeneration"
        MKConfig -->|Modifies MODULES array| IMG[InitramfsImage]
        ITConfig -->|Includes module| IMG
        DRConfig -->|force_drivers directive| IMG
        ITTop -->|Installs init-top hook| IMG
    end

    subgraph "KernelExecution"
        IMG --> KLoad["Kernel Boot & Initramfs Init"]
        KLoad --> ITTopExec["initramfs-tools-init-top runs modprobe gpu_unlock"]
        KLoad --> MKDracutExec["mkinitcpio / dracut pre-loaded modules"]
        ITTopExec --> GU["gpu_unlock.ko Module Execution"]
        MKDracutExec --> GU
        GU -->|Writes Speed Selectors| HW[GPU Hardware Unlocked]
        HW --> NV["nvidia.ko Driver Binds"]
    end

    Sources: [packaging/boot/mkinitcpio.conf:1-21](), [packaging/boot/initramfs-tools-init-top:1-10](), [packaging/boot/initramfs-tools.conf:1-3](), [packaging/boot/dracut.conf:1-4]()
```

---

## Drop-In Resolution and Module Sequencing

The sequence diagram below maps out how configuration drop-ins and initramfs scripts interact during image generation and early boot execution.

```mermaid
sequenceDiagram
    participant Build as "Initramfs Build System"
    participant MKConf as "packaging/boot/mkinitcpio.conf"
    participant ITTop as "packaging/boot/initramfs-tools-init-top"
    participant Kernel as "Kernel Runtime"
    participant Mod as "gpu_unlock.ko"

    Build->>MKConf: "Inspect MODULES array & modinfo"
    MKConf->>Build: "Insert gpu_unlock before nvidia"
    Build->>ITTop: "Embed init-top script into initramfs"
    Kernel->>ITTop: "Execute init-top scripts before udev coldplug"
    ITTop->>Mod: "modprobe -q gpu_unlock"
    Mod->>Mod: "Verify gpu_unlock.targets= kernel cmdline"
    Mod->>Kernel: "Complete unlock transaction pipeline"
    Kernel->>Kernel: "Load nvidia.ko module post-unlock"

    Sources: [packaging/boot/mkinitcpio.conf:1-21](), [packaging/boot/initramfs-tools-init-top:1-10]()
```

---

# Page: Unraid Plugin Packaging

# Unraid Plugin Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/unraid.yml](.github/workflows/unraid.yml)
- [packaging/unraid/build.sh](packaging/unraid/build.sh)
- [packaging/unraid/discover.sh](packaging/unraid/discover.sh)
- [packaging/unraid/gpu-unlock-firmware](packaging/unraid/gpu-unlock-firmware)
- [packaging/unraid/gpu-unlock.plg](packaging/unraid/gpu-unlock.plg)

</details>



## Purpose and Scope
This section covers the packaging and deployment infrastructure for Unraid OS, located in `packaging/unraid/` and orchestrated by `.github/workflows/unraid.yml`. Because Unraid runs a customized Linux kernel distributed via squashfs images (`bzmodules`) without a native package manager or pre-installed development header trees, a specialized toolchain is required. This system reconstructs the exact Unraid kernel build environment, compiles out-of-tree kernel modules into Slackware `.txz` packages, automates release discovery, manages runtime containerized firmware generation, and handles plugin installation via `gpu-unlock.plg`.

Sources: `[.github/workflows/unraid.yml:1-99]()`, `[packaging/unraid/build.sh:1-67]()`, `[packaging/unraid/discover.sh:1-13]()`, `[packaging/unraid/gpu-unlock-firmware:1-29]()`, `[packaging/unraid/gpu-unlock.plg:1-73]()`

---

## Release Discovery and Workflow Automation (`unraid.yml` & `discover.sh`)

Release automation is governed by `[.github/workflows/unraid.yml]()`, which triggers on pushes to `main`, a daily schedule cron, or manual dispatches. The workflow consists of three sequential jobs: `discover`, `build`, and `publish`.

```mermaid
graph TD
    subgraph "Discovery Phase"
        cron["GitHub Schedule / Push"] --> discoverJob["job: discover"]
        discoverJob --> runDiscover["run: discover.sh"]
        runDiscover --> unraidJson["HTTPS: releases.unraid.net/json"]
        unraidJson --> filterReleases["Filter v >= 7.3.0 and Unbuilt Versions"]
    end

    subgraph "Matrix Build Phase"
        filterReleases --> matrixBuild["job: build (matrix.unraid.version)"]
        matrixBuild --> downloadBz["Download bzmodules squashfs"]
        downloadBz --> runBuild["run: build.sh"]
        runBuild --> artifactUpload["Upload Artifact: unraid-VERSION"]
    end

    subgraph "Publish Phase"
        artifactUpload --> publishJob["job: publish"]
        publishJob --> createRelease["gh release create unraid"]
        publishJob --> uploadTxz["gh release upload dist/*.txz"]
        publishJob --> updatePlugin["Generate gpu-unlock.plg from template"]
    end

    classDef default font-family:monospace;
```
*Figure 1: Unraid release discovery and build workflow orchestration.*

The `discover` job invokes `[packaging/unraid/discover.sh]()`. This script downloads the official Unraid release JSON index and compares it against already built versions recorded in the `built.txt` asset of the `unraid` GitHub release channel.

* **Filtering criteria**: Only stable Unraid releases starting from version `7.3.0` are considered, as this version introduced the necessary kernel configurations and patch metadata [[packaging/unraid/discover.sh:4-11]()].
* **Output generation**: Outputs a JSON array containing version strings, download URLs, and SHA-256 checksums for the matrix strategy in `[.github/workflows/unraid.yml:39-42]()`.

Sources: `[.github/workflows/unraid.yml:21-100]`, `[packaging/unraid/discover.sh:1-13]()`

---

## Kernel Tree Reconstruction and Package Compilation (`build.sh`)

Because Unraid distributes kernels as part of the `bzmodules` archive without standalone kernel header packages, `[packaging/unraid/build.sh]()` rebuilds the complete kernel workspace from upstream sources combined with Unraid-specific driver overlays and patches [[packaging/unraid/build.sh:3-28]()].

```mermaid
graph TD
    subgraph "Tree Reconstruction [build.sh]"
        bzmodules["Extract bzmodules squashfs"] --> fetchVanilla["Download vanilla linux-$kver.tar.xz"]
        fetchVanilla --> applyOverlay["Copy Unraid drivers/ overlay"]
        applyOverlay --> applyPatches["Apply Unraid *.patch files"]
        applyPatches --> applyConfig["Copy Unraid kernel .config"]
        applyConfig --> olddefconfig["make olddefconfig & modules_prepare"]
    end

    subgraph "Validation and Packaging"
        olddefconfig --> compileMod["Make gpu_unlock.ko against KDIR"]
        compileMod --> vermagicCheck["Verify modinfo vermagic == krel"]
        vermagicCheck --> symbolCheck["Validate unresolved symbols against System.map"]
        symbolCheck --> packTxz["Build Slackware .txz Archive"]
    end

    classDef default font-family:monospace;
```
*Figure 2: Data flow and validation stages inside `packaging/unraid/build.sh`.*

### Compilation Pipeline Steps
1. **Source Synchronization**: Downloads the vanilla kernel tarball matching the major version from `kernel.org`, extracts it, copies Unraid's proprietary `drivers/` overlay, and applies all `.patch` files found in the Unraid source tree [[packaging/unraid/build.sh:21-27]()].
2. **Configuration & Preparation**: Injects the Unraid `.config`, runs `make olddefconfig`, and executes `make modules_prepare` to generate necessary compilation headers and scripts [[packaging/unraid/build.sh:28-30]()].
3. **Module Compilation & Symbol Verification**: Compiles `gpu_unlock.ko` out-of-tree against the reconstructed kernel directory (`KDIR`) [[packaging/unraid/build.sh:39-40]()]. Because Unraid disables `CONFIG_MODVERSIONS`, every external symbol referenced by the module is checked directly against `System.map` using `nm -u` and `grep` [[packaging/unraid/build.sh:36-51]()].
4. **Package Assembly**: Packages the compiled module alongside firmware extraction scripts and licenses into a Slackware `.txz` layout with strict ownership (`--owner=0 --group=0`) [[packaging/unraid/build.sh:54-66]()].

Sources: `[packaging/unraid/build.sh:1-67]()`

---

## Plugin Manifest and Installation Logic (`gpu-unlock.plg`)

Unraid integrates plugins via `.plg` XML manifests processed by the native plugin manager. `[packaging/unraid/gpu-unlock.plg]()` defines the installation, upgrade, and removal lifecycle for `gpu-unlock`.

### Key Plugin Behaviors
* **Dependency and Package Resolution**: Upon boot or manual installation, `gpu-unlock.plg` computes the running kernel release (`uname -r`), constructs the target `.txz` filename, checks local cache in `/boot/config/plugins/gpu-unlock/packages`, and downloads missing binaries from GitHub releases with MD5 verification [[packaging/unraid/gpu-unlock.plg:26-44]()].
* **Modprobe Softdep Ordering**: To ensure the unlock sequence runs before the NVIDIA driver binds, the plugin writes a configuration rule to `/etc/modprobe.d/gpu-unlock.conf` [[packaging/unraid/gpu-unlock.plg:51-52]()]:
  ```text
  softdep nvidia pre: gpu_unlock
  options gpu_unlock targets=$TARGETS
  ```
* **Firmware Linkage**: Creates a symbolic link pointing `/lib/firmware/gpu-unlock` to the persistent flash drive storage location `/boot/config/plugins/gpu-unlock/firmware` [[packaging/unraid/gpu-unlock.plg:55]()].

Sources: `[packaging/unraid/gpu-unlock.plg:1-73]()`

---

## Runtime Firmware Generation (`gpu-unlock-firmware`)

Unraid base OS installations do not include Python interpreters, making it impossible to run the artifact fetching and extraction pipeline natively during early boot. The `[packaging/unraid/gpu-unlock-firmware]()` script circumvents this by spawning an ephemeral Docker container containing Python `3.13-alpine` [[packaging/unraid/gpu-unlock-firmware:5-24]()].

```mermaid
sequenceDiagram
    participant Plg as "gpu-unlock.plg"
    participant Script as "gpu-unlock-firmware"
    participant Docker as "Docker Daemon"
    participant Container as "python:3.13-alpine Container"
    participant Flash as "/boot/config/plugins/gpu-unlock/firmware"

    Plg->>Script: Execute post-install hook
    Script->>Flash: Check if /boot/.../firmware/$NV exists
    alt Firmware missing
        Script->>Docker: docker run --rm python:3.13-alpine
        Docker-->Container: Start container with /src mounted
        Container->>Container: apk add tar xz zstd
        Container->>Container: fetch_artifacts.py /tmp/inputs
        Container->>Container: extract_gsp.py & extract_boot_assets.py
        Container-->Flash: Output extracted assets to /out ($NV.new)
        Script->>Flash: Atomic move to final directory ($NV)
    else Firmware exists
        Script->>Script: Exit 0 (no-op)
    end
```
*Figure 3: Containerized runtime firmware generation flow.*

* **Execution Guard**: If the target firmware directory for the pinned NVIDIA version already exists, the script exits immediately [[packaging/unraid/gpu-unlock-firmware:10]()].
* **Container Isolation**: Mounts `/usr/local/share/gpu-unlock` as read-only source code and streams approximately 370MB of required NVIDIA kernel modules and installer blobs into temporary storage, producing the necessary GSP, boot assets, and descriptors [[packaging/unraid/gpu-unlock-firmware:15-24]()].

Sources: `[packaging/unraid/gpu-unlock-firmware:1-29]()`

---

# Page: CI and Testing Infrastructure

# CI and Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [tests/docker.sh](tests/docker.sh)

</details>



This page provides an overview of how the `gpu-unlock` project is validated and tested across multiple Linux distributions. The continuous integration and testing infrastructure ensures that kernel modules build cleanly with `-Werror`, native distribution packages compile correctly, and install/remove smoke tests succeed. 

Sources: [.github/workflows/ci.yml:1-100](), [tests/docker.sh:1-56]()

```mermaid
graph TD
    subWorkflow["GitHub Actions CI Pipeline"] --> inputsJob["inputs Job [.github/workflows/ci.yml:19-32]"]
    subWorkflow --> moduleJob["module Job [.github/workflows/ci.yml:33-63]"]
    subWorkflow --> packageJob["package Job [.github/workflows/ci.yml:64-101]"]
    
    inputsJob --> cacheKey["Cache Keyed on fetch_artifacts.py [.github/workflows/ci.yml:27]"]
    moduleJob --> modScript[".github/ci/module.sh"]
    packageJob --> pkgScript[".github/ci/package.sh"]
    packageJob --> installTest["tests/packaging/install.sh [.github/workflows/ci.yml:100]"]
```
*Diagram: CI Workflow Architecture bridging workflow definitions to build scripts.*

Sources: [.github/workflows/ci.yml:1-100]()

## 5.1 GitHub Actions Workflows

The primary automation is defined in `.github/workflows/ci.yml` [.github/workflows/ci.yml:1-101], which executes under strict concurrency controls and read-only permissions [.github/workflows/ci.yml:9-15]. The pipeline begins with an `inputs` job that caches pinned NVIDIA artifacts keyed on `firmware/fetch_artifacts.py` [.github/workflows/ci.yml:19-32]. Subsequent matrix jobs evaluate module builds and native package creation across Debian, Ubuntu, Fedora, and Arch Linux containers [.github/workflows/ci.yml:33-89].

For details, see [GitHub Actions Workflows](#5.1).

Sources: [.github/workflows/ci.yml:1-100]()

## 5.2 Module Build Verification

Module build validation is driven by `.github/ci/module.sh`. This script handles distribution-specific kernel header provisioning, header directory discovery and deduplication, and compiling `gpu_unlock.ko` with `-Werror` against every installed kernel version in the container environment.

For details, see [Module Build Verification](#5.2).

Sources: [.github/workflows/ci.yml:62]()

## 5.3 Packaging and Install Tests

Package validation uses `.github/ci/package.sh` to generate native packages per distribution, followed by `tests/packaging/install.sh` to verify installation and removal invariants [.github/workflows/ci.yml:99-100]. Developers can reproduce these exact CI jobs locally using `tests/docker.sh`, which mounts inputs and runs containerized build scripts across target distributions [tests/docker.sh:1-57].

```mermaid
graph TD
    localRun["tests/docker.sh [tests/docker.sh:1-57]"] --> parseArgs["Parse Job & Image Arguments [tests/docker.sh:9-19]"]
    parseArgs --> dockerExec["docker run [--rm -v] [tests/docker.sh:52-53]"]
    dockerExec --> containerScript["Container Setup Script [tests/docker.sh:23-46]"]
    containerScript --> runModule[".github/ci/module.sh [tests/docker.sh:40]"]
    containerScript --> runPackage[".github/ci/package.sh [tests/docker.sh:43]"]
    containerScript --> runInstall["tests/packaging/install.sh [tests/docker.sh:44]"]
```
*Diagram: Local Container Testing Pipeline bridging orchestration scripts to verification scripts.*

Sources: [.github/workflows/ci.yml:99-100](), [tests/docker.sh:1-56]()

For details, see [Packaging and Install Tests](#5.3).

Sources: [.github/workflows/ci.yml:99-100](), [tests/docker.sh:1-56]()

---

# Page: GitHub Actions Workflows

# GitHub Actions Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/unraid.yml](.github/workflows/unraid.yml)

</details>



This page details the CI/CD automation infrastructure implemented via GitHub Actions for the `gpu-unlock` repository. It covers the continuous integration pipeline defined in `.github/workflows/ci.yml`—including input asset caching, multi-distro container matrices, build verification, and packaging tests—as well as the automated Unraid release pipeline defined in `.github/workflows/unraid.yml`.

---

## 1. Continuous Integration Architecture (`ci.yml`)

The main CI workflow executes on pushes, pull requests, and manual dispatches [.github/workflows/ci.yml:4-8](). To conserve resources and maintain predictable execution bounds, the workflow enforces strict concurrency settings and minimal repository permissions:

* **Permissions**: Restricted to `contents: read` to prevent unauthorized write operations during test runs [.github/workflows/ci.yml:9-11]().
* **Concurrency**: Configured to group by workflow and reference (`${{ github.workflow }}-${{ github.ref }}`) with `cancel-in-progress: true` to automatically abort superseded builds on active branches [.github/workflows/ci.yml:12-15]().

The pipeline is split into three primary jobs: `inputs`, `module`, and `package`.

Sources: [.github/workflows/ci.yml:1-15]()

---

## 2. Input Caching and Asset Fetching

Pinned NVIDIA driver components and firmware blobs are heavy download items that remain invariant across builds unless the fetch configuration changes. The `inputs` job handles this by establishing a centralized cache keyed strictly to the asset definition script `firmware/fetch_artifacts.py` [.github/workflows/ci.yml:18-32]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["InputAssetFetcher"] --> B["CacheKeyGenerator"]
        B --> C["OfflineVerifier"]
    end
    subgraph "CodeEntitySpace"
        D["fetch_artifacts_py"] -.-> E[".inputs"]
        F["ci.yml:inputs"] --> D
        G["ci.yml:package"] --> E
    end
    A --> F
    B --> G
```
*Diagram 1: Input asset fetching and caching topology bridging workflow definitions with `fetch_artifacts.py`.*

Sources: [.github/workflows/ci.yml:18-32]()

---

## 3. Container Matrix and Build Verification

The `module` and `package` jobs utilize a multi-distribution container matrix to guarantee compatibility across diverse Linux kernel versions and package managers [.github/workflows/ci.yml:33-100](). 

### Matrix Configurations
* **Debian**: `debian:12` (Kernel 6.1) and `debian:13` (Kernel 6.12) [.github/workflows/ci.yml:41-44]()
* **Ubuntu**: `ubuntu:22.04` (Kernel 5.15 / 6.8 HWE), `ubuntu:24.04` (Kernel 6.8 / 7.0 HWE), and `ubuntu:26.04` (Kernel 7.0) [.github/workflows/ci.yml:45-50]()
* **Fedora**: `fedora:43` and `fedora:latest` (Kernel 7.2) [.github/workflows/ci.yml:51-54]()
* **Arch Linux**: `archlinux:latest` (Kernel 7.2 / 6.18 LTS) [.github/workflows/ci.yml:55-56]()

### Execution Flow
1. **Setup Step**: Installs minimal baseline requirements (`git`, `ca-certificates`, and build tools depending on the distro) [.github/workflows/ci.yml:40-56]()
2. **Checkout**: Checks out the repository using `actions/checkout@v5` [.github/workflows/ci.yml:61]()
3. **Module Compilation**: The `module` job runs `.github/ci/module.sh` to build `gpu_unlock.ko` against installed kernel headers [.github/workflows/ci.yml:62]()
4. **Package Build & Install Test**: The `package` job restores the `.inputs` cache with `fail-on-cache-miss: true`, executes `package.sh`, and validates native package installation via `tests/packaging/install.sh` [.github/workflows/ci.yml:94-100]()

Sources: [.github/workflows/ci.yml:33-100]()

---

## 4. Unraid Release Automation (`unraid.yml`)

The Unraid release workflow automates the generation, compilation, and publication of `gpu-unlock` Slackware packages (`.txz`) and the Unraid plugin manifest (`gpu-unlock.plg`) [.github/workflows/unraid.yml:1-99]().

### Triggers and Concurrency
* **Triggers**: Executes on pushes to `main`, via a daily cron schedule (`17 5 * * *`), or manually [.github/workflows/unraid.yml:4-9]().
* **Permissions**: Requires `contents: write` to manage GitHub releases and upload build artifacts [.github/workflows/unraid.yml:11-13]().
* **Concurrency**: Serialized under the `unraid` group to prevent race conditions when updating `built.txt` in release assets [.github/workflows/unraid.yml:14-17]().

### Job Pipeline
1. **`discover`**: Queries target Unraid releases requiring packages using `packaging/unraid/discover.sh` [.github/workflows/unraid.yml:21-32]()
2. **`build`**: Downloads the Unraid kernel squashfs image (`bzmodules`), extracts the kernel source tree, reads the exact GCC version from kernel configuration files, spawns a matching `gcc:tag` container, and invokes `packaging/unraid/build.sh` [.github/workflows/unraid.yml:34-68]()
3. **`publish`**: Gathers all built artifacts, creates or updates the `unraid` GitHub release, appends build logs to `built.txt`, processes `packaging/unraid/gpu-unlock.plg` template substitutions, and uploads the final deliverables [.github/workflows/unraid.yml:71-99]()

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["ReleaseDiscovery"] --> B["KernelSourceExtraction"]
        B --> C["GCCVersionMatchContainer"]
        C --> D["PluginManifestGeneration"]
    end
    subgraph "CodeEntitySpace"
        E["discover_sh"] -.-> F["unraid.yml:discover"]
        G["build_sh"] -.-> H["unraid.yml:build"]
        I["gpu_unlock_plg"] -.-> J["unraid.yml:publish"]
    end
    F --> E
    H --> G
    J --> I
```
*Diagram 2: Unraid release pipeline mapping high-level build stages to specific automation scripts.*

Sources: [.github/workflows/unraid.yml:1-99]()

---

# Page: Module Build Verification

# Module Build Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ci/module.sh](.github/ci/module.sh)
- [kernel/gpu_unlock/Makefile](kernel/gpu_unlock/Makefile)

</details>



## Purpose and Scope
This page details the implementation of the module build verification pipeline located at `.github/ci/module.sh` [/.github/ci/module.sh:1-40]() and its interaction with the out-of-tree kernel module Makefile at `kernel/gpu_unlock/Makefile` [kernel/gpu_unlock/Makefile:1-6](). The script ensures that the `gpu_unlock.ko` kernel module builds successfully without warnings (`-Werror`) across multiple Linux distributions (Debian, Ubuntu, Fedora, and Arch Linux) and all provisioned kernel header trees available in the CI container environment.

Sources: `[.github/ci/module.sh:1-40]()`, `[kernel/gpu_unlock/Makefile:1-6]()`

---

## 1. Distribution Detection and Header Provisioning
The module build script begins by sourcing `/etc/os-release` to inspect the `$ID` variable, enabling conditional package manager commands and dependency selection for the target Linux distribution [/.github/ci/module.sh:6-26]().

- **Debian**: Updates the package index and installs `make`, `gcc`, and `linux-headers-amd64` [/.github/ci/module.sh:8-10]().
- **Ubuntu**: Installs `make`, `gcc`, and `linux-headers-generic` [/.github/ci/module.sh:11-13](). It also attempts to install the hardware enablement (HWE) kernel headers (`linux-headers-generic-hwe-$VERSION_ID`) when applicable, and automatically matches and installs the specific GCC compiler version recorded in `CONFIG_CC_VERSION_TEXT` within the kernel headers config [/.github/ci/module.sh:14-18]().
- **Fedora**: Uses `dnf` to install `make`, `gcc`, and `kernel-devel` [/.github/ci/module.sh:19-20]().
- **Arch Linux**: Synchronizes package databases via `pacman` to install `make`, `gcc`, `linux-headers`, and `linux-lts-headers` [/.github/ci/module.sh:21-22]().

```mermaid
graph TD
    A["/etc/os-release"] --> B{ID Case}
    B -->|"debian"| C["apt-get install linux-headers-amd64"]
    B -->|"ubuntu"| D["apt-get install linux-headers-generic + HWE + CC_VERSION"]
    B -->|"fedora"| E["dnf install kernel-devel"]
    B -->|"arch"| F["pacman -Syu linux-headers linux-lts-headers"]

    sub: "Code Entity Mapping"
    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
    style F fill:none
```
*Diagram 1: Distribution-Specific Header Provisioning Workflow in `.github/ci/module.sh`*

Sources: `[.github/ci/module.sh:6-26]()`

---

## 2. Header Directory Discovery and Deduplication
Once headers are provisioned, the script scans a pre-defined set of glob patterns to locate kernel build directories (`$kdir`) containing a valid `Makefile` [/.github/ci/module.sh:27-32](). 

The searched paths include:
- `/usr/src/linux-headers-*-amd64` [/.github/ci/module.sh:29]()
- `/usr/src/linux-headers-*-generic` [/.github/ci/module.sh:29]()
- `/usr/src/kernels/*` [/.github/ci/module.sh:30]()
- `/usr/lib/modules/*/build` [/.github/ci/module.sh:30]()

To prevent redundant compilation passes when multiple search globs resolve to the same canonical path, `realpath` is applied and checked against a space-separated `built` accumulator string [/.github/ci/module.sh:32-38](). If no valid header directories are discovered, the script prints an error to standard error and terminates with an exit code of `1` [/.github/ci/module.sh:40]().

Sources: `[.github/ci/module.sh:27-40]()`

---

## 3. Out-of-Tree Compilation and `-Werror` Enforcement
For every unique kernel header directory discovered, the script invokes the module-level Makefile with strict warning enforcement [/.github/ci/module.sh:33-39]().

The compilation sequence for each discovered `kdir` executes the following commands:
1. **Clean**: `make -C kernel/gpu_unlock KDIR="$kdir" clean` [/.github/ci/module.sh:35]()
2. **Build with `-Werror`**: `make -C kernel/gpu_unlock KDIR="$kdir" KCFLAGS=-Werror` [/.github/ci/module.sh:36]()
3. **Artifact Verification**: Asserts that `kernel/gpu_unlock/gpu_unlock.ko` exists [/.github/ci/module.sh:37]()

The underlying out-of-tree build wrapper in `kernel/gpu_unlock/Makefile` defaults `KDIR` to the running kernel if not explicitly overridden, and delegates module building to the kernel's build infrastructure via `$(MAKE) -C "$(KDIR)" M="$(CURDIR)" modules` [kernel/gpu_unlock/Makefile:1-6](). Injecting `KCFLAGS=-Werror` ensures that any compiler warnings generated across diverse kernel versions fail the CI pipeline immediately.

```mermaid
graph TD
    A[".github/ci/module.sh"] --> B["Header Glob Scan"]
    B --> C["realpath & Deduplication"]
    C --> D["kernel/gpu_unlock/Makefile"]
    D --> E["make clean"]
    E --> F["make KCFLAGS=-Werror"]
    F --> G["Verify gpu_unlock.ko"]

    sub: "Code Entity Mapping"
    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
    style F fill:none
    style G fill:none
```
*Diagram 2: Out-of-Tree Build and Verification Pipeline*

Sources: `[.github/ci/module.sh:27-39]()`, `[kernel/gpu_unlock/Makefile:1-6]()`

---

# Page: Packaging and Install Tests

# Packaging and Install Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ci/package.sh](.github/ci/package.sh)
- [.gitignore](.gitignore)
- [tests/docker.sh](tests/docker.sh)
- [tests/packaging/install.sh](tests/packaging/install.sh)

</details>



## Purpose and Scope
This section covers the scripts responsible for building native distribution packages, verifying clean installation and uninstallation, and running containerized local integration tests mimicking the CI pipeline. Specifically, this covers `.github/ci/package.sh` for multi-distro native package building [.github/ci/package.sh:1-30](), `tests/packaging/install.sh` for post-install filesystem and initramfs drop-in verification [tests/packaging/install.sh:1-42](), and `tests/docker.sh` for reproducing module and packaging CI jobs locally inside container environments [tests/docker.sh:1-56]().

---

## Native Package Building (`.github/ci/package.sh`)

The script `.github/ci/package.sh` orchestrates the creation of native installation packages across supported Linux distributions (Debian, Ubuntu, Fedora, and Arch Linux) inside a container or CI runner [._github/ci/package.sh:1-31]().

### Distribution-Specific Build Flow
The script branches based on the distribution identifier (`$ID`) from `/etc/os-release` [.github/ci/package.sh:10-30]():
* **Debian / Ubuntu**: Installs build dependencies via `apt-get build-dep -qy .` and invokes `make deb` using the pre-cached inputs directory (`$INPUTS`) [.github/ci/package.sh:12-15]().
* **Fedora**: Installs build dependencies via `dnf builddep -qy packaging/rpm/gpu-unlock.spec` and runs `make rpm` [.github/ci/package.sh:16-19]().
* **Arch Linux**: Creates an unprivileged `builder` user (since `makepkg` refuses to run as root), adjusts permissions on the working directory and inputs, and runs `makepkg` under the `builder` user context [.github/ci/package.sh:20-26]().

```mermaid
graph TD
    subgraph ".github/ci/package.sh"
        A["Detect OS via /etc/os-release"] --> B{{"Distribution ID"}}
        B -->|debian / ubuntu| C["apt-get build-dep & make deb"]
        B -->|fedora| D["dnf builddep & make rpm"]
        B -->|arch| E["Create builder user & makepkg"]
    end
    subgraph "Output Artifacts"
        C --> F["build/deb/*.deb"]
        D --> G["build/rpm/RPMS/noarch/*.rpm"]
        E --> H["packaging/arch/*.pkg.tar.zst"]
    end

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1: Distribution-specific package compilation pipeline in `.github/ci/package.sh`.*

Sources: `.github/ci/package.sh:1-31`

---

## Install and Remove Verification (`tests/packaging/install.sh`)

The script `tests/packaging/install.sh` validates that the native packages built by `.github/ci/package.sh` install correctly, place expected files into standard system locations, and remove cleanly without leaving stray files [tests/packaging/install.sh:1-42]().

### Package Manager Command Mappings
Depending on the distribution, the script configures the install and remove commands along with expected boot/initramfs integration drop-ins [tests/packaging/install.sh:10-27]():

| Distribution | Install Command | Remove Command | Boot / Initramfs Drop-in Path |
|--------------|-----------------|----------------|-------------------------------|
| Debian / Ubuntu | `apt-get install -qy --no-install-recommends ./build/deb/*.deb` [tests/packaging/install.sh:13]() | `apt-get purge -qy` [tests/packaging/install.sh:14]() | `/usr/share/initramfs-tools/scripts/init-top/gpu-unlock` [tests/packaging/install.sh:15]() |
| Fedora | `dnf install -qy build/rpm/RPMS/noarch/*.rpm` [tests/packaging/install.sh:17]() | `dnf remove -qy` [tests/packaging/install.sh:18]() | `/usr/lib/dracut/dracut.conf.d/gpu-unlock.conf` [tests/packaging/install.sh:9,19]() |
| Arch Linux | `pacman -U --noconfirm packaging/arch/*.pkg.tar.zst` [tests/packaging/install.sh:21]() | `pacman -Rns --noconfirm` [tests/packaging/install.sh:22]() | `/etc/mkinitcpio.conf.d/zz-gpu-unlock.conf` [tests/packaging/install.sh:23]() |

### Verification Assertions
After executing the installation command, the script asserts the presence of core DKMS sources, firmware assets, and initramfs hooks [tests/packaging/install.sh:29-35]():
* `test -f /usr/src/gpu-unlock-$version/dkms.conf` [tests/packaging/install.sh:30]()
* `test -f /usr/lib/firmware/gpu-unlock/610.43.03/gsp_ga10x.bin` [tests/packaging/install.sh:32]()
* Drop-in configuration files for `dracut`, `initramfs-tools`, or `mkinitcpio` [tests/packaging/install.sh:34-35]()

It then purges the packages (`gpu-unlock-dkms` and `gpu-unlock-firmware`) and verifies that all corresponding directories and files are completely removed from disk [tests/packaging/install.sh:37-42]().

```mermaid
graph TD
    subgraph "tests/packaging/install.sh"
        A["Install Packages via Distro Tool"] --> B["Assert Files Present: dkms.conf, binaries, drop-ins"]
        B --> C["Purge packages: gpu-unlock-dkms & gpu-unlock-firmware"]
        C --> D["Assert Files & Dirs Removed from Disk"]
    end

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 2: Install and removal test cycle in `tests/packaging/install.sh`.*

Sources: `tests/packaging/install.sh:1-43`

---

## Local Container Execution (`tests/docker.sh`)

To reproduce CI jobs locally without polluting the host environment, `tests/docker.sh` executes either the `module` build or `package` install/remove test suite inside isolated Docker containers across multiple distributions [tests/docker.sh:1-56]().

### Workflow and Execution Flow
1. **Arguments & Inputs**: Requires a job argument (`module` or `package`), followed by optional image specifiers (defaults to Debian, Ubuntu, Fedora, and Arch images) [tests/docker.sh:8-19](). For `package` jobs, it ensures inputs are fetched via `make inputs` and mounts them read-only into the container [tests/docker.sh:13-16]().
2. **Container Setup**: Prepares package managers (`apt-get`, `dnf`, or `pacman`), installs required build tools (`git`, `make`, `xz`, `zstd`), and clones the working tree inside `/work` [tests/docker.sh:23-37]().
3. **Job Dispatch**:
   * If `module` is specified, runs `sh .github/ci/module.sh` [tests/docker.sh:39-40]().
   * If `package` is specified, copies inputs and executes `sh .github/ci/package.sh` followed by `sh tests/packaging/install.sh` [tests/docker.sh:41-44]().

```mermaid
graph TD
    subgraph "tests/docker.sh"
        A["Parse job: module | package"] --> B["Snapshot tree & prepare container mounts"]
        B --> C["Iterate over target container images"]
        C --> D["Docker Run: install build tools"]
        D --> E{{"Job Type"}}
        E -->|module| F[".github/ci/module.sh"]
        E -->|package| G[".github/ci/package.sh && tests/packaging/install.sh"]
    end

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 3: Local container test execution flow via `tests/docker.sh`.*

Sources: `tests/docker.sh:1-57`

---

# Page: Project Meta and Contribution

# Project Meta and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [AGENTS.md](AGENTS.md)
- [kernel/gpu_unlock/payload.c](kernel/gpu_unlock/payload.c)

</details>



This page provides a high-level overview of the repository conventions, community infrastructure, contribution workflows, and funding configuration for `gpu-unlock`. 

As a PARENT page, this section introduces repository-wide policies and community interfaces, routing detailed developer rules and issue templates to their respective child pages:
- For contributor guidelines and workflow rules, see [Contributor Conventions (AGENTS.md)](#6.1).
- For issue tracking configurations and sponsorship, see [Issue Templates and Funding](#6.2).

## Community Infrastructure and Meta Architecture

The project metadata spans developer guidelines, sponsor links, and issue report templates. The structure connects community interactions directly back to code standards and debugging requirements.

```mermaid
graph TD
    Root["gpu-unlock Repository"] --> Agents["AGENTS.md"]
    Root --> Funding[".github/FUNDING.yml"]
    Root --> Templates[".github/ISSUE_TEMPLATE/"]
    
    Agents --> Conv["Coding Rules & Success Reports"]
    Funding --> Sponsors["Sponsorship Config"]
    Templates --> Failure["Unlock Failure Forms"]

    classDef default stroke:#333,fill:#fff;
```
Sources: [AGENTS.md:1-8](), [.github/FUNDING.yml:1-2]()

---

## 6.1 Contributor Conventions (`AGENTS.md`)

The `AGENTS.md` file establishes rigid development rules for contributors and automated agents. It outlines instructions on documentation restrictions, code style choices, and community reporting standards.

- **Documentation Boundaries**: Contributors are instructed not to touch documentation or `README` files unless explicitly asked [AGENTS.md:1-1]().
- **Code Philosophy**: Prefers simple, straightforward, and KISS-compliant code abstractions over over-engineered designs [AGENTS.md:2-3]().
- **Upstream Reporting**: Successful unlocks with benchmark numbers should not open new GitHub issues; instead, they are posted as comments on the success reports discussion [AGENTS.md:5-7](). Issues are reserved exclusively for failures, lack of speedup, or regressions, requiring detailed diagnostics [AGENTS.md:8-8]().

For complete details, see [Contributor Conventions (AGENTS.md)](#6.1).

Sources: [AGENTS.md:1-8]()

---

## 6.2 Issue Templates and Funding

The repository provides structured templates to streamline bug reporting and unlock failure diagnostics, alongside sponsorship configurations.

- **Issue Templates**: Specialised forms under `.github/ISSUE_TEMPLATE/` capture vital diagnostic information when an unlock fails or yields no speedup, ensuring maintainers receive necessary kernel logs, hardware IDs, and register states [AGENTS.md:8-8]().
- **Funding**: Financial support and sponsorship channels are configured via `.github/FUNDING.yml`, linking the primary author (`Zagitta`) and support platforms like Buy Me a Coffee [.github/FUNDING.yml:1-2]().

For complete details, see [Issue Templates and Funding](#6.2).

Sources: [.github/FUNDING.yml:1-2](), [AGENTS.md:8-8]()

---

# Page: Contributor Conventions (AGENTS.md)

# Contributor Conventions (AGENTS.md)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [AGENTS.md](AGENTS.md)
- [VERSION](VERSION)
- [debian/changelog](debian/changelog)
- [kernel/gpu_unlock/payload.c](kernel/gpu_unlock/payload.c)

</details>



## Purpose and Scope

This page documents the repository's contributor conventions, coding standards, documentation rules, release management procedures, and packaging export controls as defined by `AGENTS.md`, `VERSION`, `debian/changelog`, and `.gitattributes`. Adherence to these rules ensures code clarity, predictable release versioning, and clean distribution source archives.

Sources: [`AGENTS.md:1-9`](), [`VERSION:1-2`](), [`debian/changelog:1-12`](), [`.gitattributes:1-14`]()

---

## Coding Standards and Documentation Rules (`AGENTS.md`)

The repository enforces strict development guidelines designed to keep the kernel module source code straightforward, maintainable, and free of over-engineering.

### Code Style and KISS Principle
Contributors must follow the Keep It Simple, Stupid (KISS) principle, preferring clean, straightforward abstractions over complex patterns. Code should be easy to follow line-by-line without redundant indirection. An exemplar of this design pattern is found in image payload validation and building routines [kernel/gpu_unlock/payload.c:21-66](), where boundary checks (`gu_payload_check`) and slot iterations (`gu_payload_build`) use linear loops and explicit error returns (`GU_DIAG`).

Furthermore, contributors are explicitly restricted from modifying documentation or `README.md` files unless specifically requested in the task assignment [AGENTS.md:1-3]().

### Upstream Reporting Discipline
When reporting operational outcomes or helping users interact with the module, contributors must adhere to strict routing rules:
- **Successful Unlocks:** Successful unlocks accompanied by benchmark metrics must not open new GitHub issues. Instead, they belong in the success reports discussion thread [AGENTS.md:5-7]().
- **Unlock Failures:** GitHub issues should be opened exclusively when an unlock fails, provides no speedup, or regresses. Issues must be populated using the structured fields required by the failure template [AGENTS.md:8](). Before opening a new issue, contributors must search existing tracker entries and comment on matching reports [AGENTS.md:8]().

```mermaid
graph TD
    A["Contributor Action"] --> B{{"Is documentation/README touch requested?"}}
    B -->|No| C["Write KISS Code kernel/gpu_unlock/payload.c"]
    B -->|Yes| D["Modify Docs/README per instruction AGENTS.md"]
    C --> E{{"Unlock Outcome?"}}
    E -->|Success| F["Post to GitHub Discussion 238 AGENTS.md"]
    E -->|Failure/No Speedup| G["Search Existing Issues & Fill unlock-failure.yml AGENTS.md"]
```
*Diagram 1: Contributor workflow mapping agent instructions to code and reporting targets.*

Sources: [`AGENTS.md:1-9`](), [`kernel/gpu_unlock/payload.c:21-66`]()

---

## Version Bump and Changelog Discipline

Release engineering relies on synchronization between the repository version marker and distribution changelogs.

### Version Tracking (`VERSION`)
The exact active version of the codebase is stored as a single plain-text string in the root `VERSION` file [VERSION:1](). All kernel module metadata, DKMS configurations, and packaging rules read their version specifiers from this source of truth.

### Debian Changelog (`debian/changelog`)
Package changelogs track historical milestones, target releases, and distribution urgencies. Entries such as version `2.0.0` and `1.1.0` document specific feature additions (e.g., Turing and Ada Lovelace support) alongside maintainer signatures and timestamps [debian/changelog:1-11](). When bumping versions for a release, both the `VERSION` file and the top stanza of `debian/changelog` must be updated atomically.

Sources: [`VERSION:1-2`](), [`debian/changelog:1-12`]()

---

## Packaging Export Exclusions (`.gitattributes`)

To maintain clean source distribution tarballs (e.g., via `make dist`), the repository uses git attribute export filters (`export-ignore`) [хия .gitattributes:1-14](). 

By default, the root pattern `/* export-ignore` excludes all files and directories from exported archives unless explicitly overridden. Key paths and asset patterns governed by `.gitattributes` include:
- **Core Source Directories:** `/firmware`, `/kernel`, `/licenses`, and `/packaging` are explicitly marked with `-export-ignore` to ensure build sources and firmware stubs are preserved in distribution tarballs [.gitattributes:6-9]().
- **Metadata and Build Files:** `/VERSION`, `/Makefile`, `/README.md`, and the `/debian` directory carry explicit retention attributes [`-export-ignore`] [.gitattributes:3-5,13]().
- **Binary and Compiled Assets:** Binary blobs, ROM images, and CUDA files (`*.bin`, `*.rom`, `*.cu`) are marked for exclusion (`export-ignore`) to prevent unversioned or proprietary compiled artifacts from slipping into pristine source packages [.gitattributes:10-12]().

```mermaid
graph TD
    A["Git Repository Tree"] --> B[".gitattributes export-ignore rules"]
    B --> C["/VERSION -export-ignore"]
    B --> D["/Makefile -export-ignore"]
    B --> E["/kernel -export-ignore"]
    B --> F["*.bin export-ignore"]
    B --> G["*.rom export-ignore"]
    C --> H["make dist Source Tarball"]
    D --> H
    E --> H
    F --> I["Excluded from Archive"]
    G --> I
```
*Diagram 2: Data flow illustrating archive filtering via `.gitattributes` during distribution bundling.*

Sources: [`.gitattributes:1-14`]()

---

# Page: Issue Templates and Funding

# Issue Templates and Funding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [.github/ISSUE_TEMPLATE/bug-report.yml](.github/ISSUE_TEMPLATE/bug-report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/unlock-failure.yml](.github/ISSUE_TEMPLATE/unlock-failure.yml)

</details>



## Purpose and Scope
This page details the repository's issue templates, routing configurations, and sponsorship metadata located under the `.github/` directory. These configurations ensure that bug reports, build failures, and hardware-specific unlock issues collect standardized diagnostic outputs (`lspci`, `journalctl`, `nvidia-smi`, kernel command lines) necessary for debugging low-level kernel module execution in `gpu-unlock`.

---

## 1. Issue Routing and Configuration (`config.yml`)

The repository disables blank issues to enforce structured reporting for installation, packaging, and hardware unlock problems [.github/ISSUE_TEMPLATE/config.yml:1](). Instead of allowing unstructured submissions, `.github/ISSUE_TEMPLATE/config.yml` defines contact links that redirect community members to GitHub Discussions for success reports and Q&A [.github/ISSUE_TEMPLATE/config.yml:2-8]().

```mermaid
graph TD
    User["GitHub User"] -->|Clicks New Issue| GH["GitHub Issue UI"]
    GH -->|Reads Config| Config[".github/ISSUE_TEMPLATE/config.yml"]
    Config -->|Disables| Blank["blank_issues_enabled: false"]
    Config -->|Provides Links| Links["Contact Links"]
    Links -->|Success Reports| Disc238["Discussions #238<br/>(It worked on my card)"]
    Links -->|Support Questions| DiscQA["Discussions Q&A Category"]

    Sources: [".github/ISSUE_TEMPLATE/config.yml:1-9"]
```

Sources: [`.github/ISSUE_TEMPLATE/config.yml:1-9`]()

---

## 2. General Bug Report Template (`bug-report.yml`)

The bug report template [.github/ISSUE_TEMPLATE/bug-report.yml:1-56]() is designed for issues concerning building, packaging, initramfs integration, or boot ordering. It explicitly instructs users not to use it for hardware unlock failures [.github/ISSUE_TEMPLATE/bug-report.yml:2]().

### Requested Diagnostic Inputs
* **What Happened**: Detailed description of expected vs. actual behavior [.github/ISSUE_TEMPLATE/bug-report.yml:4-10]().
* **Distribution**: Target OS release [.github/ISSUE_TEMPLATE/bug-report.yml:12-18]().
* **Kernel**: Output of `uname -r` [.github/ISSUE_TEMPLATE/bug-report.yml:20-26]().
* **Initramfs Generator**: Dropdown selection between `mkinitcpio`, `dracut`, `initramfs-tools`, or other [.github/ISSUE_TEMPLATE/bug-report.yml:28-38]().
* **Version and Install Method**: Short git commit hash via `git rev-parse --short HEAD` and the installation target [.github/ISSUE_TEMPLATE/bug-report.yml:40-47]().
* **Output / Logs**: Command line errors and `journalctl -k -b | grep -i gpu_unlock` kernel ring buffer output [.github/ISSUE_TEMPLATE/bug-report.yml:49-56]().

```mermaid
graph TD
    Sub["User Submitting Bug"] --> Form[".github/ISSUE_TEMPLATE/bug-report.yml"]
    Form -->|Collects| Distro["Distribution"]
    Form -->|Collects| Kernel["Kernel (uname -r)"]
    Form -->|Collects| Initramfs["Initramfs (mkinitcpio/dracut/initramfs-tools)"]
    Form -->|Collects| Version["Git Commit Hash & Install Method"]
    Form -->|Collects| Logs["Kernel Logs (journalctl)"]

    Sources: [".github/ISSUE_TEMPLATE/bug-report.yml:1-57"]
```

Sources: [`.github/ISSUE_TEMPLATE/bug-report.yml:1-57`]()

---

## 3. Unlock Failure Diagnostics Form (`unlock-failure.yml`)

When an NVIDIA consumer card fails to unlock, experiences no performance improvement, or loses the unlock state later, users must file an unlock failure report [.github/ISSUE_TEMPLATE/unlock-failure.yml:1-176](). This template mandates a comprehensive set of hardware and system diagnostics to match card PCI IDs, VBIOS versions, and driver configurations against module recipes.

### Diagnostic Fields and Mappings
* **Result Classification**: Dropdown covering complete failures, missing speedups, unexecuted module states, or post-resume regression [.github/ISSUE_TEMPLATE/unlock-failure.yml:16-26]().
* **Hardware Identifiers**: Card model and `lspci -nn -D -d 10de:` output [.github/ISSUE_TEMPLATE/unlock-failure.yml:28-44]().
* **VBIOS Version**: Output of `nvidia-smi --query-gpu=pci.bus_id,vbios_version --format=csv,noheader` [.github/ISSUE_TEMPLATE/unlock-failure.yml:46-54]().
* **Modification Status**: Stock, VBIOS-flashed, or hardware-modified (e.g., VRAM capacity mods) [.github/ISSUE_TEMPLATE/unlock-failure.yml:56-66]().
* **Software Environment**: Distribution, `uname -r`, NVIDIA driver version & flavor (e.g., proprietary vs. open kernel modules) [.github/ISSUE_TEMPLATE/unlock-failure.yml:68-91]().
* **Boot Configuration**: Initramfs generator, kernel command line (`cat /proc/cmdline`), and specialized setup flags (multi-GPU, headless, Secure Boot) [.github/ISSUE_TEMPLATE/unlock-failure.yml:93-130]().
* **Kernel Ring Buffer**: `journalctl -k -b | grep -i gpu_unlock` [.github/ISSUE_TEMPLATE/unlock-failure.yml:132-140]().
* **Quantitative Benchmarks**: Before/after TFLOPS measurements across FP16, BF16, and TF32 datatypes [v:.github/ISSUE_TEMPLATE/unlock-failure.yml:142-156]().
* **Suspend/Resume Behavior**: Verification of whether state retention survives `systemctl suspend` [.github/ISSUE_TEMPLATE/unlock-failure.yml:158-170]().

```mermaid
graph TD
    Fail["Unlock Failure Form<br/>(.github/ISSUE_TEMPLATE/unlock-failure.yml)"] -->|PCI Diagnostics| LsPci["lspci -nn -D -d 10de:"]
    Fail -->|VBIOS State| NvidiaSmi["nvidia-smi query-gpu"]
    Fail -->|Boot Options| CmdLine["cat /proc/cmdline"]
    Fail -->|Module Trace| Journal["journalctl -k -b | grep -i gpu_unlock"]
    
    LsPci --> RecipeMatch["Card Recipe Lookup<br/>(recipes.c / recipes.h)"]
    CmdLine --> KernelParam["Module Parameters<br/>(gpu_unlock.targets)"]
    Journal --> DriverInit["Kernel Module Init & Transaction Engine<br/>(main.c / unlock_610.c)"]

    Sources: [".github/ISSUE_TEMPLATE/unlock-failure.yml:1-177"]
```

Sources: [`.github/ISSUE_TEMPLATE/unlock-failure.yml:1-177`]()

---

## 4. Sponsorship and Funding Configuration (`FUNDING.yml`)

Repository financial support channels are configured in `.github/FUNDING.yml` [.github/ISSUE_TEMPLATE/FUNDING.yml:1-2](). This file integrates GitHub Sponsors and external funding platforms directly into the repository UI.

```yaml
github: Zagitta
buy_me_a_coffee: zagitta
```

Sources: [`.github/FUNDING.yml:1-2`]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [kernel/gpu_unlock/gfw_eval.c](kernel/gpu_unlock/gfw_eval.c)
- [kernel/gpu_unlock/gfw_eval.h](kernel/gpu_unlock/gfw_eval.h)
- [kernel/gpu_unlock/payload.h](kernel/gpu_unlock/payload.h)
- [kernel/gpu_unlock/unlock_610.c](kernel/gpu_unlock/unlock_610.c)

</details>



## Purpose and Scope

This page provides full technical definitions, hardware architectures, and protocol descriptions for the specialized terminology, registers, memory layouts, firmware components, and subsystem abstractions used throughout the `gpu-unlock` codebase. Each entry details its specific role in the pre-driver unlock transaction engine and provides direct code pointers to where it is implemented, handled, or referenced.

---

## 1. Hardware and Microarchitectures

### Turing (RTX 20) / GA10x (Ampere RTX 30) / GA100 / AD10x (Ada Lovelace RTX 40)
- **Definition:** GPU microarchitectures supported or referenced by the codebase. Turing (`tu10x`) and Ampere (`ga10x`, `ga100`) as well as Ada Lovelace (`ad10x`) share microcode and register conventions adapted by the transaction engine. Consumer variants ship with capped tensor core throughput that the module restores.
- **Code Pointers:**
  - PCI device IDs and chip families: [kernel/gpu_unlock/recipes.c:1-50]()
  - README architecture scope: [README.md:22-30]()

### BF16 (Bfloat16) / TF32 (TensorFloat-32)
- **Definition:** 16-bit floating-point (`BF16`) and 19-bit/10-bit tensor formats (`TF32`) that execute matrix multiplication with FP32 accumulation on NVIDIA tensor cores. Consumer GeForce cards have their full-rate tensor core throughput restricted in firmware; the unlock procedure removes this limitation.
- **Code Pointers:**
  - Tensor throughput descriptions: [README.md:13-18]()

---

## 2. Registers and Security Controls

### SS0 / SS1 (Speed Selectors)
- **Definition:** Hardware feature configuration registers (`GU_FEAT_SS0_OFFSET` and `GU_FEAT_SS1_OFFSET`). SS0 holds fields written with configuration masks (e.g. `0x88888888`) to select full BF16 tensor rates; SS1 configures adjacent feature bitfields.
- **Code Pointers:**
  - Speed selector constants and writes: [kernel/gpu_unlock/unlock_610.c:26-29]()

### PLM (Privileged Level Mask)
- **Definition:** A hardware protection register (`GU_FEAT_PLM_OFFSET`) governing security privileges within NVIDIA microcontroller execution environments. Unlocking validates and resets PLM status so management firmware accepts configuration writes.
- **Code Pointers:**
  - PLM assessments: [kernel/gpu_unlock/gfw_eval.h:22]()

### FLR (Function Level Reset)
- **Definition:** A PCI Express capability-based hardware reset mechanism (`pcie_flr`) executed at the conclusion of the unlock pipeline. This places the GPU into a pristine, halted state so the unmodified stock NVIDIA driver (`nvidia.ko`) initializes cleanly.
- **Code Pointers:**
  - Transaction flow overview: [kernel/gpu_unlock/unlock_610.c:3-6]()

### WPR / WPR2 (Write-Protected Region)
- **Definition:** Hardware-enforced write-protected memory ranges in the GPU's frame buffer or system address space configured by FWSEC/FRTS to isolate secure firmware code and data from unauthorized modification.
- **Code Pointers:**
  - FRTS/WPR tracking in transaction work: [kernel/gpu_unlock/unlock_610.c:59-73]()

### BAR0 / BME
- **Definition:** 
  - **BAR0:** Base Address Register 0, providing memory-mapped I/O (MMIO) access to the GPU's primary register space (`work->bar`, `work->bar_len`).
  - **BME:** Bus Master Enable, a PCI command register flag controlling whether the device can initiate DMA transactions. The module clears dangling bus master states left by firmware before proceeding.
- **Code Pointers:**
  - BAR read/write helpers: [kernel/gpu_unlock/unlock_610.c:162-186]()
  - Transaction work state: [kernel/gpu_unlock/unlock_610.c:45-54]()

### PMCSR / D0
- **Definition:** Power Management Control/Status Register (`PMCSR`) fields and power state `D0` (fully powered on). The GFW evaluation helpers verify that devices have returned to power state D0 during initialization assessment.
- **Code Pointers:**
  - PMCSR D0 assessment functions: [kernel/gpu_unlock/gfw_eval.h:28-45](), [kernel/gpu_unlock/gfw_eval.c:34-37]()

Sources for Section 2: [README.md:13-18](), [kernel/gpu_unlock/unlock_610.c:3-7](), [kernel/gpu_unlock/gfw_eval.h:22-45](), [kernel/gpu_unlock/gfw_eval.c:34-37]()

---

## 3. Firmware and Microcontrollers

### GSP (GPU System Processor)
- **Definition:** A RISC-V or Falcon-based management processor embedded on modern NVIDIA GPUs that runs core GPU initialization and Resource Manager tasks. The unlock engine coordinates boot sequences, halts, and handoffs with the GSP.
- **Code Pointers:**
  - Transaction work structures: [kernel/gpu_unlock/unlock_610.c:33-84]()

### SEC2 (Security Controller 2)
- **Definition:** A primary Falcon-based security engine (`SEC2_BASE`) responsible for cryptographic validation, secure boot staging, and handling firmware authentication commands.
- **Code Pointers:**
  - SEC2 base offset definitions: [kernel/gpu_unlock/unlock_610.c:221]()

### Falcon
- **Definition:** NVIDIA's proprietary microcontroller architecture used throughout the GPU for subsystems like SEC2, GSP, and FECS. Falcons utilize dedicated instruction/data TCM (Tightly Coupled Memory), control registers, and DMA engines.
- **Code Pointers:**
  - Falcon I/O transport setup: [kernel/gpu_unlock/unlock_610.c:179-193]()

### FWSEC / FRTS
- **Definition:** Firmware Security (`FWSEC`) routines and Fast Region/ROM Table Scans (`FRTS`) extracted from the board's internal VBIOS/ROM. These routines establish secure memory windows and set up WPR regions before secondary bootloaders execute.
- **Code Pointers:**
  - FRTS extraction state variables: [kernel/gpu_unlock/unlock_610.c:59-73]()

### GFW (Graphics Firmware)
- **Definition:** The bundled graphics subsystem firmware package. The unlock engine evaluates GFW boot progress by polling status registers and CPU control flags (`GU_GFW_CPUCTL_OFFSET`) to verify successful microcode execution.
- **Code Pointers:**
  - GFW sample and assess definitions: [kernel/gpu_unlock/gfw_eval.h:21-36](), [kernel/gpu_unlock/gfw_eval.c:10-25]()

### Payload / Booter
- **Definition:** Signed SEC2 booter bundles and DMEM signature payloads (`struct gu_payload`) loaded into the GPU to authorize privileged register modifications.
- **Code Pointers:**
  - Payload structure and completion enums: [kernel/gpu_unlock/payload.h:35-57]()

### Recipe / Family
- **Definition:** Data structures mapping specific PCI device IDs and PMC chip IDs to families (`gu_card`, `gu_family`) defining register write tables, firmware descriptors, and Booter bindings.
- **Code Pointers:**
  - Recipe card structures: [kernel/gpu_unlock/unlock_610.c:69]()

### VBIOS / PROM
- **Definition:** Video BIOS and Programmable Read-Only Memory residing on the graphics card. The module parses VBIOS image structures and PROM descriptors to extract board-specific configuration data.
- **Code Pointers:**
  - VBIOS header module include: [kernel/gpu_unlock/unlock_610.c:30]()

Sources for Section 3: [kernel/gpu_unlock/unlock_610.c:30-84](), [kernel/gpu_unlock/gfw_eval.h:21-36](), [kernel/gpu_unlock/gfw_eval.c:10-25](), [kernel/gpu_unlock/payload.h:35-57]()

---

## 4. Kernel Subsystem and Build Concepts

### DKMS (Dynamic Kernel Module Support)
- **Definition:** A framework used to generate and recompile kernel modules automatically when a new Linux kernel version is installed on the host system.
- **Code Pointers:**
  - README installation reference: [README.md:1-2]()

### Initramfs
- **Definition:** An initial root filesystem loaded into memory during boot. The package installs drop-in hooks for initramfs generators to ensure `gpu_unlock` executes before the `nvidia` driver binds.
- **Code Pointers:**
  - Installation and initramfs integration: [README.md:104-107]()

### Radix Tree
- **Definition:** A space-efficient radix tree structure utilized by the memory layout subsystem to plan, map, and organize scatter-gather DMA page mappings across the GPU address space.
- **Code Pointers:**
  - Transaction page allocation fields: [kernel/gpu_unlock/unlock_610.c:33-62]()

### Cold Boot
- **Definition:** A system startup initiated from a completely powered-down state (AC power removed/reapplied). Warm reboots preserve card state and firmware configuration, causing pre-driver unlocks to fail safely.
- **Code Pointers:**
  - Usage documentation: [README.md:85-108]()

### Targets / Resume Parameters (`gpu_unlock.targets`, `gpu_unlock.resume`)
- **Definition:** Kernel module parameters acting as explicit opt-in mechanisms. `gpu_unlock.targets` accepts PCI addresses or `all`, while `gpu_unlock.resume` coordinates post-suspend re-unlock transactions.
- **Code Pointers:**
  - Module parameters usage: [README.md:95-103](), [kernel/gpu_unlock/unlock_610.c:47]()

Sources for Section 4: [README.md:1-108](), [kernel/gpu_unlock/unlock_610.c:33-84]()

---

## 5. Architectural Terminology to Code Entity Mapping

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["Speed Selectors SS0/SS1"]
        B["SEC2 / GSP Falcons"]
        C["GFW Boot & PLM"]
        D["V67 Payload / Booter"]
    end

    subgraph "Code Entity Space"
        E["unlock_610.c:transport_write"]
        F["gfw_eval.c:gpu_unlock_gfw_assess"]
        G["payload.h:struct_gu_payload"]
        H["unlock_610.c:gu_read_boot_state"]
    end

    A --> E
    B --> H
    C --> F
    D --> G

    style A fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
```

Sources: [kernel/gpu_unlock/unlock_610.c:179-221](), [kernel/gpu_unlock/gfw_eval.c:10-25](), [kernel/gpu_unlock/payload.h:47-57]()