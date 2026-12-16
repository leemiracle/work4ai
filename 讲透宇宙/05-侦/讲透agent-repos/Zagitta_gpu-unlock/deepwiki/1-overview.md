<!-- source: DeepWiki mcp.deepwiki.com · repo Zagitta/gpu-unlock · page 1 Overview · fetched 2026-11-19 -->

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

