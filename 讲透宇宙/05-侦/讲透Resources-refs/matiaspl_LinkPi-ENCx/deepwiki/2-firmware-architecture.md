<!-- source: DeepWiki mcp.deepwiki.com · repo matiaspl/LinkPi-ENCx · page 2 Firmware Architecture · fetched 2026-11-16 -->

# Firmware Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The LinkPi firmware architecture is a shared, embedded Linux stack deployed across the entire line of Link Pi encoders and decoders [README.md:2-4] (including ENC1, ENC2, ENC5, ENC9, ENCSH, and third-party variants like the TBS 2603SE). The stack integrates a customized embedded Linux kernel running on a UBIFS filesystem, a PHP-driven web control panel for device management, and a low-level proprietary media backend (`/link/bin/Encoder`) that interfaces directly with HiSilicon Media Process Platform (MPP) hardware blocks via the `LinkLib` SDK.

```mermaid
graph TD
    subgraph "Web Control Panel Layer"
        WebUI["PHP Web UI /link/web/config.php"]
        FacUI["Factory Config /link/fac/DEF"]
    end

    subgraph "Media Backend Layer"
        EncoderProc["Media Process /link/bin/Encoder"]
        LinkLibSDK["LinkLib SDK Wrapper"]
    end

    subgraph "Operating System & Kernel Layer"
        UBIFS["UBIFS Rootfs ubi0:ubifs"]
        InitScript["Init rcS /etc/init.d/rcS"]
        MPPDrivers["HiSilicon MPP Drivers /proc/umap/*"]
    end

    WebUI -->|Controls| EncoderProc
    EncoderProc -->|Links| LinkLibSDK
    LinkLibSDK -->|Drives| MPPDrivers
    InitScript -->|Mounts| UBIFS
```
Sources: [README.md:1-81]()

---

## 2.1 Embedded Linux System Layout

The base operating system runs an embedded Linux distribution structured around a read-write UBIFS root filesystem (`ubi0:ubifs`) mounted under `/link`, supplemented by `tmpfs` partitions for dynamic runtime states. Initialization is managed via standard BusyBox/SysV-style init scripts, notably `/etc/init.d/rcS`, which configures network interfaces, mounts filesystems, loads vendor kernel modules, and starts core daemons.

Key system behaviors managed at this layer include:
- **Service Orchestration**: Daemons and background services are enabled or disabled via JSON configuration flags located in `/link/config/service.json`.
- **System Logging**: Diagnostics and runtime messages are captured by `syslogd`, alongside dedicated logs from `nginx-rtmp` and `php-fpm`.
- **Time and Environment**: Timezone handling and system clock synchronization operate directly within the UBIFS storage hierarchy.

For full details on partition maps, init sequences, and driver management, see [Embedded Linux System Layout](#2.1).

Sources: [README.md:1-81]()

---

## 2.2 PHP Web Control Panel

The management interface consists of a PHP-based web control panel hosted via an embedded web server (`nginx`/`php-fpm`). Global application settings and runtime toggles are centralized in `/link/web/config.php`, which houses configuration variables and feature flags such as `$NDI`, `$OPUS`, and `$remote` [README.md:34, 42].

Factory defaults and model-specific overlays are stored under `/link/fac/DEF`. The internal script `fac.php` provides low-level device configuration, model selection, and feature enablement workflows [README.md:68-70].

For a complete breakdown of configuration parameters, control workflows, and undocumented endpoints, see [PHP Web Control Panel](#2.2).

Sources: [README.md:34-71]()

---

## 2.3 Media Backend: LinkLib and HiSilicon MPP

The core audio/video processing pipeline is driven by the `/link/bin/Encoder` executable. This process acts as the central media hub, utilizing the proprietary `LinkLib` SDK to interface directly with the HiSilicon Media Process Platform (MPP) driver subsystems.

```mermaid
graph LR
    subgraph "Media Pipeline"
        VI["Video Input VI"] --> VPSS["Video Processing Subsystem VPSS"]
        VPSS --> VENC["Video Encoder VENC"]
        AI["Audio Input AI"] --> AENC["Audio Encoder"]
    end

    subgraph "System & Control"
        EncoderBin["/link/bin/Encoder"] --> LinkLib["LinkLib SDK"]
        LinkLib --> MPP["MPP Subsystems /proc/umap/*"]
    end
```
Sources: [README.md:1-81]()

The MPP architecture divides media handling into distinct functional blocks managed by kernel modules and exposed via `/proc/umap/*` [README.md:1-81]:
- **VI (Video Input)**: Captures raw video streams from HDMI, SDI, VGA, or USB sensor inputs.
- **VPSS (Video Processing Subsystem)**: Handles scaling, cropping, noise reduction, and OSD composition.
- **VENC / VDEC (Video Encoder/Decoder)**: Performs hardware-accelerated H.264/HEVC encoding and decoding.
- **VO (Video Output)**: Drives physical display outputs.
- **AI (Audio Input)**: Manages audio sampling, supporting configurations up to 96 kHz [README.md:33].
- **SYS (System Control)**: Manages buffer memory allocations, tracked via `/proc/media-mem`.

Debugging and telemetry are primarily performed by querying runtime nodes under `/proc/umap/*` or adjusting log verbosity through `/dev/logmpp`.

For deep-dive documentation on pipeline configuration, SDK bindings, and custom extensions (including `LinkJS` and `LD_PRELOAD` timestamp injection), see [Media Backend: LinkLib and HiSilicon MPP](#2.3).

Sources: [README.md:1-81]()

---

